"""Hand-authored tower recipes for Snack Smash (see layout_tool.py for the token grammar).

Every level is written by hand, layer by layer, from the table upwards. The layout
tool only computes the exact resting heights. Shot limits / star thresholds are
validated by tests/gameplay (stability + automated 3-star search, base cannon).
"""

LEVELS = []


def level(id, world, title, goal, shots, stars, layers, design="", balls=None, turn_step_degrees=None):
    """`balls`: special balls the level grants free for fixed shots, e.g. {3: "heavy"} (shot numbers are
    1-based) or a list ["normal", "normal", "heavy"]; written to the level file as `ball_sequence`."""
    spec = {"id": id, "world": world, "title": title, "goal": goal, "shots": shots,
            "stars": stars, "layers": layers, "design": design}
    if balls:
        spec["balls"] = balls
    if turn_step_degrees is not None:
        spec["turn_step_degrees"] = turn_step_degrees
    LEVELS.append(spec)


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


def lower(n, y):
    # lower_height: n counting items scored when they leave the table or rest with their top below the rope at y
    # (world metres; the table top is at 0.80). Supports that must not count carry the `!` flag.
    return {"type": "lower_height", "required": n, "line_y": y}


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

level(1, "boardwalk", "First Stack", count(9), 6, (3, 4), [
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

level(6, "boardwalk", "Thin Ice", count(17), 9, (4, 6), [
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

level(7, "boardwalk", "Tipping Point", count(18), 9, (6, 7), [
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

level(8, "boardwalk", "Linked Up", count(20), 10, (6, 8), [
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

level(9, "boardwalk", "Red Jar Hunt", tagged(6, product_ids=["jam_red"]), 10, (5, 8), [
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
], design="25 objects, tagged goal: all 6 red jam jars - two ride the tower, four hide in niches between crate columns")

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

level(12, "boardwalk", "Frozen Bridge", ice(18), 10, (5, 7), [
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

level(13, "boardwalk", "Triple Stack", count(22), 11, (5, 8), [
    "wood_crate@-0.72 wood_crate@0 wood_crate@0.72",
    "cereal_box@-0.72 milk_carton@0 cereal_box@0.72",
    "ice_cube@-0.72 ice_cube@0 ice_cube@0.72",
    "soda_blue@-0.72 soda_lime@0 soda_blue@0.72",
    "cookie_pack@-0.72 cookie_pack@0 cookie_pack@0.72",
    "jam_red@-0.72 jam_orange@0 jam_blue@0.72",
    "ice_beam",
    "cola_glass@-0.6 orange_bottle@-0.3 cola_glass@0 orange_bottle@0.3 cola_glass@0.6",
], design="24 objects, three separate columns tied together only by the top beam: no single shot clears them all")

level(14, "boardwalk", "Roller Deck", count(20), 11, (6, 8), [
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
# Harbour goods: peanut_tin, orange_jar, wood_crate(_small/_long), cookie_box, mixed with the classics.
# Same-height groups used for the tiers (a deck needs level supports):
#   0.34 jam_* / peanut_tin lying   0.36 peanut_tin / wood_crate_small   0.42 wood_crate / cracker_box
#   0.469 soda_*   0.50 orange_jar / cookie_box / cereal_box lying (:sx)   0.62 cola_glass = crate + cookie_pack
# `required`, shot limits and thresholds come from removal_profile.gd + slow_solvability.gd (see
# docs/agents/gameplay.md); the 3-star threshold is max(lite solver shots + 1, real-scene solver shots).
# Colour pass (2026-11-29, docs/agents/gameplay.md "Harbor colour pass"): wood and brown cardboard are at most
# ~30 % of a tower's front faces (tools/gameplay/brown_share.py). One wooden rack (LEGS3 + LINTELS) or a few
# long-crate decks per level carry the weight; everything else is colourful: cracker boxes instead of shipping
# boxes and upper crates, cookie / cereal boxes instead of big cardboard boxes, cans, jars and tins as cage
# posts, cracker-box rows, cookie-pack rows and ice slabs as upper decks.
TINS_4 = "peanut_tin@-0.54 peanut_tin@-0.18 peanut_tin@0.18 peanut_tin@0.54"
ROLLERS_4 = "peanut_tin:sx@-0.54 peanut_tin:sx@-0.18 peanut_tin:sx@0.18 peanut_tin:sx@0.54"
ROLLERS_3 = "peanut_tin:sx@-0.45 peanut_tin:sx@0 peanut_tin:sx@0.45"
BLUE_5 = "soda_blue@-0.6 soda_blue@-0.3 soda_blue@0 soda_blue@0.3 soda_blue@0.6"
JARS_COOKIE = "orange_jar@-0.39 cookie_box@0 orange_jar@0.39"          # fits a wood_crate_long deck
# Wide rack: three crate legs turned 90 degrees (0.40 wide) leave two 0.44 m niches at x = +-0.42; two long
# crates side by side close them from above. Niche goods are sheltered: each needs a shot into its niche.
LEGS3 = "wood_crate@-0.84/90 wood_crate@0/90 wood_crate@0.84/90"
# The same legs as green cracker boxes (same size, 0.25 kg instead of 2.2 kg): only as the upper storey of a
# rack - under a loaded deck they hold, but the rack is knocked apart 1-2 shots sooner than with wooden legs.
LEGS3_BOX = "cracker_box@-0.84/90 cracker_box@0/90 cracker_box@0.84/90"
LINTELS = "wood_crate_long@-0.52 wood_crate_long@0.52"
ROLLERS_6 = ("peanut_tin:sx@-0.9 peanut_tin:sx@-0.54 peanut_tin:sx@-0.18 "
             "peanut_tin:sx@0.18 peanut_tin:sx@0.54 peanut_tin:sx@0.9")
# Light colourful decks as wide as LINTELS, for a dense row below (six tins / cans, four ice cubes):
BOXES_4 = "cracker_box@-0.78 cracker_box@-0.26 cracker_box@0.26 cracker_box@0.78"
PACKS_4 = "cookie_pack@-0.78 cookie_pack@-0.26 cookie_pack@0.26 cookie_pack@0.78"
WIDE_JARS_BOXES = "orange_jar@-0.9 cereal_box:sx@-0.37 cookie_box@0.37 orange_jar@0.9"
# the same row for an ice-slab deck (slabs at +-0.45 reach only to +-0.85)
JARS_BOXES = "orange_jar@-0.68 cookie_box@-0.28 cereal_box:sx@0.22 orange_jar@0.68"

level(21, "harbor", "Harbor Welcome", count(23), 13, (6, 9), [
    "cracker_box@-0.55 cracker_box@0.55 peanut_tin@0 "
    "orange_jar@-0.62,0.6 peanut_tin@0,0.78 orange_jar@0.62,0.6",
    "wood_crate_long peanut_tin@-0.74 peanut_tin@0.74",
    JARS_COOKIE,
    "wood_crate_long",
    "soda_blue@-0.35 soda_lime@0 soda_blue@0.35",
    "ice_beam",
    "jam_red@-0.54 peanut_tin:sx@-0.18 peanut_tin:sx@0.18 jam_red@0.54",
    "cookie_pack@-0.36 cookie_pack@0.36",
], design="harbour goods: two heavy long crates as decks on cracker boxes, a peanut tin stowed under the first one")

level(22, "harbor", "Peanut Rollers", count(27), 13, (7, 9), [
    "cracker_box@-0.27 cracker_box@0.27 wood_crate@-0.81 wood_crate@0.81 "
    "peanut_tin:sx@-0.48,0.68 peanut_tin@0,0.8 peanut_tin:sx@0.48,0.68",
    "wood_crate_long orange_jar@-0.81 orange_jar@0.81",
    "peanut_tin:sz@-0.34 peanut_tin:sz@0 peanut_tin:sz@0.34 cookie_pack@-0.81/90 cookie_pack@0.81/90",
    "wood_crate_long peanut_tin@-0.81 peanut_tin@0.81",
    JARS_COOKIE,
    "ice_beam",
    "cola_glass@-0.54 soda_blue@-0.18 soda_blue@0.18 cola_glass@0.54",
    "cookie_pack@0",
], design="rolling tins: a heavy long crate rides on peanut tins lying on their side, between two side stacks; loose tins in front")

level(23, "harbor", "Split Cargo", count(25), 13, (6, 9), [
    "wood_crate@-0.55 wood_crate@0.55 orange_jar@0 peanut_tin:sz@0,0.6 jam_red@0,-0.5",
    "cereal_box:sx@-0.55 cereal_box:sx@0.55",
    "peanut_tin@-0.73 peanut_tin@-0.37 peanut_tin@0.37 peanut_tin@0.73",
    "wood_crate@-0.55 wood_crate@0.55",
    "orange_jar@-0.72 orange_jar@-0.38 orange_jar@0.38 orange_jar@0.72",
    "cracker_box@-0.55 cracker_box@0.55",
    "soda_blue@-0.71 soda_lime@-0.39 soda_lime@0.39 soda_blue@0.71",
    "cookie_pack@-0.55 cookie_pack@0.55",
], design="split tower: two separate cargo stacks side by side with crates as decks, nothing links them; goods in the gap")

level(24, "harbor", "Tin Hunt", tagged(13, product_ids=["peanut_tin"]), 13, (6, 9), [
    LEGS3 + " peanut_tin@-0.42 peanut_tin@0.42 peanut_tin:sz@-0.62,0.6 peanut_tin@0,0.8 peanut_tin:sz@0.62,0.6",
    LINTELS,
    "soda_lime@-0.66 soda_lime@0 soda_lime@0.66 peanut_tin@-0.33 peanut_tin@0.33",
    "ice_beam=",
    "peanut_tin@-0.65 cookie_box@-0.26 cereal_box:sx@0.24 peanut_tin@0.69",
    "ice_beam=",
    TINS_4,
    "cookie_pack@-0.36 cookie_pack@0.36",
], design="tagged goal: peanut tins - sheltered in the niches of the crate rack, caged between cans under an ice deck, loose on the quay and on top")

level(25, "harbor", "Heavy Lift", count(22), 14, (7, 10), [
    "wood_crate@-0.27 wood_crate@0.27 cracker_box@-0.81 cracker_box@0.81 orange_jar@-0.3,0.66 orange_jar@0.3,0.66",
    "wood_crate_long peanut_tin@-0.81 peanut_tin@0.81",
    JARS_COOKIE + " jam_red@-0.81 jam_red@0.81",
    "wood_crate_long",
    "peanut_tin@-0.36 soda_lime@0 peanut_tin@0.36",
    "ice_beam=",
    "soda_blue@-0.5 cola_glass@-0.17 cola_glass@0.17 soda_blue@0.5",
], design="heavy decks: two long wooden crates as storeys - they do not slide like ice, the goods have to be picked off; an ice deck on top")

level(26, "harbor", "Marmalade Run", tagged(14, product_ids=["orange_jar", "jam_red"]), 13, (6, 9), [
    "wood_crate@-0.62 wood_crate@0.62 jam_red@-0.18 jam_red@0.18 jam_red@-0.36,0.64 orange_jar@0,0.78 jam_red@0.36,0.64",
    "cracker_box@-0.62 cracker_box@0.62 jam_red@-0.18 jam_red@0.18",
    "wood_crate_long",
    "jam_red@-0.36 jam_red@0 jam_red@0.36",
    "wood_crate_long",
    JARS_COOKIE,
    "ice_beam",
    "jam_red@-0.5 peanut_tin:sx@0 jam_red@0.5",
    "cookie_pack@-0.27 cookie_pack@0.27",
], design="tagged goal: orange and strawberry jars - stacked under the gateway, between two heavy crates, on top and in front")

level(27, "harbor", "Cold Storage", ice(11), 12, (5, 8), [
    LEGS3 + " ice_cube@-0.42 ice_cube@0.42 ice_cube@-0.62,0.6 ice_cube@0,0.8 ice_cube@0.62,0.6",
    "wood_crate_long@-0.52= wood_crate_long@0.52=",
    "ice_cube@-0.84 ice_cube@-0.28 ice_cube@0.28 ice_cube@0.84",
    BOXES_4,
    WIDE_JARS_BOXES,
    "ice_slab@-0.4 ice_slab@0.4",
    "soda_blue@-0.6 soda_lime@-0.2 soda_lime@0.2 soda_blue@0.6",
    "ice_beam",
], design="ice goal: ice cubes sheltered in the niches of a crate rack, four more carrying a deck of cracker boxes, ice decks above")

level(28, "harbor", "The Gate", count(24), 14, (7, 10), [
    "wood_crate@-0.6 wood_crate@0.6 orange_jar@0 orange_jar@-0.45,0.64 orange_jar@0.45,0.64",
    "cracker_box@-0.6 cracker_box@0.6 cookie_pack@0",
    "wood_crate@-0.6 wood_crate@0.6 peanut_tin@0",
    "wood_crate_long",
    "peanut_tin@-0.36 peanut_tin@0 peanut_tin@0.36",
    "ice_beam",
    BLUE_5,
    "ice_beam",
    "jam_red@-0.36 jam_red@0 jam_red@0.36",
], design="gateway: two crate legs and a heavy lintel with a tower on top; a little stack hides inside the gate")

level(29, "harbor", "Dockside Mix", percent(95), 14, (7, 10), [
    "wood_crate@-0.45 wood_crate@0.3 wood_crate@0.82 peanut_tin:sz@-0.3,0.7 peanut_tin:sz@0.4,0.7 "
    "orange_jar@-0.45,-0.62 jam_red@0.5,-0.55",
    "cereal_box:sx@-0.45 cracker_box@0.3 cracker_box@0.82",
    "peanut_tin@-0.62 peanut_tin@-0.28 orange_jar@0.3 orange_jar@0.82",
    "wood_crate@-0.45 cookie_pack@0.56",
    "orange_jar@-0.62 orange_jar@-0.28 peanut_tin@0.56",
    "cracker_box@-0.45",
    "soda_blue@-0.61 soda_lime@-0.29",
    "cookie_pack@-0.45",
], design="percent goal (95 %): a tall slim stack with crate decks next to a low crate pile, like a lighthouse on the quay")

level(30, "harbor", "Harbor Master", count(35), 16, (8, 12), [
    LEGS3 + " orange_jar@-0.42 orange_jar@0.42 peanut_tin:sz@-0.62,0.6 jam_red@0,0.8 peanut_tin:sz@0.62,0.6",
    LEGS3_BOX + " cookie_pack@-0.42/90 cookie_pack@0.42/90",
    LINTELS,
    "peanut_tin@-0.85 peanut_tin@-0.51 peanut_tin@-0.17 peanut_tin@0.17 peanut_tin@0.51 peanut_tin@0.85",
    PACKS_4,
    WIDE_JARS_BOXES,
    "ice_beam",
    "jam_red@-0.54 jam_orange@-0.18 jam_orange@0.18 jam_red@0.54",
    "cookie_pack@-0.36 cookie_pack@0.36",
], design="milestone: a two-storey rack (wooden legs below, cracker boxes above) with goods stowed in its niches, a heavy deck, a deck of cookie packs and a tower on top")

level(31, "harbor", "Tin Parade", tagged(19, tags=["metal"]), 12, (5, 8), [
    LEGS3 + " peanut_tin:sx@-0.42 peanut_tin:sx@0.42 peanut_tin:sz@-0.62,0.6 peanut_tin@0,0.8 peanut_tin:sz@0.62,0.6",
    LINTELS,
    "jam_orange@-0.72 peanut_tin:sz@-0.36 jam_orange@0 peanut_tin:sz@0.36 jam_orange@0.72",
    BOXES_4,
    "soda_blue@-0.85 soda_lime@-0.51 soda_blue@-0.17 soda_blue@0.17 soda_lime@0.51 soda_blue@0.85",
    "ice_beam",
    ROLLERS_3,
    "ice_beam",
    "peanut_tin@-0.36 peanut_tin@0 peanut_tin@0.36",
], design="tagged goal: everything made of metal - tins lying in the rack niches, tins caged between jam jars under a deck of cracker boxes, a row of cans and tins rolling under the ice")

level(32, "harbor", "Cookie Stowaways", tagged(14, tags=["cookies"]), 13, (6, 9), [
    LEGS3 + " cookie_box@-0.42,0.13 cookie_box@-0.42,-0.13 cookie_box@0.42,0.13 cookie_box@0.42,-0.13 "
    "cookie_pack@-0.3,0.72 cookie_pack@0.3,0.72",
    LEGS3_BOX + " cookie_pack@-0.42/90 cookie_pack@0.42/90",
    LINTELS,
    "cookie_box@-0.75 orange_jar@-0.3 orange_jar@0.3 cookie_box@0.75",
    "cracker_box@-0.3 cracker_box@0.3",
    "cookie_pack@-0.27 cookie_pack@0.27",
    "cookie_box@-0.27 cookie_box@0.27",
    "cookie_pack@0",
], design="tagged goal: every pack and box of cookies - most of them stowed two-deep in the niches of a tall crate rack")

level(33, "harbor", "Carnival Pyramid", tagged(25, product_ids=["peanut_tin", "orange_jar"]), 13, (5, 9), [
    LEGS3 + " peanut_tin@-0.42 peanut_tin@0.42 peanut_tin:sz@-0.6,0.62 peanut_tin:sz@0,0.7 peanut_tin:sz@0.6,0.62",
    LINTELS,
    "peanut_tin@-0.85 peanut_tin@-0.51 peanut_tin@-0.17 peanut_tin@0.17 peanut_tin@0.51 peanut_tin@0.85",
    "orange_jar@-0.68 orange_jar@-0.34 orange_jar@0 orange_jar@0.34 orange_jar@0.68",
    "peanut_tin@-0.51 peanut_tin@-0.17 peanut_tin@0.17 peanut_tin@0.51",
    "orange_jar@-0.34 orange_jar@0 orange_jar@0.34",
    "peanut_tin@-0.17 peanut_tin@0.17",
    "cookie_pack@0",
], design="tagged goal: the fairground classic - a pyramid of tins and jars on a wooden counter, more tins under and around it")

level(34, "harbor", "Ice Dock", ice(15), 13, (6, 9), [
    LEGS3 + " ice_cube@-0.42 ice_cube@0.42 ice_cube@-0.62,0.6 ice_cube@0,0.8 ice_cube@0.62,0.6",
    "wood_crate_long@-0.52= wood_crate_long@0.52=",
    LEGS3_BOX + " ice_cube@-0.42 ice_cube@0.42",
    "ice_slab@-0.45= ice_slab@0.45=",
    JARS_BOXES,
    "ice_slab@-0.4 ice_slab@0.4",
    "ice_cube@-0.5 ice_cube@0 ice_cube@0.5",
    "ice_beam",
], design="ice goal: a two-level rack (wood below, cracker boxes and ice slabs above) with an ice cube in every niche, loose ice on the quay and an ice deck on top")

level(35, "harbor", "Glass Cargo", tagged(13, tags=["glass"]), 14, (6, 10), [
    LEGS3 + " cola_glass@-0.42 cola_glass@0.42 jam_red@-0.62,0.6 orange_jar@0,0.8 jam_red@0.62,0.6",
    LEGS3_BOX,
    LINTELS,
    "peanut_tin@-0.72 peanut_tin@0 peanut_tin@0.72 jam_red@-0.36 jam_blue@0.36",
    "ice_slab@-0.45= ice_slab@0.45=",
    JARS_BOXES,
    "ice_beam",
    "jam_red@-0.54 jam_orange@-0.18 jam_orange@0.18 jam_red@0.54",
], design="tagged goal: fragile glass - bottles stowed in the tall rack niches, jam caged between tins, jars on the decks and the quay")

level(36, "harbor", "Deep Hold", count(27), 14, (8, 10), [
    PLINTH_2X2 + " orange_jar@-0.8 orange_jar@0.8 peanut_tin:sz@-0.62,0.6 orange_jar@-0.26,0.64 orange_jar@0.26,0.64 peanut_tin:sz@0.62,0.6",
    "wood_crate_long@0,0.21 wood_crate_long@0,-0.21 jam_red@-0.8 jam_red@0.8",
    "peanut_tin@-0.36,0.2 peanut_tin@0,0.2 peanut_tin@0.36,0.2 wood_crate_small@-0.27,-0.2 wood_crate_small@0.27,-0.2",
    "wood_crate_long@0,0.21 wood_crate_long@0,-0.21",
    "soda_blue@-0.35,0.16 soda_lime@0,0.16 soda_blue@0.35,0.16 soda_lime@-0.35,-0.16 soda_blue@0,-0.16 soda_lime@0.35,-0.16",
    "ice_slab@0",
    "orange_jar@-0.2,0.17 orange_jar@0.2,0.17 orange_jar@-0.2,-0.17 orange_jar@0.2,-0.17",
    "cookie_pack@0,0.17 cookie_pack@0,-0.17",
], design="two-deep hold: crate plinth, two double decks of long crates and two-deep tiers of tins, cans and jars")

level(37, "harbor", "Twin Cranes", percent(90), 16, (9, 12), [
    LEGS3 + " peanut_tin@-0.42 peanut_tin@0.42 orange_jar@-0.4,0.7 orange_jar@0.4,0.7",
    LINTELS,
    "soda_lime@-0.84 soda_blue@-0.52 soda_lime@-0.2 soda_lime@0.2 soda_blue@0.52 soda_lime@0.84",
    "cracker_box@-0.78 cracker_box@-0.26 cracker_box@0.26 cracker_box@0.78",
    "peanut_tin@-0.86 peanut_tin@-0.52 peanut_tin@-0.18 peanut_tin@0.18 peanut_tin@0.52 peanut_tin@0.86",
    "ice_slab@-0.52 ice_slab@0.52",
    "orange_jar@-0.74 orange_jar@-0.3 orange_jar@0.3 orange_jar@0.74",
    "ice_beam",
    "cookie_pack@-0.4 cookie_pack@0.4",
], design="percent goal (90 %): twin towers on a shared crate rack, each on its own cans and cracker boxes, bridged by ice at the top")

level(38, "harbor", "Three Masts", count(27), 17, (8, 13), [
    "wood_crate@-0.72 wood_crate@0 wood_crate@0.72 orange_jar@-0.36,0.66 orange_jar@0.36,0.66 "
    "peanut_tin:sz@-0.36,-0.6 peanut_tin:sz@0.36,-0.6",
    "cracker_box@-0.72 cracker_box@0 cracker_box@0.72",
    "peanut_tin@-0.72 peanut_tin@0 peanut_tin@0.72",
    "cookie_pack@-0.72 cookie_pack@0 cookie_pack@0.72",
    "orange_jar@-0.72 orange_jar@0 orange_jar@0.72",
    "cookie_pack@-0.72 cookie_pack@0 cookie_pack@0.72",
    "soda_blue@-0.72 soda_lime@0 soda_blue@0.72",
    "jam_red@-0.72 jam_red@0 jam_red@0.72",
], design="three separate masts of cargo, eight storeys each and nothing between them")

level(39, "harbor", "High Tide", percent(95), 17, (9, 13), [
    "cracker_box@-0.84/90 wood_crate@0/90 cracker_box@0.84/90 jam_red@-0.42 jam_red@0.42 "
    "orange_jar@-0.4,0.7 peanut_tin:sz@0,0.76 orange_jar@0.4,0.7 peanut_tin@-0.42,-0.62 peanut_tin@0.42,-0.62",
    LINTELS,
    ROLLERS_6,
    LINTELS,
    WIDE_JARS_BOXES,
    "ice_beam",
    BLUE_5,
    "ice_beam",
    "cookie_pack@-0.4 cookie_pack@0.4",
], design="percent goal (95 %): the tallest stack on the quay - two heavy crates riding on six rolling tins above a rack with one wooden leg and two cracker-box legs, tins stowed behind it")

level(40, "harbor", "Harbor Finale", count(39), 18, (9, 14), [
    LEGS3 + " orange_jar@-0.42 orange_jar@0.42 peanut_tin:sz@-0.4,0.72 jam_red@0,0.76 peanut_tin:sz@0.4,0.72 "
    "jam_red@-0.42,-0.62 jam_red@0.42,-0.62",
    LEGS3_BOX + " cookie_pack@-0.42/90 cookie_pack@0.42/90",
    LINTELS,
    ROLLERS_6,
    PACKS_4,
    "soda_blue@-0.85 soda_lime@-0.51 soda_blue@-0.17 soda_blue@0.17 soda_lime@0.51 soda_blue@0.85",
    "ice_slab@-0.52 ice_slab@0.52",
    "orange_jar@-0.74 cookie_box@-0.34 cookie_box@0.34 orange_jar@0.74",
], design="world finale: a two-storey rack with stowed goods, a heavy deck, cookie packs riding on rolling tins and a split ice deck on top")

# ================================================================ ALPINE 41-60 ====
# "Alpine Station" (concept 03): ice + wood. Ice (friction 0.12) is the slippery support - decks, pillars,
# cubes - so the first good shot is an avalanche; what survives it is the level. Fewer, smarter crates than
# in the harbour (measured with removal_profile.gd, see docs/agents/gameplay.md "Level design findings - alpine"):
#   BENCH     one long crate lying across the front of the table (the station bench). The ball cannot reach
#             anything lower than ~0.5 m behind it: bottle necks can be shot over it, jars and cubes cannot.
#   SLEEPERS  long crates lying lengthwise (railway sleepers): 2-3 shots each, goods in the channel between.
#   back wall / buffer stop: goods pushed against it cannot leave - glass must be hit, ice must be crushed.
#   two-deep crate pairs (front + back crate): ~3 shots per pair.
#   masts on single crates: one shot per crate, the smoothest tail.
#   crates riding on ice up in the tower are cheap: they tumble off with the avalanche.
# Alpine goods: juice_carton, apple_can, cookie_box, cola_glass, jam_red, jam_orange, soda_blue, milk_carton.
# Same-height groups: 0.34 jam | 0.40 ice_cube | 0.42 wood_crate | 0.469 cans | 0.50 cookie_box |
#   0.60 juice_carton | 0.62 cola_glass / ice_pillar / wood_crate + ice_slab
def zs(row, z):
    """Shift a row written at z = 0 to depth z (keeps the flags at the end of each token)."""
    out = []
    for tok in row.split():
        flags = ""
        while tok[-1] in "!~^+=":
            flags = tok[-1] + flags
            tok = tok[:-1]
        if "/" in tok:
            tok, yaw = tok.split("/", 1)
            flags = "/" + yaw + flags
        out.append("%s%s,%s%s" % (tok, "" if "@" in tok else "@0", z, flags))
    return " ".join(out)


def rows(z, layers):
    return [zs(r, z) for r in layers]


def masts(specs):
    """specs: (x, z, [products bottom -> top]); returns layers (masts may have different heights)."""
    n = max(len(m[2]) for m in specs)
    return [" ".join("%s@%s,%s" % (m[2][i], m[0], m[1]) for m in specs if i < len(m[2])) for i in range(n)]


CANS5 = "soda_blue@-0.6 apple_can@-0.3 soda_blue@0 apple_can@0.3 soda_blue@0.6"
CANS5_RED = "apple_can@-0.6 soda_blue@-0.3 apple_can@0 soda_blue@0.3 apple_can@0.6"
JARS4 = "jam_red@-0.54 jam_orange@-0.18 jam_orange@0.18 jam_red@0.54"
TALL5 = "ice_pillar@-0.62 cola_glass@-0.31 ice_pillar@0 cola_glass@0.31 ice_pillar@0.62"
TALL4 = "ice_pillar@-0.6 cola_glass@-0.2 cola_glass@0.2 ice_pillar@0.6"
CARTONS4 = "juice_carton@-0.6 juice_carton@-0.2 juice_carton@0.2 juice_carton@0.6"
COOKIES3 = "cookie_box@-0.45 cookie_box@0 cookie_box@0.45"
BENCH = "wood_crate_long@0,0.78"
SLEEPERS = "wood_crate_long@-0.5/90 wood_crate_long@0.5/90"

level(41, "alpine", "Alpine Welcome", count(24), 14, (7, 10), [
    "juice_carton@-0.25,0.72 juice_carton@0.25,0.72 wood_crate_small@-0.7,0.55 wood_crate_small@0.7,0.55",
    "apple_can@-0.7,0.55 soda_blue@0.7,0.55",
    "wood_crate@-0.55 jam_red@0 wood_crate@0.55",
    SLAB_DECK,
    "wood_crate@0 cola_glass@-0.6 cola_glass@0.6",
    "ice_slab@0",
    "ice_beam",
    JARS4,
    "ice_beam",
    "wood_crate@0 jam_red@-0.5 jam_orange@0.5",
    "juice_carton@-0.15 juice_carton@0.15",
], design="alpine goods: heavy crates riding on slippery ice decks all the way up - when the ice goes they drop onto the table; luggage crates with cans at the front corners")

level(42, "alpine", "Station Bench", count(23), 14, (7, 10), [
    BENCH + " cola_glass@-0.32,0.38 cola_glass@0.32,0.38",
] + rows(-0.1, [
    "ice_cube@-0.78 jam_red@-0.39 ice_cube@0 jam_orange@0.39 ice_cube@0.78",
    SLAB_DECK,
    CANS5,
    "ice_beam",
    CARTONS4,
    "ice_beam",
    COOKIES3,
    "jam_red@-0.3 jam_orange@0.3",
]), design="the station bench: a long crate across the front shelters everything low behind it; bottle necks can be shot over it")

level(43, "alpine", "Station Kiosk", count(25), 14, (8, 10), [
    "wood_crate_long@0,0.3 juice_carton@-0.36,-0.1 jam_red@0,-0.1 juice_carton@0.36,-0.1 wood_crate_small@-0.86,0.2 wood_crate_small@0.86,0.2",
    "soda_blue@-0.36,0.3 jam_orange@0,0.3 apple_can@0.36,0.3 apple_can@-0.86,0.2 soda_blue@0.86,0.2",
] + rows(-0.6, [
    "wood_crate@-0.55 jam_red@0 wood_crate@0.55",
    SLAB_DECK,
    CANS5,
    "ice_beam",
    CARTONS4,
    "ice_beam",
    COOKIES3,
]), design="the kiosk: a long counter in the middle of the table with goods on and behind it, luggage crates at both ends and ice shelves on two crates at the back")

level(44, "alpine", "Icicle Works", ice(14), 13, (6, 9), [
    "wood_crate@-0.42/90 wood_crate@0.42/90 wood_crate@0,-0.47 ice_cube@0,0.05 ice_cube@0,0.47 ice_pillar@-0.9 ice_pillar@0.9 "
    "ice_cube@-0.62,0.5 ice_cube@0.62,0.5",
    "ice_beam=",
    TALL4,
    "ice_beam",
    CANS5,
    "ice_beam",
    "ice_cube@-0.5 jam_red@0 ice_cube@0.5",
    "ice_slab@0",
    "jam_orange@-0.2 jam_red@0.2",
], design="ice goal: break the ice - pillars, decks and cubes on the tower, and cubes walled in by three crates that have to be crushed")

level(45, "alpine", "Railway Sleepers", count(27), 14, (8, 10), [
    SLEEPERS + " wood_crate@0,-0.74 jam_red@0,0.36 jam_orange@0,0 jam_red@0,-0.36 apple_can@0,0.8",
    "ice_slab@-0.4,0.22 ice_slab@0.4,0.22 ice_slab@-0.4,-0.38 ice_slab@0.4,-0.38",
    zs(CANS5, 0.22) + " " + zs("apple_can@-0.5 soda_blue@0 apple_can@0.5", -0.38),
    "ice_beam@0,0.22 ice_beam@0,-0.38",
    "ice_slab@-0.35,-0.08/90 ice_slab@0.35,-0.08/90",
    zs("wood_crate@0 jam_red@-0.5 jam_orange@0.5", -0.08),
    zs("ice_slab@0", -0.08),
    zs("cola_glass@-0.2 cola_glass@0.2", -0.08),
], design="railway sleepers: two long crates lying lengthwise carry a two-row ice tower; three jars stand in the channel between them, a crate closes it at the back")

def _summit(x, flip):
    a, b = round(x - 0.15, 2), round(x + 0.15, 2)
    c1, c2 = ("soda_blue", "apple_can") if flip else ("apple_can", "soda_blue")
    return [
        "wood_crate@%s,0.21 wood_crate@%s,-0.21" % (x, x),
        "ice_slab@%s/90" % x,
        "%s@%s %s@%s" % (c1, a, c2, b),
        "ice_slab@%s/90" % x,
        "jam_red@%s,0.2 jam_orange@%s,-0.2" % (x, x),
        "ice_slab@%s/90" % x,
        "juice_carton@%s juice_carton@%s" % (a, b),
        "ice_slab@%s/90" % x,
        "cola_glass@%s" % x,
    ]


_a, _b = _summit(-0.58, False), _summit(0.58, True)
_twin = [_a[i] + " " + _b[i] for i in range(len(_a))]
_twin[0] += " ice_cube@0"
_twin[2] += " cookie_box@0"
_twin[4] += " jam_red@0"
level(46, "alpine", "Two Summits", percent(90), 16, (7, 12), _twin,
      design="percent goal (90 %): two separate ice summits, each on a two-deep pair of crates, and a little stack between them")

level(47, "alpine", "Red Signal", tagged(13, tags=["red"]), 14, (9, 10), [
    BENCH + " jam_red@-0.6,0.38 cola_glass@-0.2,0.38 cola_glass@0.2,0.38 jam_red@0.6,0.38",
] + rows(-0.3, [
    TALL5,
    "ice_beam",
    CANS5_RED,
    "ice_beam",
    JARS4,
    "ice_beam",
    COOKIES3,
    "cola_glass@-0.3 cola_glass@0.3",
]), design="tagged goal: everything red - cola, strawberry jam, apple cans; two bottles and two half-hidden jars sit behind the bench")

level(48, "alpine", "Top Heavy", count(25), 17, (7, 13), masts([
    (-0.75, -0.1, ["ice_cube", "wood_crate", "soda_blue", "jam_red", "juice_carton"]),
    (-0.3, 0.3, ["ice_cube", "ice_cube", "wood_crate", "apple_can", "jam_orange"]),
    (0.3, 0.3, ["ice_cube", "ice_cube", "wood_crate", "soda_blue", "jam_red"]),
    (0.75, -0.1, ["ice_cube", "wood_crate", "apple_can", "jam_orange", "juice_carton"]),
    (0.0, -0.55, ["ice_cube", "ice_cube", "ice_cube", "wood_crate", "cola_glass"]),
]), design="top heavy: five stacks with a heavy crate riding high on slippery ice legs - knock the ice away and the crates come down; clear everything")

level(49, "alpine", "Cookie Express", tagged(13, tags=["cookies"]), 13, (7, 9), [
    LEGS3 + " cookie_box:sz@-0.42 cookie_box:sz@0.42 cookie_pack@-0.3,0.74 cookie_pack@0.3,0.74 "
    "cookie_box@-0.5,-0.72 cookie_box@0.5,-0.72",
    "ice_slab@-0.42 ice_slab@0.42",
    COOKIES3,
    "ice_beam",
    CANS5,
    "ice_beam",
    "cookie_pack@-0.36 cookie_pack@0.36",
    "cookie_box@-0.3 cookie_box@0.3",
], design="tagged goal: every box and pack of cookies - lying in the rack niches, on the platform, on two ice decks, and two boxes standing behind the rack")

level(50, "alpine", "Station Master", count(33), 19, (10, 15), [
    BENCH + " ice_cube@-0.42,0.34 ice_cube@0,0.34 ice_cube@0.42,0.34 juice_carton@-0.85,0.3 juice_carton@0.85,0.3 "
    "wood_crate_small@-0.25,-0.8 wood_crate_small@0.25,-0.8",
] + rows(-0.3, [
    "wood_crate@-0.62 apple_can:sz@-0.2 soda_blue:sz@0.2 wood_crate@0.62",
    SLAB_DECK,
    TALL5,
    "ice_beam",
    "wood_crate@-0.46 jam_red@0 wood_crate@0.46",
    "ice_beam",
    CANS5,
    "ice_beam",
    COOKIES3,
]), design="milestone: the bench with ice behind it, a tall ice tower on two crate legs with two more crates half-way up, two small crates behind it")

level(51, "alpine", "Five Pines", count(29), 17, (8, 13), masts([
    (-0.66, 0.25, ["wood_crate", "ice_cube", "apple_can", "jam_red", "juice_carton", "jam_orange"]),
    (0.0, 0.25, ["wood_crate", "ice_cube", "soda_blue", "jam_orange", "juice_carton", "jam_red"]),
    (0.66, 0.25, ["wood_crate", "ice_cube", "apple_can", "jam_red", "juice_carton", "jam_orange"]),
    (-0.33, -0.45, ["wood_crate_small", "ice_cube", "soda_blue", "ice_cube", "jam_red", "milk_carton"]),
    (0.33, -0.45, ["wood_crate_small", "ice_cube", "apple_can", "ice_cube", "jam_orange", "milk_carton"]),
]), design="five separate masts like pines on a slope - three in front on crates, two behind on small crates, nothing links them")

level(52, "alpine", "Glacier", ice(20), 14, (8, 10), [
    BENCH + " ice_cube@-0.42,0.32 ice_cube@0,0.32 ice_cube@0.42,0.32 ice_pillar@-0.45,-0.72 ice_pillar@0.45,-0.72",
] + rows(-0.3, [
    TALL5,
    SLAB_DECK,
    "ice_cube@-0.6 jam_red@-0.2 jam_orange@0.2 ice_cube@0.6",
    "ice_beam",
    "ice_pillar@-0.5 juice_carton@-0.17 juice_carton@0.17 ice_pillar@0.5",
    "ice_beam=",
    "ice_cube@-0.42 ice_cube@0 ice_cube@0.42",
    "ice_slab@0",
    "jam_red@-0.2 jam_orange@0.2",
]), design="ice goal: a glacier of pillars, cubes and slabs - three cubes sitting safe behind the bench and two pillars standing behind the glacier")

level(53, "alpine", "Ski Slope", count(35), 17, (11, 13), masts([
    (-0.62, 0.52, ["wood_crate_small", "apple_can", "jam_red"]),
    (0.0, 0.52, ["ice_cube", "soda_blue", "jam_orange"]),
    (0.62, 0.52, ["wood_crate_small", "apple_can", "jam_red"]),
    (-0.62, 0.0, ["wood_crate", "ice_cube", "juice_carton", "jam_orange"]),
    (0.0, 0.0, ["wood_crate", "ice_cube", "cola_glass", "jam_red"]),
    (0.62, 0.0, ["wood_crate", "ice_cube", "juice_carton", "jam_orange"]),
    (-0.62, -0.52, ["ice_cube", "ice_cube", "cookie_box", "soda_blue", "juice_carton"]),
    (0.0, -0.52, ["ice_cube", "ice_cube", "cookie_box", "apple_can", "cola_glass"]),
    (0.62, -0.52, ["ice_cube", "ice_cube", "cookie_box", "soda_blue", "juice_carton"]),
]), design="ski slope: nine separate stacks in three rising rows, like a grandstand - the front rows shelter the feet of the ones behind")

level(54, "alpine", "Glass Pass", tagged(19, tags=["glass"]), 17, (10, 13), [
    BENCH + " cola_glass@-0.4,0.4 cola_glass@0,0.4 cola_glass@0.4,0.4 wood_crate_long@0,0 "
    "cola_glass@-0.4,-0.38 cola_glass@0,-0.38 cola_glass@0.4,-0.38 jam_red@-0.85,0 jam_orange@0.85,0 jam_orange@-0.75,0.38 jam_red@0.75,0.38",
    "jam_red@-0.36 jam_orange@0 jam_red@0.36",
    "ice_beam",
    "cola_glass@-0.36 cola_glass@0 cola_glass@0.36",
    "ice_beam",
    JARS4,
], design="tagged goal: fragile glass - bottles lined up behind two barriers with only their necks showing, jars beside them, jars and bottles on the counter")

def _pyramid(z, flip):
    c1, c2 = ("apple_can", "soda_blue") if flip else ("soda_blue", "apple_can")
    j1, j2 = ("jam_red", "jam_orange") if flip else ("jam_orange", "jam_red")
    return rows(z, [
        "ice_cube@-0.84 ice_cube@-0.42 ice_cube@0 ice_cube@0.42 ice_cube@0.84",
        "%s@-0.63 %s@-0.21 %s@0.21 %s@0.63" % (c1, c2, c1, c2),
        "ice_cube@-0.42 ice_cube@0 ice_cube@0.42",
        "%s@-0.21 %s@0.21" % (j1, j2),
        "ice_cube@0",
        "cola_glass@0",
    ])


_pf, _pb = _pyramid(0.12, True), _pyramid(-0.3, False)
level(55, "alpine", "Avalanche", percent(95), 17, (7, 13), [BENCH] + [_pf[i] + " " + _pb[i] for i in range(6)],
      design="percent goal (95 %): a two-deep pyramid of ice cubes, cans and jars behind the bench - start the avalanche")


def _tower3(x, flip, tall):
    a, b = round(x - 0.15, 2), round(x + 0.15, 2)
    c1, c2 = ("soda_blue", "apple_can") if flip else ("apple_can", "soda_blue")
    t = [
        "wood_crate@%s/90" % x,
        "ice_slab@%s/90" % x,
        "%s@%s %s@%s" % (c1, a, c2, b),
        "ice_slab@%s/90" % x,
        "jam_red@%s,0.2 jam_orange@%s,-0.2" % (x, x),
        "ice_slab@%s/90" % x,
    ]
    if tall:
        t += ["juice_carton@%s juice_carton@%s" % (a, b), "ice_slab@%s/90" % x]
    return t + ["cola_glass@%s" % x]


level(56, "alpine", "Triple Summit", count(35), 18, (10, 14),
      _tower3(-0.7, False, False) + _tower3(0.0, True, True) + _tower3(0.7, False, False) + masts([
          (-0.35, 0.64, ["wood_crate_small", "ice_cube", "apple_can"]),
          (0.35, 0.64, ["wood_crate_small", "ice_cube", "soda_blue"]),
      ]), design="three ice summits side by side, each on its own crate, and two foothills on small crates in front of them")

level(57, "alpine", "Refreshment Car", tagged(19, tags=["drink"]), 16, (7, 12), [
    BENCH + " soda_blue@-0.45,0.38 apple_can@-0.15,0.38 soda_blue@0.15,0.38 apple_can@0.45,0.38 "
    "juice_carton@-0.45,-0.74 juice_carton@0.45,-0.74",
] + rows(-0.25, [
    "wood_crate@-0.55 apple_can:sx@0 wood_crate@0.55",
    SLAB_DECK,
    CARTONS4,
    "ice_beam",
    "milk_carton@-0.54 milk_carton@-0.18 milk_carton@0.18 milk_carton@0.54",
    "ice_beam",
    "cola_glass@-0.45 cola_glass@-0.15 cola_glass@0.15 cola_glass@0.45",
]), design="tagged goal: every drink - cans lined up behind the bench, juice, milk and cola on the ice decks, two cartons standing behind the car")

level(58, "alpine", "Frozen Vault", ice(13), 16, (11, 12), [
    LEGS3 + " wood_crate_long@0,-0.47 ice_cube@-0.42,0.05 ice_cube@0.42,0.05 ice_cube@-0.5,0.72 ice_pillar@0,0.78 ice_cube@0.5,0.72",
    "ice_slab@-0.42= ice_slab@0.42=",
    "ice_pillar@-0.62~ cola_glass@-0.31 ice_pillar@0~ cola_glass@0.31 ice_pillar@0.62~",
    "wood_crate_long@0",
    "ice_cube@-0.3 ice_cube@0.3",
    "ice_slab@0",
    "jam_red@-0.2 jam_orange@0.2",
], design="ice goal: cubes locked in a crate rack with a back wall - they cannot be pushed out, only crushed; a heavy deck on cracked pillars above")

level(59, "alpine", "The Viaduct", count(35), 19, (11, 15), [
    "wood_crate@-0.82/90 wood_crate@0/90 wood_crate@0.82/90 wood_crate_long@0,-0.74 "
    "jam_red@-0.41,0.1 jam_red@0.41,0.1 ice_cube@-0.41,-0.32 ice_cube@0.41,-0.32 juice_carton@-0.4,0.72 juice_carton@0.4,0.72",
    "ice_cube@-0.82 ice_cube@0 ice_cube@0.82 jam_orange@-0.41,0.1 jam_orange@0.41,0.1 ice_cube@-0.41,-0.32 ice_cube@0.41,-0.32",
    "ice_slab@-0.4= ice_slab@0.4=",
    "ice_pillar@-0.65 juice_carton@-0.33 ice_pillar@0 juice_carton@0.33 ice_pillar@0.65",
    "ice_slab@-0.4= ice_slab@0.4=",
    "wood_crate@-0.5 jam_red@0 wood_crate@0.5",
    SLAB_DECK,
    "cola_glass@-0.45 cola_glass@-0.15 cola_glass@0.15 cola_glass@0.45",
], design="the viaduct: wooden piers topped with ice, jars and ice stowed under the arches against a back wall, a train of crates crossing on top")

level(60, "alpine", "Summit Express", count(38), 20, (12, 16), [
    "wood_crate_long@-0.56,0.08/90 wood_crate_long@0.56,0.08/90 wood_crate_long@0,-0.78 "
    "jam_red@-0.18,0.4 jam_orange@0.18,0.4 jam_orange@-0.18,0.03 jam_red@0.18,0.03 ice_cube@0,-0.37 "
    "juice_carton@-0.95,0.1 juice_carton@0.95,0.1 jam_red@-0.4,0.8 apple_can@0,0.84 jam_orange@0.4,0.8",
    "ice_slab@-0.4,0.3 ice_slab@0.4,0.3 ice_slab@-0.4,-0.3= ice_slab@0.4,-0.3=",
    zs(TALL5, 0.3) + " " + zs("cola_glass@-0.5 ice_pillar@0 cola_glass@0.5", -0.3),
    "ice_slab@-0.36,0/90 ice_slab@0.36,0/90",
    "wood_crate@-0.36 wood_crate@0.36",
    "ice_beam",
    CANS5,
    "ice_beam",
    "wood_crate@0 jam_red@-0.5 jam_orange@0.5",
], design="grand finale: sleepers and a buffer stop form a vault with jars and ice locked inside, a two-row ice tower above it and crates all the way to the summit")


# ============================================================ CANDY WORKS 61-80 ====
# New candy products (all tagged `candy`) and the chapter's mechanics, one at a time:
#   62 iron weights (6 kg, unbreakable; always `!` = never counted: anchors, shields, cage walls)
#   64 jelly blocks (the ball bounces off)        65 golden candy (`remove_tagged` on the tag `golden`)
#   66 marshmallow (grippy tiers: nothing slides) 67 level-granted special balls (`balls=`)
#   71 protected item (`^`: the cake must stay on the table)
# Same-height groups: 0.18 candy_cane_beam | 0.22 choco_stack | 0.24 cupcake_tray / golden_candy | 0.26 toffee_tin |
#   0.30 marshmallow | 0.32 jelly | 0.34 gummy_tub / jam | 0.36 iron_weight / peanut_tin | 0.46 gumball_jar |
#   0.50 lollipop_box / macaron_stack / cookie_box
def stacks(specs):
    """Like masts(), but a product may carry an orientation and flags: "iron_weight!", "lollipop_box/90"."""
    n = max(len(m[2]) for m in specs)
    out = []
    for i in range(n):
        toks = []
        for (x, z, prods) in specs:
            if i >= len(prods):
                continue
            p = prods[i]
            flags = ""
            while p[-1] in "!~^+=":
                flags = p[-1] + flags
                p = p[:-1]
            yaw = ""
            if "/" in p:
                p, yaw = p.split("/", 1)
                yaw = "/" + yaw
            toks.append("%s@%s,%s%s%s" % (p, x, z, yaw, flags))
        out.append(" ".join(toks))
    return out


CANE = "candy_cane_beam"
LOLLI3 = "lollipop_box@-0.45 macaron_stack@0 lollipop_box@0.45"
TUBS3 = "gummy_tub@-0.4 jam_red@0 gummy_tub@0.4"
GUM3 = "gumball_jar@-0.4 gumball_jar@0 gumball_jar@0.4"

FENCE3 = "iron_weight@-0.46,-0.62! iron_weight@0,-0.62! iron_weight@0.46,-0.62!"     # back fence: what falls stays on the table
FENCE_TOP2 = "iron_weight@-0.23,-0.62! iron_weight@0.23,-0.62!"

level(61, "candy_works", "Sweet Welcome", count(16), 9, (4, 6), [
    LOLLI3 + " toffee_tin@-0.8,0.3 toffee_tin@0.8,0.3 gummy_tub@0,0.72 gumball_jar@-0.55,-0.55 gumball_jar@0.55,-0.55",
    CANE,
    TUBS3,
    CANE,
    "cupcake_tray@-0.28 cupcake_tray@0.28",
    "choco_stack@0",
    "gumball_jar@0",
], design="new world breather: a small tower of sweets on candy-cane decks; toffee tins, a tub of gummy bears and two gumball jars around it")

level(62, "candy_works", "Paperweights", count(12), 10, (5, 7), [
    "iron_weight@-0.5! peanut_tin@0 iron_weight@0.5! gumball_jar@-0.5,-0.45 gumball_jar@0.5,-0.45 iron_weight@0,-0.55!",
    CANE,
    LOLLI3,
    CANE,
    "toffee_tin@-0.3 toffee_tin@0.3",
    "choco_stack@0",
    "gumball_jar@0",
], design="iron weights (first level): two unbreakable weights carry the tower and shield a gumball jar each, a third one is a back stop - they never count")

PASTRY = ["macaron_stack", "cupcake_tray"]
level(63, "candy_works", "Macaron Shelf", tagged(11, product_ids=PASTRY), 10, (5, 7), [
    "iron_weight@-0.8! macaron_stack@-0.4 iron_weight@0! macaron_stack@0.4 iron_weight@0.8! "
    "macaron_stack@-0.6,-0.5 macaron_stack@0.6,-0.5 macaron_stack@0,-0.5 cupcake_tray@0,0.6",
    "cupcake_tray@-0.8 lollipop_box@0 cupcake_tray@0.8",
    "macaron_stack@-0.8 cupcake_tray@0 macaron_stack@0.8",
    "macaron_stack@0",
], design="tagged goal: the pink pastries (11 of 12) - macarons between, on and behind three iron weights, trays of cupcakes among them")

level(64, "candy_works", "Jelly Wobble", percent(90), 10, (5, 7), [
    "jelly_block@-0.45 jelly_block@0 jelly_block@0.45 jelly_block@-0.6,0.6 jelly_block@0.6,0.6 "
    "jelly_block@-0.72,-0.4 jelly_block@0.72,-0.4 iron_weight@-0.25,-0.6! iron_weight@0.25,-0.6!",
    "candy_cane_beam toffee_tin@-0.6,0.6 toffee_tin@0.6,0.6",
    "gummy_tub@-0.4 gummy_tub@0 gummy_tub@0.4",
    CANE,
    "jelly_block@-0.3 jelly_block@0.3",
    "choco_stack@0",
    "lollipop_box@0",
], design="jelly blocks (first level): the tower stands on bouncy jelly legs, jelly stools in front and behind - the ball springs back from them; two weights as a back stop")

level(65, "candy_works", "Golden Ticket", tagged(5, tags=["golden"]), 10, (5, 7), stacks([
    (-0.62, 0.1, ["gumball_jar", "choco_stack", "golden_candy"]),
    (0.0, 0.0, ["lollipop_box/90", "cupcake_tray", "toffee_tin", "golden_candy"]),
    (0.62, 0.1, ["gumball_jar", "choco_stack", "golden_candy"]),
    (-0.5, -0.5, ["golden_candy"]),
    (0.5, -0.5, ["golden_candy"]),
    (-0.3, 0.6, ["gummy_tub"]),
    (0.3, 0.6, ["gummy_tub"]),
]), design="golden candy (first level): only the five golden sweets count - three on pedestals, two lying behind them")

level(66, "candy_works", "Marshmallow Mountain", count(18), 11, (6, 8), [
    zs("marshmallow_block@-0.63 marshmallow_block@-0.21 marshmallow_block@0.21 marshmallow_block@0.63", -0.09) + " " +
    zs("marshmallow_block@-0.42 marshmallow_block@0 marshmallow_block@0.42", 0.33) +
    " iron_weight@-0.25,-0.62! iron_weight@0.25,-0.62! gummy_tub@-0.8,0.36 gummy_tub@0.8,0.36",
    zs("jelly_block@-0.42 jelly_block@0 jelly_block@0.42", -0.09) + " " + zs("cupcake_tray@-0.27 cupcake_tray@0.27", 0.33),
    zs("marshmallow_block@-0.21 marshmallow_block@0.21", -0.09) + " macaron_stack@0,0.33",
    "toffee_tin@0,-0.09",
    "gumball_jar@0,-0.09",
], design="marshmallow (first level): two hills of soft, grippy marshmallow bricks with jelly and sweets between them; two weights as a back stop")

level(67, "candy_works", "Heavy Delivery", tagged(3, tags=["golden"]), 10, (6, 8), [
    "iron_weight@-0.5,0.45! iron_weight@0,0.45! iron_weight@0.5,0.45! "
    "golden_candy@-0.5,0.08 golden_candy@0,0.08 golden_candy@0.5,0.08",
    "lollipop_box@-0.5,0.45 macaron_stack@0,0.45 lollipop_box@0.5,0.45",
], design="granted balls (first level): three golden sweets behind a wall of iron weights - the level hands out a heavy ball for shots 2 and 4 to ram the wall",
    balls={2: "heavy", 4: "heavy"})

level(68, "candy_works", "Candy Cane Bridge", count(22), 13, (7, 10), [
    "iron_weight@-0.5! iron_weight@0.5! marshmallow_block@0 gumball_jar@-0.5,-0.45 gumball_jar@0.5,-0.45 "
    "marshmallow_block@-0.6,0.6 marshmallow_block@0.6,0.6 golden_candy@0,0.66 iron_weight@0,-0.5! macaron_stack@0,-0.85",
    "gumball_jar@-0.5 gumball_jar@0.5 marshmallow_block@0 toffee_tin@-0.6,0.6 toffee_tin@0.6,0.6",
    CANE,
    "gummy_tub@-0.42 jam_blue@0 gummy_tub@0.42",
    CANE,
    "gumball_jar@-0.5 gumball_jar@0.5",
    CANE,
    LOLLI3,
    "choco_stack@0",
], design="bridge: two piers on iron weights, three candy-cane spans, marshmallows under the arch and in front; "
           "gumball jars and a macaron stack peek out from behind the weights")

level(69, "candy_works", "Gumball Twins", percent(95), 13, (7, 10), stacks([
    (-0.6, 0.0, ["wood_crate", "choco_stack", "gumball_jar", "cupcake_tray", "macaron_stack", "toffee_tin", "golden_candy"]),
    (0.6, 0.0, ["wood_crate", "choco_stack", "gumball_jar", "cupcake_tray", "macaron_stack", "toffee_tin", "golden_candy"]),
    (0.0, 0.35, ["jelly_block", "gummy_tub", "toffee_tin"]),
    (0.0, -0.5, ["wood_crate_small", "gummy_tub", "macaron_stack"]),
    (-0.6, -0.42, ["gumball_jar"]),
    (0.6, -0.42, ["gumball_jar"]),
]), design="percent goal (95 % = 21 of 22): twin towers of sweets on wooden crates with a golden candy on top, a gumball jar hidden "
            "behind each crate, a jelly stool and a small crate between them")

level(70, "candy_works", "Sugar Factory", count(29), 16, (9, 12), [
    "iron_weight@-0.84/90! iron_weight@0/90! iron_weight@0.84/90! gumball_jar@-0.42 gumball_jar@0.42 "
    "iron_weight@-0.6,0.62! iron_weight@0.6,0.62! wood_crate_small@0,0.62 " + FENCE3,
    "candy_cane_beam@-0.6= candy_cane_beam@0.6= " + FENCE_TOP2 +
    " gumball_jar@-0.6,0.62 gumball_jar@0.6,0.62 jam_red@0,0.62",
    "lollipop_box@-0.84 macaron_stack@-0.42 lollipop_box@0 macaron_stack@0.42 lollipop_box@0.84 "
    "toffee_tin@-0.6,0.62 toffee_tin@0.6,0.62",
    "candy_cane_beam@-0.6 candy_cane_beam@0.6",
    "toffee_tin@-0.8 toffee_tin@-0.3 toffee_tin@0.3 toffee_tin@0.8",
    "candy_cane_beam gumball_jar@-0.8 gumball_jar@0.8",
    TUBS3,
    "choco_stack@-0.27 choco_stack@0.27",
    "gumball_jar@0",
], design="milestone: a rack on three iron weights with gumball jars in its niches, candy-cane decks and a tower of sweets on top; "
           "two weight pedestals and a small crate with goods in front, a two-high iron fence behind")

level(71, "candy_works", "Cake Guard", count(12), 10, (4, 6), [
    "iron_weight@-0.5! peanut_tin@0 iron_weight@0.5! gumball_jar@-0.5,-0.4 gumball_jar@0.5,-0.4 "
    "iron_weight@0,0.68! iron_weight@-0.72,0.45! iron_weight@0.72,0.45!",
    CANE + " cupcake_tray@0,0.68^ macaron_stack@-0.72,0.45 macaron_stack@0.72,0.45",
    LOLLI3,
    CANE,
    "toffee_tin@-0.3 toffee_tin@0.3",
    "choco_stack@0",
    "gumball_jar@0",
], design="breather + protected item (first level): clear most of the tower and the macarons (12 of 14), but the tray of cupcakes on the weight right in front "
           "must stay on the table")

level(72, "candy_works", "Bouncy Castle", tagged(6, tags=["golden"]), 10, (5, 7), stacks([
    (-0.65, 0.3, ["jelly_block", "jelly_block", "golden_candy"]),
    (0.65, 0.3, ["jelly_block", "jelly_block", "golden_candy"]),
    (-0.65, -0.45, ["jelly_block", "jelly_block", "jelly_block", "golden_candy"]),
    (0.65, -0.45, ["jelly_block", "jelly_block", "jelly_block", "golden_candy"]),
    (-0.22, 0.3, ["lollipop_box"]),
    (0.22, 0.3, ["lollipop_box"]),
    (0.0, -0.3, ["gumball_jar", "choco_stack", "golden_candy"]),
    (0.0, 0.72, ["golden_candy"]),
]), design="tagged goal: six golden sweets in a bouncy castle - on the four jelly towers, on the keep inside and at the gate")

level(73, "candy_works", "Ice Cream Parlour", ice(11), 12, (6, 9), [
    FENCE3 + " ice_cube@-0.42,-0.22 ice_cube@0,-0.22 ice_cube@0.42,-0.22 ice_cube@-0.5,0.5 ice_cube@0.5,0.5 macaron_stack@0,0.5",
    "ice_cube@-0.21,-0.22 ice_cube@0.21,-0.22 candy_cane_beam@0,0.5",
    "ice_slab@0,-0.22 ice_pillar@-0.45,0.5 ice_pillar@-0.15,0.5 ice_pillar@0.15,0.5 ice_pillar@0.45,0.5",
    "gumball_jar@0,-0.22",
], design="ice goal (11 of 12): an ice-cream parlour - four ice lollies on a candy-cane counter with ice-cube legs, "
           "the freezer stack behind it against a fence of iron weights")

level(74, "candy_works", "Wrecking Ball", count(10), 12, (6, 9), [
    "iron_weight@-0.56,0.45! iron_weight@0,0.45! iron_weight@0.56,0.45! "
    "macaron_stack@-0.56,0.1 gumball_jar@0,0.08 macaron_stack@0.56,0.1 "
    "wood_crate@-0.4,-0.45 wood_crate@0.4,-0.45",
    "candy_cane_beam@0,-0.45",
    "gummy_tub@-0.4,-0.45 gummy_tub@0,-0.45 gummy_tub@0.4,-0.45",
    "choco_stack@-0.27,-0.45 choco_stack@0.27,-0.45",
    "gumball_jar@0,-0.45",
], design="granted balls: a wall of iron weights with macarons and a gumball jar right behind it, a tower on two wooden crates "
           "further back - heavy balls on shots 2 and 4 smash the crates",
    balls={2: "heavy", 4: "heavy"})

level(75, "candy_works", "Popping Candy", count(21), 12, (6, 9), stacks([
    (-0.84, -0.1, ["iron_weight/90!"]),
    (0.84, -0.1, ["iron_weight/90!"]),
    (-0.46, -0.66, ["iron_weight!"]),
    (0.0, -0.66, ["iron_weight!"]),
    (0.46, -0.66, ["iron_weight!"]),
    (-0.45, -0.2, ["gumball_jar", "gummy_tub", "golden_candy/90"]),
    (0.0, -0.2, ["lollipop_box", "toffee_tin", "golden_candy/90"]),
    (0.45, -0.2, ["gumball_jar", "gummy_tub", "golden_candy/90"]),
    (-0.46, 0.3, ["macaron_stack", "choco_stack", "macaron_stack"]),
    (0.0, 0.25, ["jelly_block", "gummy_tub", "toffee_tin"]),
    (0.46, 0.3, ["macaron_stack", "choco_stack", "macaron_stack"]),
    (-0.25, 0.72, ["toffee_tin"]),
    (0.25, 0.72, ["toffee_tin"]),
    (-0.8, 0.36, ["wood_crate_small"]),
    (0.8, 0.36, ["wood_crate_small"]),
]), design="granted balls: little stacks of sweets inside a horseshoe of iron weights, a small crate at each end - "
            "burst balls on shots 2 and 4 pop them over the fence",
    balls={2: "burst", 4: "burst"})

def _pyr(z, flip):
    a, b = ("gummy_tub", "jam_red") if flip else ("jam_blue", "gummy_tub")
    return rows(z, [
        "%s@-0.8 %s@-0.4 %s@0 %s@0.4 %s@0.8" % (a, b, a, b, a),
        "marshmallow_block@-0.6 marshmallow_block@-0.2 marshmallow_block@0.2 marshmallow_block@0.6",
        "toffee_tin@-0.45 toffee_tin@0 toffee_tin@0.45",
        "cupcake_tray@-0.27 cupcake_tray@0.27",
        "gumball_jar@0",
    ])


_cf, _cb = _pyr(0.33, True), _pyr(-0.09, False)
level(76, "candy_works", "Sugar Pyramid", percent(95), 14, (8, 11),
      [_cf[0] + " " + _cb[0] + " " + FENCE3] + [_cf[i] + " " + _cb[i] for i in range(1, 5)],
      design="percent goal (95 %): a two-deep pyramid of tubs, jars, marshmallows, tins and cupcakes in front of an iron fence")

level(77, "candy_works", "Stairway", count(21), 13, (7, 10), stacks([
    (-0.81, 0.1, ["iron_weight!", "gummy_tub"]),
    (-0.27, 0.1, ["iron_weight!", "toffee_tin", "cupcake_tray", "gumball_jar"]),
    (0.27, 0.1, ["iron_weight!", "lollipop_box", "choco_stack", "toffee_tin", "cupcake_tray", "macaron_stack"]),
    (0.81, 0.1, ["iron_weight!", "toffee_tin", "choco_stack", "lollipop_box", "cupcake_tray", "toffee_tin", "choco_stack", "gumball_jar"]),
    (-0.81, -0.36, ["gumball_jar"]),
    (-0.27, -0.36, ["gumball_jar"]),
    (0.27, -0.36, ["gumball_jar"]),
    (0.81, -0.36, ["gumball_jar"]),
    (0.0, -0.75, ["jelly_block", "golden_candy"]),
]), design="staircase: four stacks rising on a row of iron weights, a gumball jar behind each weight, a golden candy on a jelly "
            "stool at the back; heavy balls on shots 4 and 6",
    balls={4: "heavy", 6: "heavy"})

level(78, "candy_works", "Cage Match", count(11), 13, (6, 9), [
    "iron_weight@-0.66! iron_weight@0.66! jam_red@-0.2 jam_blue@0.2 iron_weight@-0.23,0.42! iron_weight@0.23,0.42! "
    "gummy_tub@-0.25,-0.45 gummy_tub@0.25,-0.45",
    "iron_weight@-0.66! iron_weight@0.66! gumball_jar@-0.2 gumball_jar@0.2",
    CANE,
    "gumball_jar@-0.42 iron_weight@0! gumball_jar@0.42",
    "choco_stack@-0.42 choco_stack@0.42",
    "macaron_stack@-0.42 macaron_stack@0.42",
], design="cage: iron pillars, an iron gate and a weighted candy-cane roof around jam and gumball jars; heavy balls on shots 3 and 5",
    balls={3: "heavy", 5: "heavy"})

level(79, "candy_works", "Chimney Stacks", percent(100), 14, (7, 10), stacks([
    (-0.7, -0.2, ["wood_crate", "marshmallow_block", "toffee_tin", "gumball_jar", "choco_stack", "macaron_stack"]),
    (0.0, -0.2, ["wood_crate", "jelly_block", "toffee_tin", "lollipop_box", "gumball_jar", "choco_stack", "macaron_stack"]),
    (0.7, -0.2, ["wood_crate", "marshmallow_block", "toffee_tin", "gumball_jar", "choco_stack", "macaron_stack"]),
    (-0.35, 0.6, ["wood_crate_small", "gummy_tub"]),
    (0.35, 0.6, ["wood_crate_small", "gummy_tub"]),
    (-0.35, 0.25, ["cola_glass"]),
    (0.35, 0.25, ["cola_glass"]),
    (-0.4, -0.72, ["orange_jar"]),
    (0.4, -0.72, ["orange_jar"]),
]), design="percent goal (100 %): clear the table - three chimneys of sweets on wooden crates, two small crates with tubs in front, cola bottles and orange jars "
            "hidden between and behind them; heavy balls on shots 3 and 5",
    balls={3: "heavy", 5: "heavy"})

_FZ = -0.4
level(80, "candy_works", "Candy Works Finale", count(25), 19, (11, 15), [
    "iron_weight@-0.56,0.5! iron_weight@0,0.5! iron_weight@0.56,0.5! cola_glass@-0.56,0.16 orange_jar@0,0.16 cola_glass@0.56,0.16 "
    "wood_crate@-0.62,-0.4 wood_crate@0,-0.4 wood_crate@0.62,-0.4",
    "golden_candy@-0.56,0.5 golden_candy@0,0.5 golden_candy@0.56,0.5 candy_cane_beam@0,-0.4",
    zs("lollipop_box@-0.45 macaron_stack@0 lollipop_box@0.45", _FZ),
    zs(CANE, _FZ),
    zs("marshmallow_block@-0.4 marshmallow_block@0 marshmallow_block@0.4", _FZ),
    zs(CANE, _FZ),
    zs(GUM3, _FZ),
    zs(CANE, _FZ),
    zs("toffee_tin@-0.3 toffee_tin@0.3", _FZ),
    zs("choco_stack@0", _FZ),
    zs("golden_candy@0", _FZ),
], design="grand finale: a wall of three iron weights with golden sweets on it, cola bottles and an orange jar right behind it, "
           "and the tallest tower of the works on three wooden crates further back - candy-cane decks, marshmallows, gumball jars, "
           "a golden top; heavy balls on shots 5 and 9",
    balls={5: "heavy", 9: "heavy"})

# Rooftop Fair (81–100)
CANS = ["tin_can_red", "tin_can_teal"]

DRINKS = ["lemonade_jug", "soda_cup"]

def can_pyramid(z, base=4, x=0.0, flip=False):
    """Tin-can pyramid (base .. 1 cans), red / teal alternating; returns layers."""
    out = []
    for r in range(base, 0, -1):
        toks = []
        for i in range(r):
            red = (i + r + (1 if flip else 0)) % 2 == 0
            toks.append("%s@%.2f,%s" % (CANS[0] if red else CANS[1], x + (i - (r - 1) / 2.0) * 0.28, z))
        out.append(" ".join(toks))
    return out

def bags(xs, z):
    return " ".join("sandbag@%s,%s!" % (x, z) for x in xs)

prizes = ["plush_box", "ring_toss_crate"]

def merge(*parts):
    """Lay several layer lists side by side (layer i of each part goes into layer i)."""
    n = max(len(p) for p in parts)
    return [" ".join(p[i] for p in parts if i < len(p)) for i in range(n)]

canopy_z = -0.3

level(81, "rooftop_fair", "Fair Welcome", count(15), 12, (6, 9), [
    "ring_toss_crate@-0.5 tin_can_teal@0 ring_toss_crate@0.5 plush_box@-0.5,0.55 plush_box@0.5,0.55 ring_toss_crate@0,-0.55",
    "fair_plank= soda_cup@0,-0.55 tin_can_red@-0.5,0.55 tin_can_red@0.5,0.55",
    "popcorn_bucket@-0.5 popcorn_bucket@0 popcorn_bucket@0.5",
    "fair_plank",
] + can_pyramid(0, 3),
    design="A three-tier can pyramid crowns a prize counter. Knock away the two front prize boxes and the drink at the back.")

level(82, "rooftop_fair", "Can Alley", tagged(15, product_ids=CANS), 12, (6, 9), [
    bags([-0.5, 0, 0.5], -0.7) + " " + bags([-0.5, 0.5], -0.1) + " popcorn_bucket@-0.3,0.5 popcorn_bucket@0.3,0.5 "
    "tin_can_red@-0.83,0.28 tin_can_teal@0.83,0.28 tin_can_red@0,0.84 tin_can_teal@-0.89,-0.36 tin_can_red@0.89,-0.36",
    bags([-0.5, 0, 0.5], -0.7) + " " + bags([-0.5, 0.5], -0.1) + " tin_can_teal@-0.3,0.5 tin_can_teal@0.3,0.5",
    "fair_plank@0,-0.1",
] + can_pyramid(-0.1, 4),
    design="A ten-can pyramid sits over an alley framed by sandbags. Seven more cans line the sides and the front of the alley.")

level(83, "rooftop_fair", "Sandbag Wall", count(13), 12, (6, 9), [
    bags([-0.5, 0, 0.5], 0.55) + " lemonade_jug@-0.25,0.2 lemonade_jug@0.25,0.2 "
    "ring_toss_crate@-0.45,-0.42 ring_toss_crate@0.45,-0.42 wood_crate_small@-0.78,0.02 wood_crate_small@0.78,0.02",
    "soda_cup@-0.5,0.55 soda_cup@0.5,0.55 fair_plank@0,-0.42 plush_box@-0.78,0.02 plush_box@0.78,0.02",
    zs("popcorn_bucket@-0.45 popcorn_bucket@0 popcorn_bucket@0.45", -0.42),
    zs("candy_apple_tray@-0.45 tin_can_red@0 candy_apple_tray@0.45", -0.42),
], design="Clear the prize counter behind the sandbag wall. Its outer stalls and lemonade jugs can be picked off from the sides.")

level(84, "rooftop_fair", "Plank Bridge", percent(75), 12, (6, 9), [
    "ring_toss_crate@-0.5 candy_apple_tray@0/90 ring_toss_crate@0.5 ring_toss_crate@-0.5,0.6 lemonade_jug@0,0.6 ring_toss_crate@0.5,0.6",
    "fair_plank= tin_can_red@-0.5,0.6 tin_can_red@0.5,0.6",
    "sandbag@-0.5! popcorn_bucket@0 sandbag@0.5!",
    "pretzel_box@-0.5 pretzel_box@0.5",
    "fair_plank=",
    "soda_cup@-0.45 cotton_candy_tub@0 soda_cup@0.45",
    "tin_can_teal@0",
], design="Two crates support a bridge loaded with sandbags. The apple tray under the bridge and the front row count toward clearance.")

level(85, "rooftop_fair", "Lemonade Stand", tagged(15, product_ids=DRINKS), 12, (7, 10), [
    bags([-0.6, 0, 0.6], 0.52) + " ring_toss_crate@-0.54,0 ring_toss_crate@0,0 ring_toss_crate@0.54,0 lemonade_jug@-0.3,-0.45 lemonade_jug@0.3,-0.45 "
    "soda_cup@-0.74,-0.5 soda_cup@0.74,-0.5 soda_cup@-0.29,0.88 soda_cup@0.29,0.88 lemonade_jug@-0.96,0 lemonade_jug@0.96,0",
    "soda_cup@-0.6,0.52 soda_cup@0,0.52 soda_cup@0.6,0.52 lemonade_jug@-0.54,0 lemonade_jug@0,0 lemonade_jug@0.54,0",
    "fair_plank@0,0",
    "soda_cup@-0.45,0 soda_cup@0,0 soda_cup@0.45,0",
], design="A pair of cups stands in front of the sandbag counter. Clear fifteen of the seventeen drinks, including stock tucked behind the counter.")

level(86, "rooftop_fair", "Strongman", count(11), 13, (7, 10), stacks([
    (-0.6, 0.25, ["ring_toss_crate", "sandbag!", "popcorn_bucket"]),
    (0.0, 0.25, ["ring_toss_crate", "sandbag!", "soda_cup"]),
    (0.6, 0.25, ["ring_toss_crate", "sandbag!", "popcorn_bucket"]),
    (-0.32, -0.4, ["ring_toss_crate", "plush_box", "tin_can_red"]),
    (0.32, -0.4, ["ring_toss_crate", "plush_box", "tin_can_teal"]),
]), design="Three crate stacks carry sandbags overhead. Heavy balls on shots 3 and 6 help dislodge the sheltered prizes.", balls={3: "heavy", 6: "heavy"})

level(87, "rooftop_fair", "Popcorn Towers", percent(95), 13, (7, 10), stacks([
    (-0.72, -0.15, ["ring_toss_crate", "popcorn_bucket", "tin_can_red"]),
    (-0.27, 0.35, ["ring_toss_crate", "cotton_candy_tub", "tin_can_teal"]),
    (0.27, 0.35, ["ring_toss_crate", "plush_box", "tin_can_teal"]),
    (0.72, -0.15, ["ring_toss_crate", "popcorn_bucket", "tin_can_red"]),
    (0.0, -0.5, ["ring_toss_crate", "pretzel_box", "candy_apple_tray", "lemonade_jug"]),
    (-0.75, 0.45, ["soda_cup", "tin_can_red"]),
    (0.75, 0.45, ["soda_cup", "tin_can_red"]),
]), design="Five popcorn and prize towers and two separate cup stacks must be almost completely cleared.")

level(88, "rooftop_fair", "Prize Shelf", tagged(9, product_ids=prizes), 12, (8, 11), [
    "ring_toss_crate@-0.5,-0.1 tin_can_teal@0,-0.1 ring_toss_crate@0.5,-0.1 ring_toss_crate@-0.5,0.5 ring_toss_crate@0.5,0.5",
    "fair_plank@0,-0.1= sandbag@-0.5,0.5! sandbag@0.5,0.5!",
    "plush_box@-0.5,-0.1 plush_box@0,-0.1 plush_box@0.5,-0.1 plush_box@-0.5,0.5 plush_box@0.5,0.5",
    "fair_plank@0,-0.1 tin_can_red@-0.5,0.5 tin_can_teal@0.5,0.5",
    "plush_box@-0.3,-0.1 plush_box@0.3,-0.1",
    "popcorn_bucket@0,-0.1",
], design="Two rows of prize boxes share a canopy. Drop the shelf and clear the crates supporting the stand.")

level(89, "rooftop_fair", "Shooting Gallery", count(18), 14, (8, 12), [
    "ring_toss_crate@-0.55 ring_toss_crate@0.55 tin_can_red@-0.14 tin_can_teal@0.14 popcorn_bucket@-0.5,0.55 lemonade_jug@0,0.55 popcorn_bucket@0.5,0.55",
    "fair_plank=",
    "sandbag@-0.5! sandbag@0.5! tin_can_teal@-0.14 tin_can_red@0.14",
    "sandbag@-0.5! sandbag@0.5!",
    "fair_plank=",
    "sandbag@-0.5! sandbag@0.5! tin_can_red@-0.14 tin_can_teal@0.14",
    "sandbag@-0.5! sandbag@0.5!",
    "fair_plank=",
    "tin_can_teal@-0.28 tin_can_red@0 tin_can_teal@0.28",
    "tin_can_red@-0.14 tin_can_teal@0.14",
    "tin_can_teal",
], design="Three plank galleries frame a can pyramid between sandbag pillars. Heavy balls on shots 7 and 9 can break the supports.",
   balls={7: "heavy", 9: "heavy"})

level(90, "rooftop_fair", "Midway Madness", count(16), 16, (9, 12), [
    "sandbag@-0.5,0.62! sandbag@0,0.62! sandbag@0.5,0.62! "
    "tin_can_red@-0.42,0.3 tin_can_teal@-0.14,0.3 tin_can_red@0.14,0.3 tin_can_teal@0.42,0.3 "
    "ring_toss_crate@-0.56,-0.35 ring_toss_crate@0,-0.35 ring_toss_crate@0.56,-0.35",
    "popcorn_bucket@-0.5,0.62 popcorn_bucket@0.5,0.62 fair_plank@0,-0.35",
    zs("sandbag@-0.5! lemonade_jug@0 sandbag@0.5!", -0.35),
    zs("popcorn_bucket@-0.5 popcorn_bucket@0.5", -0.35),
    zs("fair_plank=", -0.35),
    zs("soda_cup@-0.45 cotton_candy_tub@0 soda_cup@0.45", -0.35),
    zs("tin_can_red@-0.45 tin_can_teal@0 tin_can_red@0.45", -0.35),
], design="Milestone: a two-deck midway booth behind three sandbag bollards. Clear the drinks above and the low row of cans.")

level(91, "rooftop_fair", "Snow Cone Stand", ice(9), 12, (7, 9), [
    "ice_cube@-0.5,0.3 ice_cube@0,0.3 ice_cube@0.5,0.3 " + bags([-0.5, 0, 0.5], -0.62) + " ice_cube@-0.42,-0.25 ice_cube@0,-0.25 ice_cube@0.42,-0.25",
    "fair_plank@0,0.3 " + bags([-0.5, 0, 0.5], -0.62) + " ice_cube@-0.21,-0.25 ice_cube@0.21,-0.25",
    "ice_pillar@-0.5,0.3 soda_cup@-0.18,0.3 soda_cup@0.18,0.3 ice_pillar@0.5,0.3 ice_slab@0,-0.25",
    "soda_cup@0,-0.25",
], design="An ice-block counter and a stepped ice display sit against a double sandbag wall.")

level(92, "rooftop_fair", "Cotton Candy Clouds", percent(95), 14, (7, 10), merge(stacks([
    (-0.55, 0.0, ["ring_toss_crate", "sandbag!", "pretzel_box", "popcorn_bucket"]),
    (0.55, 0.0, ["ring_toss_crate", "sandbag!", "pretzel_box", "popcorn_bucket"]),
    (0.0, 0.5, ["sandbag!", "lemonade_jug"]),
    (-0.6, 0.55, ["soda_cup", "tin_can_teal"]),
    (0.6, 0.55, ["soda_cup", "tin_can_teal"]),
    (0.0, -0.5, ["ring_toss_crate", "plush_box", "tin_can_red"]),
]), [""] * 4 + ["fair_plank", "cotton_candy_tub@-0.5 cotton_candy_tub@0 cotton_candy_tub@0.5", "tin_can_red@-0.5 tin_can_teal@0 tin_can_red@0.5"]),
    design="Twin prize towers carry a canopy of cotton candy with cans perched on the tubs.")

level(93, "rooftop_fair", "Ring Toss", count(12), 14, (8, 11), stacks([
    (-0.55, 0.52, ["sandbag!", "cola_glass"]),
    (0.0, 0.52, ["sandbag!", "cola_glass"]),
    (0.55, 0.52, ["sandbag!", "cola_glass"]),
    (-0.56, 0.0, ["ring_toss_crate", "cola_glass"]),
    (0.0, 0.0, ["ring_toss_crate", "cola_glass"]),
    (0.56, 0.0, ["ring_toss_crate", "cola_glass"]),
    (-0.3, -0.5, ["ring_toss_crate", "popcorn_bucket", "cola_glass"]),
    (0.3, -0.5, ["ring_toss_crate", "popcorn_bucket", "cola_glass"]),
]), design="Three rows of ring-toss bottles stand on bulky crates. Heavy balls on shots five and seven move the remaining stands, with a burst between them.", balls={5: "heavy", 6: "burst", 7: "heavy"})

level(94, "rooftop_fair", "Knock 'Em Down", tagged(19, product_ids=CANS), 14, (9, 12), merge([
    bags([-0.5, 0, 0.5], 0.62) + " tin_can_red@-0.42,0.32 tin_can_teal@-0.14,0.32 tin_can_red@0.14,0.32 tin_can_teal@0.42,0.32 "
    "ring_toss_crate@-0.55,-0.3 ring_toss_crate@0.55,-0.3 tin_can_red@-0.14,-0.3 tin_can_teal@0.14,-0.3",
    "tin_can_teal@-0.5,0.62 tin_can_red@0,0.62 tin_can_teal@0.5,0.62 fair_plank@0,-0.3="],
    [""] * 2 + can_pyramid(-0.3, 4)),
    design="Clear the red and teal cans from the pyramid and the sheltered rows behind the sandbags.", balls={8: "burst", 10: "burst"})

level(95, "rooftop_fair", "Prize Booth", count(17), 15, (9, 12), [
    bags([-0.5, 0, 0.5], -0.62) + " ring_toss_crate@-0.6,-0.1 ring_toss_crate@0.6,-0.1 lemonade_jug@-0.17,-0.1 lemonade_jug@0.17,-0.1 " + bags([-0.5, 0.5], 0.55),
    bags([-0.5, 0, 0.5], -0.62) + " ring_toss_crate@-0.6,-0.1 ring_toss_crate@0.6,-0.1 tin_can_red@-0.17,-0.1 tin_can_teal@0.17,-0.1 plush_box@-0.5,0.55 plush_box@0.5,0.55",
    "fair_plank@0,-0.1=",
    "popcorn_bucket@-0.5,-0.1 popcorn_bucket@0,-0.1 popcorn_bucket@0.5,-0.1",
    "fair_plank@0,-0.1",
    "soda_cup@-0.45,-0.1 cotton_candy_tub@0,-0.1 soda_cup@0.45,-0.1",
], design="Dismantle the double-deck concession booth between sandbag walls and prize pedestals. Heavy balls on shots seven and nine shift the crate supports.", balls={7: "heavy", 9: "heavy"})

level(96, "rooftop_fair", "Grandstand", percent(95), 15, (9, 13), stacks([
    (-0.55, 0.55, ["sandbag!", "popcorn_bucket", "tin_can_red"]),
    (0.0, 0.55, ["sandbag!", "popcorn_bucket", "tin_can_red"]),
    (0.55, 0.55, ["sandbag!", "popcorn_bucket", "tin_can_red"]),
    (-0.56, 0.05, ["ring_toss_crate", "soda_cup", "tin_can_teal"]),
    (0.0, 0.05, ["ring_toss_crate", "soda_cup", "tin_can_teal"]),
    (0.56, 0.05, ["ring_toss_crate", "soda_cup", "tin_can_teal"]),
    (-0.3, -0.45, ["ring_toss_crate", "sandbag!", "pretzel_box", "cotton_candy_tub"]),
    (0.3, -0.45, ["ring_toss_crate", "sandbag!", "pretzel_box", "cotton_candy_tub"]),
]), design="Three rising rows of grandstand seats, with tin cans on the two lower rows. A burst ball on shot eight clears the stands.", balls={8: "burst"})

level(97, "rooftop_fair", "High Striker", count(15), 15, (9, 12), stacks([
    (0.0, -0.1, ["ring_toss_crate", "sandbag!", "ring_toss_crate", "sandbag!", "ring_toss_crate", "sandbag!", "ring_toss_crate", "lemonade_jug"]),
    (-0.6, 0.4, ["sandbag!", "popcorn_bucket", "tin_can_red"]),
    (0.6, 0.4, ["sandbag!", "popcorn_bucket", "tin_can_red"]),
    (-0.58, -0.5, ["ring_toss_crate", "plush_box"]),
    (0.58, -0.5, ["ring_toss_crate", "plush_box"]),
    (-0.6, 0.0, ["ring_toss_crate"]),
    (0.6, 0.0, ["ring_toss_crate"]),
    (0.0, 0.50, ["ring_toss_crate"]),
    (0.0, -0.63, ["ring_toss_crate"]),
]), design="A striped high-striker column between four prize stands.", balls={2: "heavy", 5: "heavy", 8: "heavy"})

level(98, "rooftop_fair", "Prize Vault", tagged(12, product_ids=prizes), 15, (11, 14), stacks([
    (-0.56, 0.1, ["ring_toss_crate", "sandbag!", "plush_box"]),
    (0.0, 0.1, ["ring_toss_crate", "sandbag!", "plush_box"]),
    (0.56, 0.1, ["ring_toss_crate", "sandbag!", "plush_box"]),
    (-0.3, 0.6, ["sandbag!", "plush_box"]),
    (0.3, 0.6, ["sandbag!", "plush_box"]),
    (-0.3, -0.45, ["sandbag!", "sandbag!", "ring_toss_crate", "plush_box"]),
    (0.3, -0.45, ["sandbag!", "sandbag!", "ring_toss_crate", "plush_box"]),
]), design="Crates and plush prizes stand at different heights behind sandbag pedestals.")

level(99, "rooftop_fair", "Clean Sweep", percent(95), 16, (11, 14), merge([
    "ring_toss_crate@-0.55,0.4 tin_can_teal@0,0.4 ring_toss_crate@0.55,0.4 ring_toss_crate@-0.55,-0.35 lemonade_jug@0,-0.35 ring_toss_crate@0.55,-0.35",
    "fair_plank@0,0.4= ring_toss_crate@-0.55,-0.35 tin_can_red@0,-0.35 ring_toss_crate@0.55,-0.35"],
    [""] * 2 + can_pyramid(0.4, 3),
    [""] * 2 + ["fair_plank@0,-0.35=", zs("popcorn_bucket@-0.5 popcorn_bucket@0 popcorn_bucket@0.5", -0.35),
                zs("tin_can_teal@-0.5 tin_can_red@0 tin_can_teal@0.5", -0.35)]),
    design="Clear both gallery shelves, including the tin-can pyramid.")

level(100, "rooftop_fair", "Rooftop Fair Finale", count(26), 19, (11, 16), merge([
    bags([-0.5, 0, 0.5], 0.62) + " tin_can_red@-0.42,0.3 tin_can_teal@-0.14,0.3 tin_can_red@0.14,0.3 tin_can_teal@0.42,0.3 "
    "soda_cup@-0.85,0.1 soda_cup@0.85,0.1",
    "popcorn_bucket@-0.5,0.62 lemonade_jug@0,0.62 popcorn_bucket@0.5,0.62"],
    rows(canopy_z, [
        "ring_toss_crate@-0.56 ring_toss_crate@0 ring_toss_crate@0.56",
        "fair_plank",
        "ring_toss_crate@-0.45 tin_can_teal@0 ring_toss_crate@0.45",
        "fair_plank=",
        "sandbag@-0.5! popcorn_bucket@0 sandbag@0.5!",
        "plush_box@-0.5 plush_box@0.5",
        "fair_plank="]) + can_pyramid(canopy_z, 3)),
    design="Final midway booth: topple the canopy, then clear the wing stalls and the front gallery.", balls={4: "heavy", 7: "burst", 10: "heavy"})

# ========================================================= ALPINE RETURN 101-120 ====

level(101, "alpine", "Alpine Supply Run", percent(90), 12, (6, 9), [
    "milk_carton@-0.510,-0.10 cookie_box@0.000,-0.10 milk_carton@0.510,-0.10",
    "apple_can@0.000,-0.10",
    "ice_cube@0.230,0.55 apple_can@-0.180,0.55 wood_crate_small@-0.670,0.55",
    "juice_carton@-0.500,-0.56! jam_red@0.000,-0.56! milk_carton@0.500,-0.56!",
    "cookie_box@-0.500,-0.56! milk_carton@0.000,-0.56! milk_carton@0.500,-0.56!",
    "cookie_box@-0.500,-0.56! cookie_box@0.000,-0.56! cookie_box@0.500,-0.56!",
    "juice_carton@-0.500,-0.56! milk_carton@0.000,-0.56! cookie_box@0.500,-0.56!",
    "juice_carton@-0.500,-0.56 cookie_box@0.000,-0.56 cookie_box@0.500,-0.56",
    "jam_red@0.66,0.55",
], design="A supply delivery opens the Alpine return. Clear the counted goods across the front and back rows.")

level(102, "alpine", "Alpine Cargo Tiers",
      tagged(10, product_ids=["soda_blue", "apple_can", "jam_red", "jam_orange"]),
      12, (6, 9), [
    'soda_blue@-0.506,0.04 soda_blue@0.000,0.04 soda_blue@0.506,0.04',
    'apple_can@-0.10,0.90 cola_glass@0.000,0.04 apple_can@0.506,0.04',
    'apple_can@0.660,0.55',
    'jam_orange@-0.600,-0.67! ice_cube@-0.200,-0.67! soda_blue@0.200,-0.67! apple_can@0.600,-0.67!',
    'soda_blue@-0.600,-0.67! apple_can@-0.200,-0.67! soda_blue@0.200,-0.67! apple_can@0.600,-0.67!',
    'apple_can@-0.600,-0.67! soda_blue@-0.200,-0.67! apple_can@0.200,-0.67! apple_can@0.600,-0.67!',
    'soda_blue@-0.600,-0.67! soda_blue@-0.200,-0.67! apple_can@0.200,-0.67! apple_can@0.600,-0.67!',
    'soda_blue@-0.600,-0.67 soda_blue@-0.200,-0.67 soda_blue@0.200,-0.67 soda_blue@0.600,-0.67',
    'soda_blue@-0.66,0.55',
], design='Clear the tagged cargo from low ice masts, rear stacks, and the isolated front target.')

level(103, "alpine", "Switchback Ice", ice(13), 10, (5, 8), [
    "ice_cube@-0.60,0.50 milk_carton@0.60,0.50 wood_crate_small@-0.73,-0.01 "
    "ice_cube@0.73,-0.01 milk_carton@-0.32,-0.56 ice_pillar@0.32,-0.56",
    "ice_cube@-0.60,0.50 ice_pillar@0.60,0.50 ice_pillar@-0.73,-0.01 "
    "ice_cube@0.73,-0.01 ice_cube@-0.32,-0.56 ice_pillar@0.32,-0.56",
    "ice_pillar@-0.60,0.50 ice_cube@-0.73,-0.01 ice_pillar@0.73,-0.01 "
    "ice_pillar@-0.32,-0.56 ice_cube@0.32,-0.56",
    "jam_orange@-0.73,-0.01 jam_red@-0.32,-0.56",
], design="Six staggered ice stacks climb from the front rim toward the rear. Break thirteen ice pieces through the jam-topped stands and their ice bases.")

level(104, "alpine", "Freight Under Ice", count(12), 12, (6, 9), [
    "ice_slab@-0.400,0.04 ice_slab@0.400,0.04",
    "apple_can@-0.400,0.04 jam_orange@0.400,0.04",
    "jam_red@-0.400,0.04 cookie_box@0.400,0.04",
    "jam_red@-0.670,0.55",
    "jam_orange@-0.600,-0.67! ice_cube@-0.200,-0.67! juice_carton@0.200,-0.67! jam_orange@0.600,-0.67!",
    "ice_pillar@-0.600,-0.67! cola_glass@-0.200,-0.67! cola_glass@0.200,-0.67! ice_cube@0.600,-0.67!",
    "ice_pillar@-0.600,-0.67! ice_pillar@-0.200,-0.67! ice_cube@0.200,-0.67! soda_blue@0.600,-0.67!",
    "juice_carton@-0.600,-0.67! milk_carton@-0.200,-0.67! ice_cube@0.200,-0.67! jam_orange@0.600,-0.67!",
    "cola_glass@-0.600,-0.67 jam_red@-0.200,-0.67 jam_orange@0.200,-0.67 juice_carton@0.600,-0.67",
    "jam_red@0.66,0.55 jam_red@0.00,0.76",
], design="Clear the Alpine freight terraces. The front ice deck and deep rear racks reward clearing separate lanes.")

level(105, "alpine", "Glacier Gate", tagged(9, product_ids=["jam_orange", "jam_red", "apple_can", "soda_blue"]), 14, (7, 10), [
    "ice_cube@-0.638,0.04 ice_cube@-0.213,0.04 ice_cube@0.213,0.04 ice_cube@0.638,0.04",
    "ice_beam@0.000,0.04",
    "ice_pillar@-0.638,0.04 ice_cube@-0.213,0.04 ice_pillar@0.213,0.04 ice_pillar@0.638,0.04",
    "ice_pillar@-0.638,0.04 jam_orange@-0.213,0.04 ice_pillar@0.213,0.04 jam_red@0.638,0.04",
    "jam_red@-0.670,0.55 jam_red@0.230,0.55 ice_cube@-0.180,0.55",
    "soda_blue@-0.600,-0.67! ice_pillar@-0.200,-0.67! milk_carton@0.200,-0.67! jam_orange@0.600,-0.67!",
    "ice_pillar@-0.600,-0.67! ice_cube@-0.200,-0.67! ice_cube@0.200,-0.67! ice_pillar@0.600,-0.67!",
    "ice_pillar@-0.600,-0.67! ice_pillar@-0.200,-0.67! ice_pillar@0.200,-0.67! ice_cube@0.600,-0.67!",
    "ice_pillar@-0.600,-0.67! ice_pillar@-0.200,-0.67! ice_pillar@0.200,-0.67! ice_pillar@0.600,-0.67!",
    "jam_orange@-0.600,-0.67 jam_orange@-0.200,-0.67 jam_orange@0.200,-0.67 jam_orange@0.600,-0.67",
    "jam_orange@0.66,0.55",
], design="Break the ice gate, then clear the counted freight on either side while the rear racks stay in play.")

level(106, "alpine", "Freight Relay", count(12), 12, (5, 8), [
    "cookie_box@-0.42,0.65 juice_carton@0.00,0.65 cookie_box@0.42,0.65",
    "wood_crate_small@-0.64,0.26! milk_carton@-0.20,0.25 "
    "juice_carton@0.21,0.27 jam_orange@0.64,0.24",
    "soda_blue@-0.64,-0.17! juice_carton@-0.23,-0.16! "
    "milk_carton@0.21,-0.15! wood_crate_small@0.65,-0.17!",
    "milk_carton@-0.48,-0.57! soda_blue@-0.02,-0.56! juice_carton@0.43,-0.58!",
    "jam_red@-0.64,0.26 apple_can@0.65,-0.17 "
    "soda_blue@-0.48,-0.57 soda_blue@0.43,-0.58",
    "soda_blue@-0.64,-0.17 soda_blue@-0.23,-0.16 "
    "jam_red@0.21,-0.15 jam_orange@-0.02,-0.56",
], design="Clear the offset freight rows and the cargo on the two crate posts. A heavy ball arrives on shot four.",
      balls={4: "heavy"})

level(107, "alpine", "Keep the Crate", count(7), 9, (5, 7), [
    "soda_blue@-0.60,0.16 apple_can@0.60,0.16 "
    "milk_carton@-0.46,-0.52 soda_blue@0.46,-0.52 wood_crate_small@0,0.72!^",
    "apple_can@-0.60,0.16 jam_orange@0.60,0.16 "
    "soda_blue@-0.46,-0.52 jam_orange@0.46,-0.52",
], design="Clear seven cargo pieces from the four short stacks. Keep the front-center wooden crate on the table.")

level(108, "alpine", "Snowline Circuit", count(14), 12, (6, 9), [
    "ice_cube@-0.44,0.49 cookie_box@0.43,0.50 jam_red@0.00,0.72",
    "milk_carton@-0.73,-0.03 wood_crate_small@0.68,-0.08/25",
    "ice_pillar@-0.24,-0.57 wood_crate_small@0.16,-0.55",
    "jam_orange@-0.44,0.49 milk_carton@0.43,0.50 "
    "cola_glass@-0.73,-0.03 jam_orange@0.68,-0.08 "
    "jam_red@-0.24,-0.57 cola_glass@0.16,-0.55",
    "apple_can@-0.44,0.49 soda_lime@0.43,0.50 apple_can@0.16,-0.55",
], design="Clear fourteen products around an open ring. A turned crate carries the low orange jam stand on the right, and taller stacks mark the front and back.")

level(109, "alpine", "Switchback Depot", percent(94), 14, (7, 10), [
    "wood_crate_small@-0.58,-0.48/10! wood_crate_small@0.52,-0.50/-12! ice_cube@-0.03,-0.69!",
    "wood_crate_small@-0.53,0.13/-14! ice_cube@0.04,-0.01! wood_crate_small@0.54,0.20/16!",
    "jam_red@-0.05,0.63 soda_lime@0.43,0.64",
    "cookie_pack@-0.58,-0.48/10 cookie_pack@0.52,-0.50/-12 peanut_tin@-0.03,-0.69",
    "milk_carton@-0.53,0.13/-14 soda_blue@0.04,-0.01 cracker_box@0.54,0.20/16",
    "cola_glass@-0.74,-0.45 apple_can@-0.42,-0.51 apple_can@0.36,-0.53 cola_glass@0.68,-0.47",
    "jam_orange@-0.03,-0.69 jam_red@-0.53,0.13 orange_bottle@0.04,-0.01 jam_blue@0.54,0.20",
    "chips_tube@-0.74,-0.45 jam_red@0.68,-0.47",
], design="Clear the staggered shelves and freight stacks. The gaps between the front stacks give you angles into the rear shelves.")

level(110, "alpine", "Summit Sorting Deck", count(13), 13, (6, 9), [
    "ice_beam@-0.42,0.06/90! wood_crate_long@0.42,-0.10/90! "
    "soda_blue@0,-0.64 jam_orange@0,0.65 "
    "soda_blue@-0.81,-0.25 apple_can@-0.81,0.25 "
    "apple_can@0.80,-0.27 jam_red@0.80,0.25",
    "jam_red@-0.42,-0.30 soda_blue@-0.42,0.06 apple_can@-0.42,0.43 "
    "soda_blue@0.42,-0.44 cola_glass@0.42,-0.10 jam_orange@0.42,0.24",
    "apple_can@-0.42,-0.30 jam_orange@-0.42,0.43 apple_can@0.42,-0.44",
], design="Two sorting racks flank an open center lane: a low ice rail and a raised timber rack. "
          "Clear the cylindrical cargo as the table turns between shots.", turn_step_degrees=45)

level(111, "alpine", "Ice Bench Junction", ice(8), 11, (5, 8), [
    "wood_crate_small@-0.48,-0.372/9 wood_crate_small@0.38,-0.508/9 "
    "ice_slab@-0.32,0.34 ice_cube@0.38,0.49 ice_pillar@0.63,0.02",
    "ice_beam@-0.05,-0.44/9 ice_cube@-0.54,0.34 ice_cube@-0.10,0.34",
    "ice_cube@-0.50,-0.369/9 ice_cube@-0.05,-0.44/9 ice_cube@0.40,-0.511/9",
], design="Break the long raised ice seat or knock out its supports. Clear the lower bench and the separate ice pieces on the right.")

level(112, "alpine", "Signal Flare", count(11), 10, (5, 7), [
    "juice_carton@-0.60,0.06 apple_can@-0.18,0.06 "
    "milk_carton@-0.56,-0.48 soda_blue@-0.13,-0.48 wood_crate_small@0.68,0.43",
    "jam_red@-0.60,0.06 juice_carton@-0.18,0.06 "
    "apple_can@-0.56,-0.48 jam_orange@-0.13,-0.48 apple_can@0.68,0.43",
    "soda_blue@-0.56,-0.48 jam_red@0.68,0.43",
], design="Clear the clustered freight and the isolated right-hand stack. The second shot is a burst ball.",
      balls={2: "burst"})

level(113, "alpine", "Switchback Screen", count(10), 12, (6, 9), [
    "wood_crate_long@-0.09,0.12! "
    "apple_can@0.68,0.47 jam_red@-0.65,0.55 "
    "soda_blue@-0.52,-0.30 jam_orange@-0.15,-0.33 apple_can@0.24,-0.37 "
    "jam_red@-0.40,-0.70 soda_blue@-0.03,-0.74 apple_can@0.36,-0.68",
    "wood_crate_long@-0.09,0.12! "
    "jam_orange@0.68,0.47 soda_blue@-0.65,0.55 "
    "soda_blue@-0.40,-0.70 jam_red@0.36,-0.68",
], design="Two exposed stands flank a timber screen. A quarter turn brings the cargo behind it into side lanes.",
      turn_step_degrees=90)

level(114, "alpine", "Jam Switchyard", tagged(6, product_ids=["jam_orange"]), 10, (6, 8), [
    "wood_crate_long@0.00,-0.04/75! ice_pillar@-0.53,0.22! ice_pillar@0.53,0.22!",
    "jam_orange@-0.55,0.63 jam_orange@0.55,0.63 jam_orange@0.00,0.77",
    "jam_orange@-0.79,-0.13 jam_orange@0.79,-0.13",
    "wood_crate_small@-0.53,-0.61! wood_crate_small@0.53,-0.59!",
    "jam_orange@-0.53,-0.61 jam_orange@0.53,-0.59",
    "peanut_tin@0.00,-0.04!",
], design="Clear six orange jars around the oak divider. The front jars are exposed, but the rear jars have separate approach lanes.")

level(115, "alpine", "Guard the Signal", count(19), 13, (6, 9), [
    "ice_cube@-0.48,0.43 ice_cube@-0.48,-0.43",
    "ice_beam@-0.48,0/90",
    "apple_can@-0.48,0.43 milk_carton@-0.48,0.00 soda_blue@-0.48,-0.43",
    "jam_red@-0.48,0.43 jam_orange@-0.48,0.00 apple_can@-0.48,-0.43",
    "soda_lime@-0.48,0.43 apple_can@-0.48,0.00 jam_blue@-0.48,-0.43",
    "cookie_box@0.09,0.01 jam_red@0.01,0.66 jam_orange@0.01,-0.61",
    "soda_blue@0.09,0.01 apple_can@0.01,-0.61",
    "cola_glass@0.57,0.50^ wood_crate_small@0.69,-0.08 apple_can@0.48,-0.56",
    "soda_blue@0.69,-0.08 jam_red@0.48,-0.56",
    "jam_orange@0.69,-0.08",
], design="Keep the marked cola bottle at the right edge. Clear the long ice shelf and take the right cargo from above the bottle.")

level(116, "alpine", "Side Door Freight", percent(90), 13, (6, 9), [
    "ice_cube@-0.64,0.36! ice_cube@0.21,0.21! jam_red@0.62,0.46 "
    "wood_crate_small@-0.58,-0.43! ice_slab@0.25,-0.43/-6! soda_blue@0.76,0.10",
    "ice_beam@-0.20,0.285/10 "
    "milk_carton@-0.58,-0.43 cola_glass@0.04,-0.452 juice_carton@0.46,-0.408",
    "milk_carton@-0.64,0.363 soda_blue@-0.20,0.285 cookie_box@0.25,0.206/10 "
    "soda_blue@-0.58,-0.43 jam_red@0.04,-0.452 apple_can@0.46,-0.408",
    "apple_can@-0.64,0.363 jam_orange@-0.20,0.285 soda_blue@0.25,0.206",
    "jam_red@-0.20,0.285",
], design="A diagonal ice canopy spans the near lane. Clear its cargo and use the exposed right-hand entrance to reach the rear pallet.")

level(117, "alpine", "Echo Pass", count(14), 12, (7, 9), [
    "wood_crate_small@-0.60,0.42/18 ice_cube@0.60,0.43 "
    "peanut_tin@-0.46,-0.01 wood_crate_small@0.46,-0.03/-20 "
    "ice_cube@-0.46,-0.52 wood_crate_small@0.46,-0.52/10 soda_blue@0,-0.70",
    "jam_red@-0.60,0.42 milk_carton@0.60,0.43 "
    "apple_can@-0.46,-0.01 juice_carton@0.46,-0.03 "
    "milk_carton@-0.46,-0.52 apple_can@0.46,-0.52 jam_orange@0,-0.70",
    "soda_blue@-0.46,-0.52 cookie_box@0.46,-0.52",
], design="Clear fourteen products around the open channel. A bounce ball arrives on shot three.",
      balls={3: "bounce"})

level(118, "alpine", "Ice Causeway", ice(14), 12, (6, 9), [
    "ice_cube@-0.03,0.46 ice_cube@0.27,-0.46",
    "ice_pillar@-0.67,0.37 ice_pillar@-0.62,-0.44 ice_pillar@0.74,0.34 ice_pillar@0.72,-0.41",
    "ice_beam@0.12,0/72",
    "ice_cube@-0.025,0.445 ice_pillar@0.12,0.00 ice_cube@0.265,-0.445",
    "ice_cube@-0.67,0.37 ice_cube@-0.62,-0.44 ice_cube@0.74,0.34 jam_red@0.72,-0.41",
    "ice_pillar@-0.025,0.445 ice_cube@0.12,0.00 jam_blue@0.265,-0.445",
], design="The ice causeway runs from front to back. Knock out a footing or break the span, then clear the separate ice towers on both flanks.")

level(119, "alpine", "Lime Freight Ramp", tagged(9, product_ids=["soda_lime"]), 12, (6, 9), [
    "wood_crate_long@0.02,-0.48! wood_crate@-0.50,0.38! wood_crate_small@0.43,0.25!",
    "wood_crate_long@0.02,-0.48!",
    "soda_lime@-0.36,-0.48 soda_lime@-0.03,-0.48 soda_lime@0.30,-0.48",
    "soda_lime@-0.60,0.38 soda_lime@-0.29,0.38 soda_lime@0.43,0.25",
    "soda_lime@-0.78,-0.10 soda_lime@0.76,-0.11 soda_lime@0.02,0.73 soda_lime@0.58,0.70",
], design="Clear nine lime cans from the rear freight ramp, the lower loading blocks, and the open edges.")

level(120, "alpine", "Summit Exchange", count(29), 15, (6, 9), [
    "wood_crate_long@0.00,0.02/90! "
    "wood_crate_small@-0.65,0.445 ice_cube@0.59,0.49 "
    "ice_cube@-0.55,-0.50 wood_crate_small@0.58,-0.54 "
    "jam_red@0.00,0.76 apple_can@0.00,-0.74 "
    "jam_orange@-0.81,0.02 jam_red@0.81,-0.03",
    "ice_beam@0.00,0.02! "
    "soda_blue@-0.65,0.445 jam_orange@0.59,0.49 "
    "apple_can@-0.55,-0.50 jam_red@0.58,-0.54 "
    "apple_can@0.00,0.76 soda_blue@0.00,-0.74",
    "jam_red@-0.46,0.02 soda_blue@0.00,0.02 jam_orange@0.46,0.02 "
    "jam_orange@-0.65,0.445 soda_blue@0.59,0.49 "
    "soda_blue@-0.55,-0.50 apple_can@0.58,-0.54 "
    "jam_orange@0.00,0.76 soda_blue@0.00,-0.74",
    "apple_can@-0.46,0.02 jam_red@0.00,0.02 apple_can@0.46,0.02 "
    "soda_blue@-0.65,0.445 jam_red@0.59,0.49 "
    "jam_red@-0.55,-0.50 soda_blue@0.58,-0.54",
], design="A cross-shaped transfer rack separates four staggered freight stands and two end stacks. "
          "Clear the cargo around the turning deck. A heavy ball arrives on shot four.",
      balls={4: "heavy"}, turn_step_degrees=45)


# ============================================================ SECOND SHIFT 121–125 ====

level(121, "candy_works", "Pastry Counter", {"type": "remove_count", "required": 8}, 11, (6, 8), [
    "cupcake_tray@-0.55,0.42 gumball_jar@0.59,0.40 choco_stack@0,-0.13 gummy_tub@0.64,-0.35 "
    "lollipop_box@-0.62,-0.37 toffee_tin@0,-0.65",
    "cupcake_tray@0,-0.13 macaron_stack@0.64,-0.35 macaron_stack@-0.62,-0.37 golden_candy@0,-0.65",
    "lollipop_box@0,-0.13",
], design="Start with the front cupcake tray or gumball jar, then clear the raised pastry display.")

level(122, "candy_works", "Counter Check", {"type": "remove_tagged", "required": 3, "product_ids": ["gumball_jar", "macaron_stack"]}, 6, (4, 5), [
    "lollipop_box@-0.39,0.48! gumball_jar@0.62,0.53 macaron_stack@-0.47,-0.66 gumball_jar@-0.08,-0.78 "
    "choco_stack@0.56,-0.36!",
    "macaron_stack@0.56,-0.36",
], design="Clear three jars or macaron stacks. Score on the open side, or knock the lollipop box out "
          "of the aisle.")

level(123, "candy_works", "Cooling Loop", {"type": "break_ice", "required": 7}, 11, (5, 8), [
    "ice_cube@-0.53,0.45 ice_pillar@0.54,0.44 ice_pillar@-0.64,-0.45 ice_slab@0.43,-0.32 "
    "iron_weight@-0.20,-0.52! iron_weight@0.04,0.22! marshmallow_block@0.02,0.68!",
    "ice_cube@-0.53,0.45 ice_cube@0.54,0.44 ice_cube@-0.64,-0.45 ice_cube@0.50,-0.32 "
    "lollipop_box@0.04,0.22!",
], design="Clear seven pieces from the factory cooling ring. A quarter-turn after each settled shot "
          "brings a different station to the cannon. Pick an exposed ice stack or the low slab "
          "instead of chasing it through the packaging in front.",
      turn_step_degrees=90)

level(124, "candy_works", "Tray Service", {"type": "remove_count", "required": 8}, 11, (6, 8), [
    "candy_apple_tray@0.04,0.61!^ toffee_tin@-0.64,0.24 marshmallow_block@-0.52,-0.31 gummy_tub@0.65,0.31 "
    "toffee_tin@0.53,-0.36 choco_stack@0.08,0.15",
    "lollipop_box@-0.64,0.24/90 macaron_stack@-0.52,-0.31 gumball_jar@0.53,-0.36",
    "gumball_jar@-0.52,-0.31",
], design="Keep the candy apple tray on the table. Clear the sweets from both sides, and leave the "
          "chocolate behind the tray if you have enough.")

level(125, "candy_works", "Gold Sieve", {"type": "remove_tagged", "tags": ["golden"], "required": 4}, 7, (4, 6), [
    "iron_weight@-0.34,-0.15! golden_candy@-0.23,0.68 golden_candy@0.58,0.47/90 "
    "golden_candy@-0.70,-0.43/90 golden_candy@0.11,-0.73/90 jelly_block@0.68,-0.36!",
    "jelly_block@0.68,-0.36!",
    "jelly_block@0.68,-0.36!",
    "golden_candy@0.68,-0.36/90",
], design="Two loose sweets lead into a low diagonal fan. On the third shot, use the Burst at the "
          "metal hub to try sweeping the two rear sweets outward. A tall right-hand jelly plinth "
          "leaves a direct alternate.",
      balls={3: "burst"})


# ============================================================ SECOND SHIFT 126–130 ====

level(126, "candy_works", "Packing Rail", percent(85), 11, (6, 8), [
    "wood_crate_small@-0.305,0.305 peanut_tin@0.305,-0.305 gummy_tub@0.76,0.40 macaron_stack@-0.72,-0.46",
    "candy_cane_beam@0,0/45",
    "macaron_stack@-0.245,0.245 peanut_tin@0,0 macaron_stack@0.245,-0.245",
    "peanut_tin@0.245,-0.245",
], design="Clear the sweets from the diagonal candy cane. Aim at the exposed end or take the easy "
          "pieces on the tabletop first.")

level(127, "candy_works", "Gummy Courtyard", {"type": "remove_tagged", "required": 2, "product_ids": ["gummy_tub"]}, 6, (3, 4), [
    "lollipop_box@-0.32,0.43! choco_stack@0.59,0.17! toffee_tin@-0.34,-0.68! cupcake_tray@0.40,-0.63! "
    "gummy_tub@-0.77,-0.27 gummy_tub@0.62,0.56 marshmallow_block@0.01,-0.22!",
    "gummy_tub@0.01,-0.22",
], design="Knock any two green tubs off the table. Shoot through the open courtyard at the raised tub, "
          "or work around the outer edges.")

level(128, "candy_works", "Jar Rack", {"type": "remove_tagged", "required": 3, "product_ids": ["gumball_jar", "jam_red"]}, 8, (4, 6), [
    "iron_weight@-0.25,-0.36! jam_red@-0.17,0.65 gumball_jar@0.65,0.13 lollipop_box@0.35,-0.63! "
    "toffee_tin@-0.74,0.16!",
    "gumball_jar@-0.25,-0.36",
    "choco_stack@-0.25,-0.36!",
    "jam_red@-0.25,-0.36",
], design="Clear any three jars. Start low for a separate credit, or hit the jar holding up the taller "
          "rack.")

level(129, "candy_works", "Counter Carom", count(4), 6, (3, 5), [
    "iron_weight@0.25,-0.37/-30! gumball_jar@-0.55,0.23 gummy_tub@0.45,0.66 lollipop_box@-0.24,-0.72 "
    "macaron_stack@0.80,-0.23",
], design="Open on the front-right tub. On shot two, use the Bounce at the angled iron guide to try "
          "reaching the jar on its return path, or take the open jar or macaron directly. Clear all four "
          "sweets.",
      balls={2: "bounce"})

level(130, "candy_works", "Dispatch Hall", count(15), 13, (8, 10), [
    "cupcake_tray@-0.58,0.42 gumball_jar@-0.04,0.77 gummy_tub@0.55,0.49 toffee_tin@0.75,-0.01 "
    "lollipop_box@0.49,-0.46 toffee_tin@-0.26,-0.34 gummy_tub@-0.73,-0.25 choco_stack@0.02,-0.76",
    "macaron_stack@0.75,-0.01 gumball_jar@0.49,-0.46 lollipop_box@-0.26,-0.34 cupcake_tray@-0.73,-0.25/90 "
    "marshmallow_block@0.02,-0.76",
    "gummy_tub@-0.26,-0.34 gumball_jar@0.02,-0.76",
    "macaron_stack@-0.26,-0.34",
    "cupcake_tray@-0.26,-0.34",
], design="A high packing stack overlooks the lower round jars and the open loading edge. Clear fifteen "
          "sweets across the table.")


# ============================================================ SECOND SHIFT 131–135 ====

level(131, "candy_works", "Freezer Break", {"type": "break_ice", "required": 3}, 7, (4, 5), [
    "ice_slab@-0.35,0.41~ ice_pillar:sz@0.63,0.40 ice_cube@-0.49,-0.43 ice_cube@0.18,-0.43 "
    "marshmallow_block@0.65,-0.40!",
    "ice_cube@0.18,-0.43",
], design="Clear three ice pieces. Open with the cracked floor slab or knock at the raised cube pair.")

level(132, "candy_works", "Jelly Stair", {"type": "remove_tagged", "required": 3, "product_ids": ["lollipop_box"]}, 8, (4, 6), [
    "jelly_block@-0.53,-0.32! marshmallow_block@0.16,-0.50! lollipop_box@0.60,0.38 toffee_tin@-0.12,0.67!",
    "jelly_block@-0.49,-0.32! lollipop_box@0.16,-0.50",
    "cupcake_tray@-0.44,-0.32!",
    "lollipop_box@-0.41,-0.32",
    "lollipop_box@-0.41,-0.32",
], design="Clear three purple lollipop boxes. Try the high boxes, the exposed jelly step, or either "
          "lower box.")

level(133, "candy_works", "Rear Window", {"type": "remove_tagged", "required": 2, "product_ids": ["macaron_stack"]}, 7, (4, 6), [
    "iron_weight@0.05,-0.56! macaron_stack@-0.61,0.55 gummy_tub@0.48,0.60! macaron_stack@0.75,-0.10 "
    "lollipop_box@0.40,-0.65/90!",
    "jelly_block@0.05,-0.56! macaron_stack@0.40,-0.65",
    "gumball_jar@0.05,-0.56^",
], design="Keep the glass jar on the rear pedestal. Take two macarons with separated left and right "
          "lines, or use the front tub to try sweeping the lower right lane. The raised spare sits "
          "beside the jar.")

level(134, "candy_works", "Angle Gauge", percent(80), 12, (6, 8), [
    "iron_weight@-0.20,0.0/20! iron_weight@0.39,-0.35/-30! toffee_tin@-0.70,0.35 gummy_tub@-0.69,-0.18 "
    "gumball_jar@-0.46,-0.60 lollipop_box@0.62,0.34/10 macaron_stack@0.82,-0.22 gummy_tub@0.19,0.56 "
    "macaron_stack@-0.19,0.64 macaron_stack@0.04,-0.80",
    "macaron_stack@-0.70,0.35 gumball_jar@0.62,0.34",
], design="Two diagonal iron guides divide the floor into staggered lanes. Each settled shot turns the "
          "table by 45 degrees. Clear most of the packing line and choose which two sweets to leave "
          "behind the guides.",
      turn_step_degrees=45)

level(135, "candy_works", "Parcel Press", count(4), 7, (5, 6), [
    "wood_crate_long@0,-0.44 wood_crate@0.60,0.21 wood_crate_small@-0.58,0.25 candy_apple_tray@-0.18,0.68 "
    "gummy_tub@0.39,0.73",
], design="Move a loose sweet first, then try the Heavy ball directly on the long parcel at the back. "
          "Clear any four pieces, including at least two crates.",
      balls={2: "heavy"})


# ============================================================ SECOND SHIFT 136–140 ====

level(136, "candy_works", "Sample Counter", count(3), 6, (3, 5), [
    "toffee_tin@0.51,-0.48! choco_stack@-0.64,-0.11 cupcake_tray@-0.38,0.56 "
    "gummy_tub@0.33,0.49 gumball_jar@-0.10,-0.58",
    "macaron_stack@0.51,-0.48",
], design="Clear any three samples. Pick off the left chocolate and front tray, or try the raised "
          "macaron on the right. Two samples can stay.")

level(137, "candy_works", "Drop Shutter", count(4), 8, (5, 6), [
    "lollipop_box@-0.29,0.20! iron_weight@0.24,-0.09! gumball_jar@-0.50,-0.37 toffee_tin@0.64,0.46",
    "macaron_stack@-0.28,0.20 cupcake_tray@0.26,-0.09",
], design="Clear four packages. Try moving the purple box to drop the macaron above it and open "
          "the low line to the red jar, or take the macaron first.")

level(138, "candy_works", "Quality Hold", count(3), 7, (4, 6), [
    "iron_weight@-0.60,-0.28! toffee_tin@0.44,-0.15 golden_candy@0.67,-0.59/90!^ "
    "macaron_stack@-0.82,0.29 iron_weight@0.01,0.16!",
    "choco_stack@-0.60,-0.28 choco_stack@0.01,0.16",
], design="Keep the gold sample on the table and clear three of the four other goods. Use the "
          "two raised chocolate stacks, or try the low tin with the sample behind it.")

level(139, "candy_works", "Split Spread", tagged(4, ["macaron_stack", "gummy_tub"]), 8, (5, 6), [
    "lollipop_box@-0.35,0.49! candy_apple_tray@0.36,0.47! "
    "macaron_stack@-0.85,0.03 macaron_stack@-0.57,-0.23 macaron_stack@-0.37,-0.75 "
    "gummy_tub@0.83,0.02 gummy_tub@0.57,-0.26 gummy_tub@0.35,-0.74",
], design="Choose a side for the opening Burst. Try the purple package beside the pink macarons "
          "or the red tray beside the green tubs, then clear four sweets across the two sides.",
      balls={1: "burst"})

level(140, "candy_works", "Closing Bell", count(14), 12, (7, 9), [
    "gumball_jar@-0.62,0.50 cupcake_tray@-0.05,0.66 choco_stack@0.58,0.44 "
    "toffee_tin@-0.73,-0.03 iron_weight@-0.25,0.12/90! iron_weight@0.23,-0.10/90! "
    "gummy_tub@0.73,-0.08 lollipop_box@-0.57,-0.52 marshmallow_block@-0.07,-0.66 toffee_tin@0.52,-0.53",
    "macaron_stack@0.58,0.44 lollipop_box@-0.73,-0.03 macaron_stack@-0.25,0.12 "
    "lollipop_box@0.23,-0.10/90 golden_candy@-0.57,-0.52 gumball_jar@-0.07,-0.66 macaron_stack@0.52,-0.53",
], design="Clear fourteen sweets around two staggered iron gates. Take the exposed front goods, "
          "or work one side at a time through the raised shelves and rear stock.")

# =========================================================== ALPINE TRIALS 141-145 ====

level(141, "alpine", "Screen and Gap", count(2), 4, (2, 3), [
    "cola_glass@-0.43,0.6 jam_red@-0.6,-0.52 apple_can@0.57,-0.03",
], design="A tall front target can block the center line to a lower rear target. A spare sits clear of the paired lane.")
LEVELS[-1]["layout_status"] = "scratch layout statically validated by tools/gameplay/layout_tool.py"

level(142, "alpine", "Alpine lab 08", tagged(2, ["soda_blue", "apple_can", "jam_red", "jam_orange"]), 14, (7, 10), [
    "cookie_box@-0.524,0.04 cookie_box@0.524,0.04",
    "jam_red@-0.524,0.04",
    "cola_glass@-0.524,0.04",
    "juice_carton@-0.524,0.04",
    "cookie_box@-0.524,0.04 wood_crate_small@-0.18,0.55 jam_red@-0.67,0.55 apple_can@0.23,0.55 "
    "milk_carton@-0.6,-0.56! cookie_box@-0.2,-0.56! juice_carton@0.2,-0.56! milk_carton@0.6,-0.56!",
    "juice_carton@-0.6,-0.56! jam_orange@-0.2,-0.56! milk_carton@0.2,-0.56! juice_carton@0.6,-0.56!",
    "apple_can@-0.6,-0.56! milk_carton@-0.2,-0.56! juice_carton@0.2,-0.56! milk_carton@0.6,-0.56!",
    "milk_carton@-0.6,-0.56! apple_can@-0.2,-0.56! milk_carton@0.2,-0.56! milk_carton@0.6,-0.56!",
], design="M0 seed=138, slot=8, draw=263, base=pyramid, tiers=5, target=6")

level(143, "alpine", "Alpine lab 06", {"type": "remove_percent", "required": 11, "percent": 91}, 9, (6, 9), [
    "apple_can@-0.531,-0.24 apple_can@0,-0.24 jam_orange@0.531,-0.24",
    "jam_orange@-0.531,-0.24 ice_cube@0,-0.24 jam_red@0.531,-0.24 apple_can@-0.67,0.55 "
    "ice_cube@0.23,0.55 wood_crate_small@-0.18,0.55 jam_orange@-0.5,-0.67! jam_orange@0,-0.67! "
    "cookie_box@0.5,-0.67!",
    "juice_carton@-0.5,-0.67! cookie_box@0,-0.67! juice_carton@0.5,-0.67!",
    "cookie_box@-0.5,-0.67! juice_carton@0,-0.67! cola_glass@0.5,-0.67!",
    "ice_pillar@-0.5,-0.67! apple_can@0,-0.67! jam_orange@0.5,-0.67!",
    "cola_glass@-0.5,-0.67 soda_blue@0,-0.67 cookie_box@0.5,-0.67",
], design="M0 seed=124, slot=6, draw=104, base=masts, tiers=2, target=5, grammar=spread")

level(144, "alpine", "Trestle Break", ice(9), 11, (5, 8), [
    "ice_pillar@-0.54,0.04 ice_pillar@0.54,0.04",
    "ice_beam@0,0.04",
    "ice_cube@-0.34,0.04 ice_cube@0.34,0.04 ice_cube@-0.76,-0.39 ice_slab@0,-0.65 ice_cube@-0.3,0.64 "
    "ice_cube@0.3,0.64 ice_cube@0.76,-0.39",
    "cookie_box@0,0.04!",
], design="Break the loaded ice span through a support, then clear the low ice behind it and at the rim.")

level(145, "alpine", "Alpine lab 14", {"type": "remove_percent", "required": 16, "percent": 94}, 12, (6, 9), [
    "milk_carton@-0.574,0.04 cola_glass@-0.191,0.04 jam_orange@0.191,0.04 apple_can@0.574,0.04",
    "jam_red@-0.574,0.04 cola_glass@-0.191,0.04 cola_glass@0.191,0.04 cookie_box@0.574,0.04",
    "jam_red@-0.191,0.04 cola_glass@0.191,0.04 jam_orange@0.574,0.04",
    "jam_orange@-0.191,0.04 cola_glass@0.191,0.04 ice_pillar@0.574,0.04",
    "cola_glass@0.191,0.04 ice_pillar@0.574,0.04 apple_can@-0.67,0.55 soda_blue@-0.5,-0.45! "
    "cola_glass@0,-0.45! ice_pillar@0.5,-0.45!",
    "jam_orange@-0.5,-0.45! ice_cube@0,-0.45! cola_glass@0.5,-0.45!",
    "cola_glass@-0.5,-0.45! ice_pillar@0,-0.45! jam_orange@0.5,-0.45!",
    "cola_glass@-0.5,-0.45! cola_glass@0,-0.45! jam_orange@0.5,-0.45!",
    "ice_pillar@-0.5,-0.45! jam_red@0,-0.45! jam_red@0.5,-0.45!",
], design="M0 seed=104, slot=14, draw=19, base=steps, tiers=5, target=5", turn_step_degrees=45)

level(146, "alpine", "Clear Corner", count(2), 4, (2, 3), [
    "cookie_box@0.11,0.34 jam_red@0.59,-0.32!^ juice_carton@-0.61,-0.24",
], design="Clear the two cartons and keep the red jar. Both ends of the front box are open; "
          "the right end lines up with the jar.")

level(147, "alpine", "Side Lanes", count(5), 5, (4, 5), [
    "jam_red@-.55,.28 jam_orange@.32,.53 jam_orange@-.66,-.53 jam_red@.48,-.54 "
    "ice_pillar@-.04,.55! jam_orange@.70,.16",
    "jam_red@-.55,.28",
], design="Build four credits across the left stack and staggered right targets, then choose either rim target. The center ice is uncounted.")

level(148, "alpine", "Bottle Before Box", count(4), 7, (3, 5), [
    "orange_bottle@-0.22,0.58 cereal_box@0.03,0 cola_glass@0.43,-0.47 tin_can_teal@0.62,0.35",
], design="Clear all four. The bottle lines up with the cereal box, but the box has an open face.")

level(149, "alpine", "Quarter-turn Shield", count(3), 5, (3, 4), [
    "soda_blue@0.63,0.44 cola_glass@-0.44,0.54 jam_orange@0.55,-0.45 jam_red@-0.54,-0.44!^",
], design="Reacquire the scoring bottle after a quarter turn and keep the marked jar intact.",
      turn_step_degrees=90)

level(150, "alpine", "Bottle Terraces", tagged(5, ["cola_glass"]), 8, (5, 6), [
    "ice_cube@-0.44,0.3!~ wood_crate_small@0.68,0.25! cola_glass@-0.8,-0.35 wood_crate@0.22,-0.51!",
    "cola_glass@-0.44,0.3 cola_glass@0.68,0.25 cola_glass@0.22,-0.51 cola_glass@0.03,0.56",
], design="Clear all five bottles. A free-standing bottle sits below the uneven terraces. "
          "The chipped ice and tall rear crate create separate angles.")

level(151, "alpine", "Crates Above and Below", count(2), 5, (3, 4), [
    "wood_crate_small@-0.75,-0.27 ice_cube@0,0.18!~ wood_crate_small@0.75,-0.27",
    "wood_crate_small@0,0.18",
], design="Clear any two of the three wooden crates. Try the rear rim crates or aim directly at the crate "
          "above the chipped ice.")

level(152, "alpine", "Iron Before the Jars", count(3), 5, (3, 4), [
    "ice_pillar@-0.75,-0.2! iron_weight@0,-0.6 ice_pillar@0.75,-0.2!",
    "ice_pillar@-0.75,-0.2! ice_pillar@0.75,-0.2!",
    "jam_red@-0.75,-0.2 jam_orange@0.75,-0.2",
], design="Push the iron weight off the table and break both jars on the ice posts. The first ball is a free "
          "heavy ball: only it shoves the weight off in one shot.",
    balls={1: "heavy"})

level(153, "alpine", "Burst Above the Glass", count(5), 5, (3, 4), [
    "iron_weight@-0.45,-0.35! iron_weight@0.45,-0.35! cola_glass@0,-0.35!^ jam_orange@-0.85,0.3 jam_red@0.85,0.3",
    "iron_weight@-0.45,-0.35! iron_weight@0.45,-0.35!",
    "iron_weight@-0.45,-0.35! iron_weight@0.45,-0.35!",
    "wood_crate_long@0,-0.35!",
    "jam_red@-0.42,-0.35 iron_weight@0,-0.35! jam_orange@0.42,-0.35",
    "jam_blue@0,-0.35",
], design="Break the two front jars first. The third ball is a free burst ball: fired at the top of the iron "
          "gate, it clears all three jars there at once. Do not hit the protected glass inside the gate.",
    balls={3: "burst"})

level(154, "alpine", "Free the Outer Leg", percent(60), 5, (2, 3), [
    "ice_pillar@-0.2,0! ice_pillar@-0.88,0! iron_weight@-0.3,-0.38! jam_red@0.37,0.56 iron_weight@0.75,-0.04! "
    "iron_weight@0.16,-0.56! wood_crate_small@-0.54,0!",
    "iron_weight@-0.3,-0.38! iron_weight@0.75,-0.04! iron_weight@0.16,-0.56!",
    "wood_crate_long@-0.54,0! iron_weight@-0.3,-0.38! iron_weight@0.75,-0.04! iron_weight@0.16,-0.56!",
    "iron_weight@-0.3,0 iron_weight@-0.78,0 jam_orange@0.75,-0.04 jam_blue@0.16,-0.56",
], design="Clear 60% (three of five): two iron weights and three jars. The weights ride a crate on two ice "
          "legs, and an iron post braces the inner leg. Knock out the free outer leg and both weights slide off "
          "the rim. A shot at the braced leg or at the weights is wasted.")

level(155, "alpine", "Wait for the Turn", percent(75), 5, (2, 3), [
    "ice_pillar@0,-0.2! ice_pillar@0,-0.88! wood_crate_small@0,-0.54! wood_crate_small@0.37,-0.3! "
    "jam_orange@-0.6,0.3 jam_blue@0.55,0.5 wood_crate_small@0.0,0.25!",
    "wood_crate_small@0.37,-0.3! wood_crate_small@0.0,0.25!",
    "wood_crate_long@0,-0.54/90! wood_crate_small@0.37,-0.3! wood_crate_small@0.0,0.25!",
    "iron_weight@0,-0.3/90 iron_weight@0,-0.78/90",
], design="Clear 75% (three of four): two iron weights and two jars. The weights ride a crate on two ice legs, "
          "end-on behind a crate post, and the table turns 90 degrees after every shot. Break a jar first; after "
          "the turn the free outer leg faces you, and knocking it out slides both weights off the rim. A first "
          "shot at the post or the deck is wasted.", turn_step_degrees=90)

level(156, "alpine", "Down the Alley", percent(75), 5, (2, 3), [
    "iron_weight@0,-0.16! jam_orange@0,-0.53 jam_blue@0,-0.88 iron_weight@0.42,-0.64/90! "
    "iron_weight@-0.42,-0.64/90! iron_weight@0.78,-0.2 ice_pillar@-0.75,0.3!",
    "wood_crate@-0.75,0.3!",
    "wood_crate@-0.75,0.3!",
    "orange_jar@-0.75,0.3",
], design="Clear 75% (three of four): an iron weight and three jars. Balls one and three are heavy. Two jars "
          "stand in an iron alley behind an iron block: a heavy ball into the block bowls both off the rim. The "
          "lone weight also needs a heavy ball, but it is worth only one. A normal ball cannot push iron off the table.",
    balls={1: "heavy", 3: "heavy"})

level(157, "alpine", "Bank Before the Cans", count(3), 5, (2, 3), [
    "iron_weight@0.0,-0.5/-27! jam_blue@-0.62,0.1 iron_weight@-0.6,0.55! iron_weight@0.48,0.15! "
    "iron_weight@0.54,-0.3! ice_pillar@0.92,-0.1! ice_pillar@0.0,-0.92!",
    "iron_weight@0.48,0.15! iron_weight@0.54,-0.3! ice_pillar@0.92,-0.1! ice_pillar@0.0,-0.92!",
    "tin_can_red@0.48,0.15 tin_can_teal@0.54,-0.3 ice_pillar@0.92,-0.1! ice_pillar@0.0,-0.92!",
    "ice_pillar@0.92,-0.1! ice_pillar@0.0,-0.92!",
], design="Clear all three: a jar and two tin cans. Balls one and three are bounce balls. The jar hides behind an "
          "iron screen: only a bounce ball banked off the angled iron plate reaches it. One normal ball through the "
          "front can takes both cans. Spend the first bounce on the cans and the jar waits for shot three.",
    balls={1: "bounce", 3: "bounce"})

level(158, "alpine", "Strike the Beam", count(4), 5, (2, 3), [
    "ice_pillar@-0.35,0.0! iron_weight@-0.35,-0.6! wood_crate_small@0.55,0.6! wood_crate_small@0.633,0.15!",
    "toffee_tin@-0.35,-0.6! ice_cube@0.55,0.6! ice_cube@0.633,0.15!",
    "wood_crate_long@-0.35,-0.3/90! gummy_tub@0.55,0.6 gummy_tub@0.633,0.15",
    "jam_red@-0.332,-0.1 jam_orange@-0.368,-0.5",
], design="Clear all four: two jars and two gummy tubs. The jars stand in line on a long crate laid across an ice "
          "leg and an iron post. This gate does not topple: a ball into the ice leg only shoves it under the crate, "
          "and a ball at a jar takes one at most. Hit the face of the crate and both jars fly off the back. One "
          "ball through the front tub takes both tubs.")

level(159, "alpine", "One Jar at a Time", count(4), 5, (3, 4), [
    "iron_weight@-0.7,-0.42! iron_weight@0.1,-0.42! wood_crate_small@-0.3,-0.84! wood_crate_small@0.76,0.45! "
    "wood_crate_small@0.869,0.0!",
    "iron_weight@-0.7,-0.42! iron_weight@0.1,-0.42! cola_glass@-0.3,-0.84^ ice_cube@0.76,0.45! ice_cube@0.869,0.0!",
    "fair_plank@-0.3,-0.42! chips_tube@0.76,0.45 chips_tube@0.869,0.0",
    "gumball_jar@-0.8,-0.42 gumball_jar@0.2,-0.42",
], design="Clear all four: two gumball jars and two chips tubes, and keep the cola glass on the table. The jars "
          "stand at the ends of a plank on two iron posts, and the glass waits right behind the plank. A ball into "
          "the plank shoves it back into the glass and the level is lost. Take the jars one at a time. One ball "
          "through the front tube takes both tubes.")

level(160, "alpine", "Save the Heavy Ball", count(3), 5, (3, 4), [
    "iron_weight@-0.84,0.26! iron_weight@-0.2,0.26! wood_crate_small@-0.52,-0.16! iron_weight@0.6,-0.3",
    "sandbag@-0.84,0.26! sandbag@-0.2,0.26! cola_glass@-0.52,-0.16^",
    "fair_plank@-0.52,0.26!",
    "gumball_jar@-0.94,0.26 gumball_jar@0.06,0.26",
], design="Clear all three: two gumball jars and a loose iron weight, and keep the cola glass on the table. Balls "
          "one and four are heavy. Only a heavy ball pushes the weight off the rim; a normal ball cannot move it "
          "far enough. The jars stand at the ends of a plank on two iron posts with the glass right behind it: a "
          "ball into the plank shoves it into the glass and the level is lost. Spend the first heavy ball on the "
          "weight, then take the jars one at a time. Waste it and the weight waits for ball four.",
    balls={1: "heavy", 4: "heavy"})

level(161, "boardwalk", "One Ball Down the Lane", count(5), 5, (2, 3), [
    "chips_tube@0.420,0.55 milk_carton@0.420,0.15 orange_bottle@0.420,-0.25 wood_crate_long@0.050,0.1/90! "
    "wood_crate_long@0.790,0.1/90! ice_cube@-0.37,0.3! ice_cube@-0.79,0.3!",
    "chips_tube@-0.37,0.3 chips_tube@-0.79,0.3",
], design="Clear all five. A chips tube, a milk carton and a bottle stand in one lane between two long crates, in "
          "line with the cannon: one ball down the lane takes all three. Two chips tubes stand side by side on ice "
          "cubes: a ball between them takes both, a ball at one tube takes only that one. Two good shots win.")

level(162, "boardwalk", "Only One Lane Points Home", count(6), 5, (2, 3), [
    "cotton_candy_tub@0.6,0.5 soda_cup@0.6,0.1 cotton_candy_tub@0.6,-0.3 "
    "cotton_candy_tub@-0.80,0.4 cotton_candy_tub@-0.53,0.05 cotton_candy_tub@-0.26,-0.3",
], design="Clear all six. On the right, two cotton candy tubs and a soda cup stand in one lane in line with the "
          "cannon: one ball down the lane takes all three. On the left, three tubs stand in a slanted row that "
          "does not point at the cannon. A ball at the middle of the front tub takes only that tub. A ball at its "
          "inner side, toward the next tub, knocks it down the row and takes all three. Two good shots win.")

level(163, "boardwalk", "Heavy at the Gate", count(8), 5, (3, 4), [
    "sandbag@-0.7,0.52! wood_crate_long@-0.7,-0.18/90! "
    "jam_blue@0.25,0.85 tin_can_red@0.25,0.45 tin_can_teal@0.25,0.05 tin_can_red@0.25,-0.35 tin_can_teal@0.25,-0.75",
    "sandbag:sz@-0.7,0.52! orange_bottle@-0.7,0.17 cotton_candy_tub@-0.7,-0.18 orange_bottle@-0.7,-0.53",
], design="Clear all eight. On the left, two sandbags guard a long crate with two bottles and a cotton candy tub on "
          "top. A ball at the middle of the front bottle hits the top sandbag; only a ball at the top of the bottles "
          "clears the crate in one go. On the right, a jam jar stands in front of four tin cans. The jar stops the "
          "ball, and a ball over the jar flies over the cans. Knock the jar off first, then one ball down the lane "
          "takes all four cans. Three good shots win.")

level(164, "boardwalk", "Mind the Glass", count(6), 5, (3, 4), [
    "cola_glass:sx@-0.55,0.65^ orange_bottle@-0.55,0.31 orange_bottle@-0.55,-0.04 cotton_candy_tub@-0.55,-0.39 "
    "orange_jar@0.55,0.30 marshmallow_block@0.55,-0.10 marshmallow_block@0.55,-0.50",
], design="Clear all six and keep the cola glass on the table. On the left, the glass lies across the front of a "
          "lane with two bottles and a cotton candy tub. A ball at the middle of the front bottle hits the glass and "
          "the level is lost; only a ball at the top of the front bottle flies over the glass and takes the whole "
          "lane. On the right, an orange jar stands in front of two marshmallow blocks. The jar stops the ball, so "
          "knock it off first; then one ball takes both blocks. Three good shots win.")

level(165, "boardwalk", "Iron Lane", count(6), 5, (3, 4), [
    "iron_weight@-0.55,-0.30 soda_cup@-0.55,-0.63 gummy_tub@0.3,0.40 cotton_candy_tub@0.3,0.00 "
    "orange_bottle@0.3,-0.40 wood_crate_small@0.72,0.4!",
    "wood_crate_small@0.72,0.4!",
    "orange_jar@0.72,0.4",
], design="Clear all six. Balls one and four are heavy. On the left, a counted iron weight stands in front of a "
          "soda cup: only a heavy ball pushes the weight off the table, and it takes the cup with it. A normal "
          "ball cannot move the weight far enough. On the right, one ball down the lane takes the gummy tub, the "
          "cotton candy tub and the bottle, and one ball takes the orange jar off its two crates. Spend the first "
          "heavy ball on the weight; waste it and the weight waits for ball four.",
    balls={1: "heavy", 4: "heavy"})

level(166, "boardwalk", "Corner Pocket", count(5), 5, (3, 4), [
    "iron_weight@0.2,-0.55/45! tin_can_red@-0.28,-0.08 jam_blue@-0.62,-0.18 tin_can_teal@-0.94,-0.08 "
    "sandbag@0.62,0.45!",
    "ice_cube@0.2,-0.55/45! sandbag@0.62,0.45!",
    "ice_cube@0.2,-0.55/45! sandbag@0.62,0.45!",
    "soda_blue@0.2,-0.55 orange_jar@0.62,0.45",
], design="Clear all five. Balls one and four are bounce balls. On the left, a tin can, a jam jar and a tin can "
          "stand in a row across the table, so no ball from the cannon runs down it: a normal ball takes one or "
          "two of them. In the middle, an iron weight stands turned to the cannon with a soda can on two ice "
          "cubes on top. A bounce ball off the weight's left face rolls along the row and takes all three. One "
          "ball takes the soda can and one the orange jar on its three sandbags. Spend the first bounce ball on "
          "the weight; waste it and the row waits for ball four.",
    balls={1: "bounce", 4: "bounce"})

level(167, "boardwalk", "Top Shelf", count(7), 5, (3, 4), [
    "iron_weight@-0.66,-0.42! iron_weight@-0.22,-0.42! iron_weight@0.22,-0.42! cotton_candy_tub@0.72,0.4 "
    "soda_cup@0.72,0.05 orange_bottle@0.72,-0.3 jam_blue@-0.75,0.4",
    "iron_weight@-0.66,-0.42! iron_weight@-0.22,-0.42! iron_weight@0.22,-0.42!",
    "sandbag@-0.66,-0.42/90! sandbag@-0.22,-0.42/90! sandbag@0.22,-0.42/90!",
    "sandbag@-0.66,-0.42/90! sandbag@-0.22,-0.42/90! sandbag@0.22,-0.42/90!",
    "sandbag@-0.66,-0.42/90! sandbag@-0.22,-0.42/90! sandbag@0.22,-0.42/90!",
    "soda_blue@-0.66,-0.42 sandbag@-0.22,-0.42/90! soda_blue@0.22,-0.42",
    "jam_blue@-0.22,-0.42",
], design="Clear all seven. Balls one and four are burst balls. At the back, three posts of iron weights and "
          "sandbags carry a soda can, a jam jar and a soda can high above the table. A burst ball at the top "
          "shelf blows all three off; a normal ball takes one or two of them. On the right, one ball down the "
          "lane takes the cotton candy tub, the soda cup and the bottle, and one ball takes the jam jar on the "
          "left. Spend the first burst ball on the shelf; waste it and the shelf waits for ball four.",
    balls={1: "burst", 4: "burst"})

level(168, "boardwalk", "Before the Turn", count(6), 5, (3, 4), [
    "sandbag@0.1,-0.3/90! sandbag@0.76,-0.3/90! sandbag@0.4,0.15! popcorn_bucket@-0.7,0.45 "
    "juice_carton@-0.7,0.05 orange_bottle@-0.7,-0.35 orange_jar@0.4,0.62",
    "iron_weight@0.1,-0.3/90! iron_weight@0.76,-0.3/90! sandbag@0.4,0.15!",
    "sandbag@0.1,-0.3/90! sandbag@0.76,-0.3/90! sandbag@0.4,0.15!",
    "sandbag@0.1,-0.3/90! sandbag@0.76,-0.3/90! sandbag@0.4,0.15!",
    "iron_weight@0.1,-0.3/90! iron_weight@0.76,-0.3/90!",
    "cotton_candy_tub@0.1,-0.3 orange_bottle@0.76,-0.3",
], design="Clear all six. The table turns a quarter after every shot. On the left, one ball down the lane "
          "takes the popcorn bucket, the juice carton and the bottle, and the lane comes back in line after two "
          "turns. At the back, two posts of sandbags and iron weights carry a cotton candy tub and a bottle; "
          "after one turn they stand in line and one ball takes both. The orange jar in front of the sandbag "
          "stack can be hit only now: after two turns it hides behind the stack. Take the jar first, the posts "
          "after the turn and the lane last.",
    turn_step_degrees=90)

level(169, "boardwalk", "Turn the Gate", count(7), 5, (3, 4), [
    "jam_blue@0.72,0.55 tin_can_red@0.68,0.15 tin_can_teal@0.68,-0.25 popcorn_bucket@-0.25,0.55 "
    "cotton_candy_tub@0.2,0.55 iron_weight@-0.75,-0.35! iron_weight@0.34,0.08/90!",
    "iron_weight@-0.75,-0.35! sandbag@0.34,0.08/90!",
    "iron_weight@-0.75,-0.35! sandbag@0.34,0.08/90!",
    "ice_cube@-0.75,-0.35!",
    "ice_cube@-0.75,-0.35!",
    "gummy_tub@-0.75,-0.35",
    "orange_jar@-0.75,-0.35",
], design="Clear all seven. The table turns a quarter after every shot. On the right, a jam jar stands in front "
          "of two tin cans: the jar stops the ball, so a ball at the jar takes only the jar. The jar is also the "
          "end of a row with the popcorn bucket and the cotton candy tub across the front. After one turn the "
          "row stands in line with the jar at the back, and one ball takes all three. After two turns the tins "
          "stand in line without the jar, and one ball takes both. On top of the tall tower, one ball takes the "
          "gummy tub and the orange jar. Take the tower first, the row after the turn and the tins last.",
    turn_step_degrees=90)

level(170, "boardwalk", "Turn and Wait", count(8), 6, (4, 5), [
    "jam_blue@0.72,0.55 juice_carton@0.68,0.12 juice_carton@0.68,-0.28 soda_cup@-0.72,0.5 "
    "marshmallow_block@-0.72,0.12 cotton_candy_tub@-0.72,-0.27 iron_weight@-0.43,-0.7/90! iron_weight@-0.03,-0.7/90! "
    "iron_weight@-0.33,0.33/90! iron_weight@-0.33,-0.17/90! iron_weight@0.33,0.33/90! iron_weight@0.33,-0.17/90!",
    "sandbag@-0.43,-0.7/90! sandbag@-0.03,-0.7/90! iron_weight@-0.33,0.33/90! iron_weight@-0.33,-0.17/90! "
    "iron_weight@0.33,0.33/90! iron_weight@0.33,-0.17/90!",
    "iron_weight@-0.43,-0.7/90! iron_weight@-0.03,-0.7/90!",
    "sandbag@-0.43,-0.7/90! sandbag@-0.03,-0.7/90!",
    "sandbag@-0.43,-0.7/90! sandbag@-0.03,-0.7/90!",
    "cotton_candy_tub@-0.43,-0.7 soda_cup@-0.03,-0.7",
], design="Clear all eight. The table turns a quarter after every shot. On the left, one ball down the lane "
          "takes the soda cup, the marshmallow block and the cotton candy tub, but only now: after two turns the "
          "posts at the back stand in front of the lane, and it comes back only after four turns. On the right, a "
          "jam jar stands in front of two juice cartons: the jar stops the ball, so a ball at the jar takes only "
          "the jar. After two turns the cartons stand in line in front of the jar, and one ball takes all three. "
          "On the two tall posts of iron weights and sandbags at the back, a cotton candy tub and a soda cup come "
          "in line after one turn, and one ball takes both. Iron walls keep the groups apart. Take the lane now, "
          "the posts after the turn and the gate when it has turned.",
    turn_step_degrees=90)

level(171, "boardwalk", "Test of Strength", count(6), 5, (3, 4), [
    "iron_weight@-0.55,-0.3 soda_cup@-0.55,-0.63 popcorn_bucket@0.78,0.4 orange_bottle@0.78,0.0 "
    "iron_weight@0.0,-0.82/90!",
    "iron_weight@0.0,-0.82/90!",
    "iron_weight@0.0,-0.82/90!",
    "iron_weight@0.0,-0.82/90!",
    "iron_weight@0.0,-0.82/90!",
    "iron_weight@0.0,-0.82/90!",
    "plush_box@0.0,-0.82",
    "cotton_candy_tub@0.0,-0.82",
], design="Clear all six. Balls one and four are heavy. On the left, a counted iron weight stands in front of a "
          "soda cup: only a heavy ball pushes the weight off the table, and it takes the cup with it. A normal "
          "ball cannot move the weight. At the back, a tall pillar of six iron weights carries a plush box and a "
          "cotton candy tub; one ball at the plush box takes both. On the right, one ball down the lane takes "
          "the popcorn bucket and the bottle. The pillar and the lane fall to any ball, so spend the first heavy "
          "ball on the weight; waste it and the weight waits for ball four.",
    balls={1: "heavy", 4: "heavy"})

level(172, "boardwalk", "Off the Post", count(6), 5, (3, 4), [
    "iron_weight@-0.25,-0.55/45! tin_can_red@0.28,-0.08 jam_blue@0.62,-0.18 tin_can_teal@0.94,-0.08 "
    "iron_weight@-0.75,0.2!",
    "iron_weight@-0.25,-0.55! iron_weight@-0.75,0.2!",
    "iron_weight@-0.25,-0.55! iron_weight@-0.75,0.2!",
    "iron_weight@-0.25,-0.55! iron_weight@-0.75,0.2!",
    "iron_weight@-0.25,-0.55! iron_weight@-0.75,0.2!",
    "cotton_candy_tub@-0.25,-0.55 iron_weight@-0.75,0.2!",
    "soda_cup@-0.75,0.2",
    "cotton_candy_tub@-0.75,0.2",
], design="Clear all six. Balls one and four are bounce balls. On the right, a tin can, a jam jar and a tin can "
          "stand in a row across the table, so no ball from the cannon runs down it: a normal ball takes one or "
          "two of them. At the back, the bottom iron weight of a post stands turned to the cannon. A bounce "
          "ball off its right face rolls along the row and takes all three. The post carries a cotton candy "
          "tub, and a tall post of iron weights at the front left carries a soda cup and a cotton candy tub; "
          "one ball at the soda cup takes both. Spend the first bounce ball on the row; waste it and the row "
          "waits for ball four.",
    balls={1: "bounce", 4: "bounce"})

level(173, "boardwalk", "Back Row Blast", count(6), 5, (3, 4), [
    "cotton_candy_tub@-0.45,-0.5 popcorn_bucket@0.0,-0.88 tin_can_teal@0.45,-0.5 iron_weight@0.0,-0.35/90! "
    "iron_weight@0.8,0.3! iron_weight@-0.8,0.2!",
    "iron_weight@0.8,0.3! iron_weight@-0.8,0.2!",
    "iron_weight@0.8,0.3! iron_weight@-0.8,0.2!",
    "iron_weight@0.8,0.3! iron_weight@-0.8,0.2!",
    "plush_box@0.8,0.3 iron_weight@-0.8,0.2!",
    "cotton_candy_tub@0.8,0.3 orange_jar@-0.8,0.2",
], design="Clear all six. Balls one and four are burst balls. At the back, a cotton candy tub, a popcorn "
          "bucket and a tin can stand in a row near the edge, with an iron weight in front of the popcorn. A "
          "normal ball takes one of them at a time. A burst ball at the row or at the weight in front of it "
          "blows all three off the table. At the front, a post of iron weights on the right carries a plush box "
          "and a cotton candy tub, and a post on the left carries an orange jar; one ball clears each post. "
          "Spend the first burst ball on the back row; waste it and the row waits for ball four.",
    balls={1: "burst", 4: "burst"})

level(174, "boardwalk", "Four Stalls", count(8), 6, (4, 5), [
    "tin_can_red@-0.45,-0.5 cotton_candy_tub@0.0,-0.88 cotton_candy_tub@0.45,-0.5 iron_weight@0.0,-0.3/90! "
    "sandbag@-0.75,0.3/90! sandbag@0.8,0.3/90! iron_weight@0.84,-0.15!",
    "sandbag@-0.75,0.3/90! iron_weight@0.8,0.3! sandbag@0.84,-0.15/90!",
    "sandbag@-0.75,0.3/90! sandbag@0.8,0.3/90! iron_weight@0.84,-0.15!",
    "sandbag@-0.75,0.3/90! jam_blue@0.8,0.3 sandbag@0.84,-0.15/90!",
    "sandbag@-0.75,0.3/90! iron_weight@0.84,-0.15!",
    "plush_box@-0.75,0.3 iron_weight@0.84,-0.15!",
    "soda_cup@-0.75,0.3 plush_box@0.84,-0.15",
    "cotton_candy_tub@0.84,-0.15",
], design="Clear all eight. Balls one and five are burst balls. At the back, a tin can and two cotton candy "
          "tubs stand in a row near the edge, with an iron weight in front of the middle tub. A normal ball "
          "takes one of them at a time. A burst ball at the row or at the weight blows all three off the "
          "table. Three posts stand out of the burst's reach: sandbags on the left carry a plush box and a "
          "soda cup, a short post on the right carries a jam jar, and a tall post of iron weights and sandbags "
          "behind it carries a plush box and a cotton candy tub. One ball clears each post. Spend the first "
          "burst ball on the back row; waste it and the row waits for ball five.",
    balls={1: "burst", 5: "burst"})

level(175, "boardwalk", "Over the Glass", count(6), 5, (3, 4), [
    "sandbag@0.0,0.5/90! iron_weight@0.0,-0.35! iron_weight@-0.8,-0.35! iron_weight@0.8,-0.35!",
    "sandbag@0.0,0.5/90! sandbag@0.0,-0.35/90! sandbag@-0.8,-0.35/90! sandbag@0.8,-0.35!",
    "cola_glass@0.0,0.5^ iron_weight@0.0,-0.35! iron_weight@-0.8,-0.35! iron_weight@0.8,-0.35!",
    "sandbag@0.0,-0.35/90! sandbag@-0.8,-0.35/90! plush_box@0.8,-0.35",
    "plush_box@0.0,-0.35 iron_weight@-0.8,-0.35! cotton_candy_tub@0.8,-0.35",
    "cotton_candy_tub@0.0,-0.35 gummy_tub@-0.8,-0.35",
    "cotton_candy_tub@-0.8,-0.35",
], design="Clear all six and keep the cola glass on the table. Three posts stand across the back. The glass "
          "stands on two sandbags right in front of the middle post, which carries a plush box and a cotton candy "
          "tub. A ball at the middle of the plush box hits the glass and the level is lost; only a ball at the top "
          "of the box flies over the glass and takes both. A ball at the top tub takes only the tub. On each side "
          "post, one ball at the lower item takes both. Three good shots win.")

level(176, "boardwalk", "Heavy After the Turn", count(6), 5, (3, 4), [
    "iron_weight@0.36,-0.55/90 peanut_tin@0.72,-0.55 iron_weight@-0.8,0.0! sandbag@0.14,0.85/90!",
    "iron_weight@-0.8,0.0! sandbag@0.14,0.85/90!",
    "iron_weight@-0.8,0.0! sandbag@0.14,0.85/90!",
    "iron_weight@-0.8,0.0! plush_box@0.14,0.85",
    "iron_weight@-0.8,0.0! popcorn_bucket@0.14,0.85",
    "plush_box@-0.8,0.0",
    "popcorn_bucket@-0.8,0.0",
], design="Clear all six. The table turns a quarter after every shot, and balls two and four are heavy balls. "
          "At the back, an iron weight and a peanut tin stand side by side across the table. A normal ball "
          "never moves the weight. After one turn the weight and the tin stand in line with the weight in front, "
          "and the heavy ball two pushes both off the table. A tall post of iron weights on the left carries a "
          "plush box and a popcorn bucket, and a post of sandbags in front on the right carries the same pair; "
          "one ball at the plush box clears each post. Take one post first, the weight and the tin with the "
          "heavy ball after the turn and the other post last.",
    balls={2: "heavy", 4: "heavy"}, turn_step_degrees=90)

level(177, "boardwalk", "Turn, Then Bank", count(7), 5, (3, 4), [
    "peanut_tin@0.0,0.17 peanut_tin@0.0,0.52 jam_blue@0.0,0.87 iron_weight@0.3,-0.35/45! iron_weight@-0.35,-0.73!",
    "iron_weight@0.3,-0.35! sandbag@-0.35,-0.73!",
    "iron_weight@0.3,-0.35! popcorn_bucket@-0.35,-0.73",
    "iron_weight@0.3,-0.35! gummy_tub@-0.35,-0.73",
    "iron_weight@0.3,-0.35!",
    "iron_weight@0.3,-0.35!",
    "gummy_tub@0.3,-0.35",
    "cotton_candy_tub@0.3,-0.35",
], design="Clear all seven. The table turns a quarter after every shot, and balls one and two are bounce balls. "
          "In the middle, two peanut tins and a jam jar stand in a lane in line with the cannon, the jar in front: "
          "a ball at the jar takes only the jar. Behind the lane on the right, the bottom iron weight of a tall post "
          "stands turned to the cannon. Right now nothing stands beside it: a bounce ball at it takes the jar at most. After "
          "one turn the lane lies across the table next to the weight, and the bounce ball two off its right face "
          "rolls along the lane and takes all three. The post carries a gummy tub and a cotton candy tub, and a short "
          "post of an iron weight and a sandbag at the back left carries a popcorn bucket and a gummy tub; one ball clears each post. "
          "Take a post first, the lane with bounce ball two after the turn and the other post last.",
    balls={1: "bounce", 2: "bounce"}, turn_step_degrees=90)

level(178, "boardwalk", "Burst at the Gate", count(6), 5, (3, 4), [
    "jam_blue@0.55,0.0 jam_blue@0.9,0.0 iron_weight@0.45,0.62! iron_weight@-0.58,-0.5! iron_weight@0.55,-0.37!",
    "sandbag@0.45,0.62! iron_weight@-0.58,-0.5!",
    "iron_weight@0.45,0.62! iron_weight@-0.58,-0.5!",
    "gummy_tub@0.45,0.62 iron_weight@-0.58,-0.5!",
    "jam_red@0.45,0.62 iron_weight@-0.58,-0.5!",
    "iron_weight@-0.58,-0.5!",
    "iron_weight@-0.58,-0.5!",
    "gummy_tub@-0.58,-0.5",
    "jam_orange@-0.58,-0.5",
], design="Clear all six. The table turns a quarter after every shot, and balls one and two are burst balls. "
          "On the right, two blue jam jars stand side by side between a short post in front and an iron weight "
          "behind them. Right now the post hides the inner jar, and only the edge of the outer one shows: a burst "
          "ball there takes that jar at most. After one turn the jars stand in line at the back, the inner one in "
          "front, in the gap between the post and the weight, and burst ball two at the front jar blows the jar "
          "behind it off the table. At the other angles a ball takes one jar at a time. The short post of iron "
          "weights and a sandbag carries a gummy tub and a red jam jar, and a tall post of seven iron weights at "
          "the back left carries a gummy tub and an orange jam jar; one ball clears each post. Take a post first, "
          "both jars with burst ball two after the turn and the other post last.",
    balls={1: "burst", 2: "burst"}, turn_step_degrees=90)

level(179, "boardwalk", "Heavy, Then Burst", count(6), 5, (3, 4), [
    "iron_weight@0.6,-0.3 jam_orange@0.6,-0.66 sandbag@-0.33,-0.5/90! sandbag@-0.8,-0.15/90! "
    "iron_weight@0.08,-0.82! sandbag@-0.3,0.55!",
    "iron_weight@-0.33,-0.5/90! iron_weight@-0.8,-0.15/90! iron_weight@0.08,-0.82!",
    "sandbag@-0.33,-0.5/90! sandbag@-0.8,-0.15/90! iron_weight@0.08,-0.82!",
    "iron_weight@-0.33,-0.5/90! tin_can_teal@-0.8,-0.15 iron_weight@0.08,-0.82!",
    "jam_blue@-0.33,-0.5 iron_weight@0.08,-0.82!",
    "iron_weight@0.08,-0.82!",
    "gummy_tub@0.08,-0.82",
    "jam_red@0.08,-0.82",
], design="Clear all six. Ball one is heavy, ball two is a burst ball and ball four is heavy again. On the right, "
          "a counted iron weight stands right in front of an orange jam jar. Only a heavy ball moves the weight: it "
          "pushes the weight and the jar off the table together. A normal or burst ball takes the jar at most. On "
          "the left, a blue jam jar stands on a post of sandbags and iron weights, and a tin can stands on a lower "
          "post beside it. A normal or heavy ball takes one of them; burst ball two at the blue jar also blows the "
          "tin off its post. At the back, a tall post of iron weights carries a gummy tub and a red jam jar; any "
          "ball at the gummy tub clears it. Give the heavy ball to the weight, the burst ball to the blue jar and "
          "a normal ball to the tall post. A special ball spent elsewhere costs a star.",
    balls={1: "heavy", 2: "burst", 4: "heavy"})

level(180, "boardwalk", "The Last Turn", count(8), 6, (4, 5), [
    "iron_weight@0.52,-0.05/90 peanut_tin@0.88,-0.05 sandbag@0.3,0.5/90! sandbag@0.66,0.58/90! "
    "ring_toss_crate@-0.25,-0.78! iron_weight@-0.75,-0.42!",
    "iron_weight@0.3,0.5/90! iron_weight@0.66,0.58/90! ring_toss_crate@-0.25,-0.78! sandbag@-0.75,-0.42!",
    "sandbag@0.3,0.5/90! tin_can_teal@0.66,0.58 gummy_tub@-0.25,-0.78 iron_weight@-0.75,-0.42!",
    "iron_weight@0.3,0.5/90! jam_orange@-0.25,-0.78 sandbag@-0.75,-0.42!",
    "jam_blue@0.3,0.5 iron_weight@-0.75,-0.42!",
    "iron_weight@-0.75,-0.42!",
    "plush_box@-0.75,-0.42",
    "jam_red@-0.75,-0.42",
], design="Clear all eight. The table turns a quarter after every shot. Ball two is heavy, ball three is a burst "
          "ball and ball six is heavy again. A counted iron weight lies across the table with a peanut tin "
          "touching it on the outside. Only a heavy ball moves the weight, and only after one turn, when the tin "
          "is behind it on the way to the edge: heavy ball two arrives exactly then. At the front right, a blue "
          "jam jar stands on a tall post and a tin can on a lower post beside it; burst ball three, fired after "
          "two turns, blows both off together, while a normal ball takes one. At the back, two crates carry a "
          "gummy tub and an orange jar, and a tall post of iron weights carries a plush box and a red jar; a "
          "normal ball clears either one. Open on a back post, give the heavy ball to the weight, the burst ball "
          "to the shelf and finish the other back post. A special ball spent elsewhere costs a star.",
    balls={2: "heavy", 3: "burst", 6: "heavy"}, turn_step_degrees=90)


# =========================================================== HARBOR LOAD LINE 181-200 ====
# Chapter 10 (docs/research/harbor_load_line.md): the lower_height goal. A rope hangs round the table at
# goal.line_y; a counted item scores when it leaves the table or rests with its top below the rope.

level(181, "harbor", "Below the Line", lower(4, 1.7), 5, (2, 3), [
    "iron_weight@0.6,0.1! iron_weight@-0.6,0.1! iron_weight@0.0,0.1/90!",
    "marshmallow_block@0.6,0.1! marshmallow_block@-0.6,0.1! iron_weight@0.0,0.1/90!",
    "iron_weight@0.0,0.1/90! ring_toss_crate@0.6,0.1/90 ring_toss_crate@-0.6,0.1",
    "plush_box@0.6,0.32 cotton_candy_tub@-0.82,0.1",
], design="Bring all four below the rope. Two posts of an iron weight and a marshmallow block each carry a ring "
          "toss crate with a light item on top: a plush box on the right, a cotton candy tub on the left. An iron "
          "post in the middle keeps them apart. Hit a post low, at the crate or at the marshmallow under it, and "
          "the crate and its top item come down together: whatever lands on the table under the rope counts, as "
          "does whatever falls off. A ball at the top item takes only that item and leaves the crate above the "
          "rope. Two low shots win.")

level(182, "harbor", "Lay Them Down", lower(3, 1.2), 5, (2, 3), [
    "sandbag:sx@0.0,0.3 orange_bottle@0.0,-0.265 marshmallow_block@-0.65,0.25! ice_pillar@-0.33,-0.1!",
    "sandbag:sx@-0.65,0.25 ice_pillar@-0.33,-0.1!",
    "ice_cube@-0.33,-0.1!",
], design="Bring all three below the rope, which hangs low here. Two sandbags stand on end as cargo. In the "
          "middle, one stands on the table with an orange bottle behind it: hit the sandbag in its upper half "
          "and it lies down where it stood and takes the bottle with it. A ball at its middle only shoves it "
          "back, still standing above the rope. On the left, the other sandbag stands on a marshmallow block: "
          "hit the sandbag itself and it drops off the block and lies on the table. A ball low at the "
          "marshmallow often leaves the sandbag standing up there, and it can knock the ice tower behind them "
          "into the bottle; the bottle then stands off to the right, so aim the middle sandbag a little right. "
          "The ice tower counts for nothing. Two shots at the cargo win.")
