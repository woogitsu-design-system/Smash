#!/usr/bin/env python3
"""Compare verified normal lite winning routes in one Alpine benchmark with its target windows."""
import argparse
import hashlib
import json
import math
import re
import struct
from collections import Counter
from pathlib import Path


PROFILE_LINE = re.compile(
    r"PROFILE L(?P<level>[0-9]+) objects=(?P<objects>[0-9]+) counting=(?P<supply>[0-9]+)"
    r" required=(?P<draft>[0-9]+) stars=[0-9]+/[0-9]+ +removed-after-shot=(?P<counts>\[[^\]]*\])(?:\s|$)"
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def indexed(records):
    rows = {}
    for record in records:
        uid = record["id"]
        if type(uid) is not int or uid in rows:
            raise ValueError(f"Invalid or repeated level ID: {uid}")
        rows[uid] = record
    return rows


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def positive(value):
    return type(value) is int and value > 0


def nonnegative_counts(values):
    return (isinstance(values, list) and bool(values)
            and all(type(v) is int and v >= 0 for v in values))


def cumulative(values):
    return nonnegative_counts(values) and all(a <= b for a, b in zip(values, values[1:]))


def first_crossing(values, required):
    return next((i for i, value in enumerate(values, 1) if value >= required), None)


def window_position(depth, window):
    lower, upper = window
    if depth < lower:
        return "below"
    if depth > upper:
        return "above"
    return "within"


def unavailable_stock_profile(reason):
    return {"available": False, "reason": reason}


def stock_aim_words(entry, supply, depth):
    shots, used = entry["shots"], entry["shots_used"]
    if (type(entry["required"]) is not int or entry["required"] != supply
            or not isinstance(shots, list) or len(shots) != depth
            or type(used) is not int or not 0 <= used <= len(shots)):
        return None
    if not all(isinstance(point, list) and len(point) == 3
               and all(type(x) in (int, float) and math.isfinite(x) for x in point)
               for point in shots):
        return None
    return [struct.pack(">3f", *point).hex() for point in shots]


def unique_json_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate JSON key: {key}")
        obj[key] = value
    return obj


def stock_crossing_witness(lines, row, counts, supply, crossing):
    prefix = "PROFILE_WITNESS "
    markers = [line[len(prefix):] for line in lines if line.startswith(prefix)]
    if not markers or crossing is None:
        return None

    unavailable = unavailable_stock_profile("invalid_profile_witness")
    if len(markers) != 1:
        return unavailable
    try:
        witness = json.loads(markers[0], object_pairs_hook=unique_json_object)
        expected = dict(level=row["id"], profile_max_shots=row["target"] + 1,
                        beam_width=2, offsets_per_body=3)
        if (witness["fixture_sha256"] != row["raw_sha256"]
                or any(type(witness[key]) is not int or witness[key] != value
                       for key, value in expected.items())):
            return unavailable
        depths = witness["depths"]
        if not isinstance(depths, list) or len(depths) != len(counts):
            return unavailable
        for depth, (entry, removed) in enumerate(zip(depths, counts), 1):
            won = entry["won"]
            if (type(entry["depth"]) is not int or entry["depth"] != depth
                    or type(entry["removed"]) is not int or entry["removed"] != removed
                    or type(won) is not bool):
                return unavailable
            # Stock search returns as soon as it records a winning route.
            if won and (depth != len(depths) or removed != supply
                        or not positive(entry["shots_used"]) or entry["shots_used"] > depth):
                return unavailable

        # A depth maximum may come from a different route at each depth.
        selected = depths[crossing - 1]
        words = stock_aim_words(selected, supply, crossing)
        if words is None:
            return unavailable
    except (ValueError, KeyError, TypeError, OverflowError, RecursionError, struct.error):
        return unavailable

    previous_prefix_matches = None
    if crossing > 1:
        try:
            previous = stock_aim_words(depths[crossing - 2], supply, crossing - 1)
        except (ValueError, KeyError, TypeError, OverflowError, RecursionError, struct.error):
            previous = None
        if previous is not None:
            previous_prefix_matches = previous == words[:-1]
    return dict(available=True, depth=crossing, removed=selected["removed"],
                shots_used=selected["shots_used"], won=selected["won"], aim_words_be_xyz=words,
                previous_depth_aim_prefix_matches=previous_prefix_matches)


def authored_threshold(fixture, lines, row, counts, supply):
    goal = fixture["goal"]
    required = goal["required"]
    kind = goal.get("type", "remove_count")
    if kind not in ("remove_count", "remove_percent", "remove_tagged", "break_ice") or not 1 <= required <= supply:
        return unavailable_stock_profile("conflicting_authored_requirement")
    products = fixture["products"]
    if any(not isinstance(product, dict) or type(product.get("counts_for_goal", True)) is not bool
           or type(product.get("protected", False)) is not bool for product in products):
        return unavailable_stock_profile("invalid_authored_count_flags")
    candidates = [product for product in products
                  if product.get("counts_for_goal", True) and not product.get("protected", False)]
    needs_catalog = False
    if kind in ("remove_tagged", "break_ice"):
        raw_ids = goal.get("product_ids", [])
        ids = raw_ids if isinstance(raw_ids, list) else []
        if ids:
            if any(type(value) is not str for value in ids) or any(
                    type(product.get("product_id")) is not str for product in candidates):
                return unavailable_stock_profile("invalid_authored_selector")
            candidates = [product for product in candidates if product["product_id"] in ids]
        if kind == "remove_tagged":
            tags = goal.get("tags", [])
            needs_catalog = "tag" in goal or (isinstance(tags, list) and bool(tags))
            if not ids and not needs_catalog:
                candidates = []
        else:
            needs_catalog = not ids
    # Catalog tags or the default ice material can only remove raw candidates.
    if supply > len(candidates) or (not needs_catalog and supply != len(candidates)):
        return unavailable_stock_profile("conflicting_authored_supply")
    if kind == "remove_percent" and "percent" in goal:
        percent = goal["percent"]
        if (type(percent) not in (int, float) or (type(percent) is float and not math.isfinite(percent))
                or math.ceil(supply * max(0.0, min(100.0, percent)) / 100.0) != required):
            return unavailable_stock_profile("conflicting_authored_requirement")
    crossing = first_crossing(counts, required)
    result = dict(available=True, requirement=required, first_crossing=crossing,
                  removed_at_crossing=counts[crossing - 1] if crossing is not None else None)
    witness = stock_crossing_witness(lines, row, counts, supply, crossing)
    if witness is not None:
        result["first_crossing_witness"] = witness
    return result


def stock_profile(folder, fixture_file, record, row, *, include_authored=False):
    try:
        receipt = (folder / "profile.log").read_text(encoding="utf-8")
        fixture = read(fixture_file)
        if "SCRIPT ERROR:" in receipt:
            return unavailable_stock_profile("native_profile_error")
        lines = receipt.splitlines()
        profiles = [line for line in lines if line.startswith("PROFILE ")]
        if len(profiles) != 1 or (match := PROFILE_LINE.match(profiles[0])) is None:
            return unavailable_stock_profile("invalid_profile_marker")
        counts = json.loads(match["counts"])
        supply = int(match["supply"])
        objects = int(match["objects"])
        recorded = record.get("profile")
        draft = fixture["goal"]["required"]
        if (int(match["level"]) != row["id"] or type(fixture["id"]) is not int
                or fixture["id"] != row["id"] or type(draft) is not int or draft != int(match["draft"])
                or not isinstance(fixture["products"], list) or len(fixture["products"]) != objects
                or supply > objects):
            return unavailable_stock_profile("conflicting_profile_fixture")
        if (not isinstance(recorded, list) or counts != recorded or len(counts) > row["target"] + 1
                or any(type(v) is not int or not 0 <= v <= supply for v in counts)
                or any(type(v) is not int for v in recorded)):
            return unavailable_stock_profile("conflicting_profile_counts")
    except FileNotFoundError:
        return unavailable_stock_profile("missing_profile_evidence")
    except (OSError, ValueError, KeyError, TypeError):
        return unavailable_stock_profile("invalid_profile_evidence")

    sampled_shot = min(row["target"], len(counts))
    required = min(supply - 1, counts[sampled_shot - 1]) if sampled_shot else 0
    crossing = first_crossing(counts, required) if required > 0 else None
    position = window_position(crossing, row["window"]) if crossing is not None else None
    if required < 1 or counts[0] > 0.65 * required:
        gate = 5
    elif position != "within":
        gate = 6
    else:
        gate = None
    saved = record.get("required", required)
    if gate != record["failed_filter"] or type(saved) is not int or saved != required:
        return unavailable_stock_profile("conflicting_profile_gate")
    if "profile_calibration" in record:
        calibration = record["profile_calibration"]
        expected = dict(counting_total=supply, target_depth=row["target"],
                        computed_required=required, first_crossing=crossing)
        if not isinstance(calibration, dict) or any(
                key not in calibration or type(calibration[key]) is not type(value)
                or calibration[key] != value for key, value in expected.items()):
            return unavailable_stock_profile("conflicting_profile_calibration")
    result = dict(available=True, counting_supply=supply, sampled_shot=sampled_shot or None,
                  computed_requirement=required, first_crossing=crossing, window_position=position,
                  filter=gate)
    witness = stock_crossing_witness(lines, row, counts, supply, crossing)
    if witness is not None:
        result["first_crossing_witness"] = witness
    if include_authored:
        result["authored_threshold"] = authored_threshold(fixture, lines, row, counts, supply)
    return result


def profile_depth(record, row):
    required = row["required"]
    profile = record.get("profile")
    if not positive(required):
        return "missing_calibrated_requirement"
    if not nonnegative_counts(profile):
        return "missing_or_invalid_profile"
    row["profile_depth"] = first_crossing(profile, required)
    if row["profile_depth"] is None:
        return "profile_did_not_reach_requirement"
    return None


def verified_route(folder, record, row):
    gate = record.get("failed_filter")
    if "error" in record:
        return "native_error"
    if gate is not None and (type(gate) is not int or gate not in range(4, 9)):
        raise ValueError(f"Invalid terminal gate for {row['id']}: {gate}")
    if "failed_filter" not in record:
        raise ValueError(f"Missing terminal verdict for {row['id']}")
    if "unfired_prefix" in record:
        return "unfired_prefix"
    if gate not in (None, 8):
        return f"gate_{gate}"
    required = row["required"]
    if not positive(required):
        return "missing_calibrated_requirement"
    if record.get("three_star_replay") is not True:
        return "unverified_replay"
    counts = record.get("removed_on_replay")
    if not cumulative(counts) or first_crossing(counts, required) != len(counts):
        return "invalid_replay_counts"

    uid = row["id"]
    source = folder / f"solution_{uid}.json"
    fixture_file = folder / f"level_{uid}.json"
    replay_file = folder / "replay.log"
    if not (source.is_file() and fixture_file.is_file() and replay_file.is_file()):
        return "missing_route_evidence"
    proof, fixture = read(source), read(fixture_file)
    limit = fixture["stars"]["three_star_max_shots"]
    shots = proof.get("shots")
    if (fixture["id"] != uid or fixture["goal"]["required"] != required
            or not positive(limit) or len(counts) > limit
            or proof.get("level") != uid or proof.get("required") != required
            or proof.get("solved") is not True or proof.get("stars") != 3
            or proof.get("removed") != counts[-1] or proof.get("shots_used") != len(counts)
            or proof.get("three_star_max_shots") != limit or not isinstance(shots, list)
            or len(shots) != len(counts)):
        return "conflicting_route_evidence"
    if not all(isinstance(point, list) and len(point) == 3
               and all(type(x) in (int, float) and math.isfinite(x) for x in point)
               for point in shots):
        return "invalid_shot_coordinates"
    replays = [json.loads(line[7:]) for line in replay_file.read_text().splitlines()
               if line.startswith("REPLAY ")]
    if (len(replays) != 1 or replays[0].get("won") is not True
            or "unfired_prefix" in replays[0] or replays[0].get("removed") != counts):
        return "conflicting_replay_log"
    stalled = any(a == b == c for a, b, c in zip([0, *counts], counts, counts[1:]))
    if stalled != (gate == 8):
        return "conflicting_stall_verdict"
    row["replay_depth"] = len(counts)
    row["classification"] = window_position(len(counts), row["window"])
    return None


def report(path, *, include_stock_profile=False, include_authored_profile=False):
    summary, generation = read(path / "benchmark.json"), read(path / "generation.json")
    targets, measured = indexed(generation["levels"]), indexed(summary["levels"])
    grammar = generation.get("grammar", "v0")
    if summary["seed"] != generation["seed"] or summary.get("grammar", "v0") != grammar:
        raise ValueError("Generation and benchmark seed or grammar differ")
    stored_ids = {int(p.parent.name) for p in path.glob("[0-9]*/result.json")}
    if stored_ids != measured.keys():
        raise ValueError("Measured IDs in benchmark.json and per-level results differ")
    run = read(path / "run.json") if (path / "run.json").is_file() else {}
    rows = []
    for uid, record in sorted(measured.items()):
        folder = path / str(uid)
        if uid not in targets or record != read(folder / "result.json"):
            raise ValueError(f"Inconsistent per-level result for {uid}")
        target = targets[uid]["target"]
        if not positive(target):
            raise ValueError(f"Invalid target for {uid}")
        treatments = {
            key: generation[key]
            for key in ("ground_target", "relocate_target", "shift_target_x", "cap_shots")
            if generation.get(key, {}).get("id") == uid
        }
        arm = grammar
        for treatment in ("ground_target", "relocate_target"):
            if treatment in treatments:
                arm = treatment
        raw_fixture = path / f"level_{uid}.json"
        row = dict(id=uid, arm=arm, target=target, window=[target - 1, target + 1],
                   required=record.get("required"), profile_counts=record.get("profile"),
                   replay_counts=record.get("removed_on_replay"), profile_depth=None, replay_depth=None,
                   classification=None, raw_sha256=digest(raw_fixture),
                   calibrated_sha256=digest(folder / f"level_{uid}.json"))
        if treatments:
            row["treatments"] = treatments
        if "failed_filter" in record:
            row["failed_filter"] = record["failed_filter"]
        if "error" in record:
            row["error"] = record["error"]
        row["profile_unavailable"] = profile_depth(record, row)
        row["unavailable"] = verified_route(folder, record, row)
        if (include_stock_profile or include_authored_profile) and "error" not in record and record["failed_filter"] in (5, 6):
            row["stock_profile"] = stock_profile(folder, raw_fixture, record, row,
                                                 include_authored=include_authored_profile)
        rows.append(row)
    classes = Counter(r["classification"] for r in rows if r["classification"])
    reasons = Counter(r["unavailable"] for r in rows if r["unavailable"])
    accepted = sum("failed_filter" in r and r["failed_filter"] is None and "error" not in r for r in rows)
    return dict(seed=generation["seed"], grammar=grammar, engine=run.get("engine"),
                benchmark_dir=str(path.resolve()), accepted=accepted,
                fingerprint=run.get("fingerprint"), measured=len(rows), compared=classes.total(),
                unavailable=reasons.total(), unavailable_reasons=dict(sorted(reasons.items())),
                classifications={k: classes[k] for k in ("below", "within", "above")}, levels=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark_dir", type=Path)
    parser.add_argument("--stock-profile", action="store_true",
                        help="include archived profile diagnostics for stock F5 and F6 rejections")
    parser.add_argument("--authored-threshold", action="store_true",
                        help="include stock-profile diagnostics and the raw authored threshold crossing")
    args = parser.parse_args()
    try:
        result = report(args.benchmark_dir, include_stock_profile=args.stock_profile,
                        include_authored_profile=args.authored_threshold)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError) as exc:
        parser.exit(2, f"Inconsistent or unreadable benchmark archive: {exc}\n")
