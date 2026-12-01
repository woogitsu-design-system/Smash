"""One diagnostic profile on the original order of 41/9105, or offline readback."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


PLAN = Path(__file__).with_name("plan.json")
PLAN_SHA = "13d85eeb8c90107dec56bda7f57e5ba0576d32861b8e3c9aec0ad8a754c63037"
PROFILE_HELPERS = {
    "check_profile.py": "f32ca201a3a0baff34d6f1080f6a3ab24215e9a4298daf1c010c99f2a63bd6cd",
    "run_profile.py": "08d45423fdf431fc34f146234aabf6816a901328bd52a14e8af0e2d8968c149d",
}
SCOPE = "diagnostic_after_F4_rejection"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(path, digest):
    raw = path.read_bytes()
    need(sha(raw) == digest, f"Hash differs: {path}")
    return raw


def preflight(repo, engine, short_archive, long_run, prior_plan, prior_run):
    plan = json.loads(exact(PLAN, PLAN_SHA))
    fixture, prior = plan["fixture"], plan["prior"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    revision = plan["revision"]
    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Pinned Git tree differs")
    for path, digest in plan["source_sha256"].items():
        need(sha(git("show", f"{revision}:{path}")) == digest, f"Pinned source differs: {path}")
    exact(engine, plan["engine"]["sha256"])
    neutral = git("show", f"{revision}:{fixture['archive_path']}")
    need(neutral == exact(long_run / "neutral.json", fixture["sha256"]), "Original fixture bytes differ")
    long = json.loads(exact(long_run / "terminal.json", prior["original_F4_long_terminal_sha256"]))
    exact(long_run / "1-neutral/stability.log", prior["original_F4_long_log_sha256"])
    original_lane = long["lanes"]["neutral"]
    need(long["status"] == "complete" and long["neutral_matches_historical_long"]
         and original_lane["metrics"]["verdict"] == "FAIL" and original_lane["exit"] == 1
         and original_lane["metrics"]["displacement_mm"] == prior["original_F4_short_and_long_mm"]
         and original_lane["fixture_sha256"] == original_lane["fixture_sha256_after"] == fixture["sha256"]
         and original_lane["log_sha256"] == prior["original_F4_long_log_sha256"], "Missing original-order F4 rejection")

    prior_plan_json = json.loads(exact(prior_plan / "plan.json", prior["reversal_profile_plan_sha256"]))
    reverse = exact(prior_run / "reverse_ground.json", prior["reversal_fixture_sha256"])
    need(reverse == exact(short_archive / "reverse_ground.json", prior["reversal_fixture_sha256"]),
         "Short and profiled reversal differ")
    counterpart = json.loads(neutral)
    products = counterpart["products"]
    need([item["id"] for item in products[:4]] == fixture["product_prefix"], "Original product order differs")
    products[0], products[2] = products[2], products[0]
    need(counterpart == json.loads(reverse), "Reversal changes authored fields beyond the two array slots")

    for path, digest in PROFILE_HELPERS.items():
        exact(prior_plan / path, digest)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(prior_plan))
    try:
        profile = runpy.run_path(str(prior_plan / "run_profile.py"))
    finally:
        sys.path.pop(0)
    prior_log = exact(prior_run / "profile.log", prior["reversal_profile_log_sha256"])
    prior_terminal = json.loads(exact(prior_run / "terminal.json", prior["reversal_profile_terminal_sha256"]))
    need(prior_terminal["status"] == "complete" and prior_terminal["revision"] == revision
         and prior_terminal["project_unchanged_after_import"] is True
         and prior_terminal["fixture_sha256_before"] == prior_terminal["fixture_sha256_after"] == sha(reverse)
         and prior_terminal["profile_log_sha256"] == sha(prior_log), "Prior reversal receipt differs")
    reversal_result = profile["readback"](prior_plan_json, reverse, prior_log, prior_terminal["profile_exit"])
    pinned = {"counts": "profile", "simulations": "simulations", "required": "required",
              "opening_removals": "first_shot", "failed_filter": "diagnostic_gate"}
    need(reversal_result == prior_terminal["readback"]
         and all(reversal_result[key] == prior[f"reversal_{alias}"] for key, alias in pinned.items()),
         "Measured reversal no longer matches pinned readback")
    return plan, neutral, reversal_result, profile, profile["stock_helpers"](short_archive)


def compare(original, reversal):
    left, right = original["opening_removals"], reversal["opening_removals"]
    common_q = reversal["required"]
    limit = (13 * common_q) // 20

    def diagnostic_fields(row):
        return {("diagnostic_failed_filter" if key == "failed_filter" else key): value for key, value in row.items()}

    return {
        "scope": SCOPE,
        "official_failed_filter": {"original": 4, "reverse_ground": 5},
        "diagnostic_profile": {"original": diagnostic_fields(original), "reverse_ground": diagnostic_fields(reversal)},
        "original_minus_reversal_opening": left - right if left is not None else None,
        "common_q": common_q,
        "common_opening_max_integer": limit,
        "common_opening_check": {"original": left <= limit if left is not None else None, "reverse_ground": right <= limit},
        "original_minus_reversal_counts_at_shared_depths": [a - b for a, b in zip(original["counts"], reversal["counts"])],
    }


def run(inputs, environment, out, private_base):
    plan, raw, reversal, profile, helpers = environment
    roots = (inputs[0], *inputs[2:], PLAN.parent)
    need(not any(path.is_relative_to(root) for path in (out, private_base) for root in roots),
         "Output and private base must be outside source archives")
    helpers["quiet"]()
    out.mkdir()
    receipt = dict(status="incomplete", scope=SCOPE, plan_sha256=PLAN_SHA,
                   revision=plan["revision"], tree=plan["tree"], official_original_failed_filter=4)
    try:
        (out / "neutral.json").write_bytes(raw)
        with TemporaryDirectory(prefix="ss-f4-neutral-profile-", dir=private_base) as name:
            private = Path(name)
            project = private / "project"
            project.mkdir()
            helpers["export_project"](inputs[0], plan["revision"], project)
            for path, digest in plan["source_sha256"].items():
                exact(project / path, digest)
            helpers["vacancies"](project, plan["fixture"]["level"])
            log = out / "import.log"
            status = helpers["run_process"]([str(inputs[1]), "--headless", "--path", str(project), "--import"],
                                            log, private / "import", profile["ENVIRONMENT"], 600, lab=False)
            receipt["import"] = dict(exit=status, log_sha256=sha(log.read_bytes()))
            need(status == 0 and (project / ".godot/imported").is_dir(), "Private project failed to import")
            helpers["check_output_errors"](log.read_text(encoding="utf-8").splitlines())
            baseline = helpers["snapshot"](project)
            for path, digest in plan["source_sha256"].items():
                need(baseline.get(path) == digest, f"Imported project source differs: {path}")
            native = {}
            try:
                profile["measure"](plan, raw, inputs[1], project, private, out, helpers, native)
            finally:
                original = native.pop("readback", None)
                receipt.update(native, project_unchanged_after_import=helpers["snapshot"](project) == baseline)
            need(receipt["project_unchanged_after_import"], "Private project changed beyond the temporary fixture")
            receipt["comparison"] = compare(original, reversal)
            receipt["status"] = "complete"
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        receipt.update(error=str(error))
    helpers["write_json"](out / "terminal.json", receipt)
    return 0 if receipt["status"] == "complete" else 2


def check_run(environment, source):
    plan, raw, reversal, profile, _ = environment
    terminal = json.loads((source / "terminal.json").read_bytes())
    need(terminal["status"] == "complete" and terminal["scope"] == SCOPE
         and terminal["plan_sha256"] == PLAN_SHA and terminal["revision"] == plan["revision"]
         and terminal["tree"] == plan["tree"] and terminal["official_original_failed_filter"] == 4
         and terminal["project_unchanged_after_import"] is True, "Diagnostic terminal metadata or cleanup differs")
    need(terminal["import"] == {"exit": 0, "log_sha256": sha((source / "import.log").read_bytes())}
         and terminal["fixture_sha256_before"] == terminal["fixture_sha256_after"] == sha(raw)
         and raw == (source / "neutral.json").read_bytes(), "Diagnostic import or fixture evidence differs")
    argv = terminal["profile_argv"]
    need(len(argv) == len(plan["controls"]["stage_arguments"]) + 1
         and argv[1:] == [argv[3] if arg == "<private-box>" else arg for arg in plan["controls"]["stage_arguments"]],
         "Diagnostic native arguments differ")
    log_raw = exact(source / "profile.log", terminal["profile_log_sha256"])
    result = compare(profile["readback"](plan, raw, log_raw, terminal["profile_exit"]), reversal)
    need(result == terminal["comparison"], "Diagnostic terminal comparison differs")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    keys = ("repo", "engine", "short-archive", "long-run", "prior-plan", "prior-run")
    for key in keys:
        parser.add_argument("--" + key, type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--out", type=Path, help="fresh native receipt directory; omit for offline preflight")
    mode.add_argument("--check-run", type=Path, help="verify a complete native run offline")
    parser.add_argument("--private-base", type=Path, default=Path("/dev/shm"))
    args = parser.parse_args()
    inputs = tuple(getattr(args, key.replace("-", "_")).resolve() for key in keys)
    try:
        environment = preflight(*inputs)
        if args.out:
            return run(inputs, environment, args.out.resolve(), args.private_base.resolve())
        if args.check_run:
            result = check_run(environment, args.check_run.resolve())
        else:
            plan, raw, _, _, _ = environment
            result = dict(scope=SCOPE, plan_sha256=PLAN_SHA, revision=plan["revision"],
                          fixture_sha256=sha(raw), official_original_failed_filter=4)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
