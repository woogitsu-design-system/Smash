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
