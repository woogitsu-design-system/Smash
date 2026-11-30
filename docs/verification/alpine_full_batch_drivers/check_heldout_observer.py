"""Check experiment C timing receipts without running Godot."""

import argparse
import json
import math
from pathlib import Path
import sys


SLOW_SCALE = 0.35
ACTIVE_PHASES = {"SHOT_IN_FLIGHT", "RESOLVING"}


def require(test, message):
    if not test:
        raise ValueError(message)


def nonnegative(value):
    return type(value) is int and value >= 0


def positive_number(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def close(value, target):
    return math.isclose(value, target, rel_tol=1e-4, abs_tol=1e-8)


def check_state(state, max_worlds):
    scale = state["scale"]
    live = state["live_worlds"]
    owners = state["local_owner_worlds"]
    counts = [state[key] for key in ("active_worlds", "ready_worlds", "terminal_worlds")]
    require(positive_number(scale) and (scale == 1.0 or close(scale, SLOW_SCALE)), "invalid engine scale")
    require(all(map(nonnegative, [live, owners, *counts]))
            and sum(counts) <= live <= max_worlds and owners <= live, "invalid world counts")
    sibling = state["distinct_non_owner"]
    active = state["distinct_active_non_owner"]
    require(all(type(state[key]) is bool for key in (
        "distinct_non_owner", "distinct_active_non_owner", "exposed", "active_sibling_exposed",
    )), "invalid sibling exposure flags")
    require(not sibling or (0 < owners < live), "missing distinct sibling/owner")
    require(not active or (sibling and state["active_worlds"] > 0), "invalid active sibling flag")
    require(state["exposed"] == (sibling and scale < 1)
            and state["active_sibling_exposed"] == (active and scale < 1),
            "inconsistent scale-based exposure flags")


def check_lifecycle(observation, first_tick, last_tick, max_process):
    trace = observation["trace"]
    require(isinstance(trace, list) and trace, "missing lifecycle trace")
    previous = (-1, -1, -1)
    for event in trace:
        when = tuple(event[key] for key in ("physics_frame", "process_frame", "elapsed_usec"))
        # The first full scene can enter on the preparation tick before the first observed signal.
        require(all(map(nonnegative, when)) and all(a <= b for a, b in zip(previous, when))
                and first_tick - 1 <= when[0] <= last_tick and when[1] <= max_process,
                "out-of-window or out-of-order lifecycle event")
        check_state(event["state"], observation["max_live_worlds"])
        previous = when
    require(trace[-1]["state"] == observation["final_state"], "last lifecycle state differs from final_state")


def check_goals(observation, first_tick, last_tick, max_process):
    condition = observation["condition"]
    qualifying_ticks = []
    n_restored = 0
    previous = (-1, -1, -1)
    games = set()
    for event in observation["goal_events"]:
        tick = event["physics_frame"]
        when = (tick, event["process_frame"], event["elapsed_usec"])
        require(all(map(nonnegative, when)) and first_tick <= tick <= last_tick
                and when[1] <= max_process and all(a <= b for a, b in zip(previous, when)),
                "out-of-window or out-of-order goal event")
        previous = when
        before, after = event["before"], event["after"]
        check_state(before, observation["max_live_worlds"])
        check_state(after, observation["max_live_worlds"])
        require(all(nonnegative(event[key]) for key in (
            "game_id", "world", "shots_used", "deadline_msec",
        )) and type(event["local_active"]) is bool, "invalid goal metadata")
        require(event["game_id"] not in games, "duplicate goal signal for game")
        games.add(event["game_id"])
        qualifies = (
            event["phase"] in ACTIVE_PHASES and event["local_active"] and before["scale"] < 1.0
        )
        require(event["qualifies"] is qualifies, "mislabelled goal qualification")
        restored = condition == "restore" and qualifies
        require(event["restored"] is restored, "unexpected restore decision")
        for key in ("live_worlds", "local_owner_worlds", "active_worlds", "ready_worlds",
                    "terminal_worlds", "distinct_non_owner", "distinct_active_non_owner"):
            require(before[key] == after[key], "world state changed inside synchronous goal callback")
        require(after["scale"] == (1.0 if restored else before["scale"]), "wrong post-goal scale")
        if qualifies:
            require(close(before["scale"], SLOW_SCALE) and before["local_owner_worlds"] > 0
                    and before["active_worlds"] > 0
                    and event["deadline_msec"] > 0 and event["shots_used"] > 0,
                    "goal hook did not see the stock slow-motion write")
            qualifying_ticks.append(tick)
        n_restored += int(restored)
    require(observation["qualifying_goals"] == len(qualifying_ticks)
            and observation["driver_restorations"] == n_restored, "goal totals differ from event log")
    return qualifying_ticks


def validate_trace(observation):
    condition = observation["condition"]
    mode = observation["mode"]
    require(condition in {"observe", "restore"} and mode in {"search", "fixed_probe"},
            "unsupported observation condition or mode")
    if mode == "search":
        require(tuple(observation[key] for key in (
            "batch_size", "beam_width", "offsets_per_body", "max_candidates",
        )) == (40, 1, 5, 150), "unexpected B40 search settings")
    require(observation["coverage_complete"] is True and observation["starting_scale"] == 1.0,
            "driver timing coverage is incomplete")
    require(all(observation[key] == 0 for key in (
        "trace_entries_dropped", "physics_delta_intervals_dropped", "physics_delta_invalid_samples",
    )), "driver lost or recorded invalid samples")
    max_worlds = observation["max_live_worlds"]
    require(nonnegative(max_worlds) and max_worlds > 0, "no observed world")
    check_state(observation["final_state"], max_worlds)
    require(observation["final_state"]["live_worlds"] == 0
            and observation["final_state"]["scale"] == 1.0, "incomplete world teardown")

    first_tick = observation["first_physics_signal"]
    last_tick = observation["last_physics_signal"]
    total = observation["physics_delta_samples"]
    require(all(map(nonnegative, (first_tick, last_tick, total)))
            and 0 < total == last_tick - first_tick + 1, "inconsistent physics-signal bounds")
    for phase in ("physics_frame", "process_frame"):
        samples = observation["frame_samples"][phase]
        counts = [samples[key] for key in ("active_sibling_exposure", "exposure", "overlap", "total")]
        require(all(map(nonnegative, counts)) and counts == sorted(counts) and counts[-1] > 0,
                f"invalid {phase} counters")
    require(observation["frame_samples"]["physics_frame"]["total"] == total, "signal and delta counts differ")

    max_process = observation["frame_samples"]["process_frame"]["total"]
    check_lifecycle(observation, first_tick, last_tick, max_process)
    qualifiers = check_goals(observation, first_tick, last_tick, max_process)
    first_goal = qualifiers[0] if qualifiers else last_tick + 1
    expected_tick = first_tick
    previous_process = 0
    intervals = observation["physics_delta_intervals"]
    references = []
    for row in intervals:
        start, end, count = (row[key] for key in ("first_physics_frame", "last_physics_frame", "samples"))
        first_process, last_process = (row[key] for key in ("first_process_frame", "last_process_frame"))
        require(all(map(nonnegative, (start, end, count, first_process, last_process)))
                and start == expected_tick and 0 < count == end - start + 1 and end <= last_tick,
                "delta interval has a gap, overlap, or wrong sample total")
        require(row["phase"] == "physics_delta_callback"
                and previous_process <= first_process <= last_process, "invalid delta callback chronology")
        sample = row["sample"]
        check_state(sample, max_worlds)
        delta = sample["delta_seconds"]
        require(positive_number(delta), "physics delta must be finite and positive")
        # Only use a live, normal-scale, owner-free sample prior to the first observed stock write.
        reference_count = min(end + 1, first_goal) - start
        if (reference_count > 0 and sample["scale"] == 1.0
                and sample["live_worlds"] > 0 and sample["local_owner_worlds"] == 0):
            references.append((delta, reference_count))
        expected_tick = end + 1
        previous_process = last_process
    require(expected_tick == last_tick + 1, "delta intervals do not cover the physics-signal window")
    require(references and observation["physics_ticks_per_second"] == 60, "no live ordinary delta reference")
    reference_samples = sum(count for _, count in references)
    reference = sum(delta * count for delta, count in references) / reference_samples
    require(close(reference, 1 / 60) and all(close(delta, reference) for delta, _ in references),
            "ordinary delta reference is unstable or differs from 60 Hz")

    reduced_samples = reduced_owned = reduced_sibling = reduced_active = trigger_step_reduced = 0
    sibling_opportunities = active_opportunities = normal_sibling = normal_active = 0
    goal_tick = 0
    events = iter(event for event in observation["goal_events"] if event["qualifies"])
    goal = next(events, None)
    for row in intervals:
        sample = row["sample"]
        delta = sample["delta_seconds"]
        count = row["samples"]
        while goal is not None and goal["physics_frame"] <= row["last_physics_frame"]:
            # A signal may run after the passive callback on the same physics tick.
            require(row["first_process_frame"] <= goal["process_frame"] <= row["last_process_frame"] + 1,
                    "goal process frame falls outside its delta interval")
            goal = next(events, None)
        on_trigger = 0
        while goal_tick < len(qualifiers) and qualifiers[goal_tick] <= row["last_physics_frame"]:
            # Several worlds can reach a goal on the same tick; exclude that physics step only once.
            if goal_tick == 0 or qualifiers[goal_tick] != qualifiers[goal_tick - 1]:
                on_trigger += 1
            goal_tick += 1
        pre_goal = max(0, min(row["last_physics_frame"], first_goal - 1) - row["first_physics_frame"] + 1)
        later = count - pre_goal - on_trigger
        if sample["local_owner_worlds"] > 0:
            sibling_opportunities += later * int(sample["distinct_non_owner"])
            active_opportunities += later * int(sample["distinct_active_non_owner"])
            if close(delta, reference) and sample["scale"] == 1.0:
                normal_sibling += later * int(sample["distinct_non_owner"])
                normal_active += later * int(sample["distinct_active_non_owner"])
        if close(delta, reference):
            continue
        require(close(delta, reference * SLOW_SCALE), "unexpected effective delta outside ordinary/slow values")
        require(row["first_physics_frame"] >= first_goal, "reduced effective delta predates any goal trigger")
        trigger_step_reduced += on_trigger
        reduced_samples += later
        if close(sample["scale"], SLOW_SCALE) and sample["local_owner_worlds"] > 0:
            reduced_owned += later
            reduced_sibling += later * int(sample["distinct_non_owner"])
            reduced_active += later * int(sample["distinct_active_non_owner"])
    require(condition != "restore" or reduced_samples == 0, "later reduced effective delta leaked into restore arm")
    if not qualifiers:
        mechanism = "no_qualifying_trigger"
    elif condition == "restore" and normal_sibling:
        mechanism = "restored_without_later_reduced_delta"
    elif condition == "restore":
        mechanism = "restore_without_later_normal_sibling_opportunity"
    elif reduced_sibling:
        mechanism = "observed_reduced_delta_with_sibling"
    else:
        mechanism = "no_observed_reduced_delta_with_sibling"
    return {"condition": condition, "mode": mode, "mechanism": mechanism,
            "ordinary_delta_seconds": reference, "ordinary_reference_samples": reference_samples,
            "physics_samples": total, "qualifying_goals": len(qualifiers),
            "trigger_step_reduced_delta_samples": trigger_step_reduced,
            "later_sibling_opportunities": sibling_opportunities,
            "later_active_sibling_opportunities": active_opportunities,
            "later_normal_sibling_samples": normal_sibling,
            "later_normal_active_sibling_samples": normal_active,
            "later_reduced_delta_samples": reduced_samples, "later_reduced_owner_samples": reduced_owned,
            "later_reduced_sibling_samples": reduced_sibling, "later_reduced_active_sibling_samples": reduced_active}


def validate_fixed(receipt, trace, *, required=12, aim_count=5):
    require(nonnegative(required) and required > 0 and nonnegative(aim_count)
            and 0 < aim_count <= 6, "invalid expected fixed-aim goal or count")
    require(trace["mode"] == "fixed_probe", "receipt requires fixed probe mode")
    require(receipt["distinct_spaces"] is True and receipt["idle_sibling_shots"] == 0
            and receipt["requested_aims"] == aim_count and nonnegative(receipt["shots_used"])
            and 0 < receipt["shots_used"] <= aim_count, "invalid fixed-aim sibling or shot ledger")
    require(type(receipt.get("won")) is bool and nonnegative(receipt.get("stars"))
            and nonnegative(receipt.get("removed")), "invalid fixed-aim win, stars, or removal tally")
    if trace["condition"] == "observe":
        require(receipt["won"] is True and receipt["stars"] == 3 and receipt["shots_used"] == aim_count
                and receipt["removed"] >= required, "observe control never reached its archived three-star win")
        require(trace["mechanism"] == "observed_reduced_delta_with_sibling",
                "fixed observe probe did not witness a reduced step with a sibling")
    else:
        require(trace["mechanism"] == "restored_without_later_reduced_delta",
                "fixed restore probe did not verify the intervention")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--fixed-receipt", type=Path)
    parser.add_argument("--fixed-required", type=int, default=12)
    parser.add_argument("--fixed-aim-count", type=int, default=5)
    args = parser.parse_args()
    try:
        trace = validate_trace(json.loads(args.trace.read_bytes()))
        if args.fixed_receipt:
            validate_fixed(json.loads(args.fixed_receipt.read_bytes()), trace,
                           required=args.fixed_required, aim_count=args.fixed_aim_count)
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as error:
        print(f"C observer validation failed: {error}", file=sys.stderr)
        return 2
    print(json.dumps(trace, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
