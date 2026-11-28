"""Hand-authored tower recipes for Snack Smash (see layout_tool.py for the token grammar).

Every level is written by hand, layer by layer, from the table upwards. The layout
tool only computes the exact resting heights. Shot limits / star thresholds are
validated by tests/gameplay (stability + automated 3-star search, base cannon).
"""

LEVELS = []


def level(id, world, title, goal, shots, stars, layers, design=""):
    LEVELS.append({"id": id, "world": world, "title": title, "goal": goal, "shots": shots,
                   "stars": stars, "layers": layers, "design": design})


def count(n):
    return {"type": "remove_count", "required": n}


def tagged(n, product_ids=None, tags=None):
    g = {"type": "remove_tagged", "required": n}
    if product_ids:
        g["product_ids"] = product_ids
    if tags:
        g["tags"] = tags
    return g


def ice(n):
    return {"type": "break_ice", "required": n}


# =============================================================== BOARDWALK 1-20 ====

level(1, "boardwalk", "First Stack", count(8), 6, (2, 4), [
    "cereal_box@-0.42 milk_carton@0.42",
    "ice_beam",
    "soda_blue@-0.45 soda_lime@0 soda_blue@0.45",
    "ice_beam",
    "jam_red@-0.36 jam_orange@0.36",
    "ice_beam",
    "cola_glass@-0.3 cola_glass@0.3",
], design="12 objects, easy support: three tiers on two cartons")

level(2, "boardwalk", "Double Trouble", count(11), 7, (3, 5), [
    "cracker_box@-0.48 cracker_box@0.48",
    "soda_lime@-0.48 soda_blue@0.48",
    "ice_beam",
    "jam_orange@-0.45 jam_red@0 jam_blue@0.45",
    "ice_beam",
    "cola_glass@-0.42 orange_bottle@0 cola_glass@0.42",
    "ice_beam",
    "cookie_pack",
], design="14 objects, two legs carrying a bridge")

level(3, "boardwalk", "Rolling Cans", count(12), 7, (3, 5), [
    "cookie_pack@-0.66 soda_blue:sz@-0.16 soda_lime:sz@0.16 cookie_pack@0.66",
    "ice_beam",
    "chips_tube@-0.5 soda_blue:sz@-0.16 soda_lime:sz@0.16+ chips_tube@0.5",
    "ice_beam",
    "soda_lime@-0.45 soda_blue@0 soda_lime@0.45",
    "ice_beam",
    "jam_blue@-0.3 jam_red@0.3",
], design="16 objects, cans lying on their side between chocks")
