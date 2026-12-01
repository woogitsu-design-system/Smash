"""Verify the original-order diagnostic and its separately measured comparators."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess

from run_neutral import PLAN, PLAN_SHA, SCOPE, exact, need, sha


HERE = Path(__file__).resolve().parent
RUNNER_MANIFEST = "08ac205269a5018d3e32b612f56de6ca08fc667a1b42220408dfbba5dac2cd59"
TERMINAL_SHA256 = "0e8c5cf63692fc8c2236c60b968e8a5368fa40699da5c4e43f23911fa9f168a6"
ARCHIVES = {
    "short": ("alpine_9105_product_order", "cf5e86a44a41ca8e3503c6028b2c2e1e1634e5fb1181e506b030a621621253e3"),
    "long": ("alpine_9105_product_order_long", "6385b8f5b49c2a40fb34d90c65126eb15d339b84bbf0cfae8269edbb43ad4387"),
    "profile": ("alpine_9105_product_order_profile", "ec0a5f8e4c6e05ce5340d9efe7c42f0654876be47d169b0c7c9007dc51ae5e3e"),
}


def verify_manifest(directory, name, digest):
    for line in exact(directory / name, digest).decode().splitlines():
        expected, relative = line.split(maxsplit=1)
        exact(directory / relative, expected)


def check(repo, raw_run=None):
    verify_manifest(HERE, "runner.sha256", RUNNER_MANIFEST)
    plan = json.loads(exact(PLAN, PLAN_SHA))
    fixture, prior, controls = (plan[key] for key in ("fixture", "prior", "controls"))
    revision = plan["revision"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Measured Git tree differs")
    for path, digest in plan["source_sha256"].items():
        need(sha(git("show", f"{revision}:{path}")) == digest, f"Measured source differs: {path}")

    archives = {}
    for key, (name, digest) in ARCHIVES.items():
        archives[key] = repo / "docs" / "verification" / name
        verify_manifest(archives[key], "SHA256SUMS", digest)
    profile_dir = archives["profile"]
    profile_reader = runpy.run_path(str(profile_dir / "check_profile.py"))["readback"]

    neutral = exact(repo / fixture["archive_path"], fixture["sha256"])
    need(neutral == git("show", f"{revision}:{fixture['archive_path']}"), "Original fixture differs from measured Git")
    reverse = exact(archives["short"] / "reverse_ground.json", prior["reversal_fixture_sha256"])
    swapped = json.loads(neutral)
    items = swapped["products"]
    need(len(items) == fixture["objects"] and [item["id"] for item in items[:4]] == fixture["product_prefix"],
         "Original product order differs")
    items[0], items[2] = items[2], items[0]
    need(swapped == json.loads(reverse), "Reversal changes more than slots 0 and 2")

    long_dir = archives["long"]
    long = json.loads(exact(long_dir / "terminal.json", prior["original_F4_long_terminal_sha256"]))
    need(long["status"] == "complete" and long["neutral_matches_historical_long"] is True
         and long["project_unchanged_after_import"] is True and long["historical_comparison"] == "pass",
         "Long F4 comparison differs")
    for index, (arm, log_sha, fixture_sha, verdict, exit_code, distance) in enumerate((
        ("neutral", prior["original_F4_long_log_sha256"], fixture["sha256"], "FAIL", 1,
         prior["original_F4_short_and_long_mm"]),
        ("reverse_ground", "bf60f347d5650d9e3b22d86da940e95467f115d1bf72d17f826e1ae564764df1",
         prior["reversal_fixture_sha256"], "PASS", 0, "4.71"),
    ), 1):
        lane = long["lanes"][arm]
        exact(long_dir / f"{index}-{arm}/stability.log", log_sha)
        need(lane == json.loads((long_dir / f"{index}-{arm}/receipt.json").read_bytes())
             and lane["status"] == "complete" and lane["exit"] == exit_code and lane["log_sha256"] == log_sha
             and lane["fixture_sha256"] == lane["fixture_sha256_after"] == fixture_sha
             and lane["metrics"]["verdict"] == verdict and lane["metrics"]["displacement_mm"] == distance,
             f"Long {arm} F4 evidence differs")

    reverse_plan = json.loads(exact(profile_dir / "plan.json", prior["reversal_profile_plan_sha256"]))
    controls_matched = ("native_search_processes", "profile_depth_cap", "retries", "timeout_seconds",
                        "stage_arguments", "environment", "effective")
    need(reverse_plan["revision"] == revision and reverse_plan["tree"] == plan["tree"]
         and reverse_plan["source_sha256"] == plan["source_sha256"] and reverse_plan["engine"] == plan["engine"]
         and all(reverse_plan["controls"][key] == controls[key] for key in controls_matched)
         and reverse_plan["fixture"]["sha256"] == sha(reverse), "Reversal profile controls differ")
    reverse_log = exact(profile_dir / "profile.log", prior["reversal_profile_log_sha256"])
    reverse_receipt = json.loads(exact(profile_dir / "terminal.json", prior["reversal_profile_terminal_sha256"]))
    reversal = profile_reader(reverse_plan, reverse, reverse_log, reverse_receipt["profile_exit"])
    need(reverse_receipt["status"] == "complete" and reverse_receipt["revision"] == revision
         and reverse_receipt["project_unchanged_after_import"] is True
         and reversal == reverse_receipt["readback"] and reversal["failed_filter"] == 5,
         "Measured reversal profile differs")

    terminal = json.loads(exact(HERE / "terminal.json", TERMINAL_SHA256))
    need(terminal["status"] == "complete" and terminal["scope"] == SCOPE
         and terminal["plan_sha256"] == PLAN_SHA and terminal["revision"] == revision and terminal["tree"] == plan["tree"]
         and terminal["official_original_failed_filter"] == 4 and terminal["project_unchanged_after_import"] is True,
         "Diagnostic terminal identity or cleanup differs")
    need(terminal["fixture_sha256_before"] == terminal["fixture_sha256_after"] == sha(neutral),
         "Installed original fixture differs")
    argv = terminal["profile_argv"]
    need(Path(argv[0]).is_absolute() and Path(argv[3]).is_absolute()
         and argv[1:] == [argv[3] if arg == "<private-box>" else arg for arg in controls["stage_arguments"]]
         and controls["native_search_processes"] == 1 and controls["retries"] == 0,
         "Diagnostic native command differs")
    exact(HERE / "import.log", terminal["import"]["log_sha256"])
    need(terminal["import"]["exit"] == 0, "Diagnostic project import failed")
    log = exact(HERE / "profile.log", terminal["profile_log_sha256"])
    original = profile_reader(plan, neutral, log, terminal["profile_exit"])

    q = reversal["required"]
    limit = 0.65 * q
    profiles = {"original": original, "reverse_ground": reversal}
    diagnostic = {}
    for arm, result in profiles.items():
        counts = result["counts"]
        target = fixture["target_depth"]
        required = min(fixture["effective_goal_supply"] - 1, counts[min(target, len(counts)) - 1])
        need(result["required"] == required == q == 19 and result["opening_removals"] == counts[0] > limit
             and result["failed_filter"] == 5 and result["first_crossing"] is None,
             f"{arm}: diagnostic F5 disposition differs")
        diagnostic[arm] = {key: value for key, value in result.items() if key != "failed_filter"}
        diagnostic[arm]["diagnostic_failed_filter"] = 5

    comparison = {
        "scope": SCOPE,
        "official_failed_filter": {"original": 4, "reverse_ground": 5},
        "diagnostic_profile": diagnostic,
        "original_minus_reversal_opening": original["opening_removals"] - reversal["opening_removals"],
        "common_q": q,
        "common_opening_max_integer": int(limit),
        "common_opening_check": {arm: result["opening_removals"] <= limit for arm, result in profiles.items()},
        "original_minus_reversal_counts_at_shared_depths": [
            a - b for a, b in zip(original["counts"], reversal["counts"])
        ],
    }
    need(comparison == terminal["comparison"], "Diagnostic terminal arithmetic differs")

    if raw_run is not None:
        for path in ("terminal.json", "profile.log", "import.log"):
            need((raw_run / path).read_bytes() == (HERE / path).read_bytes(), f"Original differs: {path}")
        need((raw_run / "neutral.json").read_bytes() == neutral, "Original raw fixture differs")
    return {"status": "verified", **comparison, "F6_status": "unreached"}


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
