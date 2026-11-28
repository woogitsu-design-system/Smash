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


def percent(p):
    # `required` is derived by the game (ceil of counting items * p / 100); the layout tool mirrors it
    return {"type": "remove_percent", "percent": p, "required": 0}


# ---- reusable base / tier blocks (see docs/agents/gameplay.md "Level design findings") ----
# Two-deep wooden plinths standing on the table are practically immovable for the base cannon
# (~3 shots per crate): they are the "heavy base" that survives every collapse.
PLINTH_2X2 = "wood_crate@-0.27,0.21 wood_crate@0.27,0.21 wood_crate@-0.27,-0.21 wood_crate@0.27,-0.21"
PLINTH_3X2 = ("wood_crate@-0.54,0.21 wood_crate@0,0.21 wood_crate@0.54,0.21 "
              "wood_crate@-0.54,-0.21 wood_crate@0,-0.21 wood_crate@0.54,-0.21")
COLUMNS = "wood_crate@-0.55,0.21 wood_crate@-0.55,-0.21 wood_crate@0.55,0.21 wood_crate@0.55,-0.21"
COLUMNS_NARROW = "wood_crate@-0.47,0.21 wood_crate@-0.47,-0.21 wood_crate@0.47,0.21 wood_crate@0.47,-0.21"
# Single crates on the table edge / on top of a plinth come off with about one good shot each.
FLANK_CRATES = "wood_crate@-0.81 wood_crate@0.81"
# Dense two-deep tiers (front row z = +0.15, back row z = -0.15) for an ice-slab deck.
CANS_2x4 = ("soda_blue@-0.6,0.15 soda_lime@-0.2,0.15 soda_blue@0.2,0.15 soda_lime@0.6,0.15 "
            "soda_lime@-0.6,-0.15 soda_blue@-0.2,-0.15 soda_lime@0.2,-0.15 soda_blue@0.6,-0.15")
MIX_2x4 = ("chips_tube@-0.6,0.15 jam_red@-0.2,0.18 jam_orange@0.2,0.18 chips_tube@0.6,0.15 "
           "chips_tube@-0.6,-0.15 jam_blue@-0.2,-0.18 jam_red@0.2,-0.18 chips_tube@0.6,-0.15")
SLAB_DECK = "ice_slab@-0.4 ice_slab@0.4"


# =============================================================== BOARDWALK 1-20 ====
# Object counts, shot limits and star thresholds of 1-10 follow GDD section 4. `required` was
# re-validated against the physics (tools/gameplay/removal_profile.gd + slow_solvability.gd):
# the automated solver needs (3-star threshold - 1) or exactly the threshold number of shots.

level(1, "boardwalk", "First Stack", count(9), 6, (2, 4), [
    "cracker_box@-0.54 wood_crate@0 cracker_box@0.54",
    "ice_beam",
    "soda_blue@-0.45 jam_red@0 soda_lime@0.45",
    "ice_slab@0",
    "cola_glass@-0.2 cola_glass@0.2",
    "cookie_pack@0",
    "jam_orange@0",
], design="12 objects, easy support: a squat three-box base (the wooden crate stays put), cans and bottles on ice above")

level(2, "boardwalk", "Double Trouble", count(12), 7, (3, 5), [
    "wood_crate@-0.5 wood_crate@0.5",
    "milk_carton@-0.5 cereal_box@0.5",
    "ice_beam",
    "jam_orange@-0.45 jam_red@0 jam_blue@0.45",
    "ice_beam",
    "cola_glass@-0.42 orange_bottle@0 cola_glass@0.42",
    "ice_beam",
    "cookie_pack",
], design="14 objects, two legs (crate + carton) carrying three bridged tiers")

level(3, "boardwalk", "Rolling Cans", count(12), 7, (3, 5), [
    "wood_crate@-0.56 cracker_box@0 wood_crate@0.56",
    "cracker_box@-0.56 wood_crate@0 cracker_box@0.56",
    "ice_beam",
    "soda_blue:sx@-0.25 soda_lime:sx@0.25",
    "ice_beam",
    "soda_lime:sx@-0.25 soda_blue:sx@0.25",
    "ice_beam",
    "jam_blue@-0.4 chips_tube@0 jam_red@0.4",
], design="16 objects, ice beams riding on cans that lie on their side (rollers) above a chequered box base")

level(4, "boardwalk", "Heavy Heart", count(15), 8, (4, 6), [
    "cracker_box@-0.56 wood_crate@0 cracker_box@0.56",
    "soda_blue@-0.56 wood_crate@0 soda_lime@0.56",
    "ice_beam",
    "ice_cube@-0.5 wood_crate_small@0 ice_cube@0.5",
    "ice_beam",
    "cola_glass@-0.45 chips_tube@0 cola_glass@0.45",
    "ice_beam",
    "cookie_pack@-0.3 jam_blue@0.3",
    "jam_red@-0.3",
], design="18 objects, heavy centre: a column of wooden crates runs up the middle, light stacks on both sides")

level(5, "boardwalk", "Cardboard Bridge", count(16), 8, (4, 6), [
    "wood_crate@-0.45,0.21 wood_crate@-0.45,-0.21 wood_crate@0.45,0.21 wood_crate@0.45,-0.21",
    "cookie_pack@0,0.21 cookie_pack@0,-0.21",
    "jam_red@0,0.21 jam_blue@0,-0.21",
    "chips_tube@-0.52,0.21 chips_tube@-0.52,-0.21 chips_tube@0.52,0.21 chips_tube@0.52,-0.21",
    SLAB_DECK,
    "cereal_box@-0.45 jam_orange@0 milk_carton@0.45",
    "ice_beam",
    "cola_glass@-0.3 cola_glass@0.3",
], design="20 objects, cardboard bridge: cookie packs span two crate pillars and carry jars; everything but the four crates must go")

level(6, "boardwalk", "Thin Ice", count(16), 9, (4, 6), [
    "cracker_box@-0.56 wood_crate@0 cracker_box@0.56",
    "wood_crate@-0.56 cracker_box@0 wood_crate@0.56",
    "ice_beam",
    "ice_pillar@-0.57~ cola_glass@-0.2 orange_bottle@0.2 ice_pillar@0.57~",
    "ice_beam",
    "milk_carton@-0.45 cereal_box@0 milk_carton@0.45",
    "ice_beam",
    "jam_blue@-0.36 jam_red@0 jam_orange@0.36",
    "cookie_pack@0",
], design="20 objects, fragile ice support: the upper storeys stand on two cracked ice pillars")

level(7, "boardwalk", "Tipping Point", count(18), 9, (5, 7), [
    PLINTH_2X2 + " " + FLANK_CRATES,
    "jam_orange@-0.5 ice_cube@0 jam_blue@0.5",
    "ice_beam",
    "soda_lime@-0.6 soda_blue@-0.3 soda_lime@0 soda_blue@0.3 soda_lime@0.6",
    "ice_beam",
    "chips_tube@-0.55 cookie_pack@0 chips_tube@0.55",
    "jam_red@0",
    "ice_beam",
    "cola_glass@-0.45 cola_glass@0.45",
], design="23 objects, weight shift: the whole tower balances on a single ice cube on a wooden plinth; loose crates on both sides")

level(8, "boardwalk", "Linked Up", count(20), 10, (5, 8), [
    COLUMNS + " wood_crate_small@0",
    "wood_crate@-0.55 jam_red@0 wood_crate@0.55",
    "ice_slab@-0.5 ice_slab@0.5",
    "soda_blue@-0.67 jam_red@-0.33 jam_orange@0.33 soda_lime@0.67",
    "ice_beam",
    "chips_tube@-0.55 cookie_pack@0 chips_tube@0.55",
    "jam_blue@0",
    "ice_beam",
    "cola_glass@-0.6 orange_bottle@-0.25 orange_bottle@0.25 cola_glass@0.6",
], design="24 objects, two linked segments: twin crate towers joined by ice beams at two heights")

level(9, "boardwalk", "Red Jar Hunt", tagged(5, product_ids=["jam_red"]), 10, (5, 8), [
    "wood_crate_small@-0.71,0.19 wood_crate_small@-0.71,-0.19 wood_crate_small@0,0.19 wood_crate_small@0,-0.19 "
    "wood_crate_small@0.71,0.19 wood_crate_small@0.71,-0.19 "
    "jam_red@-0.355,0.19 jam_red@0.355,0.19 jam_red@-0.355,-0.19 jam_red@0.355,-0.19",
    "ice_beam=",
    "soda_blue@-0.6 soda_lime@-0.3 soda_blue@0 soda_lime@0.3 soda_blue@0.6",
    "ice_beam",
    "chips_tube@-0.55 cookie_pack@0 chips_tube@0.55",
    "jam_red@0",
    "ice_beam",
    "cola_glass@-0.45 jam_red@0 cola_glass@0.45",
], design="25 objects, tagged goal: 5 of the 6 red jam jars - two ride the tower, four hide in niches between crate columns")

level(10, "boardwalk", "The Big One", count(24), 12, (6, 9), [
    PLINTH_2X2 + " " + FLANK_CRATES,
    "cracker_box@-0.81 wood_crate@-0.27 wood_crate@0.27 cracker_box@0.81",
    "ice_beam",
    "soda_blue@-0.6 soda_lime@-0.3 soda_blue@0 soda_lime@0.3 soda_blue@0.6",
    "ice_beam",
    "chips_tube@-0.6 cookie_pack@0 chips_tube@0.6",
    "jam_red@0",
    "ice_beam",
    "jam_blue@-0.53 jam_orange@-0.18 jam_orange@0.18 jam_blue@0.53",
    "cookie_pack@-0.3 cookie_pack@0.3",
], design="28 objects, milestone: tall tower on a heavy two-storey crate base; the plinth stays, everything else must fall")

level(11, "boardwalk", "Ice Works", ice(9), 9, (4, 6), [
    PLINTH_2X2 + " ice_pillar@-0.82 ice_pillar@0.82 ice_cube@-0.32,0.7 ice_cube@0.32,0.7",
    "soda_blue@-0.36 jam_red@0 soda_lime@0.36",
    "ice_beam",
    "ice_cube@-0.5 jam_orange@0 ice_cube@0.5",
    "ice_beam",
    "chips_tube@-0.6 soda_lime@-0.3 soda_blue@0 soda_lime@0.3 chips_tube@0.6",
    "ice_beam",
    "cola_glass@-0.3 cola_glass@0.3",
    "cookie_pack@0",
], design="25 objects, new goal: clear all 9 ice blocks - five in the tower, four standing around the plinth")

level(12, "boardwalk", "Frozen Bridge", ice(18), 10, (4, 7), [
    COLUMNS_NARROW + " ice_cube@0,0.21 ice_cube@0,-0.21 ice_pillar@-0.9 ice_pillar@0.9 ice_cube@-0.34,0.72 ice_cube@0.34,0.72",
    "ice_beam@0,0.21= ice_beam@0,-0.21=",
    "ice_pillar@-0.57,0.21 cola_glass@-0.2,0.21 cola_glass@0.2,0.21 ice_pillar@0.57,0.21 "
    "ice_pillar@-0.57,-0.21 orange_bottle@-0.2,-0.21 orange_bottle@0.2,-0.21 ice_pillar@0.57,-0.21",
    SLAB_DECK,
    "soda_blue@-0.6 jam_red@-0.2 jam_orange@0.2 soda_lime@0.6",
    "ice_beam",
    "ice_cube@-0.5 jam_blue@0 ice_cube@0.5",
    "ice_beam",
    "cereal_box@0",
], design="32 objects, ice goal: an ice bridge between crate columns, ice pillars as legs, loose ice all around - clear all 18")

level(13, "boardwalk", "Triple Stack", count(21), 11, (5, 8), [
    "wood_crate@-0.72 wood_crate@0 wood_crate@0.72",
    "cereal_box@-0.72 milk_carton@0 cereal_box@0.72",
    "ice_cube@-0.72 ice_cube@0 ice_cube@0.72",
    "soda_blue@-0.72 soda_lime@0 soda_blue@0.72",
    "cookie_pack@-0.72 cookie_pack@0 cookie_pack@0.72",
    "jam_red@-0.72 jam_orange@0 jam_blue@0.72",
    "ice_beam",
    "cola_glass@-0.6 orange_bottle@-0.3 cola_glass@0 orange_bottle@0.3 cola_glass@0.6",
], design="24 objects, three separate columns tied together only by the top beam: no single shot clears them all")

level(14, "boardwalk", "Roller Deck", count(20), 11, (5, 8), [
    PLINTH_2X2 + " " + FLANK_CRATES,
    "ice_beam",
    "soda_lime:sx@-0.25 soda_blue:sx@0.25",
    "ice_beam",
    "jam_orange@-0.45 jam_red@0 jam_orange@0.45",
    "ice_beam",
    "soda_blue:sx@-0.25 soda_lime:sx@0.25",
    "ice_beam",
    "chips_tube@-0.55 cookie_pack@0 chips_tube@0.55",
    "jam_blue@0",
    "ice_beam",
    "cookie_pack@-0.3 cookie_pack@0.3",
], design="24 objects, two roller decks (lying cans) over a plinth with loose flank crates")

level(15, "boardwalk", "Crate Fortress", count(24), 12, (5, 8), [
    PLINTH_3X2,
    "wood_crate@-0.54 wood_crate@0 wood_crate@0.54",
    SLAB_DECK,
    CANS_2x4,
    "ice_beam",
    "chips_tube@-0.5 cereal_box@0 chips_tube@0.5",
    "ice_beam=",
    "jam_blue@-0.36 jam_red@0 jam_blue@0.36",
    "cookie_pack@-0.3 cookie_pack@0.3",
    "soda_lime:sx@0",
], design="30 objects, fortress: a 3x2 crate plinth, a second row of loose crates and a two-deep can deck")

level(16, "boardwalk", "Blue Hunt", tagged(10, product_ids=["soda_blue", "jam_blue"]), 12, (6, 9), [
    "jam_blue@-0.88 wood_crate@-0.44 jam_blue@0 wood_crate@0.44 jam_blue@0.88 jam_blue@0,0.72",
    "ice_beam",
    "soda_blue@-0.6 soda_lime@-0.3 soda_blue@0 soda_lime@0.3 soda_blue@0.6",
    "ice_beam",
    "cracker_box@-0.5 jam_red@0 cracker_box@0.5",
    "ice_beam",
    "soda_lime@-0.66 soda_blue@-0.33 jam_orange@0 soda_blue@0.33 soda_lime@0.66",
    "ice_beam",
    "cola_glass@-0.45 jam_blue@0 cola_glass@0.45",
    "cookie_pack@0",
], design="27 objects, tagged goal: every blue can and blueberry jar - five in the tower, four jars standing around the crates")

level(17, "boardwalk", "Balancing Act", percent(80), 12, (6, 9), [
    PLINTH_2X2 + " " + FLANK_CRATES + " wood_crate@0,0.75",
    "jam_orange@-0.5 wood_crate_small@0 jam_blue@0.5",
    "ice_beam=",
    "soda_lime@-0.6 soda_blue@-0.3 soda_lime@0 soda_blue@0.3 soda_lime@0.6",
    SLAB_DECK,
    MIX_2x4,
    "ice_beam",
    "cola_glass@-0.5 orange_bottle@-0.17 orange_bottle@0.17 cola_glass@0.5",
], design="31 objects, percent goal (80 %): a wide two-deep tower balanced on one small crate, loose crates around the plinth")

level(18, "boardwalk", "Twin Peaks", count(29), 13, (6, 9), [
    COLUMNS + " wood_crate_small@0",
    "wood_crate@-0.55 jam_red@0 wood_crate@0.55",
    "ice_slab@-0.55 ice_slab@0.55",
    "soda_blue@-0.85 soda_lime@-0.55 soda_blue@-0.25 soda_blue@0.25 soda_lime@0.55 soda_blue@0.85",
    "ice_slab@-0.55 ice_slab@0.55",
    "cereal_box@-0.72,0.16 milk_carton@-0.3,0.16 milk_carton@0.3,0.16 cereal_box@0.72,0.16 "
    "cereal_box@-0.72,-0.16 milk_carton@-0.3,-0.16 milk_carton@0.3,-0.16 cereal_box@0.72,-0.16",
    "ice_beam",
    "cola_glass@-0.6 orange_bottle@-0.3 cola_glass@0 orange_bottle@0.3 cola_glass@0.6",
    "ice_slab@0",
], design="33 objects, two wide towers on crate columns, separate up to the carton storey, joined by the top beam")

level(19, "boardwalk", "Glass House", tagged(14, tags=["glass"]), 13, (6, 9), [
    COLUMNS_NARROW + " jam_red@0,0.21 jam_blue@0,-0.21 cola_glass@-0.9 cola_glass@0.9 jam_orange@-0.32,0.72 jam_orange@0.32,0.72",
    "ice_beam@0,0.21 ice_beam@0,-0.21",
    "cola_glass@-0.6,0.21 cola_glass@-0.2,0.21 cola_glass@0.2,0.21 cola_glass@0.6,0.21 "
    "orange_bottle@-0.6,-0.21 orange_bottle@-0.2,-0.21 orange_bottle@0.2,-0.21 orange_bottle@0.6,-0.21",
    SLAB_DECK,
    "cracker_box@-0.5 jam_orange@0 cracker_box@0.5",
    "ice_beam",
    "soda_blue@-0.66 jam_red@-0.33 soda_lime@0 jam_blue@0.33 soda_blue@0.66",
    "ice_beam",
    "chips_tube@-0.5 jam_red@0 chips_tube@0.5",
], design="35 objects, tagged goal: all 14 glass bottles and jars - eight in the tower, six standing in and around the crate columns")

level(20, "boardwalk", "Boardwalk Finale", count(30), 14, (7, 10), [
    PLINTH_3X2,
    "wood_crate@-0.54 wood_crate@0 wood_crate@0.54",
    "wood_crate_small@-0.57 wood_crate_small@-0.19 wood_crate_small@0.19 wood_crate_small@0.57",
    SLAB_DECK,
    CANS_2x4,
    SLAB_DECK,
    MIX_2x4,
    "ice_beam",
    "jam_blue@-0.2 jam_red@0.2",
], design="36 objects, world finale: three storeys of crates under a two-deep tower of everything the boardwalk sells")
