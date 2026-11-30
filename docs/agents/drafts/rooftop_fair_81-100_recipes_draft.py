# ============================================================ ROOFTOP FAIR 81-100 ====
PL = "fair_plank"
CANS = ["tin_can_red", "tin_can_teal"]
PRIZES = ["plush_box", "ring_toss_crate"]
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


def merge(*parts):
    """Lay several layer lists side by side (layer i of each part goes into layer i)."""
    n = max(len(p) for p in parts)
    return [" ".join(p[i] for p in parts if i < len(p)) for i in range(n)]


def bags(xs, z):
    return " ".join("sandbag@%s,%s!" % (x, z) for x in xs)


level(81, "rooftop_fair", "Fair Welcome", count(18), 12, (6, 9), merge([
    "ring_toss_crate@-0.5 tin_can_teal@0 ring_toss_crate@0.5 plush_box@-0.5,0.55 plush_box@0.5,0.55 ring_toss_crate@0,-0.55",
    "fair_plank= soda_cup@0,-0.55 tin_can_red@-0.5,0.55 tin_can_red@0.5,0.55",
    "popcorn_bucket@-0.5 popcorn_bucket@0 popcorn_bucket@0.5",
    PL], [""] * 4 + can_pyramid(0, 3)),
    design="")

level(82, "rooftop_fair", "Can Alley", tagged(11, product_ids=CANS), 12, (6, 9), merge([
    bags([-0.5, 0, 0.5], -0.7) + " " + bags([-0.5, 0.5], -0.1) + " popcorn_bucket@-0.3,0.5 popcorn_bucket@0.3,0.5",
    bags([-0.5, 0, 0.5], -0.7) + " " + bags([-0.5, 0.5], -0.1) + " tin_can_teal@-0.3,0.5 tin_can_teal@0.3,0.5",
    "fair_plank@0,-0.1"], [""] * 3 + can_pyramid(-0.1, 4)),
    design="")

level(83, "rooftop_fair", "Sandbag Wall", count(15), 12, (6, 9), [
    bags([-0.5, 0, 0.5], 0.55) + " lemonade_jug@-0.25,0.2 lemonade_jug@0.25,0.2 "
    "ring_toss_crate@-0.45,-0.42 ring_toss_crate@0.45,-0.42 ring_toss_crate@-0.78,0.02 ring_toss_crate@0.78,0.02",
    "soda_cup@-0.5,0.55 soda_cup@0.5,0.55 fair_plank@0,-0.42 plush_box@-0.78,0.02 plush_box@0.78,0.02",
    zs("popcorn_bucket@-0.45 popcorn_bucket@0 popcorn_bucket@0.45", -0.42),
    zs("candy_apple_tray@-0.45 tin_can_red@0 candy_apple_tray@0.45", -0.42),
], design="")

level(84, "rooftop_fair", "Plank Bridge", percent(90), 12, (7, 10), [
    "ring_toss_crate@-0.5 candy_apple_tray@0/90 ring_toss_crate@0.5 ring_toss_crate@-0.5,0.6 lemonade_jug@0,0.6 ring_toss_crate@0.5,0.6",
    "fair_plank= tin_can_red@-0.5,0.6 tin_can_red@0.5,0.6",
    "sandbag@-0.5! popcorn_bucket@0 sandbag@0.5!",
    "pretzel_box@-0.5 pretzel_box@0.5",
    "fair_plank=",
    "soda_cup@-0.45 cotton_candy_tub@0 soda_cup@0.45",
    "tin_can_teal@0",
], design="")

level(85, "rooftop_fair", "Lemonade Stand", tagged(10, product_ids=DRINKS), 12, (7, 10), [
    bags([-0.6, 0, 0.6], 0.52) + " ring_toss_crate@-0.56,0 ring_toss_crate@0,0 ring_toss_crate@0.56,0 lemonade_jug@-0.3,-0.45 lemonade_jug@0.3,-0.45",
    "soda_cup@-0.6,0.52 soda_cup@0,0.52 soda_cup@0.6,0.52 lemonade_jug@-0.56,0 lemonade_jug@0,0 lemonade_jug@0.56,0",
    "fair_plank@0,0",
    "soda_cup@-0.45,0 soda_cup@0,0 soda_cup@0.45,0",
], design="")

level(86, "rooftop_fair", "Strongman", count(10), 13, (8, 11), stacks([
    (-0.6, 0.25, ["ring_toss_crate", "sandbag!", "popcorn_bucket"]),
    (0.0, 0.25, ["ring_toss_crate", "sandbag!", "soda_cup"]),
    (0.6, 0.25, ["ring_toss_crate", "sandbag!", "popcorn_bucket"]),
    (-0.32, -0.4, ["ring_toss_crate", "plush_box", "tin_can_red"]),
    (0.32, -0.4, ["ring_toss_crate", "plush_box", "tin_can_teal"]),
]), design="", balls={3: "heavy", 6: "heavy"})

level(87, "rooftop_fair", "Prize Shelf", tagged(9, product_ids=PRIZES), 12, (7, 10), [
    "ring_toss_crate@-0.5,-0.1 tin_can_teal@0,-0.1 ring_toss_crate@0.5,-0.1 ring_toss_crate@-0.5,0.5 ring_toss_crate@0.5,0.5",
    "fair_plank@0,-0.1= " + bags([-0.5, 0.5], 0.5),
    "plush_box@-0.5,-0.1 plush_box@0,-0.1 plush_box@0.5,-0.1 plush_box@-0.5,0.5 plush_box@0.5,0.5",
    "fair_plank@0,-0.1 tin_can_red@-0.5,0.5 tin_can_teal@0.5,0.5",
    "plush_box@-0.3,-0.1 plush_box@0.3,-0.1",
    "popcorn_bucket@0,-0.1",
], design="")

level(88, "rooftop_fair", "Popcorn Towers", percent(95), 13, (8, 11), stacks([
    (-0.72, -0.15, ["ring_toss_crate", "popcorn_bucket", "tin_can_red"]),
    (-0.27, 0.35, ["ring_toss_crate", "cotton_candy_tub", "tin_can_teal"]),
    (0.27, 0.35, ["ring_toss_crate", "plush_box", "tin_can_teal"]),
    (0.72, -0.15, ["ring_toss_crate", "popcorn_bucket", "tin_can_red"]),
    (0.0, -0.5, ["ring_toss_crate", "pretzel_box", "candy_apple_tray", "lemonade_jug"]),
    (-0.75, 0.45, ["soda_cup", "tin_can_red"]),
    (0.75, 0.45, ["soda_cup", "tin_can_red"]),
]), design="")

level(89, "rooftop_fair", "Shooting Gallery", count(17), 14, (9, 12), merge([
    "ring_toss_crate@-0.55 ring_toss_crate@0.55 tin_can_red@-0.14 tin_can_teal@0.14 popcorn_bucket@-0.5,0.55 lemonade_jug@0,0.55 popcorn_bucket@0.5,0.55",
    "fair_plank=",
    "sandbag@-0.5! sandbag@0.5! tin_can_teal@-0.14 tin_can_red@0.14",
    "sandbag@-0.5! sandbag@0.5!",
    "fair_plank=",
    "sandbag@-0.5! sandbag@0.5! tin_can_red@-0.14 tin_can_teal@0.14",
    "sandbag@-0.5! sandbag@0.5!",
    "fair_plank="], [""] * 8 + can_pyramid(0, 3)),
    design="")

level(90, "rooftop_fair", "Midway Madness", count(18), 16, (10, 13), [
    bags([-0.5, 0, 0.5], 0.62) + " tin_can_red@-0.42,0.3 tin_can_teal@-0.14,0.3 tin_can_red@0.14,0.3 tin_can_teal@0.42,0.3 "
    "ring_toss_crate@-0.56,-0.35 ring_toss_crate@0,-0.35 ring_toss_crate@0.56,-0.35",
    "popcorn_bucket@-0.5,0.62 popcorn_bucket@0.5,0.62 fair_plank@0,-0.35",
    zs("sandbag@-0.5! lemonade_jug@0 sandbag@0.5!", -0.35),
    zs("popcorn_bucket@-0.5 popcorn_bucket@0.5", -0.35),
    zs("fair_plank=", -0.35),
    zs("soda_cup@-0.45 cotton_candy_tub@0 soda_cup@0.45", -0.35),
    zs("tin_can_red@-0.45 tin_can_teal@0 tin_can_red@0.45", -0.35),
], design="")

level(91, "rooftop_fair", "Snow Cone Stand", ice(9), 12, (6, 9), [
    "ice_cube@-0.5,0.3 ice_cube@0,0.3 ice_cube@0.5,0.3 " + bags([-0.5, 0, 0.5], -0.62) + " ice_cube@-0.42,-0.25 ice_cube@0,-0.25 ice_cube@0.42,-0.25",
    "fair_plank@0,0.3 " + bags([-0.5, 0, 0.5], -0.62) + " ice_cube@-0.21,-0.25 ice_cube@0.21,-0.25",
    "ice_pillar@-0.5,0.3 soda_cup@-0.18,0.3 soda_cup@0.18,0.3 ice_pillar@0.5,0.3 ice_slab@0,-0.25",
    "soda_cup@0,-0.25",
], design="")

level(92, "rooftop_fair", "Ring Toss", count(13), 14, (8, 11), stacks([
    (-0.55, 0.52, ["sandbag!", "cola_glass"]),
    (0.0, 0.52, ["sandbag!", "cola_glass"]),
    (0.55, 0.52, ["sandbag!", "cola_glass"]),
    (-0.56, 0.0, ["ring_toss_crate", "cola_glass"]),
    (0.0, 0.0, ["ring_toss_crate", "cola_glass"]),
    (0.56, 0.0, ["ring_toss_crate", "cola_glass"]),
    (-0.3, -0.5, ["ring_toss_crate", "popcorn_bucket", "cola_glass"]),
    (0.3, -0.5, ["ring_toss_crate", "popcorn_bucket", "cola_glass"]),
]), design="")

level(93, "rooftop_fair", "Cotton Candy Clouds", percent(95), 14, (9, 12), merge(stacks([
    (-0.55, 0.0, ["ring_toss_crate", "sandbag!", "pretzel_box", "popcorn_bucket"]),
    (0.55, 0.0, ["ring_toss_crate", "sandbag!", "pretzel_box", "popcorn_bucket"]),
    (0.0, 0.5, ["sandbag!", "lemonade_jug"]),
    (-0.6, 0.55, ["soda_cup", "tin_can_teal"]),
    (0.6, 0.55, ["soda_cup", "tin_can_teal"]),
    (0.0, -0.5, ["ring_toss_crate", "plush_box", "tin_can_red"]),
]), [""] * 4 + [PL, "cotton_candy_tub@-0.5 cotton_candy_tub@0 cotton_candy_tub@0.5", "tin_can_red@-0.5 tin_can_teal@0 tin_can_red@0.5"]),
    design="")

level(94, "rooftop_fair", "Knock 'Em Down", tagged(17, product_ids=CANS), 14, (9, 12), merge([
    bags([-0.5, 0, 0.5], 0.62) + " tin_can_red@-0.42,0.32 tin_can_teal@-0.14,0.32 tin_can_red@0.14,0.32 tin_can_teal@0.42,0.32 "
    "ring_toss_crate@-0.55,-0.3 ring_toss_crate@0.55,-0.3 tin_can_red@-0.14,-0.3 tin_can_teal@0.14,-0.3",
    "tin_can_teal@-0.5,0.62 tin_can_red@0,0.62 tin_can_teal@0.5,0.62 fair_plank@0,-0.3="],
    [""] * 2 + can_pyramid(-0.3, 4)),
    design="", balls={2: "burst", 5: "burst"})

level(95, "rooftop_fair", "Prize Booth", count(16), 15, (9, 12), [
    bags([-0.5, 0, 0.5], -0.62) + " ring_toss_crate@-0.6,-0.1 ring_toss_crate@0.6,-0.1 lemonade_jug@-0.17,-0.1 lemonade_jug@0.17,-0.1 " + bags([-0.5, 0.5], 0.55),
    bags([-0.5, 0, 0.5], -0.62) + " ring_toss_crate@-0.6,-0.1 ring_toss_crate@0.6,-0.1 tin_can_red@-0.17,-0.1 tin_can_teal@0.17,-0.1 plush_box@-0.5,0.55 plush_box@0.5,0.55",
    "fair_plank@0,-0.1=",
    "popcorn_bucket@-0.5,-0.1 popcorn_bucket@0,-0.1 popcorn_bucket@0.5,-0.1",
    "fair_plank@0,-0.1",
    "soda_cup@-0.45,-0.1 cotton_candy_tub@0,-0.1 soda_cup@0.45,-0.1",
], design="")

level(96, "rooftop_fair", "Grandstand", percent(95), 15, (10, 13), stacks([
    (-0.55, 0.55, ["sandbag!", "popcorn_bucket", "tin_can_red"]),
    (0.0, 0.55, ["sandbag!", "popcorn_bucket", "tin_can_red"]),
    (0.55, 0.55, ["sandbag!", "popcorn_bucket", "tin_can_red"]),
    (-0.56, 0.05, ["ring_toss_crate", "soda_cup", "tin_can_teal"]),
    (0.0, 0.05, ["ring_toss_crate", "soda_cup", "tin_can_teal"]),
    (0.56, 0.05, ["ring_toss_crate", "soda_cup", "tin_can_teal"]),
    (-0.3, -0.45, ["ring_toss_crate", "sandbag!", "pretzel_box", "cotton_candy_tub"]),
    (0.3, -0.45, ["ring_toss_crate", "sandbag!", "pretzel_box", "cotton_candy_tub"]),
]), design="")

level(97, "rooftop_fair", "High Striker", count(12), 15, (10, 13), stacks([
    (0.0, -0.1, ["ring_toss_crate", "sandbag!", "ring_toss_crate", "sandbag!", "ring_toss_crate", "sandbag!", "ring_toss_crate", "lemonade_jug"]),
    (-0.6, 0.4, ["sandbag!", "popcorn_bucket", "tin_can_red"]),
    (0.6, 0.4, ["sandbag!", "popcorn_bucket", "tin_can_red"]),
    (-0.58, -0.5, ["ring_toss_crate", "plush_box"]),
    (0.58, -0.5, ["ring_toss_crate", "plush_box"]),
]), design="", balls={2: "heavy", 5: "heavy", 8: "heavy"})

level(98, "rooftop_fair", "Prize Vault", tagged(10, product_ids=PRIZES), 15, (10, 13), stacks([
    (-0.56, 0.1, ["ring_toss_crate", "sandbag!", "plush_box"]),
    (0.0, 0.1, ["ring_toss_crate", "sandbag!", "plush_box"]),
    (0.56, 0.1, ["ring_toss_crate", "sandbag!", "plush_box"]),
    (-0.3, 0.6, ["sandbag!", "plush_box"]),
    (0.3, 0.6, ["sandbag!", "plush_box"]),
    (-0.3, -0.45, ["sandbag!", "sandbag!", "ring_toss_crate", "plush_box"]),
    (0.3, -0.45, ["sandbag!", "sandbag!", "ring_toss_crate", "plush_box"]),
]), design="")

level(99, "rooftop_fair", "Clean Sweep", percent(100), 16, (11, 14), merge([
    "ring_toss_crate@-0.55,0.4 tin_can_teal@0,0.4 ring_toss_crate@0.55,0.4 ring_toss_crate@-0.55,-0.35 lemonade_jug@0,-0.35 ring_toss_crate@0.55,-0.35",
    "fair_plank@0,0.4= ring_toss_crate@-0.55,-0.35 tin_can_red@0,-0.35 ring_toss_crate@0.55,-0.35"],
    [""] * 2 + can_pyramid(0.4, 3),
    [""] * 2 + ["fair_plank@0,-0.35=", zs("popcorn_bucket@-0.5 popcorn_bucket@0 popcorn_bucket@0.5", -0.35),
                zs("tin_can_teal@-0.5 tin_can_red@0 tin_can_teal@0.5", -0.35)]),
    design="")

_TZ = -0.3
level(100, "rooftop_fair", "Rooftop Fair Finale", count(24), 19, (12, 16), merge([
    bags([-0.5, 0, 0.5], 0.62) + " tin_can_red@-0.42,0.3 tin_can_teal@-0.14,0.3 tin_can_red@0.14,0.3 tin_can_teal@0.42,0.3 "
    "soda_cup@-0.85,0.1 soda_cup@0.85,0.1",
    "popcorn_bucket@-0.5,0.62 lemonade_jug@0,0.62 popcorn_bucket@0.5,0.62"],
    rows(_TZ, [
        "ring_toss_crate@-0.56 ring_toss_crate@0 ring_toss_crate@0.56",
        PL,
        "ring_toss_crate@-0.45 tin_can_teal@0 ring_toss_crate@0.45",
        "fair_plank=",
        "sandbag@-0.5! popcorn_bucket@0 sandbag@0.5!",
        "plush_box@-0.5 plush_box@0.5",
        "fair_plank="]) + can_pyramid(_TZ, 3)),
    design="", balls={4: "heavy", 7: "burst", 10: "heavy"})
