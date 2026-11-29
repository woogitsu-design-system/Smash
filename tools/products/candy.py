"""Candy Works products (levels 61-80): candy-shop goods + three mechanic products.

Imported at the end of gen_products.py. Everything here is appended AFTER the original 26 products:
  * its texture sheets are "late" atlas sheets (paint.Atlas.late) -> they only use the atlas space the original
    sheets left free, so the original uv rects / meshes stay byte-identical;
  * it has its own swatch sheet (SW2) for the same reason (the original swatch cells are handed out lazily).
All art is original and procedural: no text, no letters, no numbers, no logos.
"""
from __future__ import annotations
import math
import sys
import numpy as np

import meshlib as ml
from meshlib import Mesh, lathe, loft, rbox, merge, torus, sphere, dent, crumple
import paint
from paint import (Sheet, Swatches, mix, lighten, darken, ellipse_pts, xf, star_pts, CARD, PRINT, GLOSSY, PAPER,
                   FOIL, PAINTED_METAL, GOLD, GLASS, PLASTIC, CLOTH, MATTE)
import art

g = sys.modules.get("gen_products") or sys.modules["__main__"]
ATLAS, PRODUCTS, dims, piece, fit = g.ATLAS, g.PRODUCTS, g.dims, g.piece, g.fit

ST = {}                 # sheets / wraps by name (filled by the painters)
SW2 = None              # candy swatch sheet
SOFT = (0.0, 0.9, 0.0)
SUGAR = (0.25, 0.3, 0.0)
IRON = (0.0, 0.42, 0.55)
CHOC = (0.1, 0.36, 0.0)
GUM = ["#e8323c", "#ffcf2e", "#2f8fe8", "#4cc44a", "#ff8a1e", "#ff6fb0", "#9a5be0"]
BEARS = ["#e8323c", "#ff9a1e", "#ffd02e", "#4cc44a"]
MACARON = ["#ff9ec4", "#b8e07a", "#ffe27a", "#c9a8f0", "#f0527a"]


def sw(key, col=None, pbr=CARD):
    return SW2.get(key, col, pbr)


def tri_tint(m, fn):
    """Crisp per-triangle colour: fn(centroids (T,3)) -> (T,3) multiplier."""
    c = np.asarray(fn(m.P.mean(axis=1)), dtype=float)
    m.C = m.C * c[:, None, :]
    return m


def rgb(c):
    return np.array(paint.hx(c)[:3], dtype=float) / 255.0


# =======================================================================================================
# 2D art
# =======================================================================================================
def gumball(s, x, y, r, col):
    s.ell(x, y, r, col=darken(col, 0.3))
    s.ell(x - r * 0.05, y - r * 0.07, r * 0.92, col=col)
    s.ell(x + r * 0.2, y + r * 0.28, r * 0.5, r * 0.36, darken(col, 0.14), a=0.5)
    s.ell(x - r * 0.32, y - r * 0.36, r * 0.3, r * 0.2, "#ffffff", a=0.9, rot=-30)


def lollipop(s, cx, cy, r, c1, c2, stick=1.6, rot=0.0, arms=6, pbr=None):
    """Swirl lollipop on a white stick. rot = stick direction (deg, 0 = straight down)."""
    a = math.radians(rot)
    ex, ey = cx - math.sin(a) * r * (1 + stick), cy + math.cos(a) * r * (1 + stick)
    s.line([(cx + 1.5, cy + 1.5), (ex + 1.5, ey + 1.5)], r * 0.17, "#00000030")
    s.line([(cx, cy), (ex, ey)], r * 0.16, "#fffaf0", pbr)
    s.line([(cx + r * 0.03, cy), (ex + r * 0.03, ey)], r * 0.05, "#e2d4c0", a=0.8)
    swirl(s, cx, cy, r, c1, c2, arms, pbr)


def swirl(s, cx, cy, r, c1, c2, arms=6, pbr=None, twist=2.4):
    s.ell(cx + r * 0.05, cy + r * 0.07, r * 1.04, col="#00000038")
    s.ell(cx, cy, r, col=c2, pbr=pbr)
    n = 12
    for k in range(arms):
        a0 = 2 * math.pi * k / arms
        a1 = a0 + math.pi / arms
        pts = [(cx, cy)]
        for i in range(1, n + 1):
            rr = r * i / n
            pts.append((cx + rr * math.cos(a0 + twist * i / n), cy + rr * math.sin(a0 + twist * i / n)))
        for i in range(n, 0, -1):
            rr = r * i / n
            pts.append((cx + rr * math.cos(a1 + twist * i / n), cy + rr * math.sin(a1 + twist * i / n)))
        s.poly(pts, c1, pbr)
    s.ring(cx, cy, r, max(1.0, r * 0.07), darken(c1, 0.18), a=0.9)
    s.soft(lambda m: m.ell(cx - r * 0.35, cy - r * 0.4, r * 0.34, r * 0.2, rot=-35), r * 0.12, "#ffffff", 0.75)


def gummy(s, cx, cy, h, col, rot=0.0, pbr=None):
    """Gummy bear, total height h."""
    u = h / 2.2
    dk, lt = darken(col, 0.22), lighten(col, 0.35)

    def e(x, y, rx, ry, c, a=1.0):
        px, py = xf([(x, y)], cx, cy, u, rot)[0]
        s.ell(px, py, rx * u, ry * u, c, pbr, a, rot=rot)
    for sx in (-1, 1):
        e(sx * 0.42, -0.98, 0.2, 0.2, dk)             # ears
        e(sx * 0.62, -0.02, 0.24, 0.17, dk)           # arms
        e(sx * 0.36, 0.86, 0.26, 0.24, dk)            # legs
    e(0, 0.3, 0.6, 0.66, col)                         # body
    e(0, -0.58, 0.52, 0.46, col)                      # head
    for sx in (-1, 1):
        e(sx * 0.42, -0.98, 0.11, 0.11, col)
        e(sx * 0.62, -0.02, 0.16, 0.1, col)
        e(sx * 0.36, 0.86, 0.17, 0.15, col)
    e(0, 0.36, 0.34, 0.4, lt, 0.55)                   # belly
    e(0, -0.46, 0.2, 0.15, lt, 0.7)                   # muzzle
    e(-0.22, -0.74, 0.12, 0.07, "#ffffff", 0.75)      # highlight


def toffee(s, cx, cy, w, wrap="#ff9a2e", stripe="#ffd86a", rot=0.0, pbr=None):
    """Wrapped sweet with twisted ends, total width w."""
    u = w / 2.0

    def P(pts, c, a=1.0):
        s.poly(xf(pts, cx, cy, u, rot), c, pbr, a)
    for sx in (-1, 1):
        P([(sx * 0.46, 0), (sx * 1.0, -0.36), (sx * 0.9, -0.12), (sx * 1.0, 0.0), (sx * 0.9, 0.14), (sx * 1.0, 0.36)],
          darken(wrap, 0.12))
        P([(sx * 0.46, 0), (sx * 1.0, -0.36), (sx * 0.9, -0.12)], lighten(wrap, 0.25))
        P([(sx * 0.46, 0), (sx * 0.9, 0.14), (sx * 1.0, 0.36)], darken(wrap, 0.25))
    px, py = cx, cy
    s.ell(px, py, u * 0.56, u * 0.36, wrap, pbr, rot=rot)
    for k in (-0.26, 0.0, 0.26):
        P([(k - 0.06, -0.36), (k + 0.06, -0.36), (k + 0.06, 0.36), (k - 0.06, 0.36)], stripe)
    P([(-0.6, -0.4), (-0.52, -0.4), (-0.52, 0.4), (-0.6, 0.4)], "#00000000")
    s.ring(px, py, 1, 1, wrap, a=0.0)
    ex, ey = xf([(-0.2, -0.16)], cx, cy, u, rot)[0]
    s.soft(lambda m: m.ell(ex, ey, u * 0.26, u * 0.08, rot=rot), u * 0.06, "#ffffff", 0.8)


def choc_squares(s, x0, y0, w, h, nx, ny, col="#6b3a1e"):
    s.rrect(x0, y0, x0 + w, y0 + h, 3, darken(col, 0.3))
    cw, ch = w / nx, h / ny
    for j in range(ny):
        for i in range(nx):
            ax, ay = x0 + i * cw + 1.2, y0 + j * ch + 1.2
            s.rrect(ax, ay, ax + cw - 2.4, ay + ch - 2.4, 2, col)
            s.rrect(ax + cw * 0.16, ay + ch * 0.16, ax + cw * 0.84 - 2.4, ay + ch * 0.8 - 2.4, 1.5, lighten(col, 0.16))
            s.rect_(ax + cw * 0.2, ay + ch * 0.2, ax + cw * 0.6, ay + ch * 0.28, lighten(col, 0.4), a=0.7)


def scallops(s, x0, x1, y, r, col, pbr=None, down=True):
    n = max(2, int(round((x1 - x0) / (2 * r))))
    rr = (x1 - x0) / n / 2
    for i in range(n):
        s.ell(x0 + rr * (2 * i + 1), y, rr, rr, col, pbr)
    if down:
        s.rect_(x0, y - rr * 6, x1, y, col, pbr)


# =======================================================================================================
# painters
# =======================================================================================================
def _paint_gumball():
    R, hh = 0.18, 0.23
    wr = g.Wrap("gumball_jar", R, 0.135, -0.17, base="#d6f1fa", pbr=GLASS, w=288)
    ST["gumball_jar"] = wr
    s, W, H = wr.s, wr.W, wr.WH
    s.grad_v(0, 0, W, H, "#e6f8fd", "#b9e4f3")
    rng = np.random.default_rng(21)
    rr = W * 0.068
    y = H - rr * 0.8
    row = 0
    fill = wr.py(0.035)
    while y > fill:
        x = (row % 2) * rr
        while x < W - 1:
            col = GUM[int(rng.integers(len(GUM)))]
            jx, jy = rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5)
            for dx in (-W, 0, W):
                gumball(s, x + jx + dx, y + jy, rr, col)
            x += rr * 2.0
        y -= rr * 1.72
        row += 1
    # glass: bright rim under the lid, streaks, a darker foot
    s.grad_v(0, 0, W, wr.py(0.1), "#f4fcff", "#e0f5fb", a=0.9)
    g.glass_streaks(s, W, wr.py(0.1), H - 10, "#ffffff", 0.55, xs=(0.16, 0.88), widths=(0.05, 0.02))
    g.glass_streaks(s, W, wr.py(0.08), H - 30, "#ffffff", 0.5, xs=(0.2,), widths=(0.014,))
    s.grad_v(0, H - 10, W, H, "#9fd3ea", "#7fbfe0", a=0.8)


def _paint_lollipop():
    bs = g.BoxSheet("lollipop_box", dims("lollipop_box"), "#7a4fd8", PRINT, dens=448.0)
    ST["lollipop_box"] = bs
    s = bs.s
    pur_l, pur_d, cream = "#8f63ea", "#5f38c4", "#fff4dc"
    for r in (bs.F, bs.S, bs.T, bs.X):
        x0, y0, w, h = r
        s.grad_v(x0, y0, x0 + w, y0 + h, pur_l, pur_d)
    # front: three big lollipops fanned out of a cream scalloped band
    x0, y0, w, h = bs.F
    rng = np.random.default_rng(4)
    for _ in range(26):
        s.ell(x0 + rng.uniform(4, w - 4), y0 + rng.uniform(4, h * 0.8), rng.uniform(1.2, 2.6), col="#b79cff", a=0.7)
    lollipop(s, x0 + w * 0.24, y0 + h * 0.36, w * 0.2, "#ffffff", "#ff4f9a", 1.9, rot=14)
    lollipop(s, x0 + w * 0.76, y0 + h * 0.36, w * 0.2, "#fff2a8", "#ff8a1e", 1.9, rot=-14)
    lollipop(s, x0 + w * 0.5, y0 + h * 0.3, w * 0.25, "#ffffff", "#14b8c4", 1.7, rot=0)
    s.rect_(x0, y0 + h * 0.86, x0 + w, y0 + h, cream, PAPER)
    scallops(s, x0, x0 + w, y0 + h * 0.86, w / 14, cream, PAPER, down=False)
    for k in range(5):
        s.ell(x0 + w * (0.1 + 0.2 * k), y0 + h * 0.935, w * 0.03, col=("#ff4f9a", "#ff8a1e", "#14b8c4")[k % 3])
    for (ox, oy, r_) in ((0.1, 0.1, 5), (0.9, 0.08, 4), (0.5, 0.62, 3.5), (0.1, 0.62, 3), (0.9, 0.6, 4)):
        art.sparkle(s, x0 + ox * w, y0 + oy * h, r_, "#fff6c0", 0.95)
    g._edge_shade(s, bs.F, 0.12)
    # side: one lollipop
    x0, y0, w, h = bs.S
    lollipop(s, x0 + w * 0.5, y0 + h * 0.34, w * 0.3, "#ffffff", "#ff4f9a", 2.0)
    s.rect_(x0, y0 + h * 0.86, x0 + w, y0 + h, cream, PAPER)
    scallops(s, x0, x0 + w, y0 + h * 0.86, w / 8, cream, PAPER, down=False)
    g._edge_shade(s, bs.S, 0.14)
    # top: flap seam + cream tab
    x0, y0, w, h = bs.T
    s.rect_(x0, y0 + h * 0.5 - 1, x0 + w, y0 + h * 0.5 + 1, darken(pur_d, 0.3))
    s.rrect(x0 + w * 0.38, y0 + h * 0.5 - 1, x0 + w * 0.62, y0 + h * 0.5 + 14, 6, cream, PAPER)
    g._edge_shade(s, bs.T, 0.14)
    # spare corner: swirl for the loose lollipops (debris)
    x0, y0, w, h = bs.X
    s.rect_(x0, y0, x0 + w, y0 + h, "#ff4f9a", GLOSSY)
    bs.swirl = (x0 + w / 2, y0 + h / 2, min(w, h) / 2 - 3)
    swirl(s, *bs.swirl, "#ffffff", "#ff4f9a", 6, GLOSSY)


CHOC_DENS = 400.0


def _paint_choco():
    w, _, d = dims("choco_stack")
    tw, td, sh = int(w * CHOC_DENS), int(d * CHOC_DENS), 28
    s = ATLAS.add(Sheet("choco_stack", tw, td + 2 * sh, "#e23a3a", PAPER))
    ST["choco_stack"] = s
    s.T, s.F, s.S = (0, 0, tw, td), (0, td, tw, sh), (0, td + sh, td, sh)
    red_l, red_d, gold_l, gold_d, cream = "#f04a44", "#c8242e", "#ffe08a", "#d99a2a", "#fff4dc"

    def wrapper(r, art_=True):
        x0, y0, ww, hh = r
        s.grad_v(x0, y0, x0 + ww, y0 + hh, gold_l, gold_d, pbr=FOIL)
        rng = np.random.default_rng(int(ww + hh))
        for _ in range(int(ww * hh / 160)):                  # foil crinkles
            ax, ay = rng.uniform(x0, x0 + ww), rng.uniform(y0, y0 + hh)
            s.line([(ax, ay), (ax + rng.uniform(-9, 9), ay + rng.uniform(-9, 9))], 1.0, "#fff6c8", a=0.5)
        s.grad_v(x0 + ww * 0.14, y0, x0 + ww * 0.86, y0 + hh, red_l, red_d, pbr=PAPER)
        for xx in (0.14, 0.86):
            s.rect_(x0 + ww * xx - 1, y0, x0 + ww * xx + 1, y0 + hh, darken(red_d, 0.25), a=0.7)
        s.rect_(x0 + ww * 0.17, y0, x0 + ww * 0.19, y0 + hh, cream, a=0.9)
        s.rect_(x0 + ww * 0.81, y0, x0 + ww * 0.83, y0 + hh, cream, a=0.9)
        return x0, y0, ww, hh
    x0, y0, ww, hh = wrapper(s.T)
    s.rrect(x0 + ww * 0.3, y0 + hh * 0.16, x0 + ww * 0.7, y0 + hh * 0.84, 12, darken(red_d, 0.2), a=0.5)
    s.rrect(x0 + ww * 0.295, y0 + hh * 0.14, x0 + ww * 0.695, y0 + hh * 0.82, 12, cream, PAPER)
    choc_squares(s, x0 + ww * 0.36, y0 + hh * 0.25, ww * 0.27, hh * 0.46, 3, 2)
    wrapper(s.F)
    x0, y0, ww, hh = s.S
    s.grad_v(x0, y0, x0 + ww, y0 + hh, gold_l, gold_d, pbr=FOIL)
    for k in range(7):                                       # folded foil end
        xx = x0 + ww * (k + 0.5) / 7
        s.line([(xx, y0), (x0 + ww / 2 + (xx - x0 - ww / 2) * 0.3, y0 + hh / 2), (xx, y0 + hh)], 1.2, "#b87a1a", a=0.6)


def _paint_gummy():
    wr = g.Wrap("gummy_tub", 0.165, 0.10, -0.17, base="#fff1dc", pbr=PLASTIC, w=288)
    ST["gummy_tub"] = wr
    s, W, H = wr.s, wr.W, wr.WH
    s.grad_v(0, 0, W, H, "#fff6e6", "#ffe2b8")
    rng = np.random.default_rng(31)
    bh = H * 0.36
    row = 0
    y = H - bh * 0.45
    while y > -bh * 0.2:
        x = (row % 2) * bh * 0.42
        while x < W - 1:
            col = BEARS[int(rng.integers(len(BEARS)))]
            rot = float(rng.uniform(-35, 35))
            jy = rng.uniform(-3, 3)
            for dx in (-W, 0, W):
                gummy(s, x + dx, y + jy, bh, col, rot, PLASTIC)
            x += bh * 0.84
        y -= bh * 0.78
        row += 1
    # round paper label with one big bear, front and back
    cx, cy = W / 2, H * 0.52
    s.ell(cx + 2, cy + 3, H * 0.44, col="#00000030")
    s.ell(cx, cy, H * 0.44, col="#3aa838", pbr=PAPER)
    s.ell(cx, cy, H * 0.39, col="#fffaf0", pbr=PAPER)
    gummy(s, cx, cy + H * 0.02, H * 0.6, "#e8323c", 0, PAPER)
    g.glass_streaks(s, W, 6, H - 8, "#ffffff", 0.5, xs=(0.1, 0.92), widths=(0.045, 0.02))
    s.grad_v(0, H - 9, W, H, "#f0c890", "#ffe6c0", a=0.8)


def _paint_cane():
    s = ATLAS.add(Sheet("candy_cane", 112, 256, "#fffaf2", GLOSSY))
    ST["candy_cane"] = s
    W, H = 112, 256
    s.grad_h(0, 0, W, H, "#ffffff", "#f6ece0")
    shift = W * 1.5                                          # the stripe moves 1.5 turns over the stick length
    for k in range(-4, 5):
        for (off, wd, col) in ((0, 24, "#e8222e"), (33, 5, "#e8222e"), (43, 5, "#3fbf4a")):
            xa = k * 56 + off
            s.poly([(xa, 0), (xa + wd, 0), (xa + wd + shift, H), (xa + shift, H)], col, GLOSSY)
    s.soft(lambda m: m.rect_(W * 0.42, 0, W * 0.5, H), 5, "#ffffff", 0.55)     # gloss line along the front


def _paint_toffee():
    bs = g.BoxSheet("toffee_tin", dims("toffee_tin"), "#1f9d57", PAINTED_METAL, dens=448.0)
    ST["toffee_tin"] = bs
    s = bs.s
    gr_l, gr_d, cream, gold_l, gold_d = "#2fb868", "#157a44", "#fff3d6", "#ffe08a", "#d99a2a"
    for r in (bs.F, bs.S, bs.T, bs.X):
        x0, y0, w, h = r
        s.grad_v(x0, y0, x0 + w, y0 + h, gr_l, gr_d)

    def trims(r):
        x0, y0, w, h = r
        s.grad_v(x0, y0, x0 + w, y0 + h * 0.2, gold_l, gold_d, pbr=GOLD)      # lid skirt
        s.rect_(x0, y0 + h * 0.2, x0 + w, y0 + h * 0.2 + 2.5, darken(gr_d, 0.35))
        s.rect_(x0, y0 + h * 0.2 + 2.5, x0 + w, y0 + h * 0.2 + 4, lighten(gr_l, 0.3), a=0.8)
        s.grad_v(x0, y0 + h * 0.9, x0 + w, y0 + h, gold_d, gold_l, pbr=GOLD)
        for k in range(int(w / 12)):
            s.ell(x0 + 6 + k * 12, y0 + h * 0.1, 2.2, col="#fff6c8", pbr=GOLD)

    def medallion(r, n):
        x0, y0, w, h = r
        cx, cy = x0 + w / 2, y0 + h * 0.56
        ry = h * 0.29
        rx = min(w * 0.42, ry * (1.9 if n > 1 else 1.25))
        s.ell(cx, cy, rx + 4, ry + 4, gold_l, GOLD)
        s.ell(cx, cy, rx, ry, cream, PAPER)
        if n > 1:
            toffee(s, cx - rx * 0.4, cy - ry * 0.18, rx * 0.95, "#ff9a2e", "#ffd86a", -16, PAPER)
            toffee(s, cx + rx * 0.36, cy + ry * 0.22, rx * 0.95, "#e8323c", "#ffb0a0", 14, PAPER)
        else:
            toffee(s, cx, cy, rx * 1.6, "#ff9a2e", "#ffd86a", -20, PAPER)
    trims(bs.F)
    medallion(bs.F, 2)
    g._edge_shade(s, bs.F, 0.1)
    trims(bs.S)
    medallion(bs.S, 1)
    g._edge_shade(s, bs.S, 0.12)
    # lid: gold frame, three sweets
    x0, y0, w, h = bs.T
    s.rect_(x0, y0, x0 + w, y0 + h, gold_d, GOLD)
    s.rrect(x0 + 5, y0 + 5, x0 + w - 5, y0 + h - 5, 16, gold_l, GOLD)
    s.rrect(x0 + 11, y0 + 11, x0 + w - 11, y0 + h - 11, 12, gr_l)
    s.rrect(x0 + 15, y0 + 15, x0 + w - 15, y0 + h - 15, 9, gr_d, a=0.5)
    toffee(s, x0 + w * 0.28, y0 + h * 0.36, w * 0.34, "#ff9a2e", "#ffd86a", -20)
    toffee(s, x0 + w * 0.7, y0 + h * 0.42, w * 0.34, "#e8323c", "#ffb0a0", 18)
    toffee(s, x0 + w * 0.45, y0 + h * 0.72, w * 0.34, "#ffd02e", "#fff2a8", 4)


def _paint_jelly():
    s = ATLAS.add(Sheet("jelly_block", 128, 128, "#7ed321", GLASS))
    ST["jelly_block"] = s
    s.grad_v(0, 0, 128, 128, "#b4f04a", "#4fb81e")
    rng = np.random.default_rng(5)
    for _ in range(5):                                       # fruit set in the jelly
        x, y, r = rng.uniform(22, 106), rng.uniform(40, 104), rng.uniform(9, 13)
        s.ell(x, y, r, col="#d8263a", a=0.55)
        s.ell(x - r * 0.25, y - r * 0.25, r * 0.45, col="#ff7a8a", a=0.5)
    for _ in range(16):
        art.bubble(s, rng.uniform(8, 120), rng.uniform(8, 120), rng.uniform(1.5, 3.5), "#eaffc0", 0.8)
    s.soft(lambda m: m.rrect(14, 12, 60, 24, 6), 5, "#ffffff", 0.7)
    s.soft(lambda m: m.rrect(14, 30, 22, 70, 4), 4, "#ffffff", 0.45)
    s.grad_v(0, 104, 128, 128, "#4fb81e", "#2f8f14", a=0.6)


def _paint_all():
    global SW2
    ATLAS.late = True
    try:
        SW2 = Swatches("swatches_candy", 16, 4)
        ATLAS.add(SW2.sheet)
        for fn in (_paint_gumball, _paint_lollipop, _paint_choco, _paint_gummy, _paint_cane, _paint_toffee,
                   _paint_jelly):
            fn()
    finally:
        ATLAS.late = False


g.PAINTERS.append(_paint_all)


# =======================================================================================================
# shared 3D bits
# =======================================================================================================
def swn():
    return SW2.sheet.name


def frustum(w, d, h, inset, uv):
    """Chocolate pip: truncated pyramid standing on y=0 (no bottom face)."""
    a, b = w / 2, d / 2
    lo = [(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b)]
    hi = [(-a + inset, h, -b + inset), (a - inset, h, -b + inset), (a - inset, h, b - inset), (-a + inset, h, b - inset)]
    P = []
    for i in range(4):
        j = (i + 1) % 4
        P += [lo[i], hi[i], hi[j], lo[i], hi[j], lo[j]]
    P += [hi[0], hi[3], hi[2], hi[0], hi[2], hi[1]]
    P = np.array(P, dtype=float).reshape(-1, 3, 3)
    U = np.broadcast_to(np.asarray(uv, dtype=float), (len(P), 3, 2)).copy()
    m = Mesh.from_tris(P, U, swn(), crease=30.0)
    return tri_tint(m, lambda c: np.where((c[:, 1] > h * 0.8)[:, None], 1.18, 1.0) * np.ones((len(c), 3)))


def wrapped_candy(scale, body_uv, fan_uv, seg=10, fine=False):
    """Sweet in a twisted wrapper lying along X; at scale 1 it is 0.48 x 0.24 x 0.24 m."""
    k = scale
    body_pts = [(0.036, -0.14), (0.078, -0.128), (0.106, -0.1), (0.118, -0.05), (0.12, 0.0), (0.118, 0.05), (0.106, 0.1),
                (0.078, 0.128), (0.036, 0.14)]
    if not fine:
        body_pts = body_pts[::2]
    body = lathe([(r * k, y * k) for r, y in body_pts], seg, swn(), flat_uv=body_uv, crease=70)
    n = 8

    def pleat(phi, r, y):
        t = np.clip((abs(y) / k - 0.14) / 0.1, 0, 1)
        return 1 + 0.12 * t * np.cos(n * phi)
    top = [(0.036, 0.14), (0.06, 0.17), (0.085, 0.205), (0.107, 0.24), (0.06, 0.215), (0.0, 0.2)]
    if not fine:
        top = [top[0], top[2], top[3], top[5]]
    fan_t = lathe([(r * k, y * k) for r, y in top], seg, swn(), flat_uv=fan_uv, rmod=pleat, crease=40)
    fan_b = lathe([(r * k, -y * k) for r, y in top[::-1]], seg, swn(), flat_uv=fan_uv, rmod=pleat, crease=40)
    for f in (fan_t, fan_b):
        f.tint(lambda p, c: c * (0.86 + 0.14 * np.cos(n * np.arctan2(p[:, 0], p[:, 2])))[:, None])
    return merge([body, fan_t, fan_b]).rotate("z", 90)


def macaron(col_uv, cream_uv, seg=14, R=0.15, hh=0.05):
    k = R / 0.15
    bot = [(0, -hh), (0.1 * k, -hh), (0.134 * k, -hh * 0.84), (0.148 * k, -hh * 0.56), (R, -hh * 0.34), (0.143 * k, -hh * 0.24)]
    cream = [(0.132 * k, -hh * 0.24), (0.139 * k, 0.0), (0.132 * k, hh * 0.24)]
    top = [(r, -y) for r, y in bot[::-1]]
    return merge([lathe(bot, seg, swn(), flat_uv=col_uv, crease=60), lathe(cream, seg, swn(), flat_uv=cream_uv, crease=60),
                  lathe(top, seg, swn(), flat_uv=col_uv, crease=60)])


def cupcake(i, seg=12, squash=1.0):
    """One cupcake standing on y=0, 0.195 m tall, radius 0.082."""
    frost = [("#ff7fb0", "#ff5a98"), ("#fff6ea", "#ffe2c4"), ("#8fe6d2", "#5fcdb6"), ("#ffd86a", "#ffb93a")][i % 4]
    cup = ["#ffcf3a", "#3ac8d8", "#ff8a4a"][i % 3]
    white = sw("white_soft", "#ffffff", SOFT)
    paper = sw("white_paper", "#ffffff", PAPER)
    wrap = lathe([(0, 0), (0.05, 0), (0.062, 0.036), (0.074, 0.075)], seg, swn(), flat_uv=paper, crease=20)
    c1, c2 = rgb(cup), rgb(darken(cup, 0.22))

    def pleats(c):
        par = (np.floor(np.arctan2(c[:, 0], c[:, 2]) / (2 * np.pi) * seg + 1e-6) % 2).astype(bool)
        return np.where(par[:, None], c1, c2)
    tri_tint(wrap, pleats)
    prof = [(0.074, 0.075), (0.082, 0.088), (0.074, 0.106), (0.06, 0.11), (0.064, 0.122), (0.052, 0.138), (0.04, 0.141),
            (0.042, 0.152), (0.026, 0.168), (0.0, 0.176)]
    fr = lathe(prof, seg, swn(), flat_uv=white, rmod=lambda phi, r, y: 1 + 0.045 * np.cos(4 * phi + y * 60), crease=50)
    f1, f2 = rgb(frost[0]), rgb(frost[1])
    fr.tint(lambda p, c: c * (f2 + (f1 - f2) * np.clip((p[:, 1] - 0.075) / 0.09, 0, 1)[:, None]))
    cherry = sphere(0.02, 0.02, 0.02, 6, 4, swn(), flat_uv=sw("cherry", "#e0182e", GLOSSY)).translate(0, 0.175, 0)
    m = merge([wrap, fr, cherry])
    if squash != 1.0:
        m.scale(1.0 + (1 - squash) * 0.25, squash, 1.0 + (1 - squash) * 0.25)
    return m


def gummy3d(col_uv, s=1.5):
    parts = [sphere(0.03 * s, 0.036 * s, 0.024 * s, 8, 5, swn(), flat_uv=col_uv),
             sphere(0.024 * s, 0.022 * s, 0.022 * s, 8, 5, swn(), flat_uv=col_uv).translate(0, 0.046 * s, 0)]
    for sx in (-1, 1):
        parts.append(sphere(0.009 * s, 0.009 * s, 0.008 * s, 6, 3, swn(), flat_uv=col_uv).translate(sx * 0.018 * s, 0.066 * s, 0))
        parts.append(sphere(0.012 * s, 0.009 * s, 0.01 * s, 6, 3, swn(), flat_uv=col_uv).translate(sx * 0.03 * s, 0.012 * s, 0.008 * s))
        parts.append(sphere(0.012 * s, 0.012 * s, 0.012 * s, 6, 3, swn(), flat_uv=col_uv).translate(sx * 0.017 * s, -0.034 * s, 0.006 * s))
    return merge(parts)


def orient_out(m, inner_fn):
    """Flip the mesh if its faces point towards inner_fn(centroids) instead of away from it."""
    cen = m.P.mean(axis=1)
    n = np.cross(m.P[:, 1] - m.P[:, 0], m.P[:, 2] - m.P[:, 0])
    if float((n * (cen - inner_fn(cen))).sum()) < 0:
        m.flip()
    return m


# =======================================================================================================
# builders
# =======================================================================================================
def _gumball_parts(seg=22, n=12):
    wr = ST["gumball_jar"]
    red = sw("gum_red", "#e02a36", PAINTED_METAL)
    ys = np.sort(np.append(np.linspace(-0.17, 0.135, n - 1), -0.015))
    glass = wr.lathe([(0.18 * math.sqrt(max(0.0, 1 - ((y + 0.015) / 0.19) ** 2)), y) for y in ys], seg, crease=60)
    base = lathe([(0, -0.23), (0.128, -0.23), (0.142, -0.222), (0.142, -0.19), (0.128, -0.176), (0.1, -0.168)], seg, swn(),
                 flat_uv=red, crease=50)
    lid = lathe([(0.1, 0.132), (0.124, 0.138), (0.127, 0.15), (0.127, 0.186), (0.116, 0.198), (0.05, 0.204), (0.042, 0.212),
                 (0.042, 0.224), (0.034, 0.23), (0, 0.23)], seg, swn(), flat_uv=red, crease=50)
    return glass, base, lid


@g.product("gumball_jar")
def gumball_jar():
    intact = fit(lambda sg: merge(_gumball_parts(sg)), 1900, (24, 20, 16))
    glass, base, lid = _gumball_parts(16, 8)
    shards = ml.shell_pieces(glass, [(0.5, -0.08), (2.1, 0.04), (3.3, -0.1), (4.5, 0.05), (5.6, -0.06)], 0.008)
    deb = [piece("Lid", lid)] + [piece(f"Shard{i + 1}", sh) for i, sh in enumerate(shards)]
    rng = np.random.default_rng(3)
    for i, (x, y, z) in enumerate(((0.04, -0.09, 0.03), (-0.05, -0.02, -0.03))):
        balls = []
        for k, o in enumerate(((0, 0, 0), (0.068, 0.01, 0.01), (0.03, 0.058, 0.03), (0.03, 0.0, -0.062))):
            col = GUM[(i * 3 + k) % len(GUM)]
            balls.append(sphere(0.034, 0.034, 0.034, 8, 5, swn(), flat_uv=sw("gum_" + col, col, GLOSSY)).translate(*o))
        deb.append(piece(f"Gumballs{i + 1}", merge(balls).translate(x, y, z).rotate("y", float(rng.uniform(0, 90)))))
    return {"intact": intact, "debris": deb}


def _loose_lollipop(bs, r=0.062):
    cx, cy, rp = bs.swirl
    s = bs.s
    disc = lathe([(0, -0.011), (r * 0.9, -0.011), (r, -0.004), (r, 0.004), (r * 0.9, 0.011), (0, 0.011)], 12, bs.name,
                 planar=(cx / s.w, cy / s.h, rp / r / s.w, rp / r / s.h), crease=50).rotate("x", 90)
    stick = lathe([(0, -0.16), (0.006, -0.16), (0.006, -0.03), (0, -0.03)], 5, swn(), flat_uv=sw("stick", "#fff6e8", PAPER))
    return merge([disc, stick])


@g.product("lollipop_box")
def lollipop_box():
    bs = ST["lollipop_box"]
    w, h, d = bs.size
    intact = bs.box()
    dm = g._damaged_box(bs, 14, dents=[((w * 0.3, h * 0.25, d * 0.5), 0.24, 0.06, (-0.3, -0.2, -1)),
                                       ((-w * 0.45, -h * 0.2, d * 0.5), 0.2, 0.05, (0.4, 0, -1)),
                                       ((w * 0.5, h * 0.5, 0), 0.2, 0.05, (-1, -1, 0))])
    deb = [piece("Flap", g.flap_mesh(w * 0.9, d * 0.5, bs.rect(bs.T), bs.name).rotate("x", -70).translate(0, h * 0.45, 0.02))]
    for i, (x, y, z, rz) in enumerate(((0.1, 0.12, 0.04, 20), (-0.1, 0.1, 0.06, -30), (0.0, -0.02, -0.03, 75), (-0.06, -0.12, 0.02, -110))):
        deb.append(piece(f"Lollipop{i + 1}", _loose_lollipop(bs).rotate("z", rz).rotate("y", 25 * i).translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


def _choco_slab(w, d, nx, nz, base_h=0.04, pip_h=0.035):
    uv = sw("choc", "#6e3c1f", CHOC)
    parts = [rbox((w, base_h, d), 0.006, swn(), bev=1, flat_uv=uv).translate(0, base_h / 2, 0)]
    cw, cd = w / nx, d / nz
    for i in range(nx):
        for j in range(nz):
            parts.append(frustum(cw - 0.012, cd - 0.012, pip_h, 0.012, uv)
                         .translate(-w / 2 + cw * (i + 0.5), base_h - 0.001, -d / 2 + cd * (j + 0.5)))
    return merge(parts)


def _choco_bar(grid=(1, 1, 1), bev=2):
    s = ST["choco_stack"]
    w, _, d = dims("choco_stack")
    faces = {"+y": s.r(*g._xywh(s.T)), "-y": s.r(*g._xywh(s.T)), "+z": s.r(*g._xywh(s.F)), "-z": s.r(*g._xywh(s.F)),
             "+x": s.r(*g._xywh(s.S)), "-x": s.r(*g._xywh(s.S))}
    return rbox((w, 0.07, d), 0.014, s.name, faces, bev=bev, grid=grid)


@g.product("choco_stack")
def choco_stack():
    w, h, d = dims("choco_stack")

    def build(grid=(1, 1, 1)):
        return merge([_choco_bar(grid).translate(0, -0.075, 0),
                      _choco_bar(grid).scale(0.975, 1, 0.97).translate(0, -0.005, 0),
                      _choco_slab(w - 0.03, d - 0.03, 5, 3).translate(0, 0.035, 0)])
    intact = build()
    dm = build((5, 1, 3))
    dent(dm, (w * 0.3, h * 0.5, d * 0.3), 0.26, 0.05, (-0.2, -1, -0.2))
    dent(dm, (-w * 0.5, 0.0, d * 0.5), 0.2, 0.05, (1, -0.2, -1))
    crumple(dm, 23, 0.01, 10.0, 0.2)
    ml.clamp_to(dm, np.array([w, h, d]) / 2)
    dm.set_crease(60)
    s = ST["choco_stack"]
    deb = []
    for i, (x, y, z, ry) in enumerate(((0.12, 0.06, 0.05, 20), (-0.12, 0.06, -0.04, -35), (0.02, 0.07, -0.08, 70), (-0.04, 0.05, 0.09, 10))):
        deb.append(piece(f"Chocolate{i + 1}", _choco_slab(0.2, 0.1, 2, 1).rotate("y", ry).rotate("x", 15 * (i - 1)).translate(x, y, z)))
    deb.append(piece("Wrapper", g.flap_mesh(w * 0.7, d * 0.8, s.r(*g._xywh(s.T)), s.name, 0.03).rotate("x", -80).translate(0, -0.03, 0.05)))
    deb.append(piece("Foil", g.flap_mesh(d * 0.8, 0.07, s.r(*g._xywh(s.S)), s.name, 0.02).rotate("y", 90).translate(w * 0.4, -0.06, 0)))
    return {"intact": intact, "damaged": dm, "debris": deb}


def _gummy_parts(seg=24, fine=False):
    wr = ST["gummy_tub"]
    side = [(0, -0.17), (0.138, -0.17), (0.152, -0.158), (0.168, 0.1)]
    if fine:
        side = g.subdivide(side, 0.03)
    body = wr.lathe(side, seg, crease=50)
    green = sw("tub_lid", "#3fb83a", PLASTIC)
    ribs = seg // 2
    prof = [(0.168, 0.1), (0.176, 0.104), (0.176, 0.158), (0.166, 0.17), (0.0, 0.17)]
    if fine:
        prof = g.subdivide(prof, 0.04)
    lid = lathe(prof, seg, swn(), flat_uv=green, crease=40,
                rmod=lambda phi, r, y: 1 + (0.02 * np.cos(ribs * phi) if 0.1 < y < 0.165 and r > 0.17 else 0.0))
    lid.tint(lambda p, c: c * np.where(p[:, 1] > 0.168, 1.12, 1.0)[:, None])
    return body, lid


@g.product("gummy_tub")
def gummy_tub():
    intact = merge(_gummy_parts(fine=True))
    dm = merge(_gummy_parts(fine=True))
    dent(dm, (0.14, 0.0, 0.11), 0.19, 0.05)
    dent(dm, (-0.13, -0.05, -0.12), 0.15, 0.035)
    crumple(dm, 61, 0.005, 12.0, 0.12)
    _, lid = _gummy_parts(14)
    deb = [piece("Lid", lid.rotate("x", 25).translate(0, 0.02, 0.02))]
    for i, (x, y, z) in enumerate(((0.06, 0.02, 0.05), (-0.07, -0.02, 0.03), (0.0, -0.08, -0.06), (0.05, -0.1, 0.0), (-0.04, 0.05, -0.05))):
        col = BEARS[i % len(BEARS)]
        deb.append(piece(f"Bear{i + 1}", gummy3d(sw("bear_" + col, col, PLASTIC)).rotate("z", 40 * i - 60).rotate("y", 70 * i).translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


CANE_R, CANE_Z = 0.086, 0.09


def _cane_stick(x0, x1, seg=18, spans=6, turn=0.0):
    """Striped stick along X from x0 to x1 (the stripes continue across cut pieces)."""
    s = ST["candy_cane"]
    L = 1.2
    ys = np.linspace(x0, x1, spans + 1)
    prof = [(0.0, x0), (CANE_R * 0.8, x0)] + [(CANE_R, y) for y in np.clip(ys, x0 + 0.014, x1 - 0.014)] + [(CANE_R * 0.8, x1), (0.0, x1)]
    vs = [(y + L / 2) / L for _, y in prof]
    m = lathe(prof, seg, s.name, u0=turn, u1=turn + 1.0, vs=vs, crease=50)
    m.UV[:, :, 0] = m.UV[:, :, 0] - np.floor(m.UV[:, :, 0].min(axis=1) + 1e-6)[:, None]
    return m.rotate("z", -90)


def _cane_band(xc, wd=0.07, K=22):
    uv = sw("ribbon", "#19b5a5", CLOTH)

    def ring(x, R):
        pts = []
        for i in range(K // 2):
            a = -math.pi / 2 + math.pi * i / (K // 2 - 1)
            pts.append((x, R * math.sin(a), CANE_Z + R * math.cos(a)))
        for i in range(K // 2):
            a = math.pi / 2 + math.pi * i / (K // 2 - 1)
            pts.append((x, R * math.sin(a), -CANE_Z + R * math.cos(a)))
        return np.array(pts)
    R0, R1 = CANE_R - 0.004, 0.09
    rings = [ring(xc - wd / 2, R0), ring(xc - wd / 2, R1), ring(xc + wd / 2, R1), ring(xc + wd / 2, R0)]
    m = loft(rings, np.linspace(0, 1, K + 1), np.zeros(4), swn(), closed=True, flat_uv=uv, crease=50)
    orient_out(m, lambda c: np.stack([np.full(len(c), xc), np.zeros(len(c)), np.clip(c[:, 2], -CANE_Z, CANE_Z)], axis=1))
    return tri_tint(m, lambda c: np.where((np.abs(c[:, 0] - xc) > wd / 2 - 1e-4)[:, None], 0.75, 1.0) * np.ones((len(c), 3)))


@g.product("candy_cane_beam")
def candy_cane_beam():
    L = 1.2
    parts = [_cane_stick(-L / 2, L / 2, turn=0.0).translate(0, 0, CANE_Z),
             _cane_stick(-L / 2, L / 2, turn=0.37).translate(0, 0, -CANE_Z),
             _cane_band(-0.36), _cane_band(0.36)]
    intact = merge(parts)
    deb = []
    cuts = [(-0.6, -0.22), (-0.22, 0.2), (0.2, 0.6)]
    for j, (z, turn) in enumerate(((CANE_Z, 0.0), (-CANE_Z, 0.37))):
        for i, (a, b) in enumerate(cuts if j == 0 else [(-0.6, -0.1), (-0.1, 0.3), (0.3, 0.6)]):
            deb.append(piece(f"Stick{j * 3 + i + 1}", _cane_stick(a, b, 12, 3, turn).translate(0, 0, z)))
    return {"intact": intact, "debris": deb}


CUP_POS = [(x, z) for z in (0.09, -0.09) for x in (-0.172, 0.0, 0.172)]


def _tray():
    uv = sw("tray", "#fff0d8", CARD)
    m = rbox((0.52, 0.045, 0.36), 0.012, swn(), bev=1, flat_uv=uv).translate(0, -0.12 + 0.0225, 0)
    return tri_tint(m, lambda c: np.where((c[:, 1] > -0.0765)[:, None], rgb("#ff9cc4"), np.ones(3)))


@g.product("cupcake_tray")
def cupcake_tray():
    def build(seg, squash=None):
        parts = [_tray()]
        for i, (x, z) in enumerate(CUP_POS):
            sq = 1.0 if squash is None else squash[i]
            parts.append(cupcake(i, seg, sq).translate(x, -0.075, z))
        return merge(parts)
    intact = fit(lambda sg: build(sg), 1950, (12, 10, 8))
    dm = build(10, [0.62, 0.97, 0.55, 0.8, 0.5, 0.7])
    half = np.array(dims("cupcake_tray")) / 2
    nz = ml.Noise(9, 14.0, 3)
    dm.deform(lambda p: p + np.where((p[:, 1] > -0.07)[:, None], 0.012 * np.stack([nz(p), 0 * p[:, 0], nz(p + 3.1)], axis=1), 0))
    dm.tint(lambda p, c: c * (1 - 0.14 * np.clip((p[:, 1] + 0.07) / 0.1, 0, 1) * (np.abs(nz(p * 0.5)) > 0.25))[:, None])
    ml.clamp_to(dm, half)
    deb = [piece("Tray", _tray())]
    for i, (x, z) in enumerate(CUP_POS[:5]):
        deb.append(piece(f"Cupcake{i + 1}", cupcake(i, 10).rotate("x", 20 * (i % 3) - 15).translate(x, -0.06, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


@g.product("macaron_stack")
def macaron_stack():
    cream = sw("mac_cream", "#fff3dc", SOFT)

    def build(seg):
        return merge([macaron(sw("mac_" + c, c, (0.0, 0.62, 0.0)), cream, seg).translate(0, -0.2 + 0.1 * i, 0)
                      for i, c in enumerate(MACARON)])
    intact = fit(build, 1950, (16, 12))
    deb = []
    for i, c in enumerate(MACARON):
        deb.append(piece(f"Macaron{i + 1}", macaron(sw("mac_" + c, c, (0.0, 0.62, 0.0)), cream, 12).rotate("y", 40 * i).translate(0, -0.2 + 0.1 * i, 0)))
    return {"intact": intact, "debris": deb}


@g.product("toffee_tin")
def toffee_tin():
    bs = ST["toffee_tin"]
    w, h, d = bs.size
    intact = bs.box(0.034, bev=3, grid=(2, 1, 2))
    dm = g._damaged_box(bs, 31, r=0.034, amount=0.004, grid=(6, 4, 5),
                        dents=[((w * 0.32, h * 0.2, d * 0.5), 0.2, 0.05, (-0.3, -0.2, -1)),
                               ((-w * 0.5, h * 0.5, d * 0.1), 0.2, 0.05, (1, -1, 0)),
                               ((w * 0.1, h * 0.5, -d * 0.3), 0.16, 0.03, (0, -1, 0))])
    deb = []
    cols = [("#ff9a2e", "#ffd86a"), ("#e8323c", "#ffb0a0"), ("#ffd02e", "#fff2a8"), ("#ff9a2e", "#ffd86a"), ("#e8323c", "#ffb0a0")]
    for i, (x, y, z) in enumerate(((0.1, 0.05, 0.06), (-0.1, 0.02, 0.05), (0.0, -0.03, -0.06), (0.12, -0.05, -0.04), (-0.08, 0.06, -0.05))):
        c = cols[i]
        tf = wrapped_candy(0.3, sw("tof_" + c[0], c[0], GLOSSY), sw("tof_" + c[1], c[1], FOIL), 8)
        deb.append(piece(f"Toffee{i + 1}", tf.rotate("y", 50 * i + 10).rotate("z", 20 * (i - 2)).translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


def _marshmallow(grid=(3, 3, 3)):
    size = tuple(dims("marshmallow_block"))
    m = rbox(size, 0.075, swn(), bev=3, grid=grid, flat_uv=sw("white_soft", "#ffffff", SOFT))
    pink, white = rgb("#ff8fbf"), rgb("#fff8f2")
    return tri_tint(m, lambda c: np.where((np.abs(c[:, 1]) < 0.025)[:, None], white, pink))


@g.product("marshmallow_block")
def marshmallow_block():
    intact = _marshmallow()
    dm = _marshmallow((5, 3, 5))
    w, h, d = dims("marshmallow_block")
    dent(dm, (0.02, h / 2, 0.03), 0.24, 0.065, (0, -1, 0), darken=0.1)
    dent(dm, (w / 2, 0.0, d * 0.3), 0.2, 0.05, (-1, 0, -0.3), darken=0.12)
    dent(dm, (-w * 0.3, -0.02, d / 2), 0.18, 0.04, (0.2, 0, -1), darken=0.1)
    ml.clamp_to(dm, np.array([w, h, d]) / 2)
    return {"intact": intact, "damaged": dm}


@g.product("iron_weight")
def iron_weight():
    w, h, d = dims("iron_weight")
    bh = 0.28                                               # body height; the handle arch fills the rest
    iron = sw("iron", "#4f6286", IRON)
    body = rbox((w, bh, d), 0.036, swn(), bev=3, grid=(2, 2, 2), flat_uv=iron).translate(0, -h / 2 + bh / 2, 0)

    def taper(p):
        k = 1 - 0.15 * np.clip((p[:, 1] + h / 2 - 0.04) / (bh - 0.04), 0, 1)
        return p * np.stack([k, np.ones_like(k), k], axis=1)
    body.deform(taper)
    body.tint(lambda p, c: c * (0.86 + 0.3 * np.clip((p[:, 1] + h / 2) / bh, 0, 1) ** 2)[:, None])
    top = -h / 2 + bh
    R, r = 0.086, 0.026
    ring = torus(R, r, 0, 16, 7, swn(), flat_uv=iron).rotate("x", 90).translate(0, h / 2 - R - r, 0)
    ring = ring.select(ring.P[:, :, 1].mean(axis=1) > top - 0.03)
    ring.tint(lambda p, c: c * 1.12)
    gold = sw("star_gold", "#ffcf3a", GOLD)
    ymid = -h / 2 + bh * 0.5
    zf = d / 2 * (1 - 0.15 * (bh * 0.5 - 0.04) / (bh - 0.04))       # front face at mid height
    tilt = math.degrees(math.atan(0.15 * d / 2 / (bh - 0.04)))
    star = ml.extrude_poly(star_pts(0, 0, 0.066, 0.03, 5, 180)[::-1], 0.008, swn(), flat_uv=gold)
    orient_out(star, lambda c: np.zeros_like(c) + np.array([0, 0, 0.0]) + c * np.array([0.6, 0.6, 0.0]))
    star_f = star.copy().rotate("x", -tilt).translate(0, ymid, zf + 0.005)
    star_b = star.copy().rotate("x", tilt).translate(0, ymid, -zf - 0.005)
    return {"intact": merge([body, ring, star_f, star_b])}


@g.product("jelly_block")
def jelly_block():
    s = ST["jelly_block"]
    w, h, d = dims("jelly_block")
    full = (0.02, 0.02, 0.98, 0.98)
    m = rbox((w, h, d), 0.07, s.name, {k: full for k in ("+x", "-x", "+y", "-y", "+z", "-z")}, bev=3, grid=(3, 3, 3))

    def mould(p):
        t = np.clip((p[:, 1] + h / 2 - 0.075) / (h - 0.075), 0, 1)
        k = 1 - 0.1 * t
        return p * np.stack([k, np.ones_like(k), k], axis=1)
    m.deform(mould)
    m.tint(lambda p, c: c * (0.9 + 0.2 * np.clip((p[:, 1] + h / 2) / h, 0, 1))[:, None])
    return {"intact": m}


@g.product("golden_candy")
def golden_candy():
    gold = sw("gold", "#ffcf3a", GOLD)
    m = wrapped_candy(1.0, gold, sw("gold_foil", "#ffe27a", GOLD), 20, fine=True)
    tri_tint(m, lambda c: np.where(((np.abs(c[:, 0]) > 0.045) & (np.abs(c[:, 0]) < 0.075))[:, None], rgb("#fff3b8"), np.ones(3)))
    star = ml.extrude_poly(star_pts(0, 0, 0.05, 0.023, 5, 180)[::-1], 0.008, swn(), flat_uv=sw("gold_star", "#fff6d0", GOLD))
    orient_out(star, lambda c: c * np.array([0.6, 0.6, 0.0]))
    return {"intact": merge([m, star.copy().translate(0, 0, 0.115), star.copy().rotate("y", 180).translate(0, 0, -0.115)])}
