"""Measure one frozen mixed-depth authored candidate, or check its receipts offline.

The candidate uses one scalar depth from the stock choices for only the two
selected columns. It is an authored fixture.
"""

import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
PLAN_SHA = "2a84f09e2f5a873de896d7820fd4fdcb0bbee53ebe1c1988cd846df1d2f18313"
ORDER_HELPERS = {
    "run_order.py": "013e7dea66784058f6fb002a9f2a1559427c228248c032b2768e02200995ac78",
    "prepare.py": "194c1ad75966a10cd1952c9fc9fd032b84b53168f967b8ea561d3af7a9007e07",
}
PROFILE_HELPER = "f32ca201a3a0baff34d6f1080f6a3ab24215e9a4298daf1c010c99f2a63bd6cd"
LIMITS = {"displacement_mm": 10, "h_mm": 20, "v_mm": 20, "tilt_degrees": 2}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(path, digest):
    raw = path.read_bytes()
    need(sha(raw) == digest, f"Hash differs: {path}")
    return raw


def preflight(repo, engine, evidence):
    plan = json.loads(exact(HERE / "plan.json", PLAN_SHA))
    fixture = plan["fixture"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    revision = plan["revision"]
    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Pinned Git tree differs")
    for path, digest in plan["source_sha256"].items():
        need(sha(git("show", f"{revision}:{path}")) == digest, f"Pinned source differs: {path}")
    exact(engine, plan["engine"]["sha256"])

    membership = evidence / "122-target-membership-run-1"
    pin = plan["prior"]
    control_plan = json.loads(exact(evidence / "122-target-membership-plan/plan.json", pin["membership_plan_sha256"]))
    control = json.loads(exact(membership / "terminal.json", pin["membership_terminal_sha256"]))
    need(control["status"] == "complete" and control["terminal_gate"] == "F5"
         and control["plan_sha256"] == pin["membership_plan_sha256"]
         and control["revision"] == revision and control["tree"] == plan["tree"]
         and control["project_unchanged_after_import"] is True, "Prior membership terminal differs")
    expected_names = [stage["name"] for stage in plan["controls"]["stages"]]
    need([row["name"] for row in control["stages"]] == expected_names, "Prior membership stages differ")
    for record in control["stages"]:
        name = record["name"]
        expected = pin["membership_stages"][name]
        file = "profile.log" if name == "profile" else "stability.log"
        exact(membership / name / file, expected["log_sha256"])
        need(record["status"] == "complete" and record["exit"] == expected["exit"]
             and record["log_sha256"] == expected["log_sha256"]
             and record["fixture_sha256_before"] == record["fixture_sha256_after"] == fixture["baseline_sha256"],
             f"Prior membership evidence differs: {name}")
        for key in expected.keys() - {"exit", "log_sha256"}:
            need(record["metrics"].get(key) == expected[key], f"Prior membership metric differs: {name}/{key}")
    baseline = json.loads(exact(membership / "candidate.json", fixture["baseline_sha256"]))
    raw = exact(HERE / fixture["candidate_path"], fixture["candidate_sha256"])
    ids = fixture["z_only"]["ids"]
    found = []
    for item in baseline["products"]:
        if item["id"] in ids:
            need(item["position"][2] == fixture["z_only"]["from_m"], "Archived baseline depth differs")
            item["position"][2] = fixture["z_only"]["to_m"]
            found.append(item["id"])
    need(len(ids) == len(found) == 6 and len(set(found)) == 6 and set(found) == set(ids),
         "Expected exactly six shifted product IDs")
    need(baseline == json.loads(raw), "Candidate differs beyond the six Z coordinates")
    need(len(baseline["products"]) == fixture["objects"]
         and sum(item["counts_for_goal"] for item in baseline["products"]) == fixture["effective_goal_supply"]
         and [item["id"] for item in baseline["products"][:4]] == fixture["product_prefix"],
         "Candidate supply or product order differs")
    need(fixture["counting_changes_from_reversal_preserved"] == control_plan["fixture"]["counting_changes"],
         "Counting designation provenance differs")

    library = repo / "docs/verification/alpine_9105_product_order"
    for path, digest in ORDER_HELPERS.items():
        exact(library / path, digest)
    profile_path = evidence / "120-f4-profile-plan/check_profile.py"
    exact(profile_path, PROFILE_HELPER)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(library))
    try:
        stock = runpy.run_path(str(library / "run_order.py"))
    finally:
        sys.path.pop(0)
    return plan, raw, stock, runpy.run_path(str(profile_path))


def stage_view(plan, stage):
    controls = {"clear_environment_prefixes": ("SOLVE_", "LAB_"),
                "extra_environment": stage["extra_environment"]}
    if "duration_seconds" in stage:
        controls["duration_label_seconds"] = stage["duration_seconds"]
    else:
        controls["profile_depth_cap"] = stage["depth_cap"]
    fixture = dict(plan["fixture"], sha256=plan["fixture"]["candidate_sha256"])
    return dict(plan, controls=controls, fixture=fixture)


def stage_result(environment, stage, status, log):
    plan, raw, stock, profile = environment
    view = stage_view(plan, stage)
    if stage["name"] == "profile":
        metrics = profile["readback"](view, raw, log, status)
        baseline = plan["prior"]["membership_stages"]["profile"]
        opening = metrics["opening_removals"]
        q = baseline["required"]
        rear_left = [{item: any(token.partition(":")[0] == item for token in roster)
                      for item in ("p30", "p31")} for roster in metrics["rosters"]]
        return dict(metrics, baseline_membership_counts=baseline["counts"], common_q=q,
                    common_opening_max_integer=(13 * q) // 20, rear_targets_left_by_depth=rear_left,
                    candidate_minus_baseline_opening=opening - baseline["counts"][0] if opening is not None else None,
                    candidate_minus_baseline_counts_at_shared_depths=[
                        a - b for a, b in zip(metrics["counts"], baseline["counts"])
                    ])
    metrics = stock["parse_stage"](log.decode("utf-8"), status, view)
    if metrics["verdict"] == "PASS":
        need(all(Decimal(metrics[name]) <= limit for name, limit in LIMITS.items()),
             "F4 PASS contradicts a stock printed limit")
    return metrics


def terminal_gate(name, metrics):
    if name == "profile":
        return {5: "F5", 6: "F6", None: "F5_F6_pass"}[metrics["failed_filter"]]
    return "F4" if metrics["verdict"] == "FAIL" else None


def run_stages(environment, engine, project, private, out, receipt):
    plan, raw, stock, _ = environment
    target = stock["vacancies"](project, plan["fixture"]["level"])
    installed = False
    stages = plan["controls"]["stages"]
    try:
        with target.open("xb") as stream:
            installed = True
            stream.write(raw)
        for stage in stages:
            name = stage["name"]
            lane = out / name
            lane.mkdir()
            log = lane / ("profile.log" if name == "profile" else "stability.log")
            argv = [str(engine), *(str(project) if arg == "<private-box>" else arg for arg in stage["argv"])]
            current = dict(name=name, argv=argv, status="incomplete",
                           fixture_sha256_before=sha(target.read_bytes()))
            receipt["stages"].append(current)
            need(current["fixture_sha256_before"] == sha(raw), "Installed candidate differs")
            status = stock["run_process"](argv, log, private / name, stage_view(plan, stage),
                                          stage["timeout_seconds"], lab=bool(stage["extra_environment"]))
            raw_log = log.read_bytes()
            current.update(exit=status, log_sha256=sha(raw_log), fixture_sha256_after=sha(target.read_bytes()))
            need(current["fixture_sha256_after"] == sha(raw), "Candidate changed in native process")
            metrics = stage_result(environment, stage, status, raw_log)
            current.update(status="complete", metrics=metrics)
            gate = terminal_gate(name, metrics)
            if gate:
                return gate
    finally:
        if installed:
            target.unlink(missing_ok=True)
    raise ValueError("Measured stages produced no terminal gate")


def launch(environment, repo, engine, out, private_base):
    plan, raw, stock, _ = environment
    roots = (repo, HERE)
    need(not any(path.is_relative_to(root) for path in (out, private_base) for root in roots),
         "Output and private base must be outside source inputs")
    stock["quiet"]()
    out.mkdir()
    receipt = dict(status="incomplete", plan_sha256=PLAN_SHA, revision=plan["revision"], tree=plan["tree"], stages=[])
    try:
        (out / plan["fixture"]["candidate_path"]).write_bytes(raw)
        with TemporaryDirectory(prefix="ss-9105-rear-depth-", dir=private_base) as name:
            private = Path(name)
            project = private / "project"
            project.mkdir()
            stock["export_project"](repo, plan["revision"], project)
            for path, digest in plan["source_sha256"].items():
                exact(project / path, digest)
            stock["vacancies"](project, plan["fixture"]["level"])
            log = out / "import.log"
            status = stock["run_process"]([str(engine), "--headless", "--path", str(project), "--import"],
                                          log, private / "import", stage_view(plan, plan["controls"]["stages"][0]),
                                          600, lab=False)
            receipt["import"] = dict(exit=status, log_sha256=sha(log.read_bytes()))
            need(status == 0 and (project / ".godot/imported").is_dir(), "Private project failed to import")
            stock["check_output_errors"](log.read_text(encoding="utf-8").splitlines())
            baseline = stock["snapshot"](project)
            for path, digest in plan["source_sha256"].items():
                need(baseline.get(path) == digest, f"Imported project source differs: {path}")
            try:
                gate = run_stages(environment, engine, project, private, out, receipt)
            finally:
                receipt["project_unchanged_after_import"] = stock["snapshot"](project) == baseline
            need(receipt["project_unchanged_after_import"], "Private project changed beyond the temporary fixture")
            receipt.update(status="complete", terminal_gate=gate)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        receipt.update(error=str(error))
    stock["write_json"](out / "terminal.json", receipt)
    return 0 if receipt["status"] == "complete" else 2


def check_run(environment, source):
    plan, raw, _, _ = environment
    receipt = json.loads((source / "terminal.json").read_bytes())
    need(receipt["plan_sha256"] == PLAN_SHA and receipt["revision"] == plan["revision"]
         and receipt["tree"] == plan["tree"] and receipt["status"] == "complete"
         and receipt["project_unchanged_after_import"] is True, "Terminal identity, status or cleanup differs")
    need(receipt["import"] == {"exit": 0, "log_sha256": sha((source / "import.log").read_bytes())}
         and (source / plan["fixture"]["candidate_path"]).read_bytes() == raw, "Import or fixture evidence differs")
    measured = receipt["stages"]
    planned = plan["controls"]["stages"]
    need(0 < len(measured) <= len(planned), "Unexpected stage count")
    gate = None
    for stage, record in zip(planned, measured):
        name = stage["name"]
        need(gate is None and name == record["name"] and record["status"] == "complete", "Stage ran past its stop rule")
        argv = record["argv"]
        need(len(argv) == len(stage["argv"]) + 1
             and argv[1:] == [argv[3] if arg == "<private-box>" else arg for arg in stage["argv"]],
             "Native command differs")
        need(record["fixture_sha256_before"] == record["fixture_sha256_after"] == sha(raw), "Stage fixture hash differs")
        log_name = "profile.log" if name == "profile" else "stability.log"
        log = exact(source / name / log_name, record["log_sha256"])
        result = stage_result(environment, stage, record["exit"], log)
        need(result == record["metrics"], "Native gate readback differs")
        gate = terminal_gate(name, result)
    need(gate is not None and gate == receipt["terminal_gate"], "Missing or incorrect terminal gate")
    return dict(terminal_gate=gate, stages=[row["name"] for row in measured])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--out", type=Path, help="fresh native results directory; omit for offline preflight")
    mode.add_argument("--check-run", type=Path, help="read a completed run offline")
    parser.add_argument("--private-base", type=Path, default=Path("/dev/shm"))
    args = parser.parse_args()
    repo, engine, evidence = (path.resolve() for path in (args.repo, args.engine, args.evidence_root))
    try:
        environment = preflight(repo, engine, evidence)
        if args.out:
            return launch(environment, repo, engine, args.out.resolve(), args.private_base.resolve())
        if args.check_run:
            result = check_run(environment, args.check_run.resolve())
        else:
            plan, raw, _, _ = environment
            result = dict(plan_sha256=PLAN_SHA, revision=plan["revision"], fixture_sha256=sha(raw),
                          stages=[row["name"] for row in plan["controls"]["stages"]])
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
