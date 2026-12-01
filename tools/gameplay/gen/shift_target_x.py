"""Try one explicit X shift of a counted deck leaf."""

from decimal import Decimal
import re

import layout_tool as layout
from geometry import distance, signature
from ground_target import level_sha256
from relocate_target import moved_layers
from spread import nearest_if_novel


def shift_request(selection):
    if selection is None:
        return None
    if not isinstance(selection, (tuple, list)) or len(selection) != 3:
        raise ValueError("--shift-target-x requires ID ITEM OFFSET_MM")
    uid, item, offset = selection
    if type(uid) is not int:
        raise ValueError("--shift-target-x ID must be an integer")
    if not isinstance(item, str) or not re.fullmatch(r"p[0-9]{2}", item):
        raise ValueError("--shift-target-x ITEM must be an authored ID such as p10")
    error = "--shift-target-x OFFSET_MM must be a nonzero decimal in 0.1 mm increments"
    if type(offset) not in (str, int, float, Decimal):
        raise ValueError(error)
    value = str(offset)
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)", value):
        raise ValueError(error)
    numerator, denominator = Decimal(value).as_integer_ratio()
    tenths, remainder = divmod(numerator * 10, denominator)
    if not tenths or remainder:
        raise ValueError(error)
    return {"id": uid, "item": item, "offset_tenths_mm": tenths}


def shift_target_x(slot, recipes, entries, mutations, signatures, history, catalog,
                   assess_layout, thresholds, *, request):
    spec = recipes[slot]
    items = layout.build_layout(spec["layers"], catalog)
    original = layout.to_level_json(spec, items, catalog)
    placement_sha = level_sha256(spec, items, catalog)
    item_id = request["item"]
    index = next((i for i, body in enumerate(items) if body.item_id == item_id), None)
    targets = {body.item_id for body in items if layout.counting_items(spec, [body], catalog)}
    mutation = mutations[slot]
    mutation["attempts"] += 1
    entry = entries[slot]
    report = dict(request, proposal_family="explicit-shift-x", accepted=False, attempts=1,
                  reason=None, old_position=None, new_position=None, target_ids=sorted(targets),
                  baseline_sha256=placement_sha, fixture_sha256=placement_sha,
                  total_proposals=entry["draw"] + mutation["attempts"])
    if index is None:
        return dict(report, reason="item_absent")
    donor = items[index]
    old = original["products"][index]["position"]
    report["old_position"] = old
    if item_id not in targets or donor.supports or any(item_id in body.supports for body in items):
        return dict(report, reason="not_counting_leaf")
    # Two positions on the deck cannot differ by more than its diameter.
    if abs(request["offset_tenths_mm"]) > 20_000 * layout.PLATFORM_RADIUS:
        return dict(report, reason="gate_1")
    trial = dict(spec, layers=moved_layers(spec["layers"], donor, index,
                                          x_offset_tenths_mm=request["offset_tenths_mm"]),
                 goal=spec["goal"].copy())
    gate, placed, new_targets, visible = assess_layout(trial, catalog)
    if gate:
        return dict(report, reason=f"gate_{gate}")
    if any(before.supports != after.supports for before, after in zip(items, placed)):
        return dict(report, reason="support")

    adjusted = layout.to_level_json(trial, placed, catalog)
    position = adjusted["products"][index]["position"]
    changed_x = Decimal(str(position[0])) - Decimal(str(old[0]))
    adjusted["products"][index]["position"] = [old[0], *position[1:]]
    offset_m = Decimal(request["offset_tenths_mm"]).scaleb(-4)
    if adjusted != original or new_targets != targets or changed_x != offset_m:
        return dict(report, reason="invariants")

    sig = signature(placed, catalog)
    nearest = nearest_if_novel(sig, slot, signatures, history, *thresholds)
    if nearest is None:
        return dict(report, reason="novelty")
    recipes[slot] = trial
    signatures[slot] = sig
    entry.update(visibility=visible, nearest_campaign=nearest)
    for i, other in enumerate(signatures):
        if i != slot:
            entries[max(i, slot)]["chapter_distances"][min(i, slot)] = distance(sig, other)
    mutation.setdefault("original_targets", len(targets))
    mutation.update(accepted=True, targets=len(targets))
    return dict(report, accepted=True, new_position=position, visibility=visible,
                nearest_campaign=nearest, fixture_sha256=level_sha256(trial, placed, catalog))
