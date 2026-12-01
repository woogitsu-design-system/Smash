#!/usr/bin/env python3
"""Generate the Snack Smash product library: meshes (intact / damaged / debris) + texture atlas.

    python3 tools/products/gen_products.py [--only id,id]

Outputs (all regenerable, consumed by tools/products/build_products.gd):
    tools/products/build/products_albedo.png, products_mask.png   atlas sources
    tools/products/build/<id>.json                                 mesh data (base64 float arrays)
    tools/products/build/manifest.json
All art is original and procedural: no text, no logos, no brand layouts.
"""
from __future__ import annotations
import argparse
import json
import math
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshlib as ml
from meshlib import Mesh, lathe, loft, rbox, slab, merge, round_profile, torus, sphere, quad_grid, dent, crumple
import paint
from paint import (Sheet, Atlas, Swatches, hx, mix, lighten, darken, ellipse_pts, bezier, xf, smooth_closed,
                   star_pts, CARD, PRINT, GLOSSY, PAPER, FOIL, PAINTED_METAL, METAL, GOLD, GLASS, PLASTIC, ICE,
                   CLOTH, WOOD, MATTE)
import art
from catalog import CATALOG, BY_ID, write_json

OUT = Path(__file__).resolve().parent / "build"
DENS = 560.0          # logical px per metre on labels
ATLAS = Atlas(2048, gutter=6)
SW = Swatches()
ATLAS.add(SW.sheet)
PRODUCTS = {}
RNG = np.random.default_rng(7)


def product(pid):
    def deco(fn):
        PRODUCTS[pid] = fn
        return fn
    return deco


def dims(pid):
    return BY_ID[pid]["dimensions"]


def wrap_half(m):
    """Full-circle u (0..1, 0.5 = front) -> the sheet repeats twice, centred on the front and the back."""
    u = m.UV[:, :, 0] * 2 + 0.5
    base = np.floor(u.min(axis=1) + 1e-6)
    m.UV[:, :, 0] = u - base[:, None]
    return m


class Wrap:
    """Texture sheet for lathe products: full sheet width = half the circumference, repeated front/back."""

    def __init__(self, name, radius, y_top, y_bot, extra=0, base="#ffffff", pbr=GLOSSY, w=None):
        self.y_top, self.y_bot = y_top, y_bot
        self.W = w or int(round(math.pi * radius * DENS / 16)) * 16
        self.WH = int(round((y_top - y_bot) * DENS / 16)) * 16
        self.s = ATLAS.add(Sheet(name, self.W, self.WH + extra, base, pbr))
        self.name = name
        self.ppm_y = self.WH / (y_top - y_bot)
        self.ppm_x = self.W / (math.pi * radius)

    def py(self, y):
        return (self.y_top - y) * self.ppm_y

    @property
    def vmap(self):
        return (self.y_top, 0.0, self.y_bot, self.WH / self.s.h)

    def lathe(self, profile, seg, mat="main", **kw):
        return wrap_half(lathe(profile, seg, self.name, mat, vmap=self.vmap, **kw))

    def planar(self, x0, y0, size, radius):
        """planar tuple mapping a disc of `radius` metres onto the square (x0,y0,size) of the sheet."""
        s = self.s
        return ((x0 + size / 2) / s.w, (y0 + size / 2) / s.h, size / 2 / radius / s.w, size / 2 / radius / s.h)


def subdivide(profile, max_len=0.035):
    return ml.subdivide_polyline(profile, max_len)


def blob(r, seed, flat=0.55, uv=(0, 0), seg=10, rows=6):
    m = sphere(r, r * flat, r, seg, rows, SW.sheet.name, "main", flat_uv=uv)
    nz = ml.Noise(seed, 3.0 / r, 4)
    m.deform(lambda p: p * (1 + 0.28 * nz(p))[:, None] * np.array([1, 1, 1]))
    return m


def fit(fn, limit, segs=(24, 22, 20, 18, 16, 14, 12, 10, 8)):
    """Call fn(seg) with decreasing radial segment counts until the mesh fits the triangle budget."""
    m = None
    for seg in segs:
        m = fn(seg)
        if m.tris <= limit:
            return m
    return m


def piece(name, mesh):
    """Debris piece: recentre the mesh on its AABB centre; returns (name, mesh, position)."""
    c = mesh.recenter()
    return (name, mesh, [float(x) for x in c])


# =======================================================================================================
# glass highlights helper for wraps
# =======================================================================================================
def glass_streaks(s, W, y0, y1, col, a=0.5, xs=(0.3, 0.74), widths=(0.07, 0.03)):
    for x, w in zip(xs, widths):
        s.soft(lambda m: m.rrect(W * x - W * w / 2, y0, W * x + W * w / 2, y1, W * w / 2), W * w * 0.35, col, a)


# =======================================================================================================
# COLA BOTTLE
# =======================================================================================================
def _cola_parts(seg=24, fillet=4, cap_seg=42):
    R = 0.145
    wr = _cola_parts.wrap
    body = round_profile([(0, -0.31), (0.112, -0.31), (0.1435, -0.285), (0.1435, -0.02), (0.052, 0.12),
                          (0.047, 0.258), (0.058, 0.262), (0.058, 0.282), (0.03, 0.284)],
                         [0, 0, 0.03, 0.085, 0.075, 0.0, 0.004, 0.004, 0], fillet)
    glass = wr.lathe(body, seg, crease=60)
    label = wr.lathe([(0.1425, -0.25), (0.145, -0.246), (0.145, -0.056), (0.1425, -0.052)], seg, crease=30)
    red = SW.get("cap_red", "#dc2a20", (0.1, 0.3, 0.35))

    def flute(phi, r, y):
        w = np.clip((0.296 - y) / 0.03, 0, 1) if r > 0.055 else 0.0
        return 1 + 0.05 * w * np.cos(21 * phi)
    cap = lathe([(0.054, 0.258), (0.0715, 0.2585), (0.069, 0.29), (0.062, 0.305), (0.05, 0.31), (0, 0.31)], cap_seg,
                SW.sheet.name, flat_uv=red, rmod=flute, crease=65)
    return glass, label, cap


def _paint_cola():
    wr = Wrap("cola", 0.145, 0.29, -0.31, base="#32120a", pbr=GLASS)
    _cola_parts.wrap = wr
    s, W, H = wr.s, wr.W, wr.WH
    py = wr.py
    # cola through dark glass: almost black with warm caramel light on the edges
    lvl = 0.165
    s.grad_v(0, py(lvl), W, H, "#3a1309", "#170604")
    glass_streaks(s, W, py(lvl - 0.03), py(-0.27), "#8a3a16", 0.5)
    glass_streaks(s, W, py(lvl - 0.03), py(-0.27), "#ffd9a8", 0.4, xs=(0.285,), widths=(0.022,))
    glass_streaks(s, W, py(lvl - 0.03), py(-0.27), "#6a2a10", 0.45, xs=(0.92,), widths=(0.05,))
    # empty neck: clear glass (opaque fake, cool grey-blue with bright streaks)
    s.grad_v(0, 0, W, py(lvl), "#dcebef", "#a9c3cc")
    glass_streaks(s, W, 0, py(lvl + 0.01), "#ffffff", 0.75)
    s.rect_(0, py(lvl) - 2.5, W, py(lvl) + 1.5, "#7a3a1a")        # foam line at the liquid level
    s.rect_(0, py(lvl) - 4.5, W, py(lvl) - 2.5, "#f0d2a8", a=0.8)
    # thick glass at the base
    s.grad_v(0, py(-0.278), W, H, "#2a0e07", "#6a3216")
    # ---- label ----
    y0, y1 = py(-0.054), py(-0.248)
    lh = y1 - y0
    red, red_d, cream = "#e23a2c", "#b92318", "#fbe9c6"
    s.rect_(0, y0, W, y1, red, (0.0, 0.42, 0.0))
    s.grad_v(0, y0, W, y1, "#ee4a36", "#d42a22", a=1.0)
    for i in range(-4, 16):                                   # subtle diagonal rays
        x = i * W / 8
        s.poly([(x, y1), (x + W / 16, y1), (x + W / 16 + lh * 0.6, y0), (x + lh * 0.6, y0)], "#f25a40", a=0.5)
    s.rect_(0, y0, W, y0 + lh * 0.09, cream)
    s.rect_(0, y1 - lh * 0.09, W, y1, cream)
    s.rect_(0, y0 + lh * 0.115, W, y0 + lh * 0.14, cream)
    s.rect_(0, y1 - lh * 0.14, W, y1 - lh * 0.115, cream)
    cx, cy = W / 2, (y0 + y1) / 2
    r = lh * 0.46
    t = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    s.poly([(cx + (r * 1.12 + r * 0.05 * math.cos(14 * a)) * math.cos(a), cy + (r * 1.12 + r * 0.05 * math.cos(14 * a)) * math.sin(a)) for a in t], red_d)
    s.ell(cx, cy, r, col=cream)
    s.ring(cx, cy, r * 0.9, 1.6, red)
    art.tumbler(s, cx - r * 0.06, cy + r * 0.12, r * 1.12)
    # bubbles rising on the sides (tile across the seam)
    for (bx, by, br) in ((0.06, 0.7, 7), (0.13, 0.42, 5), (0.94, 0.62, 8), (0.87, 0.36, 5.5), (0.99, 0.3, 4),
                         (0.16, 0.72, 3.5), (0.83, 0.7, 3.5)):
        for dx in (-W, 0, W):
            s.ell(bx * W + dx, y0 + by * lh, br, col=cream)
            s.ell(bx * W + dx - br * 0.25, y0 + by * lh - br * 0.25, br * 0.45, col="#ffffff")


@product("cola_glass")
def cola_glass():
    glass, label, cap = _cola_parts()
    glass.set_mat("main")
    intact = glass + label + cap
    # debris: shards with the label on them + neck/cap + cola puddle blobs
    g2, l2, c2 = _cola_parts(seg=12, fillet=2, cap_seg=12)
    upper = g2.P[:, :, 1].mean(axis=1) > 0.06

    def neck_fn(seg):
        g, _, c = _cola_parts(seg=seg, fillet=2, cap_seg=seg)
        return g.select(g.P[:, :, 1].mean(axis=1) > 0.06) + c
    neck = fit(neck_fn, 290, (12, 10, 8))
    shell = g2.select(~upper) + l2
    seeds = [(0.6, -0.2), (2.2, -0.05), (3.6, -0.22), (5.0, -0.08), (4.2, -0.3)]
    shards = ml.shell_pieces(shell, seeds, 0.008)
    cola = SW.get("cola_liquid", "#2a0e06", GLASS)
    deb = [piece("Neck", neck)]
    deb += [piece(f"Shard{i + 1}", sh) for i, sh in enumerate(shards)]
    deb.append(piece("Splash1", blob(0.075, 11, 0.4, cola).translate(0.04, -0.2, 0.03)))
    deb.append(piece("Splash2", blob(0.05, 12, 0.45, cola).translate(-0.06, -0.05, -0.02)))
    return {"intact": intact, "debris": deb}


# =======================================================================================================
# ORANGE SODA BOTTLE (plastic)
# =======================================================================================================
def _orange_bottle_parts(seg=24, fillet=4, cap_seg=36, fine=False):
    wr = _orange_bottle_parts.wrap
    prof = round_profile([(0, -0.298), (0.06, -0.298), (0.09, -0.31), (0.125, -0.31), (0.145, -0.28), (0.145, -0.13),
                          (0.128, -0.085), (0.128, -0.05), (0.145, -0.005), (0.145, 0.085), (0.118, 0.17),
                          (0.052, 0.228), (0.05, 0.252), (0.062, 0.256), (0.062, 0.264), (0.04, 0.266)],
                         [0, 0.01, 0.008, 0.02, 0.03, 0.03, 0.02, 0.02, 0.03, 0.06, 0.07, 0.03, 0, 0.003, 0.003, 0],
                         fillet)
    if fine:
        prof = subdivide(prof, 0.03)

    def feet(phi, r, y):
        if y > -0.24:
            return 1.0
        return 1 - 0.035 * np.clip((-0.24 - y) / 0.05, 0, 1) * (0.5 + 0.5 * np.cos(5 * phi))
    body = wr.lathe(prof, seg, crease=60, rmod=feet)
    teal = SW.get("cap_teal", "#18a7b3", PLASTIC)

    def ridges(phi, r, y):
        return 1 + (0.03 * np.cos(18 * phi) if 0.05 < r else 0.0)
    cap = lathe([(0.05, 0.262), (0.066, 0.2625), (0.066, 0.298), (0.058, 0.31), (0, 0.31)], cap_seg, SW.sheet.name,
                flat_uv=teal, rmod=ridges, crease=60)
    return body, cap


def _paint_orange_bottle():
    wr = Wrap("orange_bottle", 0.145, 0.27, -0.31, base="#ff8a1a", pbr=PLASTIC)
    _orange_bottle_parts.wrap = wr
    s, W, H = wr.s, wr.W, wr.WH
    py = wr.py
    s.grad_v(0, py(0.15), W, H, "#ffa126", "#f06a0c")
    glass_streaks(s, W, py(0.14), py(-0.28), "#ffd27a", 0.6)
    # bubbles
    rng = np.random.default_rng(4)
    for _ in range(46):
        x, y, r = rng.uniform(0, W), rng.uniform(py(0.12), H - 6), rng.uniform(1.2, 3.2)
        s.ell(x, y, r, col="#ffd58a", a=0.75)
    # empty top (clear plastic)
    s.grad_v(0, 0, W, py(0.16), "#ffe9c2", "#ffd08a")
    glass_streaks(s, W, 0, py(0.17), "#ffffff", 0.7)
    s.rect_(0, py(0.16) - 1, W, py(0.16) + 2.5, "#ffbf5a")
    # label on the upper bulge
    y0, y1 = py(0.105), py(-0.03)
    lh = y1 - y0
    s.rect_(0, y0, W, y1, "#fff7e6", (0.0, 0.45, 0.0))
    s.rect_(0, y0, W, y0 + lh * 0.1, "#18a7b3")
    s.rect_(0, y1 - lh * 0.1, W, y1, "#18a7b3")
    for dx in (0, W):
        art.leaf(s, dx - 6, y0 + lh * 0.5, 30, 10, -25, "#4caf3a")
        art.leaf(s, dx + 6, y0 + lh * 0.5, 30, 10, 205, "#3f9f36")
        art.orange_slice(s, dx - 34, y0 + lh * 0.5, lh * 0.22, rot=20)
        art.orange_slice(s, dx + 34, y0 + lh * 0.5, lh * 0.22, rot=-10)
    cx, cy = W / 2, (y0 + y1) / 2
    art.orange_slice(s, cx - lh * 0.34, cy + lh * 0.02, lh * 0.36, rot=12)
    art.orange_whole(s, cx + lh * 0.3, cy + lh * 0.02, lh * 0.3)
    # ribs at the waist
    for yy in (-0.058, -0.068, -0.078):
        s.rect_(0, py(yy) - 1, W, py(yy) + 1, "#d95c08", a=0.55)


@product("orange_bottle")
def orange_bottle():
    intact = fit(lambda sg: merge(_orange_bottle_parts(seg=sg, fillet=3, cap_seg=sg)), 1950)
    dm = fit(lambda sg: merge(_orange_bottle_parts(seg=sg, fillet=2, cap_seg=sg, fine=True)), 1950)
    dent(dm, (0.13, -0.06, 0.07), 0.2, 0.06)
    dent(dm, (-0.1, 0.07, 0.11), 0.15, 0.04)
    dent(dm, (-0.05, -0.2, -0.14), 0.16, 0.035)
    crumple(dm, 5, 0.012, 14.0, 0.2)
    b3, c3 = _orange_bottle_parts(seg=12, fillet=1, cap_seg=12)
    juice = SW.get("orange_liquid", "#ff8f1c", GLASS)
    deb = [piece("Cap", c3.translate(0.02, 0, 0.05)),
           piece("Splash1", blob(0.07, 21, 0.4, juice).translate(0.05, -0.2, 0.06)),
           piece("Splash2", blob(0.05, 22, 0.45, juice).translate(-0.07, -0.1, 0.02)),
           piece("Splash3", blob(0.04, 23, 0.5, juice).translate(0.0, 0.05, -0.06))]
    return {"intact": intact, "damaged": dm, "debris": deb}


# =======================================================================================================
# CANS
# =======================================================================================================
def _can_parts(wr, seg=24, fillet=3, fine=False):
    side = round_profile([(0.108, -0.2345), (0.124, -0.2345), (0.15, -0.196), (0.15, 0.176), (0.132, 0.214),
                          (0.132, 0.2215), (0.137, 0.2255), (0.137, 0.2315), (0.133, 0.2345), (0.128, 0.2345)],
                         [0, 0.006, 0.02, 0.03, 0.012, 0, 0.003, 0.003, 0.002, 0], fillet)
    if fine:
        side = subdivide(side, 0.03)
    body = wr.lathe(side, seg, crease=55)
    metal = SW.get("metal_silver", "#dfe4ec", METAL)
    bottom = lathe([(0, -0.222), (0.085, -0.226), (0.108, -0.2345)], seg, SW.sheet.name, flat_uv=metal, crease=60)
    lid = lathe([(0.128, 0.2345), (0.124, 0.224), (0.06, 0.2235), (0, 0.2235)], seg, wr.name,
                planar=wr.planar(0, wr.WH, 96, 0.128), crease=50)
    tab = rbox((0.046, 0.005, 0.07), 0.0024, SW.sheet.name, bev=1, flat_uv=SW.get("metal_tab", "#eef1f6", METAL))
    tab.translate(0, 0.2275, 0.02)
    return body, bottom, lid, tab


def _paint_can_lid(wr):
    s = wr.s
    x0, y0, n = 0, wr.WH, 96
    s.rect_(x0, y0, x0 + n, y0 + n, "#d4dae4", METAL)
    cx, cy = x0 + n / 2, y0 + n / 2
    for rr, c in ((46, "#c2c9d6"), (40, "#e6eaf1"), (34, "#cfd5e0")):
        s.ell(cx, cy, rr, col=c)
    s.ell(cx, cy - 14, 11, 15, "#9aa3b4")           # mouth score (towards the back)
    s.ell(cx, cy - 14, 8.5, 12, "#b9c1cf")
    s.soft(lambda m: m.ell(cx - 12, cy + 8, 20, 9, rot=-35), 5, "#ffffff", 0.7)


def _can_base(name, top, bot):
    wr = Wrap(name, 0.15, 0.2345, -0.2345, extra=96, base=top, pbr=PAINTED_METAL, w=256)
    s, W, H = wr.s, wr.W, wr.WH
    s.grad_v(0, 0, W, H, top, bot)
    return wr, s, W, H


def _can_metal_bands(wr, s, W, H):
    silver, hi = "#d6dce6", "#f4f7fb"
    yt = wr.py(0.18)
    yb = wr.py(-0.2)
    s.grad_v(0, 0, W, yt, "#eef2f7", "#aeb7c6", pbr=METAL)
    s.rect_(0, yt - 2.5, W, yt, hi, METAL)
    s.grad_v(0, yb, W, H, "#b4bccb", "#e9edf3", pbr=METAL)
    s.rect_(0, yb, W, yb + 2, hi, METAL)
    _paint_can_lid(wr)


def _paint_soda_blue():
    wr, s, W, H = _can_base("soda_blue", "#2a6df0", "#102fa8")
    PRODUCTS["soda_blue"].wrap = wr
    cx = W / 2
    # angular light-blue energy shards behind
    for (pts, c, a) in (([(0, H * 0.72), (W * 0.42, H * 0.3), (W * 0.6, H * 0.34), (W * 0.12, H * 0.86)], "#49a2ff", 0.75),
                        ([(W * 0.5, H * 0.74), (W, H * 0.3), (W, H * 0.44), (W * 0.64, H * 0.84)], "#49a2ff", 0.75),
                        ([(0, H * 0.3), (W * 0.2, H * 0.14), (W * 0.36, H * 0.16), (0, H * 0.44)], "#1d47c8", 0.8)):
        s.poly(pts, c, a=a)
    s.soft(lambda m: m.ell(cx, H * 0.5, W * 0.3, H * 0.3), 18, "#5fb4ff", 0.55)
    art.lightning(s, cx + 2, H * 0.5, H * 0.56, rot=8)
    for (bx, by, br) in ((0.14, 0.34, 9), (0.24, 0.2, 5), (0.08, 0.58, 6), (0.86, 0.66, 10), (0.76, 0.8, 5.5),
                         (0.93, 0.44, 6), (0.7, 0.24, 4), (0.3, 0.74, 4.5), (0.2, 0.84, 3)):
        art.bubble(s, bx * W, by * H, br, "#c8ecff")
    art.sparkle(s, W * 0.7, H * 0.4, 9, "#ffffff", 0.95)
    art.sparkle(s, W * 0.3, H * 0.6, 6, "#ffffff", 0.9, 20)
    # thin yellow pinstripes
    s.rect_(0, wr.py(0.168), W, wr.py(0.168) + 3, "#ffd21f")
    s.rect_(0, wr.py(-0.19) - 3, W, wr.py(-0.19), "#ffd21f")
    _can_metal_bands(wr, s, W, H)


def _paint_soda_lime():
    wr, s, W, H = _can_base("soda_lime", "#7fd43a", "#2c9a34")
    PRODUCTS["soda_lime"].wrap = wr
    for i in range(-3, 10):                                  # diagonal stripes
        x = i * W / 5
        s.poly([(x, H), (x + W / 10, H), (x + W / 10 + H * 0.45, 0), (x + H * 0.45, 0)], "#a4e85a", a=0.45)
    green_r, green_p, green_s = "#3da030", "#c9f07a", "#e4ff9e"
    art.orange_slice(s, W * 0.5, H * 0.47, H * 0.25, rind=green_r, pulp="#b5e85a", seg=green_p, pith="#f4ffd6", rot=10)
    art.orange_slice(s, W * 0.5 + H * 0.26, H * 0.7, H * 0.13, rind=green_r, pulp="#b5e85a", seg=green_p,
                     pith="#f4ffd6", rot=40)
    art.orange_slice(s, W * 0.5 - H * 0.27, H * 0.28, H * 0.11, rind=green_r, pulp="#b5e85a", seg=green_p,
                     pith="#f4ffd6", rot=-20)
    for dx in (0, W):
        art.orange_slice(s, dx, H * 0.56, H * 0.14, rind="#f5c518", pulp="#ffe45a", seg="#fff08a", pith="#fffbe0", rot=5)
        art.leaf(s, dx + 4, H * 0.33, 34, 12, -60, "#2f8a2c")
        art.leaf(s, dx - 4, H * 0.33, 30, 11, -120, "#3fa536")
    for (bx, by, br) in ((0.2, 0.62, 6), (0.26, 0.76, 4), (0.8, 0.3, 6), (0.74, 0.2, 3.5), (0.84, 0.52, 3.5),
                         (0.16, 0.44, 3.5)):
        art.bubble(s, bx * W, by * H, br, "#f0ffd0")
    s.rect_(0, wr.py(0.168), W, wr.py(0.168) + 3, "#ffe45a")
    s.rect_(0, wr.py(-0.19) - 3, W, wr.py(-0.19), "#ffe45a")
    _can_metal_bands(wr, s, W, H)


def _paint_apple_can():
    wr, s, W, H = _can_base("apple_can", "#ee3a34", "#b3141e")
    PRODUCTS["apple_can"].wrap = wr
    cx, cy = W / 2, H * 0.5
    for i in range(12):                                     # soft sunburst
        a0 = i * 30 + 6
        s.poly([(cx, cy)] + ellipse_pts(cx, cy, W, W, 0, 4, a0, a0 + 15), "#f8594a", a=0.4)
    s.ell(cx, cy, H * 0.3, col="#fff3da")
    s.ring(cx, cy, H * 0.3, 3, "#ffc84a")
    art.apple(s, cx, cy + H * 0.025, H * 0.185)
    for dx in (0, W):
        art.apple(s, dx, H * 0.36, H * 0.07, col="#ffd9a0")
        art.apple(s, dx, H * 0.68, H * 0.055, col="#ffd9a0")
        art.leaf(s, dx - 24, H * 0.52, 22, 8, 30, "#7fd45a")
        art.leaf(s, dx + 24, H * 0.52, 22, 8, 150, "#7fd45a")
    s.rect_(0, wr.py(0.168), W, wr.py(0.168) + 3, "#ffc84a")
    s.rect_(0, wr.py(-0.19) - 3, W, wr.py(-0.19), "#ffc84a")
    _can_metal_bands(wr, s, W, H)


def _can_product(pid):
    def build():
        wr = PRODUCTS[pid].wrap
        intact = merge(_can_parts(wr))
        dm = fit(lambda sg: merge(_can_parts(wr, seg=sg, fine=True)), 1950)
        seed = sum(map(ord, pid))
        dent(dm, (0.12, 0.03, 0.1), 0.17, 0.055)
        dent(dm, (-0.13, -0.09, 0.05), 0.14, 0.04)
        dent(dm, (0.02, 0.1, -0.15), 0.13, 0.035)
        crumple(dm, seed, 0.006, 16.0, 0.15)
        return {"intact": intact, "damaged": dm, "debris": []}
    build.wrap = None
    PRODUCTS[pid] = build


for _pid in ("soda_blue", "soda_lime", "apple_can"):
    _can_product(_pid)


# =======================================================================================================
# JAM JARS  (+ tall candied-orange jar)
# =======================================================================================================
JAR_STYLES = {
    "jam_red": dict(jam="#c8142c", dark="#8a0a1e", light="#ff5a5e", cloth="#e2363a", fruit="strawberry"),
    "jam_orange": dict(jam="#f58a16", dark="#c85a08", light="#ffc45a", cloth="#f39832", fruit="apricot"),
    "jam_blue": dict(jam="#4a2f9e", dark="#2a1a6a", light="#8a74e6", cloth="#3f78e0", fruit="blueberries"),
    "orange_jar": dict(jam="#ffab2e", dark="#e07812", light="#ffd27a", cloth="#e2363a", fruit="balls"),
}


def _jar_geo(pid):
    """(R, half_height, neck_y) per jar."""
    d = dims(pid)
    return d[0] / 2, d[1] / 2


def _jar_parts(pid, seg=24, fillet=4, cloth_seg=30, string=True):
    wr = PRODUCTS[pid].wrap
    R, hh = _jar_geo(pid)
    top = hh
    ys = top - 0.095                                         # shoulder start
    body = round_profile([(0, -hh), (R - 0.045, -hh), (R - 0.006, -hh + 0.022), (R, -hh + 0.11 if hh < 0.2 else -hh + 0.16),
                          (R - 0.004, ys - 0.03), (R - 0.03, ys + 0.012), (R - 0.047, ys + 0.03), (R - 0.047, top - 0.062)],
                         [0, 0.012, 0.03, 0.2, 0.05, 0.025, 0.012, 0], fillet)
    glass = wr.lathe(body, seg, crease=60)
    rl = R - 0.04                                            # lid radius
    prof = [(0, top), (rl * 0.55, top), (rl * 0.9, top - 0.004), (rl + 0.004, top - 0.014), (rl + 0.006, top - 0.034),
            (rl + 0.006, top - 0.05), (rl - 0.002, top - 0.066), (rl + 0.012, top - 0.086), (rl + 0.022, top - 0.104)][::-1]
    N = 10

    def folds(phi, r, y):
        k = np.clip((top - 0.052 - y) / 0.052, 0, 1)
        return 1 + (0.012 + 0.04 * k) * k * np.cos(N * phi + 0.6) + 0.012 * k * np.cos(3 * phi + 1.0)
    cloth = lathe(prof, cloth_seg, wr.name, rmod=folds, crease=70)
    # polar "draped cloth" uv: radius = arc length from the centre
    arc = {}
    p = np.array(prof[::-1])
    acc = 0.0
    arcs = [0.0]
    for i in range(1, len(p)):
        acc += float(np.linalg.norm(p[i] - p[i - 1]))
        arcs.append(acc)
    ys_ = p[:, 1]
    gs = wr.gingham                                         # (x0, y0, size) logical px
    pts = cloth.P.reshape(-1, 3)
    s_arc = np.interp(-pts[:, 1], -ys_, arcs)                # y decreases along the profile
    s_arc = np.where(np.hypot(pts[:, 0], pts[:, 2]) < 1e-6, 0.0, s_arc)
    ang = np.arctan2(pts[:, 0], pts[:, 2])
    k = (gs[2] / 2 - 2) / arcs[-1]
    u = (gs[0] + gs[2] / 2 + np.sin(ang) * s_arc * k) / wr.s.w
    v = (gs[1] + gs[2] / 2 + np.cos(ang) * s_arc * k) / wr.s.h
    cloth.UV = np.stack([u, v], axis=1).reshape(-1, 3, 2)
    under = cloth.select(cloth.P[:, :, 1].mean(axis=1) < top - 0.064).copy().flip()
    under.sg[:] = under.sg + 5000
    under.tint(lambda pp, c: c * 0.72)
    parts = [glass, cloth, under]
    if string:
        tan = SW.get("string", "#f0dcae", CLOTH)
        parts.append(torus(rl + 0.0005, 0.0055, top - 0.066, 20, 5, SW.sheet.name, flat_uv=tan))
        for sx in (-1, 1):
            loop = torus(0.014, 0.004, 0, 8, 4, SW.sheet.name, flat_uv=tan).rotate("x", 90).scale(1.2, 0.8, 1)
            loop.rotate("z", sx * 25).translate(sx * 0.017, top - 0.066, rl + 0.006)
            parts.append(loop)
            tail = sphere(0.004, 0.02, 0.004, 5, 3, SW.sheet.name, flat_uv=tan).rotate("z", sx * 18)
            parts.append(tail.translate(sx * 0.008, top - 0.09, rl + 0.012))
        parts.append(sphere(0.007, 0.006, 0.006, 6, 4, SW.sheet.name, flat_uv=tan).translate(0, top - 0.066, rl + 0.007))
    return parts


def _paint_jar(pid):
    st = JAR_STYLES[pid]
    R, hh = _jar_geo(pid)
    wr = Wrap(pid, R, hh - 0.06, -hh, extra=160, base=st["jam"], pbr=GLASS, w=320)
    PRODUCTS[pid].wrap = wr
    wr.gingham = (0, wr.WH, 160)
    s, W, H = wr.s, wr.W, wr.WH
    py = wr.py
    jam, dark, light = st["jam"], st["dark"], st["light"]
    s.grad_v(0, 0, W, H, mix(jam, light, 0.1), mix(jam, dark, 0.6))
    if st["fruit"] == "balls":
        # candied orange spheres packed in the jar
        rng = np.random.default_rng(9)
        rr = W * 0.068
        row = 0
        y = H - rr * 0.9
        while y > py(hh - 0.11) - rr:
            off = (row % 2) * rr
            x = -rr + off
            while x < W + rr:
                jx, jy = rng.uniform(-2, 2), rng.uniform(-2, 2)
                for dx in (0,):
                    art.orange_whole(s, x + jx + dx, y + jy, rr, col=mix("#ff9a1f", "#ffb640", rng.uniform(0, 1)), leaf_rot=0) \
                        if False else _candied(s, x + jx, y + jy, rr, rng)
                x += rr * 2.0
            y -= rr * 1.72
            row += 1
    else:
        # fruit bits / seeds suspended in the jam
        s.speckle(0, py(hh - 0.1), W, H, 70, 1.2, 3.4, [mix(jam, dark, 0.7), mix(jam, light, 0.6)], seed=3, a=0.8)
        if st["fruit"] == "strawberry":
            s.speckle(0, py(hh - 0.1), W, H, 60, 0.8, 1.3, ["#ffd98a"], seed=5, a=0.9)
    glass_streaks(s, W, py(hh - 0.1), H - 8, lighten(light, 0.35), 0.6, xs=(0.14, 0.9), widths=(0.05, 0.022))
    glass_streaks(s, W, py(hh - 0.1), H - 8, "#ffffff", 0.5, xs=(0.125,), widths=(0.014,))
    # air gap + glass neck at the top, thick glass at the base
    s.grad_v(0, 0, W, py(hh - 0.105), lighten(light, 0.55), lighten(light, 0.25))
    s.rect_(0, py(hh - 0.105) - 1, W, py(hh - 0.105) + 2, lighten(light, 0.7))
    s.grad_v(0, py(-hh + 0.022), W, H, mix(jam, dark, 0.5), lighten(light, 0.35))
    s.rect_(0, py(-hh + 0.024) - 1, W, py(-hh + 0.024) + 1, lighten(light, 0.6), a=0.8)
    # paper label
    cream = "#fff4dc"
    if st["fruit"] != "balls":
        lx0, lx1 = W * 0.24, W * 0.76
        ly0, ly1 = py(hh - 0.135), py(-hh + 0.05)
        s.rrect(lx0 - 2, ly0 - 2, lx1 + 2, ly1 + 2, 12, mix(jam, dark, 0.5), a=0.5)
        s.rrect(lx0, ly0, lx1, ly1, 11, cream, PAPER)
        s.rrect(lx0 + 5, ly0 + 5, lx1 - 5, ly1 - 5, 7, st["cloth"])
        s.rrect(lx0 + 7.5, ly0 + 7.5, lx1 - 7.5, ly1 - 7.5, 5, cream)
        cx, cy = W / 2, (ly0 + ly1) / 2
        r = (ly1 - ly0) * 0.3
        getattr(art, st["fruit"])(s, cx, cy + r * 0.12, r)
    else:
        ly0, ly1 = py(-hh + 0.13), py(-hh + 0.045)
        cx, cy = W / 2, (ly0 + ly1) / 2
        s.ell(cx, cy, (ly1 - ly0) * 0.85, (ly1 - ly0) * 0.5, cream, PAPER)
        s.ring(cx, cy, 1, 1, cream)
        s.poly(ellipse_pts(cx, cy, (ly1 - ly0) * 0.78, (ly1 - ly0) * 0.43, 0, 40), "#e2363a")
        s.poly(ellipse_pts(cx, cy, (ly1 - ly0) * 0.72, (ly1 - ly0) * 0.38, 0, 40), cream)
        art.orange_slice(s, cx - 16, cy, (ly1 - ly0) * 0.3, rot=15)
        art.orange_slice(s, cx + 16, cy, (ly1 - ly0) * 0.3, rot=-30)
        art.leaf(s, cx - 3, cy - 2, 16, 6, -90, "#4caf3a")
    # gingham cloth
    art.gingham(s, 0, wr.WH, 160, wr.WH + 160, st["cloth"], cell=10.0, pbr=CLOTH)


def _candied(s, x, y, r, rng):
    col = mix("#ff9418", "#ffbe3c", rng.uniform(0, 1))
    s.ell(x, y, r, col=darken(col, 0.25))
    s.ell(x - r * 0.06, y - r * 0.08, r * 0.92, col=col)
    s.ell(x - r * 0.3, y - r * 0.34, r * 0.3, r * 0.22, "#fff0b8", a=0.85)
    s.ell(x + r * 0.2, y + r * 0.25, r * 0.5, r * 0.4, darken(col, 0.12), a=0.5)


def _jar_product(pid):
    def build():
        st = JAR_STYLES[pid]
        intact = fit(lambda sg: merge(_jar_parts(pid, seg=sg, fillet=3, cloth_seg=sg + 4)), 1950, (22, 20, 18, 16))
        R, hh = _jar_geo(pid)
        low = _jar_parts(pid, seg=16, fillet=2, cloth_seg=14, string=False)
        lid = low[1] + low[2]
        seeds = [(0.4, -hh * 0.5), (2.0, 0.0), (3.14, -hh * 0.6), (4.4, 0.02), (5.5, -hh * 0.4)]
        if hh > 0.2:
            seeds += [(1.2, hh * 0.3)]
        shards = ml.shell_pieces(low[0], seeds, 0.009)
        jam = SW.get(pid + "_jam", st["jam"], GLASS)
        deb = [piece("Lid", lid)] + [piece(f"Shard{i + 1}", sh) for i, sh in enumerate(shards)]
        seed = sum(map(ord, pid))
        if st["fruit"] == "balls":
            for i, (x, y, z) in enumerate(((0.05, -0.12, 0.04), (-0.06, -0.02, -0.03))):
                cl = merge([sphere(0.034, 0.034, 0.034, 8, 5, SW.sheet.name, flat_uv=jam).translate(*o)
                            for o in ((0, 0, 0), (0.06, 0.01, 0.01), (0.02, 0.05, 0.03), (0.03, 0.0, -0.055))])
                deb.append(piece(f"Fruit{i + 1}", cl.translate(x, y, z)))
        else:
            deb.append(piece("Jam1", blob(0.085, seed, 0.45, jam).translate(0.02, -hh * 0.5, 0.02)))
            deb.append(piece("Jam2", blob(0.055, seed + 1, 0.5, jam).translate(-0.06, 0.0, -0.03)))
        return {"intact": intact, "debris": deb[:8]}
    build.wrap = None
    PRODUCTS[pid] = build


for _pid in JAR_STYLES:
    _jar_product(_pid)


# =======================================================================================================
# CHIPS TUBE
# =======================================================================================================
def _chips_parts(seg=24, fillet=3, fine=False, lid_on=True):
    wr = PRODUCTS["chips_tube"].wrap
    side = [(0.136, -0.262), (0.141, -0.27), (0.15, -0.266), (0.15, -0.25), (0.146, -0.246), (0.146, 0.228)]
    side = round_profile(side, [0, 0.003, 0.004, 0.002, 0, 0], fillet)
    if fine:
        side = subdivide(side, 0.03)
    body = wr.lathe(side, seg, crease=50)
    metal = SW.get("metal_silver", "#dfe4ec", METAL)
    bottom = lathe([(0, -0.262), (0.136, -0.262)], seg, SW.sheet.name, flat_uv=metal)
    lid_side = round_profile([(0.146, 0.228), (0.15, 0.23), (0.15, 0.258), (0.144, 0.27), (0.13, 0.27), (0.125, 0.264)],
                             [0, 0.002, 0.006, 0.006, 0.003, 0], fillet)
    lid = wr.lathe(lid_side, seg, crease=50)
    lid_top = lathe([(0.125, 0.264), (0, 0.264)], seg, wr.name, planar=wr.planar(0, wr.WH, 96, 0.13))
    if lid_on:
        return [body, bottom, lid, lid_top]
    foil = SW.get("foil_inside", "#cfd6e2", METAL)
    rim = lathe([(0.146, 0.228), (0.146, 0.232), (0.14, 0.232), (0.14, 0.2), (0, 0.2)], seg, SW.sheet.name, flat_uv=foil,
                crease=40)
    return [body, bottom, rim], lid + lid_top


def _paint_chips():
    wr = Wrap("chips_tube", 0.15, 0.27, -0.27, extra=96, base="#f58518", pbr=GLOSSY, w=256)
    PRODUCTS["chips_tube"].wrap = wr
    s, W, H = wr.s, wr.W, wr.WH
    py = wr.py
    s.grad_v(0, 0, W, H, "#fb8c1c", "#e9650c")
    cx = W / 2
    # darker rounded panel behind the chips
    s.soft(lambda m: m.ell(cx, H * 0.5, W * 0.36, H * 0.34), 10, "#ffa42e", 0.35)
    for (oy, rot, sc) in ((0.28, -14, 1.0), (0.0, 8, 1.05), (-0.27, -10, 0.98)):
        art.chip(s, cx + (4 if rot > 0 else -3), H * (0.5 + oy * 0.6), W * 0.275 * sc, H * 0.095 * sc, rot)
    # side decoration: little chips + dots, tiles over the seam
    for dx in (0, W):
        art.chip(s, dx, H * 0.3, W * 0.1, H * 0.036, 25)
        art.chip(s, dx, H * 0.7, W * 0.1, H * 0.036, -20)
        for (ox, oy, r) in ((-26, 0.5, 3.5), (24, 0.47, 2.5), (-14, 0.14, 2.5), (18, 0.86, 3)):
            s.ell(dx + ox, H * oy, r, col="#ffd84a")
    # cream zig-zag bands
    for yb in (py(0.2), py(-0.215)):
        s.rect_(0, yb - 9, W, yb + 9, "#fff0c8")
        n = 16
        zz = [(i * W / n, yb + (5 if i % 2 else -5)) for i in range(n + 1)]
        s.line(zz, 3.2, "#f0601a")
    # plastic lid (cream) and metal bottom rim
    s.grad_v(0, 0, W, py(0.2285), "#fffaf0", "#f0e4cc", pbr=PLASTIC)
    s.rect_(0, py(0.2285) - 2, W, py(0.2285), "#d9c8a8")
    s.grad_v(0, py(-0.246), W, H, "#b4bccb", "#eef1f6", pbr=METAL)
    # lid top: cream plastic rim around a silver foil seal
    x0, y0, n = 0, wr.WH, 96
    s.rect_(x0, y0, x0 + n, y0 + n, "#f6ecd8", PLASTIC)
    c = (x0 + n / 2, y0 + n / 2)
    s.ell(*c, 41, col="#e6d6b6", pbr=PLASTIC)
    s.ell(*c, 38, col="#fbf3e2", pbr=PLASTIC)
    s.ring(c[0], c[1], 27, 2.2, "#eadcc0", PLASTIC)
    s.ell(*c, 7, col="#eadcc0", pbr=PLASTIC)


def chip_mesh(rx=0.062, rz=0.043, bend=0.02, nr=4, na=12):
    sh = MISC()
    def fn(S, T):
        a = T * 2 * np.pi
        x = rx * S * np.cos(a)
        z = rz * S * np.sin(a)
        y = bend * ((x / rx) ** 2 - (z / rz) ** 2)
        return np.stack([x, y, z], axis=-1)
    m = quad_grid(fn, nr, na, sh.name, two_sided=0.0035, crease=80)
    x0, y0, w, h = MISC.chip
    pts = m.P.reshape(-1, 3)
    u = (x0 + w / 2 + pts[:, 0] / rx * (w / 2 - 3)) / sh.w
    v = (y0 + h / 2 + pts[:, 2] / rz * (h / 2 - 3)) / sh.h
    m.UV = np.stack([u, v], axis=1).reshape(-1, 3, 2)
    return m


@product("chips_tube")
def chips_tube():
    intact = merge(_chips_parts())
    def dm_fn(sg):
        m = merge(_chips_parts(seg=sg, fine=True, lid_on=False)[0])
        for (x, z, ry, rx_) in ((0.0, 0.01, 20, 62), (0.03, -0.02, 110, 70), (-0.04, 0.0, 200, 55)):
            m = m + chip_mesh().rotate("x", rx_).rotate("y", ry).translate(x, 0.218, z)
        return m
    dm = fit(dm_fn, 1950)
    dent(dm, (0.12, 0.02, 0.1), 0.2, 0.045)
    dent(dm, (-0.14, -0.12, 0.03), 0.16, 0.035)
    crumple(dm, 31, 0.007, 12.0, 0.18)
    ml.clamp_to(dm, np.array(dims("chips_tube")) / 2)
    _, lid = _chips_parts(seg=14, fillet=1, lid_on=False)
    deb = [piece("Lid", lid.translate(0.03, 0.0, 0.04))]
    for i, (x, y, z, r1, r2) in enumerate(((0.05, 0.2, 0.05, 30, 20), (-0.04, 0.16, 0.06, 100, -30), (0.0, 0.12, -0.04, 200, 45),
                                           (0.06, 0.08, 0.0, 300, 10), (-0.05, 0.22, -0.02, 150, -15))):
        deb.append(piece(f"Chip{i + 1}", chip_mesh().rotate("x", r2).rotate("y", r1).translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


# =======================================================================================================
# PEANUT TIN
# =======================================================================================================
def _peanut_parts(seg=24, fillet=3, fine=False):
    wr = PRODUCTS["peanut_tin"].wrap
    hh = 0.18
    side = round_profile([(0.15, -hh), (0.17, -hh + 0.004), (0.17, -hh + 0.02), (0.165, -hh + 0.024), (0.165, hh - 0.05),
                          (0.17, hh - 0.046), (0.17, hh - 0.012), (0.16, hh), (0.146, hh), (0.14, hh - 0.008)],
                         [0, 0.004, 0.003, 0, 0, 0.003, 0.01, 0.006, 0.002, 0], fillet)
    if fine:
        side = subdivide(side, 0.03)
    body = wr.lathe(side, seg, crease=50)
    gold = SW.get("metal_gold", "#f2c14a", GOLD)
    lid = lathe([(0.14, hh - 0.008), (0.05, hh - 0.008), (0.03, hh - 0.004), (0, hh - 0.004)], seg, wr.name,
                planar=wr.planar(0, wr.WH, 96, 0.14))
    bottom = lathe([(0, -hh + 0.006), (0.14, -hh + 0.006), (0.15, -hh)], seg, SW.sheet.name, flat_uv=gold)
    return [body, lid, bottom]


def _paint_peanut():
    wr = Wrap("peanut_tin", 0.17, 0.18, -0.18, extra=96, base="#cc1f2a", pbr=PAINTED_METAL, w=304)
    PRODUCTS["peanut_tin"].wrap = wr
    s, W, H = wr.s, wr.W, wr.WH
    py = wr.py
    s.grad_v(0, 0, W, H, "#e32a30", "#a8131f")
    cx, cy = W / 2, H * 0.53
    for dx in (0, W):
        art.peanut(s, dx - 4, H * 0.42, 17, 35, PAINTED_METAL)
        art.peanut(s, dx + 6, H * 0.66, 15, -30, PAINTED_METAL)
    s.ell(cx, cy, W * 0.3, H * 0.31, "#f5c14a")
    s.ell(cx, cy, W * 0.285, H * 0.29, "#fff3d6")
    art.peanut(s, cx - 8, cy - 12, W * 0.16, -18)
    art.peanut(s, cx + 12, cy + 16, W * 0.15, 24)
    for (ox, oy) in ((-0.2, 0.2), (0.21, -0.16)):
        s.ell(cx + ox * W, cy + oy * H, 7, 5, "#c8813a")
        s.ell(cx + ox * W - 1, cy + oy * H - 1, 5, 3.5, "#e6a85c")
    # gold bands + lid
    gold_hi, gold_lo = "#ffe08a", "#d99a2a"
    s.grad_v(0, 0, W, py(0.13), gold_hi, gold_lo, pbr=GOLD)
    s.rect_(0, py(0.13), W, py(0.13) + 3, "#fff0b0", GOLD)
    s.grad_v(0, py(-0.155), W, H, gold_lo, gold_hi, pbr=GOLD)
    s.rect_(0, py(-0.155) - 3, W, py(-0.155), "#fff0b0", GOLD)
    x0, y0, n = 0, wr.WH, 96
    s.rect_(x0, y0, x0 + n, y0 + n, "#e9b63e", GOLD)
    c = (x0 + n / 2, y0 + n / 2)
    for rr, col in ((44, "#d9a030"), (38, "#f6cf62"), (28, "#e0aa38"), (24, "#f6cf62")):
        s.ell(*c, rr, col=col, pbr=GOLD)
    s.soft(lambda m: m.ell(c[0] - 10, c[1] + 10, 22, 8, rot=-40), 5, "#fff6c8", 0.8)


def peanut_mesh(r=0.03, uv=None):
    uv = uv or SW.get("peanut_shell", "#e2b06a", (0, 0.75, 0))
    prof = [(0.0, -1.0), (0.42, -0.86), (0.56, -0.5), (0.4, 0.0), (0.56, 0.5), (0.42, 0.86), (0.0, 1.0)]
    m = lathe([(a * r, b * r * 1.05) for a, b in prof], 8, SW.sheet.name, flat_uv=uv, crease=80)
    return m.rotate("z", 90)


@product("peanut_tin")
def peanut_tin():
    intact = merge(_peanut_parts())
    dm = merge(_peanut_parts(fine=True))
    dent(dm, (0.14, 0.02, 0.1), 0.18, 0.05)
    dent(dm, (-0.12, -0.06, -0.12), 0.15, 0.035)
    crumple(dm, 77, 0.005, 14.0, 0.15)
    deb = []
    for i, (x, y, z) in enumerate(((0.05, 0.1, 0.06), (-0.06, 0.04, 0.03), (0.0, -0.05, -0.05), (0.07, -0.1, 0.0))):
        cl = merge([peanut_mesh().rotate("y", 50 * k + 30 * i).rotate("x", 20 * k).translate(*o)
                    for k, o in enumerate(((0, 0, 0), (0.05, 0.02, 0.03), (-0.02, 0.03, -0.04)))])
        deb.append(piece(f"Peanuts{i + 1}", cl.translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


# =======================================================================================================
# misc debris art sheet (cookie, chip, cracker top views)
# =======================================================================================================
class _Misc:
    def __init__(self):
        self.s = None

    def __call__(self):
        if self.s is None:
            s = ATLAS.add(Sheet("misc", 256, 224, "#2a1a13", MATTE))
            self.s = s
            self.cookie = (0, 0, 128, 128)
            s.rect_(0, 0, 128, 128, "#241610", (0, 0.8, 0))
            art.cookie(s, 64, 64, 58)
            self.chip = (128, 0, 128, 96)
            s.rect_(128, 0, 256, 96, "#f0a828", (0, 0.6, 0))
            s.ell(192, 48, 62, 46, "#ffcf3a")
            s.soft(lambda m: m.ell(192, 70, 56, 20), 8, "#f0a020", 0.8)
            s.soft(lambda m: m.ell(180, 28, 36, 12), 7, "#fff0a0", 0.85)
            for k in (-0.5, 0.0, 0.5):
                pts = [(192 + x, 48 + k * 46 + 9 * math.sin(x / 62 * 2.6 + k * 2)) for x in np.linspace(-50, 50, 14)]
                s.line(pts, 2.6, "#e9a21c", a=0.9)
            self.cracker = (0, 128, 96, 96)
            s.rect_(0, 128, 96, 224, "#c08030", (0, 0.7, 0))
            art.cracker(s, 48, 176, 43)
            self.ring = (96, 128, 64, 64)
            s.rect_(96, 128, 160, 192, "#f3b530", (0.0, 0.5, 0))
            self.kraft = (160, 128, 96, 96)
            s.rect_(160, 128, 256, 224, "#c99a62", CARD)
            s.apply(lambda X, Y, rgb: rgb * (0.96 + 0.04 * np.sin(Y * 2.2))[..., None], 160, 128, 256, 224)
        return self.s


MISC = _Misc()


def cookie_mesh(r=0.085, seg=14):
    sh = MISC()
    x0, y0, w, h = MISC.cookie
    pl = ((x0 + w / 2) / sh.w, (y0 + h / 2) / sh.h, (w / 2 - 4) / r / sh.w, (h / 2 - 4) / r / sh.h)
    top = lathe([(r * 1.0, 0.007), (r * 1.0, 0.016), (r * 0.94, 0.021), (0, 0.021)], seg, sh.name, planar=pl, crease=50)
    bot = top.copy().scale(1, -1, 1)
    cream = SW.get("cookie_cream", "#fff6e2", (0, 0.5, 0))
    mid = lathe([(r * 0.95, -0.007), (r * 0.96, 0.0), (r * 0.95, 0.007)], seg, SW.sheet.name, flat_uv=cream, crease=80)
    return top + bot + mid


# =======================================================================================================
# COOKIE PILLOW PACK
# =======================================================================================================
def _pack_section(n=4.0, K=36):
    """Unit superellipse ring (z, y) with half sizes (1, 1), points uniform in arc length for a=0.17,b=0.1.
    Order: bottom centre -> back (-z) -> top -> front (+z)."""
    a, b = 0.17, 0.10
    th = -np.pi / 2 - np.linspace(0, 2 * np.pi, 2000, endpoint=False)
    z = np.sign(np.cos(th)) * np.abs(np.cos(th)) ** (2 / n)
    y = np.sign(np.sin(th)) * np.abs(np.sin(th)) ** (2 / n)
    pts = np.stack([z * a, y * b], axis=1)
    seg = np.linalg.norm(np.diff(np.concatenate([pts, pts[:1]]), axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    P = cum[-1]
    t = np.linspace(0, P, K, endpoint=False)
    zi = np.interp(t, cum[:-1], pts[:, 0])
    yi = np.interp(t, cum[:-1], pts[:, 1])
    return zi / a, yi / b, P


def _pack_parts(K=36, fine=False):
    """Pillow pack lying on its long edge like in the concept: the big faces look at +-Z (towards the player),
    the two crimped fins are vertical (pinched in Z) so their zig-zag edges read in the side-on gameplay view."""
    sh = PRODUCTS["cookie_pack"].sheet
    P = PRODUCTS["cookie_pack"].perim
    zu, yu, _ = _pack_section(K=K)
    a, B = 0.17, 0.10
    x_in, x_fin = 0.15, 0.228
    ss = [0.0, 0.22, 0.45, 0.65, 0.82, 0.93, 1.0]
    xs = [-(x_in + (x_fin - x_in) * s) for s in ss[::-1]] + ([-0.075, 0.0, 0.075] if fine else [0.0]) + \
         [(x_in + (x_fin - x_in) * s) for s in ss]
    rings, vs = [], []
    for x in xs:
        s = np.clip((abs(x) - x_in) / (x_fin - x_in), 0, 1)
        aw = max(a * math.cos(math.pi / 2 * s) ** 0.75, 0.0035)
        b = B * (1 - 0.03 * s)
        puff = 1 + 0.0 * s
        rings.append(np.stack([np.full(K, x), yu * b * puff, zu * aw], axis=1))
        vs.append((x + 0.26) / 0.52)
    us = np.arange(K + 1) / K
    body = loft(rings, us, vs, sh.name, crease=62)
    body.UV = body.UV[:, :, ::-1].copy()                    # (u, v) = (x fraction, perimeter fraction)
    fins = []
    for sx in (-1, 1):
        nt = 6
        outer = []
        for i in range(nt * 2 + 1):
            y = -B + 2 * B * i / (nt * 2)
            outer.append((0.26 - (0.011 if i % 2 else 0.0), y))
        poly = [(0.222, -B)] + outer + [(0.222, B)]
        poly = [(sx * x, y) for x, y in poly]
        if sx < 0:
            poly = poly[::-1]
        m = ml.extrude_poly(poly, 0.007, sh.name)           # XY polygon, thickness along Z
        pts = m.P.reshape(-1, 3)
        u = (pts[:, 0] + 0.26) / 0.52
        v = 0.75 - pts[:, 1] / P                            # front-face strip of the wrapper sheet
        m.UV = np.stack([u, v], axis=1).reshape(-1, 3, 2)
        fins.append(m)
    return body, fins


def _paint_cookie_pack():
    _, _, P = _pack_section()
    W = 320
    H = int(round(P * W / 0.52 / 16)) * 16
    s = ATLAS.add(Sheet("cookie_pack", W, H, "#1f48c8", FOIL))
    PRODUCTS["cookie_pack"].sheet = s
    PRODUCTS["cookie_pack"].perim = P
    ppm = W / 0.52
    blue, blue_l, blue_d = "#2152d8", "#4a8aff", "#122c96"
    s.grad_h(0, 0, W, H, "#1c44c0", "#2a60e6")
    yc_top, yc_front, yc_back = 0.5 * H, 0.75 * H, 0.25 * H
    # top face: sunburst + big cookie
    cx = W * 0.5
    for i in range(16):
        a0 = i * 22.5
        s.poly([(cx, yc_top)] + ellipse_pts(cx, yc_top, W * 0.75, W * 0.75, 0, 4, a0, a0 + 11), blue_l, a=0.38)
    s.soft(lambda m: m.ell(cx, yc_top, 0.13 * ppm, 0.13 * ppm), 10, "#8fc0ff", 0.6)
    # cream splash drops
    for (ox, oy, r, rot) in ((-0.17, -0.07, 7, -40), (0.17, 0.06, 6, 140), (-0.15, 0.09, 4.5, 220), (0.16, -0.09, 5, 30)):
        art.drop(s, cx + ox * ppm, yc_top + oy * ppm, r, "#fff6e2", rot)
    art.cookie(s, cx + 3, yc_top - 5, 0.108 * ppm, tilt=0.12, squash=0.9)
    art.sparkle(s, cx - 0.16 * ppm, yc_top - 0.11 * ppm, 8, "#ffffff")
    art.sparkle(s, cx + 0.175 * ppm, yc_top + 0.115 * ppm, 6, "#ffffff", rot=20)
    # front and back sides: a row of smaller cookies on a darker band
    for yc, flip in ((yc_front, 1), (yc_back, -1)):
        s.soft(lambda m: m.rect_(0, yc - 0.075 * ppm, W, yc + 0.075 * ppm), 6, blue_d, 0.45)
        # one big sandwich cookie facing the player (the pack is seen from the side in the tower)
        s.soft(lambda m: m.ell(cx, yc, 0.11 * ppm, 0.085 * ppm), 8, "#8fc0ff", 0.55)
        art.cookie(s, cx, yc - flip * 2, 0.079 * ppm, tilt=0.12 * flip, squash=0.9)
        for (ox, oy, r, rot) in ((-0.135, -0.03, 5.5, -50), (0.135, 0.03, 5, 130), (-0.165, 0.035, 3.5, 200),
                                 (0.17, -0.035, 3.5, 20)):
            art.drop(s, cx + ox * ppm, yc + flip * oy * ppm, r, "#fff6e2", rot)
        for ox in (-0.2, 0.2):
            art.sparkle(s, cx + ox * ppm, yc - flip * 0.01 * ppm, 5, "#ffffff", 0.9)
    # bottom: lap seal seam
    for yb in (0.0, H):
        s.rect_(0, yb - 5, W, yb + 5, blue_d, a=0.6)
        s.rect_(0, yb - 1.2, W, yb + 1.2, blue_l, a=0.7)
    # crimped ends: ridges
    fin_px = 0.036 * ppm
    for x0 in (0, W - fin_px):
        s.rect_(x0, 0, x0 + fin_px, H, "#1a3cae", (0.1, 0.34, 0.3))
        n = 6
        for i in range(n):
            xx = x0 + (i + 0.5) * fin_px / n
            s.rect_(xx - 0.8, 0, xx + 0.8, H, "#5a8cf2", a=0.85)
    # glossy highlight sweep across the top
    s.soft(lambda m: m.poly([(W * 0.12, yc_top - 0.15 * ppm), (W * 0.4, yc_top - 0.15 * ppm), (W * 0.3, yc_top - 0.115 * ppm),
                            (W * 0.1, yc_top - 0.115 * ppm)]), 5, "#ffffff", 0.35)


@product("cookie_pack")
def cookie_pack():
    body, fins = _pack_parts()
    intact = body + merge(fins)
    b2, f2 = _pack_parts(fine=True)
    dm = b2 + merge(f2)
    dent(dm, (0.08, 0.06, 0.17), 0.2, 0.05, direction=(0, -0.3, -1))
    dent(dm, (-0.12, 0.1, -0.05), 0.16, 0.04, direction=(0, -1, 0))
    crumple(dm, 9, 0.014, 16.0, 0.22)
    ml.clamp_to(dm, np.array(dims("cookie_pack")) / 2)
    deb = []
    for i, (x, y, z, rx_, rz_) in enumerate(((0.1, 0.03, 0.02, 12, 8), (-0.08, 0.05, 0.05, -20, 15), (0.0, 0.0, -0.06, 30, -10),
                                              (-0.16, 0.0, -0.04, 70, 20))):
        deb.append(piece(f"Cookie{i + 1}", cookie_mesh().rotate("x", rx_).rotate("z", rz_).translate(x, y, z)))
    # a torn piece of wrapper (one fin + a strip of body)
    b3, f3 = _pack_parts(K=20)
    torn = b3.select(b3.P[:, :, 0].mean(axis=1) > 0.15) + f3[1]
    deb.append(piece("Wrapper", torn))
    crumb = SW.get("cookie_crumb", "#2a1a13", (0, 0.85, 0))
    cr = merge([blob(0.02, 40 + k, 0.8, crumb, 6, 4).translate(*o) for k, o in
                enumerate(((0, 0, 0), (0.05, 0.01, 0.02), (-0.03, 0.0, 0.05), (0.02, 0.02, -0.04)))])
    deb.append(piece("Crumbs", cr.translate(0.05, -0.05, 0.08)))
    return {"intact": intact, "damaged": dm, "debris": deb}


# =======================================================================================================
# BOXES
# =======================================================================================================
BOX_DENS = 512.0


class BoxSheet:
    def __init__(self, name, size, base, pbr=CARD, dens=BOX_DENS):
        w, h, d = size
        self.size = size
        self.fw, self.fh, self.sw, self.th = [int(round(v * dens / 8)) * 8 for v in (w, h, d, d)]
        self.s = ATLAS.add(Sheet(name, self.fw + self.sw, self.fh + self.th, base, pbr))
        self.name = name
        self.F = (0, 0, self.fw, self.fh)                 # x, y, w, h  logical px
        self.S = (self.fw, 0, self.sw, self.fh)
        self.T = (0, self.fh, self.fw, self.th)
        self.X = (self.fw, self.fh, self.sw, self.th)     # spare corner

    def rect(self, r):
        s = self.s
        return (r[0] / s.w, r[1] / s.h, (r[0] + r[2]) / s.w, (r[1] + r[3]) / s.h)

    def faces(self):
        return {"+z": self.rect(self.F), "-z": self.rect(self.F), "+x": self.rect(self.S), "-x": self.rect(self.S),
                "+y": self.rect(self.T), "-y": self.rect(self.T)}

    def box(self, r=0.012, bev=3, grid=(1, 1, 1)):
        return rbox(self.size, r, self.name, self.faces(), bev=bev, grid=grid)


def _cardboard_grain(s, x0, y0, x1, y1, amount=0.035, seed=1):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 4)

    def fn(X, Y, rgb):
        n = np.sin(X * 0.9 + ph[0]) * np.sin(Y * 0.23 + ph[1]) + 0.6 * np.sin(X * 2.3 + Y * 0.11 + ph[2])
        return rgb * (1 + amount * n)[..., None]
    s.apply(fn, x0, y0, x1, y1)


def _edge_shade(s, r, amount=0.16, width=10):
    """Darken towards the edges of a face rect (cheap baked AO / print wear)."""
    x0, y0, w, h = r

    def fn(X, Y, rgb):
        d = np.minimum(np.minimum(X - x0, x0 + w - X), np.minimum(Y - y0, y0 + h - Y))
        k = 1 - amount * np.clip(1 - d / width, 0, 1) ** 2
        return rgb * k[..., None]
    s.apply(fn, x0, y0, x0 + w, y0 + h)


def _damaged_box(bs, seed, r=0.012, dents=(), amount=0.012, grid=(5, 5, 4)):
    dm = bs.box(r, bev=2, grid=grid)
    for d_ in dents:
        dent(dm, *d_)
    crumple(dm, seed, amount, 9.0, 0.22)
    ml.clamp_to(dm, np.array(bs.size) / 2)
    dm.set_crease(70)
    return dm


def flap_mesh(w, h, uvrect, sheet, bend=0.02):
    def fn(S, T):
        x = (S - 0.5) * w
        y = (0.5 - T) * h
        z = bend * np.sin(T * np.pi * 0.8) * (0.6 + 0.4 * S)
        return np.stack([x, y, z], axis=-1)
    return quad_grid(fn, 3, 3, sheet, uv_rect=uvrect, two_sided=0.006, crease=70)


# ---- cereal box ---------------------------------------------------------------------------------------
def _paint_cereal():
    bs = BoxSheet("cereal_box", dims("cereal_box"), "#ffc22e", PRINT)
    PRODUCTS["cereal_box"].bs = bs
    s = bs.s
    x0, y0, w, h = bs.F
    s.grad_v(x0, y0, x0 + w, y0 + h, "#ffd23a", "#f79a1e")
    cx, cy = x0 + w * 0.5, y0 + h * 0.56
    for i in range(18):
        a0 = i * 20
        s.poly([(cx, cy)] + ellipse_pts(cx, cy, w * 1.2, w * 1.2, 0, 4, a0, a0 + 10), "#ffe36a", a=0.5)
    # orange swoosh-free top band with rings
    s.poly([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h * 0.13), (x0, y0 + h * 0.2)], "#f2731c")
    s.poly([(x0, y0 + h * 0.2), (x0 + w, y0 + h * 0.13), (x0 + w, y0 + h * 0.15), (x0, y0 + h * 0.225)], "#fff0c0")
    for (ox, oy, r) in ((0.16, 0.085, 0.045), (0.36, 0.06, 0.035), (0.6, 0.065, 0.04), (0.84, 0.05, 0.033)):
        art.cereal_ring(s, x0 + ox * w, y0 + oy * h, r * w, "#ffd257", hole="#f2731c")
    art.milk_splash(s, cx, cy + h * 0.05, w * 0.62)
    art.bowl(s, cx, cy + h * 0.06, w * 0.66)
    for (ox, oy, r) in ((-0.34, -0.3, 0.055), (0.33, -0.33, 0.05), (-0.12, -0.42, 0.04), (0.38, -0.08, 0.04), (-0.4, -0.06, 0.035)):
        art.cereal_ring(s, cx + ox * w, cy + oy * w, r * w, "#f3b530", hole="#ffd84a")
    for (ox, oy, r, rot) in ((-0.26, -0.47, 5, 20), (0.2, -0.5, 4, -30), (0.44, -0.22, 4.5, 60)):
        art.drop(s, cx + ox * w, cy + oy * w, r, "#fffdf5", rot)
    _edge_shade(s, bs.F, 0.1)
    # side
    x0, y0, w, h = bs.S
    s.grad_v(x0, y0, x0 + w, y0 + h, "#f79320", "#ef6f18")
    rng = np.random.default_rng(12)
    for j in range(5):
        for i in range(3):
            art.cereal_ring(s, x0 + (i + 0.5 + 0.5 * (j % 2) - 0.25) * w / 3, y0 + (j + 0.5) * h / 5, w * 0.1,
                            mix("#ffd257", "#ffc23a", rng.uniform(0, 1)), hole="#f2801e")
    _edge_shade(s, bs.S, 0.12)
    # top / bottom with a flap seam
    x0, y0, w, h = bs.T
    s.rect_(x0, y0, x0 + w, y0 + h, "#ffc835")
    s.rect_(x0, y0 + h * 0.5 - 1, x0 + w, y0 + h * 0.5 + 1, "#d98a1a")
    s.rrect(x0 + w * 0.4, y0 + h * 0.5 - 1, x0 + w * 0.6, y0 + h * 0.5 + 12, 5, "#f2a826")
    _edge_shade(s, bs.T, 0.14)
    s.rect_(*_xywh(bs.X), "#ffc835")


def _xywh(r):
    return (r[0], r[1], r[0] + r[2], r[1] + r[3])


def ring_cluster(n=3, seed=0, r=0.022):
    sh = MISC()
    x0, y0, w, h = MISC.ring
    uv = ((x0 + w / 2) / sh.w, (y0 + h / 2) / sh.h)
    rng = np.random.default_rng(seed)
    out = []
    for k in range(n):
        t = torus(r, r * 0.42, 0, 9, 5, sh.name, flat_uv=uv)
        t.rotate("x", rng.uniform(-70, 70)).rotate("y", rng.uniform(0, 360))
        out.append(t.translate(*(rng.uniform(-0.035, 0.035, 3))))
    return merge(out)


@product("cereal_box")
def cereal_box():
    bs = PRODUCTS["cereal_box"].bs
    intact = bs.box()
    w, h, d = bs.size
    dm = _damaged_box(bs, 3, dents=[((w * 0.35, h * 0.3, d * 0.5), 0.24, 0.07, (-0.4, -0.3, -1)),
                                    ((-w * 0.4, -h * 0.1, d * 0.5), 0.2, 0.05, (0.3, 0, -1)),
                                    ((w * 0.5, h * 0.5, 0), 0.2, 0.05, (-1, -1, 0))])
    deb = [piece("Flap", flap_mesh(w * 0.9, d * 0.5, bs.rect(bs.T), bs.name).rotate("x", -70).translate(0, h * 0.45, 0.02))]
    for i, o in enumerate(((0.1, 0.15, 0.05), (-0.1, 0.05, 0.08), (0.02, -0.05, -0.05), (-0.05, 0.2, -0.03), (0.12, -0.12, 0.0))):
        deb.append(piece(f"Cereal{i + 1}", ring_cluster(3, 50 + i).translate(*o)))
    return {"intact": intact, "damaged": dm, "debris": deb}


# ---- cracker box --------------------------------------------------------------------------------------
def _paint_cracker():
    bs = BoxSheet("cracker_box", dims("cracker_box"), "#3fa858", PRINT)
    PRODUCTS["cracker_box"].bs = bs
    s = bs.s
    g1, g2, cream = "#58c060", "#2b8a4a", "#fff3d6"
    x0, y0, w, h = bs.F
    s.grad_v(x0, y0, x0 + w, y0 + h, g1, g2)
    for i in range(-6, 14):
        xx = x0 + i * w / 9
        s.poly([(xx, y0 + h), (xx + w / 18, y0 + h), (xx + w / 18 + h * 0.5, y0), (xx + h * 0.5, y0)], "#6fd070", a=0.35)
    cx, cy = x0 + w / 2, y0 + h * 0.52
    s.ell(cx, cy, w * 0.41, h * 0.4, "#1f6e3a")
    s.ell(cx, cy, w * 0.39, h * 0.375, cream)
    art.cracker(s, cx - w * 0.17, cy - h * 0.06, h * 0.2, 10)
    art.cracker(s, cx + w * 0.17, cy - h * 0.02, h * 0.2, 40)
    art.cracker(s, cx, cy + h * 0.1, h * 0.215, 0)
    art.leaf(s, cx - w * 0.3, cy + h * 0.2, w * 0.11, w * 0.035, -40, "#4caf3a")
    art.leaf(s, cx + w * 0.3, cy + h * 0.2, w * 0.11, w * 0.035, 220, "#4caf3a")
    s.rect_(x0, y0, x0 + w, y0 + h * 0.07, "#f7c34f")
    s.rect_(x0, y0 + h * 0.93, x0 + w, y0 + h, "#f7c34f")
    _edge_shade(s, bs.F, 0.1)
    x0, y0, w, h = bs.S
    s.grad_v(x0, y0, x0 + w, y0 + h, g1, g2)
    for j in range(3):
        for i in range(2):
            art.cracker(s, x0 + (i + 0.5 + 0.25 * (1 if j % 2 else -1)) * w / 2, y0 + (j + 0.5) * h * 0.86 / 3 + h * 0.07,
                        w * 0.15, 20 * i + 15 * j)
    s.rect_(x0, y0, x0 + w, y0 + h * 0.07, "#f7c34f")
    s.rect_(x0, y0 + h * 0.93, x0 + w, y0 + h, "#f7c34f")
    _edge_shade(s, bs.S, 0.12)
    x0, y0, w, h = bs.T
    s.rect_(x0, y0, x0 + w, y0 + h, "#49b25c")
    s.rect_(x0, y0 + h * 0.5 - 1, x0 + w, y0 + h * 0.5 + 1, "#226e3c")
    s.rrect(x0 + w * 0.42, y0 + h * 0.5 - 1, x0 + w * 0.58, y0 + h * 0.5 + 12, 5, "#3a9a50")
    _edge_shade(s, bs.T, 0.14)
    s.rect_(*_xywh(bs.X), "#49b25c")


def cracker_mesh(r=0.06):
    sh = MISC()
    x0, y0, w, h = MISC.cracker
    pl = ((x0 + w / 2) / sh.w, (y0 + h / 2) / sh.h, (w / 2 - 4) / r / sh.w, (h / 2 - 4) / r / sh.h)
    top = lathe([(r, 0.0), (r, 0.004), (r * 0.94, 0.007), (0, 0.007)], 12, sh.name, planar=pl, crease=50)
    return top + top.copy().scale(1, -1, 1)


@product("cracker_box")
def cracker_box():
    bs = PRODUCTS["cracker_box"].bs
    intact = bs.box()
    w, h, d = bs.size
    dm = _damaged_box(bs, 4, dents=[((w * 0.3, h * 0.2, d * 0.5), 0.24, 0.07, (-0.3, -0.2, -1)),
                                    ((-w * 0.5, h * 0.4, d * 0.2), 0.22, 0.06, (1, -0.6, -0.2))])
    deb = [piece("Flap", flap_mesh(w * 0.9, d * 0.5, bs.rect(bs.T), bs.name).rotate("x", -60).translate(0, h * 0.42, 0.03))]
    for i, (x, y, z, a, b) in enumerate(((0.1, 0.1, 0.06, 20, 30), (-0.1, 0.05, 0.1, -40, 10), (0.03, -0.05, -0.06, 70, -20),
                                         (-0.06, 0.15, -0.04, 10, 80), (0.14, -0.1, 0.0, -25, 45))):
        deb.append(piece(f"Cracker{i + 1}", cracker_mesh().rotate("x", a).rotate("z", b).translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


# ---- cookie box ---------------------------------------------------------------------------------------
def _paint_cookie_box():
    bs = BoxSheet("cookie_box", dims("cookie_box"), "#2548c4", PRINT)
    PRODUCTS["cookie_box"].bs = bs
    s = bs.s
    b1, b2, yel = "#3566ea", "#1a36a8", "#ffc93a"
    x0, y0, w, h = bs.F
    s.grad_v(x0, y0, x0 + w, y0 + h, b1, b2)
    cx, cy = x0 + w * 0.5, y0 + h * 0.5
    for i in range(14):
        a0 = i * 360 / 14
        s.poly([(cx, cy)] + ellipse_pts(cx, cy, h, h, 0, 4, a0, a0 + 12), "#4f86ff", a=0.4)
    s.poly([(x0, y0), (x0 + w * 0.62, y0), (x0, y0 + h * 0.22)], yel)
    s.poly([(x0 + w, y0 + h), (x0 + w * 0.38, y0 + h), (x0 + w, y0 + h * 0.78)], yel)
    art.cookie(s, cx + w * 0.14, cy - h * 0.14, w * 0.25, tilt=0.12, squash=0.92)
    art.cookie(s, cx - w * 0.12, cy + h * 0.13, w * 0.29, tilt=0.12, squash=0.92, rot=15)
    for (ox, oy, r, rot) in ((-0.34, -0.2, 5, -30), (0.36, 0.12, 5, 150), (0.3, 0.3, 3.5, 200)):
        art.drop(s, cx + ox * w, cy + oy * h, r, "#fff6e2", rot)
    art.sparkle(s, cx - w * 0.3, cy - h * 0.08, 7)
    art.sparkle(s, cx + w * 0.34, cy - h * 0.34, 5, rot=20)
    _edge_shade(s, bs.F, 0.1)
    x0, y0, w, h = bs.S
    s.grad_v(x0, y0, x0 + w, y0 + h, b1, b2)
    for j in range(4):
        art.cookie(s, x0 + w * (0.5 + 0.08 * (1 if j % 2 else -1)), y0 + (j + 0.5) * h / 4, w * 0.3, rot=20 * j)
    _edge_shade(s, bs.S, 0.12)
    x0, y0, w, h = bs.T
    s.rect_(x0, y0, x0 + w, y0 + h, "#2f5ce0")
    s.rect_(x0, y0 + h * 0.5 - 1, x0 + w, y0 + h * 0.5 + 1, "#16308f")
    s.rrect(x0 + w * 0.4, y0 + h * 0.5 - 1, x0 + w * 0.6, y0 + h * 0.5 + 10, 4, "#2548c4")
    _edge_shade(s, bs.T, 0.14)
    s.rect_(*_xywh(bs.X), "#2f5ce0")


@product("cookie_box")
def cookie_box():
    bs = PRODUCTS["cookie_box"].bs
    intact = bs.box()
    w, h, d = bs.size
    dm = _damaged_box(bs, 6, dents=[((w * 0.3, h * 0.25, d * 0.5), 0.22, 0.06, (-0.3, -0.2, -1)),
                                    ((-w * 0.5, -h * 0.2, 0), 0.2, 0.05, (1, 0.1, -0.3))])
    deb = [piece("Flap", flap_mesh(w * 0.9, d * 0.6, bs.rect(bs.T), bs.name).rotate("x", -60).translate(0, h * 0.44, 0.02))]
    for i, (x, y, z, a, b) in enumerate(((0.08, 0.1, 0.05, 15, 10), (-0.08, 0.02, 0.07, -30, 20), (0.0, -0.1, -0.04, 60, -15),
                                         (0.05, 0.18, -0.03, 80, 30))):
        deb.append(piece(f"Cookie{i + 1}", cookie_mesh(0.07).rotate("x", a).rotate("z", b).translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


# ---- kraft shipping boxes -----------------------------------------------------------------------------
def _paint_kraft(pid, big):
    bs = BoxSheet(pid, dims(pid), "#cf9c62", CARD, dens=BOX_DENS if not big else 400.0)
    PRODUCTS[pid].bs = bs
    s = bs.s
    kraft_l, kraft_d, ink, tape, tape_hi = "#dcab70", "#b98450", "#7a5230", "#f0dcae", "#fff2d2"
    TAPE = (0.0, 0.3, 0.0)
    for r, seed in ((bs.F, 1), (bs.S, 2), (bs.T, 3), (bs.X, 4)):
        x0, y0, w, h = r
        s.grad_v(x0, y0, x0 + w, y0 + h, kraft_l, mix(kraft_l, kraft_d, 0.6))
        _cardboard_grain(s, x0, y0, x0 + w, y0 + h, 0.04, seed)
    tw = bs.fw * (0.17 if not big else 0.12)
    # top: centre seam + tape along X
    x0, y0, w, h = bs.T
    s.rect_(x0, y0 + h * 0.5 - 1, x0 + w, y0 + h * 0.5 + 1, kraft_d)
    s.rect_(x0, y0 + h * 0.5 - tw / 2, x0 + w, y0 + h * 0.5 + tw / 2, tape, TAPE, a=0.95)
    s.rect_(x0, y0 + h * 0.5 - tw / 2, x0 + w, y0 + h * 0.5 - tw / 2 + 2, tape_hi, a=0.9)
    _edge_shade(s, bs.T, 0.14)
    # sides: tape tongue coming down from the top, flap line, pictograms
    x0, y0, w, h = bs.S
    s.rect_(x0, y0 + h * 0.1 - 1, x0 + w, y0 + h * 0.1 + 1, kraft_d, a=0.8)
    tl = h * 0.26
    s.rrect(x0 + w * 0.5 - tw / 2, y0 - 8, x0 + w * 0.5 + tw / 2, y0 + tl, 3, tape, TAPE, a=0.95)
    s.rect_(x0 + w * 0.5 - tw / 2, y0, x0 + w * 0.5 - tw / 2 + 2, y0 + tl - 3, tape_hi, a=0.9)
    ih = h * 0.3
    art.arrow_up(s, x0 + w * 0.3, y0 + h * 0.66, ih, ink)
    art.arrow_up(s, x0 + w * 0.52, y0 + h * 0.66, ih, ink)
    art.fragile_glass(s, x0 + w * 0.76, y0 + h * 0.66, ih, ink)
    _edge_shade(s, bs.S, 0.14)
    # front / back
    x0, y0, w, h = bs.F
    s.rect_(x0, y0 + h * 0.1 - 1, x0 + w, y0 + h * 0.1 + 1, kraft_d, a=0.8)
    ih = h * 0.26
    if big:
        s.rrect(x0 + w * 0.08, y0 + h * 0.48, x0 + w * 0.42, y0 + h * 0.86, 6, "#f6ead0", PAPER)
        s.rrect(x0 + w * 0.1, y0 + h * 0.51, x0 + w * 0.4, y0 + h * 0.6, 3, "#e76a51")
        art.umbrella(s, x0 + w * 0.18, y0 + h * 0.74, ih * 0.7, ink)
        art.fragile_glass(s, x0 + w * 0.32, y0 + h * 0.74, ih * 0.7, ink)
        art.arrow_up(s, x0 + w * 0.68, y0 + h * 0.62, ih * 1.2, ink)
        art.arrow_up(s, x0 + w * 0.84, y0 + h * 0.62, ih * 1.2, ink)
        s.rect_(x0, y0 + h * 0.3 - tw * 0.4, x0 + w, y0 + h * 0.3 + tw * 0.4, tape, TAPE, a=0.95)
        s.rect_(x0, y0 + h * 0.3 - tw * 0.4, x0 + w, y0 + h * 0.3 - tw * 0.4 + 2, tape_hi, a=0.9)
    else:
        art.umbrella(s, x0 + w * 0.2, y0 + h * 0.7, ih, ink)
        art.fragile_glass(s, x0 + w * 0.4, y0 + h * 0.7, ih, ink)
        s.rrect(x0 + w * 0.58, y0 + h * 0.52, x0 + w * 0.9, y0 + h * 0.86, 5, "#f6ead0", PAPER)
        s.rrect(x0 + w * 0.61, y0 + h * 0.56, x0 + w * 0.87, y0 + h * 0.64, 3, "#28a8df")
        for k, c in enumerate(("#e76a51", "#f7c34f", "#14a4af")):      # three colour dots (no text-like lines)
            s.ell(x0 + w * (0.66 + 0.08 * k), y0 + h * 0.75, h * 0.045, col=c)
    _edge_shade(s, bs.F, 0.14)


def _kraft_product(pid, big):
    def build():
        bs = PRODUCTS[pid].bs
        w, h, d = bs.size
        intact = bs.box(0.014)
        dm = _damaged_box(bs, 8 if big else 5, r=0.014, amount=0.016,
                          dents=[((w * 0.3, h * 0.5, d * 0.3), 0.3, 0.08, (-0.2, -1, -0.3)),
                                 ((-w * 0.5, 0, d * 0.5), 0.26, 0.07, (1, -0.1, -1))])
        sh = MISC()
        kx, ky, kw, kh = MISC.kraft
        kr = (kx / sh.w, ky / sh.h, (kx + kw) / sh.w, (ky + kh) / sh.h)
        deb = [piece("FlapA", flap_mesh(w * 0.95, d * 0.5, bs.rect(bs.T), bs.name).rotate("x", -50).translate(0, h * 0.4, d * 0.2)),
               piece("FlapB", flap_mesh(w * 0.95, d * 0.5, kr, sh.name).rotate("x", -130).translate(0, h * 0.4, -d * 0.2)),
               piece("FlapC", flap_mesh(d * 0.9, d * 0.45, kr, sh.name, 0.03).rotate("x", -80).rotate("y", 90).translate(w * 0.35, h * 0.3, 0)),
               piece("Panel", flap_mesh(w * 0.6, h * 0.7, bs.rect(bs.F), bs.name, 0.04).translate(-w * 0.1, -h * 0.05, d * 0.4))]
        return {"intact": intact, "damaged": dm, "debris": deb}
    build.bs = None
    PRODUCTS[pid] = build


_kraft_product("shipping_box", False)
_kraft_product("cardboard_box_large", True)


# =======================================================================================================
# GABLE CARTONS (milk, orange juice)
# =======================================================================================================
def _carton_ring(w, d, y, rc, cs=3):
    """Rounded-rect ring starting at the back-left corner, going left side -> front -> right -> back.
    Returns (K,3) points and the perimeter fraction (K+1,) (ignoring the rounding)."""
    rc = min(rc, d / 2 - 1e-4, w / 2 - 1e-4)
    hw, hd = w / 2, d / 2
    corners = [(-hw, -hd, 180, 90), (-hw, hd, 90, 0), (hw, hd, 0, -90), (hw, -hd, -90, -180)]
    # angle measured in the XZ plane: x = cos, z = sin ... corner arcs go clockwise seen from above
    pts = []
    for (cx, cz, a0, a1) in corners:
        ccx = cx + (rc if cx < 0 else -rc)
        ccz = cz + (rc if cz < 0 else -rc)
        for k in range(cs + 1):
            a = math.radians(a0 + (a1 - a0) * k / cs)
            # back-left corner arc runs from pointing -Z (back) to pointing -X (left), etc.
            pts.append((ccx + rc * math.cos(a) * (1 if True else 1), y, ccz + rc * math.sin(a)))
    return np.array(pts)


def _carton_parts(pid, cs=3, rows=1):
    cfg = PRODUCTS[pid].cfg
    w, h, d = dims(pid)
    hh = h / 2
    y_sh, y_ridge, fin_t = cfg["y_sh"], cfg["y_ridge"], 0.012
    sh = PRODUCTS[pid].sheet
    rc = 0.02

    def ring(y, dd, rr):
        # corner order: back-left, front-left, front-right, back-right; arcs sweep so the ring runs
        # left side (-x) back->front, front (-x -> +x), right side front->back, back (+x -> -x)
        rr = min(rr, dd / 2 - 1e-4)
        hw, hd = w / 2, dd / 2
        pts = []
        for (sx, sz, a0) in ((-1, -1, 270), (-1, 1, 180), (1, 1, 90), (1, -1, 0)):
            ccx, ccz = sx * (hw - rr), sz * (hd - rr)
            for k in range(cs + 1):
                a = math.radians(a0 - 90 * k / cs)
                pts.append((ccx + rr * math.cos(a), y, ccz + rr * math.sin(a)))
        return np.array(pts)
    # u: perimeter fraction at the 4 corners
    per = 2 * (w + d)
    K = 4 * (cs + 1)
    cu = [0.0, d / per, (d + w) / per, (2 * d + w) / per, 1.0]
    us = []
    for c in range(4):
        for k in range(cs + 1):
            us.append(cu[c] + (k / cs - 0.5) * 0.004)        # tiny spread across the rounded corner
    us.append(1.0 - 0.002)
    us = np.array(us)
    us[0] = 0.0 - 0.002
    slope = math.hypot(y_ridge - y_sh, d / 2 - fin_t / 2)
    total = (y_sh + hh) + slope + (hh - y_ridge)
    ys = [(-hh, d - 0.016, rc)] + [(-hh + 0.008, d, rc)]
    for i in range(1, rows + 1):
        ys.append((-hh + 0.008 + (y_sh + hh - 0.008) * i / rows, d, rc))
    ys += [(y_ridge, fin_t, 0.004), (hh, fin_t * 0.7, 0.003)]
    rings, vs = [], []
    for (y, dd, rr) in ys:
        r_ = ring(y, dd, rr)
        if dd < d and y <= -hh + 1e-6:
            r_[:, 0] *= (w - 0.016) / w
        rings.append(r_)
        if y <= y_sh:
            dist = y + hh
        elif y <= y_ridge + 1e-9:
            dist = (y_sh + hh) + slope * (y - y_sh) / (y_ridge - y_sh)
        else:
            dist = (y_sh + hh) + slope + (y - y_ridge)
        vs.append(1.0 - dist / total)
    body = loft(rings, us, vs, sh.name, crease=40)
    # half-repeat: sheet = [side | front]
    u = body.UV[:, :, 0] * 2
    base = np.floor(u.min(axis=1) + 0.01)
    body.UV[:, :, 0] = u - base[:, None]
    white = SW.get(pid + "_base", cfg["base"], CARD)
    bottom = Mesh.from_tris(*_fan(rings[0][::-1], white), SW.sheet.name)
    topcap = Mesh.from_tris(*_fan(rings[-1], SW.get(pid + "_fin", cfg["fin"], CARD)), SW.sheet.name)
    # screw cap on the front roof slope
    capc = SW.get(pid + "_cap", cfg["cap"], PLASTIC)

    def ridges(phi, r, y):
        return 1 + (0.035 * np.cos(16 * phi) if r > 0.02 else 0.0)
    cap = lathe([(0.04, -0.002), (0.04, 0.004), (0.034, 0.006), (0.034, 0.026), (0.028, 0.032), (0, 0.032)], 16,
                SW.sheet.name, flat_uv=capc, rmod=ridges, crease=50)
    ang = math.degrees(math.atan2(d / 2 - fin_t / 2, y_ridge - y_sh))    # slope normal tilt from +Y towards +Z
    ym = (y_sh + y_ridge) / 2 - 0.004
    zm = d / 2 - (ym - y_sh) / (y_ridge - y_sh) * (d / 2 - fin_t / 2)
    cap.rotate("x", 90 - ang).translate(0, ym, zm)
    return body, bottom, topcap, cap


def _fan(ring, uv):
    c = ring.mean(axis=0)
    P = []
    for i in range(len(ring)):
        P += [c, ring[i], ring[(i + 1) % len(ring)]]
    P = np.array(P).reshape(-1, 3, 3)
    U = np.broadcast_to(np.asarray(uv, dtype=float), (len(P), 3, 2)).copy()
    return P, U


def _carton_sheet(pid, base):
    w, h, d = dims(pid)
    cfg = PRODUCTS[pid].cfg
    slope = math.hypot(cfg["y_ridge"] - cfg["y_sh"], d / 2 - 0.006)
    total = (cfg["y_sh"] + h / 2) + slope + (h / 2 - cfg["y_ridge"])
    dens = 600.0
    W = int(round((w + d) * dens / 16)) * 16
    H = int(round(total * dens / 16)) * 16
    s = ATLAS.add(Sheet(pid, W, H, base, PRINT))
    PRODUCTS[pid].sheet = s
    sx = W * d / (w + d)                                    # side occupies [0, sx], front [sx, W]
    ppm = H / total
    y_sh_px = H - (cfg["y_sh"] + h / 2) * ppm               # shoulder line
    y_ridge_px = H - ((cfg["y_sh"] + h / 2) + slope) * ppm
    return s, W, H, sx, y_sh_px, y_ridge_px, ppm


def _wave(s, W, yb, amp, period, phase, col, H, a=1.0, drips=()):
    pts = [(x, yb + amp * math.sin(2 * math.pi * x / period + phase)) for x in np.linspace(0, W, 80)]
    s.poly(pts + [(W, H), (0, H)], col, a=a)
    for (x, top, wd) in drips:
        y = yb + amp * math.sin(2 * math.pi * x / period + phase)
        s.rrect(x - wd / 2, top, x + wd / 2, y + 6, wd / 2, col, a=a)
        s.ell(x, top - wd * 0.9, wd * 0.42, col=col, a=a)


def _paint_milk():
    pid = "milk_carton"
    PRODUCTS[pid].cfg = dict(y_sh=0.125, y_ridge=0.232, base="#f2f5fa", fin="#e3ebf5", cap="#2f7fe0")
    s, W, H, sx, ysh, yr, ppm = _carton_sheet(pid, "#fbfdff")
    s.grad_v(0, ysh, W, H, "#ffffff", "#eef3f9")
    period = W / 4
    # splash layers (period divides both the side and the front width so the wrap tiles)
    _wave(s, W, H * 0.6, 9, period, 0.4, "#9fd2ff", H,
          drips=[(period * (k + 0.25), H * 0.6 - 26 - 14 * (k % 2), 9) for k in range(4)])
    _wave(s, W, H * 0.7, 10, period, 2.0, "#3e97f0", H,
          drips=[(period * (k + 0.78), H * 0.7 - 30 - 12 * ((k + 1) % 2), 10) for k in range(4)])
    _wave(s, W, H * 0.84, 8, period, 4.0, "#1f6fdc", H)
    for k in range(4):
        art.drop(s, period * (k + 0.5), H * 0.47 - 6 * (k % 2), 5, "#3e97f0")
        s.ell(period * (k + 0.08), H * 0.5, 3, col="#9fd2ff")
    # front: big milk drop emblem on the white area
    fx = sx + (W - sx) / 2
    art.drop(s, fx, ysh + (H * 0.52 - ysh) * 0.5 + 4, 15, "#2f7fe0")
    s.ell(fx - 5, ysh + (H * 0.52 - ysh) * 0.5 + 1, 4, 6, "#bfe0ff", rot=20)
    # roof: light blue with a fold line, fin slightly darker
    s.grad_v(0, yr, W, ysh, "#dcecfb", "#f4f9ff")
    s.rect_(0, ysh - 1, W, ysh + 1, "#c9d9ea")
    s.rect_(0, 0, W, yr, "#cfe2f6")
    for x in np.arange(4, W, 7):
        s.rect_(x, 2, x + 1.5, yr - 2, "#b4cde8")


def _paint_juice():
    pid = "juice_carton"
    PRODUCTS[pid].cfg = dict(y_sh=0.15, y_ridge=0.255, base="#fff6e4", fin="#ffe0a8", cap="#3fa536")
    s, W, H, sx, ysh, yr, ppm = _carton_sheet(pid, "#fff8e8")
    s.grad_v(0, ysh, W, H, "#fffaf0", "#fff0d2")
    period = W / 4
    _wave(s, W, H * 0.66, 9, period, 1.0, "#ffc24a", H,
          drips=[(period * (k + 0.5), H * 0.66 - 22 - 10 * (k % 2), 8) for k in range(4)])
    _wave(s, W, H * 0.76, 9, period, 3.0, "#ff9a1f", H)
    _wave(s, W, H * 0.9, 6, period, 5.0, "#f2761a", H)
    # front: orange slice + whole orange
    fw = W - sx
    fx = sx + fw / 2
    cy = ysh + (H * 0.6 - ysh) * 0.5 + 4
    art.orange_whole(s, fx + fw * 0.14, cy - fw * 0.04, fw * 0.24)
    art.orange_slice(s, fx - fw * 0.15, cy + fw * 0.1, fw * 0.25, rot=15)
    # side: half slices + leaves
    scx = sx / 2
    art.orange_slice(s, scx, cy - fw * 0.02, sx * 0.3, rot=200, half=True)
    art.leaf(s, scx - 4, cy + sx * 0.14, sx * 0.32, sx * 0.1, 20, "#4caf3a")
    art.leaf(s, scx + 4, cy + sx * 0.14, sx * 0.3, sx * 0.1, 160, "#3f9f36")
    # roof: green band
    s.grad_v(0, yr, W, ysh, "#58b84a", "#3a9a3a")
    s.rect_(0, ysh - 1.5, W, ysh + 1.5, "#2f7a30")
    s.rect_(0, 0, W, yr, "#ffe0a8")
    for x in np.arange(4, W, 7):
        s.rect_(x, 2, x + 1.5, yr - 2, "#f0c478")


def _carton_product(pid):
    def build():
        intact = merge(_carton_parts(pid, cs=5, rows=4))
        w, h, d = dims(pid)
        dm = merge(_carton_parts(pid, cs=3, rows=6))
        dm_body = dm
        # the loft has no interior points on the flat walls -> subdividing rows gives horizontal bands to bend
        dent(dm_body, (w * 0.5, -0.02, d * 0.5), 0.3, 0.07, (-1, 0.1, -1))
        dent(dm_body, (-w * 0.5, -0.12, d * 0.2), 0.22, 0.04, (1, 0, -0.4))
        crumple(dm_body, 21 + len(pid), 0.012, 9.0, 0.2)
        ml.clamp_to(dm_body, np.array([w, h, d]) / 2)
        cfg = PRODUCTS[pid].cfg
        liquid = SW.get(pid + "_liquid", "#fbfdff" if pid == "milk_carton" else "#ff9a1f", (0.6, 0.2, 0.0))
        parts = _carton_parts(pid, cs=1)
        sh = PRODUCTS[pid].sheet
        deb = [piece("Cap", parts[3]),
               piece("Panel", flap_mesh(w * 0.8, h * 0.45, (0.5, 0.45, 1.0, 1.0), sh.name, 0.03).translate(0, -0.08, d * 0.4)),
               piece("Splash1", blob(0.08, 61, 0.4, liquid).translate(0.03, -0.18, 0.05)),
               piece("Splash2", blob(0.055, 62, 0.45, liquid).translate(-0.07, -0.05, 0.0)),
               piece("Splash3", blob(0.04, 63, 0.5, liquid).translate(0.05, 0.08, -0.05))]
        return {"intact": intact, "damaged": dm, "debris": deb}
    build.cfg = None
    PRODUCTS[pid] = build


_carton_product("milk_carton")
_carton_product("juice_carton")


# =======================================================================================================
# ICE
# =======================================================================================================
ICE_W, ICE_H, ICE_DENS = 768, 384, 533.3


def _paint_ice():
    s = ATLAS.add(Sheet("ice", ICE_W, ICE_H, "#2f9df0", ICE))
    PRODUCTS["ice_beam"].sheet = s
    W, H = ICE_W, ICE_H
    rng = np.random.default_rng(42)
    # saturated toy-ice blue with big soft facets (lighter / deeper polygons), calm enough to read as one block
    s.grad_v(0, 0, W, H, "#30a0f2", "#1e86e4")
    pts = rng.uniform([0, 0], [W, H], (34, 2))
    for i, (x, y) in enumerate(pts):
        n = rng.integers(4, 7)
        ang = np.sort(rng.uniform(0, 2 * np.pi, n))
        rad = rng.uniform(34, 96, n)
        poly = [(x + rad[k] * math.cos(ang[k]), y + rad[k] * math.sin(ang[k])) for k in range(n)]
        col = "#5cc2fb" if i % 3 else "#1a7fdc"
        s.poly(poly, col, a=float(rng.uniform(0.10, 0.22)))
    # a few soft inner glows
    for _ in range(10):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(26, 60)
        s.glow(x, y, r, "#7fd2ff", float(rng.uniform(0.15, 0.3)))
    # sparse cracks: deep-blue groove with a thin light edge (like the concept's chunky blocks)

    def crack(x, y, ang, length, width, depth=0):
        pts_ = [(x, y)]
        n = int(length / 16) + 2
        for _ in range(n):
            ang_ = ang + rng.normal(0, 0.38)
            x += 16 * math.cos(ang_)
            y += 16 * math.sin(ang_)
            pts_.append((x, y))
            if depth < 1 and rng.uniform() < 0.22:
                crack(x, y, ang_ + rng.choice([-1, 1]) * rng.uniform(0.6, 1.1), length * 0.5, width * 0.75, depth + 1)
        s.line([(px + 1.2, py_ + 1.2) for px, py_ in pts_], width * 1.2, "#bfeaff", a=0.55)
        s.line(pts_, width * 1.5, "#1668c8", a=0.75)
    for _ in range(11):
        crack(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0, 2 * np.pi), rng.uniform(50, 150), rng.uniform(1.2, 2.0))
    # tiny trapped bubbles + a few sparkles
    for _ in range(40):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.9, 2.2)
        s.ell(x, y, r, col="#d8f4ff", a=0.7)
    for _ in range(7):
        art.sparkle(s, rng.uniform(0, W), rng.uniform(0, H), rng.uniform(4, 7), "#ffffff", 0.85, rng.uniform(0, 45))


def _ice_rects(size, seed):
    """Pick a sub-rect of the ice sheet for every face at constant texel density."""
    w, h, d = size
    rng = np.random.default_rng(seed)
    out = {}
    for name, (fw, fh) in {"+z": (w, h), "-z": (w, h), "+x": (d, h), "-x": (d, h), "+y": (w, d), "-y": (w, d)}.items():
        pw, ph = fw * ICE_DENS, fh * ICE_DENS
        sc = min(1.0, (ICE_W - 4) / pw, (ICE_H - 4) / ph)
        pw, ph = pw * sc, ph * sc
        x0 = rng.uniform(2, ICE_W - 2 - pw) if ICE_W - 4 > pw else 2
        y0 = rng.uniform(2, ICE_H - 2 - ph) if ICE_H - 4 > ph else 2
        out[name] = (x0 / ICE_W, y0 / ICE_H, (x0 + pw) / ICE_W, (y0 + ph) / ICE_H)
    return out


def _ice_block(size, seed, r=0.034, cell=0.13, bev=3):
    grid = tuple(max(1, int(round((s_ - 2 * r) / cell))) for s_ in size)
    m = rbox(size, r, "ice", _ice_rects(size, seed), bev=bev, grid=grid)
    half = np.array(size) / 2
    nz = ml.Noise(seed, 7.0, 5)
    nz2 = ml.Noise(seed + 100, 16.0, 4)

    def chisel(p):
        # hand-cut look: pull the surface slightly inwards with low-frequency noise (never outwards)
        c = np.clip(p, -half + r * 1.6, half - r * 1.6)
        dirv = p - c
        ln = np.linalg.norm(dirv, axis=1, keepdims=True)
        dirv = dirv / np.maximum(ln, 1e-9)
        amt = 0.004 * (0.5 + 0.5 * nz(p)) + 0.0025 * (0.5 + 0.5 * nz2(p))
        return p - dirv * amt[:, None]
    m.deform(chisel)
    lo, hi = m.bounds()                                    # the chisel only pulls inwards: fit the collider exactly
    m.translate(*(-(lo + hi) / 2))
    m.scale(*(np.array(size) / (hi - lo)))
    m.set_crease(80)

    def frost(p, c):
        # frosty bright edges, deeper blue towards the middle of each face
        q = np.abs(p) / half
        edge = np.sort(q, axis=1)[:, 1]                    # second largest normalised coord: 1 on edges
        dist = np.sort((half - np.abs(p)), axis=1)[:, 1]   # distance to the nearest edge (metres)
        k = np.clip(dist / 0.06, 0, 1)
        shade = 1.0 - 0.16 * k
        return c * np.stack([shade * 0.94, shade * 0.975, np.ones_like(shade)], axis=1)
    m.tint(frost)
    m.set_mat("main")
    return m


def ice_chunk(size, seed):
    m = rbox(size, min(size) * 0.22, "ice", _ice_rects(tuple(max(s_, 0.1) for s_ in size), seed), bev=1, grid=(1, 1, 1))
    nz = ml.Noise(seed, 5.0 / max(size), 4)
    m.deform(lambda p: p * (1 + 0.22 * nz(p))[:, None])
    m.rotate("y", seed * 37 % 90).rotate("x", seed * 53 % 40)
    m.set_crease(28)
    return m


def _cracked_ice_slab(size, seed):
    """Two aligned ice faces separated by one tapered, irregular fracture."""
    w, h, d = size
    half_size = (w / 2, h, d)
    seam_z = np.array([-1.0, -0.55, -0.15, 0.25, 0.55, 1.0])
    seam_x = np.array([0.02, -0.065, 0.015, -0.055, 0.06, 0.025]) * w
    halves = []
    for side in (-1, 1):
        half = _ice_block(half_size, seed + 20 + side, r=0.026, cell=0.12, bev=2)

        def fracture_weight(points):
            # 0 at the slab's outside edge and 1 on the exposed fracture wall.
            return 0.5 - side * points[:, 0] / half_size[0]

        def tint_wall(points, colors):
            edge = np.clip((fracture_weight(points) - 0.82) / 0.18, 0, 1)
            return colors * (1.0 - 0.36 * edge[:, None])

        def fit_half(points):
            fitted = points.copy()
            weight = fracture_weight(points)
            seam = np.interp(2 * points[:, 2] / d, seam_z, seam_x)
            gap = w * (0.010 + 0.013 * (points[:, 1] / h + 0.5))
            outside = side * w / 2
            fitted[:, 0] = outside + weight * (seam + side * gap - outside)
            return fitted

        halves.append(half.tint(tint_wall).deform(fit_half))
    return merge(halves)


def _ice_product(pid, seed, n_chunks):
    def build():
        size = tuple(dims(pid))
        intact = _ice_block(size, seed)
        rng = np.random.default_rng(seed)
        deb = []
        w, h, d = size
        for i in range(n_chunks):
            # spread chunks along the block
            fx = (i + 0.5) / n_chunks - 0.5
            cs = np.array([w / n_chunks * 0.8, h * rng.uniform(0.55, 0.85), d * rng.uniform(0.5, 0.8)])
            if w < 0.5:
                cs = np.array(size) * rng.uniform(0.35, 0.55, 3)
                pos = rng.uniform(-0.25, 0.25, 3) * np.array(size)
            else:
                pos = np.array([fx * w, rng.uniform(-0.1, 0.1) * h, rng.uniform(-0.15, 0.15) * d])
            deb.append(piece(f"Chunk{i + 1}", ice_chunk(tuple(cs), seed * 10 + i).translate(*pos)))
        result = {"intact": intact, "debris": deb}
        if pid == "ice_slab":
            result["damaged"] = _cracked_ice_slab(size, seed)
        return result
    PRODUCTS[pid] = build


_ice_product("ice_beam", 1, 6)
_ice_product("ice_cube", 2, 5)
_ice_product("ice_pillar", 3, 5)
_ice_product("ice_slab", 4, 6)


# =======================================================================================================
# WOOD CRATES
# =======================================================================================================
WOOD_W, WOOD_H, STRIP_H, N_STRIPS = 512, 320, 48, 5


def _paint_wood():
    s = ATLAS.add(Sheet("wood", WOOD_W, WOOD_H, "#d9a05e", WOOD))
    PRODUCTS["wood_crate"].sheet = s
    rng = np.random.default_rng(8)
    tones = ["#e2ab66", "#d89a54", "#e8b672", "#d39450", "#dfa560"]
    for i in range(N_STRIPS):
        y0 = i * STRIP_H
        base = tones[i]
        s.grad_v(0, y0, WOOD_W, y0 + STRIP_H, lighten(base, 0.1), darken(base, 0.08))
        # grain
        for k in range(9):
            yy = y0 + 4 + k * (STRIP_H - 8) / 8 + rng.uniform(-1.5, 1.5)
            amp, per, ph = rng.uniform(0.8, 2.4), rng.uniform(90, 220), rng.uniform(0, 6.28)
            pts = [(x, yy + amp * math.sin(x / per * 6.28 + ph)) for x in np.linspace(0, WOOD_W, 40)]
            s.line(pts, rng.uniform(0.7, 1.5), darken(base, rng.uniform(0.12, 0.26)), a=0.7)
        for _ in range(2):                                   # knots
            kx, ky = rng.uniform(30, WOOD_W - 30), y0 + rng.uniform(14, STRIP_H - 14)
            for rr, c in ((7, darken(base, 0.2)), (5, darken(base, 0.34)), (2.4, darken(base, 0.5))):
                s.ell(kx, ky, rr * 1.5, rr, c, a=0.85)
        # edge shading top/bottom of the board
        s.rect_(0, y0, WOOD_W, y0 + 2.5, lighten(base, 0.3), a=0.7)
        s.rect_(0, y0 + STRIP_H - 3, WOOD_W, y0 + STRIP_H, darken(base, 0.3), a=0.7)
    # inner panel: darker vertical planks
    y0 = N_STRIPS * STRIP_H
    ph_ = WOOD_H - y0
    base = "#c58444"
    s.grad_v(0, y0, WOOD_W, WOOD_H, lighten(base, 0.05), darken(base, 0.1))
    for x in np.arange(0, WOOD_W, 32):
        s.rect_(x - 1.2, y0, x + 1.2, WOOD_H, darken(base, 0.42))
        s.rect_(x + 1.2, y0, x + 2.6, WOOD_H, lighten(base, 0.18), a=0.6)
        for k in range(3):
            xx = x + 6 + k * 9 + rng.uniform(-2, 2)
            s.line([(xx, y0), (xx + rng.uniform(-2, 2), WOOD_H)], 0.9, darken(base, 0.18), a=0.6)


def _board(length, width, thick, strip, rng, chamfer=0.004):
    """Board in XY (length along X), front face +Z, uv from one strip of the wood sheet."""
    px = min(length * 480, WOOD_W - 8)
    x0 = rng.uniform(2, WOOD_W - 2 - px)
    y0 = strip * STRIP_H + 2
    rect = (x0 / WOOD_W, y0 / WOOD_H, (x0 + px) / WOOD_W, (y0 + STRIP_H - 4) / WOOD_H)
    return slab((length, width, thick), chamfer, "wood", rect)


def _crate_face(W, H, bt, bw, rng, bays=1, diag="x", z=0.0, dmg=None):
    """Frame + braces for one face of size W x H in the XY plane; outer surface at z.
    dmg = {"rng", "break": bool, "drop": bool} builds the cracked variant: every board slightly skewed,
    optionally the outer brace snapped in two (break) and one frame board snapped short (drop)."""
    parts = []
    zc = z - bt / 2
    drng = dmg["rng"] if dmg else None

    def skew(m, deg, slide):
        if drng is None:
            return m
        return m.rotate("z", drng.uniform(-deg, deg)).translate(drng.uniform(-slide, slide), drng.uniform(-slide, slide), 0)

    def snapped(L, wd, t, gap=0.16, sag=7.0):
        """Board of length L along X replaced by two jagged stubs with a gap; the second one sags."""
        la = L * drng.uniform(0.34, 0.46)
        lb = L * (1.0 - gap) - la
        a = broken_plank(la, wd, t, int(drng.integers(1000))).translate(-L / 2 + la / 2, 0, 0)
        b = broken_plank(lb, wd, t, int(drng.integers(1000))).rotate("z", -sag).translate(L / 2 - lb / 2, -0.012, -t * 0.3)
        return merge([a, b])
    for sy in (-1, 1):
        if dmg and dmg.get("drop") and sy == 1:
            b = snapped(W, bw, bt, gap=0.2, sag=4.0)
        else:
            b = skew(_board(W, bw, bt, int(rng.integers(N_STRIPS)), rng), 1.2, 0.003)
        parts.append(b.translate(0, sy * (H - bw) / 2, zc))
    nx = bays + 1
    xs = np.linspace(-(W - bw) / 2, (W - bw) / 2, nx)
    for x in xs:
        parts.append(skew(_board(H - 2 * bw, bw, bt, int(rng.integers(N_STRIPS)), rng).rotate("z", 90), 1.5, 0.003)
                     .translate(x, 0, zc))
    ih = H - 2 * bw
    for b in range(bays):
        xa, xb = xs[b] + bw / 2, xs[b + 1] - bw / 2
        iw = xb - xa
        L = math.hypot(iw, ih) + bw * 0.6
        ang = math.degrees(math.atan2(ih, iw))
        cxm = (xa + xb) / 2
        kinds = (1, -1) if diag == "x" else ((1,) if (b % 2 == 0) else (-1,))
        for j, sgn in enumerate(kinds):
            t = bt * (0.72 - 0.16 * j)
            if dmg and dmg.get("break") and j == 0 and b == 0:
                m = snapped(L * 0.94, bw * 0.82, t)
            else:
                m = skew(_board(L, bw * 0.82, t, int(rng.integers(N_STRIPS)), rng), 4.0, 0.006)
            parts.append(m.rotate("z", sgn * ang).translate(cxm, 0, z - bt + t / 2))
    return merge(parts)


def _crate(size, seed, bays=1, bt=0.02, bw=0.062, damaged=False):
    w, h, d = size
    rng = np.random.default_rng(seed)
    y0 = N_STRIPS * STRIP_H
    ph_ = WOOD_H - y0

    def prect(fw, fh):
        px = min(fw * 480, WOOD_W - 8)
        x0 = rng.uniform(2, WOOD_W - 2 - px)
        return (x0 / WOOD_W, (y0 + 2) / WOOD_H, (x0 + px) / WOOD_W, (WOOD_H - 2) / WOOD_H)
    inner = (w - 2 * bt, h - 2 * bt, d - 2 * bt)
    faces = {"+z": prect(w, h), "-z": prect(w, h), "+x": prect(d, h), "-x": prect(d, h), "+y": prect(w, d), "-y": prect(w, d)}
    panel = rbox(inner, 0.003, "wood", faces, bev=1)
    panel.tint(lambda p, c: c * (0.62 if damaged else 0.86))     # cracked: darker inside reads as gaps / holes
    drng = np.random.default_rng(seed + 900)

    def dm(**kw):
        return dict(rng=drng, **kw) if damaged else None
    parts = [panel]
    parts.append(_crate_face(w, h, bt, bw, rng, bays, "x", d / 2, dm(**{"break": True, "drop": True})))
    parts.append(_crate_face(w, h, bt, bw, rng, bays, "x", d / 2, dm(**{"break": True})).rotate("y", 180))
    parts.append(_crate_face(d - 2 * bt, h, bt, bw, rng, 1, "s", w / 2, dm(**{"break": True})).rotate("y", 90))
    parts.append(_crate_face(d - 2 * bt, h, bt, bw, rng, 1, "s", w / 2, dm()).rotate("y", -90))
    parts.append(_crate_face(w - 2 * bt, d - 2 * bt, bt, bw, rng, bays, "s", h / 2, dm(drop=True)).rotate("x", -90))
    parts.append(_crate_face(w - 2 * bt, d - 2 * bt, bt, bw, rng, bays, "n", h / 2, dm()).rotate("x", 90))
    m = merge(parts)
    if damaged:
        ml.clamp_to(m, np.array(size) / 2)
    return m


def broken_plank(length, width, thick, seed):
    rng = np.random.default_rng(seed)
    strip = int(rng.integers(N_STRIPS))
    px = min(length * 480, WOOD_W - 8)
    x0 = rng.uniform(2, WOOD_W - 2 - px)
    hw = width / 2
    # jagged ends
    pts = [(-length / 2 + rng.uniform(0, 0.04), -hw), (length / 2 - rng.uniform(0.0, 0.05), -hw),
           (length / 2 - rng.uniform(0.02, 0.06), -hw * 0.3), (length / 2, hw * 0.2), (length / 2 - rng.uniform(0.02, 0.07), hw),
           (-length / 2 + rng.uniform(0.02, 0.06), hw), (-length / 2, hw * 0.1), (-length / 2 + rng.uniform(0.03, 0.06), -hw * 0.4)]

    def uvf(p):
        u = (x0 + (p[:, 0] / length + 0.5) * px) / WOOD_W
        v = (strip * STRIP_H + 2 + (0.5 - p[:, 1] / width) * (STRIP_H - 4)) / WOOD_H
        return np.stack([u, v], axis=1)
    return ml.extrude_poly(pts, thick, "wood", uv_fn=uvf)


def _crate_product(pid, seed, bays=1, bw=0.062):
    def build():
        size = tuple(dims(pid))
        intact = _crate(size, seed, bays, bw=bw)
        w, h, d = size
        rng = np.random.default_rng(seed + 50)
        deb = []
        for i in range(6):
            L = rng.uniform(0.5, 0.95) * (w if i < 3 else h)
            m = broken_plank(L, bw, 0.02, seed * 20 + i)
            m.rotate("z", rng.uniform(-30, 30) + (90 if i >= 3 else 0)).rotate("y", rng.uniform(0, 180))
            deb.append(piece(f"Plank{i + 1}", m.translate(*(rng.uniform(-0.3, 0.3, 3) * np.array(size)))))
        return {"intact": intact, "damaged": _crate(size, seed, bays, bw=bw, damaged=True), "debris": deb}
    PRODUCTS[pid] = build


_crate_product("wood_crate", 1)
_crate_product("wood_crate_small", 2, bw=0.052)
_crate_product("wood_crate_long", 3, bays=2)


# =======================================================================================================
# driver
# =======================================================================================================
PAINTERS = [_paint_cola, _paint_orange_bottle, _paint_soda_blue, _paint_soda_lime, _paint_apple_can,
            lambda: [_paint_jar(p) for p in JAR_STYLES], _paint_chips, _paint_peanut, _paint_cookie_pack,
            _paint_cereal, _paint_cracker, _paint_cookie_box, lambda: _paint_kraft("shipping_box", False),
            lambda: _paint_kraft("cardboard_box_large", True), _paint_milk, _paint_juice, _paint_ice, _paint_wood]


import candy  # noqa: E402  (Candy Works products; registers builders in PRODUCTS and appends its painters)
import fair  # noqa: E402  (Rooftop Fair products; third atlas pass, see fair.py)


# Future collections register their painters here and use the usual ATLAS.add / BoxSheet / Wrap helpers.
# Their builders may also reuse any existing sheet (including an existing swatch).
EXTRA_PAINTERS = []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="comma-separated product IDs to export")
    args = parser.parse_args()
    only = set(args.only.split(",")) if args.only else set()
    unknown = only.difference(BY_ID)
    if unknown:
        parser.error("unknown product IDs: " + ", ".join(sorted(unknown)))
    OUT.mkdir(exist_ok=True)
    for p in PAINTERS:
        p()
    MISC()
    ATLAS.extra = True
    for painter in EXTRA_PAINTERS:
        painter()
    built = {}
    for p in CATALOG:
        pid = p["id"]
        assert pid in PRODUCTS, f"no builder for {pid}"
        built[pid] = PRODUCTS[pid]()
    pages = paint.ProductPages(ATLAS, ATLAS.pack(), ATLAS.sheets | ATLAS.extra_sheets)
    manifest = {"products": []}
    for pid, res in built.items():
        meshes = [res["intact"]] + [m for _, m, _ in res.get("debris", [])]
        if res.get("damaged") is not None:
            meshes.append(res["damaged"])
        page = pages.assign(name for mesh in meshes for name in mesh.sheet)
        if only and pid not in only:
            continue
        rects = pages.rects[page]
        d = np.array(dims(pid))
        doc = {"id": pid, "dimensions": d.tolist(), "intact": ml.export_mesh(res["intact"], rects)}
        if res.get("damaged") is not None:
            doc["damaged"] = ml.export_mesh(res["damaged"], rects)
        doc["debris"] = []
        for name, mesh, pos in res.get("debris", []):
            e = ml.export_mesh(mesh, rects)
            e["name"] = name
            e["pos"] = pos
            doc["debris"].append(e)
        (OUT / f"{pid}.json").write_text(json.dumps(doc))
        lo, hi = res["intact"].bounds()
        ext = hi - lo
        err = np.abs(ext - d).max()
        off = np.abs((hi + lo) / 2).max()
        dm_t = doc["damaged"]["tris"] if "damaged" in doc else 0
        deb_t = [e["tris"] for e in doc["debris"]]
        flag = "" if (err < 0.004 and off < 0.003) else "   <-- SIZE MISMATCH"
        print(f"{pid:22s} tris {doc['intact']['tris']:5d}  dmg {dm_t:5d}  debris {len(deb_t)} max {max(deb_t) if deb_t else 0:4d}"
              f"  ext err {err * 1000:5.1f} mm  centre off {off * 1000:4.1f} mm{flag}")
        manifest["products"].append({"id": pid, "page": page + 1, "has_damaged": "damaged" in doc, "debris": len(doc["debris"])})
    print(f"Released atlas fill {ATLAS.fill:.1%}; {len(pages.images)} page(s)")
    manifest["pages"] = len(pages.images)
    for index, (alb, mask) in enumerate(pages.images):
        suffix = "" if index == 0 else f"_{index + 1}"
        alb.save(OUT / f"products_albedo{suffix}.png")
        mask.resize((ATLAS.size // 2, ATLAS.size // 2), paint.Image.LANCZOS).save(OUT / f"products_mask{suffix}.png")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    write_json()


if __name__ == "__main__":
    main()
