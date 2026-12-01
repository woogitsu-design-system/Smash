"""Recompute the sealed F6 pilot's local calibration and exact replay results."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def verify(repo):
    for line in (HERE / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        need(sha(HERE / name) == expected, f"Archived bytes differ: {name}")
    plan, ledger = (read(HERE / name) for name in ("plan.json", "ledger.json"))
    need(ledger["plan_sha256"] == sha(HERE / "plan.json"), "Plan identity differs")
    for name, digest in plan["source_sha256"].items():
        need(sha(repo / name) == digest, f"Runtime source differs: {name}")
    check = runpy.run_path(str(HERE / "check.py"))["audit"]
    helpers = runpy.run_path(str(repo / "tools/verification/staged_full_solver.py"))
    tally = {"registered_slots": len(plan["cases"]), "eligible_slots": 0, "verified_successes": 0}
    summary = {}
    for seed, row in plan["cases"].items():
        folder = HERE / seed
        case = ledger["cases"][seed]
        stock = read(HERE / row["stock_result"])
        need(stock == case["stock_result"] and stock["id"] == row["level"], f"{seed}: stock result differs")
        if not case["eligible"]:
            need(case["status"] == "skipped" and "lite" not in case, f"{seed}: ineligible case ran")
            continue
        tally["eligible_slots"] += 1
        counts, supply, target = stock["profile"], row["counting_supply"], row["target"]
        need(isinstance(counts, list) and counts and len(counts) <= target + 1 and counts == sorted(counts)
             and all(type(value) is int and 0 <= value <= supply for value in counts), f"{seed}: bad stock profile")
        goal = min(supply - 1, counts[min(target, len(counts)) - 1])
        crossing = next(i for i, count in enumerate(counts, 1) if count >= goal)
        need(stock["failed_filter"] == 6 and stock["long_settle_passed"] and counts[0] <= 0.65 * goal
             and crossing == row["first_crossing"] < target - 1 and goal == row["required"],
             f"{seed}: stock early-F6 eligibility differs")
        raw, calibrated = (HERE / row[key] for key in ("raw", "calibrated"))
        board = read(raw)
        board["goal"]["required"] = goal
        if board["goal"]["type"] == "remove_percent":
            board["goal"]["percent"] = 100 * goal // supply
        need(sha(raw) == row["raw_sha256"] and sha(calibrated) == row["calibrated_sha256"]
             and calibrated.read_bytes() == (json.dumps(board, indent=1) + "\n").encode()
             and board["stars"]["three_star_max_shots"] == row["cap"], f"{seed}: calibration differs")
        proof = f"solution_{row['level']}.json"
        lite = case["lite"]
        if "replay" in lite:
            exact = check(calibrated, folder / "lite" / proof, folder / "lite/replay.log", target, "lite",
                          helpers, read(folder / "lite/verification.json")["native_exit"])
            need(exact == read(folder / "lite/verification.json") == lite["replay"], f"{seed}: lite replay differs")
        if "full" not in case:
            need(lite["status"] != "passed", f"{seed}: required full continuation absent")
            continue
        full = case["full"]
        detail = read(HERE / full["summary"])
        stage_rows = detail["stages"]
        need(lite["status"] == "passed" and
             [(r["beam"], r["offsets"]) for r in stage_rows] == [tuple(v) for v in plan["width_first"]][:len(stage_rows)]
             and sum(r["search_sims"] for r in stage_rows) == detail["search_simulations"] == full["search_simulations"],
             f"{seed}: width-first schedule or charged cost differs")
        last = stage_rows[-1]
        success = False
        for stage in stage_rows:
            stage_dir = folder / "full" / f"beam{stage['beam']}-offset{stage['offsets']}"
            need(read(stage_dir / "result.json") == stage and sha(stage_dir / proof) == stage["proof_sha256"],
                 f"{seed}: archived stage or exact proof differs")
        if full["status"] == "verified_win":
            winner = folder / "full" / f"beam{last['beam']}-offset{last['offsets']}"
            exact = check(calibrated, winner / proof, winner / "replay.log", target, "full", helpers, last["replay_exit"])
            need(exact == read(HERE / full["verification"]) and exact["replay"] == last["replay"],
                 f"{seed}: full replay differs")
            success = exact["in_window_and_f8"] and exact["full_route_opening"]["passes_f5_opening_rule"]
        need(success is full["primary_success"], f"{seed}: primary decision differs")
        tally["verified_successes"] += int(success)
        summary[seed] = {"lite": lite["status"], "full": full["status"], "primary_success": success}
    need(tally == ledger["primary"], "Primary denominator or success tally differs")
    return {"status": "verified", "primary": tally, "cases": summary}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, default=HERE.parents[2])
    args = cli.parse_args()
    try:
        print(json.dumps(verify(args.repo), indent=2, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError) as error:
        cli.exit(2, f"Held-out F6 archive rejected: {error}\n")
