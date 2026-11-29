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


# ================================================================ HARBOR 21-40 ====
# "Harbor Festival" (concept 02): heavier crates, split / two-segment towers, rolling tins.
# Harbour goods: peanut_tin, orange_jar, cardboard_box_large, shipping_box, wood_crate(_small/_long),
# cookie_box, mixed with the classics. Same-height groups used for the tiers (a deck needs level supports):
#   0.34 jam_* / peanut_tin lying   0.36 peanut_tin / wood_crate_small   0.42 wood_crate / shipping_box
#   0.469 soda_*   0.50 orange_jar / cookie_box / cardboard_box_large   0.62 cola_glass = crate + cookie_pack
# `required`, shot limits and thresholds come from removal_profile.gd + slow_solvability.gd (see
# docs/agents/gameplay.md); the 3-star threshold is always solver shots + 1.
TINS_4 = "peanut_tin@-0.54 peanut_tin@-0.18 peanut_tin@0.18 peanut_tin@0.54"
ROLLERS_4 = "peanut_tin:sx@-0.54 peanut_tin:sx@-0.18 peanut_tin:sx@0.18 peanut_tin:sx@0.54"
ROLLERS_3 = "peanut_tin:sx@-0.45 peanut_tin:sx@0 peanut_tin:sx@0.45"
BLUE_5 = "soda_blue@-0.6 soda_blue@-0.3 soda_blue@0 soda_blue@0.3 soda_blue@0.6"
JARS_BOX = "orange_jar@-0.55 cardboard_box_large@0 orange_jar@0.55"
JARS_COOKIE = "orange_jar@-0.39 cookie_box@0 orange_jar@0.39"          # fits a wood_crate_long deck
# Wide rack: three crate legs turned 90 degrees (0.40 wide) leave two 0.44 m niches at x = +-0.42; two long
# crates side by side close them from above. Niche goods are sheltered: each needs a shot into its niche.
LEGS3 = "wood_crate@-0.84/90 wood_crate@0/90 wood_crate@0.84/90"
LEGS3_BOX = "shipping_box@-0.84/90 shipping_box@0/90 shipping_box@0.84/90"
LINTELS = "wood_crate_long@-0.52 wood_crate_long@0.52"
ROLLERS_6 = ("peanut_tin:sx@-0.9 peanut_tin:sx@-0.54 peanut_tin:sx@-0.18 "
             "peanut_tin:sx@0.18 peanut_tin:sx@0.54 peanut_tin:sx@0.9")
# Cage row for a LINTELS deck: three small crates leave two 0.36 m cages at x = +-0.36 (tins fit exactly,
# jam jars are 2 cm lower); two more long crates close them.
SMALL3 = "wood_crate_small@-0.72 wood_crate_small@0 wood_crate_small@0.72"
WIDE_JARS_BOXES = "orange_jar@-0.9 cardboard_box_large@-0.37 cardboard_box_large@0.37 orange_jar@0.9"

level(21, "harbor", "Harbor Welcome", count(23), 13, (6, 9), [
    "cardboard_box_large@-0.55 cardboard_box_large@0.55 peanut_tin@0 "
    "orange_jar@-0.62,0.6 peanut_tin@0,0.78 orange_jar@0.62,0.6",
    "wood_crate_long peanut_tin@-0.74 peanut_tin@0.74",
    JARS_COOKIE,
    "wood_crate_long",
    "soda_blue@-0.35 soda_lime@0 soda_blue@0.35",
    "ice_beam",
    "jam_red@-0.54 peanut_tin:sx@-0.18 peanut_tin:sx@0.18 jam_red@0.54",
    "cookie_pack@-0.36 cookie_pack@0.36",
], design="harbour goods: big cardboard boxes and two heavy long crates as decks, a peanut tin stowed under the first one")

level(22, "harbor", "Peanut Rollers", count(27), 13, (6, 9), [
    "shipping_box@-0.27 shipping_box@0.27 wood_crate@-0.81 wood_crate@0.81 "
    "peanut_tin:sx@-0.48,0.68 peanut_tin@0,0.8 peanut_tin:sx@0.48,0.68",
    "wood_crate_long orange_jar@-0.81 orange_jar@0.81",
    "peanut_tin:sz@-0.34 peanut_tin:sz@0 peanut_tin:sz@0.34 cookie_pack@-0.81/90 cookie_pack@0.81/90",
    "wood_crate_long peanut_tin@-0.81 peanut_tin@0.81",
    JARS_COOKIE,
    "ice_beam",
    "cola_glass@-0.54 soda_blue@-0.18 soda_blue@0.18 cola_glass@0.54",
    "cookie_pack@0",
], design="rolling tins: a heavy long crate rides on peanut tins lying on their side, between two side stacks; loose tins in front")

level(23, "harbor", "Split Cargo", count(23), 13, (6, 9), [
    "wood_crate@-0.55 wood_crate@0.55 orange_jar@0 peanut_tin:sz@0,0.6 jam_red@0,-0.5",
    "cardboard_box_large@-0.55 cardboard_box_large@0.55",
    "peanut_tin@-0.73 peanut_tin@-0.37 peanut_tin@0.37 peanut_tin@0.73",
    "wood_crate@-0.55 wood_crate@0.55",
    "orange_jar@-0.72 orange_jar@-0.38 orange_jar@0.38 orange_jar@0.72",
    "shipping_box@-0.55 shipping_box@0.55",
    "soda_blue@-0.71 soda_blue@-0.39 soda_blue@0.39 soda_blue@0.71",
    "cookie_pack@-0.55 cookie_pack@0.55",
], design="split tower: two separate cargo stacks side by side with crates as decks, nothing links them; goods in the gap")

level(24, "harbor", "Tin Hunt", tagged(13, product_ids=["peanut_tin"]), 13, (6, 9), [
    LEGS3 + " peanut_tin@-0.42 peanut_tin@0.42 peanut_tin:sz@-0.62,0.6 peanut_tin@0,0.8 peanut_tin:sz@0.62,0.6",
    LINTELS,
    SMALL3 + " peanut_tin@-0.36 peanut_tin@0.36",
    LINTELS,
    "peanut_tin@-0.9 cardboard_box_large@-0.37 cardboard_box_large@0.37 peanut_tin@0.9",
    "ice_beam",
    TINS_4,
    "cookie_pack@-0.36 cookie_pack@0.36",
], design="tagged goal: peanut tins - sheltered in the niches of the crate rack, caged on the deck above, loose on the quay and on top")

level(25, "harbor", "Heavy Lift", count(20), 14, (7, 10), [
    "wood_crate@-0.27 wood_crate@0.27 shipping_box@-0.81 shipping_box@0.81 orange_jar@-0.3,0.66 orange_jar@0.3,0.66",
    "wood_crate_long peanut_tin@-0.81 peanut_tin@0.81",
    JARS_COOKIE + " jam_red@-0.81 jam_red@0.81",
    "wood_crate_long",
    "peanut_tin@-0.36 peanut_tin@0 peanut_tin@0.36",
    "wood_crate_long",
    "soda_blue@-0.35 cola_glass@0 soda_blue@0.35",
], design="heavy decks: three long wooden crates as storeys - they do not slide like ice, the goods have to be picked off")

level(26, "harbor", "Marmalade Run", tagged(14, product_ids=["orange_jar", "jam_red"]), 13, (6, 9), [
    "wood_crate@-0.62 wood_crate@0.62 jam_red@-0.18 jam_red@0.18 jam_red@-0.36,0.64 orange_jar@0,0.78 jam_red@0.36,0.64",
    "shipping_box@-0.62 shipping_box@0.62 jam_red@-0.18 jam_red@0.18",
    "wood_crate_long",
    "jam_red@-0.36 jam_red@0 jam_red@0.36",
    "wood_crate_long",
    JARS_COOKIE,
    "ice_beam",
    "jam_red@-0.5 peanut_tin:sx@0 jam_red@0.5",
    "cookie_pack@-0.27 cookie_pack@0.27",
], design="tagged goal: orange and strawberry jars - stacked under the gateway, between two heavy crates, on top and in front")

level(27, "harbor", "Cold Storage", ice(12), 12, (5, 8), [
    LEGS3 + " ice_cube@-0.42 ice_cube@0.42 ice_cube@-0.62,0.6 ice_cube@0,0.8 ice_cube@0.62,0.6",
    "wood_crate_long@-0.52= wood_crate_long@0.52=",
    "ice_cube@-0.84 ice_cube@-0.28 ice_cube@0.28 ice_cube@0.84",
    LINTELS,
    WIDE_JARS_BOXES,
    "ice_slab@-0.4 ice_slab@0.4",
    "soda_blue@-0.6 soda_blue@-0.2 soda_blue@0.2 soda_blue@0.6",
    "ice_beam",
], design="ice goal: ice cubes sheltered in the niches of a crate rack, four more carrying the next heavy deck, ice decks above")

level(28, "harbor", "The Gate", count(24), 14, (7, 10), [
    "wood_crate@-0.6 wood_crate@0.6 orange_jar@0 orange_jar@-0.45,0.64 orange_jar@0.45,0.64",
    "shipping_box@-0.6 shipping_box@0.6 cookie_pack@0",
    "wood_crate@-0.6 wood_crate@0.6 peanut_tin@0",
    "wood_crate_long",
    "peanut_tin@-0.36 peanut_tin@0 peanut_tin@0.36",
    "ice_beam",
    BLUE_5,
    "ice_beam",
    "jam_red@-0.36 jam_red@0 jam_red@0.36",
], design="gateway: two crate legs and a heavy lintel with a tower on top; a little stack hides inside the gate")

level(29, "harbor", "Dockside Mix", percent(95), 14, (7, 10), [
    "cardboard_box_large@-0.45 wood_crate@0.3 wood_crate@0.82 peanut_tin:sz@-0.3,0.7 peanut_tin:sz@0.4,0.7 "
    "orange_jar@-0.45,-0.62 jam_red@0.5,-0.55",
    "wood_crate@-0.45 shipping_box@0.3 shipping_box@0.82",
    "peanut_tin@-0.62 peanut_tin@-0.28 orange_jar@0.3 orange_jar@0.82",
    "wood_crate@-0.45 cookie_pack@0.56",
    "orange_jar@-0.62 orange_jar@-0.28 peanut_tin@0.56",
    "shipping_box@-0.45",
    "soda_blue@-0.61 soda_blue@-0.29",
    "cookie_pack@-0.45",
], design="percent goal (95 %): a tall slim stack with crate decks next to a low crate pile, like a lighthouse on the quay")

level(30, "harbor", "Harbor Master", count(28), 16, (8, 12), [
    LEGS3 + " orange_jar@-0.42 orange_jar@0.42 peanut_tin:sz@-0.62,0.6 jam_red@0,0.8 peanut_tin:sz@0.62,0.6",
    LEGS3 + " cookie_pack@-0.42/90 cookie_pack@0.42/90",
    LINTELS,
    "peanut_tin@-0.85 peanut_tin@-0.51 peanut_tin@-0.17 peanut_tin@0.17 peanut_tin@0.51 peanut_tin@0.85",
    LINTELS,
    WIDE_JARS_BOXES,
    "ice_beam",
    "jam_red@-0.54 jam_red@-0.18 jam_red@0.18 jam_red@0.54",
    "cookie_pack@-0.36 cookie_pack@0.36",
], design="milestone: a two-storey crate rack with goods stowed in its niches, two heavy decks and a tower on top")

level(31, "harbor", "Cookie Stowaways", tagged(14, tags=["cookies"]), 13, (6, 9), [
    LEGS3 + " cookie_box@-0.42,0.13 cookie_box@-0.42,-0.13 cookie_box@0.42,0.13 cookie_box@0.42,-0.13 "
    "cookie_pack@-0.3,0.72 cookie_pack@0.3,0.72",
    LEGS3_BOX + " cookie_pack@-0.42/90 cookie_pack@0.42/90",
    LINTELS,
    "cookie_box@-0.75 orange_jar@-0.3 orange_jar@0.3 cookie_box@0.75",
    "wood_crate_long",
    "cookie_pack@-0.27 cookie_pack@0.27",
    "cookie_box@-0.27 cookie_box@0.27",
    "cookie_pack@0",
], design="tagged goal: every pack and box of cookies - most of them stowed two-deep in the niches of a tall crate rack")

level(32, "harbor", "Tin Parade", tagged(19, tags=["metal"]), 13, (6, 9), [
    LEGS3 + " peanut_tin:sx@-0.42 peanut_tin:sx@0.42 peanut_tin:sz@-0.62,0.6 peanut_tin@0,0.8 peanut_tin:sz@0.62,0.6",
    LINTELS,
    SMALL3 + " soda_blue:sz@-0.36 soda_blue:sz@0.36",
    "wood_crate_long@-0.52= wood_crate_long@0.52=",
    "soda_blue@-0.85 soda_blue@-0.51 soda_blue@-0.17 soda_blue@0.17 soda_blue@0.51 soda_blue@0.85",
    "ice_beam",
    ROLLERS_3,
    "ice_beam",
    "peanut_tin@-0.36 peanut_tin@0 peanut_tin@0.36",
], design="tagged goal: everything made of metal - tins lying in the rack niches, cans caged between small crates, a row of cans and tins rolling under the ice")

level(33, "harbor", "Carnival Pyramid", tagged(25, product_ids=["peanut_tin", "orange_jar"]), 13, (6, 9), [
    LEGS3 + " peanut_tin@-0.42 peanut_tin@0.42 peanut_tin:sz@-0.6,0.62 peanut_tin:sz@0,0.7 peanut_tin:sz@0.6,0.62",
    LINTELS,
    "peanut_tin@-0.85 peanut_tin@-0.51 peanut_tin@-0.17 peanut_tin@0.17 peanut_tin@0.51 peanut_tin@0.85",
    "orange_jar@-0.68 orange_jar@-0.34 orange_jar@0 orange_jar@0.34 orange_jar@0.68",
    "peanut_tin@-0.51 peanut_tin@-0.17 peanut_tin@0.17 peanut_tin@0.51",
    "orange_jar@-0.34 orange_jar@0 orange_jar@0.34",
    "peanut_tin@-0.17 peanut_tin@0.17",
    "cookie_pack@0",
], design="tagged goal: the fairground classic - a pyramid of tins and jars on a wooden counter, more tins under and around it")

level(34, "harbor", "Ice Dock", ice(12), 13, (6, 9), [
    LEGS3 + " ice_cube@-0.42 ice_cube@0.42 ice_cube@-0.62,0.6 ice_cube@0,0.8 ice_cube@0.62,0.6",
    "wood_crate_long@-0.52= wood_crate_long@0.52=",
    LEGS3 + " ice_cube@-0.42 ice_cube@0.42",
    "wood_crate_long@-0.52= wood_crate_long@0.52=",
    WIDE_JARS_BOXES,
    "ice_slab@-0.4 ice_slab@0.4",
    "ice_cube@-0.5 ice_cube@0 ice_cube@0.5",
    "ice_beam",
], design="ice goal: a two-level rack with an ice cube in every niche, loose ice on the quay and an ice deck on top")

level(35, "harbor", "Glass Cargo", tagged(13, tags=["glass"]), 14, (7, 10), [
    LEGS3 + " cola_glass@-0.42 cola_glass@0.42 jam_red@-0.62,0.6 orange_jar@0,0.8 jam_red@0.62,0.6",
    LEGS3,
    LINTELS,
    SMALL3 + " jam_red@-0.365 jam_blue@0.365",
    "wood_crate_long@-0.52= wood_crate_long@0.52=",
    WIDE_JARS_BOXES,
    "ice_beam",
    "jam_red@-0.54 jam_orange@-0.18 jam_orange@0.18 jam_red@0.54",
], design="tagged goal: fragile glass - bottles stowed in the tall rack niches, jam caged between small crates, jars on the decks and the quay")

level(36, "harbor", "Deep Hold", count(27), 14, (7, 10), [
    PLINTH_2X2 + " orange_jar@-0.8 orange_jar@0.8 peanut_tin:sz@-0.55,0.62 jam_red@0,0.76 peanut_tin:sz@0.55,0.62",
    "wood_crate_long@0,0.21 wood_crate_long@0,-0.21 jam_red@-0.8 jam_red@0.8",
    "peanut_tin@-0.36,0.2 peanut_tin@0,0.2 peanut_tin@0.36,0.2 wood_crate_small@-0.27,-0.2 wood_crate_small@0.27,-0.2",
    "wood_crate_long@0,0.21 wood_crate_long@0,-0.21",
    "soda_blue@-0.35,0.16 soda_lime@0,0.16 soda_blue@0.35,0.16 soda_lime@-0.35,-0.16 soda_blue@0,-0.16 soda_lime@0.35,-0.16",
    "ice_slab@0",
    "orange_jar@-0.2,0.17 orange_jar@0.2,0.17 orange_jar@-0.2,-0.17 orange_jar@0.2,-0.17",
    "cookie_pack@0,0.17 cookie_pack@0,-0.17",
], design="two-deep hold: crate plinth, two double decks of long crates and two-deep tiers of tins, cans and jars")

level(37, "harbor", "Twin Cranes", percent(90), 16, (8, 12), [
    LEGS3 + " peanut_tin@-0.42 peanut_tin@0.42 orange_jar@-0.4,0.7 orange_jar@0.4,0.7",
    LINTELS,
    "cardboard_box_large@-0.52 cardboard_box_large@0.52",
    LINTELS,
    "peanut_tin@-0.86 peanut_tin@-0.52 peanut_tin@-0.18 peanut_tin@0.18 peanut_tin@0.52 peanut_tin@0.86",
    "ice_slab@-0.52 ice_slab@0.52",
    "orange_jar@-0.74 orange_jar@-0.3 orange_jar@0.3 orange_jar@0.74",
    "ice_beam",
    "cookie_pack@-0.4 cookie_pack@0.4",
], design="percent goal (90 %): twin towers on a shared crate rack, each with its own heavy deck, bridged by ice at the top")

level(38, "harbor", "Three Masts", count(27), 17, (9, 13), [
    "wood_crate@-0.72 wood_crate@0 wood_crate@0.72 orange_jar@-0.36,0.66 orange_jar@0.36,0.66 "
    "peanut_tin:sz@-0.36,-0.6 peanut_tin:sz@0.36,-0.6",
    "shipping_box@-0.72 shipping_box@0 shipping_box@0.72",
    "peanut_tin@-0.72 peanut_tin@0 peanut_tin@0.72",
    "cookie_pack@-0.72 cookie_pack@0 cookie_pack@0.72",
    "orange_jar@-0.72 orange_jar@0 orange_jar@0.72",
    "cookie_pack@-0.72 cookie_pack@0 cookie_pack@0.72",
    "soda_blue@-0.72 soda_blue@0 soda_blue@0.72",
    "jam_red@-0.72 jam_red@0 jam_red@0.72",
], design="three separate masts of cargo, eight storeys each and nothing between them")

level(39, "harbor", "High Tide", percent(95), 17, (9, 13), [
    LEGS3 + " jam_red@-0.42 jam_red@0.42 orange_jar@-0.4,0.7 peanut_tin:sz@0,0.76 orange_jar@0.4,0.7",
    LINTELS,
    ROLLERS_6,
    LINTELS,
    WIDE_JARS_BOXES,
    "ice_beam",
    BLUE_5,
    "ice_beam",
    "cookie_pack@-0.4 cookie_pack@0.4",
], design="percent goal (95 %): the tallest stack on the quay - two heavy crates riding on six rolling tins above a crate rack")

level(40, "harbor", "Harbor Finale", count(34), 18, (10, 14), [
    LEGS3 + " orange_jar@-0.42 orange_jar@0.42 peanut_tin:sz@-0.4,0.72 jam_red@0,0.76 peanut_tin:sz@0.4,0.72 "
    "jam_red@-0.42,-0.62 jam_red@0.42,-0.62",
    "wood_crate@-0.84/90 shipping_box@0/90 wood_crate@0.84/90 cookie_pack@-0.42/90 cookie_pack@0.42/90",
    LINTELS,
    ROLLERS_6,
    LINTELS,
    "soda_blue@-0.85 soda_lime@-0.51 soda_blue@-0.17 soda_blue@0.17 soda_lime@0.51 soda_blue@0.85",
    "ice_slab@-0.52 ice_slab@0.52",
    "orange_jar@-0.74 cookie_box@-0.34 cookie_box@0.34 orange_jar@0.74",
], design="world finale: a two-storey crate rack with stowed goods, heavy decks on rolling tins and a split ice deck on top")
