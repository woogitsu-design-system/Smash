"""Run one frozen stock profile in an isolated Linux project."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

from check_profile import PLAN_SHA, bound, plan_data, readback, require, sha


RUNNER_SHA = "013e7dea66784058f6fb002a9f2a1559427c228248c032b2768e02200995ac78"
PREPARE_SHA = "194c1ad75966a10cd1952c9fc9fd032b84b53168f967b8ea561d3af7a9007e07"
ENVIRONMENT = {"controls": {"clear_environment_prefixes": ("SOLVE_", "LAB_")}}


def stock_helpers(archive):
    bound(archive / "run_order.py", RUNNER_SHA)
    bound(archive / "prepare.py", PREPARE_SHA)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(archive))
    try:
        return runpy.run_path(str(archive / "run_order.py"))
    finally:
        sys.path.pop(0)


def preflight(repo, engine, archive, long_run):
    plan = plan_data()
    fixture = plan["fixture"]
    revision = plan["revision"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    require(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Pinned Git tree differs")
    for path, digest in plan["source_sha256"].items():
        require(sha(git("show", f"{revision}:{path}")) == digest, f"Pinned source differs: {path}")
    bound(engine, plan["engine"]["sha256"])
    reverse = bound(archive / Path(fixture["archive_path"]).name, fixture["sha256"])
    require(reverse == bound(long_run / "reverse_ground.json", fixture["sha256"]), "Long F4 fixture differs")
    terminal = json.loads(bound(long_run / "terminal.json", fixture["long_F4_receipt_sha256"]))
    reversed_lane = terminal["lanes"]["reverse_ground"]
    bound(long_run / "2-reverse_ground/stability.log", fixture["long_F4_raw_log_sha256"])
    require(terminal["status"] == "complete" and terminal["historical_comparison"] == "pass"
            and reversed_lane["exit"] == 0 and reversed_lane["metrics"]["verdict"] == "PASS"
            and reversed_lane["metrics"]["displacement_mm"] == fixture["long_F4_displacement_mm"]
            and reversed_lane["fixture_sha256"] == reversed_lane["fixture_sha256_after"] == fixture["sha256"]
            and reversed_lane["log_sha256"] == fixture["long_F4_raw_log_sha256"], "Missing sealed long F4 pass")
    items = json.loads(reverse)["products"]
    require([item["id"] for item in items[:4]] == fixture["product_prefix"], "Treatment order differs")
    return plan, reverse, stock_helpers(archive)


def measure(plan, raw, engine, project, private, out, helpers, receipt):
    target = helpers["vacancies"](project, plan["fixture"]["level"])
    argv = [str(engine), *(str(project) if arg == "<private-box>" else arg for arg in plan["controls"]["stage_arguments"])]
    log = out / "profile.log"
    receipt["profile_argv"] = argv
    installed = False
    try:
        with target.open("xb") as stream:
            installed = True
            stream.write(raw)
        receipt["fixture_sha256_before"] = sha(target.read_bytes())
        require(receipt["fixture_sha256_before"] == plan["fixture"]["sha256"], "Installed fixture differs")
        status = helpers["run_process"](argv, log, private / "profile", ENVIRONMENT,
                                        plan["controls"]["timeout_seconds"], lab=False)
        receipt.update(profile_exit=status, profile_log_sha256=sha(log.read_bytes()),
                       fixture_sha256_after=sha(target.read_bytes()))
        require(receipt["fixture_sha256_after"] == receipt["fixture_sha256_before"], "Fixture changed during profile")
        receipt["readback"] = readback(plan, raw, log.read_bytes(), status)
    finally:
        if installed:
            target.unlink(missing_ok=True)


def run(repo, engine, archive, long_run, out, private_base):
    plan, raw, helpers = preflight(repo, engine, archive, long_run)
    roots = (repo, archive, long_run, Path(__file__).resolve().parent)
    require(not any(target.is_relative_to(root) for target in (out, private_base) for root in roots),
            "Output and private base must be outside source archives")
    helpers["quiet"]()
    out.mkdir()
    receipt = dict(status="incomplete", plan_sha256=PLAN_SHA, revision=plan["revision"], tree=plan["tree"])
    try:
        (out / "reverse_ground.json").write_bytes(raw)
        with TemporaryDirectory(prefix="ss-f4-profile-", dir=private_base) as name:
            private = Path(name)
            project = private / "project"
            project.mkdir()
            helpers["export_project"](repo, plan["revision"], project)
            for path, digest in plan["source_sha256"].items():
                bound(project / path, digest)
            helpers["vacancies"](project, plan["fixture"]["level"])
            log = out / "import.log"
            status = helpers["run_process"]([str(engine), "--headless", "--path", str(project), "--import"],
                                             log, private / "import", ENVIRONMENT, 600, lab=False)
            receipt["import"] = dict(exit=status, log_sha256=sha(log.read_bytes()))
            require(status == 0 and (project / ".godot/imported").is_dir(), "Private project failed to import")
            helpers["check_output_errors"](log.read_text(encoding="utf-8").splitlines())
            baseline = helpers["snapshot"](project)
            for path, digest in plan["source_sha256"].items():
                require(baseline.get(path) == digest, f"Imported project source differs: {path}")
            try:
                measure(plan, raw, engine, project, private, out, helpers, receipt)
            finally:
                receipt["project_unchanged_after_import"] = helpers["snapshot"](project) == baseline
            require(receipt["project_unchanged_after_import"], "Private project changed beyond the temporary fixture")
            receipt["status"] = "complete"
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        receipt.update(error=str(error))
    helpers["write_json"](out / "terminal.json", receipt)
    return 0 if receipt["status"] == "complete" else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--short-archive", type=Path, required=True)
    parser.add_argument("--long-run", type=Path, required=True)
    parser.add_argument("--out", type=Path, help="fresh receipt directory, omit for offline preflight")
    parser.add_argument("--private-base", type=Path, default=Path("/dev/shm"))
    args = parser.parse_args()
    inputs = tuple(path.resolve() for path in (args.repo, args.engine, args.short_archive, args.long_run))
    try:
        if args.out is not None:
            return run(*inputs, args.out.resolve(), args.private_base.resolve())
        plan, raw, _ = preflight(*inputs)
        print(json.dumps(dict(plan_sha256=PLAN_SHA, revision=plan["revision"], fixture_sha256=sha(raw)), indent=2))
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
