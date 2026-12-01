#!/usr/bin/env python3
"""Run one opt-in prefix-constrained full-scene search on an installed lab fixture."""

import argparse
from collections import Counter
import hashlib
import math
import os
from pathlib import Path
import re
import shutil
import signal
import struct
import sys
import tempfile

import staged_full_solver as staged


SEARCH_SCRIPT = "tools/verification/run_prefix_route_solver.gd"
SOLVER_SCRIPT = "tools/verification/prefix_route_solver.gd"
DRIVERS = (
    SEARCH_SCRIPT,
    SOLVER_SCRIPT,
    staged.REPLAY_SCRIPT,
    "tests/gameplay/support/solver.gd",
    "tests/gameplay/support/level_sim.gd",
    "scripts/gameplay/level_loader.gd",
    "project.godot",
)
SEARCH_EXITS = {"provisional_win": 0, "exhausted": 1, "incomplete": 2}
EXIT_STATUS = {"verified_win": 0, "exhausted": 1, "nonqualifying": 1, "incomplete": 2}
SEARCH_TIMEOUT, REPLAY_TIMEOUT = 900, 600
OPENING_PERCENT = 65
REJECTIONS = {"unfired", "loss", "decreasing", "opening", "stall", "early_win", "non_three_star", "invalid_native"}
ENV_PREFIXES = ("SOLVE_", "LAB_", "SS_", "UI_", "SNACK_", "GODOT_")
GOALS = {"remove_count", "remove_tagged", "break_ice", "remove_percent"}
ERRORS = (OSError, ValueError, TypeError, KeyError, OverflowError, struct.error, KeyboardInterrupt)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def file_digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def vacant(path):
    return not path.exists() and not path.is_symlink()


def regular(path):
    return path.is_file() and not path.is_symlink()


def fixture_controls(raw, target):
    board = staged.read_object(raw)
    goal, stars = board.get("goal"), board.get("stars")
    need(isinstance(goal, dict) and isinstance(stars, dict), "fixture requires goal and stars objects")
    level, cap = board.get("id"), stars.get("three_star_max_shots")
    products = board.get("products")
    goal_type = goal.get("type", "remove_count")
    need(staged.nonnegative_int(level) and 9000 <= level < 2**63 and staged.nonnegative_int(cap) and cap > 0,
         "fixture requires a lab ID (9000+) and a positive integer three-star cap")
    need(type(target) is int and 0 < target < 2**63 - 1 and target - 1 <= cap,
         "--target-depth must be positive with a window that overlaps the three-star cap")
    need(isinstance(products, list) and products and isinstance(goal_type, str) and goal_type in GOALS,
         "fixture requires a nonempty product list and a supported ordinary goal")
    authored = goal.get("percent") if goal_type == "remove_percent" and "percent" in goal else goal.get("required")
    need(type(authored) in (int, float) and math.isfinite(authored), "fixture requires a finite numeric goal")
    return board, level, cap, goal_type


def check_project(sandbox, level, fixture_path, fixture, engine, engine_hash, drivers):
    name = f"level_{level}.json"
    installed, data = sandbox / "tests/gameplay/levels" / name, sandbox / "data/levels"
    index, shadow = data / "index.json", data / name
    need(regular(installed) and vacant(shadow), "installed lab fixture is missing, linked, or shadowed")
    need(regular(index), "private campaign index is missing or linked")
    levels = staged.read_object(index.read_bytes()).get("levels")
    need(isinstance(levels, list), "private campaign index has no levels list")
    staged.check_fixture(sandbox, level, fixture)
    need(fixture_path.read_bytes() == fixture, "supplied fixture changed")
    need(file_digest(engine) == engine_hash, "Godot executable changed")
    for path, expected in drivers.items():
        installed_driver = sandbox / path
        need(regular(installed_driver) and file_digest(installed_driver) == expected,
             f"private driver differs from the checkout: {path}")


def prepare(args):
    sandbox = args.sandbox.resolve()
    need(not sandbox.is_relative_to(staged.REPO) and vacant(sandbox / ".git")
         and (sandbox / ".godot/imported").is_dir() and regular(sandbox / "project.godot"),
         "--sandbox must be an imported private Godot project outside the checkout")
    need(vacant(args.out), "--out must be a fresh directory")
    out = args.out.resolve()
    need(all(not out.is_relative_to(parent) and not parent.is_relative_to(out) for parent in (staged.REPO, sandbox)),
         "--out must be separate from the checkout and sandbox")
    fixture_path = args.fixture.resolve(strict=True)
    fixture = fixture_path.read_bytes()
    board, level, cap, goal_type = fixture_controls(fixture, args.target_depth)
    godot = shutil.which("godot")
    need(godot is not None, "Godot is unavailable on PATH")
    engine = Path(godot).resolve(strict=True)
    need(engine.is_file() and os.access(engine, os.X_OK), "resolved Godot is not an executable file")
    engine_hash = file_digest(engine)
    drivers = {name: file_digest(staged.REPO / name) for name in DRIVERS}
    check_project(sandbox, level, fixture_path, fixture, engine, engine_hash, drivers)
    return sandbox, out, fixture_path, fixture, board, level, cap, goal_type, engine, engine_hash, drivers


def validate_native(output, expected_engine=None):
    output = "\n".join(line.lstrip() for line in output.splitlines())
    staged.check_native_errors(output)
    lines = output.splitlines()
    need(not any(line.startswith(("Parse Error", "Replay failed", "Replay stalled", "FATAL")) for line in lines),
         "native process reported a parse, replay or fatal error")
    banners = [line for line in lines if line.startswith("Godot Engine ")]
    need(len(banners) == 1 and re.fullmatch(r"Godot Engine v\S+ - .+", banners[0]), "missing or malformed Godot banner")
    engine = banners[0].split()[2].removeprefix("v")
    need(expected_engine is None or engine == expected_engine, "search and replay Godot versions differ")
    return engine, lines


def native(phase, argv, out, timeout, options, summary, recheck, *, proof=None, proof_sha=None):
    row = {"argv": argv, "exit": None, "environment": options, "timeout_s": timeout,
           "fixture_sha256": summary["fixture_sha256"]}
    summary[phase] = row
    log = out / f"{phase}.log"
    ambient = {key: value for key, value in os.environ.items()
               if key != "PROFILE_LEFT" and not key.startswith(ENV_PREFIXES)}
    try:
        recheck()
        row["fixture_sha256_before"] = summary["fixture_sha256"]
        row["driver_sha256_before"] = summary["driver_sha256"]
        if proof is not None:
            row["proof_sha256_before"] = file_digest(proof)
            need(row["proof_sha256_before"] == proof_sha, "exact replay proof changed before replay")
        with tempfile.TemporaryDirectory(prefix=f".{phase}-userdata-", dir=out) as home:
            userdata = {f"XDG_{key}_HOME": str(Path(home) / key.lower()) for key in ("DATA", "CONFIG", "CACHE")}
            row["user_data_environment"] = userdata
            for path in userdata.values():
                Path(path).mkdir()
            row["exit"], row["wall_s"], output = staged.run_native(argv, log, ambient | userdata | options, timeout)
        recheck()
        row["fixture_sha256_after"] = summary["fixture_sha256"]
        row["driver_sha256_after"] = summary["driver_sha256"]
        if proof is not None:
            row["proof_sha256_after"] = file_digest(proof)
            need(row["proof_sha256_after"] == row["proof_sha256_before"], "exact replay proof changed")
        return row, output
    finally:
        row["log_sha256"] = file_digest(log) if log.is_file() else None
        if phase == "search":
            report = out / "search-report.json"
            row["report_sha256"] = file_digest(report) if regular(report) else None
        row["user_data_removed"] = all(vacant(Path(path).parent) for path in row.get("user_data_environment", {}).values())


def effective_goal(board, goal_type, supply):
    goal = board["goal"]
    if goal_type == "remove_percent" and "percent" in goal:
        percent = min(100.0, max(0.0, float(goal["percent"])))
        return math.ceil(supply * percent / 100.0)
    return int(goal["required"])


def check_counts(counts, supply):
    need(type(counts) is list and all(staged.nonnegative_int(value) and value <= supply for value in counts),
         "removal counts exceed the loaded supply or are malformed")


def verify_aims(shots, limit):
    need(type(shots) is list and 1 <= len(shots) <= limit, "provisional aim count exceeds the search window")
    for vector in shots:
        need(type(vector) is list and len(vector) == 3 and
             all(type(value) in (int, float) and math.isfinite(value) for value in vector),
             "provisional shot coordinates are malformed")
        need(list(struct.unpack(">fff", struct.pack(">fff", *vector))) == vector,
             "provisional shot coordinates are not exact float32")


def route_checks(record, required, window, aims):
    counts = record["removed"]
    cumulative = [0, *counts]
    opening = bool(counts) and counts[0] * 100 <= OPENING_PERCENT * required
    depth_ok = window[0] <= len(counts) <= window[1]
    progress = bool(counts) and not any(a == b == c for a, b, c in zip(cumulative, cumulative[1:], cumulative[2:]))
    all_fired = len(counts) == aims and "unfired_prefix" not in record
    monotone = counts == sorted(counts)
    first_crossing = next((index for index, value in enumerate(counts, 1) if value >= required), None)
    last = first_crossing == aims
    return {"depth": len(counts), "first_shot_removals": counts[0] if counts else None,
            "all_fired": all_fired, "strict_win": record["won"], "nondecreasing": monotone,
            "opening_pass": opening, "within_window": depth_ok, "progress_pass": progress,
            "first_crossing": first_crossing, "goal_first_on_last": last,
            "qualified": all_fired and record["won"] and monotone and opening and depth_ok and progress and last}


def check_depths(report, bound):
    status = report["status"]
    rows = report["depth_rows"]
    need(type(rows) is list and 1 <= len(rows) <= bound, "invalid search depth accounting")
    parents = 1
    for depth, row in enumerate(rows, 1):
        metric = ("depth", "parents", "candidate_simulations", "predicted_eligible", "exact_replays", "exact_eligible", "retained")
        need(isinstance(row, dict) and all(staged.nonnegative_int(row.get(key)) for key in metric) and
             row["depth"] == depth and row["parents"] == parents and 1 <= parents <= 3,
             "search depth or parent count differs")
        for key in ("predicted_rejections", "exact_rejections"):
            rejected = row[key]
            need(isinstance(rejected, dict) and rejected.keys() == REJECTIONS and
                 all(staged.nonnegative_int(value) for value in rejected.values()) and not rejected["invalid_native"],
                 "search rejection accounting differs")
        last_win = status == "provisional_win" and depth == len(rows)
        need(row["candidate_simulations"] <= parents * 150 and
             row["candidate_simulations"] == row["predicted_eligible"] + sum(row["predicted_rejections"].values()) and
             row["exact_replays"] <= min(5, row["predicted_eligible"]) and
             row["exact_replays"] == row["exact_eligible"] + sum(row["exact_rejections"].values()) and
             row["retained"] <= 3 and row["exact_eligible"] == row["retained"] + int(last_win),
             "search exceeded or contradicted its depth limits")
        parents = row["retained"]
    need(status != "exhausted" or not parents or len(rows) == bound, "search declared exhaustion with unvisited depth")
    counts = ("candidate_simulations", "exact_replays", "root_replays", "search_simulations")
    need(all(staged.nonnegative_int(report.get(key)) for key in counts) and report["root_replays"] == 1 and
         all(report[key] == sum(row[key] for row in rows) for key in counts[:2]) and
         report["search_simulations"] == sum(report[key] for key in counts[:3]), "search simulation totals differ")


def aim_bits(shots):
    return tuple(struct.pack(">fff", *vector) for vector in shots)


def check_predicted_witness(witness, row, required, supply, window):
    depth = row["depth"]
    if not row["predicted_rejections"]["early_win"]:
        need(witness is None, "unexpected predicted early-win witness")
        return
    need(type(witness) is dict and witness.keys() == {"shots", "prefix_counts"},
         "missing or malformed predicted early-win witness")
    shots, counts = witness["shots"], witness["prefix_counts"]
    verify_aims(shots, depth)
    check_counts(counts, supply)
    need(len(shots) == len(counts) == depth and depth < window[0], "predicted early-win witness depth differs")
    checks = route_checks({"removed": counts, "won": True}, required, window, depth)
    need(all(checks[key] for key in ("goal_first_on_last", "opening_pass", "progress_pass", "nondecreasing")),
         "predicted early-win witness contradicts its rejection")


def check_exact_witnesses(attempts, row, report, required, supply, window):
    depth = row["depth"]
    need(type(attempts) is list and len(attempts) == row["exact_replays"], "exact attempt witness count differs")
    last_win = report["status"] == "provisional_win" and depth == len(report["depth_rows"])
    outcomes = Counter()
    for entry in attempts:
        need(type(entry) is dict and entry.keys() == {"shots", "predicted_removed", "exact_removed", "outcome"},
             "malformed exact attempt witness")
        shots, predicted, exact, outcome = (entry[key] for key in ("shots", "predicted_removed", "exact_removed", "outcome"))
        verify_aims(shots, depth)
        check_counts([predicted, exact], supply)
        need(len(shots) == depth and type(outcome) is str and
             outcome in REJECTIONS | {"retained", "provisional_win"}, "exact attempt witness depth or outcome differs")
        if depth == 1:
            need(100 * predicted <= OPENING_PERCENT * required, "exact attempt witness was ineligible at opening")
        if outcome == "opening":
            need(depth == 1 and 100 * exact > OPENING_PERCENT * required, "exact opening rejection witness differs")
        if outcome in {"retained", "decreasing", "stall"}:
            need(exact < required, "exact attempt witness unexpectedly reaches the goal")
        if outcome in {"provisional_win", "early_win", "non_three_star"}:
            need(exact >= required and (depth < window[0]) == (outcome == "early_win"),
                 "exact winning attempt witness contradicts its outcome")
        outcomes[outcome] += 1
    need(outcomes == Counter(row["exact_rejections"]) + Counter(retained=row["retained"], provisional_win=int(last_win)),
         "exact attempt witness outcomes contradict the search counters")
    if last_win:
        winner = attempts[-1]
        need(winner["outcome"] == "provisional_win" and winner["exact_removed"] == report["prefix_counts"][-1]
             and aim_bits(winner["shots"]) == aim_bits(report["shots"]), "final exact attempt witness differs from the winner")


def check_shortlist_witnesses(report, required, supply, window):
    for row in report["depth_rows"]:
        witnesses = row.get("witnesses")
        need(type(witnesses) is dict and witnesses.keys() == {"first_predicted_early_win", "exact_attempts"},
             "missing or malformed shortlist witnesses")
        check_predicted_witness(witnesses["first_predicted_early_win"], row, required, supply, window)
        check_exact_witnesses(witnesses["exact_attempts"], row, report, required, supply, window)


def parse_search(report, lines, code, board, goal_type, summary):
    status = report.get("status")
    need(status in SEARCH_EXITS and SEARCH_EXITS[status] == code and
         [line for line in lines if line.startswith("PREFIX_SEARCH ")] == [f"PREFIX_SEARCH {status}"],
         "native search exit, marker, or report differs")
    need(status != "incomplete", f"native search incomplete: {report.get('error', '')}")
    cap, target, window = summary["three_star_max_shots"], summary["target_depth"], summary["target_window"]
    required, supply = report.get("required"), report.get("counting_supply")
    need(type(supply) is int and 0 < supply <= len(board["products"]) and
         type(required) is int and 0 < required <= supply and required == effective_goal(board, goal_type, supply),
         "native effective goal or counting supply differs from fixture")
    expected = {"level": summary["level"], "fixture_sha256": summary["fixture_sha256"], "goal_type": goal_type,
                "three_star_max_shots": cap, "target_depth": target, "target_window": window,
                "opening_share_limit": .65, "max_consecutive_stalls": 1,
                "beam": 3, "offsets": 1, "batch_size": 40, "mode": "full", "hud": False}
    need(all(type(report.get(key)) is type(value) and report[key] == value for key, value in expected.items()),
         "native fixture, mode or frozen process controls differ")
    bound = min(cap, window[1])
    check_depths(report, bound)
    shots, counts = report["shots"], report["prefix_counts"]
    check_counts(counts, supply)
    if status == "exhausted":
        need(shots == [] and counts == [], "exhausted search emitted a provisional proof")
    else:
        verify_aims(shots, bound)
        record = {"removed": counts, "won": True}
        need(len(shots) == len(report["depth_rows"]) and route_checks(record, required, window, len(shots))["qualified"],
             "provisional route does not satisfy its own search criteria")
    if summary.get("trace_shortlist"):
        check_shortlist_witnesses(report, required, supply, window)
    return report


def run(args):
    sandbox, out, fixture_path, fixture, board, level, cap, goal_type, engine, engine_hash, drivers = prepare(args)
    out.mkdir(parents=True)
    name, window = f"level_{level}.json", [args.target_depth - 1, args.target_depth + 1]
    summary_path = out / "summary.json"
    summary = {"status": "incomplete", "sandbox": str(sandbox), "fixture": name, "fixture_sha256": digest(fixture),
               "driver_sha256": drivers, "engine_path": str(engine), "engine_sha256": engine_hash, "level": level,
               "goal_type": goal_type, "three_star_max_shots": cap, "target_depth": args.target_depth,
               "target_window": window, "beam": 3, "offsets": 1, "fixed_fps": 60,
               "opening_share_limit": .65, "max_consecutive_stalls": 1}
    if args.trace_shortlist:
        summary["trace_shortlist"] = True

    def recheck():
        check_project(sandbox, level, fixture_path, fixture, engine, engine_hash, drivers)
        need((out / name).read_bytes() == fixture, "archived fixture copy changed")

    common = [str(engine), "--headless", "--path", str(sandbox), "--fixed-fps", "60", "-s"]
    report_path = out / "search-report.json"
    try:
        (out / name).write_bytes(fixture)
        argv = common + [f"res://{SEARCH_SCRIPT}", "--", str(level), str(args.target_depth),
                         summary["fixture_sha256"], str(report_path)]
        if args.trace_shortlist:
            argv.append("--trace-shortlist")
        search, output = native("search", argv, out, SEARCH_TIMEOUT, {}, summary, recheck)
        need(search["exit"] in (0, 1, 2), f"search did not complete: {search['exit']}")
        engine_version, lines = validate_native(output)
        summary["engine"] = engine_version
        need(regular(report_path), "native search did not produce its report")
        report_bytes = report_path.read_bytes()
        need(digest(report_bytes) == search["report_sha256"], "native search report changed before verification")
        report = parse_search(staged.read_object(report_bytes), lines, search["exit"], board, goal_type, summary)
        checks = ("status", "prefix_counts", "candidate_simulations", "exact_replays", "root_replays", "search_simulations")
        search.update({key: report[key] for key in checks})
        required, supply = report["required"], report["counting_supply"]
        summary.update(required=required, counting_supply=supply)
        if report["status"] == "exhausted":
            summary["status"] = "exhausted"
        else:
            proof = out / f"solution_{level}.json"
            need(vacant(proof), "provisional proof path became occupied")
            shots = report["shots"]
            staged.write_json(proof, {"schema": 1, "level": level, "required": required,
                                      "three_star_max_shots": cap, "fixture_sha256": summary["fixture_sha256"],
                                      "source_report_sha256": search["report_sha256"], "shots": shots})
            proof_sha = search["proof_sha256"] = file_digest(proof)
            need(staged.read_object(proof.read_bytes())["shots"] == shots, "exact aim order changed while writing proof")
            argv = common + [f"res://{staged.REPLAY_SCRIPT}", "--", str(level), str(proof)]
            replay, output = native("replay", argv, out, REPLAY_TIMEOUT, {"SOLVE_REAL": "1"},
                                    summary, recheck, proof=proof, proof_sha=proof_sha)
            need(replay["exit"] == 0, f"stock replay did not complete: {replay['exit']}")
            validate_native(output, engine_version)
            need(replay["proof_sha256_before"] == replay["proof_sha256_after"] == proof_sha
                 and regular(report_path) and file_digest(report_path) == search["report_sha256"],
                 "stock replay proof or its source report changed")
            outcome, record = staged.read_replay(output, len(shots), required)
            need(set(record) in ({"removed", "won"}, {"removed", "won", "unfired_prefix"}), "stock replay record has unknown fields")
            check_counts(record["removed"], supply)
            criteria = route_checks(record, required, window, len(shots))
            replay.update(status=outcome, record=record, criteria=criteria,
                          prefix_counts_match_provisional=record["removed"] == report["prefix_counts"])
            summary["status"] = "verified_win" if criteria["qualified"] else "nonqualifying"
    except ERRORS as error:
        summary["error"] = str(error) or "Interrupted"
    finally:
        summary["exit"] = EXIT_STATUS[summary["status"]]
        summary["artifact_sha256"] = {p.name: file_digest(p) for p in sorted(out.iterdir()) if regular(p)}
        staged.write_json(summary_path, summary)
    print(f"Lab {level}: {summary['status']} (see {summary_path})", flush=True)
    return summary["exit"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", required=True, type=Path, help="exact fixture already installed in the lab path")
    parser.add_argument("--sandbox", required=True, type=Path, help="prepared private Godot sandbox outside the checkout")
    parser.add_argument("--out", required=True, type=Path, help="fresh evidence directory outside source and sandbox")
    parser.add_argument("--target-depth", required=True, type=int, help="qualify strict replays at this depth ±1")
    parser.add_argument("--trace-shortlist", action="store_true", help="record shortlist witnesses in the native search report")
    try:
        return run(parser.parse_args())
    except ERRORS as error:
        print(str(error) or "Interrupted", file=sys.stderr)
        return 2


def interrupted(_signal, _frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupted)
    raise SystemExit(main())
