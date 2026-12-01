"""Verify the frozen prospective profile pair and prior F4 evidence offline."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys

from run_profile_pair import (
    F4_TERMINAL, FULL, HERE, OBSERVE, OVERLAY, PATCH, PROFILE_CHECK, STOCK_SOLVER,
    command, compare, exact, need, observed_profile, sha, stock_profile,
)


RUNNER_MANIFEST = "ce59e57b277fd6d9ec742b6cb450100fbcd7f9ad4d644f33c93f79e23b23d0e8"
TERMINAL_SHA256 = "e2b35577281227f0f040b6b8abf1e3fa47319cf49b7029e65a6952de51a809f5"
F4_PATH = Path("docs/verification/alpine_9101_prospective_f4")
F4_MANIFEST = "635487c28ed36ff77bd9376caedfb3d115d81de3bbeba4ed2d02d8091babe2ab"
LIBRARY = Path("docs/verification/alpine_9105_product_order")
PROFILE_PARSER = Path("docs/verification/alpine_9105_product_order_profile/check_profile.py")


def verify_manifest(directory, name, digest, alternates=None):
    alternates = alternates or {}
    for line in exact(directory / name, digest).decode().splitlines():
        expected, relative = line.split(maxsplit=1)
        exact(alternates.get(relative, directory) / relative, expected)


def check(repo, f4_archive=None, raw_run=None):
    f4 = f4_archive if f4_archive is not None else repo / F4_PATH
    verify_manifest(f4, "SHA256SUMS", F4_MANIFEST)
    verify_manifest(HERE, "profile-runner.sha256", RUNNER_MANIFEST,
                    {"plan.json": f4, "run_f4.py": f4})
    f4_result = json.loads(subprocess.check_output(
        [sys.executable, "-B", str(f4 / "check.py"), "--repo", str(repo)]
    ))
    plan_raw = (f4 / "plan.json").read_bytes()
    plan = json.loads(plan_raw)
    raw = exact(f4 / "level_9101.json", f4_result["fixture_sha256"])
    f4_receipt = json.loads(exact(f4 / "terminal.json", F4_TERMINAL))
    need(f4_result["status"] == "verified" and f4_result["scope"] == "F4_only"
         and f4_result["f4_verdict"] == f4_receipt["f4_verdict"] == "pass"
         and f4_receipt["fixture_sha256"] == sha(raw), "Prior F4 evidence or fixture differs")
    controls = plan["controls"]
    need([stage["name"] for stage in controls["stages"]] == ["F4_short", "F4_long", FULL, OBSERVE]
         and controls["profile_process_max"] == 2 and controls["retries"] == 0
         and controls["solver"]["base_shots_override"] == controls["solver"]["depth_cap"] == 5,
         "Frozen matched profile controls differ")

    overlay_sources = {name: exact(HERE / name, digest) for name, digest in OVERLAY.items()}
    backwards = subprocess.check_output(
        ["patch", "--batch", "--silent", "--reverse", "--output=-", str(HERE / "certificate_solver.gd")],
        input=exact(HERE / "certificate-solver.patch", PATCH),
    )
    stock_solver = subprocess.check_output(
        ["git", "--no-optional-locks", "-C", str(repo),
         "show", f"{plan['revision']}:{STOCK_SOLVER}"]
    )
    need(backwards == stock_solver and sha(backwards) == plan["source_sha256"][STOCK_SOLVER],
         "Observer reverse patch does not recover the exact measured stock solver")

    stock_pins = runpy.run_path(str(f4 / "run_f4.py"))["STOCK_HELPERS"]
    library = repo / LIBRARY
    for name, digest in stock_pins.items():
        exact(library / name, digest)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(library))
    try:
        stock = runpy.run_path(str(library / "run_order.py"))
    finally:
        sys.path.pop(0)
    parser_source = repo / PROFILE_PARSER
    exact(parser_source, PROFILE_CHECK)
    parser = runpy.run_path(str(parser_source))

    terminal = json.loads(exact(HERE / "terminal.json", TERMINAL_SHA256))
    need(terminal["status"] == "complete" and terminal["plan_sha256"] == sha(plan_raw)
         and (terminal["revision"], terminal["tree"]) == (plan["revision"], plan["tree"])
         and terminal["fixture_sha256"] == sha(raw) and terminal["f4_terminal_sha256"] == F4_TERMINAL
         and terminal["overlays"] == {name: sha(data) for name, data in overlay_sources.items()}
         and terminal["project_unchanged_after_import"] is True and list(terminal["arms"]) == [FULL, OBSERVE],
         "Measured pair identity, cleanup or fixed order differs")
    import_log = exact(HERE / "import.log", terminal["import"]["log_sha256"])
    need(terminal["import"]["exit"] == 0, "Isolated project import failed")
    stock["check_output_errors"](import_log.decode().splitlines())

    results = {}
    archived_paths = ["terminal.json", "import.log"]
    projects = set()
    for arm, record in terminal["arms"].items():
        argv = record["argv"]
        project = Path(argv[3])
        projects.add(project)
        need(Path(argv[0]).is_absolute() and project.is_absolute() and argv == command(argv[0], argv[3], arm)
             and record["status"] == "complete"
             and record["fixture_sha256_before"] == record["fixture_sha256_after"] == sha(raw),
             f"{arm}: native command or installed fixture differs")
        relative = f"{arm}/profile.log"
        archived_paths.append(relative)
        log = exact(HERE / relative, record["log_sha256"])
        if arm == FULL:
            metrics = stock_profile(plan, raw, parser, record["exit"], log)
        else:
            metrics = observed_profile(plan, raw, stock, record["exit"], log)
        need(metrics == record["metrics"], f"{arm}: raw profile disagrees with receipt")
        results[arm] = metrics
    need(len(projects) == 1, "The two arms name different isolated projects")

    full, observer = (results[arm] for arm in (FULL, OBSERVE))
    supply, target = f4_result["counting_supply"], plan["selection"]["target_depth"]
    counts = full["counts"]
    required = min(supply - 1, counts[min(target, len(counts)) - 1])
    crossing = next(index for index, value in enumerate(counts, 1) if value >= required)
    gates = parser["stock_gates"](counts, target, supply)
    need(required == gates["required"] and crossing == gates["first_crossing"]
         and counts[0] <= 0.65 * required and crossing in range(target - 1, target + 2)
         and gates["failed_filter"] is None, "Matched profile gate arithmetic differs")
    result = compare(full, observer, gates)
    need(result == terminal["comparison"] and result["validation"] == "matched_no_cutoff"
         and result["comparable_simulation_cost"] is None and observer["certificate_depth"] == 0
         and counts == observer["counts"] == [6, 8, 9, 11, 12]
         and full["rosters"] == observer["rosters"] and full["simulations"] == observer["simulations"] == 577
         and all(value < supply - 1 for value in counts[:target - 2]),
         "Matched no-cutoff disposition differs")

    if raw_run is not None:
        for path in archived_paths:
            need((raw_run / path).read_bytes() == (HERE / path).read_bytes(), f"Original differs: {path}")
        need((raw_run / "level_9101.json").read_bytes() == raw, "Original raw fixture differs")
    return {"status": "verified", "fixture_sha256": sha(raw), "profile_processes": len(results),
            "verified_stock_reverse_patch": True, **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="repository with pinned source and earlier archives")
    parser.add_argument("--f4-archive", type=Path, help="override the repository-relative F4 archive path")
    parser.add_argument("--raw-run", type=Path, help="optionally compare original scratch artifacts byte for byte")
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.repo, args.f4_archive, args.raw_run), indent=2))
    except (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
