"""Recompute the archived 1,200-tick order comparison without running Godot."""

import argparse
from decimal import Decimal
import json
from pathlib import Path
import subprocess

from run_long import PLAN, PLAN_SHA256, bound, chain_sha, git, require, stock_helpers


HERE = Path(__file__).resolve().parent
SHORT_PATH = Path("docs/verification/alpine_9105_product_order")
SHORT_MANIFEST = "cf5e86a44a41ca8e3503c6028b2c2e1e1634e5fb1181e506b030a621621253e3"
RUNNER_MANIFEST = "281bf867754cd41a6d63822c58a5177ab51d27ff1c7cbc8a97ff1c96bb95db3f"
TERMINAL_SHA256 = "a502815e430e93be74a14eb4f3a80de9516945c85569aa157df56977bec38360"
PASS_LIMITS = {"displacement_mm": 10, "h_mm": 20, "v_mm": 20, "tilt_degrees": 2}


def verify_manifest(directory, name, digest):
    for line in bound(directory / name, digest).decode().splitlines():
        expected, relative = line.split(maxsplit=1)
        bound(directory / relative, expected)


def check(repo, raw_run=None):
    plan = json.loads(bound(PLAN, PLAN_SHA256))
    verify_manifest(HERE, "runner.sha256", RUNNER_MANIFEST)
    terminal = json.loads(bound(HERE / "terminal.json", TERMINAL_SHA256))
    revision = plan["revision"]
    controls = plan["controls"]
    order = controls["fixed_order"]
    require(git(repo, "rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"],
            "Measured Git tree differs")
    for path, digest in plan["source_sha256"].items():
        require(chain_sha(git(repo, "show", f"{revision}:{path}")) == digest, f"Stock source differs: {path}")
    require(terminal["status"] == "complete" and terminal["revision"] == revision
            and terminal["plan_sha256"] == PLAN_SHA256 and terminal["tree"] == plan["tree"]
            and terminal["order"] == order and list(terminal["lanes"]) == order
            and terminal["project_unchanged_after_import"] is True, "Long terminal scope or cleanup differs")

    short = repo / SHORT_PATH
    verify_manifest(short, "SHA256SUMS", SHORT_MANIFEST)
    previous = plan["prior_short"]
    earlier = {}
    for name, digest in previous["archive_sha256"].items():
        actual = "SHA256SUMS.initial" if name == "SHA256SUMS" else name
        earlier[name] = bound(short / actual, digest)
    prior_plan, prior_ledger, prior_terminal = (
        json.loads(earlier[name]) for name in ("plan.json", "ledger.json", "terminal.json")
    )
    require(prior_plan["revision"] == prior_ledger["revision"] == prior_terminal["revision"] == previous["revision"]
            and prior_terminal["status"] == "complete" and len(prior_terminal["pairs"]) == 2,
            "Prior short-run identity differs")
    for arm in order:
        require([pair[arm]["displacement_mm"] for pair in prior_terminal["pairs"]] == previous[f"{arm}_mm"]
                and [pair[arm]["verdict"] for pair in prior_terminal["pairs"]] == previous[f"{arm}_verdicts"],
                f"Prior short readback differs: {arm}")

    fixture = plan["fixture"]
    neutral = git(repo, "show", f"{revision}:{fixture['neutral_repo_path']}")
    require(chain_sha(neutral) == fixture["neutral_sha256"], "Pinned neutral fixture differs")
    reverse = bound(short / fixture["reverse_ground_archive_file"], fixture["reverse_ground_sha256"])
    swap = json.loads(neutral)
    products = swap["products"]
    require(len(products) == fixture["objects"] and [products[i]["id"] for i in (0, 2)] == ["p01", "p03"],
            "Neutral products differ")
    products[0], products[2] = products[2], products[0]
    require(swap == json.loads(reverse), "Reversal changes more than slots 0 and 2")
    digests = {arm: chain_sha(raw) for arm, raw in (("neutral", neutral), ("reverse_ground", reverse))}
    require(prior_ledger["neutral"]["sha256"] == digests["neutral"]
            and prior_ledger["reverse_ground"]["sha256"] == digests["reverse_ground"],
            "Short and long fixture hashes differ")

    history = git(repo, "show", f"{revision}:{fixture['historical_ledger_repo_path']}")
    require(chain_sha(history) == fixture["historical_ledger_sha256"], "Historical long ledger differs")
    matched, = (row for row in json.loads(history)["cases"]
                if (row["seed"], row["level"]) == (fixture["seed"], fixture["level"]))
    old_long, = (row for row in matched["endpoints"] if row["ticks"] == controls["ticks"])
    require(matched["fixture_sha256"] == digests["neutral"], "Historical long fixture differs")

    helpers = stock_helpers(short, prior_ledger)
    import_log = (HERE / "import.log").read_bytes()
    require(terminal["import"] == {"exit": 0, "log_sha256": chain_sha(import_log)}, "Import receipt differs")
    helpers["check_output_errors"](import_log.decode().splitlines())
    preserved = ["import.log", "terminal.json"]
    metrics = {}
    project_paths = set()
    for index, arm in enumerate(order, 1):
        lane = f"{index}-{arm}"
        receipt_path, log_path = f"{lane}/receipt.json", f"{lane}/stability.log"
        preserved.extend((receipt_path, log_path))
        receipt = json.loads((HERE / receipt_path).read_bytes())
        log = (HERE / log_path).read_bytes()
        require(receipt == terminal["lanes"][arm] and receipt["arm"] == arm and receipt["status"] == "complete"
                and receipt["log_sha256"] == chain_sha(log)
                and receipt["fixture_sha256"] == receipt["fixture_sha256_after"] == digests[arm],
                f"{lane}: receipt differs")
        argv = receipt["argv"]
        project_paths.add(argv[3])
        require(Path(argv[0]).is_absolute() and Path(argv[3]).is_absolute()
                and argv[1:] == [argv[3] if arg == "<private-box>" else arg for arg in controls["stage_arguments"]],
                f"{lane}: recorded command differs")
        result = helpers["parse_stage"](log.decode(), receipt["exit"], plan)
        require(receipt["metrics"] == result, f"{lane}: raw stock output disagrees with receipt")
        if result["verdict"] == "PASS":
            require(all(Decimal(result[name]) <= limit for name, limit in PASS_LIMITS.items()),
                    f"{lane}: PASS contradicts a printed metric limit")
        metrics[arm] = result
    require(len(project_paths) == 1, "The two receipts name different private projects")

    neutral_metrics, reverse_metrics = (metrics[arm] for arm in order)
    readout = {("worst_component_item" if name == "worst" else name): value
               for name, value in neutral_metrics.items()}
    historical_match = readout == plan["readout"]["neutral_expected"]
    neutral_raw_match = terminal["lanes"]["neutral"]["log_sha256"] == old_long["log_sha256"]
    outcome = {
        "neutral_matches_historical_long": historical_match,
        "neutral_log_matches_historical_long": neutral_raw_match,
        "reverse_minus_neutral_mm": format(
            Decimal(reverse_metrics["displacement_mm"]) - Decimal(neutral_metrics["displacement_mm"]), ".2f"
        ),
        "historical_comparison": reverse_metrics["verdict"].lower() if historical_match else "indeterminate",
    }
    require(all(terminal[key] == value for key, value in outcome.items()), "Long comparison differs")

    if raw_run is not None:
        for relative in preserved:
            require((raw_run / relative).read_bytes() == (HERE / relative).read_bytes(), f"Original differs: {relative}")
        require((raw_run / "neutral.json").read_bytes() == neutral and
                (raw_run / "reverse_ground.json").read_bytes() == reverse, "Original fixture bytes differ")
    return {"status": "verified", "ticks": controls["ticks"], "order": order, "metrics": metrics, **outcome}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="repository with pinned Git history and prior archive")
    parser.add_argument("--raw-run", type=Path, help="optionally compare original scratch artifacts byte for byte")
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.repo, args.raw_run), indent=2))
    except (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
