"""Verify the sealed stock profile and recompute the first reached generator rejection."""

import argparse
import json
from pathlib import Path
import subprocess

from check_profile import PLAN_SHA, bound, plan_data, readback, require, sha


HERE = Path(__file__).resolve().parent
RUNNER_MANIFEST = "0005ec11ce92f7c40688ea4a54696be820c5e9b8a189ceb06bf37755c658c866"
TERMINAL_SHA256 = "6504bf20b2a736ecdf9b6e019504749f64cda1bd15a136ff62b3eadc0e55991e"
SHORT_ARCHIVE = Path("docs/verification/alpine_9105_product_order")
SHORT_MANIFEST = "cf5e86a44a41ca8e3503c6028b2c2e1e1634e5fb1181e506b030a621621253e3"
LONG_ARCHIVE = Path("docs/verification/alpine_9105_product_order_long")
LONG_MANIFEST = "6385b8f5b49c2a40fb34d90c65126eb15d339b84bbf0cfae8269edbb43ad4387"


def verify_manifest(directory, name, digest):
    for line in bound(directory / name, digest).decode().splitlines():
        expected, relative = line.split(maxsplit=1)
        bound(directory / relative, expected)


def check(repo, raw_run=None):
    verify_manifest(HERE, "runner.sha256", RUNNER_MANIFEST)
    plan = plan_data()
    fixture = plan["fixture"]
    controls = plan["controls"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    revision = plan["revision"]
    require(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Measured Git tree differs")
    for path, digest in plan["source_sha256"].items():
        require(sha(git("show", f"{revision}:{path}")) == digest, f"Measured source differs: {path}")

    verify_manifest(repo / SHORT_ARCHIVE, "SHA256SUMS", SHORT_MANIFEST)
    verify_manifest(repo / LONG_ARCHIVE, "SHA256SUMS", LONG_MANIFEST)
    raw_fixture = bound(repo / fixture["archive_path"], fixture["sha256"])
    level = json.loads(raw_fixture)
    products = level["products"]
    goal = level["goal"]
    supply = sum(item.get("counts_for_goal", True) and not item.get("protected", False) for item in products)
    require(level["id"] == fixture["level"] and len(products) == fixture["objects"]
            and [item["id"] for item in products[:4]] == fixture["product_prefix"]
            and (goal["type"], goal["required"], goal["percent"], supply)
            == (fixture["type"], fixture["raw_required"], fixture["raw_percent"], fixture["effective_goal_supply"]),
            "Authored fixture control differs")

    long_dir = repo / LONG_ARCHIVE
    long_terminal = json.loads(bound(long_dir / "terminal.json", fixture["long_F4_receipt_sha256"]))
    long_lane = long_terminal["lanes"][fixture["arm"]]
    bound(long_dir / "2-reverse_ground/stability.log", fixture["long_F4_raw_log_sha256"])
    require(long_terminal["status"] == "complete" and long_terminal["historical_comparison"] == "pass"
            and long_lane["status"] == "complete" and long_lane["exit"] == 0
            and long_lane["log_sha256"] == fixture["long_F4_raw_log_sha256"]
            and long_lane["metrics"]["verdict"] == "PASS"
            and long_lane["metrics"]["displacement_mm"] == fixture["long_F4_displacement_mm"]
            and long_lane["fixture_sha256"] == long_lane["fixture_sha256_after"] == fixture["sha256"],
            "Prior long F4 pass differs")

    receipt = json.loads(bound(HERE / "terminal.json", TERMINAL_SHA256))
    require((receipt["plan_sha256"], receipt["revision"], receipt["tree"]) == (PLAN_SHA, revision, plan["tree"])
            and receipt["status"] == "complete" and receipt["project_unchanged_after_import"] is True,
            "Profile receipt identity or cleanup differs")
    require(receipt["fixture_sha256_before"] == receipt["fixture_sha256_after"] == fixture["sha256"],
            "Installed profile fixture differs")
    argv = receipt["profile_argv"]
    require(Path(argv[0]).is_absolute() and Path(argv[3]).is_absolute()
            and argv[1:] == [argv[3] if arg == "<private-box>" else arg for arg in controls["stage_arguments"]]
            and controls["native_search_processes"] == 1 and controls["retries"] == 0, "Recorded profile command differs")
    bound(HERE / "import.log", receipt["import"]["log_sha256"])
    require(receipt["import"]["exit"] == 0, "Profile project import failed")

    raw_log = bound(HERE / "profile.log", receipt["profile_log_sha256"])
    result = readback(plan, raw_fixture, raw_log, receipt["profile_exit"])
    require(result == receipt["readback"], "Recomputed raw profile differs from receipt")
    counts = result["counts"]
    target = fixture["target_depth"]
    required = min(supply - 1, counts[min(target, len(counts)) - 1])
    limit = 0.65 * required
    require(result["required"] == required and result["opening_removals"] == counts[0] > limit
            and result["failed_filter"] == 5 and result["first_crossing"] is None, "F5/F6 disposition differs")

    if raw_run is not None:
        for path in ("terminal.json", "profile.log", "import.log"):
            require((raw_run / path).read_bytes() == (HERE / path).read_bytes(), f"Original differs: {path}")
        require((raw_run / "reverse_ground.json").read_bytes() == raw_fixture, "Original fixture bytes differ")
    return {"status": "verified", "previous_long_F4": "pass", **result,
            "F5_opening_limit": limit, "F6_status": "unreached"}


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
