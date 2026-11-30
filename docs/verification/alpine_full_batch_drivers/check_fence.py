"""Check the fence handoff against the common viewport event ledger."""

from collections import defaultdict
from hashlib import sha256
import argparse
import json
from pathlib import Path
import runpy

BASE_PATH = Path(__file__).resolve().with_name("check_lifecycle.py")
BASE_SHA = "3541d6a23de3f3521f43dd1807befa748a1f47b8cfb961cb9e41749e1432f9cc"
if sha256(BASE_PATH.read_bytes()).hexdigest() != BASE_SHA:
    raise ValueError("Pinned D lifecycle validator changed")
base = runpy.run_path(str(BASE_PATH))
require = base["require"]


def clock(entry):
    return entry["physics_frame"], entry["process_frame"]


def validate_handoffs(events, journal, arm, pending):
    require(arm in {"stock", "fence"} and pending == 0, "Unfinished or unknown fence arm")
    creates, exits, serial = {}, {}, []
    for i, event in enumerate(events):
        marker = event["viewport"]
        uid = marker["viewport_id"]
        if event["kind"] == "created":
            creates[uid] = i
            if marker["origin"] != "candidate_batch":
                serial.append(uid)
        else:
            exits[uid] = i

    grouped = defaultdict(list)
    previous_count, previous_clock = 0, (0, 0)
    for row in journal:
        count, stamp = row["event_count"], clock(row)
        require(type(count) is int and previous_count <= count <= len(events)
                and all(a <= b for a, b in zip(previous_clock, stamp)), "Replay journal moved backwards")
        before = clock(events[count-1]) if count else (0, 0)
        after = clock(events[count]) if count < len(events) else stamp
        require(all(a <= b <= c for a, b, c in zip(before, stamp, after)), "Replay clock disagrees with event span")
        previous_count, previous_clock = count, stamp
        grouped[row["viewport_id"]].append(row)
    require(list(grouped) == serial, "Journals do not match labelled serial viewport creation order")

    waited = immediate = successors = 0
    creation_events = list(creates.values())
    for uid, rows in grouped.items():
        phases = [row["phase"] for row in rows]
        after_create = [i for i in creation_events if i > creates[uid]]
        next_create = min(after_create, default=len(events))
        queued, continued = rows[0]["event_count"], rows[-1]["event_count"]
        require(creates[uid] < queued <= continued <= next_create, "Successor created before replay continuation")
        successors += next_create < len(events)
        if arm == "stock":
            require(phases == ["queued", "continued"] and queued == continued and clock(rows[0]) == clock(rows[-1]),
                    "Stock return did not continue within the queue event span")
        elif phases == ["queued", "wait", "released", "continued"]:
            wait, release = rows[1]["event_count"], rows[2]["event_count"]
            require(queued == wait <= exits[uid] < release == continued,
                    "Wait did not span the matching viewport exit")
            waited += 1
        else:
            require(phases == ["queued", "already_exited", "continued"] and exits[uid] < queued == continued,
                    "Replay continued without matching exit confirmation")
            immediate += 1
    return {"serial_replays": len(grouped), "actual_waits": waited, "already_exited": immediate,
            "with_successor": successors}


def validate(observation):
    result = base["validate"](observation)
    result["handoffs"] = validate_handoffs(observation["events"], observation["replay_journal"],
                                           observation["arm"], observation["pending_replay"])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observation", type=Path)
    path = parser.parse_args().observation
    try:
        print(json.dumps(validate(json.loads(path.read_bytes())), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Incomplete replay fence proof: {error}\n")
