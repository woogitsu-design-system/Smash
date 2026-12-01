"""Verify the frozen 104/v0/9119 matched cutoff and its historical control offline."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess

from run_profile_pair import (
    FULL, HERE, OBSERVE, OVERLAY, PATCH, PLAN_SHA, PROFILE_CHECK, SELECTION_CHECK, STOCK_SOLVER,
    check_run, exact, full_gates, need, sha, stock_profile,
)


RUNNER_MANIFEST = "2a9a6ce061179d83329d706712e3721ca0977b6058c2615cc56483f468667b2f"
TERMINAL_SHA256 = "ec43fbdd3873db10db81a0b09370d312fd96f8efcd66f3aa720c1add69ff1f66"
PRIOR_TRIAL = Path("docs/verification/alpine_9101_early_profile")
PRIOR_STABILITY_PARSER = Path("docs/verification/alpine_9105_product_order")
PRIOR_PROFILE_PARSER = Path("docs/verification/alpine_9105_product_order_profile/check_profile.py")


def check(repo, raw_run=None, raw_archive=None):
    for line in exact(HERE / "runner.sha256", RUNNER_MANIFEST).decode().splitlines():
        digest, relative = line.split(maxsplit=1)
        exact(HERE / relative, digest)
    plan = json.loads(exact(HERE / "plan.json", PLAN_SHA))
    fixture, controls, selected = (plan[key] for key in ("fixture", "controls", "selection"))

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    revision = plan["revision"]
    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Measured Git tree differs")
    for path, digest in plan["stock_source_sha256"].items():
        need(sha(git("show", f"{revision}:{path}")) == digest, f"Stock source differs: {path}")
    need(not git("diff", "--name-only", plan["historical_revision"], revision, "--",
                 *plan["byte_identical_runtime_paths"]), "Historical native source parity differs")

    prior = repo / PRIOR_TRIAL
    predecessor = json.loads(exact(prior / "plan.json", selected["frozen_dependency_sha256"]))
    exact(prior / "run_prefix_profile.py", SELECTION_CHECK)
    common = runpy.run_path(str(prior / "run_prefix_profile.py"))
    cohort_path = selected["cohort_repo_path"]
    cohort = git("show", f"{selected['cohort_archive_commit']}:{cohort_path}")
    need(cohort == exact(repo / cohort_path, selected["cohort_sha256"]), "Canonical source cohort differs")
    common["verify_selection"](predecessor, json.loads(cohort))
    eligible = predecessor["selection"]["sorted_eligible"]
    chosen = next(row for row in eligible if (row["seed"], row["level"]) != (104, 9101))
    need(len(eligible) == selected["eligible_count_before_exclusion"] and chosen == selected["selected_row"],
         "Frozen positive selection differs")

    archived = {}
    archived_paths = {}
    for name, digest in fixture["archive_sha256"].items():
        relative = f"historical/{Path(name).name}" if name.startswith("9119/") else name
        archived_paths[name] = relative
        archived[name] = exact(HERE / relative, digest)
    raw = archived["level_9119.json"]
    level = json.loads(raw)
    goal = level["goal"]
    flagged = [item["id"] for item in level["products"] if item["counts_for_goal"] is True]
    effective = [item["id"] for item in level["products"]
                 if item["counts_for_goal"] is True and not item.get("protected", False)
                 and item["product_id"] in goal["product_ids"]]
    need(goal == fixture["goal"] and level["id"] == fixture["level"] and len(level["products"]) == fixture["objects"]
         and flagged == fixture["raw_counting_flag_ids"] and effective == fixture["effective_counting_ids"]
         and len(effective) == fixture["effective_counting_supply"] == 5,
         "Effective tagged counting supply differs")

    stock = common["stock_helpers"](repo / PRIOR_STABILITY_PARSER)
    f4 = {}
    for key, name in (("short", "settle.log"), ("long", "settle20.log")):
        expected = fixture["archived_F4"][key]
        context = dict(plan, controls={"duration_label_seconds": f"{expected['ticks']/60:.1f}"})
        # The stock PASS line and footer are archived. There is no separate historical exit receipt.
        row = stock["parse_stage"](archived[f"9119/{name}"].decode(), 0, context)
        need((row["verdict"], row["displacement_mm"]) == (expected["verdict"], expected["displacement_mm"]),
             f"Historical stock F4 evidence differs: {name}")
        f4[key] = row
    parser_source = repo / PRIOR_PROFILE_PARSER
    exact(parser_source, PROFILE_CHECK)
    parser = runpy.run_path(str(parser_source))
    historical = stock_profile(plan, raw, parser, 0, archived["9119/profile.log"])
    gate = full_gates(plan, parser, historical)
    history = json.loads(archived["9119/result.json"])
    need(history == {"id": fixture["level"], "long_settle_passed": True,
                     "profile": historical["counts"], "failed_filter": 6}
         and gate["failed_filter"] == history["failed_filter"], "Historical terminal gate differs")

    overlays = {name: exact(HERE / name, digest) for name, digest in OVERLAY.items()}
    backwards = subprocess.check_output(
        ["patch", "--batch", "--silent", "--reverse", "--output=-", str(HERE / "certificate_solver.gd")],
        input=exact(HERE / "certificate-solver.patch", PATCH),
    )
    need(backwards == git("show", f"{revision}:{STOCK_SOLVER}")
         and sha(backwards) == plan["stock_source_sha256"][STOCK_SOLVER],
         "Observer reverse patch does not recover the exact measured stock solver")

    terminal = json.loads(exact(HERE / "terminal.json", TERMINAL_SHA256))
    stock["check_output_errors"]((HERE / "import.log").read_text(encoding="utf-8").splitlines())
    need(list(terminal["arms"]) == controls["order"] == [FULL, OBSERVE]
         and controls["max_native_measurements"] == 2 and controls["retries"] == 0
         and controls["solver"]["base_shots_override"] == controls["solver"]["depth_cap"] == 9,
         "Measured pair, ammo, cap or run count differs")
    projects = set()
    for arm in terminal["arms"].values():
        argv = arm["argv"]
        need(Path(argv[0]).is_absolute() and Path(argv[3]).is_absolute(), "Recorded command paths differ")
        projects.add(argv[3])
    need(len(projects) == 1, "The two arms name different isolated projects")
    result = check_run((plan, raw, stock, parser, overlays), HERE)
    need(result == terminal["comparison"], "Measured pair readback differs")
    full, observer = result["full"], result["observer"]
    need(full == historical and gate == result["full_stock_gates"],
         "Fresh full profile did not preserve the exact historical counts, rosters and charges")

    depth = observer["certificate_depth"]
    matched = (
        depth == 2 and len(full["counts"]) > depth
        and observer["counts"] == full["counts"][:depth] == [2, 4]
        and observer["rosters"] == full["rosters"][:depth]
        and depth < fixture["target_depth"] - 1
        and observer["counts"][depth - 1] == len(effective) - 1
    )
    cost = result["comparable_simulation_cost"]
    if matched:
        difference = observer["simulations"] - full["simulations"]
        need(result["validation"] == "matched_cutoff" and (full["simulations"], observer["simulations"]) == (390, 245)
             and cost == {"delta_observer_minus_full": difference, "saved_simulations": -difference}
             and difference < 0, "Comparable cut-off cost differs")
    else:
        need(result["validation"] == "parity_miss" and cost is None, "A parity miss has comparable cost")

    if raw_run is not None:
        for path in ("level_9119.json", "terminal.json", "import.log", f"{FULL}/profile.log", f"{OBSERVE}/profile.log"):
            need((raw_run / path).read_bytes() == (HERE / path).read_bytes(), f"Original run differs: {path}")
    if raw_archive is not None:
        for original, relative in archived_paths.items():
            need((raw_archive / original).read_bytes() == (HERE / relative).read_bytes(),
                 f"Historical archive differs: {original}")
    return {"status": "verified", "verified_stock_reverse_patch": True,
            "historical_f4": f4, "effective_counting_ids": effective, **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="repository with pinned source and earlier archives")
    parser.add_argument("--raw-run", type=Path, help="optionally compare original scratch artifacts byte for byte")
    parser.add_argument("--raw-archive", type=Path, help="optionally compare original historical v0 files byte for byte")
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.repo, args.raw_run, args.raw_archive), indent=2))
    except (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
