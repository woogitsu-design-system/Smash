#!/usr/bin/env python3
"""Colour-family share of a tower's visible front faces (the "is this tower brown?" proxy).

The gameplay camera looks down -Z, so the tower is rasterised in an orthographic front view (x / y, 1 cm cells):
every product paints its axis-aligned front silhouette, the piece nearest to the camera (largest z) wins a cell.
Families: brown = wood crates + brown cardboard (wood_crate*, shipping_box, cardboard_box_large), ice = ice_*,
colour = everything else. Share = cells of the family / all painted cells.

usage: python3 tools/gameplay/brown_share.py [--dir data/levels] [ids...]      (default: 21-40)
"""
import json, math, os, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BROWN = {"wood_crate", "wood_crate_small", "wood_crate_long", "shipping_box", "cardboard_box_large"}
CELL = 0.01


def family(pid):
    return "brown" if pid in BROWN else ("ice" if pid.startswith("ice_") else "colour")


def extents(dims, rot):
    """World-space half extents of the box `dims` after the level's rotation (multiples of 90 degrees about X / Y / Z)."""
    hx, hy, hz = dims[0] / 2, dims[1] / 2, dims[2] / 2
    rx, ry, rz = [round(r / 90.0) % 2 for r in rot]
    if rz: hx, hy = hy, hx          # lying along X
    if rx: hy, hz = hz, hy          # lying along Z
    if ry: hx, hz = hz, hx          # yaw
    return hx, hy, hz


def shares(level, products):
    grid = {}
    for p in level["products"]:
        d = products[p["product_id"]]["dimensions"]
        hx, hy, hz = extents(d, p.get("rotation_degrees", [0, 0, 0]))
        x, y, z = p["position"]
        fam = family(p["product_id"])
        for ix in range(math.floor((x - hx) / CELL + 0.5), math.floor((x + hx) / CELL + 0.5)):
            for iy in range(math.floor((y - hy) / CELL + 0.5), math.floor((y + hy) / CELL + 0.5)):
                cur = grid.get((ix, iy))
                if cur is None or z + hz > cur[0]:
                    grid[(ix, iy)] = (z + hz, fam)
    n = max(1, len(grid))
    out = {f: sum(1 for v in grid.values() if v[1] == f) / n for f in ("brown", "ice", "colour")}
    cnt = {f: sum(1 for p in level["products"] if family(p["product_id"]) == f) for f in ("brown", "ice", "colour")}
    return out, cnt


def main(argv):
    d = os.path.join(REPO, "data", "levels")
    if "--dir" in argv:
        i = argv.index("--dir"); d = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    ids = [int(a) for a in argv] or list(range(21, 41))
    products = {p["id"]: p for p in json.load(open(os.path.join(REPO, "data", "products.json")))["products"]}
    print("level  brown%  ice%  colour%   pieces brown/ice/colour")
    for i in ids:
        lv = json.load(open(os.path.join(d, "level_%02d.json" % i)))
        s, c = shares(lv, products)
        print("%5d  %5.1f  %5.1f  %5.1f     %d/%d/%d  %s" % (i, 100 * s["brown"], 100 * s["ice"], 100 * s["colour"],
                                                        c["brown"], c["ice"], c["colour"], lv.get("title", "")))


if __name__ == "__main__":
    main(sys.argv[1:])
