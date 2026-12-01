"""Audit one exact held-out F6 continuation replay without launching Godot."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import struct
import sys


REPO = Path(__file__).resolve().parents[1] / "Snack-smash"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exact_vector(point):
    return all(struct.unpack("!f", struct.pack("!f", value))[0] == value for value in point)


def audit(fixture, proof_path, replay_log, target, mode, helpers, native_exit=None):
    board = helpers["read_object"](fixture.read_bytes())
    level, required = board["id"], board["goal"]["required"]
    cap, ammo = board["stars"]["three_star_max_shots"], board["base_shots"]
    need(all(type(v) is int and v > 0 for v in (level, required, cap, ammo, target))
         and target >= 2 and cap <= ammo, "Invalid level, goal, ordinary cap or target depth")
    proof, proof_sha = helpers["read_search"](proof_path, level, cap)
    shots = proof["shots"]
    source_hash = proof.get("hash")
    need(isinstance(source_hash, str) and (source_hash == "" if mode == "full" else
                                          re.fullmatch(r"[a-f0-9]{16}", source_hash) is not None),
         "Stock search proof does not match the declared simulation mode")
    need(proof["required"] == required and 1 <= len(shots) <= cap
         and all(exact_vector(point) for point in shots), "Proof goal, shot cap or exact float32 aims differ")
    if "fixture_sha256" in proof:
        need(proof["fixture_sha256"] == digest(fixture), "Proof fixture binding differs")
    log = replay_log.read_text()
    helpers["check_native_errors"]("\n".join(line.lstrip() for line in log.splitlines()))
    banners = [line for line in log.splitlines() if line.startswith("Godot Engine ")]
    need(len(banners) == 1 and banners[0].startswith("Godot Engine v4.6.stable.official.89cea1439 - "),
         "Missing or unexpected pinned Godot engine banner")
    need(not any(line.lstrip().startswith(("Parse Error", "Replay failed:", "Replay stalled", "FATAL"))
                 for line in log.splitlines()), "Native parse or replay error")
    if native_exit is not None:
        need(native_exit == 0, "Stock replay process did not exit zero")
    outcome, record = helpers["read_replay"](log, len(shots), required)
    need(set(record) in ({"removed", "won"}, {"removed", "won", "unfired_prefix"}),
         "Unexpected stock replay record fields")
    counts = record["removed"]
    need(counts == sorted(counts), "Recorded prefix removals are not cumulative")
    need(all(count <= len(board["products"]) for count in counts), "Replay removals exceed authored body supply")
    if outcome == "verified_win":
        need(proof["solved"] is True and proof["stars"] == 3 and proof["shots_used"] == len(shots)
             and proof["removed"] == counts[-1] and all(count < required for count in counts[:-1]),
             "Exact search proof and ordinary three-star replay conflict")

    strict_win = outcome == "verified_win"
    stalled = None
    depth = len(shots) if strict_win else None
    lower, upper = target - 1, target + 1
    within_window = lower <= depth <= upper if strict_win else None
    if strict_win:
        with_initial = [0, *counts]
        stalled = any(a == b == c for a, b, c in zip(with_initial, with_initial[1:], with_initial[2:]))
    opener = None
    if strict_win and mode == "full":
        opener = {"first_prefix_removed": counts[0], "max_removed": 0.65 * required,
                  "passes_f5_opening_rule": counts[0] <= 0.65 * required}
    return {
        "mode": mode, "level": level, "required": required, "three_star_cap": cap, "native_exit": native_exit,
        "fixture_sha256": digest(fixture), "proof_sha256": proof_sha, "replay_log_sha256": digest(replay_log),
        "replay": record, "aim_count": len(shots), "outcome": outcome, "strict_win": strict_win,
        "passes_f8": None if stalled is None else not stalled, "depth": depth,
        "window": [lower, upper], "within_window": within_window,
        "in_window_and_f8": None if stalled is None else within_window and not stalled,
        "full_route_opening": opener,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--proof", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--mode", choices=("lite", "full"), required=True)
    parser.add_argument("--target", type=int, required=True)
    parser.add_argument("--native-exit", type=int)
    parser.add_argument("--repo", type=Path, default=REPO)
    args = parser.parse_args()
    try:
        # Only the existing offline proof/log functions are called.
        helpers = runpy.run_path(str(args.repo / "tools/verification/staged_full_solver.py"))
        result = audit(args.fixture, args.proof, args.log, args.target, args.mode, helpers, args.native_exit)
    except (OSError, ValueError, TypeError, KeyError, OverflowError, struct.error) as error:
        parser.exit(2, f"Replay evidence rejected: {error}\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["strict_win"] and result["passes_f8"] else 1


if __name__ == "__main__":
    sys.exit(main())
