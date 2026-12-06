#!/usr/bin/env python3
"""Snack Smash layout tool.

Turns compact, hand-written tower recipes (tools/gameplay/level_recipes.py) into the
explicit level JSON files the game loads (data/levels/level_XX.json) and into
data/level_plan.json.

A recipe is a list of *layers* from the table upwards. Each layer is a string of
tokens; every token places one product by "dropping" it straight down at (x, z)
until it rests on the table or on what is already there. The tool computes the
exact resting height from the product dimensions in data/products.json (plus a
tiny, measured solver-settle compensation), checks that every piece is properly
supported, and writes explicit positions/rotations — nothing is random and the
game never re-computes a layout.

Token grammar (whitespace separated):
    product[:orient][@x[,z]][/yaw][flags]
      orient  up (default) | sx (lying, long axis along X) | sz (lying, axis along Z)
      @x,z    centre position in metres (default 0,0)
      /yaw    rotation about Y in degrees (default 0)
      flags   !  does not count for the goal
              ~  starts cracked (ice: the next solid hit breaks it)
              ^  protected (must stay on the table)
              +  intentionally stacked on a piece of the same layer (silences a warning)
              =  intentionally rests on only some of the pieces below; the slightly lower ones
                 stand free under it (silences the "uneven supports" warning)
Examples:
    "cereal_box@-0.45 milk_carton@0 chips_tube@0.45"
    "ice_beam"                       (centred beam resting on the row below)
    "soda_blue:sz@-0.2 soda_lime:sz@0.2"   (two cans lying on their side, rolling along X)
    "ice_beam@0.6,0/90"             (beam turned 90 degrees: long axis along Z)

Usage:
    python3 tools/gameplay/layout_tool.py build [ids...]      # write JSON (all levels by default)
    python3 tools/gameplay/layout_tool.py preview [ids...]    # PNG front/top previews -> /tmp/ss_layout
    python3 tools/gameplay/layout_tool.py check               # only run the support checks
A full `build` also writes data/level_plan.json and data/levels/index.json (id, file, world of every level).
Scratch ("lab") levels: `--recipes <file.py> --out <dir>` with ids >= 9000; they never touch the plan or the index.
"""
from __future__ import annotations

import json
import math
import os
import sys
from dataclasses import dataclass, field

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PRODUCTS_PATH = os.path.join(REPO, "data", "products.json")
LEVEL_DIR = os.path.join(REPO, "data", "levels")
PLAN_PATH = os.path.join(REPO, "data", "level_plan.json")
INDEX_NAME = "index.json"       # data/levels/index.json: the list of campaign levels the game and the tests read
LAB_ID_MIN = 9000               # ids >= 9000 are lab / fixture levels: never indexed, never shipped (LevelLoader.LAB_ID_MIN)
BALL_VARIANTS = ("normal", "heavy", "burst", "bounce")   # ProjectileFactory.VARIANTS


def level_file_name(level_id: int) -> str:
    """`level_%02d.json`: at least two digits (level_01 ... level_60, level_100, level_1000). Same rule as LevelLoader.file_name()."""
    return f"level_{level_id:02d}.json"


def ball_sequence(spec: dict) -> dict:
    """Recipe `balls` ({shot: variant} or a list, shot 1 first) -> canonical {"<shot>": "<variant>"} without ordinary balls."""
    raw = spec.get("balls") or {}
    if isinstance(raw, (list, tuple)):
        raw = {i + 1: v for i, v in enumerate(raw)}
    return {str(int(k)): raw[k] for k in sorted(raw, key=int) if raw[k] not in (None, "", "normal")}

PLATFORM_RADIUS = 1.08
PLATFORM_TOP_Y = 0.80
MAX_TOWER_TOP_Y = 4.10
# Spawn pieces in exact contact. With the project's solver settings (project.godot: 24 velocity /
# 4 position steps) a stack rests < 0.5 mm per contact below its geometric pose; any authored
# pre-penetration is pushed out by the position solver in the first ticks and shears the stack
# (measured: docs/agents/integration.md). Keep these at 0 unless the solver settings change.
SINK_ON_TABLE = 0.0
SINK_PER_LAYER = 0.0
EPS = 1e-4


def load_products() -> dict:
    with open(PRODUCTS_PATH) as f:
        data = json.load(f)
    return {p["id"]: p for p in data["products"]}


@dataclass
class Placed:
    item_id: str
    product_id: str
    x: float
    z: float
    yaw: float
    orient: str
    half: tuple          # AABB half extents (x, y, z) after rotation
    y: float = 0.0       # centre y
    rotation: tuple = (0.0, 0.0, 0.0)
    counts: bool = True
    cracked: bool = False
    protected: bool = False
    layer: int = 0
    is_round: bool = False   # upright cylinder (circular footprint)
    radius: float = 0.0
    supports: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    @property
    def top(self) -> float:
        return self.y + self.half[1]

    @property
    def bottom(self) -> float:
        return self.y - self.half[1]


def _rot_aabb(dims, orient: str, yaw: float):
    """Half extents of the axis-aligned bounds + Godot rotation_degrees (YXZ euler)."""
    dx, dy, dz = dims
    if orient == "up":
        ex, ey, ez = dx, dy, dz
        rot = (0.0, yaw, 0.0)
    elif orient == "sx":      # local Y axis -> world X  (rotate -90 about Z)
        ex, ey, ez = dy, dx, dz
        rot = (0.0, yaw, 90.0)
    elif orient == "sz":      # local Y axis -> world Z  (rotate 90 about X)
        ex, ey, ez = dx, dz, dy
        rot = (90.0, yaw, 0.0)
    else:
        raise ValueError(f"unknown orientation '{orient}'")
    c = abs(math.cos(math.radians(yaw)))
    s = abs(math.sin(math.radians(yaw)))
    hx = 0.5 * (ex * c + ez * s)
    hz = 0.5 * (ex * s + ez * c)
    return (hx, 0.5 * ey, hz), rot


def parse_token(tok: str):
    flags = ""
    while tok and tok[-1] in "!~^+=":
        flags += tok[-1]
        tok = tok[:-1]
    yaw = 0.0
    if "/" in tok:
        tok, y = tok.split("/", 1)
        yaw = float(y)
    x = z = 0.0
    if "@" in tok:
        tok, pos = tok.split("@", 1)
        parts = pos.split(",")
        x = float(parts[0])
        if len(parts) > 1:
            z = float(parts[1])
    orient = "up"
    if ":" in tok:
        tok, orient = tok.split(":", 1)
    return tok, orient, x, z, yaw, flags


def _overlap_1d(a0, a1, b0, b1):
    return min(a1, b1) - max(a0, b0)


def _footprint_overlap(a: Placed, b: Placed):
    """Overlap rectangle (x0, x1, z0, z1) of two footprints, or None."""
    ox = _overlap_1d(a.x - a.half[0], a.x + a.half[0], b.x - b.half[0], b.x + b.half[0])
    oz = _overlap_1d(a.z - a.half[2], a.z + a.half[2], b.z - b.half[2], b.z + b.half[2])
    if ox <= 0.012 or oz <= 0.012:
        return None
    # two upright cylinders: use the true circle distance
    if a.is_round and b.is_round:
        if math.hypot(a.x - b.x, a.z - b.z) >= a.radius + b.radius - 0.012:
            return None
    return (max(a.x - a.half[0], b.x - b.half[0]), min(a.x + a.half[0], b.x + b.half[0]),
            max(a.z - a.half[2], b.z - b.half[2]), min(a.z + a.half[2], b.z + b.half[2]))


def footprint_leaves_table(item: Placed, earlier=()) -> bool:
    """Whether a placement exceeds the deck limit while resting on the table."""
    radius = math.hypot(abs(item.x) + item.half[0] * 0.7, abs(item.z) + item.half[2] * 0.7)
    return radius > PLATFORM_RADIUS and not any(
        other.top > PLATFORM_TOP_Y + EPS and _footprint_overlap(item, other) is not None
        for other in earlier
    )


def _bounded_placement_geometry(item: Placed) -> bool:
    # Keep the complete path for unusual numbers and collider radii.
    return (
        abs(item.x) <= MAX_TOWER_TOP_Y
        and abs(item.z) <= MAX_TOWER_TOP_Y
        and all(0 < half <= MAX_TOWER_TOP_Y for half in item.half)
        and (
            not item.is_round
            or type(item.radius) in (float, int) and 0 < item.radius <= MAX_TOWER_TOP_Y
        )
    )


def build_layout(layers: list, products: dict, *, skip_placement_after_warning=False):
    """Place recipe items. The generator may skip positions after a fatal warning.

    With the opt-in enabled, later items still carry their product and goal
    metadata. Callers must discard the positions whenever validation finds a
    warning. Ordinary builds collect all positions and warnings.
    """
    placed: list[Placed] = []
    skip_placement = False
    n = 0
    for li, layer in enumerate(layers):
        for tok in layer.split():
            pid, orient, x, z, yaw, flags = parse_token(tok)
            if pid not in products:
                raise ValueError(f"unknown product '{pid}' in layer {li}: {layer}")
            p = products[pid]
            half, rot = _rot_aabb(p["dimensions"], orient, yaw)
            n += 1
            item = Placed(item_id=f"p{n:02d}", product_id=pid, x=x, z=z, yaw=yaw, orient=orient, half=half,
                          rotation=rot, counts="!" not in flags, cracked="~" in flags, protected="^" in flags, layer=li)
            item.is_round = p["collider"] == "cylinder" and orient == "up"
            item.radius = p.get("collider_radius") or min(p["dimensions"][0], p["dimensions"][2]) * 0.5
            if skip_placement:
                if not _bounded_placement_geometry(item):
                    return build_layout(layers, products)
                placed.append(item)
                continue
            # drop: rest on the highest overlapping top
            best_top = PLATFORM_TOP_Y
            overlaps = []
            for other in placed:
                rect = _footprint_overlap(item, other)
                if rect is not None:
                    overlaps.append((other, rect))
                    best_top = max(best_top, other.top)
            supports = [(o, r) for (o, r) in overlaps if abs(o.top - best_top) < 0.004]
            on_table = best_top <= PLATFORM_TOP_Y + EPS
            sink = SINK_ON_TABLE if on_table else SINK_PER_LAYER
            item.y = best_top - sink + half[1]
            item.supports = [o.item_id for (o, _r) in supports]
            _check_support(item, supports, overlaps, on_table, best_top, "+" in flags, "=" in flags)
            placed.append(item)
            if skip_placement_after_warning and item.warnings:
                if not all(_bounded_placement_geometry(other) for other in placed):
                    return build_layout(layers, products)
                skip_placement = True
    return placed


def _check_support(item: Placed, supports, overlaps, on_table: bool, best_top: float, stacked_ok: bool, uneven_ok: bool = False):
    w = item.warnings
    if on_table:
        if footprint_leaves_table(item):
            w.append("footprint leaves the table")
        return
    for (o, _r) in supports:
        if o.layer == item.layer and not stacked_ok:
            w.append(f"rests on {o.item_id} of the same layer (overlapping footprints?)")
    # lower neighbours that almost support it -> uneven support heights
    for (o, _r) in overlaps:
        gap = best_top - o.top
        if 0.004 <= gap < 0.03 and not uneven_ok:
            w.append(f"uneven supports: {o.item_id}({o.product_id}) is {gap * 1000:.0f} mm lower")
    x0 = min(r[0] for (_o, r) in supports)
    x1 = max(r[1] for (_o, r) in supports)
    z0 = min(r[2] for (_o, r) in supports)
    z1 = max(r[3] for (_o, r) in supports)
    margin = 0.025
    if not (x0 + margin <= item.x <= x1 - margin):
        w.append(f"centre of mass not over its supports in X (support {x0:.2f}..{x1:.2f}, x={item.x:.2f})")
    if not (z0 + margin <= item.z <= z1 - margin):
        w.append(f"centre of mass not over its supports in Z (support {z0:.2f}..{z1:.2f}, z={item.z:.2f})")
    if item.top > MAX_TOWER_TOP_Y:
        w.append(f"top {item.top:.2f} above the allowed tower height {MAX_TOWER_TOP_Y}")


def to_level_json(spec: dict, placed: list, products: dict) -> dict:
    goal = dict(spec["goal"])
    goal["required"] = resolve_required(spec, placed, products)
    items = []
    for it in placed:
        d = {
            "id": it.item_id,
            "product_id": it.product_id,
            "position": [round(it.x, 4), round(it.y, 4), round(it.z, 4)],
            "rotation_degrees": [it.rotation[0], it.rotation[1], it.rotation[2]],
            "counts_for_goal": it.counts,
        }
        if it.cracked:
            d["cracked"] = True
        if it.protected:
            d["protected"] = True
        items.append(d)
    platform = {"radius": PLATFORM_RADIUS, "top_y": PLATFORM_TOP_Y}
    if "turn_step_degrees" in spec:
        platform["turn_step_degrees"] = spec["turn_step_degrees"]
    return {
        "schema_version": 2,
        "id": spec["id"],
        "world": spec["world"],
        "title": spec["title"],
        "design": spec.get("design", ""),
        "platform": platform,
        "goal": goal,
        "base_shots": spec["shots"],
        "stars": {"three_star_max_shots": spec["stars"][0], "two_star_max_shots": spec["stars"][1]},
        **({"ball_sequence": ball_sequence(spec)} if ball_sequence(spec) else {}),
        "products": items,
        "layout_status": spec.get("layout_status",
                                  "generated by tools/gameplay/layout_tool.py from level_recipes.py; verified by tests/gameplay"),
    }


def counting_items(spec: dict, placed: list, products: dict) -> int:
    goal = spec["goal"]
    n = 0
    for it in placed:
        if not it.counts or it.protected:
            continue
        p = products[it.product_id]
        if goal["type"] == "remove_tagged":
            ids = goal.get("product_ids", [])
            tags = goal.get("tags", [])
            if ids and it.product_id not in ids:
                continue
            if any(t not in p.get("tags", []) for t in tags):
                continue
        elif goal["type"] == "break_ice":
            ids = goal.get("product_ids", [])
            if ids:
                if it.product_id not in ids:
                    continue
            elif p["material"] != "ice":
                continue
        n += 1
    return n


def resolve_required(spec: dict, placed: list, products: dict) -> int:
    """`required` of the goal; for remove_percent it is derived exactly like LevelLoader does."""
    goal = spec["goal"]
    if goal["type"] == "remove_percent" and "percent" in goal:
        return int(math.ceil(counting_items(spec, placed, products) * max(0.0, min(100.0, goal["percent"])) / 100.0 - 1e-9))
    return goal["required"]


def validate_spec(spec: dict, placed: list, products: dict) -> list:
    errs = []
    if "turn_step_degrees" in spec and spec["turn_step_degrees"] not in (45, 90):
        errs.append("turn_step_degrees must be 45 or 90")
    cnt = counting_items(spec, placed, products)
    req = resolve_required(spec, placed, products)
    if req > cnt:
        errs.append(f"goal requires {req} but only {cnt} items count")
    errs += _line_errors(spec, placed)
    three, two = spec["stars"]
    if not (1 <= three <= two <= spec["shots"]):
        errs.append(f"bad star thresholds {three}/{two} for {spec['shots']} shots")
    for shot, variant in ball_sequence(spec).items():
        if variant not in BALL_VARIANTS:
            errs.append(f"balls: unknown ball '{variant}' for shot {shot}")
        if not (1 <= int(shot) <= spec["shots"]):
            errs.append(f"balls: shot {shot} is outside 1..{spec['shots']}")
    if spec.get("objects") is not None and spec["objects"] != len(placed):
        errs.append(f"expected {spec['objects']} objects, recipe has {len(placed)}")
    for it in placed:
        for w in it.warnings:
            errs.append(f"{it.item_id} {it.product_id} (layer {it.layer}): {w}")
    return errs


def _line_errors(spec: dict, placed: list) -> list:
    """lower_height (recipe token `lower(n, y)`): the same rope checks as LevelLoader."""
    goal = spec["goal"]
    if goal["type"] != "lower_height":
        return ["goal.line_y is only used by lower_height"] if "line_y" in goal else []
    y = goal.get("line_y")
    if not isinstance(y, (int, float)):
        return ["goal.line_y (a number) is required for lower_height"]
    top = max([PLATFORM_TOP_Y] + [p.top for p in placed])
    if not PLATFORM_TOP_Y + 0.05 < y < top:
        return [f"goal.line_y {y:.3f} must be above the table top + 0.05 ({PLATFORM_TOP_Y + 0.05:.3f}) "
                f"and below the top of the layout ({top:.3f})"]
    low = [p.item_id for p in placed if p.counts and not p.protected and p.top <= y]
    return [f"lower_height: counting item(s) {', '.join(low)} already start below goal.line_y {y:.3f}"] if low else []


# --------------------------------------------------------------------- preview ----

def preview(spec: dict, placed: list, products: dict, out_dir: str) -> str:
    from PIL import Image, ImageDraw
    scale = 220
    W, H = int(3.0 * scale), int(4.4 * scale)
    img = Image.new("RGB", (W * 2, H), (200, 230, 245))
    d = ImageDraw.Draw(img)

    def fx(x):
        return W / 2 + x * scale

    def fy(y):
        return H - 20 - y * scale

    # front view (looking down -Z): draw far (small z) first
    d.rectangle([fx(-PLATFORM_RADIUS), fy(PLATFORM_TOP_Y), fx(PLATFORM_RADIUS), fy(PLATFORM_TOP_Y - 0.16)], fill=(243, 213, 161), outline=(120, 90, 60))
    d.rectangle([fx(-0.3), fy(PLATFORM_TOP_Y - 0.16), fx(0.3), fy(0)], fill=(231, 106, 81))
    for it in sorted(placed, key=lambda p: p.z):
        tint = products[it.product_id].get("tint", "#cccccc")
        col = tuple(int(tint[i:i + 2], 16) for i in (1, 3, 5))
        box = [fx(it.x - it.half[0]), fy(it.top), fx(it.x + it.half[0]), fy(it.bottom)]
        outline = (200, 30, 30) if it.warnings else (30, 40, 60)
        d.rectangle(box, fill=col, outline=outline, width=3 if it.warnings else 1)
        d.text((box[0] + 3, box[1] + 2), it.item_id[1:], fill=(255, 255, 255))
    if spec["goal"]["type"] == "lower_height":    # the rope of a lower_height goal
        ly = fy(spec["goal"]["line_y"])
        d.line([fx(-PLATFORM_RADIUS - 0.04), ly, fx(PLATFORM_RADIUS + 0.04), ly], fill=(122, 69, 38), width=3)
    d.text((10, 10), f"L{spec['id']:02d} {spec['title']}  n={len(placed)}  top={max(p.top for p in placed):.2f}", fill=(20, 30, 50))
    # top view
    ox = W + W / 2
    oz = H / 2
    r = PLATFORM_RADIUS * scale
    d.ellipse([ox - r, oz - r, ox + r, oz + r], fill=(243, 213, 161), outline=(120, 90, 60))
    for it in sorted(placed, key=lambda p: p.y):
        tint = products[it.product_id].get("tint", "#cccccc")
        col = tuple(int(tint[i:i + 2], 16) for i in (1, 3, 5))
        box = [ox + (it.x - it.half[0]) * scale, oz + (it.z - it.half[2]) * scale, ox + (it.x + it.half[0]) * scale, oz + (it.z + it.half[2]) * scale]
        if it.is_round:
            d.ellipse(box, fill=col, outline=(30, 40, 60))
        else:
            d.rectangle(box, fill=col, outline=(30, 40, 60))
    d.text((W + 10, 10), "top view (camera at bottom)", fill=(20, 30, 50))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"level_{spec['id']:02d}.png")
    img.save(path)
    return path


# ------------------------------------------------------------------------ main ----

def main(argv: list) -> int:
    global LEVEL_DIR
    sys.path.insert(0, os.path.dirname(__file__))
    # scratch / lab use:  --recipes <file.py>  (a module with the same `LEVELS` list)
    #                     --out <dir>          (write level JSON there; level_plan.json is not touched)
    argv = list(argv)
    lab = False
    recipes_path = None
    while "--recipes" in argv or "--out" in argv:
        for flag in ("--recipes", "--out"):
            if flag in argv:
                i = argv.index(flag)
                if flag == "--recipes":
                    recipes_path = argv[i + 1]
                else:
                    LEVEL_DIR = argv[i + 1]
                lab = True
                del argv[i:i + 2]
    if recipes_path:
        import importlib.util
        spec_ = importlib.util.spec_from_file_location("lab_recipes", recipes_path)
        level_recipes = importlib.util.module_from_spec(spec_)
        spec_.loader.exec_module(level_recipes)
    else:
        import level_recipes  # noqa: E402
    products = load_products()
    mode = argv[1] if len(argv) > 1 else "build"
    wanted = {int(a) for a in argv[2:]} if len(argv) > 2 else None
    specs = [s for s in level_recipes.LEVELS if wanted is None or s["id"] in wanted]
    ok = True
    plan = []
    os.makedirs(LEVEL_DIR, exist_ok=True)
    # campaign recipes (the repo's level_recipes.py) use ids below LAB_ID_MIN; scratch recipes use ids from it
    for s in specs:
        if (s["id"] >= LAB_ID_MIN) != lab:
            print(f"     ! level {s['id']}: " + (f"lab / scratch levels need an id >= {LAB_ID_MIN}" if lab
                                               else f"ids >= {LAB_ID_MIN} are reserved for lab levels (--recipes / --out)"))
            return 1
    for spec in level_recipes.LEVELS:
        placed = build_layout(spec["layers"], products)
        errs = validate_spec(spec, placed, products)
        top = max(p.top for p in placed)
        selected = wanted is None or spec["id"] in wanted
        if selected:
            status = "ok" if not errs else "WARN"
            print(f"L{spec['id']:02d} {spec['world']:9s} {spec['title']:22s} objects={len(placed):2d} counting={counting_items(spec, placed, products):2d} "
                  f"goal={spec['goal']['type']}:{resolve_required(spec, placed, products):2d} shots={spec['shots']:2d} stars={spec['stars']} top={top:.2f} {status}")
            for e in errs:
                ok = False
                print("     ! " + e)
            if mode == "build":
                with open(os.path.join(LEVEL_DIR, level_file_name(spec["id"])), "w") as f:
                    json.dump(to_level_json(spec, placed, products), f, indent=1)
                    f.write("\n")
            elif mode == "preview":
                print("     " + preview(spec, placed, products, "/tmp/ss_layout"))
        plan.append({
            "id": spec["id"], "world": spec["world"], "title": spec["title"], "objects": len(placed),
            "goal": dict(spec["goal"], required=resolve_required(spec, placed, products)), "base_shots": spec["shots"],
            "three_star_max_shots": spec["stars"][0], "two_star_max_shots": spec["stars"][1],
            "design": spec.get("design", ""), "file": "res://data/levels/" + level_file_name(spec["id"]),
            **({"ball_sequence": ball_sequence(spec)} if ball_sequence(spec) else {}),
            **({"turn_step_degrees": spec["turn_step_degrees"]} if "turn_step_degrees" in spec else {}),
        })
    if mode == "build" and wanted is None and not lab:
        worlds = []
        for s in plan:
            if s["world"] not in worlds:
                worlds.append(s["world"])
        with open(PLAN_PATH, "w") as f:
            json.dump({"schema_version": 2, "worlds": worlds, "level_count": len(plan), "levels": plan}, f, indent=1)
            f.write("\n")
        # slim index for the game (LevelLoader), the map and the test / tool default ranges
        plan.sort(key=lambda s: s["id"])
        with open(os.path.join(LEVEL_DIR, INDEX_NAME), "w") as f:
            f.write('{"schema_version": 1, "lab_id_min": %d, "level_count": %d, "levels": [\n' % (LAB_ID_MIN, len(plan)))
            f.write(",\n".join(' {"id": %d, "file": "%s", "world": "%s"}' % (s["id"], level_file_name(s["id"]), s["world"]) for s in plan))
            f.write("\n]}\n")
        # campaign files that no recipe produces any more would be shipped and indexed by nobody
        known = {level_file_name(s["id"]) for s in plan} | {INDEX_NAME}
        for name in sorted(os.listdir(LEVEL_DIR)):
            if name.endswith(".json") and name not in known:
                print(f"     ! {name} is in data/levels but not in the recipes (delete it or add a recipe)")
        print(f"wrote {len(plan)} levels + level_plan.json + levels/{INDEX_NAME}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
