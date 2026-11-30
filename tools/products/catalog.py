"""Snack Smash product catalogue - single source of truth for ids, dimensions and physics.

`python3 tools/products/catalog.py` rewrites data/products.json (schema v2, see CONTRACTS.md section 3).
The mesh generator (gen_products.py) imports CATALOG so art and data can never drift apart.
Units: metres / kilograms. Pivot = collider centre. Product "front" faces +Z (towards the gameplay camera).
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# material -> (friction, bounce)  -- GDD section 3 table
PHYS = {
    "cardboard": (0.55, 0.05),
    "plastic": (0.35, 0.25),
    "glass": (0.45, 0.10),
    "metal": (0.28, 0.35),
    "ice": (0.12, 0.05),
    "wood": (0.65, 0.05),
    "rubber": (0.80, 0.60),      # soft / bouncy sweets (Candy Works); every entry overrides at least one of the two
    "special": (0.50, 0.20),     # bonus items
}


def P(pid, dims, collider, material, mass, damage_mode, break_impulse, tint, tags, debris=True, **over):
    fr, bo = PHYS[material]
    d = {
        "id": pid,
        "visual_scene": f"res://scenes/products/visual/{pid}.tscn",
        "dimensions": [float(x) for x in dims],
        "collider": collider,
    }
    if collider in ("cylinder", "capsule"):
        d["collider_radius"] = round(dims[0] / 2.0, 4)
        d["collider_height"] = float(dims[1])
    d.update({
        "material": material,
        "mass": mass,
        "friction": over.get("friction", fr),
        "bounce": over.get("bounce", bo),
        "break_impulse": break_impulse,
        "damage_mode": damage_mode,
        "debris_scene": f"res://scenes/products/debris/{pid}_debris.tscn" if debris else None,
        "tint": tint,
        "tags": tags,
    })
    return d


CATALOG = [
    # ---- DevKit ids (dimensions frozen) -------------------------------------------------------------
    P("cola_glass", (0.29, 0.62, 0.29), "cylinder", "glass", 0.65, "shatter", 3.0, "#7a2a12",
      ["red", "brown", "bottle", "glass", "drink", "fragile", "boardwalk", "harbor", "alpine"], bounce=0.12),
    P("orange_bottle", (0.29, 0.62, 0.29), "cylinder", "plastic", 0.35, "dent", 2.0, "#f58a1f",
      ["orange", "bottle", "plastic", "drink", "boardwalk"]),
    P("soda_blue", (0.30, 0.469, 0.30), "cylinder", "metal", 0.60, "dent", 2.2, "#1f5fd0",
      ["blue", "can", "metal", "drink", "boardwalk", "harbor", "alpine"], debris=False),
    P("soda_lime", (0.30, 0.469, 0.30), "cylinder", "metal", 0.60, "dent", 2.2, "#58b83a",
      ["green", "can", "metal", "drink", "boardwalk"], debris=False),
    P("jam_red", (0.35, 0.34, 0.35), "cylinder", "glass", 0.70, "shatter", 3.5, "#c81e2e",
      ["red", "jar", "glass", "jam", "fragile", "boardwalk", "harbor", "alpine"]),
    P("jam_orange", (0.35, 0.34, 0.35), "cylinder", "glass", 0.70, "shatter", 3.5, "#f08a1c",
      ["orange", "jar", "glass", "jam", "fragile", "boardwalk", "alpine"]),
    P("chips_tube", (0.30, 0.54, 0.30), "cylinder", "cardboard", 0.32, "dent", 1.6, "#f07d1a",
      ["orange", "tube", "cardboard", "snack", "boardwalk"], friction=0.48, bounce=0.16),
    P("cookie_pack", (0.52, 0.20, 0.34), "box", "cardboard", 0.25, "dent", 1.4, "#2350c8",
      ["blue", "pack", "snack", "cookies", "boardwalk", "harbor"]),
    P("cereal_box", (0.50, 0.55, 0.32), "box", "cardboard", 0.25, "dent", 1.6, "#f7b52c",
      ["yellow", "box", "cardboard", "snack", "boardwalk"]),
    P("milk_carton", (0.32, 0.55, 0.32), "box", "cardboard", 0.25, "dent", 1.6, "#f4f6fa",
      ["white", "blue", "carton", "cardboard", "drink", "boardwalk", "alpine"]),
    P("cracker_box", (0.52, 0.42, 0.40), "box", "cardboard", 0.25, "dent", 1.6, "#3fa45a",
      ["green", "box", "cardboard", "snack", "boardwalk"]),
    P("shipping_box", (0.52, 0.42, 0.40), "box", "cardboard", 0.25, "dent", 1.8, "#c8935a",
      ["brown", "box", "cardboard", "shipping", "harbor"]),
    P("ice_beam", (1.44, 0.20, 0.40), "box", "ice", 1.20, "crumble", 4.5, "#3fb2ee",
      ["blue", "ice", "beam", "structural", "boardwalk", "harbor", "alpine"]),
    P("wood_crate", (0.52, 0.42, 0.40), "box", "wood", 2.20, "crumble", 5.0, "#c98a4b",
      ["brown", "crate", "wood", "heavy", "structural", "harbor", "alpine"]),
    # ---- new in v2 ------------------------------------------------------------------------------------
    P("jam_blue", (0.35, 0.34, 0.35), "cylinder", "glass", 0.70, "shatter", 3.5, "#4a3fb5",
      ["blue", "purple", "jar", "glass", "jam", "fragile", "boardwalk"]),
    P("orange_jar", (0.34, 0.50, 0.34), "cylinder", "glass", 0.90, "shatter", 3.5, "#f59a1c",
      ["orange", "jar", "glass", "fragile", "harbor"]),
    P("peanut_tin", (0.34, 0.36, 0.34), "cylinder", "metal", 0.55, "dent", 2.4, "#c8202a",
      ["red", "tin", "can", "metal", "snack", "harbor"]),
    P("apple_can", (0.30, 0.469, 0.30), "cylinder", "metal", 0.60, "dent", 2.2, "#d22a2a",
      ["red", "can", "metal", "drink", "alpine"], debris=False),
    P("juice_carton", (0.28, 0.60, 0.28), "box", "cardboard", 0.30, "dent", 1.6, "#f79a1e",
      ["orange", "carton", "cardboard", "drink", "alpine"]),
    P("cookie_box", (0.42, 0.50, 0.24), "box", "cardboard", 0.25, "dent", 1.6, "#2a48c0",
      ["blue", "box", "cardboard", "snack", "cookies", "alpine"]),
    P("cardboard_box_large", (0.72, 0.50, 0.52), "box", "cardboard", 0.45, "dent", 2.0, "#cc9a62",
      ["brown", "box", "cardboard", "shipping", "harbor"]),
    P("wood_crate_small", (0.36, 0.36, 0.36), "box", "wood", 1.30, "crumble", 4.5, "#c98a4b",
      ["brown", "crate", "wood", "heavy", "structural", "harbor", "alpine"]),
    P("wood_crate_long", (1.04, 0.42, 0.40), "box", "wood", 3.60, "crumble", 6.0, "#c98a4b",
      ["brown", "crate", "wood", "heavy", "structural", "beam", "harbor", "alpine"]),
    P("ice_cube", (0.40, 0.40, 0.40), "box", "ice", 0.70, "crumble", 4.5, "#3fb2ee",
      ["blue", "ice", "cube", "structural", "boardwalk", "harbor", "alpine"]),
    P("ice_pillar", (0.30, 0.62, 0.30), "box", "ice", 0.65, "crumble", 4.5, "#3fb2ee",
      ["blue", "ice", "pillar", "structural", "boardwalk", "alpine"]),
    P("ice_slab", (0.80, 0.20, 0.60), "box", "ice", 1.00, "crumble", 4.5, "#3fb2ee",
      ["blue", "ice", "slab", "structural", "harbor", "alpine"]),
    # ---- Candy Works (levels 61-80) - builders in tools/products/candy.py ----------------------------
    P("gumball_jar", (0.36, 0.46, 0.36), "cylinder", "glass", 0.85, "shatter", 3.5, "#ff5a8a",
      ["red", "jar", "glass", "fragile", "sweet", "candy"]),
    P("lollipop_box", (0.42, 0.50, 0.24), "box", "cardboard", 0.25, "dent", 1.6, "#7a4fd8",
      ["purple", "box", "cardboard", "sweet", "candy"]),
    P("choco_stack", (0.52, 0.22, 0.34), "box", "cardboard", 0.45, "dent", 1.6, "#7a4424",
      ["brown", "red", "pack", "chocolate", "sweet", "candy"]),
    P("gummy_tub", (0.36, 0.34, 0.36), "cylinder", "plastic", 0.40, "dent", 2.0, "#58c84a",
      ["green", "tub", "plastic", "sweet", "candy"]),
    # hard-candy sticks: a structural beam that cracks, then snaps (two stages, like ice; deliberately not "ice",
    # which the break_ice goal counts by material)
    P("candy_cane_beam", (1.20, 0.18, 0.36), "box", "glass", 1.00, "crumble", 4.0, "#e8323c",
      ["red", "white", "beam", "structural", "sweet", "candy"], friction=0.50, bounce=0.05),
    P("cupcake_tray", (0.52, 0.24, 0.36), "box", "cardboard", 0.35, "dent", 1.4, "#ff8fbf",
      ["pink", "tray", "cardboard", "cake", "sweet", "candy"]),
    P("macaron_stack", (0.30, 0.50, 0.30), "cylinder", "cardboard", 0.30, "shatter", 2.2, "#ff9ec4",
      ["pink", "stack", "fragile", "sweet", "candy"]),
    P("toffee_tin", (0.44, 0.26, 0.32), "box", "metal", 0.60, "dent", 2.4, "#1f9d57",
      ["green", "tin", "metal", "sweet", "candy"]),
    # soft + grippy (variety catalogue B3): light, high friction, low bounce
    P("marshmallow_block", (0.40, 0.30, 0.40), "box", "rubber", 0.12, "dent", 1.5, "#ff8fbf",
      ["pink", "white", "soft", "grippy", "sweet", "candy"], debris=False, friction=0.90, bounce=0.15),
    # ---- mechanic products (docs/research/levels_1000.md section 2.2: B1, B2, B5) ----------------------
    P("iron_weight", (0.44, 0.36, 0.36), "box", "metal", 6.00, "none", None, "#4a5a78",
      ["grey", "weight", "metal", "heavy", "unbreakable", "structural", "candy"], debris=False,
      friction=0.60, bounce=0.02),
    P("jelly_block", (0.40, 0.32, 0.40), "box", "rubber", 0.50, "none", None, "#7ed321",
      ["green", "jelly", "bouncy", "unbreakable", "sweet", "candy"], debris=False, friction=0.60, bounce=0.55),   # Godot adds the two bounces: ball (0.25) + jelly = 0.8
    P("golden_candy", (0.48, 0.24, 0.24), "box", "special", 0.50, "none", None, "#ffcf3a",
      ["gold", "golden", "bonus", "unbreakable", "sweet", "candy"], debris=False),
    # ---- Rooftop Fair (levels 81-100) - builders in tools/products/fair.py ---------------------------
    P("popcorn_bucket", (0.36, 0.48, 0.36), "box", "cardboard", 0.20, "dent", 1.4, "#e8323c",
      ["red", "white", "bucket", "cardboard", "snack", "popcorn", "fair"]),
    P("cotton_candy_tub", (0.36, 0.52, 0.36), "cylinder", "plastic", 0.15, "dent", 1.2, "#ff8fc8",
      ["pink", "blue", "tub", "soft", "light", "sweet", "fair"], friction=0.45, bounce=0.10),
    P("candy_apple_tray", (0.52, 0.28, 0.36), "box", "cardboard", 0.55, "dent", 1.6, "#e3172c",
      ["red", "green", "tray", "cardboard", "apple", "sweet", "fair"]),
    P("soda_cup", (0.28, 0.56, 0.28), "cylinder", "plastic", 0.30, "dent", 2.0, "#14b0a6",
      ["teal", "cup", "plastic", "drink", "fair"]),
    P("pretzel_box", (0.50, 0.40, 0.30), "box", "cardboard", 0.25, "dent", 1.6, "#22386e",
      ["navy", "box", "cardboard", "snack", "pretzel", "fair"]),
    P("lemonade_jug", (0.32, 0.52, 0.32), "cylinder", "glass", 0.95, "shatter", 3.5, "#ffd23a",
      ["yellow", "jug", "glass", "drink", "fragile", "fair"]),
    P("plush_box", (0.46, 0.46, 0.40), "box", "cardboard", 0.15, "dent", 1.2, "#ff5fa2",
      ["pink", "box", "cardboard", "prize", "soft", "light", "fair"], friction=0.60),
    P("ring_toss_crate", (0.52, 0.44, 0.40), "box", "wood", 2.00, "crumble", 5.0, "#ffc021",
      ["yellow", "crate", "wood", "heavy", "structural", "prize", "fair"]),
    # ---- fair mechanic products -------------------------------------------------------------------------
    # tin-can pyramid cans: light, low bounce, slippery enough to topple and roll
    P("tin_can_red", (0.26, 0.32, 0.26), "cylinder", "metal", 0.20, "dent", 1.4, "#e8323c",
      ["red", "can", "tin", "metal", "light", "pyramid", "fair"], debris=False, friction=0.35, bounce=0.15),
    P("tin_can_teal", (0.26, 0.32, 0.26), "cylinder", "metal", 0.20, "dent", 1.4, "#12b5b0",
      ["teal", "can", "tin", "metal", "light", "pyramid", "fair"], debris=False, friction=0.35, bounce=0.15),
    # heavy and unbreakable like iron_weight, but lower, lighter (4 kg) and dead soft (no bounce, high grip)
    P("sandbag", (0.48, 0.22, 0.34), "box", "rubber", 4.00, "none", None, "#c9a26b",
      ["tan", "sandbag", "heavy", "unbreakable", "soft", "grippy", "structural", "fair"], debris=False,
      friction=0.90, bounce=0.0),
    # long colourful shelf / bridge with the footprint of ice_beam (drop-in), wood: grips, cracks, then snaps
    P("fair_plank", (1.44, 0.20, 0.40), "box", "wood", 1.40, "crumble", 4.5, "#7b3fd0",
      ["purple", "yellow", "plank", "beam", "wood", "structural", "fair"], friction=0.60),
]

BY_ID = {p["id"]: p for p in CATALOG}


def write_json() -> Path:
    out = ROOT / "data" / "products.json"
    doc = {
        "schema_version": 2,
        "units": "meters; pivot = collider centre",
        "notes": "Generated by tools/products/catalog.py - edit there. Front of every product faces +Z. "
                 "damage_mode: shatter = remove + debris, dent = show Damaged node (+ optional spill debris), "
                 "crumble = two stages: first hit shows Damaged (if any), second hit or one hit >= 1.6x removes + debris, none = unbreakable (break_impulse null).",
        "products": CATALOG,
    }
    out.write_text(json.dumps(doc, indent=2) + "\n")
    return out


if __name__ == "__main__":
    print("wrote", write_json(), len(CATALOG), "products")
