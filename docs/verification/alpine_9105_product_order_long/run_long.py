"""Run the frozen 41/9105 long stock settle comparison in a private project."""

import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


PLAN = Path(__file__).with_name("plan.json")
PLAN_SHA256 = "d0c9e0198cff32baf458b6dc15a473c118dfacf7721d13dd405f390908d205dd"
NEUTRAL_KEYS = {"worst": "worst_component_item"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def chain_sha(raw):
    return sha256(raw).hexdigest()


def bound(path, digest):
    raw = path.read_bytes()
    require(chain_sha(raw) == digest, f"Hash differs: {path}")
    return raw


def git(repo, *args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])


def sealed_inputs(repo, engine, short_archive):
    plan = json.loads(bound(PLAN, PLAN_SHA256))
    revision = plan["revision"]
    require(git(repo, "rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"],
            "Pinned source tree differs")
    for path, digest in plan["source_sha256"].items():
        require(chain_sha(git(repo, "show", f"{revision}:{path}")) == digest, f"Stock source differs: {path}")
    bound(engine, plan["engine"]["sha256"])
    short = plan["prior_short"]
    prior = {}
    for name, digest in short["archive_sha256"].items():
        path = short_archive / name
        if name == "SHA256SUMS" and chain_sha(path.read_bytes()) != digest:
            path = path.with_name("SHA256SUMS.initial")
        prior[name] = bound(path, digest)
    prior_plan = json.loads(prior["plan.json"])
    prior_ledger = json.loads(prior["ledger.json"])
    prior_terminal = json.loads(prior["terminal.json"])
    require(prior_plan["revision"] == prior_ledger["revision"] == prior_terminal["revision"] == short["revision"]
            and prior_terminal["status"] == "complete", "Prior short comparison identity differs")
    for arm in ("neutral", "reverse_ground"):
        require([pair[arm]["displacement_mm"] for pair in prior_terminal["pairs"]] == short[f"{arm}_mm"]
                and [pair[arm]["verdict"] for pair in prior_terminal["pairs"]] == short[f"{arm}_verdicts"],
                f"Prior short readback differs: {arm}")
    fixture = plan["fixture"]
    neutral = git(repo, "show", f"{revision}:{fixture['neutral_repo_path']}")
    require(chain_sha(neutral) == fixture["neutral_sha256"], "Neutral fixture differs")
    reverse = bound(short_archive / fixture["reverse_ground_archive_file"], fixture["reverse_ground_sha256"])
    normalized = json.loads(neutral)
    products = normalized["products"]
    require(len(products) == fixture["objects"] and [products[i]["id"] for i in (0, 2)] == ["p01", "p03"],
            "Neutral product order differs")
    products[0], products[2] = products[2], products[0]
    require(normalized == json.loads(reverse), "Treatment changed authored fields")
    raw_history = git(repo, "show", f"{revision}:{fixture['historical_ledger_repo_path']}")
    require(chain_sha(raw_history) == fixture["historical_ledger_sha256"], "Historical long ledger differs")
    history = next(row for row in json.loads(raw_history)["cases"]
                   if (row["seed"], row["level"]) == (fixture["seed"], fixture["level"]))
    require(history["fixture_sha256"] == fixture["neutral_sha256"], "Historical long fixture differs")
    endpoint = next(row for row in history["endpoints"] if row["ticks"] == plan["controls"]["ticks"])
    return plan, {"neutral": neutral, "reverse_ground": reverse}, endpoint, prior_ledger


def stock_helpers(short_archive, ledger):
    prepare = short_archive / "prepare.py"
    runner = short_archive / "run_order.py"
    bound(prepare, ledger["transformer_sha256"])
    bound(runner, ledger["runner_sha256"])
    # The pinned #118 module imports its sibling, no native command runs on import.
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(short_archive))
    try:
        return runpy.run_path(str(runner))
    finally:
        sys.path.pop(0)


def run_lane(engine, plan, project, private, lane, arm, raw, helpers):
    lane.mkdir()
    target = helpers["vacancies"](project, plan["fixture"]["level"])
    log = lane / "stability.log"
    command = [str(engine), *(str(project) if arg == "<private-box>" else arg
                              for arg in plan["controls"]["stage_arguments"])]
    receipt = {"arm": arm, "argv": command, "fixture_sha256": chain_sha(raw), "status": "incomplete"}
    installed = False
    try:
        with target.open("xb") as stream:
            installed = True
            stream.write(raw)
        require(target.read_bytes() == raw, "Installed fixture differs")
        status = helpers["run_process"](command, log, private / lane.name, plan,
                                        plan["controls"]["timeout_seconds"], lab=True)
        receipt.update(exit=status, log_sha256=chain_sha(log.read_bytes()),
                       fixture_sha256_after=chain_sha(target.read_bytes()))
        require(receipt["fixture_sha256_after"] == receipt["fixture_sha256"], "Fixture changed inside native process")
        receipt["metrics"] = helpers["parse_stage"](log.read_text(encoding="utf-8"), status, plan)
        receipt["status"] = "complete"
    finally:
        try:
            if installed:
                target.unlink(missing_ok=True)
        finally:
            helpers["write_json"](lane / "receipt.json", receipt)
    return receipt


def compare(lanes, plan, endpoint):
    neutral = lanes["neutral"]["metrics"]
    reverse = lanes["reverse_ground"]["metrics"]
    historical_match = {NEUTRAL_KEYS.get(key, key): value for key, value in neutral.items()} == plan["readout"]["neutral_expected"]
    return {
        "neutral_matches_historical_long": historical_match,
        "neutral_log_matches_historical_long": lanes["neutral"]["log_sha256"] == endpoint["log_sha256"],
        "reverse_minus_neutral_mm": format(Decimal(reverse["displacement_mm"]) - Decimal(neutral["displacement_mm"]), ".2f"),
        "historical_comparison": reverse["verdict"].lower() if historical_match else "indeterminate",
    }


def run_study(repo, engine, short_archive, out, private_base):
    plan, fixtures, endpoint, prior_ledger = sealed_inputs(repo, engine, short_archive)
    helpers = stock_helpers(short_archive, prior_ledger)
    read_only_roots = (repo, short_archive, PLAN.parent)
    require(not any(path.is_relative_to(root) for path in (out, private_base) for root in read_only_roots),
            "Output and private base must be outside the source, plan and short archive")
    helpers["quiet"]()
    out.mkdir()
    result = dict(status="incomplete", plan_sha256=PLAN_SHA256, revision=plan["revision"],
                  tree=plan["tree"], order=plan["controls"]["fixed_order"], lanes={})
    try:
        for arm, raw in fixtures.items():
            (out / f"{arm}.json").write_bytes(raw)
        with TemporaryDirectory(prefix="ss-f4-long-", dir=private_base) as name:
            private = Path(name)
            project = private / "project"
            project.mkdir()
            helpers["export_project"](repo, plan["revision"], project)
            for path, digest in plan["source_sha256"].items():
                bound(project / path, digest)
            helpers["vacancies"](project, plan["fixture"]["level"])
            import_log = out / "import.log"
            status = helpers["run_process"]([str(engine), "--headless", "--path", str(project), "--import"],
                                            import_log, private / "import", plan, 600, lab=False)
            result["import"] = dict(exit=status, log_sha256=chain_sha(import_log.read_bytes()))
            require(status == 0 and (project / ".godot/imported").is_dir(), "Private project failed to import")
            helpers["check_output_errors"](import_log.read_text(encoding="utf-8").splitlines())
            baseline = helpers["snapshot"](project)
            for path, digest in plan["source_sha256"].items():
                require(baseline.get(path) == digest, f"Private imported source differs: {path}")
            try:
                for index, arm in enumerate(result["order"], 1):
                    lane = out / f"{index}-{arm}"
                    result["lanes"][arm] = run_lane(engine, plan, project, private, lane, arm, fixtures[arm], helpers)
                    require(helpers["snapshot"](project) == baseline, "Private project changed beyond the temporary fixture")
                result.update(compare(result["lanes"], plan, endpoint))
                result["status"] = "complete"
            finally:
                result["project_unchanged_after_import"] = helpers["snapshot"](project) == baseline
    except (OSError, ValueError, UnicodeError, subprocess.SubprocessError) as error:
        result.update(status="incomplete", error=str(error))
    helpers["write_json"](out / "terminal.json", result)
    return 0 if result["status"] == "complete" else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--short-archive", type=Path, required=True)
    parser.add_argument("--out", type=Path, help="fresh receipt directory, omit for offline preflight")
    parser.add_argument("--private-base", type=Path, default=Path("/dev/shm"))
    args = parser.parse_args()
    repo = args.repo.resolve()
    engine = args.engine.resolve()
    short_archive = args.short_archive.resolve()
    try:
        if args.out is not None:
            return run_study(repo, engine, short_archive, args.out.resolve(), args.private_base.resolve())
        plan, fixtures, endpoint, ledger = sealed_inputs(repo, engine, short_archive)
        stock_helpers(short_archive, ledger)
        print(json.dumps({"plan_sha256": PLAN_SHA256, "revision": plan["revision"],
                          "fixture_sha256": {arm: chain_sha(raw) for arm, raw in fixtures.items()},
                          "historical_long_log_sha256": endpoint["log_sha256"]}, indent=2))
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
