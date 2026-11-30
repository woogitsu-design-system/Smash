"""Recalculate the archived Alpine goal limits without Godot or repository history."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

BENCHMARK = {
    "revision": "528681d0d79f9ac3f12062bc6504d870b55554db",
    "path": "tools/gameplay/gen/benchmark.py",
    "sha256": "e715f9765bc00785a69561745c8008bd27e2b9ce9a077d52d6381f900b9eea96",
}
SCAN_SHA256 = "3ecd02c8cde146b99d24d24811181cdb932de19865660655d1c6ff6df5286c2f"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def is_sha256(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def stock_goal(profile, supply, target):
    return min(supply - 1, profile[min(target, len(profile)) - 1]) if profile else 0


def first_shot(profile, goal):
    return next((shot for shot, removed in enumerate(profile, 1) if removed >= goal), 0)


def first_failed_gate(profile, goal, target):
    if goal < 1 or profile[0] > 0.65 * goal:
        return 5
    if abs(first_shot(profile, goal) - target) > 1:
        return 6
    return None


def minimum_additions(profile, supply, target):
    # The archived path has already removed all original targets by the target shot.
    old = profile + [supply] * (target + 1 - len(profile))
    # The lower end of the accepted window is target − 1. No added item goes before it.
    goal = max(supply, max(old[:target - 2]) + 1)
    while old[0] > 0.65 * goal:
        goal += 1
    added = max(0, goal - supply + 1)
    # A witness removes only the necessary extra items at the target shot, with one spare.
    extra_removed = max(0, goal - supply)
    hypothetical = [removed + (extra_removed if shot >= target else 0)
                    for shot, removed in enumerate(old, 1)]
    calibrated = stock_goal(hypothetical, supply + added, target)
    require(calibrated == goal and first_failed_gate(hypothetical, calibrated, target) is None,
            "The minimum added supply did not produce the predicted stock goal")
    return added


def summarize(data):
    require(data["benchmark"] == BENCHMARK and data["scan_sha256"] == SCAN_SHA256,
            "Unexpected archive or benchmark pin")
    cohorts = defaultdict(Counter)
    seen_rows, rejected = set(), {}
    for row in data["rows"]:
        cohort, arm, seed, level, gate = (row[key] for key in ("cohort", "arm", "seed", "level", "failed_filter"))
        require(isinstance(cohort, str) and cohort and isinstance(arm, str) and arm
                and type(seed) is int and type(level) is int
                and (gate is None or (type(gate) is int and 4 <= gate <= 8)), "Malformed archive row")
        row_id = cohort, arm, seed, level
        require(row_id not in seen_rows, f"Duplicate archive row: {row_id}")
        seen_rows.add(row_id)
        cohorts[cohort]["rows"] += 1
        if gate not in (5, 6):
            continue
        cohorts[cohort]["rejections"] += 1
        target, supply, profile = (row[key] for key in ("target", "supply", "profile"))
        require(type(target) is int and target >= 3 and type(supply) is int and 2 <= supply <= 40
                and isinstance(profile, list) and 1 <= len(profile) <= target + 1
                and all(type(value) is int and 0 <= value <= supply for value in profile)
                and profile == sorted(profile), f"Malformed profile: {row_id}")
        require(is_sha256(row["fixture_sha256"]) and is_sha256(row["profile_log_sha256"]),
                f"Malformed fixture or profile log digest: {row_id}")
        stock = stock_goal(profile, supply, target)
        require(first_failed_gate(profile, stock, target) == gate, f"Stock gate differs: {row_id}")
        key = seed, level, row["fixture_sha256"]
        outcome = gate, target, supply, profile
        # Independent native logs for the same fixture may have different bytes.
        require(rejected.setdefault(key, outcome) == outcome, f"Duplicate fixture disagrees: {key}")

    coverage, gates, additions = Counter(), Counter(), Counter()
    additions_by_gate = defaultdict(Counter)
    higher_goal, no_higher_goal, unresolved, at_ceiling, late_additions = 0, 0, 0, 0, 0
    for gate, target, supply, profile in rejected.values():
        gates[gate] += 1
        stock = stock_goal(profile, supply, target)
        at_ceiling += stock == supply - 1
        saturated = profile[-1] == supply
        short = len(profile) < target + 1
        if short:
            coverage["saturated_short" if saturated else "unsaturated_short"] += 1
        else:
            coverage["full_budget"] += 1
        higher = range(max(1, stock + 1), supply)
        if any(first_failed_gate(profile, goal, target) is None for goal in higher):
            higher_goal += 1
        elif short and not saturated and any(profile[0] <= 0.65 * goal and not first_shot(profile, goal)
                                             for goal in higher):
            unresolved += 1
        else:
            no_higher_goal += 1
        if saturated and len(profile) <= target and stock == supply - 1:
            needed = minimum_additions(profile, supply, target)
            additions[needed] += 1
            additions_by_gate[gate][needed] += 1
            # With all new pieces still present at T, stock cannot calibrate above the old supply.
            late_goal = stock_goal(profile, supply + 1, target)
            late_additions += first_failed_gate(profile, late_goal, target) is None

    return {
        "cohorts": {name: {"rows": counts["rows"], "rejections": counts["rejections"]}
                    for name, counts in sorted(cohorts.items())},
        "archive_rows": len(seen_rows),
        "rejection_rows": sum(counts["rejections"] for counts in cohorts.values()),
        "distinct_rejected_fixtures": len(rejected),
        "distinct_fixtures_by_gate": gates,
        "profile_coverage": coverage,
        "stock_goal_at_spare_ceiling": at_ceiling,
        "no_higher_goal": no_higher_goal,
        "higher_goal": higher_goal,
        "unresolved": unresolved,
        "supply_floor_coverage": sum(additions.values()),
        "minimum_additions": additions,
        "minimum_additions_by_archived_gate": additions_by_gate,
        "possible_if_no_additions_removed_by_target": late_additions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profiles", type=Path, nargs="?", default=Path(__file__).with_name("profiles.json"))
    args = parser.parse_args()
    try:
        print(json.dumps(summarize(json.loads(args.profiles.read_bytes())), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Invalid goal-limit archive: {error}\n")


if __name__ == "__main__":
    main()
