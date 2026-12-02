"""Try additional exposed counting targets on sparse, deeper Alpine goals."""

import itertools
import random

import layout_tool as layout
from geometry import distance, signature


def proposals(spec, rng):
    # v0 puts the luggage rack's last tier in the final layer of its recipe.
    # Expose counting cargo at the same positions and offer extra ground singles.
    goal_type = spec["goal"]["type"]
    if goal_type == "remove_tagged":
        caps = spec["goal"]["product_ids"]
    elif goal_type == "break_ice":
        caps = ["ice_cube", "ice_pillar"]
    else:
        caps = [None]  # Keep existing products; the tops may be non-counting freight.
    spaces = [(-0.66, 0.55), (-0.22, 0.55), (0.22, 0.55), (0.66, 0.55), (0, 0.76)]
    for count in (1, 2, 0):
        options = list(itertools.product(caps, itertools.combinations(spaces, count)))
        rng.shuffle(options)
        for cap, points in options:
            layers = spec["layers"].copy()
            tops = []
            for token in layers[-1].split():
                original, position = token.rstrip("!").split("@")
                tops.append(f"{cap or original}@{position}")
            layers[-1] = " ".join(tops)
            if points:
                product = cap or "jam_red"
                layers.append(" ".join(f"{product}@{x:.2f},{z:.2f}" for x, z in points))
            yield dict(spec, layers=layers, goal=spec["goal"].copy()), len(points)


def roomier_midpoint(items):
    """Find a strictly roomier gap on the newly added single's own row."""
    single = items[-1]
    xs = sorted(p.x for p in items[:-1] if p.z == single.z and not p.supports)
    if len(xs) < 2:
        return None
    left, right = max(zip(xs, xs[1:]), key=lambda pair: pair[1] - pair[0])
    x = round((left + right) / 2, 2)
    old_clearance = min(abs(p - single.x) for p in xs)
    if min(abs(p - x) for p in xs) <= old_clearance + 1e-6:
        return None
    return x


def nearest_if_novel(sig, slot, signatures, history, recent, chapter, global_min):
    """Return nearest campaign distance after both sides of the chapter pass."""
    for j, other in enumerate(signatures):
        if j == slot:
            continue
        threshold = max(chapter, global_min)
        if abs(slot - j) <= 5:
            threshold = max(threshold, recent)
        if distance(sig, other) < threshold:
            return None
    nearest = min(distance(sig, other) for other in history)
    return nearest if nearest >= global_min else None


def spread_goals(seed, recipes, entries, signatures, history, catalog, assess_layout,
                 recent, chapter, global_min):
    # Both rounds check every chapter neighbor, including subsequent slots.
    def accept(slot, trial, singles, minimum_targets):
        gate, items, targets, fraction = assess_layout(trial, catalog)
        if gate:
            return 0, f"gate_{gate}"
        if len(targets) < minimum_targets:
            return 0, "target_supply"
        if singles and any(item.supports for item in items[-singles:]):
            return 0, "not_grounded"
        sig = signature(items, catalog)
        nearest = nearest_if_novel(sig, slot, signatures, history, recent, chapter, global_min)
        if nearest is None:
            return 0, "novelty"
        signatures[slot] = sig
        recipes[slot] = trial
        entries[slot].update(visibility=fraction, nearest_campaign=nearest)
        return len(targets), "accepted"

    reports = []
    single_slots = []
    for slot, (spec, entry) in enumerate(zip(recipes, entries)):
        proposal_outcomes = dict.fromkeys(
            ("gate_1", "gate_2", "target_supply", "not_grounded", "novelty", "accepted"), 0
        )
        report = {"id": spec["id"], "attempts": 0, "accepted": False,
                  "spread_outcomes": {"proposals": proposal_outcomes, "spacing": None}}
        reports.append(report)
        target = entry["target"]
        items = layout.build_layout(spec["layers"], catalog)
        original = layout.counting_items(spec, items, catalog)
        if target < 5 or original >= 2 * target:
            continue
        rng = random.Random(f"spread:{seed}:{spec['id']}")
        for trial, singles in proposals(spec, rng):
            report["attempts"] += 1
            trial["design"] += ", grammar=spread"
            count, outcome = accept(slot, trial, singles, max(original + 2, target + 1))
            proposal_outcomes[outcome] += 1
            if count:
                report.update(accepted=True, original_targets=original, targets=count)
                if singles == 1:
                    single_slots.append(slot)
                break

    # Other slots may have changed since the first pass. Try filling the widest
    # interior gap only when doing so increases the single's horizontal clearance.
    for slot in single_slots:
        spec = recipes[slot]
        items = layout.build_layout(spec["layers"], catalog)
        x = roomier_midpoint(items)
        if x is None:
            continue
        item = items[-1]
        layers = spec["layers"].copy()
        layers[-1] = f"{item.product_id}@{x:.2f},{item.z:.2f}"
        trial = dict(spec, layers=layers, goal=spec["goal"].copy())
        report = reports[slot]
        report["attempts"] += 1
        count, outcome = accept(slot, trial, 1, report["targets"])
        report["spread_outcomes"]["spacing"] = outcome
        report["spacing_proposal"] = dict(from_x=item.x, to_x=x, z=item.z, accepted=bool(count))

    for slot, entry in enumerate(entries):
        entry["chapter_distances"] = [distance(signatures[slot], s) for s in signatures[:slot]]
    return reports
