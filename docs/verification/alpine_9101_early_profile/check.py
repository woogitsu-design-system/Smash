"""Verify the frozen 104/9101 prefix probe and its archived comparison offline."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess

from run_prefix_profile import (
    ADAPTER_SHA, COHORT_COMMIT, HERE, PLAN_SHA, PROFILE_CHECK_SHA, check_run,
    exact, need, sha, stock_helpers, verify_selection,
)


RUNNER_MANIFEST = "4027c9d49218c6b2bd201946bb5d076d065833420c6ee527112896d5e6e547be"
TERMINAL_SHA256 = "23158120face606fb491766fe1fe455dc19b37a030bb90ef9405fe6a308d8917"
PRIOR_PROFILE_PARSER = Path("docs/verification/alpine_9105_product_order_profile/check_profile.py")
PRIOR_STABILITY_PARSER = Path("docs/verification/alpine_9105_product_order")


def check(repo, raw_run=None, raw_archive=None):
    manifest = exact(HERE / "runner.sha256", RUNNER_MANIFEST)
    for line in manifest.decode().splitlines():
        digest, relative = line.split(maxsplit=1)
        exact(HERE / relative, digest)
    plan = json.loads(exact(HERE / "plan.json", PLAN_SHA))
    exact(HERE / "prefix_profile.gd", ADAPTER_SHA)
    fixture, controls, selection = (plan[key] for key in ("fixture", "controls", "selection"))
    solver = controls["solver"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    revision = plan["revision"]
    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Measured Git tree differs")
    for path, digest in plan["stock_source_sha256"].items():
        from_revision = git("show", f"{revision}:{path}")
        need(sha(from_revision) == digest, f"Stock source differs: {path}")
    cohort_path = selection["cohort_repo_path"]
    cohort = git("show", f"{COHORT_COMMIT}:{cohort_path}")
    need(cohort == exact(repo / cohort_path, selection["cohort_sha256"]), "Canonical source cohort differs")
    verify_selection(plan, json.loads(cohort))

    archived = {}
    archived_paths = {}
    for name, digest in fixture["archive_sha256"].items():
        relative = f"historical/{Path(name).name}" if name.startswith("9101/") else name
        archived_paths[name] = relative
        archived[name] = exact(HERE / relative, digest)
    raw = archived["level_9101.json"]
    level = json.loads(raw)
    supply = sum(item["counts_for_goal"] and not item.get("protected", False) for item in level["products"])
    need((level["id"], len(level["products"]), supply, level["goal"]["required"])
         == (fixture["level"], fixture["objects"], fixture["counting_supply"], fixture["raw_required"]),
         "Historical authored fixture controls differ")

    stock = stock_helpers(repo / PRIOR_STABILITY_PARSER)
    f4 = {}
    for name, duration in (("settle.log", "3.5"), ("settle20.log", "20.0")):
        context = dict(plan, controls={"duration_label_seconds": duration})
        # The historical log supplies a PASS and zero-failure footer, with no separate process-exit receipt.
        row = stock["parse_stage"](archived[f"9101/{name}"].decode(), 0, context)
        need(row["verdict"] == "PASS", f"Historical stock F4 evidence differs: {name}")
        f4[name] = row

    parser_source = repo / PRIOR_PROFILE_PARSER
    exact(parser_source, PROFILE_CHECK_SHA)
    parse_profile = runpy.run_path(str(parser_source))["parse_profile"]
    original = parse_profile(
        archived["9101/profile.log"].decode(), 0, plan["engine"]["version"],
        dict(fixture, effective_goal_supply=supply, stars=fixture["raw_stars"]),
        raw, solver["archived_depth_cap"],
    )
    counts, cap, target = original["counts"], solver["new_depth_cap"], fixture["target_depth"]
    required = min(supply - 1, counts[min(target, len(counts)) - 1])
    crossing = next(i for i, count in enumerate(counts, 1) if count >= required)
    need(counts == fixture["archived_profile"] and original["simulations"] == fixture["archived_search_simulations"]
         and counts[:cap] == fixture["expected_prefix"]
         and original["rosters"][:cap] == fixture["expected_ordered_left_rosters"],
         "Historical stock profile or pinned rosters differ")
    archived_result = json.loads(archived["9101/result.json"])
    need(archived_result == {"id": fixture["level"], "long_settle_passed": True,
                             "profile": counts, "failed_filter": fixture["archived_first_failed_filter"]}
         and required > 0 and counts[0] <= 0.65 * required and crossing < target - 1
         and archived_result["failed_filter"] == 6, "Historical benchmark did not first reject at F6")

    terminal = json.loads(exact(HERE / "terminal.json", TERMINAL_SHA256))
    stock["check_output_errors"]((HERE / "import.log").read_text(encoding="utf-8").splitlines())
    need(controls["new_native_measurements"] == 1 and controls["retries"] == 0
         and solver["base_shots_override"] == solver["archived_depth_cap"] == 5 and cap == 2,
         "Measured ammo, cap or run count differs")
    result = check_run((plan, raw, original, stock), HERE)
    need(result == terminal["readback"], "Measured prefix readback differs")
    parity = result["prefix"] == counts[:cap] and result["left_rosters"] == original["rosters"][:cap]
    cost = result["comparable_simulation_cost"]
    if parity:
        depth = result["early_joint_rejection_depth"]
        difference = result["capped_simulations"] - original["simulations"]
        need(result["validation"] == "prefix_parity" and depth == cap
             and 1 <= depth < target - 1 and result["prefix"][depth - 1] >= supply - 1
             and cost == {"delta_capped_minus_archived": difference, "relation": "fewer"} and difference < 0,
             "Comparable prefix certificate or cost differs")
    else:
        need(result["validation"] == "prefix_mismatch" and cost is None, "A mismatched prefix has comparable cost")

    if raw_run is not None:
        for path in ("level_9101.json", "terminal.json", "import.log", "profile.log"):
            need((raw_run / path).read_bytes() == (HERE / path).read_bytes(), f"Original run differs: {path}")
    if raw_archive is not None:
        for archive_path, relative in archived_paths.items():
            need((raw_archive / archive_path).read_bytes() == (HERE / relative).read_bytes(),
                 f"Historical archive differs: {archive_path}")
    return {"status": "verified", "measurements": controls["new_native_measurements"],
            "ammo_override": solver["base_shots_override"], "depth_cap": cap,
            "historical_f4": f4, "historical_full_profile": counts, "historical_first_failed_filter": 6,
            **result}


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
