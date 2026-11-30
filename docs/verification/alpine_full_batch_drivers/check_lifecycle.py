"""Attribute archived viewport peaks without a native process."""

from collections import Counter
import argparse
import json
from pathlib import Path


ORIGINS = {"root_replay", "exact_recheck", "candidate_batch"}


def require(test, message):
    if not test:
        raise ValueError(message)


def validate(observation):
    batch = observation["batch_size"]
    require(batch == 40 and observation["level"] == 9108, "Unexpected fixture or batch")
    require(not observation["errors"] and not observation["unlabelled_game_ids"]
            and not observation["live_on_finish"] and observation["final_scale"] == 1.0,
            "Incomplete viewport observation")
    peaks = {peak["event"]: peak for peak in observation["peaks"]}
    require(len(peaks) == len(observation["peaks"]), "Duplicate peak event")
    live, exits = {}, {}
    seen, live_spaces = set(), set()
    origins = Counter()
    peak_records = []
    maximum = 0
    last_clock = (-1, -1)
    for index, event in enumerate(observation["events"]):
        clock = event["physics_frame"], event["process_frame"]
        require(all(old <= new for old, new in zip(last_clock, clock)), "Out-of-order viewport clock")
        last_clock = clock
        marker = event["viewport"]
        uid, space, origin = marker["viewport_id"], marker["world"], marker["origin"]
        require(origin in ORIGINS, "Unknown factory origin")
        if event["kind"] == "created":
            require(uid not in seen and space not in live_spaces, "Duplicate viewport or shared live space")
            require(origin != "candidate_batch" or (
                marker["depth"] >= 0 and marker["batch_start"] >= 0
                and marker["batch_start"] <= marker["candidate_index"] < marker["batch_start"] + batch
            ), "Unknown candidate batch")
            seen.add(uid)
            origins[origin] += 1
            live[uid] = marker
            live_spaces.add(space)
            maximum = max(maximum, len(live))
            if len(live) > batch:
                peak = peaks.pop(index, None)
                require(peak is not None and peak["incoming"] == uid, "Missing or wrong peak creation")
                roster = {row["viewport_id"]: row["queued_deletion"] for row in peak["roster"]}
                require(len(roster) == len(peak["roster"]) and roster.keys() == live.keys()
                        and all(type(queued) is bool for queued in roster.values()) and not roster[uid],
                        "Peak roster does not match live viewports")
                peak_records.append((event, marker, dict(live), roster))
        elif event["kind"] == "exited":
            require(live.pop(uid, None) == marker, "Exit without matching labelled creation")
            live_spaces.remove(space)
            exits[uid] = index, clock
        else:
            raise ValueError("Unknown viewport event")
        require(event["live"] == len(live), "Live count disagrees with viewport log")
    require(not live and not peaks and origins["root_replay"] == 1
            and len(seen) == observation["created"] == observation["sims"]
            and maximum == observation["max_event_worlds"], "Incomplete origin or simulation ledger")
    for kind in ("physics_frame", "process_frame"):
        frames = observation["frames"][kind]
        require(0 <= frames["over_batch"] <= frames["total"] and frames["total"] > 0
                and 0 <= frames["max_live"] <= maximum, "Inconsistent frame coverage")
    summary = []
    for event, incoming, live_at_peak, roster in peak_records:
        clock = event["physics_frame"], event["process_frame"]
        queued = [{**live_at_peak[uid], "exit_event": exits[uid][0],
                   "same_physics_and_process_frame": exits[uid][1] == clock}
                  for uid, flag in roster.items() if flag]
        summary.append({"physics_frame": clock[0], "process_frame": clock[1], "scale": event["scale"],
                        "incoming": incoming, "live": event["live"], "queued_at_peak": queued,
                        "live_origins": dict(Counter(row["origin"] for row in live_at_peak.values()))})
    return {"origin_counts": dict(origins), "event_maximum": maximum, "frame_counts": observation["frames"],
            "peaks": summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observation", type=Path)
    path = parser.parse_args().observation
    try:
        result = validate(json.loads(path.read_bytes()))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Incomplete lifecycle proof: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
