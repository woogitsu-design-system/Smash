"""Recreate and check the archived alternate-opener evidence offline."""

import argparse
from hashlib import file_digest, sha256
import json
from math import isfinite
from pathlib import Path
import re
import struct

ENGINE_VERSION = "4.6.stable.official.89cea1439"
FIXTURE_SHA = "bc37ebca20c83935e0a351780c6e3b7bc44ffa307b0e50c47ea97258367fdbb4"
PRIOR_FIXTURE_SHA = "0914c4307392b7def6bd902e7deea66184588b9c430a206b164e8f6a8744f368"
PRIOR_PROOF_SHA = "98845c5a226267ed0415d39a0f5725506ea90fac41957d9326a8cbc18beb01f5"
PROFILE = [3, 3, 3, 4]
SIMS = 263
COUNTED = ["p01", "p02", "p03", "p10"]
CLEANUP = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")
PROFILE_MARKER = re.compile(
    r"PROFILE L9102 objects=22 counting=4 required=3 stars=5/8\s+"
    r"removed-after-shot=(\[[^]]*\])\s+\((\d+) sims, \d+s\)\s+.*"
)
LEFT_MARKER = re.compile(r"\s*after shot (\d+) left on the table:\s*(.*?)\s*")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def decode(raw):
    obj = json.loads(raw, object_pairs_hook=unique_object)
    need(isinstance(obj, dict), "expected a JSON object")
    return obj


def read(path):
    return decode(path.read_bytes())


def integers(value, minimum, maximum):
    return type(value) is int and minimum <= value <= maximum


def native_lines(path):
    lines = path.read_text().splitlines()
    banners = [line for line in lines if line.startswith("Godot Engine ")]
    need(len(banners) == 1 and banners[0].startswith(f"Godot Engine v{ENGINE_VERSION} - "),
         f"{path.name}: wrong or missing engine banner")
    for line in lines:
        if line.lstrip().startswith(("ERROR", "SCRIPT ERROR", "Parse Error", "Replay failed", "Replay stalled", "FATAL")):
            need(CLEANUP.fullmatch(line) is not None, f"{path.name}: native error: {line}")
    return lines


def roster_ids(entries, roster, context):
    need(isinstance(entries, list) and all(isinstance(entry, str) for entry in entries),
         f"{context}: malformed stock left roster")
    ids = []
    for entry in entries:
        item, sep, product = entry.partition(":")
        need(sep and item in roster and roster[item] == product, f"{context}: invalid roster entry {entry}")
        ids.append(item)
    need(len(ids) == len(set(ids)), f"{context}: duplicate roster body")
    return ids


def read_profile_log(path, roster):
    lines = native_lines(path)
    totals = [PROFILE_MARKER.fullmatch(line) for line in lines if line.startswith("PROFILE ")]
    need(len(totals) == 1 and totals[0] is not None, f"{path.name}: missing or malformed stock PROFILE record")
    record = totals[0]
    profile, sims = json.loads(record[1]), int(record[2])
    need(profile == PROFILE and sims == SIMS, f"{path.name}: unexpected archived profile or search cost")
    rows = [LEFT_MARKER.fullmatch(line) for line in lines if "left on the table:" in line]
    need(len(rows) == len(PROFILE) and all(row is not None for row in rows),
         f"{path.name}: incomplete stock left roster series")
    left = []
    for index, row in enumerate(rows, 1):
        need(int(row[1]) == index, f"{path.name}: left roster depth out of order")
        values = row[2].split()
        roster_ids(values, roster, f"{path.name} depth {index}")
        left.append(values)
    return left


def exact_aim(point):
    need(isinstance(point, list) and len(point) == 3, "aim must have exactly three coordinates")
    for value in point:
        need(type(value) in (float, int) and isfinite(value)
             and struct.unpack("!f", struct.pack("!f", value))[0] == value,
             "aim coordinate does not round-trip the captured Vector3")
    return point


def validate_update(row, roster):
    need(isinstance(row, dict), "malformed first-depth recheck")
    aim = exact_aim(row["aim"])
    fired, used, all_fired = row["fired"], row["shots_used"], row["all_fired"]
    need(integers(fired, 0, 1) and integers(used, 0, 1) and used <= fired
         and all_fired is (fired == 1), "first-depth recheck shot counters conflict")
    gone, removed = row["gone_ids"], row["removed_ids"]
    need(isinstance(gone, list) and all(isinstance(item, str) for item in gone)
         and gone == [item for item in roster if item in gone], "invalid tracker-gone mask or authored order")
    need(isinstance(removed, list) and removed == [item for item in gone if item in COUNTED]
         and integers(row["removed"], 0, 4) and row["removed"] == len(removed)
         and type(row["required"]) is int and row["required"] == 4,
         "invalid goal-counted tracker mask or active profiling goal")
    left = roster_ids(row["left"], roster, "first-depth exact recheck")
    need(not set(left).intersection(gone), "tracker-gone items appear in the stock left roster")
    return aim, left


def parse_replay(path):
    markers = [line.removeprefix("REPLAY ") for line in native_lines(path) if line.startswith("REPLAY ")]
    need(len(markers) == 1, "expected one terminal ordinary REPLAY record")
    result = decode(markers[0])
    need(set(result) in ({"removed", "won"}, {"removed", "won", "unfired_prefix"})
         and type(result["won"]) is bool and isinstance(result["removed"], list)
         and all(integers(value, 0, 4) for value in result["removed"]),
         "malformed ordinary REPLAY record")
    if "unfired_prefix" in result:
        need(type(result["unfired_prefix"]) is int and result["unfired_prefix"] == 1
             and not result["won"] and not result["removed"], "contradictory ordinary early terminal")
        return "early_terminal_nonwin", result
    need(len(result["removed"]) == 1, "ordinary replay did not report one prefix")
    if result["won"]:
        need(result["removed"][0] >= 3, "ordinary stock success reports below-goal removals")
    return "strict_win" if result["won"] else "complete_nonwin", result


def profile_evidence(raw, log, archived_log, prior_path, roster):
    archived_left = read_profile_log(archived_log, roster)
    current_left = read_profile_log(log, roster)
    need(current_left == archived_left, "instrumented stock left rosters differ from the selected archived profile")
    doc = read(raw)
    controls = {
        "seed": 41, "level": 9102, "fixture_sha256": FIXTURE_SHA, "lite": True,
        "profile_budget": 5, "expected_profile_override": {"goal_required": 999, "base_shots_override": 5},
        "beam": 2, "offsets": 3, "batch_size": 40, "max_candidates": 150, "jitter": 0.0, "jitter_seed": 1,
        "counting_supply": 4, "draft_required": 3,
    }
    for key, expected in controls.items():
        value = doc[key]
        numeric_jitter = key == "jitter" and type(value) in (int, float) and value == 0
        need(numeric_jitter or (type(value) is type(expected) and value == expected),
             f"instrumented profile control differs: {key}")
    need(isinstance(doc["profile"], list) and all(type(value) is int for value in doc["profile"])
         and doc["profile"] == PROFILE and doc["profile_left"] == current_left
         and type(doc["search_sims"]) is int and doc["search_sims"] == SIMS,
         "instrumented raw profile, per-depth roster or simulation count differs")
    updates = doc["depth_one_updates"]
    need(isinstance(updates, list) and 1 <= len(updates) <= 4, "invalid first-depth promotion series")
    previous = -1
    for update in updates:
        validate_update(update, roster)
        need(update["removed"] > previous, "first-depth series kept a tie or decreased the profile")
        previous = update["removed"]
    witness = doc["witness"]
    aim, _ = validate_update(witness, roster)
    need(json.dumps(witness, sort_keys=True) == json.dumps(updates[-1], sort_keys=True)
         and witness["shots_used"] == witness["fired"] == 1 and witness["all_fired"] is True
         and witness["removed"] == 3 and witness["left"] == current_left[0],
         "the retained opener is not the first valid exact stock depth-one witness")
    shots = doc["shots"]
    need(isinstance(shots, list) and len(shots) == 1 and exact_aim(shots[0]) == aim,
         "top-level aim does not match the retained witness")
    need(digest(prior_path) == PRIOR_PROOF_SHA, "pinned neutral aim proof changed")
    prior = read(prior_path)
    need(prior["level"] == 9102 and prior["fixture_sha256"] == PRIOR_FIXTURE_SHA
         and isinstance(prior["shots"], list) and len(prior["shots"]) == 1, "wrong neutral aim provenance")
    prior_aim = exact_aim(prior["shots"][0])
    distinct = aim != prior_aim  # Both are exact f32 values. Signed zero is the same coordinate.
    proof = {
        "level": 9102, "fixture_sha256": FIXTURE_SHA, "profile_sha256": digest(raw),
        "shots": [aim],
    }
    payload = (json.dumps(proof, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    report = {
        "status": "parity" if distinct else "identical", "profile": PROFILE, "search_sims": SIMS, "profile_left": current_left,
        "fixture_sha256": FIXTURE_SHA, "profile_sha256": proof["profile_sha256"],
        "profile_log_sha256": digest(log), "archived_profile_log_sha256": digest(archived_log),
        "witness": witness, "distinct_from_prior_aim": distinct, "prior_aim": prior_aim,
        "native_warnings": [line for line in native_lines(log)
                            if line.startswith("WARNING:") or CLEANUP.fullmatch(line)],
        "prior_proof_sha256": PRIOR_PROOF_SHA, "prior_fixture_sha256": PRIOR_FIXTURE_SHA,
        "proof_sha256": sha256(payload).hexdigest() if distinct else None,
    }
    return report, payload if distinct else None


def refs(archive):
    plan = read(archive / "plan.json")
    fixture = archive / plan["fixture"]
    archived = archive / plan["stock_profile"]
    original = archive / plan["original_aim"]
    need(digest(fixture) == FIXTURE_SHA == plan["fixture_sha256"]
         and digest(archived) == plan["stock_profile_sha256"]
         and digest(original) == PRIOR_PROOF_SHA == plan["original_aim_sha256"], "Pinned archive inputs differ")
    roster = {row["id"]: row["product_id"] for row in read(fixture)["products"]}
    need(len(roster) == 22, "Fixture roster differs")
    return plan, archived, original, roster


def observer_bytes(archive, plan):
    entry = plan["observer"]
    source = (archive / entry["source_profiler"]).read_bytes()
    solver = archive / entry["solver"]
    old = PRIOR_FIXTURE_SHA.encode()
    need(sha256(source).hexdigest() == entry["source_profiler_sha256"]
         and source.count(old) == 1
         and digest(solver) == entry["sha256"]["solver_observer.gd"], "Published observer sources differ")
    derived = source.replace(old, FIXTURE_SHA.encode())
    need(sha256(derived).hexdigest() == entry["sha256"]["profile_observer.gd"], "Derived observer digest differs")
    return derived


def replay_result(log, proof_path, expected_proof):
    need(expected_proof is not None and proof_path.read_bytes() == expected_proof,
         "Replay proof differs from validated lite witness")
    outcome, result = parse_replay(log)
    return {
        "status": "complete", "ordinary_outcome": outcome, "replay": result,
        "ordinary_goal": 3, "ordinary_base_shots": 11, "three_star_cap": 5, "full_scene": True, "hud": False,
        "strict_all_fired_three_star_win": outcome == "strict_win",
        "fixture_sha256": FIXTURE_SHA, "proof_sha256": digest(proof_path), "replay_log_sha256": digest(log),
        "profile_sha256": read(proof_path)["profile_sha256"],
        "native_warnings": [line for line in native_lines(log)
                            if line.startswith("WARNING:") or CLEANUP.fullmatch(line)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path(__file__).resolve().parent)
    stages = parser.add_subparsers(dest="stage", required=True)
    stages.add_parser("archive")
    observer = stages.add_parser("observer")
    observer.add_argument("--out", type=Path, required=True)
    for name in ("profile", "replay"):
        command = stages.add_parser(name)
        command.add_argument("--profile", type=Path, required=True)
        command.add_argument("--profile-log", type=Path, required=True)
        if name == "profile":
            command.add_argument("--out", type=Path, required=True)
        else:
            command.add_argument("--proof", type=Path, required=True)
            command.add_argument("--replay-log", type=Path, required=True)
    args = parser.parse_args()
    archive = args.archive.resolve()
    try:
        plan, stock, original, roster = refs(archive)
        if args.stage == "observer":
            with args.out.open("xb") as stream:
                stream.write(observer_bytes(archive, plan))
            return
        if args.stage == "archive":
            for line in (archive / "SHA256SUMS").read_text().splitlines():
                expected, name = line.split(maxsplit=1)
                need(digest(archive / name) == expected, f"Archived bytes differ: {name}")
            observer_bytes(archive, plan)
            profile, proof = profile_evidence(archive / "profile.json", stock, stock, original, roster)
            need(profile == read(archive / "profile-verification.json"), "Archived profile verification differs")
            if proof is not None:
                replay = replay_result(archive / "replay.log", archive / "one-aim.json", proof)
                need(replay == read(archive / "replay.json"), "Archived replay verification differs")
                result = {"status": "verified", "ordinary_outcome": replay["ordinary_outcome"], "replay": replay["replay"]}
            else:
                result = {"status": "verified", "ordinary_outcome": "identical"}
        else:
            profile, proof = profile_evidence(args.profile, args.profile_log, stock, original, roster)
            if args.stage == "profile":
                need(proof is not None, "Identical exact aim; stop before the ordinary replay")
                with args.out.open("xb") as stream:
                    stream.write(proof)
                result = profile
            else:
                result = replay_result(args.replay_log, args.proof, proof)
        print(json.dumps(result, indent=2, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError, OverflowError, AttributeError, struct.error) as error:
        parser.exit(2, f"Alternate opener verification: {error}\n")


if __name__ == "__main__":
    main()
