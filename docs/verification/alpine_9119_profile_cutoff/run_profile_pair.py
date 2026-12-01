"""Validate the frozen archived-positive full and certificate profile pair on 104/v0/9119."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
PLAN_SHA = "3281546fa700091e86d10dac2da4e8f1ffbc44b9b9e44c3f2611e3012023238b"
PROFILE_CHECK = "f32ca201a3a0baff34d6f1080f6a3ab24215e9a4298daf1c010c99f2a63bd6cd"
SELECTION_CHECK = "e6e5d489c916fe6bd19db96c3f22dab98b51cee60632afbed8f8c1451288d14f"
OVERLAY = {
    "certificate_solver.gd": "c9f4b838e5cd04ff6a67ec4fcacaa5fc6e2d3e15debf9f7d1879b892329396fa",
    "observe_profile.gd": "82a9bdd090c74f1d4f3fe2cd97c57c0636b1d47d6a45a4538bed2946444863fe",
}
PATCH = "9d806fe61daf56eb3b6e906e9bf7a1d39389eba7fae66dc9006fa918e097dcd7"
TRIAL = "tools/verification/early_stop_trial"
STOCK_SOLVER = "tests/gameplay/support/solver.gd"
ENVIRONMENT = {"controls": {"clear_environment_prefixes": ("SOLVE_", "LAB_")}}
FULL = "stock_full"
OBSERVE = "certificate_observer"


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
    fixture, selected = plan["fixture"], plan["selection"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    revision = plan["revision"]
    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Pinned Git tree differs")
    for path, digest in plan["stock_source_sha256"].items():
        need(sha(git("show", f"{revision}:{path}")) == digest, f"Pinned source differs: {path}")
    need(not git("diff", "--name-only", plan["historical_revision"], revision, "--",
                 *plan["byte_identical_runtime_paths"]), "Historical native source parity differs")
    exact(engine, plan["engine"]["sha256"])

    selection_path = evidence / selected["frozen_dependency"]
    old_plan = json.loads(exact(selection_path, selected["frozen_dependency_sha256"]))
    check_path = selection_path.with_name("run_prefix_profile.py")
    exact(check_path, SELECTION_CHECK)
    common = runpy.run_path(str(check_path))
    cohort = git("show", f"{selected['cohort_archive_commit']}:{selected['cohort_repo_path']}")
    need(sha(cohort) == selected["cohort_sha256"], "Pinned cohort Git blob differs")
    common["verify_selection"](old_plan, json.loads(cohort))
    candidates = old_plan["selection"]["sorted_eligible"]
    need(len(candidates) == selected["eligible_count_before_exclusion"]
         and next(row for row in candidates if (row["seed"], row["level"]) != (104, 9101)) == selected["selected_row"],
         "Frozen positive selection differs")
    stock = common["stock_helpers"](repo / "docs/verification/alpine_9105_product_order")

    archive = evidence / fixture["archive_path_relative_to_evidence_root"]
    historical = {path: exact(archive / path, digest) for path, digest in fixture["archive_sha256"].items()}
    raw = historical["level_9119.json"]
    level = json.loads(raw)
    products, goal = level["products"], level["goal"]
    flagged = [p["id"] for p in products if p["counts_for_goal"]]
    counting = [p["id"] for p in products if p["counts_for_goal"] and not p.get("protected")
                and p["product_id"] in goal["product_ids"]]
    need(goal == fixture["goal"] and level["id"] == fixture["level"] and len(products) == fixture["objects"]
         and flagged == fixture["raw_counting_flag_ids"] and counting == fixture["effective_counting_ids"]
         and len(counting) == fixture["effective_counting_supply"] == 5,
         "Effective remove_tagged counting supply differs")
    for key, file in (("short", "settle.log"), ("long", "settle20.log")):
        expected = fixture["archived_F4"][key]
        view = dict(plan, fixture=fixture, controls={"duration_label_seconds": f"{expected['ticks']/60:.1f}"})
        parsed = stock["parse_stage"](historical[f"9119/{file}"].decode(), 0, view)
        need(parsed["verdict"] == expected["verdict"] and parsed["displacement_mm"] == expected["displacement_mm"],
             f"Archived F4 {key} evidence differs")

    profile_check = evidence / "120-f4-profile-plan/check_profile.py"
    exact(profile_check, PROFILE_CHECK)
    parser = runpy.run_path(str(profile_check))
    measured = stock_profile(plan, raw, parser, 0, historical["9119/profile.log"])
    gate = full_gates(plan, parser, measured)
    need(archive_parity(plan, measured, gate)
         and json.loads(historical["9119/result.json"]) == dict(id=fixture["level"], long_settle_passed=True,
                                                               profile=measured["counts"], failed_filter=6),
         "Archived full profile differs")

    overlays = {name: exact(HERE / name, digest) for name, digest in OVERLAY.items()}
    backwards = subprocess.check_output(
        ["patch", "--silent", "--reverse", "--output=-", str(HERE / "certificate_solver.gd")],
        input=exact(HERE / "certificate-solver.patch", PATCH),
    )
    need(sha(backwards) == plan["stock_source_sha256"][STOCK_SOLVER], "Observer does not reverse to the exact stock solver")
    return plan, raw, stock, parser, overlays


def stock_profile(plan, raw, parser, status, log):
    need(type(status) is int and status == 0, f"Stock profile exit: {status}")
    fixture = plan["fixture"]
    game = dict(fixture, raw_required=fixture["goal"]["required"], effective_goal_supply=fixture["effective_counting_supply"])
    return parser["parse_profile"](log.decode(), status, plan["engine"]["version"], game, raw, 9)


def full_gates(plan, parser, measured):
    fixture = plan["fixture"]
    return parser["stock_gates"](measured["counts"], fixture["target_depth"], fixture["effective_counting_supply"])


def archive_parity(plan, measured, gate):
    old = plan["fixture"]["archived_full"]
    return (measured["counts"] == old["counts"] and measured["rosters"] == old["ordered_rosters"]
            and measured["simulations"] == old["charged_simulations"]
            and gate["failed_filter"] == old["failed_filter"]
            and gate["required"] == old["calibrated_q"] and gate["first_crossing"] == old["first_crossing"])


def observed_profile(plan, raw, stock, status, log):
    need(type(status) is int and status == 0, f"Observer profile exit: {status}")
    lines = log.decode().splitlines()
    stock["check_output_errors"](lines)
    need(not any(line.startswith("CERTIFICATE_PROFILE_ERROR ") for line in lines), "Observer reported a native error")
    need([line for line in lines if line.startswith("Godot Engine ")]
         == [f"Godot Engine v{plan['engine']['version']} - https://godotengine.org"], "Observer engine banner differs")
    marker = "CERTIFICATE_PROFILE "
    packets = [line.removeprefix(marker) for line in lines if line.startswith(marker)]
    need(len(packets) == 1, "Missing or duplicate observer packet")
    data = json.loads(packets[0])
    need(type(data) is dict, "Observer packet is not an object")
    expected = dict(level=9119, fixture_sha256=sha(raw), objects=28, counting_supply=5, raw_required=4, raw_stars=[9, 12],
                    ammo_override=9, depth_cap=9, goal_override=999, effective_goal=5, beam_width=2,
                    offsets_per_body=3, batch_size=40, max_candidates=150, jitter_seed=1)
    need(all(data.get(key) == value and type(data[key]) is type(value) for key, value in expected.items())
         and type(data.get("jitter")) in (int, float) and data["jitter"] == 0, "Observer profile controls differ")
    counts, rosters, sims, depth = (data.get(key) for key in ("counts", "left_rosters", "simulations", "certificate_depth"))
    need(type(counts) is list and type(rosters) is list and len(counts) == len(rosters) <= 9
         and all(type(value) is int and 0 <= value <= 5 for value in counts)
         and type(sims) is int and sims > 0 and type(depth) is int and 0 <= depth < 7,
         "Malformed observer accounting")
    need(type(data.get("stock_solved")) is bool
         and (depth == 0 or (not data["stock_solved"] and depth == len(counts) and counts[-1] >= 4)),
         "Observer cutoff contradicts completed-depth data or stock win precedence")
    order = {f"{p['id']}:{p['product_id']}": i for i, p in enumerate(json.loads(raw)["products"])}
    for roster in rosters:
        need(type(roster) is list and all(type(token) is str and token in order for token in roster)
             and len(roster) == len(set(roster)) and roster == sorted(roster, key=order.get),
             "Observer roster is not an ordered subset of authored products")
    return dict(counts=counts, rosters=rosters, simulations=sims, certificate_depth=depth)


def compare(plan, full, observer, gates):
    parity = archive_parity(plan, full, gates)
    decision = "parity_miss" if parity else "full_archive_mismatch"
    cost = None
    if parity and observer is not None:
        depth = observer["certificate_depth"]
        if (depth == 2 and len(full["counts"]) > depth and observer["counts"] == full["counts"][:depth]
                and observer["rosters"] == full["rosters"][:depth]):
            decision = "matched_cutoff"
            delta = observer["simulations"] - full["simulations"]
            cost = dict(delta_observer_minus_full=delta, saved_simulations=-delta if delta < 0 else None)
    return dict(validation=decision, full=full, observer=observer, full_stock_gates=gates,
                comparable_simulation_cost=cost)


def command(engine, project, arm):
    script_args = {
        FULL: ("res://tools/gameplay/removal_profile.gd", ["9119", "9119", "9"]),
        OBSERVE: (f"res://{TRIAL}/observe_profile.gd", ["9119", "9", "9"]),
    }
    script, args = script_args[arm]
    return [str(engine), "--headless", "--path", str(project), "--fixed-fps", "60", "-s", script, "--", *args]


def measure(environment, engine, project, private, lane, arm, current):
    plan, raw, stock, parser, overlays = environment
    lane.mkdir()
    target = stock["vacancies"](project, 9119)
    overlay = project / TRIAL
    need(not overlay.exists() and not overlay.is_symlink(), "Private study overlay already exists")
    installed, overlay_owned = False, False
    try:
        if arm == OBSERVE:
            overlay.mkdir()
            overlay_owned = True
            for name, data in overlays.items():
                (overlay / name).write_bytes(data)
        with target.open("xb") as stream:
            installed = True
            stream.write(raw)
        log = lane / "profile.log"
        argv = command(engine, project, arm)
        current.update(argv=argv, fixture_sha256_before=sha(target.read_bytes()), status="incomplete")
        need(current["fixture_sha256_before"] == sha(raw), "Installed profile fixture differs")
        exit_code = stock["run_process"](argv, log, private / arm, ENVIRONMENT, 600, lab=False)
        log_raw = log.read_bytes()
        current.update(exit=exit_code, log_sha256=sha(log_raw), fixture_sha256_after=sha(target.read_bytes()))
        need(current["fixture_sha256_after"] == sha(raw), "Profile fixture changed")
        if arm == OBSERVE:
            for name, digest in OVERLAY.items():
                exact(overlay / name, digest)
            metrics = observed_profile(plan, raw, stock, exit_code, log_raw)
        else:
            metrics = stock_profile(plan, raw, parser, exit_code, log_raw)
        current.update(status="complete", metrics=metrics)
        return metrics
    finally:
        if installed:
            target.unlink(missing_ok=True)
        if overlay_owned:
            shutil.rmtree(overlay)


def launch(environment, repo, engine, out, private_base):
    plan, raw, stock, parser, _ = environment
    need(not any(path.is_relative_to(root) for path in (out, private_base) for root in (HERE, repo)),
         "Use output and private base outside source inputs")
    stock["quiet"]()
    out.mkdir()
    receipt = dict(status="incomplete", revision=plan["revision"], tree=plan["tree"],
                   plan_sha256=PLAN_SHA, fixture_sha256=sha(raw),
                   archive_profile_sha256=plan["fixture"]["archive_sha256"]["9119/profile.log"],
                   overlays=OVERLAY, arms={})
    try:
        (out / "level_9119.json").write_bytes(raw)
        with TemporaryDirectory(prefix="ss-9119-positive-certificate-", dir=private_base) as name:
            private = Path(name)
            project = private / "project"
            project.mkdir()
            stock["export_project"](repo, plan["revision"], project)
            for path, digest in plan["stock_source_sha256"].items():
                exact(project / path, digest)
            stock["vacancies"](project, 9119)
            log = out / "import.log"
            exit_code = stock["run_process"]([str(engine), "--headless", "--path", str(project), "--import"],
                                             log, private / "import", ENVIRONMENT, 600, lab=False)
            receipt["import"] = dict(exit=exit_code, log_sha256=sha(log.read_bytes()))
            need(exit_code == 0 and (project / ".godot/imported").is_dir(), "Private project failed to import")
            stock["check_output_errors"](log.read_text().splitlines())
            baseline = stock["snapshot"](project)
            for path, digest in plan["stock_source_sha256"].items():
                need(baseline.get(path) == digest, f"Imported project source differs: {path}")
            try:
                receipt["arms"][FULL] = {}
                full = measure(environment, engine, project, private, out / FULL, FULL, receipt["arms"][FULL])
                need(stock["snapshot"](project) == baseline, "Private project changed after stock full")
                gates = full_gates(plan, parser, full)
                observer = None
                if archive_parity(plan, full, gates):
                    receipt["arms"][OBSERVE] = {}
                    observer = measure(environment, engine, project, private, out / OBSERVE, OBSERVE, receipt["arms"][OBSERVE])
                    need(stock["snapshot"](project) == baseline, "Private project changed after observer")
            finally:
                receipt["project_unchanged_after_import"] = stock["snapshot"](project) == baseline
            receipt.update(status="complete", comparison=compare(plan, full, observer, gates))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        receipt.update(error=str(error))
    stock["write_json"](out / "terminal.json", receipt)
    return 0 if receipt["status"] == "complete" else 2


def check_run(environment, source):
    plan, raw, stock, parser, _ = environment
    receipt = json.loads((source / "terminal.json").read_bytes())
    need(receipt["status"] == "complete" and receipt["revision"] == plan["revision"]
         and receipt["tree"] == plan["tree"] and receipt["plan_sha256"] == PLAN_SHA
         and receipt["fixture_sha256"] == sha(raw)
         and receipt["archive_profile_sha256"] == plan["fixture"]["archive_sha256"]["9119/profile.log"]
         and receipt["overlays"] == OVERLAY and receipt["project_unchanged_after_import"] is True,
         "Terminal identities or cleanup differ")
    need((source / "level_9119.json").read_bytes() == raw
         and receipt["import"] == {"exit": 0, "log_sha256": sha((source / "import.log").read_bytes())}
         and list(receipt["arms"]) in ([FULL], [FULL, OBSERVE]), "Fixture, import or measured arm order differs")
    results = {}
    for arm, record in receipt["arms"].items():
        argv = record["argv"]
        need(argv == command(argv[0], argv[3], arm) and record["status"] == "complete"
             and record["fixture_sha256_before"] == record["fixture_sha256_after"] == sha(raw),
             "Profile command or fixture receipt differs")
        log = exact(source / arm / "profile.log", record["log_sha256"])
        if arm == FULL:
            metrics = stock_profile(plan, raw, parser, record["exit"], log)
        else:
            metrics = observed_profile(plan, raw, stock, record["exit"], log)
        need(metrics == record["metrics"], "Profile raw readback differs")
        results[arm] = metrics
    full = results[FULL]
    gates = full_gates(plan, parser, full)
    need((OBSERVE in results) == archive_parity(plan, full, gates), "Observer admission contradicts full archive parity")
    result = compare(plan, full, results.get(OBSERVE), gates)
    need(result == receipt["comparison"], "Terminal comparison differs")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "engine", "evidence-root"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--private-base", type=Path, default=Path("/dev/shm"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--out", type=Path, help="fresh native results directory; omit for offline preflight")
    mode.add_argument("--check-run", type=Path, help="read a closed run offline")
    args = parser.parse_args()
    repo, engine, evidence = (path.resolve() for path in (args.repo, args.engine, args.evidence_root))
    try:
        environment = preflight(repo, engine, evidence)
        if args.out:
            out, private = args.out.resolve(), args.private_base.resolve()
            archive = evidence / environment[0]["fixture"]["archive_path_relative_to_evidence_root"]
            need(not any(target.is_relative_to(archive) for target in (out, private)),
                 "Historical evidence directory must stay unchanged")
            return launch(environment, repo, engine, out, private)
        if args.check_run:
            result = check_run(environment, args.check_run.resolve())
        else:
            plan, raw, _, _, _ = environment
            result = dict(revision=plan["revision"], fixture_sha256=sha(raw), archive_parity_preflight=True,
                          effective_counting_supply=5, order=[FULL, OBSERVE], verified_stock_reverse_patch=True)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
