"""Run the expensive gates serially in a private, cached Godot import."""

import fcntl
import hashlib
import json
import os
import pprint
import re
import runpy
import shutil
import subprocess
import tempfile
from contextlib import ExitStack, contextmanager
from pathlib import Path

import layout_tool as layout


SANDBOX_NAME = r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}"


def run_fingerprint(root, out):
    # Match engine, Jolt settings, scenes, game code, harness and generated inputs.
    digest = hashlib.sha256()
    engine = subprocess.check_output(["godot", "--version"], text=True).strip()
    digest.update(engine.encode())
    for base, patterns in [
        (
            root,
            [
                "project.godot",
                "scripts/**/*.gd",
                "scenes/**/*.tscn",
                "data/*.json",
                "tests/gameplay/**/*.gd",
                "tools/gameplay/*.py",
                "tools/gameplay/removal_profile.gd",
                "tools/gameplay/gen/*.py",
                "tools/gameplay/gen/*.gd",
            ],
        ),
        (out, ["chapter_03.py", "generation.json", "level_*.json"]),
    ]:
        for path in sorted({p for pattern in patterns for p in base.glob(pattern)}):
            digest.update(str(path.relative_to(base)).encode() + b"\0")
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return {"engine": engine, "fingerprint": digest.hexdigest()}


def native_level_results(lines, path):
    for line in lines:
        if line.startswith("ERROR:") and not re.fullmatch(
            r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.",
            line,
        ):
            raise RuntimeError(f"Godot error in {path}")
    return [line.strip() for line in lines if line.startswith(("PASS level ", "FAIL level "))]


def stability_passed(output, exit_code, uid, path, *, long):
    lines = output.splitlines()
    results = native_level_results(lines, path)
    displacement = [line for line in lines if line.startswith("LAB level ")]
    summary = [line for line in lines if line.startswith("stability:")]
    passed = exit_code == 0
    verdict = "PASS" if passed else "FAIL"
    duration = "20.0" if long else "3.5"
    outcome = (
        "removed=0 damaged=0 state=READY"
        if passed
        else r"removed=\d+ damaged=\d+ state=[A-Z_]+  worst=.*"
    )
    if (
        exit_code in (0, 1)
        and len(results) == 1
        and len(displacement) == 1
        and re.fullmatch(rf"LAB level {uid} max displacement \d+\.\d{{2}} mm", displacement[0])
        and re.fullmatch(
            rf"{verdict} level {uid} stability: [1-9]\d* objects, {re.escape(duration)} s, "
            r"max move h=\d+\.\d mm v=\d+\.\d mm, max tilt \d+\.\d{2} deg, "
            + outcome,
            results[0],
        )
        and summary == [f"stability: 1 level(s), {exit_code} failure(s)"]
    ):
        return passed
    raise RuntimeError(f"Invalid stability result: {path}")


def solve_passed(output, exit_code, uid, path):
    results = native_level_results(output.splitlines(), path)
    if len(results) == 1:
        result = results[0]
        if exit_code == 0 and re.fullmatch(
            rf"PASS level {uid} 3★ in [1-9]\d* shot\(s\) "
            r"\(limit [1-9]\d*, \d+/[1-9]\d* removed, [1-9]\d* sims, \d+\.\d+s\): .+",
            result,
        ):
            return True
        if exit_code == 1 and (
            re.fullmatch(
                rf"FAIL level {uid} no solution within [1-9]\d* shots "
                r"\(best \d+/[1-9]\d* removed, [1-9]\d* sims, \d+\.\d+s\)",
                result,
            )
            or re.fullmatch(
                rf"FAIL level {uid} solved but only [12]★ in [1-9]\d* shots "
                r"\(3★ limit [1-9]\d*\): .+",
                result,
            )
        ):
            return False
    raise RuntimeError(f"Invalid solve result: {path}")


def save_json(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2) + "\n")
    tmp.replace(path)


def write_summary(out, entries, generation, results):
    passed = sum(r.get("failed_filter", "error") is None for r in results)
    recorded = {r["id"] for r in results}
    draws = sum(e["draw"] for e in entries if e["id"] in recorded)
    errors = sum("error" in r for r in results)
    summary = dict(
        attempted_draws=draws,
        validated=len(results) - errors,
        passed=passed,
        errors=errors,
        pass_fraction_of_draws=None if errors else passed / draws,
        pass_fraction_after_static=None if errors else passed / len(results),
        seed=generation["seed"],
        levels=results,
    )
    if generation.get("grammar") == "spread":
        mutations = sum(
            change["attempts"] for change in generation["mutations"]
            if change["id"] in recorded
        )
        proposals = draws + mutations
        summary.update(
            grammar="spread",
            mutation_attempts=mutations,
            total_proposals=proposals,
            pass_fraction_of_proposals=None if errors else passed / proposals,
        )
        if "relocate_target" in generation:
            relocation = generation["relocate_target"]
            summary["relocation_attempts"] = relocation["attempts"] if relocation["id"] in recorded else 0
    save_json(out / "benchmark.json", summary)
    return passed, draws


def sandbox_path(name=None):
    label = f"alpine-generator-v0-{os.getuid()}"
    if name is not None:
        if not re.fullmatch(SANDBOX_NAME, name):
            raise ValueError(
                "--sandbox requires 1–64 letters, digits, hyphens or underscores, "
                "starting with a letter or digit"
            )
        label += "-" + name
    return Path("/tmp/ssbox") / label


@contextmanager
def benchmark_output(out, box):
    out = out.resolve()
    parent = box.parent.resolve()
    default = sandbox_path().name
    registry = parent / f".alpine-output-locks-{os.getuid()}"
    if out == parent or out in parent.parents:
        raise ValueError("Benchmark output must be outside its sandbox")
    if out.is_relative_to(parent):
        name = out.relative_to(parent).parts[0]
        cache_name = rf"{re.escape(default)}(?:-{SANDBOX_NAME})?(?:\.lock|\.import\.log)?"
        if name == registry.name or re.fullmatch(cache_name, name):
            raise ValueError("Benchmark output overlaps a reserved sandbox or lock")
    if box.is_symlink() or (box.exists() and not box.is_dir()):
        raise ValueError("Benchmark sandbox must be a directory and not a symlink")
    if out.exists() and not out.is_dir():
        raise ValueError("Benchmark output must be a directory")
    registry.mkdir(mode=0o700, parents=True, exist_ok=True)
    if registry.is_symlink() or registry.stat().st_uid != os.getuid():
        raise ValueError("Invalid benchmark lock directory")
    # Lock canonical names in local storage, including shared ancestor names.
    # Sibling outputs can run together even on a filesystem without flock.
    with ExitStack() as locks:
        for path in [*reversed(out.parents), out]:
            key = hashlib.sha256(os.fsencode(path)).hexdigest()
            lock = locks.enter_context((registry / key).open("a"))
            mode = fcntl.LOCK_EX if path == out else fcntl.LOCK_SH
            try:
                fcntl.flock(lock, mode | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise ValueError(
                    f"Benchmark output overlaps an active run: {out}"
                ) from exc
        out.mkdir(parents=True, exist_ok=True)
        yield


def benchmark(out, entries, timeout, resume):
    box = sandbox_path()
    with benchmark_output(out, box):
        run_benchmark(out, entries, timeout, resume, box)


def measure_random_play(out, entries, completed, box, fingerprint, timeout, *, holdout=False):
    from random_play import run_random_play

    incomplete = []
    for entry in entries:
        uid = entry["id"]
        record = completed[uid]
        if record.get("failed_filter", "missing") is not None or "error" in record:
            continue
        logs = out / str(uid)
        required = record.get("required")
        stage = "F9"
        try:
            receipt = run_random_play(logs, box, uid, required, fingerprint, timeout)
            print(f"Lab {uid} {stage}: {receipt['status']}", flush=True)
            if holdout and receipt["status"] == "pass":
                stage = "F9 holdout"
                receipt = run_random_play(logs, box, uid, required, fingerprint, timeout, holdout=True)
                print(f"Lab {uid} {stage}: {receipt['status']}", flush=True)
        except RuntimeError as exc:
            incomplete.append(uid)
            print(f"Lab {uid} {stage}: incomplete ({exc})", flush=True)
    return incomplete


def run_benchmark(out, entries, timeout, resume, box, *, targeted=False, random_play=False,
                  random_play_holdout=False):
    root = Path(layout.REPO)
    parent = box.parent
    parent.mkdir(exist_ok=True)
    generation = json.loads((out / "generation.json").read_text())
    catalog = layout.load_products()
    completed = {}
    with (parent / (box.name + ".lock")).open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        fingerprint = run_fingerprint(root, out)
        manifest = out / "run.json"
        if resume and json.loads(manifest.read_text()) != fingerprint:
            raise ValueError(
                "Benchmark inputs or engine changed; use a fresh output directory"
            )
        if resume:
            requested = {e["id"] for e in entries}
            generated = {e["id"] for e in generation["levels"]}
            for result_path in out.glob("*/result.json"):
                previous = json.loads(result_path.read_text())
                if previous["id"] not in generated:
                    raise ValueError("Previously measured candidate is absent from this generation")
                if not targeted and previous["id"] not in requested:
                    raise ValueError(
                        "Requested limit excludes previously measured candidates"
                    )
                completed[previous["id"]] = previous
        save_json(manifest, fingerprint)
        recipes = {
            s["id"]: s for s in runpy.run_path(str(out / "chapter_03.py"))["LEVELS"]
        }
        subprocess.run([root / "tools/sandbox.sh", box.name, "import"], check=True)
        for index, entry in enumerate(entries):
            uid = str(entry["id"])
            name = layout.level_file_name(entry["id"])
            dest = box / "tests/gameplay/levels" / name
            shutil.copyfile(out / name, dest)
            logs = out / uid
            outcome = logs / "result.json"
            old = completed.get(entry["id"])
            cached = old is not None and "error" not in old
            long_settle = targeted or index % 20 == 0 or (old is not None and "long_settle_passed" in old)
            if cached and (not long_settle or old.get("long_settle_passed") or old["failed_filter"] == 4):
                print(f"Lab {uid}: reused completed validation", flush=True)
                continue
            logs.mkdir(exist_ok=resume)
            record = {"id": entry["id"]}

            def run(label, script, args, **overrides):
                env = {
                    k: v
                    for k, v in os.environ.items()
                    if not k.startswith(("SOLVE_", "LAB_"))
                }
                command = [
                    "godot",
                    "--headless",
                    "--path",
                    str(box),
                    "--fixed-fps",
                    "60",
                    "-s",
                    "res://" + script,
                    "--",
                    *args,
                ]
                path = logs / (label + ".log")
                with path.open("w") as log:
                    proc = subprocess.run(
                        command,
                        env=dict(env, **overrides),
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        timeout=timeout,
                    )
                output = path.read_text()
                if "SCRIPT ERROR:" in output or proc.returncode not in (0, 1):
                    raise RuntimeError(f"Godot error in {logs}/{label}.log")
                return output, proc.returncode

            def evaluate():
                stages = [] if cached else [False]
                if long_settle:
                    stages.append(True)
                    record["long_settle_passed"] = False
                for long in stages:
                    label = "settle20" if long else "settle"
                    log, exit_code = run(
                        label,
                        "tests/gameplay/test_stability.gd",
                        [uid],
                        LAB_STRICT_SETTLE="1",
                        LAB_LONG_SETTLE=str(int(long)),
                    )
                    if not stability_passed(log, exit_code, uid, logs / f"{label}.log", long=long):
                        return 4
                    if long:
                        record["long_settle_passed"] = True
                if cached:
                    record.update(old, long_settle_passed=True)
                    return old["failed_filter"]
                target = entry["target"]
                log, _ = run(
                    "profile",
                    "tools/gameplay/removal_profile.gd",
                    [uid, uid, str(target + 1)],
                )
                match = re.search(r"removed-after-shot=(\[[^\]]*\])", log)
                if not match:
                    raise RuntimeError(f"Missing profile: {logs}")
                profile = json.loads(match[1])
                record["profile"] = profile
                spec = recipes[entry["id"]]
                items = layout.build_layout(spec["layers"], catalog)
                goal = spec["goal"]
                total = layout.counting_items(spec, items, catalog)
                # Calibrate the requested count against the profile with one piece of slack.
                required = (
                    min(total - 1, profile[min(target, len(profile)) - 1])
                    if profile
                    else 0
                )
                first_crossing = (
                    next((depth for depth, count in enumerate(profile, 1) if count >= required), None)
                    if required > 0
                    else None
                )
                record["profile_calibration"] = {
                    "counting_total": total,
                    "target_depth": target,
                    "computed_required": required,
                    "first_crossing": first_crossing,
                }
                if required < 1 or profile[0] > 0.65 * required:
                    return 5
                if first_crossing is None or abs(first_crossing - target) > 1:
                    return 6
                goal["required"] = required
                if goal["type"] == "remove_percent":
                    # ceil(n * floor(100*k/n) / 100) == k for n <= 40.
                    goal["percent"] = 100 * required // total
                calibrated = layout.to_level_json(spec, items, catalog)
                if calibrated["goal"]["required"] != required:
                    raise ValueError("Percent calibration did not preserve required")
                (logs / "recipe.py").write_text(
                    "LEVELS = "
                    + pprint.pformat([spec], sort_dicts=False, width=105)
                    + "\n"
                )
                data = json.dumps(calibrated, indent=1) + "\n"
                dest.write_text(data)
                (logs / name).write_text(data)
                record["required"] = required
                proof = logs / f"solution_{uid}.json"
                try:
                    with tempfile.TemporaryDirectory(prefix=".solve-", dir=logs) as stage:
                        # The solver can report PASS without writing its proof.
                        proof.unlink(missing_ok=True)
                        log, exit_code = run(
                            "solve", "tests/gameplay/slow_solvability.gd", [uid, uid, stage]
                        )
                        passed = solve_passed(log, exit_code, uid, logs / "solve.log")
                        fresh_proof = Path(stage) / proof.name
                        if fresh_proof.is_file() and fresh_proof.stat().st_size:
                            fresh_proof.replace(proof)
                        elif passed:
                            raise RuntimeError(f"Missing fresh solve proof: {proof}")
                except OSError as exc:
                    raise RuntimeError(f"Solve artifact error in {logs}: {exc}") from exc
                if not passed:
                    return 7
                replay, _ = run(
                    "replay", "tools/gameplay/gen/replay_progress.gd", [uid, str(proof)]
                )
                line = next(
                    (s for s in replay.splitlines() if s.startswith("REPLAY ")), None
                )
                if line is None:
                    raise RuntimeError(f"Missing replay result: {logs}")
                playback = json.loads(line[7:])
                record["removed_on_replay"] = playback["removed"]
                record["three_star_replay"] = playback["won"]
                if "unfired_prefix" in playback:
                    record["unfired_prefix"] = playback["unfired_prefix"]
                if not playback["won"]:
                    return 7
                counts = [0, *playback["removed"]]
                if any(a == b == c for a, b, c in zip(counts, counts[1:], counts[2:])):
                    return 8
                return None

            try:
                record["failed_filter"] = evaluate()
            except (subprocess.TimeoutExpired, RuntimeError) as exc:
                record["error"] = str(exc)

            save_json(outcome, record)
            completed[entry["id"]] = record
            results = [completed[i] for i in sorted(completed)]
            passed, draws = write_summary(out, generation["levels"], generation, results)
            status = record.get("error") or record.get("failed_filter") or "pass"
            print(
                f"Lab {uid}: {status} ({passed}/{len(results)} passed; {draws} initial draws)",
                flush=True,
            )
        results = [completed[i] for i in sorted(completed)]
        write_summary(out, generation["levels"], generation, results)
        incomplete = []
        if random_play or random_play_holdout:
            incomplete = measure_random_play(
                out, entries, completed, box, fingerprint, timeout, holdout=random_play_holdout,
            )
        if any("error" in r for r in results):
            raise RuntimeError(f"Benchmark incomplete; see {out / 'benchmark.json'}")
        if incomplete:
            raise RuntimeError(f"Random-play screen incomplete for {incomplete}; see {out}")
