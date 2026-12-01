"""Run only the five case-paired stock endpoint comparisons."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile


STUDY = Path(__file__).resolve().parent
REPO = STUDY.parent / "Snack-smash"
PLAN_SHA = "64fcc7e773c1f5bea219f05a9ba3e4113f5fd5f18f6e82c99f292fe9b72449c7"
INPUTS_SHA = "6b55dfe7603a24a255e5fb5580a7368df9b5b7da383b2494178ace4161ffa104"
SCRIPT = "tests/gameplay/test_stability.gd"
LEVEL_DIR = Path("tests/gameplay/levels")
INDEX = Path("data/levels/index.json")
ENDPOINT = re.compile(r"LAB level (\d+) max displacement (\d+\.\d{2}) mm")
VERDICT = re.compile(
    r"(PASS|FAIL) level (\d+) stability: (\d+) objects, (\d+\.\d) s, "
    r"max move h=(\d+\.\d) mm v=(\d+\.\d) mm, max tilt (\d+\.\d{2}) deg, "
    r"removed=(\d+) damaged=(\d+) state=(\S+)(?:  worst=(.*))?"
)
CLEANUP = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_write(path, value):
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps(value, indent=2) + "\n")
    pending.replace(path)


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", str(REPO), *args])


def empty_godot_window():
    active = []
    for process in Path("/proc").glob("[0-9]*"):
        try:
            name = (process / "comm").read_text().strip().lower()
            state = (process / "stat").read_text().rpartition(") ")[2].split()[0]
        except (FileNotFoundError, ProcessLookupError, IndexError):
            continue
        if name.startswith("godot") and state not in {"Z", "X"}:
            active.append(int(process.name))
    need(not active, f"Local Godot already active: {sorted(active)}")


def pinned_inputs():
    path = STUDY / "inputs.sha256"
    need(sha(path) == INPUTS_SHA, "Original input manifest changed")
    pins = {}
    for line in path.read_text().splitlines():
        digest, filename = line.split(maxsplit=1)
        file = Path(filename)
        need(file not in pins and sha(file) == digest, f"Pinned input changed: {file}")
        pins[file] = digest
    return pins


def verify_cache(plan, index_sha):
    box = Path(plan["sandbox"])
    need((box / ".godot/imported").is_dir(), "Private project is not imported")
    need(sha(box / INDEX) == index_sha, "Private campaign index changed")
    level_ids = {row["id"] for row in json.loads((box / INDEX).read_bytes())["levels"]}
    selected = {case["level"] for case in plan["cases"]}
    need(not selected & level_ids, "A selected lab ID is registered in the campaign")
    names = {LEVEL_DIR / f"level_{level}.json" for level in selected}
    for path in names:
        private_fixture = box / path
        shadow = box / "data/levels" / path.name
        need(not shadow.exists() and not shadow.is_symlink(), f"Campaign file shadows {path.name}")
        need(not private_fixture.is_symlink() and (not private_fixture.exists() or private_fixture.is_file()),
             f"Private fixture is not a regular file: {private_fixture}")
    verified = 0
    for name in git("ls-files", "-z").decode().split("\0"):
        path = Path(name)
        if not name or path.parts[0] == "docs" or path.suffix == ".import" or path in names:
            continue
        need((box / path).is_file() and sha(box / path) == sha(REPO / path), f"Private file differs: {path}")
        verified += 1
    return verified


def verify(plan, pins):
    known = plan["launch_revision"]
    need(git("rev-parse", "HEAD").decode().strip() == git("rev-parse", "origin/main").decode().strip() == known,
         "Use the pinned main checkout and origin/main")
    need(not git("status", "--porcelain"), "Source checkout is dirty")
    need(not git("diff", "--name-only", plan["source_revision"], known, "--", ".", ":!docs"),
         "Pinned launch commit differs beyond docs")
    engine = Path(plan["engine"])
    need(os.access(engine, os.X_OK) and sha(engine) == pins[engine], "Pinned Godot binary is unavailable")
    empty_godot_window()
    return verify_cache(plan, pins[REPO / INDEX])


def write_fixture(source, target):
    fd, filename = tempfile.mkstemp(dir=target.parent, prefix=".late-settle-")
    os.close(fd)
    temporary = Path(filename)
    try:
        shutil.copy2(source, temporary)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


@contextmanager
def install_fixture(case_dir, source, target, expected):
    previous = case_dir / "previous-fixture.json"
    original = sha(target) if target.exists() else None
    if original is not None:
        shutil.copy2(target, previous)
        need(sha(previous) == original, "Could not preserve the previous fixture")
    json_write(case_dir / "fixture.json", {
        "source": str(source), "path": str(target), "installed_sha256": expected,
        "previous_sha256": original, "restored": False,
    })
    try:
        write_fixture(source, target)
        need(sha(target) == expected, "Installed fixture differs")
        yield
    finally:
        if original is None:
            target.unlink(missing_ok=True)
            restored = not target.exists() and not target.is_symlink()
        else:
            write_fixture(previous, target)
            restored = sha(target) == original
        path = case_dir / "fixture.json"
        identity = json.loads(path.read_bytes())
        identity["restored"] = restored
        json_write(path, identity)
        need(restored, f"Could not restore pre-run fixture state at {target}")


def parse_log(text, status, engine, level, ticks, objects):
    need(status in {0, 1}, f"Nonterminal process exit: {status}")
    lines = text.splitlines()
    for line in lines:
        if line.startswith(("ERROR:", "SCRIPT ERROR:", "Parse Error")):
            need(CLEANUP.fullmatch(line) is not None, f"Native error: {line}")
    banners = [line for line in lines if line.startswith("Godot Engine ")]
    need(len(banners) == 1 and banners[0].startswith(f"Godot Engine v{engine} - "), "Unexpected native engine banner")
    endpoints = [ENDPOINT.fullmatch(line) for line in lines if line.startswith("LAB ")]
    need(len(endpoints) == 1 and endpoints[0] is not None, "Missing or malformed strict endpoint")
    measured_id, mm = endpoints[0].groups()
    verdicts = [VERDICT.fullmatch(line) for line in lines if line.startswith(("PASS ", "FAIL "))]
    need(len(verdicts) == 1 and verdicts[0] is not None, "Missing or malformed stability verdict")
    verdict, result_id, object_count, seconds, h, v, tilt, removed, damage, state, worst = verdicts[0].groups()
    need(measured_id == result_id == str(level) and int(object_count) == objects
         and seconds == f"{ticks / 60:.1f}", "Unexpected fixture or sample duration")
    need(verdict == ("PASS" if status == 0 else "FAIL"), "Verdict contradicts exit status")
    counts = [line for line in lines if line.startswith("stability:")]
    need(counts == [f"stability: 1 level(s), {status} failure(s)"], "Missing or contradictory test count")
    return {
        "status": verdict.lower(), "displacement_mm": mm, "horizontal_mm": h, "vertical_mm": v,
        "tilt_degrees": tilt, "removed_or_missing": int(removed), "damaged": int(damage),
        "flow_state": state, "worst_component_item": worst,
    }


def run_endpoint(plan, case, case_dir, ticks, target, digest, objects):
    empty_godot_window()
    need(sha(target) == digest, "Private fixture changed before launch")
    level = case["level"]
    label = "short" if ticks == 210 else "long"
    log = case_dir / f"{label}.log"
    override = {"LAB_STRICT_SETTLE": "1", "LAB_LONG_SETTLE": str(int(ticks == 1200))}
    env = {k: v for k, v in os.environ.items() if not k.startswith(("SOLVE_", "LAB_"))}
    command = [
        plan["engine"], "--headless", "--path", plan["sandbox"], "--fixed-fps", str(plan["fixed_fps"]),
        "-s", "res://" + SCRIPT, "--", str(level),
    ]
    row = {
        "seed": case["seed"], "level": level, "ticks": ticks, "fixture_sha256": digest,
        "argv": command, "environment": override, "status": "incomplete", "exit": None,
    }
    try:
        with log.open("x") as stream:
            try:
                result = subprocess.run(command, env=env | override, timeout=plan["timeout_s"],
                                        stdout=stream, stderr=subprocess.STDOUT)
                row["exit"] = result.returncode
            except subprocess.TimeoutExpired:
                row["exit"] = "timeout"
        need(sha(target) == digest, "Private fixture changed during native test")
        row.update(parse_log(log.read_text(), row["exit"], plan["engine_version"], level, ticks, objects))
        if label == "short":
            row["archive_match"] = all(row[key] == value for key, value in case["archived_short"].items())
    except (OSError, ValueError) as error:
        row["error"] = str(error)
    except KeyboardInterrupt:
        row["error"] = "Interrupted during native test"
        raise
    finally:
        if log.is_file():
            row["log_sha256"] = sha(log)
        json_write(case_dir / f"{label}.json", row)
    return row


def run(plan, pins, verified):
    output = STUDY / "stock-run-1"
    output.mkdir()
    summary = {
        "status": "incomplete", "plan_sha256": PLAN_SHA, "source_revision": plan["source_revision"],
        "launch_revision": plan["launch_revision"], "private_files_verified": verified, "cases": [],
    }
    try:
        for i, case in enumerate(plan["cases"], 1):
            level = case["level"]
            case_dir = output / f"{i:02d}-{case['seed']}-{level}"
            case_dir.mkdir()
            source = Path(case["fixture"])
            target = Path(plan["sandbox"]) / LEVEL_DIR / f"level_{level}.json"
            fixture = json.loads(source.read_bytes())
            need(fixture["id"] == level, "Frozen fixture ID mismatch")
            rows = []
            summary["cases"].append({"seed": case["seed"], "level": level, "endpoints": rows})
            with install_fixture(case_dir, source, target, pins[source]):
                for ticks in case["order"]:
                    rows.append(run_endpoint(plan, case, case_dir, ticks, target, pins[source], len(fixture["products"])))
            json_write(output / "summary.json", summary)
        empty_godot_window()
        verify_cache(plan, pins[REPO / INDEX])
        if all(row["status"] in {"pass", "fail"} for case in summary["cases"] for row in case["endpoints"]):
            summary["status"] = "complete"
    except (OSError, ValueError, KeyboardInterrupt) as error:
        summary["error"] = str(error) or "Interrupted"
        raise
    finally:
        json_write(output / "summary.json", summary)
    return 0 if summary["status"] == "complete" else 2


def interrupted(_signal, _frame):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight", "run"))
    args = parser.parse_args()
    try:
        plan_file = STUDY / "stock-plan.json"
        need(sha(plan_file) == PLAN_SHA, "Stock plan changed")
        plan = json.loads(plan_file.read_bytes())
        pins = pinned_inputs()
        lockfile = Path(plan["sandbox"]).with_suffix(".lock")
        with lockfile.open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            verified = verify(plan, pins)
            print(f"Preflight passed: {len(pins)} pins, {verified} private files, no local Godot", flush=True)
            if args.action == "run":
                signal.signal(signal.SIGTERM, interrupted)
                raise SystemExit(run(plan, pins, verified))
    except (OSError, ValueError, subprocess.SubprocessError, KeyboardInterrupt) as error:
        parser.exit(2, f"Late-settle stock launcher: {error or 'interrupted'}\n")


if __name__ == "__main__":
    main()
