"""Measure or verify the frozen 104/9101 two-depth feasibility case."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
PLAN_SHA = "a904b50c3b1c9c83d77c68ad96fc4d2376a271239848e901fd9cbe87e7bd3548"
ADAPTER_SHA = "57338c9987c645a127a6c36f9649ca18e73bd6fadadf7bb69c37be3d37859251"
COHORT_COMMIT = "6457bea20fc2a422130d6268121a308321c583c8"
PROFILE_CHECK_SHA = "f32ca201a3a0baff34d6f1080f6a3ab24215e9a4298daf1c010c99f2a63bd6cd"
STOCK_HELPERS = {"run_order.py": "013e7dea66784058f6fb002a9f2a1559427c228248c032b2768e02200995ac78",
                 "prepare.py": "194c1ad75966a10cd1952c9fc9fd032b84b53168f967b8ea561d3af7a9007e07"}
ENVIRONMENT = {"controls": {"clear_environment_prefixes": ("SOLVE_", "LAB_")}}
MARKER = "PREFIX_PROFILE "


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(path, digest):
    raw = path.read_bytes()
    need(sha(raw) == digest, f"Hash differs: {path}")
    return raw


def verify_selection(plan, cohort):
    selection = plan["selection"]
    need(len(cohort["rows"]) == selection["row_count"] and cohort["scan_sha256"] == selection["upstream_scan_sha256"],
         "Archived cohort identity differs")
    distinct = {}
    for row in cohort["rows"]:
        if row["failed_filter"] == 6:
            key = row["seed"], row["level"], row["fixture_sha256"]
            known = distinct.setdefault(key, row)
            need(all(row[field] == known[field] for field in ("target", "supply", "profile")),
                 "Duplicate cohort fixture has conflicting observations")
    eligible = []
    for (seed, level, digest), row in distinct.items():
        counts = row["profile"]
        depth = next((i for i, count in enumerate(counts, 1) if count >= row["supply"] - 1), None)
        if depth is not None and depth < row["target"] - 1 and depth < len(counts):
            eligible.append(dict(d=depth, seed=seed, level=level, sha256=digest, arm=row["arm"],
                                 target=row["target"], supply=row["supply"], profile=counts))
    eligible.sort(key=lambda row: (row["d"], row["seed"], row["level"], row["sha256"]))
    need(len(distinct) == selection["distinct_archived_F6_fixtures"]
         and len(eligible) == selection["eligible_with_later_observed_depth"]
         and eligible == selection["sorted_eligible"], "Frozen selection does not reproduce")
    fixture = plan["fixture"]
    first = eligible[0]
    need((first["seed"], first["level"], first["d"], first["sha256"], first["arm"], first["target"], first["supply"])
         == (fixture["seed"], fixture["level"], plan["controls"]["solver"]["new_depth_cap"],
             fixture["archive_sha256"]["level_9101.json"], fixture["arm"], fixture["target_depth"],
             fixture["counting_supply"]), "Frozen fixture is not first in the eligible order")


def stock_helpers(path):
    for name, digest in STOCK_HELPERS.items():
        exact(path / name, digest)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(path))
    try:
        return runpy.run_path(str(path / "run_order.py"))
    finally:
        sys.path.pop(0)


def preflight(repo, engine, evidence):
    plan = json.loads(exact(HERE / "plan.json", PLAN_SHA))
    exact(HERE / "prefix_profile.gd", ADAPTER_SHA)

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    revision = plan["revision"]
    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Pinned Git tree differs")
    for path, digest in plan["stock_source_sha256"].items():
        need(sha(git("show", f"{revision}:{path}")) == digest, f"Pinned source differs: {path}")
    selection = plan["selection"]
    cohort = git("show", f"{COHORT_COMMIT}:{selection['cohort_repo_path']}")
    need(sha(cohort) == selection["cohort_sha256"], "Pinned cohort Git blob differs")
    verify_selection(plan, json.loads(cohort))
    exact(engine, plan["engine"]["sha256"])

    fixture = plan["fixture"]
    paths = evidence / fixture["archive_path_relative_to_evidence_root"]
    archived = {name: exact(paths / name, digest) for name, digest in fixture["archive_sha256"].items()}
    raw = archived["level_9101.json"]
    profile_path = evidence / "120-f4-profile-plan/check_profile.py"
    exact(profile_path, PROFILE_CHECK_SHA)
    parse = runpy.run_path(str(profile_path))["parse_profile"]
    solver = plan["controls"]["solver"]
    original = parse(archived["9101/profile.log"].decode(), 0, plan["engine"]["version"],
                     dict(fixture, effective_goal_supply=fixture["counting_supply"], stars=fixture["raw_stars"]),
                     raw, solver["archived_depth_cap"])
    cap = solver["new_depth_cap"]
    need(original["counts"] == fixture["archived_profile"] and original["simulations"] == fixture["archived_search_simulations"]
         and original["counts"][:cap] == fixture["expected_prefix"]
         and original["rosters"][:cap] == fixture["expected_ordered_left_rosters"],
         "Historical full profile or matched prefix differs")
    result = json.loads(archived["9101/result.json"])
    target, counts = fixture["target_depth"], original["counts"]
    archived_q = min(fixture["counting_supply"] - 1, counts[min(target, len(counts)) - 1])
    archived_cross = next(i for i, count in enumerate(counts, 1) if count >= archived_q)
    archived_gate = 5 if 20 * counts[0] > 13 * archived_q else 6 if abs(archived_cross - target) > 1 else None
    need(result == dict(id=fixture["level"], failed_filter=archived_gate,
                        profile=counts, long_settle_passed=True)
         and archived_gate == fixture["archived_first_failed_filter"], "Historical terminal gate differs")
    return plan, raw, original, stock_helpers(repo / "docs/verification/alpine_9105_product_order")


def check_native(environment, status, log):
    plan, raw, original, helpers = environment
    fixture, solver = plan["fixture"], plan["controls"]["solver"]
    need(type(status) is int and status == 0, f"Native profile exit: {status}")
    lines = log.decode().splitlines()
    helpers["check_output_errors"](lines)
    need(not any(line.startswith("PREFIX_PROFILE_ERROR ") for line in lines), "Native adapter reported error")
    need([line for line in lines if line.startswith("Godot Engine ")]
         == [f"Godot Engine v{plan['engine']['version']} - https://godotengine.org"], "Unexpected native engine banner")
    markers = [line.removeprefix(MARKER) for line in lines if line.startswith(MARKER)]
    need(len(markers) == 1, "Missing or duplicate native prefix record")
    record = json.loads(markers[0])
    need(type(record) is dict, "Native prefix record is not an object")
    expected = {key: solver[key] for key in ("beam_width", "offsets_per_body", "batch_size",
                                             "max_candidates", "jitter_seed", "effective_goal")}
    expected.update(level=fixture["level"], fixture_sha256=sha(raw), objects=fixture["objects"],
                    counting_supply=fixture["counting_supply"], raw_required=fixture["raw_required"],
                    raw_stars=fixture["raw_stars"], ammo_override=solver["base_shots_override"],
                    goal_override=solver["profile_goal_override"], depth_cap=solver["new_depth_cap"])
    need(all(record.get(key) == value and type(record[key]) is type(value) for key, value in expected.items())
         and type(record.get("jitter")) in (int, float) and record["jitter"] == solver["jitter"],
         "Native prefix metadata differs")
    counts, rosters, sims = record.get("counts"), record.get("left_rosters"), record.get("simulations")
    need(type(sims) is int and sims > 0 and type(counts) is list and type(rosters) is list
         and len(counts) == len(rosters) <= solver["new_depth_cap"]
         and all(type(value) is int and 0 <= value <= fixture["counting_supply"] for value in counts),
         "Native prefix count or depth accounting is invalid")

    order = {f"{item['id']}:{item['product_id']}": i for i, item in enumerate(json.loads(raw)["products"])}
    for roster in rosters:
        need(type(roster) is list and all(type(token) is str and token in order for token in roster)
             and len(roster) == len(set(roster)) and roster == sorted(roster, key=order.get),
             "Invalid ordered native roster")
    parity = counts == fixture["expected_prefix"] and rosters == fixture["expected_ordered_left_rosters"]
    depth = next((i for i, count in enumerate(counts, 1)
                  if i < fixture["target_depth"] - 1 and count >= fixture["counting_supply"] - 1), None)
    comparison = None
    if parity:
        difference = sims - original["simulations"]
        comparison = {"delta_capped_minus_archived": difference,
                      "relation": "fewer" if difference < 0 else "more" if difference > 0 else "equal"}
    return dict(validation="prefix_parity" if parity else "prefix_mismatch", prefix=counts, left_rosters=rosters,
                early_joint_rejection_depth=depth, capped_simulations=sims,
                archived_full_simulations=original["simulations"], comparable_simulation_cost=comparison)


def command(engine, project):
    return [str(engine), "--headless", "--path", str(project), "--fixed-fps", "60", "-s",
            str(HERE / "prefix_profile.gd"), "--", "9101", "5", "2"]


def measure(environment, engine, project, private, out, receipt):
    plan, raw, _, stock = environment
    target = stock["vacancies"](project, plan["fixture"]["level"])
    argv = command(engine, project)
    receipt["profile_argv"] = argv
    log = out / "profile.log"
    installed = False
    try:
        with target.open("xb") as stream:
            installed = True
            stream.write(raw)
        receipt["fixture_sha256_before"] = sha(target.read_bytes())
        need(receipt["fixture_sha256_before"] == sha(raw), "Installed fixture differs")
        status = stock["run_process"](argv, log, private / "profile", ENVIRONMENT,
                                      plan["controls"]["timeout_seconds"], lab=False)
        log_raw = log.read_bytes()
        receipt.update(profile_exit=status, profile_log_sha256=sha(log_raw),
                       fixture_sha256_after=sha(target.read_bytes()))
        need(receipt["fixture_sha256_after"] == sha(raw), "Fixture changed in native process")
        receipt["readback"] = check_native(environment, status, log_raw)
    finally:
        if installed:
            target.unlink(missing_ok=True)


def launch(environment, repo, engine, out, private_base):
    plan, raw, _, stock = environment
    need(not any(path.is_relative_to(root) for path in (out, private_base) for root in (HERE, repo)),
         "Output and private base must be outside source inputs")
    stock["quiet"]()
    out.mkdir()
    receipt = dict(status="incomplete", plan_sha256=PLAN_SHA, adapter_sha256=ADAPTER_SHA,
                   revision=plan["revision"], tree=plan["tree"], cohort_commit=COHORT_COMMIT)
    try:
        (out / "level_9101.json").write_bytes(raw)
        with TemporaryDirectory(prefix="ss-9101-prefix-", dir=private_base) as name:
            private = Path(name)
            project = private / "project"
            project.mkdir()
            stock["export_project"](repo, plan["revision"], project)
            for path, digest in plan["stock_source_sha256"].items():
                exact(project / path, digest)
            stock["vacancies"](project, plan["fixture"]["level"])
            log = out / "import.log"
            status = stock["run_process"]([str(engine), "--headless", "--path", str(project), "--import"],
                                          log, private / "import", ENVIRONMENT, 600, lab=False)
            receipt["import"] = dict(exit=status, log_sha256=sha(log.read_bytes()))
            need(status == 0 and (project / ".godot/imported").is_dir(), "Private project failed to import")
            stock["check_output_errors"](log.read_text().splitlines())
            baseline = stock["snapshot"](project)
            for path, digest in plan["stock_source_sha256"].items():
                need(baseline.get(path) == digest, f"Imported project source differs: {path}")
            try:
                measure(environment, engine, project, private, out, receipt)
            finally:
                receipt["project_unchanged_after_import"] = stock["snapshot"](project) == baseline
            need(receipt["project_unchanged_after_import"], "Private project changed beyond the temporary fixture")
            receipt["status"] = "complete"
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        receipt.update(error=str(error))
    stock["write_json"](out / "terminal.json", receipt)
    return 0 if receipt["status"] == "complete" else 2


def check_run(environment, source):
    plan, raw, _, _ = environment
    receipt = json.loads((source / "terminal.json").read_bytes())
    need(receipt["status"] == "complete" and receipt["plan_sha256"] == PLAN_SHA
         and receipt["adapter_sha256"] == ADAPTER_SHA and receipt["cohort_commit"] == COHORT_COMMIT
         and receipt["revision"] == plan["revision"] and receipt["tree"] == plan["tree"]
         and receipt["project_unchanged_after_import"] is True, "Terminal metadata or cleanup differs")
    need(receipt["import"] == {"exit": 0, "log_sha256": sha((source / "import.log").read_bytes())}
         and receipt["fixture_sha256_before"] == receipt["fixture_sha256_after"] == sha(raw)
         and (source / "level_9101.json").read_bytes() == raw, "Import or fixture evidence differs")
    argv = receipt["profile_argv"]
    need(len(argv) == 12 and argv[1:7] == command(argv[0], argv[3])[1:7]
         and Path(argv[7]).name == "prefix_profile.gd" and argv[8:] == ["--", "9101", "5", "2"],
         "Native argv differs")
    log = exact(source / "profile.log", receipt["profile_log_sha256"])
    result = check_native(environment, receipt["profile_exit"], log)
    need(result == receipt["readback"], "Terminal raw readback differs")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--private-base", type=Path, default=Path("/dev/shm"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--out", type=Path, help="fresh native results directory, omit for offline preflight")
    mode.add_argument("--check-run", type=Path, help="read a closed run offline")
    args = parser.parse_args()
    repo, engine, evidence = (path.resolve() for path in (args.repo, args.engine, args.evidence_root))
    try:
        environment = preflight(repo, engine, evidence)
        if args.out:
            return launch(environment, repo, engine, args.out.resolve(), args.private_base.resolve())
        if args.check_run:
            result = check_run(environment, args.check_run.resolve())
        else:
            plan, raw, archived, _ = environment
            result = dict(plan_sha256=PLAN_SHA, adapter_sha256=ADAPTER_SHA, cohort_commit=COHORT_COMMIT,
                          revision=plan["revision"], fixture_sha256=sha(raw), archival_full_profile=archived["counts"])
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
