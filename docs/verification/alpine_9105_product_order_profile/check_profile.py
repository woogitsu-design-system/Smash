"""Read one sealed 41/9105 stock profile and recompute only F5/F6."""

import argparse
import hashlib
import json
from pathlib import Path
import re


PLAN = Path(__file__).with_name("plan.json")
PLAN_SHA = "fff4b97a95df2ffb5e8156b848370428620d43915bba9fcdcf8ee976a9fe5f0b"
CLEANUP = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")
PROFILE = re.compile(
    r"PROFILE L(\d+) objects=(\d+) counting=(\d+) required=(\d+) stars=(\d+)/(\d+)  "
    r"removed-after-shot=(\[[^]]*\])  \(([1-9]\d*) sims, \d+s\)(?:  .*)?"
)
ROSTER = re.compile(r"\s+after shot (\d+) left on the table:(?: (.*))?")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def bound(path, digest):
    raw = path.read_bytes()
    require(sha(raw) == digest, f"Hash differs: {path}")
    return raw


def plan_data():
    return json.loads(bound(PLAN, PLAN_SHA))


def parse_profile(output, status, engine_version, fixture, raw_fixture, depth_cap):
    require(type(status) is int and status == 0, f"Native profile exit: {status}")
    lines = output.splitlines()
    require([line for line in lines if line.startswith("Godot Engine ")]
            == [f"Godot Engine v{engine_version} - https://godotengine.org"], "Unexpected engine banner")
    for line in lines:
        if line.startswith(("ERROR:", "SCRIPT ERROR:", "Parse Error")) and not CLEANUP.fullmatch(line):
            raise ValueError(f"Native error: {line}")
        require(not re.match(r"L\d+ invalid:", line), f"Invalid native fixture: {line}")
    markers = [line for line in lines if line.startswith("PROFILE ")]
    match = PROFILE.fullmatch(markers[0]) if len(markers) == 1 else None
    require(match is not None, "Missing or malformed stock PROFILE result")
    observed = list(map(int, match.groups()[:6]))
    expected = [fixture["level"], fixture["objects"], fixture["effective_goal_supply"],
                fixture["raw_required"], *fixture["stars"]]
    require(observed == expected, "Native PROFILE fixture metadata differs")
    counts = json.loads(match[7])
    require(type(counts) is list and len(counts) <= depth_cap
            and all(type(value) is int and 0 <= value <= fixture["effective_goal_supply"] for value in counts),
            "Native PROFILE counts are out of range")
    products = json.loads(raw_fixture)["products"]
    order = {f"{item['id']}:{item['product_id']}": i for i, item in enumerate(products)}
    rosters = []
    for line in lines:
        if not line.lstrip().startswith("after shot "):
            continue
        roster = ROSTER.fullmatch(line)
        require(roster is not None and int(roster[1]) == len(rosters) + 1, "Invalid roster ordinal")
        roster = (roster[2] or "").split()
        require(all(token in order for token in roster)
                and len(roster) == len(set(roster)) and roster == sorted(roster, key=order.get),
                "Roster is not an ordered subset of authored products")
        rosters.append(roster)
    require(len(rosters) == len(counts), "Native roster count differs from the profile depth")
    return dict(counts=counts, simulations=int(match[8]), rosters=rosters)


def stock_gates(profile, target, supply):
    goal = min(supply - 1, profile[min(target, len(profile)) - 1]) if profile else 0
    opening = profile[0] if profile else None
    fail5 = goal < 1 or 20 * opening > 13 * goal
    crossing = None if fail5 else next(i for i, value in enumerate(profile, 1) if value >= goal)
    gate = 5 if fail5 else 6 if abs(crossing - target) > 1 else None
    return dict(required=goal, opening_removals=opening, first_crossing=crossing,
                window=[target - 1, target + 1], failed_filter=gate)


def readback(plan, fixture_raw, log_raw, status):
    fixture = plan["fixture"]
    require(sha(fixture_raw) == fixture["sha256"], "Profile raw fixture differs")
    profile = parse_profile(log_raw.decode("utf-8"), status, plan["engine"]["version"], fixture,
                            fixture_raw, plan["controls"]["profile_depth_cap"])
    gates = stock_gates(profile["counts"], fixture["target_depth"], fixture["effective_goal_supply"])
    return dict(profile, **gates, fixture_sha256=sha(fixture_raw), log_sha256=sha(log_raw), native_exit=status)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--exit-code", type=int, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(readback(plan_data(), args.fixture.read_bytes(), args.log.read_bytes(), args.exit_code), indent=2))
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
