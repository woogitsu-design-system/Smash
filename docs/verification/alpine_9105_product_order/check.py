"""Recompute the sealed two-pair result without running Godot."""

import argparse
from decimal import Decimal
import json
from pathlib import Path
import re
import subprocess

from prepare import PLAN_SHA256, prepare, require, sha
from run_order import NEUTRAL, classify, parse_stage


ROOT = Path(__file__).resolve().parent
PRINTED_PASS_LIMITS = {"displacement_mm": 10, "h_mm": 20, "v_mm": 20, "tilt_degrees": 2}


def read(relative):
    return json.loads((ROOT / relative).read_bytes())


def check(repo, raw_run=None):
    plan, fixtures = prepare(repo)
    ledger = read("ledger.json")
    terminal = read("terminal.json")
    require(ledger["formal_run_count"] == 1 and ledger["plan_sha256"] == PLAN_SHA256,
            "Frozen plan or formal run count differs")
    for path, key in (("prepare.py", "transformer_sha256"), ("run_order.py", "runner_sha256"),
                      ("runner.sha256", "runner_manifest_sha256"), ("terminal.json", "terminal_sha256")):
        require(sha((ROOT / path).read_bytes()) == ledger[key], f"{path} hash differs")
    require(ledger["neutral"] == {"repo_path": plan["fixture"]["neutral_repo_path"], "sha256": sha(fixtures["neutral"])},
            "Neutral fixture provenance differs")
    require(ledger["reverse_ground"] == {"path": "reverse_ground.json", "sha256": sha(fixtures["reverse_ground"])}
            and (ROOT / "reverse_ground.json").read_bytes() == fixtures["reverse_ground"], "Treatment bytes differ")
    require(terminal["plan_sha256"] == PLAN_SHA256 and terminal["revision"] == ledger["revision"] == plan["revision"]
            and terminal["status"] == "complete" and terminal["project_unchanged_after_import"] is True,
            "Terminal identity, cleanup or status differs")
    require(terminal["import"] == {"exit": 0, "log_sha256": sha((ROOT / "import.log").read_bytes())},
            "Import receipt differs")

    lanes = iter(ledger["lanes"])
    require(len(ledger["lanes"]) == plan["controls"]["max_processes"], "Expected exactly four lanes")
    pairs = []
    for pair_index, order in enumerate(plan["controls"]["fixed_pairs"], 1):
        pair = {}
        pairs.append(pair)
        for stage_index, arm in enumerate(order, 1):
            evidence = next(lanes)
            lane = f"{pair_index}-{stage_index}-{arm}"
            log_name, receipt_name = f"{lane}/stability.log", f"{lane}/receipt.json"
            require(evidence["pair"] == pair_index and evidence["order"] == stage_index and evidence["arm"] == arm
                    and evidence["log"] == log_name and evidence["receipt"] == receipt_name, f"{lane} is out of order")
            receipt = read(receipt_name)
            log = (ROOT / log_name).read_bytes()
            require(receipt["arm"] == arm and receipt["argv"] == ["<pinned-godot>", *plan["controls"]["stage_arguments"]]
                    and receipt["status"] == "complete" and receipt["log_sha256"] == sha(log)
                    and receipt["fixture_sha256"] == receipt["fixture_sha256_after"] == sha(fixtures[arm]),
                    f"{lane} receipt differs")
            raw_digest = receipt["raw_receipt_sha256"]
            require(raw_digest == evidence["raw_receipt_sha256"] and re.fullmatch(r"[a-f0-9]{64}", raw_digest),
                    f"{lane} raw receipt pin differs")
            if raw_run is not None:
                require((raw_run / log_name).read_bytes() == log
                        and sha((raw_run / receipt_name).read_bytes()) == raw_digest, f"{lane} raw bytes differ")
            result = parse_stage(log.decode("utf-8"), receipt["exit"], plan)
            if result["verdict"] == "PASS":
                for field, limit in PRINTED_PASS_LIMITS.items():
                    require(Decimal(result[field]) <= limit,
                            f"{lane} PASS exceeds stock printed {field} limit ({limit})")
            require(result == receipt["metrics"] and (arm != "neutral" or result == NEUTRAL),
                    f"{lane} measured metrics differ")
            pair[arm] = result

    outcome = classify(pairs)
    require(pairs == terminal["pairs"] and all(terminal[key] == value for key, value in outcome.items()),
            "Terminal pair result differs")
    if raw_run is not None:
        for path in ("terminal.json", "import.log", "reverse_ground.json"):
            require((raw_run / path).read_bytes() == (ROOT / path).read_bytes(), f"{path} raw bytes differ")
        require((raw_run / "neutral.json").read_bytes() == fixtures["neutral"], "Raw neutral fixture differs")
    return outcome


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--raw-run", type=Path, help="optionally confirm exact source receipts and logs")
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.repo, args.raw_run), indent=2))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
