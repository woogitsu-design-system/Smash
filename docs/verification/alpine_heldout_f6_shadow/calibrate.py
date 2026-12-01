"""Reconstruct the unchanged stock calibration for one archived early-F6 rejection."""

import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import re
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def recipes(path):
    assignments = ast.parse(path.read_text()).body
    require(len(assignments) == 1, "Expected one recipe assignment")
    statement = assignments[0]
    require(isinstance(statement, ast.Assign) and len(statement.targets) == 1
            and isinstance(statement.targets[0], ast.Name) and statement.targets[0].id == "LEVELS",
            "Expected the generated LEVELS assignment")
    return ast.literal_eval(statement.value)


def main(args):
    sys.path.insert(0, str(args.repo.resolve() / "tools/gameplay"))
    import layout_tool as layout

    chapter = args.benchmark.resolve()
    out = args.out.resolve()
    level = args.level
    seed = args.seed
    fixture_name = layout.level_file_name(level)
    generation = read(chapter / "generation.json")
    source = next(entry for entry in generation["levels"] if entry["id"] == level)
    stage = chapter / str(level)
    record = read(stage / "result.json")
    require(record["id"] == level and "error" not in record
            and record.get("failed_filter") == 6 and record.get("long_settle_passed") is True,
            "Expected a complete stock targeted F6 rejection")
    require(not (stage / fixture_name).exists(), "Stock F6 produced an unexpected calibrated level")
    for session in ("settle", "settle20"):
        log = (stage / f"{session}.log").read_text()
        require(f"PASS level {level} stability" in log and f"FAIL level {level}" not in log,
                f"Missing stock stability pass in {session}")
    profile_log = (stage / "profile.log").read_text()
    profiles = re.findall(r"removed-after-shot=(\[[^\]]*\])", profile_log)
    require(len(profiles) == 1, "Expected one stock removal profile")
    profile = json.loads(profiles[0])
    require(profile == record.get("profile") and profile, "Stock profile differs from its receipt")

    spec = copy.deepcopy(next(s for s in recipes(chapter / "chapter_03.py") if s["id"] == level))
    catalog = layout.load_products()
    items = layout.build_layout(spec["layers"], catalog)
    count = layout.counting_items(spec, items, catalog)
    nominal = layout.to_level_json(spec, items, catalog)
    raw = chapter / fixture_name
    require(digest(raw) == args.raw_sha256 and read(raw) == nominal,
            "Raw fixture or generation recipe differs from the frozen source")
    require(generation["seed"] == seed, "Generation seed differs from the requested cohort")
    target = source["target"]
    require(len(profile) <= target + 1 and profile == sorted(profile)
            and all(type(value) is int and 0 <= value <= count for value in profile),
            "Stock profile falls outside the declared counting supply or horizon")

    required = min(count - 1, profile[min(target, len(profile)) - 1])
    require(required >= 1 and profile[0] <= 0.65 * required, "Stock F5 did not pass")
    crossing = next(index for index, value in enumerate(profile, 1) if value >= required)
    require(crossing < target - 1, "This F6 rejection did not cross early")

    goal = spec["goal"]
    goal["required"] = required
    if goal["type"] == "remove_percent":
        goal["percent"] = 100 * required // count
    calibrated = layout.to_level_json(spec, items, catalog)
    require(calibrated["goal"]["required"] == required, "Calibration changed the effective requirement")
    require({k: v for k, v in nominal.items() if k != "goal"}
            == {k: v for k, v in calibrated.items() if k != "goal"},
            "Calibration unexpectedly changed geometry, shot budget or controls")

    out.mkdir()
    output_fixture = out / fixture_name
    output_fixture.write_text(json.dumps(calibrated, indent=1) + "\n")
    receipt = {
        "seed": seed, "level": level, "stock_failed_filter": 6, "stock_profile": profile,
        "stock_profile_sha256": digest(stage / "profile.log"),
        "stock_receipt_sha256": digest(stage / "result.json"),
        "raw_sha256": digest(raw), "calibrated_sha256": digest(output_fixture),
        "counting_supply": count, "required": required, "first_crossing": crossing,
        "target": target, "window": [target - 1, target + 1],
    }
    (out / "calibration.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--level", type=int, required=True)
    parser.add_argument("--raw-sha256", required=True)
    try:
        main(parser.parse_args())
    except (ValueError, StopIteration, KeyError, OSError) as exc:
        parser.exit(2, f"Archived F6 calibration rejected: {exc}\n")
