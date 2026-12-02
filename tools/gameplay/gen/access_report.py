"""Report nominal Alpine center access for existing generator output without modifying it."""

import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import layout_tool as layout
from geometry import visibility


EYE = (0., 2.75, 7.1)
VIEWPORT = (540, 960)
OFFSETS = ((0, 0), (4, 0), (-4, 0), (0, 4), (0, -4))
GRAVITY = 9.8
PHYSICS_HZ = 60
HORIZON_MS = 350
MIN_LEAD_MS = 8
WORLD = "table_or_floor"


@dataclass(frozen=True)
class Shape:
    center: tuple
    half: tuple
    cylinder: bool = False


TABLE = Shape((0., .70, 0.), (1.13, .10, 1.13), cylinder=True)


def difference(a, b):
    return tuple(x - y for x, y in zip(a, b, strict=True))


def read_json(path):
    raw = path.read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def upright_shape(item, product):
    center = (item.x, item.y, item.z)
    if product["collider"] == "cylinder":
        r = product["collider_radius"]
        return Shape(center, (r, product["collider_height"] / 2, r), cylinder=True)
    return Shape(center, item.half)


def slab_interval(origin, speed, half, lo, hi):
    if abs(speed) < 1e-12:
        return (lo, hi) if abs(origin) <= half else None
    a, b = sorted(((-half - origin) / speed, (half - origin) / speed))
    lo, hi = max(a, lo), min(b, hi)
    return (lo, hi) if lo <= hi else None


def ray_entry(direction, shape):
    origin = difference(EYE, shape.center)
    span = (0., 40.)
    if shape.cylinder:
        x, _, z = origin
        dx, _, dz = direction
        a, b = dx * dx + dz * dz, x * dx + z * dz
        c = x * x + z * z - shape.half[0] ** 2
        if a < 1e-12:
            if c > 0:
                return None
        else:
            discriminant = b * b - a * c
            if discriminant < 0:
                return None
            radial = math.sqrt(discriminant)
            span = (max(0., (-b - radial) / a), min(40., (-b + radial) / a))
            if span[0] > span[1]:
                return None
        span = slab_interval(origin[1], direction[1], shape.half[1], *span)
    else:
        for pos, velocity, half in zip(origin, direction, shape.half, strict=True):
            span = slab_interval(pos, velocity, half, *span)
            if span is None:
                break
    return span[0] if span is not None else None


def optical(aim, shapes, top):
    # Same nominal 9:16 Alpine framing as geometry.visibility. Test center
    # and cardinal rays against colliders, separately from projected box area.
    short = min(1., max(0., (4. - top) / 1.5))
    tangent = .45 * (1. - .05 * short)
    pitch = math.atan2(EYE[1] - (4.10 - .2 * short), EYE[2]) + math.atan(.78 * tangent)
    sine, cosine = math.sin(pitch), math.cos(pitch)
    x, y, z = difference(aim, EYE)
    depth = -sine * y - cosine * z
    if depth <= 0.:
        return [None] * len(OFFSETS)
    focal = (VIEWPORT[1] / 2) / tangent
    h_center = x / depth
    v_center = (cosine * y - sine * z) / depth
    screen_x = VIEWPORT[0] / 2 + h_center * focal
    screen_y = VIEWPORT[1] / 2 - v_center * focal
    rays = []
    for dx, dy in OFFSETS:
        if not (0 <= screen_x + dx < VIEWPORT[0] and 0 <= screen_y + dy < VIEWPORT[1]):
            rays.append(None)
            continue
        h = h_center + dx / focal
        v = v_center - dy / focal
        vector = (h, -sine + cosine * v, -cosine - sine * v)
        magnitude = math.hypot(*vector)
        direction = tuple(axis / magnitude for axis in vector)
        hits = sorted((dist, uid) for uid, shape in shapes.items()
                      if (dist := ray_entry(direction, shape)) is not None)
        rays.append(hits[0][1] if hits and (len(hits) == 1 or hits[1][0] - hits[0][0] >= .001) else None)
    return rays


def launch(aim, projectile):
    # Approximate the stock four-pass barrel/low-arc refinement. An aim that
    # would need clamping is outside this exact-center diagnostic.
    bounds = projectile["aim"]
    if any(not bounds[f"min_{axis}"] <= value <= bounds[f"max_{axis}"]
           for axis, value in zip("xyz", aim, strict=True)):
        return None
    pivot = projectile["launch"]["pivot"]
    barrel = projectile["launch"]["barrel_length"]
    speed = projectile["base_speed"]

    def muzzle(direction):
        scale = barrel / math.hypot(*direction)
        return tuple(start + scale * part for start, part in zip(pivot, direction, strict=True))

    def solve(origin):
        x, y, z = difference(aim, origin)
        distance = math.hypot(x, z)
        square_speed = speed ** 2
        discriminant = square_speed ** 2 - GRAVITY * (GRAVITY * distance ** 2 + 2 * y * square_speed)
        if distance < .0001 or discriminant < 0:
            return None
        tangent = (square_speed - math.sqrt(discriminant)) / (GRAVITY * distance)
        horizontal = speed / math.hypot(1., tangent)
        return (horizontal * x / distance, horizontal * tangent, horizontal * z / distance)

    direction = difference(aim, pivot)
    if not math.hypot(*direction):
        return None
    origin = muzzle(direction)
    for _ in range(4):
        velocity = solve(origin)
        if velocity is None:
            return None
        next_origin = muzzle(velocity)
        settled = math.dist(next_origin, origin) ** 2 < 1e-8
        origin = next_origin
        if settled:
            break
    velocity = solve(origin)
    return (origin, velocity) if velocity is not None else None


def distance_squared(point, shape):
    x, y, z = difference(point, shape.center)
    hx, hy, hz = shape.half
    vertical = max(0., abs(y) - hy) ** 2
    if shape.cylinder:
        return max(0., math.hypot(x, z) - hx) ** 2 + vertical
    return max(0., abs(x) - hx) ** 2 + vertical + max(0., abs(z) - hz) ** 2


def first_overlap(trajectory, shapes, target, radius, fixed):
    origin, velocity = trajectory
    first = None
    target_time = None
    for ms in range(HORIZON_MS + 1):
        t = ms / 1000
        x, y, z = (start + t * speed for start, speed in zip(origin, velocity, strict=True))
        if fixed:
            n, f = divmod(ms * PHYSICS_HZ, 1000)
            y -= GRAVITY * (n * (n + 1) + (2 * n + 2) * f / 1000) / (2 * PHYSICS_HZ ** 2)
        else:
            y -= GRAVITY * t * t / 2
        point = (x, y, z)
        if first is None:
            hits = sorted(uid for uid, shape in shapes.items() if distance_squared(point, shape) <= radius ** 2)
            if y <= radius or distance_squared(point, TABLE) <= radius ** 2:
                hits.append(WORLD)
            if hits:
                first = {"ms": ms, "hit_ids": hits}
        if distance_squared(point, shapes[target]) <= radius ** 2:
            # Beyond the first overlap this is a counterfactual, unimpeded path.
            target_time = ms
            break
    return {"first": first, "target_ms": target_time}


def classify(target, models):
    if all(model["first"] and model["first"]["hit_ids"] == [target] for model in models):
        return "target_first_both"
    blockers = []
    for model in models:
        first, target_time = model["first"], model["target_ms"]
        if (first is None or len(first["hit_ids"]) != 1 or target in first["hit_ids"]
                or target_time is None or target_time - first["ms"] < MIN_LEAD_MS):
            return "ambiguous"
        blockers.append(first["hit_ids"][0])
    if blockers[0] != blockers[1]:
        return "ambiguous"
    return "stable_world_first" if blockers[0] == WORLD else "stable_other_product_first"


def report_level(level, catalog, projectile):
    items = {}
    platform = level["platform"]
    supported = (level["world"] == "alpine"
                 and not platform.get("turn_step_degrees")
                 and platform["radius"] == layout.PLATFORM_RADIUS
                 and platform["top_y"] == layout.PLATFORM_TOP_Y)
    for body in level["products"]:
        uid, product_id = body["id"], body["product_id"]
        if uid in items:
            raise ValueError(f"duplicate product ID {uid!r}")
        product = catalog[product_id]
        x, y, z = body["position"]
        half, _ = layout._rot_aabb(product["dimensions"], "up", 0.)
        items[uid] = layout.Placed(uid, product_id, x, z, 0., "up", half, y=y,
                                   counts=body["counts_for_goal"], protected=body.get("protected", False))
        supported &= not any(body["rotation_degrees"]) and product["collider"] in {"box", "cylinder"}
    eligible = sorted(uid for uid, body in items.items() if layout.counting_items(level, [body], catalog))
    report = {"eligible": len(eligible), "counts": {}, "targets": []}
    if not supported:
        report.update(status="unsupported_layout", reason="requires fixed stock Alpine platform and upright box or cylinder colliders")
        return report
    report["status"] = "modeled"
    shapes = {uid: upright_shape(item, catalog[item.product_id]) for uid, item in items.items()}
    roster = list(items.values())
    top = max((item.top for item in roster), default=0.)
    for uid in eligible:
        word = struct.pack(">3f", *shapes[uid].center)
        aim = struct.unpack(">3f", word)
        optical_ids = optical(aim, shapes, top)
        row = {"target": uid, "word_be": word.hex(), "visibility": round(visibility(roster, {uid}), 8),
               "grounded": abs(items[uid].bottom - layout.PLATFORM_TOP_Y) < .001, "rays": optical_ids}
        if optical_ids != [uid] * len(OFFSETS):
            category = "nominal_five_rays_miss"
        elif (trajectory := launch(aim, projectile)) is None:
            category = "unsupported_aim"
        else:
            continuous, chord = [first_overlap(trajectory, shapes, uid, projectile["radius"], fixed)
                                 for fixed in (False, True)]
            row.update(continuous=continuous, fixed60=chord)
            category = classify(uid, (continuous, chord))
            if category == "stable_other_product_first":
                blocker = continuous["first"]["hit_ids"][0]
                row["earlier_product"] = {"id": blocker, "eligible": blocker in eligible}
        row["category"] = category
        report["targets"].append(row)
    report["counts"] = dict(Counter(row["category"] for row in report["targets"]))
    return report


def report_generated(directory, selected=None):
    generation, generation_sha = read_json(directory / "generation.json")
    ids = [row["id"] for row in generation["levels"]]
    if not all(type(uid) is int and uid >= layout.LAB_ID_MIN for uid in ids) or len(set(ids)) != len(ids):
        raise ValueError("generation.json needs unique lab level IDs")
    if selected is not None and selected not in ids:
        raise ValueError(f"level {selected} is absent from generation.json")
    products, catalog_sha = read_json(Path(layout.PRODUCTS_PATH))
    catalog = {row["id"]: row for row in products["products"]}
    projectile, projectile_sha = read_json(Path(layout.REPO) / "data/projectile.json")
    report = {"model": "nominal_alpine_normal_center_v1", "generation_sha256": generation_sha,
              "catalog_sha256": catalog_sha, "projectile_sha256": projectile_sha,
              "seed": generation["seed"], "grammar": generation.get("grammar", "v0"),
              "sample_ms": 1, "horizon_ms": HORIZON_MS, "min_earlier_ms": MIN_LEAD_MS,
              "viewport": VIEWPORT, "ray_offsets": OFFSETS, "levels": []}
    for uid in sorted(ids if selected is None else [selected]):
        level, fixture_sha = read_json(directory / layout.level_file_name(uid))
        if level["id"] != uid:
            raise ValueError(f"fixture ID differs from generation entry {uid}")
        report["levels"].append({"id": uid, "fixture_sha256": fixture_sha, **report_level(level, catalog, projectile)})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generated_directory", type=Path)
    parser.add_argument("--level", type=int, help="report one level from the generated roster")
    args = parser.parse_args()
    try:
        report = report_generated(args.generated_directory, args.level)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"Access report: {exc}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
