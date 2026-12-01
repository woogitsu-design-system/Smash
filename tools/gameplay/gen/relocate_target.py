"""Move one counting leaf away from its nearest counting neighbor on a spread board."""

import math
from collections import Counter
from dataclasses import replace
from decimal import Decimal

import layout_tool as layout
from geometry import distance, signature
from ground_target import level_sha256, ranked_positions
from spread import nearest_if_novel


def moved_layers(layers, donor, index, x=None, z=None, *, x_offset_tenths_mm=None):
    """Replace grid coordinates or shift authored X, retaining the rest of the token."""
    layers = layers.copy()
    tokens = layers[donor.layer].split()
    local = index - sum(len(layer.split()) for layer in layers[:donor.layer])
    token = tokens[local]
    body = token.rstrip("!~^+=")
    flags = token[len(body):]
    placement, separator, yaw = body.partition("/")
    product, _, coordinates = placement.partition("@")
    if x_offset_tenths_mm is None:
        coordinates = f"{x:.2f},{z:.2f}"
    else:
        old_x, comma, old_z = coordinates.partition(",")
        shifted_x = Decimal(old_x or "0") + Decimal(x_offset_tenths_mm).scaleb(-4)
        coordinates = f"{shifted_x:f}{comma}{old_z}"
    tokens[local] = f"{product}@{coordinates}{separator}{yaw}{flags}"
    layers[donor.layer] = " ".join(tokens)
    return layers


def relocate_target(slot, recipes, entries, mutations, signatures, history, catalog,
                    assess_layout, thresholds, *, budget=None):
    spec = recipes[slot]
    entry = entries[slot]
    mutation = mutations[slot]
    items = layout.build_layout(spec["layers"], catalog)
    original = layout.to_level_json(spec, items, catalog)
    targets = [p for p in items if layout.counting_items(spec, [p], catalog)]
    target_ids = {p.item_id for p in targets}
    supports = {support for p in items for support in p.supports}
    leaves = [p for p in targets if p.item_id not in supports]
    spread_hash = level_sha256(spec, items, catalog)
    report = dict(
        id=spec["id"], proposal_family="maximin-relocate-single",
        original_draws=entry["draw"], spread_attempts=mutation["attempts"],
        spread_accepted=mutation["accepted"], original_targets=len(targets),
        raw_required=original["goal"]["required"], target_ids=sorted(target_ids),
        attempts=0, eligible_points=0, rejected={}, accepted=False,
        total_proposals=entry["draw"] + mutation["attempts"],
        spread_fixture_sha256=spread_hash, fixture_sha256=spread_hash,
    )
    if budget is not None:
        report.update(budget=budget, budget_exhausted=False)
    if len(targets) < 2 or not leaves:
        return report

    def nearest_squared(p):
        return round(min((p.x - q.x)**2 + (p.z - q.z)**2 for q in targets if q is not p), 10)

    donor = min(leaves, key=lambda p: (nearest_squared(p), p.item_id))
    index = items.index(donor)
    earlier = items[:index]
    original_position = original["products"][index]["position"]
    old_dist = nearest_squared(donor)
    points = [point for point in ranked_positions([p for p in targets if p is not donor])
              if point[2] > old_dist]
    report.update(donor=donor.item_id, old_position=original_position,
                  old_min_distance=math.sqrt(old_dist), eligible_points=len(points))
    rejected = Counter()
    for x, z, d2 in points:
        # Reaching the cap only exhausts the budget if another proposal exists.
        if report["attempts"] == budget:
            report["budget_exhausted"] = True
            break
        report["attempts"] += 1
        # Only earlier items can lift the donor, and moving it cannot change their poses.
        moved = replace(donor, x=round(x, 2), z=round(z, 2))
        if layout.footprint_leaves_table(moved, earlier):
            rejected["gate_1"] += 1
            continue
        trial = dict(spec, layers=moved_layers(spec["layers"], donor, index, x, z),
                     goal=spec["goal"].copy())
        gate, placed, ids, visible = assess_layout(trial, catalog)
        if gate:
            rejected[f"gate_{gate}"] += 1
            continue
        if placed[index].supports or any(donor.item_id in p.supports for p in placed):
            rejected["support"] += 1
            continue
        level = layout.to_level_json(trial, placed, catalog)
        product = level["products"][index]
        new_position = product["position"]
        # Compare the whole serialized level while ignoring the one allowed change.
        product["position"] = original_position
        if ids != target_ids or level != original:
            rejected["invariants"] += 1
            continue
        sig = signature(placed, catalog)
        nearest = nearest_if_novel(sig, slot, signatures, history, *thresholds)
        if nearest is None:
            rejected["novelty"] += 1
            continue
        recipes[slot] = trial
        signatures[slot] = sig
        entry.update(visibility=visible, nearest_campaign=nearest)
        for j, other in enumerate(signatures):
            if j != slot:
                entries[max(j, slot)]["chapter_distances"][min(j, slot)] = distance(sig, other)
        mutation.setdefault("original_targets", len(targets))
        mutation.update(accepted=True, targets=len(targets))
        report.update(accepted=True, new_position=new_position, new_targets=len(targets),
                      new_min_distance=math.sqrt(d2), visibility=visible, nearest_campaign=nearest,
                      fixture_sha256=level_sha256(trial, placed, catalog))
        break
    report["rejected"] = dict(rejected)
    mutation["attempts"] += report["attempts"]
    report["total_proposals"] += report["attempts"]
    return report
