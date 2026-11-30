"""Add a counting product in the roomiest legal ground position on one spread board."""

import hashlib
import json
import math
from collections import Counter

import layout_tool as layout
from geometry import distance, signature
from spread import nearest_if_novel


def level_sha256(spec, items, catalog):
    level = layout.to_level_json(spec, items, catalog)
    encoded = json.dumps(level, indent=1, ensure_ascii=False) + "\n"
    return hashlib.sha256(encoded.encode()).hexdigest()


def ranked_positions(targets):
    """10 cm deck grid; ties prefer the front, then the center, then the left."""
    points = []
    for xi in range(-10, 11):
        for zi in range(-10, 11):
            x, z = xi / 10, zi / 10
            if math.hypot(x, z) <= layout.PLATFORM_RADIUS:
                d2 = min((x - p.x) ** 2 + (z - p.z) ** 2 for p in targets)
                points.append((x, z, round(d2, 10)))
    return sorted(points, key=lambda p: (-p[2], -p[1], abs(p[0]), p[0]))


def add_ground_target(slot, recipes, entries, mutations, signatures, history, catalog, assess_layout, thresholds):
    spec = recipes[slot]
    entry = entries[slot]
    mutation = mutations[slot]
    items = layout.build_layout(spec["layers"], catalog)
    targets = [p for p in items if layout.counting_items(spec, [p], catalog)]
    product = min(targets, key=lambda p: (-p.z, p.item_id)).product_id
    points = ranked_positions(targets)
    spread_hash = level_sha256(spec, items, catalog)
    report = dict(
        id=spec["id"], proposal_family="maximin-ground-single", product=product,
        original_draws=entry["draw"], spread_attempts=mutation["attempts"],
        spread_accepted=mutation["accepted"], original_targets=len(targets),
        grid_points=len(points), attempts=0, accepted=False,
        spread_fixture_sha256=spread_hash, fixture_sha256=spread_hash,
    )
    rejected = Counter()
    for x, z, d2 in points:
        report["attempts"] += 1
        layers = [*spec["layers"], f"{product}@{x:.2f},{z:.2f}"]
        trial = dict(spec, layers=layers, goal=spec["goal"].copy())
        gate, placed, target_ids, visible = assess_layout(trial, catalog)
        if gate:
            rejected[f"gate_{gate}"] += 1
            continue
        if placed[-1].supports or len(target_ids) != len(targets) + 1:
            rejected["ground_or_count"] += 1
            continue
        sig = signature(placed, catalog)
        nearest = nearest_if_novel(sig, slot, signatures, history, *thresholds)
        if nearest is None:
            rejected["novelty"] += 1
            continue
        recipes[slot] = trial
        signatures[slot] = sig
        entry.update(visibility=visible, nearest_campaign=nearest)
        # The triangular distance matrix already contains the spread chapter.
        for j, other in enumerate(signatures):
            if j != slot:
                entries[max(j, slot)]["chapter_distances"][min(j, slot)] = distance(sig, other)
        mutation.setdefault("original_targets", len(targets))
        mutation.update(accepted=True, targets=len(target_ids))
        report.update(
            accepted=True, x=x, z=z, nearest_target_m=math.sqrt(d2),
            new_targets=len(target_ids), visibility=visible, nearest_campaign=nearest,
            fixture_sha256=level_sha256(trial, placed, catalog),
        )
        break
    mutation["attempts"] += report["attempts"]
    report["total_proposals"] = entry["draw"] + mutation["attempts"]
    report["rejected"] = dict(rejected)
    return report
