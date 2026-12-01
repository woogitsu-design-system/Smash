#!/usr/bin/env python3
"""Find and independently replay a three-star route on an installed lab fixture."""

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
SEARCH_SCRIPT = "tests/gameplay/slow_solvability.gd"
REPLAY_SCRIPT = "tools/gameplay/gen/replay_progress.gd"
STRATEGIES = {
    "offsets-first": ((1, 1), (1, 5), (3, 5)),
    "width-first": ((1, 1), (3, 1), (3, 5)),
}
EXIT_STATUS = {"verified_win": 0, "exhausted": 1, "incomplete": 2}
OPENING_LIMIT_PERCENT = 65


def write_json(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2) + "\n")
    temp.replace(path)


def nonnegative_int(value):
    return type(value) is int and value >= 0


def read_object(raw):
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    return value


def index_id_matches(value, level):
    if type(value) is int:
        return value == level
    if type(value) is float:
        return math.isfinite(value) and int(value) == level
    if not isinstance(value, str):
        return False
    # Godot's String.to_int collects ASCII digits up to the decimal point
    # and toggles its sign on '-' while the accumulated value is still zero.
    whole = value.partition(".")[0]
    first = re.search(r"[1-9]", whole)
    return (
        first is not None
        and whole[:first.start()].count("-") % 2 == 0
        and re.sub(r"[^0-9]", "", whole[first.start():]) == str(level)
    )


def check_fixture(sandbox, level, expected):
    name = f"level_{level}.json"
    installed = sandbox / "tests/gameplay/levels" / name
    if not installed.is_file() or installed.read_bytes() != expected:
        raise ValueError(f"sandbox fixture differs or is missing: {installed}")
    # LevelLoader checks the campaign index and data/levels first.
    data = sandbox / "data/levels"
    index = data / "index.json"
    if index.is_file():
        indexed = read_object(index.read_bytes()).get("levels", [])
        if isinstance(indexed, list) and any(
            isinstance(row, dict) and index_id_matches(row.get("id"), level) for row in indexed
        ):
            raise ValueError(f"sandbox campaign index already contains lab level {level}")
    shadow = data / name
    if shadow.is_file() and shadow.read_bytes() != expected:
        raise ValueError(f"sandbox fixture is shadowed by {shadow}")


def run_native(command, log, env, timeout):
    started = time.monotonic()
    with log.open("x") as stream:
        try:
            status = subprocess.run(
                command, stdout=stream, stderr=subprocess.STDOUT, env=env, timeout=timeout,
            ).returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
    return status, round(time.monotonic() - started, 3), log.read_text(encoding="utf-8", errors="replace")


def check_native_errors(output):
    for line in output.splitlines():
        if line.startswith(("SCRIPT ERROR:", "ERROR:")) and not re.fullmatch(
            r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.", line,
        ):
            raise ValueError(line)


def read_search(proof_path, level, limit):
    raw = proof_path.read_bytes()
    proof = read_object(raw)
    aims = proof.get("shots")
    if not isinstance(aims, list) or any(
        not isinstance(point, list) or len(point) != 3
        or any(type(value) not in (int, float) or not math.isfinite(value) for value in point)
        for point in aims
    ):
        raise ValueError("search proof has invalid aim coordinates")
    if (
        proof.get("level") != level or proof.get("three_star_max_shots") != limit
        or type(proof.get("solved")) is not bool
        or any(not nonnegative_int(proof.get(key)) for key in ("sims", "removed", "required", "stars", "shots_used"))
        or proof["required"] == 0 or proof["shots_used"] > len(aims) or len(aims) > limit
    ):
        raise ValueError("search proof has invalid level, shot budget, or result fields")
    return proof, hashlib.sha256(raw).hexdigest()


def read_replay(output, aim_count, required):
    records = [line[7:] for line in output.splitlines() if line.startswith("REPLAY ")]
    if len(records) != 1:
        raise ValueError("expected one REPLAY record")
    replay = read_object(records[0])
    counts = replay.get("removed")
    won = replay.get("won")
    if not isinstance(counts, list) or not all(map(nonnegative_int, counts)) or type(won) is not bool:
        raise ValueError("REPLAY record has invalid removal counts or outcome")
    if "unfired_prefix" in replay:
        prefix = replay["unfired_prefix"]
        if won or not nonnegative_int(prefix) or prefix != len(counts) + 1 or prefix > aim_count:
            raise ValueError("REPLAY record has an invalid unfired prefix")
        return "early_terminal", replay
    if len(counts) != aim_count or (won and counts[-1] < required):
        raise ValueError("REPLAY record does not verify all aims or the required removals")
    return ("verified_win" if won else "unverified_route"), replay


def qualification_checks(replay, required, window):
    counts = replay["removed"]
    if any(before > after for before, after in zip(counts, counts[1:])):
        raise ValueError("REPLAY removal counts decrease across prefixes")
    if not replay["won"]:
        return None
    if any(count >= required for count in counts[:-1]):
        raise ValueError("REPLAY reaches the fixture goal before the final stored aim")

    depth, first = len(counts), counts[0]
    opening_pass = first * 100 <= OPENING_LIMIT_PERCENT * required
    within_window = window[0] <= depth <= window[1]
    cumulative = [0, *counts]
    progress_pass = not any(
        before == middle == after
        for before, middle, after in zip(cumulative, cumulative[1:], cumulative[2:])
    )
    return dict(depth=depth, first_shot_removals=first, opening_pass=opening_pass,
                within_window=within_window, progress_pass=progress_pass,
                qualified=opening_pass and within_window and progress_pass)


def solve_stage(stage, sandbox, fixture, level, limit, beam, offsets, env, timeout,
                *, required=None, window=None):
    stage.mkdir()
    result = {"beam": beam, "offsets": offsets, "status": "incomplete"}
    godot = ["godot", "--headless", "--path", str(sandbox), "--fixed-fps", "60", "-s"]
    options = {**env, "SOLVE_BEAM": str(beam), "SOLVE_OFFSETS": str(offsets),
               "SOLVE_JITTER": "0", "SOLVE_EXTRA": "0", "SOLVE_SEED": "1"}
    proof_path = stage / f"solution_{level}.json"
    try:
        check_fixture(sandbox, level, fixture)
        code, elapsed, output = run_native(
            godot + [f"res://{SEARCH_SCRIPT}", "--", str(level), str(level), str(stage)],
            stage / "solve.log", options, timeout,
        )
        result.update(search_exit=code, search_wall_s=elapsed)
        check_fixture(sandbox, level, fixture)
        check_native_errors(output)
        if code not in (0, 1):
            raise ValueError(f"search exit: {code}")
        proof, proof_sha256 = read_search(proof_path, level, limit)
        aim_count = len(proof["shots"])
        result.update(search_sims=proof["sims"], search_removed=proof["removed"],
                      aim_count=aim_count, proof_sha256=proof_sha256)
        if window is not None and proof["required"] != required:
            raise ValueError("search proof goal differs from fixture goal.required")
        miss = f"FAIL level {level} no solution within {limit} shots"
        tally = f"(best {proof['removed']}/{proof['required']} removed, {proof['sims']} sims, "
        if code == 1 and not proof["solved"] and any(
            re.fullmatch(re.escape(f"{miss} {tally}") + r"\d+(?:\.\d+)?s\)", line.strip())
            for line in output.splitlines()
        ):
            result["status"] = "completed_miss"
        elif code == 0 and proof["solved"] and proof["stars"] == 3 and proof["shots_used"] and any(
            line.startswith(f"PASS level {level} 3★ ") for line in output.splitlines()
        ):
            check_fixture(sandbox, level, fixture)
            code, elapsed, output = run_native(
                godot + [f"res://{REPLAY_SCRIPT}", "--", str(level), str(proof_path)],
                stage / "replay.log", env, timeout,
            )
            result.update(replay_exit=code, replay_wall_s=elapsed)
            check_fixture(sandbox, level, fixture)
            check_native_errors(output)
            if code != 0:
                raise ValueError(f"replay exit: {code}")
            status, replay = read_replay(output, aim_count, proof["required"])
            result["replay"] = replay
            if window is not None:
                checks = qualification_checks(replay, required, window)
                if checks is not None:
                    result["route_checks"] = checks
            result["status"] = status
        else:
            raise ValueError("search proof or log does not describe a three-star solve or a completed miss")
    except (OSError, ValueError, OverflowError) as exc:
        result["error"] = str(exc)
    write_json(stage / "result.json", result)
    return result


def run(args):
    sandbox, out = args.sandbox.resolve(), args.out.resolve()
    if sandbox.is_relative_to(REPO) or (sandbox / ".git").exists():
        raise ValueError("--sandbox must be an imported copy outside the checkout")
    if any(out.is_relative_to(path) or path.is_relative_to(out) for path in (REPO, sandbox)):
        raise ValueError("--out must be separate from the checkout and sandbox")
    if not (sandbox / ".godot").is_dir() or any(
        not (sandbox / path).is_file() for path in ("project.godot", SEARCH_SCRIPT, REPLAY_SCRIPT)
    ):
        raise ValueError("--sandbox must contain the imported project and both native scripts")
    fixture = args.fixture.read_bytes()
    board = read_object(fixture)
    level, stars = board.get("id"), board.get("stars")
    limit = stars.get("three_star_max_shots") if isinstance(stars, dict) else None
    if not nonnegative_int(level) or level < 9000 or not nonnegative_int(limit) or limit == 0:
        raise ValueError("--fixture requires a lab level ID (9000+) and a positive three-star shot limit")
    target_depth = getattr(args, "target_depth", None)
    stage_options = {}
    if target_depth is not None:
        if not nonnegative_int(target_depth) or target_depth == 0:
            raise ValueError("--target-depth must be positive")
        goal = board.get("goal")
        required = goal.get("required") if isinstance(goal, dict) else None
        if not nonnegative_int(required) or required == 0:
            raise ValueError("--target-depth requires positive integer fixture goal.required")
        window = [target_depth - 1, target_depth + 1]
        stage_options = dict(required=required, window=window)
    name = f"level_{level}.json"
    check_fixture(sandbox, level, fixture)
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("--out must be empty")
    summary_path = out / "summary.json"
    summary = dict(level=level, strategy=args.strategy, sandbox=str(sandbox), fixture=name,
                   fixture_sha256=hashlib.sha256(fixture).hexdigest(), three_star_max_shots=limit,
                   status="incomplete", search_simulations=0, search_simulations_complete=True, stages=[])
    if target_depth is not None:
        summary["route_criteria"] = dict(target_depth=target_depth, window=window,
                                         opening_share_limit=OPENING_LIMIT_PERCENT / 100,
                                         max_consecutive_stalls=1)
    with summary_path.open("x") as stream:
        json.dump(summary, stream, indent=2)
        stream.write("\n")
    (out / name).write_bytes(fixture)
    env = {key: value for key, value in os.environ.items() if not key.startswith(("SOLVE_", "LAB_"))}
    env["SOLVE_REAL"] = "1"
    try:
        code, _, version = run_native(["godot", "--version"], out / "engine.log", env, args.stage_timeout)
        if code != 0 or not version.strip():
            raise ValueError(f"Godot version check failed ({code}); see engine.log")
        summary["engine"] = version.strip()
        for beam, offsets in STRATEGIES[args.strategy]:
            stage = out / f"beam{beam}-offset{offsets}"
            result = solve_stage(stage, sandbox, fixture, level, limit, beam, offsets, env,
                                 args.stage_timeout, **stage_options)
            summary["stages"].append(result)
            summary["search_simulations"] += result.get("search_sims", 0)
            summary["search_simulations_complete"] &= "search_sims" in result
            selected = result["status"] == "verified_win" and (
                target_depth is None or result["route_checks"]["qualified"]
            )
            if selected or result["status"] == "incomplete":
                summary["status"] = result["status"]
                break
            write_json(summary_path, summary)
        else:
            summary["status"] = "exhausted"
    except (OSError, ValueError) as exc:
        summary["error"] = str(exc)
    write_json(summary_path, summary)
    print(f"Lab {level}: {summary['status']} (see {summary_path})", flush=True)
    return EXIT_STATUS[summary["status"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, required=True, help="calibrated lab fixture already installed in the sandbox")
    parser.add_argument("--sandbox", type=Path, required=True, help="path to an imported, private Godot sandbox")
    parser.add_argument("--out", type=Path, required=True, help="fresh archive directory outside the checkout and sandbox")
    parser.add_argument("--strategy", choices=STRATEGIES, required=True)
    parser.add_argument("--stage-timeout", type=int, default=3600, help="wall seconds per native process")
    parser.add_argument("--target-depth", type=int, help="qualify verified routes at this depth ±1 with opening and progress checks")
    args = parser.parse_args()
    if args.stage_timeout < 1:
        parser.error("--stage-timeout must be positive")
    try:
        return run(args)
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
