"""Run the frozen four-lane stock F4 insertion-order comparison in a private Linux project."""

import argparse
from decimal import Decimal
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from prepare import BENCHMARK, BENCHMARK_SHA256, PLAN_SHA256, prepare, require, sha


RUNTIME = ("assets", "data", "i18n", "scenes", "scripts", "shaders", "tests", "tools", "project.godot")
CLEANUP = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")
VERDICT = re.compile(
    r"(PASS|FAIL) level (\d+) stability: (\d+) objects, (\d+\.\d) s, "
    r"max move h=(\d+\.\d) mm v=(\d+\.\d) mm, max tilt (\d+\.\d{2}) deg, "
    r"removed=(\d+) damaged=(\d+) state=([A-Z_]+)(?:  worst=(.*))?"
)
NEUTRAL = dict(displacement_mm="10.36", h_mm="10.3", v_mm="1.1", tilt_degrees="0.32",
               removed_or_missing=0, damaged=0, state="READY", verdict="FAIL", worst="p19(soda_blue)")


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def quiet():
    for path in Path("/proc").glob("[0-9]*/exe"):
        try:
            executable_name = Path(os.readlink(path)).name.lower()
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            continue
        require(not executable_name.startswith("godot"), f"Another Godot process exists: {path.parent.name}")


def snapshot(project):
    return {str(path.relative_to(project)): sha(path.read_bytes())
            for root in RUNTIME for path in trees(project / root)}


def trees(path):
    if path.is_file():
        return [path]
    return sorted(item for item in path.rglob("*") if item.is_file())


def export_project(repo, revision, project):
    command = ["git", "-C", str(repo), "archive", revision, *RUNTIME]
    with subprocess.Popen(command, stdout=subprocess.PIPE) as archive:
        unpack = subprocess.run(["tar", "-xf", "-", "-C", str(project)], stdin=archive.stdout)
        archive.stdout.close()
        require(unpack.returncode == 0 and archive.wait() == 0, "Pinned Git export failed")


def run_process(command, log, private, plan, timeout, *, lab):
    quiet()
    stripped = (*plan["controls"]["clear_environment_prefixes"], "SS_", "UI_", "SNACK_", "GODOT_")
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(stripped) and key != "PROFILE_LEFT"}
    for kind in ("DATA", "CONFIG", "CACHE"):
        home = private / kind.lower()
        home.mkdir(parents=True)
        env[f"XDG_{kind}_HOME"] = str(home)
    if lab:
        env.update(plan["controls"]["extra_environment"])
    env["LC_ALL"] = "C"
    with log.open("xb") as stream:
        try:
            return subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT,
                                  timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            return "timeout"


def check_output_errors(lines):
    errors = [line for line in lines if line.startswith(("ERROR:", "SCRIPT ERROR:", "Parse Error"))
              and not CLEANUP.fullmatch(line)]
    require(not errors, f"Native error: {errors[0] if errors else ''}")


def parse_stage(log, status, plan):
    require(status in (0, 1), f"Invalid native stability exit: {status}")
    lines = log.splitlines()
    check_output_errors(lines)
    require([line for line in lines if line.startswith("Godot Engine ")]
            == [f"Godot Engine v{plan['engine']['version']} - https://godotengine.org"],
            "Unexpected native engine banner")
    level = str(plan["fixture"]["level"])
    labs = [line for line in lines if line.startswith("LAB level ")]
    measure = re.fullmatch(rf"LAB level {level} max displacement (\d+\.\d{{2}}) mm", labs[0]) if len(labs) == 1 else None
    require(measure is not None, "Missing or invalid strict endpoint")
    rows = [line for line in lines if line.startswith(("PASS level ", "FAIL level "))]
    row = VERDICT.fullmatch(rows[0]) if len(rows) == 1 else None
    require(row is not None, "Missing or invalid stability verdict")
    verdict, uid, objects, seconds, h, v, tilt, removed, damaged, state, worst = row.groups()
    require((uid, int(objects), seconds) == (level, plan["fixture"]["objects"], plan["controls"]["duration_label_seconds"]),
            "Unexpected endpoint fixture or duration")
    require((status == 0 and verdict == "PASS" and (removed, damaged, state, worst) == ("0", "0", "READY", None))
            or (status == 1 and verdict == "FAIL" and worst is not None), "Verdict contradicts native exit or fields")
    require([line for line in lines if line.startswith("stability:")] == [f"stability: 1 level(s), {status} failure(s)"],
            "Missing or contradictory native footer")
    return dict(displacement_mm=measure[1], h_mm=h, v_mm=v, tilt_degrees=tilt,
                removed_or_missing=int(removed), damaged=int(damaged), state=state, verdict=verdict, worst=worst)


def vacancies(project, level):
    target = project / "tests/gameplay/levels" / f"level_{level}.json"
    campaign = project / "data/levels" / target.name
    for path in (target, campaign):
        require(not path.exists() and not path.is_symlink(), f"Fixture path is occupied: {path}")
    rows = json.loads((campaign.parent / "index.json").read_bytes())["levels"]
    require(all(type(row["id"]) is int and row["id"] != level for row in rows), "Unexpected campaign index IDs")
    return target


def run_case(engine, plan, project, private, lane, arm, raw):
    lane.mkdir()
    target = vacancies(project, plan["fixture"]["level"])
    log = lane / "stability.log"
    command = [str(engine), *(str(project) if arg == "<private-box>" else arg for arg in plan["controls"]["stage_arguments"])]
    receipt = {"arm": arm, "argv": command, "fixture_sha256": sha(raw), "status": "incomplete"}
    installed = False
    try:
        with target.open("xb") as stream:
            installed = True
            stream.write(raw)
        require(target.read_bytes() == raw, "Installed fixture bytes differ")
        status = run_process(command, log, private / lane.name, plan, plan["controls"]["timeout_seconds"], lab=True)
        receipt.update(exit=status, log_sha256=sha(log.read_bytes()))
        receipt["fixture_sha256_after"] = sha(target.read_bytes())
        require(receipt["fixture_sha256_after"] == receipt["fixture_sha256"], "Installed fixture changed inside the native run")
        receipt["metrics"] = parse_stage(log.read_text(encoding="utf-8"), status, plan)
        require(arm != "neutral" or receipt["metrics"] == NEUTRAL, "Neutral did not reproduce archived endpoint")
        receipt["status"] = "complete"
    finally:
        if installed:
            target.unlink(missing_ok=True)
        write_json(lane / "receipt.json", receipt)
    return receipt["metrics"]


def classify(pairs):
    deltas = [Decimal(row["reverse_ground"]["displacement_mm"]) - Decimal(row["neutral"]["displacement_mm"]) for row in pairs]
    if all(delta == 0 for delta in deltas):
        change = "none_detected_at_printed_precision"
    elif all(delta < 0 for delta in deltas) or all(delta > 0 for delta in deltas):
        change = "repeatable_direction"
    else:
        change = "mixed_or_unreplicated"
    return dict(paired_deltas_mm=[format(delta, ".2f") for delta in deltas], displacement_change=change,
                both_reverse_ground_pass=all(row["reverse_ground"]["verdict"] == "PASS" for row in pairs))


def run_study(repo, engine, out, private_base):
    plan, fixtures = prepare(repo, engine)
    quiet()
    out.mkdir()
    summary = dict(status="incomplete", plan_sha256=PLAN_SHA256, revision=plan["revision"], pairs=[])
    try:
        for arm, raw in fixtures.items():
            (out / f"{arm}.json").write_bytes(raw)
        with TemporaryDirectory(prefix="ss-f4-order-", dir=private_base) as name:
            private = Path(name)
            project = private / "project"
            project.mkdir()
            export_project(repo, plan["revision"], project)
            expected = {**plan["source_sha256"], BENCHMARK: BENCHMARK_SHA256}
            for path, digest in expected.items():
                require(sha((project / path).read_bytes()) == digest, f"Private copy source differs: {path}")
            vacancies(project, plan["fixture"]["level"])
            import_log = out / "import.log"
            status = run_process([str(engine), "--headless", "--path", str(project), "--import"],
                                 import_log, private / "import", plan, 600, lab=False)
            summary["import"] = dict(exit=status, log_sha256=sha(import_log.read_bytes()))
            require(status == 0 and (project / ".godot/imported").is_dir(), "Private project failed to import")
            check_output_errors(import_log.read_text(encoding="utf-8").splitlines())
            baseline = snapshot(project)
            for path, digest in expected.items():
                require(baseline.get(path) == digest, f"Imported project source differs: {path}")
            try:
                for pair_index, order in enumerate(plan["controls"]["fixed_pairs"], 1):
                    pair = {}
                    summary["pairs"].append(pair)
                    for stage_index, arm in enumerate(order, 1):
                        lane = out / f"{pair_index}-{stage_index}-{arm}"
                        pair[arm] = run_case(engine, plan, project, private, lane, arm, fixtures[arm])
                        require(snapshot(project) == baseline, "Private project changed beyond the temporary fixture")
                summary.update(classify(summary["pairs"]))
                summary["status"] = "complete"
            finally:
                summary["project_unchanged_after_import"] = snapshot(project) == baseline
    except (OSError, ValueError, UnicodeError, subprocess.SubprocessError) as error:
        summary["error"] = str(error)
        summary["status"] = "incomplete"
    write_json(out / "terminal.json", summary)
    return 0 if summary["status"] == "complete" else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="fresh receipt directory outside the private project")
    parser.add_argument("--private-base", type=Path, default=Path("/dev/shm"))
    args = parser.parse_args()
    try:
        return run_study(args.repo.resolve(), args.engine.resolve(), args.out.resolve(), args.private_base.resolve())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
