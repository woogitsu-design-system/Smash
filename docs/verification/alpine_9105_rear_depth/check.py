"""Verify the frozen rear-depth trial and its target-membership comparator offline."""

import argparse
from decimal import Decimal
import json
from pathlib import Path
import runpy
import subprocess
import sys

from run_rear_depth import HERE, ORDER_HELPERS, PLAN_SHA, PROFILE_HELPER, exact, need, sha, stage_result, terminal_gate


RUNNER_MANIFEST = "62899c4f96fb62e21300ee640713bef27f849476dc75e770e67b63b160d9064f"
TERMINAL_SHA256 = "bcf0338be37f6b952836773d5ce9d406afc0f2f48df570202db7439f9b52df49"
COMPARATOR_PATH = Path("docs/verification/alpine_9105_target_membership")
COMPARATOR_MANIFEST = "461b5ee819a984ae325e5b2dba76536bcd0098a455d2a7822e4a66485d00a69f"
HELPERS_DIR = Path("docs/verification")


def verify_manifest(directory, name, digest):
    for line in exact(directory / name, digest).decode().splitlines():
        expected, relative = line.split(maxsplit=1)
        exact(directory / relative, expected)


def check(repo, raw_run=None):
    verify_manifest(HERE, "runner.sha256", RUNNER_MANIFEST)
    plan = json.loads(exact(HERE / "plan.json", PLAN_SHA))
    fixture, prior, controls = (plan[key] for key in ("fixture", "prior", "controls"))
    revision = plan["revision"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Measured Git tree differs")
    for path, digest in plan["source_sha256"].items():
        need(sha(git("show", f"{revision}:{path}")) == digest, f"Measured source differs: {path}")

    baseline_dir = repo / COMPARATOR_PATH
    verify_manifest(baseline_dir, "SHA256SUMS", COMPARATOR_MANIFEST)
    baseline_plan = json.loads(exact(baseline_dir / "plan.json", prior["membership_plan_sha256"]))
    baseline_run = json.loads(exact(baseline_dir / "terminal.json", prior["membership_terminal_sha256"]))
    need(baseline_run["status"] == "complete" and baseline_run["terminal_gate"] == "F5"
         and baseline_run["project_unchanged_after_import"] is True
         and (baseline_run["revision"], baseline_run["tree"]) == (revision, plan["tree"])
         and baseline_run["plan_sha256"] == prior["membership_plan_sha256"]
         and baseline_plan["controls"] == controls and baseline_plan["engine"] == plan["engine"],
         "Target-membership comparator identity or controls differ")

    baseline_raw = exact(baseline_dir / "candidate.json", fixture["baseline_sha256"])
    raw = exact(HERE / fixture["candidate_path"], fixture["candidate_sha256"])
    candidate, baseline = json.loads(raw), json.loads(baseline_raw)
    baseline_items, candidate_items = baseline["products"], candidate["products"]
    z = fixture["z_only"]
    changes = {}
    for before, after in zip(baseline_items, candidate_items, strict=True):
        if before["position"][2] != after["position"][2]:
            changes[before["id"]] = [before["position"][2], after["position"][2]]
            before["position"][2] = after["position"][2]
    need(len(changes) == len(z["ids"]) == 6 and list(changes) == z["ids"]
         and all(pair == [z["from_m"], z["to_m"]] for pair in changes.values())
         and Decimal(str(z["to_m"])) - Decimal(str(z["from_m"])) == Decimal(str(z["delta_m"]))
         and baseline == candidate, "Candidate differs beyond the six frozen Z coordinates")
    supply = sum(item["counts_for_goal"] and not item.get("protected", False) for item in candidate_items)
    need(len(candidate_items) == fixture["objects"] and supply == fixture["effective_goal_supply"]
         and [item["id"] for item in candidate_items[:4]] == fixture["product_prefix"]
         and (candidate["id"], candidate["goal"]["type"], candidate["goal"]["required"], candidate["goal"]["percent"])
         == (fixture["level"], fixture["type"], fixture["raw_required"], fixture["raw_percent"])
         and fixture["counting_changes_from_reversal_preserved"] == baseline_plan["fixture"]["counting_changes"],
         "Candidate cohort, goal or inherited membership differs")

    library = repo / HELPERS_DIR / "alpine_9105_product_order"
    for path, digest in ORDER_HELPERS.items():
        exact(library / path, digest)
    profile_path = repo / HELPERS_DIR / "alpine_9105_product_order_profile/check_profile.py"
    exact(profile_path, PROFILE_HELPER)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(library))
    try:
        stock = runpy.run_path(str(library / "run_order.py"))
    finally:
        sys.path.pop(0)
    profile = runpy.run_path(str(profile_path))
    environment = plan, raw, stock, profile

    run = json.loads(exact(HERE / "terminal.json", TERMINAL_SHA256))
    need(run["status"] == "complete" and run["plan_sha256"] == PLAN_SHA
         and (run["revision"], run["tree"]) == (revision, plan["tree"])
         and run["project_unchanged_after_import"] is True, "Candidate terminal identity or cleanup differs")
    import_log = exact(HERE / "import.log", run["import"]["log_sha256"])
    need(run["import"]["exit"] == 0, "Isolated project import failed")
    stock["check_output_errors"](import_log.decode().splitlines())

    results = {}
    recorded_project = None
    archived_logs = []
    observed = None
    for stage, record, comparator in zip(controls["stages"], run["stages"], baseline_run["stages"], strict=True):
        name = stage["name"]
        need(observed is None and (name, "complete") == (record["name"], record["status"])
             == (comparator["name"], comparator["status"]), "Stage scope differs from the frozen order")
        argv = record["argv"]
        project = Path(argv[3])
        recorded_project = recorded_project or project
        need(Path(argv[0]).is_absolute() and project.is_absolute() and project == recorded_project
             and argv[1:] == [str(project) if arg == "<private-box>" else arg for arg in stage["argv"]]
             and record["fixture_sha256_before"] == record["fixture_sha256_after"] == sha(raw),
             f"{name}: command or installed candidate differs")
        log_path = f"{name}/" + ("profile.log" if name == "profile" else "stability.log")
        archived_logs.append(log_path)
        log = exact(HERE / log_path, record["log_sha256"])
        result = stage_result(environment, stage, record["exit"], log)
        need(result == record["metrics"], f"{name}: native parse disagrees with receipt")

        expected = prior["membership_stages"][name]
        prior_log = exact(baseline_dir / log_path, expected["log_sha256"])
        need(comparator["fixture_sha256_before"] == comparator["fixture_sha256_after"] == sha(baseline_raw)
             and comparator["log_sha256"] == sha(prior_log) and comparator["exit"] == expected["exit"]
             and all(comparator["metrics"][key] == value for key, value in expected.items()
                     if key not in {"log_sha256", "exit"}), f"{name}: comparator receipt differs")
        if name != "profile":
            need(result == comparator["metrics"] and log == prior_log and result["verdict"] == "PASS",
                 f"{name}: stock PASS differs from the matching comparator")
        else:
            baseline_input = dict(baseline_plan["fixture"], sha256=sha(baseline_raw))
            baseline_profile = profile["readback"](
                dict(baseline_plan, fixture=baseline_input, controls={"profile_depth_cap": stage["depth_cap"]}),
                baseline_raw, prior_log, comparator["exit"],
            )
            need(all(comparator["metrics"][key] == value for key, value in baseline_profile.items()),
                 "Raw membership profile differs from its receipt")
        results[name] = result
        observed = terminal_gate(name, result)

    result = results["profile"]
    counts = result["counts"]
    target = fixture["target_depth"]
    required = min(supply - 1, counts[min(target, len(counts)) - 1])
    limit = 0.65 * required
    need(observed == run["terminal_gate"] == "F5" and result["required"] == required
         and result["opening_removals"] == counts[0] > limit and result["first_crossing"] is None,
         "Candidate measured F5/F6 disposition differs")
    need(result["candidate_minus_baseline_counts_at_shared_depths"]
         == [a - b for a, b in zip(counts, baseline_profile["counts"])], "Shared-depth delta differs")

    if raw_run is not None:
        for path in ("candidate.json", "terminal.json", "import.log", *archived_logs):
            need((raw_run / path).read_bytes() == (HERE / path).read_bytes(), f"Original differs: {path}")
    return {"status": "verified", "fixture_sha256": sha(raw), "z_changes_m": changes,
            "stages": results, "terminal_gate": observed, "F6_status": "unreached",
            "matched_F4_logs": "byte_identical"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="repository with pinned source and earlier archives")
    parser.add_argument("--raw-run", type=Path, help="optionally compare original scratch artifacts byte for byte")
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.repo, args.raw_run), indent=2))
    except (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
