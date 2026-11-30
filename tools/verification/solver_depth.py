#!/usr/bin/env python3
"""Compare verified normal lite winning routes in one Alpine benchmark with its target windows."""
import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path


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


def cumulative(values):
    return (isinstance(values, list) and bool(values)
            and all(type(v) is int and v >= 0 for v in values)
            and all(a <= b for a, b in zip(values, values[1:])))


def first_crossing(values, required):
    return next((i for i, value in enumerate(values, 1) if value >= required), None)


def profile_depth(record, row):
    required = row["required"]
    profile = record.get("profile")
    if not positive(required):
        return "missing_calibrated_requirement"
    if not cumulative(profile):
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
    lower, upper = row["window"]
    if len(counts) < lower:
        row["classification"] = "below"
    elif len(counts) > upper:
        row["classification"] = "above"
    else:
        row["classification"] = "within"
    return None


def report(path):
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
        arm = grammar
        for treatment in ("ground_target", "relocate_target"):
            if generation.get(treatment, {}).get("id") == uid:
                arm = treatment
        row = dict(id=uid, arm=arm, target=target, window=[target - 1, target + 1],
                   required=record.get("required"), profile_counts=record.get("profile"),
                   replay_counts=record.get("removed_on_replay"), profile_depth=None, replay_depth=None,
                   classification=None, raw_sha256=digest(path / f"level_{uid}.json"),
                   calibrated_sha256=digest(folder / f"level_{uid}.json"))
        if "failed_filter" in record:
            row["failed_filter"] = record["failed_filter"]
        if "error" in record:
            row["error"] = record["error"]
        row["profile_unavailable"] = profile_depth(record, row)
        row["unavailable"] = verified_route(folder, record, row)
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
    args = parser.parse_args()
    try:
        print(json.dumps(report(args.benchmark_dir), indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError) as exc:
        parser.exit(2, f"Inconsistent or unreadable benchmark archive: {exc}\n")
