"""Rooftop Fair products (levels 81-100): fair snacks, prizes and three mechanic products.

Imported at the end of gen_products.py, after candy.py. Same rule as candy: nothing here may move anything older.
  * texture sheets are added with ATLAS.late = 2 -> a third packing pass that continues in the space the first two
    passes left free (old uv rects stay byte-identical);
  * own swatch sheet (SW3), own local random generators (never g.RNG, never the old swatch sheets).
All art is original and procedural: no text, no letters, no numbers, no logos.
"""
from __future__ import annotations
import math
import sys
import numpy as np

import meshlib as ml
from meshlib import Mesh, lathe, loft, rbox, merge, torus, sphere, dent, crumple, quad_grid
import paint
from paint import (Sheet, Swatches, lighten, darken, xf, star_pts, smooth_closed, CARD, PRINT, GLOSSY, PAPER,
                   PAINTED_METAL, METAL, GLASS, PLASTIC, CLOTH, WOOD)
import art
import candy
from candy import tri_tint, rgb, orient_out

g = sys.modules.get("gen_products") or sys.modules["__main__"]
ATLAS, PRODUCTS, dims, piece, fit = g.ATLAS, g.PRODUCTS, g.dims, g.piece, g.fit

ST = {}
SW3 = None
SOFT = (0.0, 0.92, 0.0)
GOLD2 = (0.3, 0.26, 0.3)
CANDY_GLAZE = (0.35, 0.16, 0.0)
CAN_STYLES = {"tin_can_red": ("#e8323c", "#b81e2c", "#fff1d0", "#ffcf3a"),
              "tin_can_teal": ("#12b5b0", "#0b8a8c", "#fff1d0", "#ff7a3a")}


def lin(c):
    """sRGB hex -> linear rgb: vertex colours multiply the albedo in linear space."""
    return rgb(c) ** 2.2


def sw(key, col=None, pbr=CARD):
    return SW3.get(key, col, pbr)


def swn():
    return SW3.sheet.name


def fit_box(m, size, tol=0.09):
    """Centre the mesh and stretch it (a few %) so its AABB is exactly the collider box."""
    lo, hi = m.bounds()
    m.translate(*(-(lo + hi) / 2))
    k = np.asarray(size, dtype=float) / (hi - lo)
    assert np.abs(k - 1).max() < tol, f"mesh is far from its collider: {hi - lo} vs {size}"
    if np.abs(k - 1).max() > 1e-4:
        m.scale(*k)
    return m


def clamp_cyl(m, R, hh):
    """Keep a (damaged) mesh inside a cylinder collider."""
    def fn(p):
        r = np.hypot(p[:, 0], p[:, 2])
        k = np.minimum(1.0, R / np.maximum(r, 1e-9))
        return np.stack([p[:, 0] * k, np.clip(p[:, 1], -hh, hh), p[:, 2] * k], axis=1)
    return m.deform(fn)


def cap(ring, uv, up=True):
    """Triangle fan closing a ring."""
    ring = np.asarray(ring, dtype=float)
    c = ring.mean(axis=0)
    P = [(c, ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]
    P = np.array(P, dtype=float)
    m = Mesh.from_tris(P, np.broadcast_to(np.asarray(uv, dtype=float), (len(P), 3, 2)).copy(), swn(), crease=30.0)
    n = np.cross(m.P[:, 1] - m.P[:, 0], m.P[:, 2] - m.P[:, 0]).sum(axis=0)
    if (n[1] > 0) != up:
        m.flip()
    return m


def sq_ring(a, y, rc, n_side, n_corner=2):
    """Rounded square ring (half-width a, corner radius rc), same winding as meshlib.ring_circle."""
    pts = []
    c = a - rc
    # sides in the order -Z, -X, +Z, +X ; each: its straight part, then the corner arc to the next side
    for k in range(4):
        ang = math.pi / 2 * k
        ca, sa = math.cos(ang), math.sin(ang)

        def rot(x, z):
            return (x * ca + z * sa, y, -x * sa + z * ca)
        for i in range(n_side + 1):
            t = c - 2 * c * i / n_side                       # along the -Z side from +x to -x
            pts.append(rot(t, -a))
        for i in range(1, n_corner):
            b = math.pi / 2 * i / n_corner
            pts.append(rot(-c - rc * math.sin(b), -c - rc * math.cos(b)))
    return np.array(pts, dtype=float)


def lumpy(r, seed, sy=0.85, seg=6, rows=4, uv=None, amp=0.22, freq=2.6):
    m = sphere(r, r * sy, r, seg, rows, swn(), flat_uv=uv)
    nz = ml.Noise(seed, freq / r, 3)
    return m.deform(lambda p: p * (1 + amp * nz(p))[:, None])


# =======================================================================================================
# 2D art
# =======================================================================================================
def pretzel(s, cx, cy, r, rot=0.0, col="#c8752a", pbr=None, salt=True):
    """Classic pretzel knot, about 2r wide."""
    outer = smooth_closed([(0, -0.34), (0.42, -0.8), (0.9, -0.38), (0.72, 0.3), (0.26, 0.74), (-0.26, 0.74), (-0.72, 0.3),
                           (-0.9, -0.38), (-0.42, -0.8)], 8)
    arms = [[(0.0, -0.34), (-0.02, -0.1), (0.2, 0.2), (0.46, 0.6)], [(0.0, -0.34), (0.02, -0.1), (-0.2, 0.2), (-0.46, 0.6)]]
    dk, lt = darken(col, 0.38), lighten(col, 0.3)
    for (wd, c, off) in ((0.3, dk, 0.0), (0.2, col, 0.0), (0.06, lt, -0.045)):
        s.line(xf([(x + off, y + off) for x, y in outer], cx, cy, r, rot), wd * r, c, pbr, closed=True)
        for arm in arms:
            s.line(xf([(x + off, y + off) for x, y in arm], cx, cy, r, rot), wd * r, c, pbr)
    if salt:
        rng = np.random.default_rng(int(r * 13 + cx))
        pts = outer[::3] + arms[0][1:] + arms[1][1:]
        for (x, y) in pts:
            px, py = xf([(x + rng.uniform(-0.04, 0.04), y + rng.uniform(-0.04, 0.04))], cx, cy, r, rot)[0]
            s.rrect(px - r * 0.035, py - r * 0.035, px + r * 0.035, py + r * 0.035, r * 0.012, "#fffdf4")


def lemon_slice(s, cx, cy, r, rot=0.0, half=False):
    art.orange_slice(s, cx, cy, r, rind="#f4c61a", pulp="#ffe14a", seg="#fff08a", pith="#fffbe0", rot=rot, half=half)


def star(s, cx, cy, r, col, pbr=None, rot=180.0, a=1.0):
    s.poly(star_pts(cx, cy, r, r * 0.45, 5, rot), col, pbr, a)


def dots(s, r, n, col, seed, rad=(2.0, 3.6), a=0.75):
    x0, y0, w, h = r
    rng = np.random.default_rng(seed)
    for _ in range(n):
        s.ell(x0 + rng.uniform(5, w - 5), y0 + rng.uniform(5, h - 5), rng.uniform(*rad), col=col, a=a)


# =======================================================================================================
# painters
# =======================================================================================================
def _paint_pretzel():
    bs = g.BoxSheet("pretzel_box", dims("pretzel_box"), "#22386e", PRINT, dens=368.0)
    ST["pretzel_box"] = bs
    s = bs.s
    nv_l, nv_d, cream, gold = "#2f4c96", "#1a2a58", "#fff3d6", "#ffc93a"
    for r in (bs.F, bs.S, bs.T, bs.X):
        x0, y0, w, h = r
        s.grad_v(x0, y0, x0 + w, y0 + h, nv_l, nv_d)

    def band(r, cell):
        x0, y0, w, h = r
        art.gingham(s, x0, y0 + h * 0.8, x0 + w, y0 + h, "#e8323c", cell, pbr=PAPER)
        s.rect_(x0, y0 + h * 0.8 - 3, x0 + w, y0 + h * 0.8, gold)
    # front: one big pretzel on a cream oval
    x0, y0, w, h = bs.F
    band(bs.F, w / 12)
    cx, cy = x0 + w / 2, y0 + h * 0.41
    s.ell(cx + 2, cy + 3, w * 0.4, h * 0.36, "#00000040")
    s.ell(cx, cy, w * 0.4, h * 0.36, gold)
    s.ell(cx, cy, w * 0.4 - 4, h * 0.36 - 4, cream, PAPER)
    pretzel(s, cx, cy + h * 0.01, h * 0.27)
    for (ox, oy, rr) in ((0.07, 0.1, 5), (0.93, 0.12, 4), (0.08, 0.7, 4), (0.93, 0.68, 5)):
        art.sparkle(s, x0 + ox * w, y0 + oy * h, rr, "#ffe9a0", 0.95)
    g._edge_shade(s, bs.F, 0.12)
    # side: a smaller pretzel
    x0, y0, w, h = bs.S
    band(bs.S, bs.F[2] / 12)
    s.ell(x0 + w / 2, y0 + h * 0.4, w * 0.36, w * 0.36, cream, PAPER)
    pretzel(s, x0 + w / 2, y0 + h * 0.4, w * 0.25)
    g._edge_shade(s, bs.S, 0.14)
    # top: gold frame + flap seam
    x0, y0, w, h = bs.T
    s.rrect(x0 + 8, y0 + 8, x0 + w - 8, y0 + h - 8, 10, gold)
    s.rrect(x0 + 11, y0 + 11, x0 + w - 11, y0 + h - 11, 8, nv_l)
    s.rect_(x0, y0 + h * 0.5 - 1, x0 + w, y0 + h * 0.5 + 1, darken(nv_d, 0.3))
    pretzel(s, x0 + w * 0.5, y0 + h * 0.5, h * 0.26, rot=90, salt=False)
    g._edge_shade(s, bs.T, 0.14)


def _paint_plush():
    bs = g.BoxSheet("plush_box", dims("plush_box"), "#ff5fa2", PRINT, dens=304.0)
    ST["plush_box"] = bs
    s = bs.s
    pk_l, pk_d, cream, teal = "#ff7ab4", "#ee3f8a", "#fff6e0", "#18b5a8"
    for r in (bs.F, bs.S, bs.T, bs.X):
        x0, y0, w, h = r
        s.grad_v(x0, y0, x0 + w, y0 + h, pk_l, pk_d)
    dots(s, bs.F, 26, "#ffd0e6", 3)
    dots(s, bs.S, 22, "#ffd0e6", 5)

    def bear(cx, cy, hh):
        candy.gummy(s, cx, cy, hh, "#b8773e", 0, CLOTH)
        u = hh / 2.2
        for sx in (-1, 1):
            s.ell(cx + sx * 0.2 * u, cy - 0.66 * u, 0.065 * u, col="#2a1a12")
        s.ell(cx, cy - 0.47 * u, 0.09 * u, 0.065 * u, "#2a1a12")
        for sx in (-1, 1):                                         # bow tie
            s.poly(xf([(0, 0), (sx * 0.36, -0.2), (sx * 0.36, 0.2)], cx, cy - 0.12 * u, u), "#2f8fe8")
        s.ell(cx, cy - 0.12 * u, 0.09 * u, col="#1f6fc8")
    # front: window with the plush bear
    x0, y0, w, h = bs.F
    s.rrect(x0 + w * 0.13, y0 + h * 0.13, x0 + w * 0.87, y0 + h * 0.87, 16, "#fff1a8")
    s.rrect(x0 + w * 0.16, y0 + h * 0.16, x0 + w * 0.84, y0 + h * 0.84, 12, "#c2327a")
    s.rrect(x0 + w * 0.17, y0 + h * 0.185, x0 + w * 0.84, y0 + h * 0.84, 11, cream, PAPER)
    bear(x0 + w * 0.5, y0 + h * 0.53, h * 0.56)
    s.soft(lambda m: m.poly([(x0 + w * 0.2, y0 + h * 0.5), (x0 + w * 0.42, y0 + h * 0.2), (x0 + w * 0.52, y0 + h * 0.2),
                             (x0 + w * 0.2, y0 + h * 0.66)]), 2, "#ffffff", 0.3)
    for (ox, oy, rr) in ((0.08, 0.08, 6), (0.92, 0.1, 5), (0.08, 0.92, 5), (0.92, 0.9, 6)):
        star(s, x0 + ox * w, y0 + oy * h, rr, "#fff1a8")
    g._edge_shade(s, bs.F, 0.1)
    # side: a big cream star, ribbon
    x0, y0, w, h = bs.S
    s.rect_(x0 + w * 0.42, y0, x0 + w * 0.58, y0 + h, teal, PAPER)
    s.rect_(x0 + w * 0.42, y0, x0 + w * 0.445, y0 + h, lighten(teal, 0.3))
    star(s, x0 + w * 0.5, y0 + h * 0.5, w * 0.3, "#00000030")
    star(s, x0 + w * 0.5 - 1, y0 + h * 0.5 - 2, w * 0.3, "#fff1a8", PAPER)
    g._edge_shade(s, bs.S, 0.12)
    # top: ribbon cross and a flat bow
    x0, y0, w, h = bs.T
    s.rect_(x0 + w * 0.43, y0, x0 + w * 0.57, y0 + h, teal, PAPER)
    s.rect_(x0, y0 + h * 0.42, x0 + w, y0 + h * 0.58, teal, PAPER)
    cx, cy = x0 + w / 2, y0 + h / 2
    for sx in (-1, 1):
        s.ell(cx + sx * w * 0.14, cy - h * 0.02, w * 0.13, h * 0.1, darken(teal, 0.2), rot=sx * -20)
        s.ell(cx + sx * w * 0.14, cy - h * 0.03, w * 0.11, h * 0.08, lighten(teal, 0.2), PAPER, rot=sx * -20)
    s.ell(cx, cy, w * 0.06, col=teal)
    g._edge_shade(s, bs.T, 0.12)


def _paint_can(pid):
    c1, c2, cream, acc = CAN_STYLES[pid]
    wr = g.Wrap(pid, 0.124, 0.13, -0.13, base=c1, pbr=PAINTED_METAL, w=192)
    ST[pid] = wr
    s, W, H = wr.s, wr.W, wr.WH
    s.grad_v(0, 0, W, H, c1, c2)
    for (ya, yb) in ((0, H * 0.16), (H * 0.84, H)):
        s.rect_(0, ya, W, yb, cream)
        n = 8
        for k in range(n):
            star(s, W * (k + 0.5) / n, (ya + yb) / 2, H * 0.05, acc)
    for y in (H * 0.16, H * 0.84):
        s.rect_(0, y - 1.5, W, y + 1.5, darken(c2, 0.3))
    cx, cy, r = W / 2, H / 2, H * 0.27
    s.ell(cx + 1.5, cy + 2, r + 5, col="#00000038")
    s.ell(cx, cy, r + 5, col=acc)
    s.ell(cx, cy, r, col=cream)
    s.ring(cx, cy, r * 0.74, r * 0.09, c1)
    star(s, cx, cy, r * 0.56, c1)
    g.glass_streaks(s, W, 3, H - 3, "#ffffff", 0.3, xs=(0.12, 0.9), widths=(0.05, 0.022))


def _paint_cup():
    wr = g.Wrap("soda_cup", 0.11, 0.10, -0.26, base="#14b0a6", pbr=PRINT, w=192)
    ST["soda_cup"] = wr
    s, W, H = wr.s, wr.W, wr.WH
    s.grad_v(0, 0, W, H, "#1cc4b6", "#0c8f8c")
    # cream wave band + bubbles + a citrus slice (front and back)
    pts = [(0, H * 0.62)]
    for i in range(49):
        x = W * i / 48
        pts.append((x, H * 0.5 + H * 0.07 * math.sin(i / 48 * 4 * math.pi)))
    pts += [(W, H * 0.62)]
    for i in range(48, -1, -1):
        x = W * i / 48
        pts.append((x, H * 0.72 + H * 0.05 * math.sin(i / 48 * 4 * math.pi + 1.0)))
    s.poly(pts, "#fff3d6", PAPER)
    rng = np.random.default_rng(12)
    for _ in range(22):
        art.bubble(s, rng.uniform(0, W), rng.uniform(H * 0.06, H * 0.46), rng.uniform(3, 8), "#c8fff4", 0.85)
    art.orange_slice(s, W * 0.5 + 2, H * 0.36 + 3, H * 0.2, rind="#00000030", pulp="#00000030", seg="#00000000", pith="#00000030")
    art.orange_slice(s, W * 0.5, H * 0.36, H * 0.2, rot=12)
    for k in range(6):
        s.ell(W * (k + 0.5) / 6, H * 0.86, H * 0.035, col=("#ff7a3a", "#ffcf3a")[k % 2])
    s.rect_(0, 0, W, H * 0.035, "#fff3d6")
    g.glass_streaks(s, W, 4, H - 4, "#ffffff", 0.22, xs=(0.14,), widths=(0.05,))


def _paint_jug():
    wr = g.Wrap("lemonade_jug", 0.14, 0.10, -0.24, base="#fff2a0", pbr=GLASS, w=288)
    ST["lemonade_jug"] = wr
    s, W, H = wr.s, wr.W, wr.WH
    lvl = H * 0.2
    s.grad_v(0, 0, W, lvl, "#eefaff", "#d8f2fb")
    s.grad_v(0, lvl, W, H, "#ffe85a", "#ffc21e")
    s.rect_(0, lvl - 2, W, lvl + 3, "#fff8c0")
    rng = np.random.default_rng(8)
    for (fx, fy, rr, rot) in ((0.5, 0.58, 0.3, 10), (0.16, 0.42, 0.2, 50), (0.84, 0.74, 0.2, -30), (0.9, 0.36, 0.15, 80),
                              (0.12, 0.8, 0.15, 20)):
        for dx in (-W, 0, W):
            lemon_slice(s, W * fx + dx, H * fy, H * rr, rot)
    for (fx, fy, rot) in ((0.3, 0.3, -30), (0.7, 0.34, 40), (0.3, 0.84, 200)):
        art.leaf(s, W * fx, H * fy, H * 0.16, H * 0.08, rot, "#3fae4a")
    for _ in range(18):
        art.bubble(s, rng.uniform(0, W), rng.uniform(lvl + 6, H - 6), rng.uniform(2, 5), "#fffbe0", 0.8)
    g.glass_streaks(s, W, 6, H - 8, "#ffffff", 0.5, xs=(0.14, 0.9), widths=(0.05, 0.02))
    s.grad_v(0, H - 9, W, H, "#f0b020", "#d89a18", a=0.8)


def _paint_sandbag():
    s = ATLAS.add(Sheet("sandbag", 176, 204, "#c9a26b", CLOTH))
    ST["sandbag"] = s
    s.F, s.T = (0, 0, 176, 80), (0, 80, 176, 124)
    s.grad_v(0, 0, 176, 80, "#d6b07a", "#b98f58")
    s.grad_v(0, 80, 176, 204, "#dab680", "#c9a26b")

    def weave(X, Y, c):
        k = 1 + 0.07 * np.sign(np.sin(X * 1.9) * np.sin(Y * 1.9)) + 0.03 * np.sin(X * 0.31 + Y * 0.17)
        return c * k[..., None]
    s.apply(weave, 0, 0, 176, 204)

    def stitches(x0, y0, x1, y1, n, col="#7a5a34"):
        for i in range(n):
            t0, t1 = (i + 0.15) / n, (i + 0.75) / n
            s.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], 1.6, col)
    # front: cream patch with a red star, seam along the top
    stitches(6, 9, 170, 9, 18)
    s.rrect(57, 21, 123, 71, 5, "#00000030")
    s.rrect(55, 19, 121, 69, 5, "#fff1d0", PAPER)
    stitches(59, 23, 117, 23, 7, "#c8402e")
    stitches(59, 65, 117, 65, 7, "#c8402e")
    star(s, 88, 44, 17, "#e8323c")
    # top: long seam + a teal square patch
    stitches(6, 142, 170, 142, 18)
    s.rrect(118, 156, 158, 192, 4, "#18a79c", CLOTH)
    for (a, b) in (((122, 160), (154, 160)), ((122, 188), (154, 188)), ((122, 160), (122, 188)), ((154, 160), (154, 188))):
        stitches(a[0], a[1], b[0], b[1], 5, "#fff1d0")
    s.plain = s.r(8, 150, 100, 198)


def _paint_plank():
    W, TH, FH = 432, 120, 64
    s = ATLAS.add(Sheet("fair_plank", W, TH + FH, "#7b3fd0", GLOSSY))
    ST["fair_plank"] = s
    s.T, s.F = (0, 0, W, TH), (0, TH, W, FH)
    pu_l, pu_d, gold, cream, red = "#8f52e6", "#6a31bd", "#ffc93a", "#fff3d6", "#e8323c"
    end = 44
    for (y0, hh) in ((0, TH), (TH, FH)):
        s.grad_v(0, y0, W, y0 + hh, pu_l, pu_d)
        k = 0
        x = end + 6
        while x < W - end:                                    # slanted gold bars
            sl = hh * 0.45
            s.poly([(x, y0 + hh), (x + 22, y0 + hh), (x + 22 + sl, y0), (x + sl, y0)], gold if k % 2 == 0 else cream, GLOSSY)
            x += 49
            k += 1
        s.rect_(end, y0, W - end, y0 + 4, pu_d)
        s.rect_(end, y0 + hh - 4, W - end, y0 + hh, pu_d)
        for xa in (0, W - end):                               # red end caps with a cream star
            s.grad_v(xa, y0, xa + end, y0 + hh, "#f0443e", "#c8242e", pbr=GLOSSY)
            star(s, xa + end / 2, y0 + hh / 2, min(end, hh) * 0.3, cream)
        for xa in (end, W - end):
            s.rect_(xa - 2, y0, xa + 2, y0 + hh, gold)
    s.rect_(end, TH * 0.5 - 1, W - end, TH * 0.5 + 1, darken(pu_d, 0.35), a=0.8)     # two boards side by side
    s.soft(lambda m: m.rect_(0, 6, W, 12), 3, "#ffffff", 0.35)
    s.endcap = s.r(3, TH + 3, 9, TH + 9)


def _paint_all():
    global SW3
    ATLAS.late = 2
    try:
        SW3 = Swatches("swatches_fair", 16, 4)
        ATLAS.add(SW3.sheet)
        for fn in (_paint_pretzel, _paint_plush, lambda: [_paint_can(p) for p in CAN_STYLES], _paint_cup, _paint_jug,
                   _paint_sandbag, _paint_plank):
            fn()
    finally:
        ATLAS.late = False


g.PAINTERS.append(_paint_all)


# =======================================================================================================
# mechanic products
# =======================================================================================================
def _can_parts(pid, seg=24, spans=3):
    wr = ST[pid]
    steel = sw("steel", "#d5dbe2", METAL)
    ys = np.linspace(-0.13, 0.13, spans * 2 + 1)
    wall = wr.lathe([(0.124 - (0.004 if i % 2 == 1 and 0 < i < len(ys) - 1 and spans > 3 else 0.0), y) for i, y in enumerate(ys)],
                    seg, crease=60)
    bot = lathe([(0, -0.152), (0.1, -0.152), (0.106, -0.16), (0.122, -0.16), (0.13, -0.152), (0.13, -0.138), (0.124, -0.13)],
                seg, swn(), flat_uv=steel, crease=40)
    top = lathe([(0.124, 0.13), (0.13, 0.138), (0.13, 0.152), (0.122, 0.16), (0.108, 0.16), (0.102, 0.148), (0, 0.148)],
                seg, swn(), flat_uv=steel, crease=40)
    top.tint(lambda p, c: c * np.where((np.hypot(p[:, 0], p[:, 2]) < 0.1)[:, None], 0.9, 1.0))
    return wall, bot, top


def _can_product(pid):
    def build():
        size = dims(pid)
        intact = fit_box(merge(_can_parts(pid, 24, 3)), size)
        dm = merge(_can_parts(pid, 24, 6))
        dent(dm, (0.1, 0.03, 0.09), 0.15, 0.04)
        dent(dm, (-0.12, -0.06, 0.04), 0.13, 0.03)
        dent(dm, (0.02, 0.16, -0.12), 0.12, 0.025, (0, -1, 0.4))
        crumple(dm, 17 + len(pid), 0.004, 14.0, 0.14)
        clamp_cyl(dm, 0.13, 0.16)
        return {"intact": intact, "damaged": dm}
    return build


for _pid in CAN_STYLES:
    PRODUCTS[_pid] = _can_product(_pid)


def _sandbag(grid=(4, 2, 3)):
    s = ST["sandbag"]
    w, h, d = dims("sandbag")
    F, T = s.r(*g._xywh(s.F)), s.r(*g._xywh(s.T))
    m = rbox((w, h, d), 0.085, s.name, {"+z": F, "-z": F, "+y": T, "-y": T, "+x": s.plain, "-x": s.plain}, bev=3, grid=grid)

    def pillow(p):
        t = np.abs(p[:, 0]) / (w / 2)
        ky = 1 - 0.2 * t ** 3
        kz = 1 - 0.1 * t ** 3
        y = (p[:, 1] + h / 2) * ky - h / 2                      # the ends slump, the belly stays on the floor
        return np.stack([p[:, 0], y, p[:, 2] * kz], axis=1)
    m.deform(pillow)
    m.tint(lambda p, c: c * (0.84 + 0.2 * np.clip((p[:, 1] + h / 2) / h, 0, 1))[:, None])
    return m


@g.product("sandbag")
def sandbag():
    w, h, d = dims("sandbag")
    m = _sandbag()
    # tied ears on the two top corners of one end
    ear_uv = sw("burlap", "#c9a26b", CLOTH)
    tie = sw("rope", "#8a6a3e", CLOTH)
    parts = [m]
    for sz in (-1, 1):
        ear = lathe([(0.012, 0.0), (0.03, 0.03), (0.024, 0.06), (0.0, 0.064)], 6, swn(), flat_uv=ear_uv, crease=50)
        knot = torus(0.014, 0.006, 0.004, 6, 4, swn(), flat_uv=tie)
        parts.append(merge([ear, knot]).rotate("z", -58).translate(w / 2 - 0.075, h / 2 - 0.085, sz * (d / 2 - 0.07)))
    m = merge(parts)
    ml.clamp_to(m, np.array([w, h, d]) / 2)
    return {"intact": m}


def _plank(length, x_mid, thick=None, bev=2, grid=None):
    """Piece of the fair plank covering [x_mid - length/2, x_mid + length/2] of the full board (uvs follow)."""
    s = ST["fair_plank"]
    L, h, d = dims("fair_plank")
    thick = h if thick is None else thick

    def sub(r):
        x0, y0, ww, hh = r
        a = x0 + ww * ((x_mid - length / 2) / L + 0.5)
        b = x0 + ww * ((x_mid + length / 2) / L + 0.5)
        return s.r(a, y0, b, y0 + hh)
    T, F = sub(s.T), sub(s.F)
    grid = grid or (max(1, int(round(length / 0.18))), 1, 2)
    return rbox((length, thick, d), 0.022, s.name, {"+y": T, "-y": T, "+z": F, "-z": F, "+x": s.endcap, "-x": s.endcap},
                bev=bev, grid=grid)


@g.product("fair_plank")
def fair_plank():
    L, h, d = dims("fair_plank")
    intact = _plank(L, 0.0)
    # damaged: snapped near the middle, the two halves sag into a shallow V but still carry
    xs = 0.11
    tilt = 1.7
    la, lb = L / 2 + xs, L / 2 - xs
    gap, th = 0.012, h - 0.034
    a = _plank(la - gap, -L / 2 + (la - gap) / 2, th).translate((la - gap) / 2, 0, 0).rotate("z", -tilt).translate(-L / 2, 0, 0)
    b = _plank(lb - gap, L / 2 - (lb - gap) / 2, th).translate(-(lb - gap) / 2, 0, 0).rotate("z", tilt).translate(L / 2, 0, 0)
    dm = merge([a, b])
    dm.tint(lambda p, c: c * (1 - 0.45 * np.clip(1 - np.abs(p[:, 0] - xs) / 0.07, 0, 1))[:, None])
    lo, hi = dm.bounds()
    dm.translate(-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0)
    ml.clamp_to(dm, np.array([L, h, d]) / 2)
    deb = []
    cuts = [(-0.72, -0.4), (-0.4, -0.02), (-0.02, 0.22), (0.22, 0.5), (0.5, 0.72)]
    for i, (x0, x1) in enumerate(cuts):
        pc = _plank(x1 - x0, (x0 + x1) / 2, h * 0.5, bev=1, grid=(2, 1, 1)).scale(1, 1, 0.5)
        pc.rotate("y", (-8, 6, -4, 9, -6)[i]).translate((x0 + x1) / 2, (0.04, -0.04, 0.04, -0.04, 0.04)[i], (0.09, -0.09, 0.08, -0.08, 0.09)[i])
        deb.append(piece(f"Plank{i + 1}", pc))
    return {"intact": intact, "damaged": dm, "debris": deb}


# =======================================================================================================
# fair snacks and prizes
# =======================================================================================================
def _bucket(rows=2, taper=(0.15, 0.18), y0=-0.24, y1=0.11):
    """Striped paper bucket: walls (5 stripes a side), bottom, rolled rim."""
    white = sw("paper_white", "#ffffff", PAPER)
    n = 5
    ys = np.linspace(y0, y1, rows + 1)
    rings, halves = [], []
    for y in ys:
        a = taper[0] + (taper[1] - taper[0]) * (y - y0) / (y1 - y0)
        rings.append(sq_ring(a - 0.006, y, a * 0.2, n))
        halves.append(a - 0.006)
    K = len(rings[0])
    wall = loft(rings, np.linspace(0, 1, K + 1), np.zeros(len(rings)), swn(), closed=True, flat_uv=white, crease=40)
    orient_out(wall, lambda c: c * np.array([0.0, 1.0, 0.0]))
    red, cream = lin("#e8323c"), lin("#fff3dc")

    def stripes(c):
        a = taper[0] + (taper[1] - taper[0]) * (c[:, 1] - y0) / (y1 - y0) - 0.006
        side_x = np.abs(c[:, 2]) > np.abs(c[:, 0])               # on a +-Z wall the stripe runs along x
        t = np.where(side_x, c[:, 0], c[:, 2]) / (a * 0.8)
        idx = np.clip(np.floor((t + 1) / 2 * n), 0, n - 1).astype(int)
        return np.where((idx % 2 == 0)[:, None], red, cream)
    tri_tint(wall, stripes)
    wall.tint(lambda p, c: c * (0.86 + 0.14 * np.clip((p[:, 1] - y0) / (y1 - y0), 0, 1))[:, None])
    bottom = cap(rings[0], sw("paper_cream", "#fff3dc", PAPER), up=False)
    a = taper[1]
    rim = loft([sq_ring(a - 0.006, y1, a * 0.2, n), sq_ring(a, y1 + 0.006, a * 0.2, n), sq_ring(a, y1 + 0.022, a * 0.2, n),
                sq_ring(a - 0.012, y1 + 0.028, a * 0.2, n)], np.linspace(0, 1, K + 1), np.zeros(4), swn(), closed=True,
               flat_uv=sw("rim_red", "#d8242e", PAPER), crease=50)
    orient_out(rim, lambda c: c * np.array([0.0, 1.0, 0.0]))
    return merge([wall, bottom, rim])


POP_COLS = ["#fff6d2", "#ffe9a0", "#fffbe8", "#ffd96a"]


def _popcorn_mound(seed, n1=9, n2=5, y_base=0.115, top=0.24, a=0.165):
    rng = np.random.default_rng(seed)
    parts = []
    k = 0
    for (cnt, yy, spread, r) in ((n1, y_base + 0.012, a - 0.05, 0.058), (n2, y_base + 0.055, a - 0.095, 0.056), (1, top - 0.05, 0.0, 0.05)):
        side = int(math.ceil(math.sqrt(cnt)))
        for i in range(cnt):
            gx, gz = (i % side) / max(side - 1, 1) * 2 - 1, (i // side) / max(side - 1, 1) * 2 - 1
            x, z = gx * spread + rng.uniform(-0.012, 0.012), gz * spread + rng.uniform(-0.012, 0.012)
            col = POP_COLS[k % len(POP_COLS)]
            b = lumpy(r, seed * 31 + k, 0.86, 6, 4, sw("pop_" + col, col, SOFT), 0.26).rotate("y", float(rng.uniform(0, 360)))
            parts.append(b.translate(x, yy + rng.uniform(-0.006, 0.006), z))
            k += 1
    m = merge(parts)
    lo, hi = m.bounds()
    m.translate(0, top - hi[1], 0)
    return m


@g.product("popcorn_bucket")
def popcorn_bucket():
    size = dims("popcorn_bucket")
    half = np.array(size) / 2
    intact = merge([_bucket(2), _popcorn_mound(5)])
    ml.clamp_to(intact, half)
    intact = fit_box(intact, size)
    dm = merge([_bucket(5), _popcorn_mound(9, 7, 3, top=0.19)])
    dent(dm, (0.16, -0.05, 0.16), 0.2, 0.06, (-1, -0.1, -1))
    dent(dm, (-0.17, 0.05, 0.05), 0.18, 0.05, (1, -0.2, 0))
    dent(dm, (0.02, 0.1, 0.17), 0.14, 0.04, (0, -0.4, -1))
    crumple(dm, 44, 0.008, 11.0, 0.16)
    ml.clamp_to(dm, half)
    dm.set_crease(55)
    deb = []
    rng = np.random.default_rng(6)
    for i, (x, y, z) in enumerate(((0.07, 0.16, 0.05), (-0.07, 0.15, 0.04), (0.0, 0.17, -0.07), (0.08, 0.08, -0.05), (-0.06, 0.06, -0.04))):
        blobs = []
        for k, o in enumerate(((0, 0, 0), (0.05, 0.012, 0.01), (0.02, 0.045, 0.03))):
            col = POP_COLS[(i + k) % len(POP_COLS)]
            blobs.append(lumpy(0.036, 70 + i * 3 + k, 0.86, 6, 4, sw("pop_" + col, col, SOFT), 0.26).translate(*o))
        deb.append(piece(f"Popcorn{i + 1}", merge(blobs).rotate("y", float(rng.uniform(0, 300))).translate(x, y, z)))
    flap = quad_grid(lambda S, T: np.stack([(S - 0.5) * 0.3, (0.5 - T) * 0.26, 0.02 * np.sin(S * 3.0)], axis=-1), 5, 2, swn(),
                     flat_uv=sw("paper_white", "#ffffff", PAPER), two_sided=0.005, crease=70)
    red, cream = lin("#e8323c"), lin("#fff3dc")
    tri_tint(flap, lambda c: np.where((np.floor((c[:, 0] / 0.3 + 0.5) * 5).astype(int) % 2 == 0)[:, None], red, cream))
    deb.append(piece("Wall", flap.rotate("x", -65).translate(0, -0.1, 0.08)))
    return {"intact": intact, "damaged": dm, "debris": deb}


def _floss(r, seed, seg=12, rows=7, sy=0.9, amp=0.16):
    """Cotton-candy puff: lumpy ball, pink below, sky blue above, swirled."""
    m = lumpy(r, seed, sy, seg, rows, sw("floss", "#ffffff", SOFT), amp, 3.4)
    pink, blue = lin("#ff8fc8"), lin("#86d4ff")
    nz = ml.Noise(seed + 1, 1.2 / r, 2)

    def col(p, c):
        t = np.clip(0.5 + p[:, 1] / (r * sy) * 0.55 + 0.35 * np.sin(3 * np.arctan2(p[:, 0], p[:, 2]) + p[:, 1] / r * 3.0)
                    + 0.2 * nz(p), 0, 1)
        t = t * t * (3 - 2 * t)
        return c * (pink + (blue - pink) * t[:, None])
    return m.tint(col)


def _floss_tub(seg=16, fine=False):
    prof = [(0, -0.26), (0.108, -0.26), (0.12, -0.25), (0.152, -0.07), (0.16, -0.062), (0.16, -0.04), (0.146, -0.036)]
    if fine:
        prof = g.subdivide(prof, 0.045)
    tub = lathe(prof, seg, swn(), flat_uv=sw("paper_white", "#ffffff", PAPER), crease=45)
    pink, cream = lin("#ff5fa2"), lin("#fff3dc")

    def stripes(c):
        par = (np.floor((np.arctan2(c[:, 0], c[:, 2]) / (2 * np.pi) + 0.5) * seg / 2 + 1e-6) % 2).astype(bool)
        wall = (c[:, 1] > -0.255) & (c[:, 1] < -0.065)
        return np.where((wall & par)[:, None], pink, cream)
    return tri_tint(tub, stripes)


@g.product("cotton_candy_tub")
def cotton_candy_tub():
    size = dims("cotton_candy_tub")

    def cloud(sq=1.0):
        parts = [_floss(0.165, 3, 14, 8, 0.82).translate(0, 0.075, 0),
                 _floss(0.1, 5, 10, 6, 0.9).translate(0.035, 0.175, 0.02),
                 _floss(0.085, 7, 8, 5, 0.9).translate(-0.085, 0.12, 0.07),
                 _floss(0.08, 9, 8, 5, 0.9).translate(0.09, 0.1, -0.07)]
        m = merge(parts)
        if sq != 1.0:
            m.deform(lambda p: np.stack([p[:, 0] * 1.05, -0.04 + (p[:, 1] + 0.04) * sq, p[:, 2] * 1.05], axis=1))
        return clamp_cyl(m, 0.18, 0.26)
    intact = fit_box(merge([_floss_tub(), cloud()]), size)
    dm = merge([_floss_tub(fine=True), cloud(0.72)])
    dent(dm, (0.13, -0.15, 0.1), 0.17, 0.045)
    dent(dm, (-0.1, 0.1, 0.14), 0.16, 0.05)
    crumple(dm, 52, 0.006, 12.0, 0.12)
    clamp_cyl(dm, 0.18, 0.26)
    deb = [piece("Tub", _floss_tub(12).rotate("x", 20))]
    for i, (x, y, z, r) in enumerate(((0.05, 0.12, 0.04, 0.09), (-0.06, 0.1, -0.03, 0.085), (0.0, 0.18, 0.0, 0.075), (0.02, 0.03, -0.07, 0.08))):
        deb.append(piece(f"Floss{i + 1}", _floss(r, 20 + i, 10, 6, 0.85).translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


APPLE_POS = [(x, z) for z in (0.09, -0.09) for x in (-0.172, 0.0, 0.172)]


def _apple(i, seg=10, rows=6, tilt=0.0):
    """Candy apple on a stick, standing on y=0: 0.135 tall apple, stick up to 0.235."""
    caramel = i % 2 == 1
    ap = sphere(0.076, 0.068, 0.076, seg, rows, swn(), flat_uv=sw("apple_glaze", "#ffffff", CANDY_GLAZE)).translate(0, 0.068, 0)
    ap.deform(lambda p: np.stack([p[:, 0], np.maximum(p[:, 1], 0.004), p[:, 2]], axis=1))
    if caramel:
        car, grn = lin("#c8741c"), lin("#8ed13a")
        tri_tint(ap, lambda c: np.where((c[:, 1] > 0.066 + 0.016 * np.sin(3 * np.arctan2(c[:, 0], c[:, 2])))[:, None], car, grn))
    else:
        red = lin("#e3172c")
        ap.tint(lambda p, c: c * red * (0.8 + 0.35 * np.clip(p[:, 1] / 0.136, 0, 1))[:, None])
    stick = lathe([(0.0075, 0.12), (0.0075, 0.232), (0.0, 0.235)], 5, swn(), flat_uv=sw("stick", "#f3dcae", WOOD), crease=40)
    m = merge([ap, stick])
    if tilt:
        m.rotate("z", tilt)
    return m


def _apple_tray():
    uv = sw("tray", "#ffffff", CARD)
    m = rbox((0.52, 0.045, 0.36), 0.012, swn(), bev=1, flat_uv=uv).translate(0, -0.14 + 0.0225, 0)
    return tri_tint(m, lambda c: np.where((c[:, 1] > -0.0965)[:, None], lin("#fff3dc"), lin("#3fb2ee")))


@g.product("candy_apple_tray")
def candy_apple_tray():
    size = dims("candy_apple_tray")
    half = np.array(size) / 2

    def build(seg, rows, tilts=None):
        parts = [_apple_tray()]
        for i, (x, z) in enumerate(APPLE_POS):
            parts.append(_apple(i, seg, rows, 0.0 if tilts is None else tilts[i]).translate(x, -0.097, z))
        return merge(parts)
    intact = fit_box(build(12, 7), size, 0.03)
    dm = build(10, 6, [16, -9, -20, 12, -24, 18])
    dm.deform(lambda p: np.stack([p[:, 0], np.where(p[:, 1] > 0.0, p[:, 1] * 0.86, p[:, 1]), p[:, 2]], axis=1))
    nz = ml.Noise(4, 9.0, 3)
    dm.tint(lambda p, c: c * (1 - 0.16 * (np.abs(nz(p)) > 0.3) * (p[:, 1] > -0.09))[:, None])
    ml.clamp_to(dm, half)
    deb = [piece("Tray", _apple_tray())]
    for i, (x, z) in enumerate(APPLE_POS[:5]):
        deb.append(piece(f"Apple{i + 1}", _apple(i, 10, 6).rotate("x", 25 * (i % 3) - 20).translate(x, -0.07, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


def _cup_parts(seg=20, fine=False):
    wr = ST["soda_cup"]
    side = [(0.09, -0.26), (0.126, 0.10)]
    if fine:
        side = g.subdivide(side, 0.04)
    body = wr.lathe(side, seg, crease=50)
    foot = lathe([(0, -0.28), (0.082, -0.28), (0.09, -0.272), (0.09, -0.26)], seg, swn(), flat_uv=sw("cup_foot", "#0c8f8c", PRINT), crease=40)
    lid_uv = sw("lid", "#f4fbff", PLASTIC)
    lid = lathe([(0.126, 0.10), (0.134, 0.104), (0.134, 0.124), (0.124, 0.13), (0.112, 0.165), (0.085, 0.19), (0.05, 0.2), (0.0, 0.2)],
                seg, swn(), flat_uv=lid_uv, crease=50)
    lid.tint(lambda p, c: c * np.where((p[:, 1] < 0.127)[:, None], 0.9, 1.0))
    return body, foot, lid


def _straw(y0=0.17, y1=0.28, n=8):
    ys = np.linspace(y0, y1, n + 1)
    m = lathe([(0.013, y) for y in ys] + [(0.0, y1)], 6, swn(), flat_uv=sw("paper_white", "#ffffff", PAPER), crease=40)
    red = lin("#e8323c")
    return tri_tint(m, lambda c: np.where((np.floor((c[:, 1] - y0) / (y1 - y0) * n + 1e-6).astype(int) % 2 == 0)[:, None], red, np.ones(3)))


@g.product("soda_cup")
def soda_cup():
    size = dims("soda_cup")

    def build(seg):
        return merge(list(_cup_parts(seg)) + [_straw().translate(0.034, 0, -0.02)])
    intact = fit_box(fit(build, 1900, (24, 20, 16)), size, 0.06)
    dm = merge(list(_cup_parts(20, True)) + [_straw().rotate("z", -9).translate(0.06, -0.012, -0.02)])
    dent(dm, (0.1, -0.05, 0.09), 0.17, 0.045)
    dent(dm, (-0.11, -0.16, -0.03), 0.14, 0.03)
    dent(dm, (-0.06, 0.2, 0.08), 0.13, 0.035, (0.2, -1, -0.3))
    crumple(dm, 66, 0.004, 13.0, 0.12)
    clamp_cyl(dm, 0.14, 0.28)
    _, _, lid = _cup_parts(14)
    deb = [piece("Lid", lid.rotate("x", 30).translate(0, -0.02, 0.03)), piece("Straw", _straw(0.0, 0.2, 8).rotate("z", 70).translate(0, 0.1, 0.02))]
    ice = sw("ice", "#bfeaff", GLASS)
    for i, (x, y, z) in enumerate(((0.04, 0.02, 0.03), (-0.04, -0.05, 0.0), (0.0, -0.1, -0.04))):
        cube = rbox((0.06, 0.055, 0.06), 0.012, swn(), bev=1, flat_uv=ice)
        deb.append(piece(f"Ice{i + 1}", cube.rotate("y", 30 * i).rotate("x", 20 * i).translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


@g.product("pretzel_box")
def pretzel_box():
    bs = ST["pretzel_box"]
    w, h, d = bs.size
    intact = bs.box()
    dm = g._damaged_box(bs, 27, dents=[((w * 0.32, h * 0.2, d * 0.5), 0.24, 0.06, (-0.3, -0.2, -1)),
                                       ((-w * 0.5, -h * 0.1, d * 0.3), 0.2, 0.05, (1, 0, -0.4)),
                                       ((w * 0.1, h * 0.5, 0), 0.22, 0.05, (0, -1, 0))])
    deb = [piece("Flap", g.flap_mesh(w * 0.9, d * 0.5, bs.rect(bs.T), bs.name).rotate("x", -70).translate(0, h * 0.42, 0.02))]
    brown = sw("pretzel", "#c8752a", GLOSSY)
    for i, (x, y, z, rx) in enumerate(((0.12, 0.08, 0.04, 70), (-0.12, 0.06, 0.03, 100), (0.0, -0.04, -0.02, 60), (-0.05, -0.1, 0.04, 120))):
        ring = torus(0.058, 0.014, 0, 12, 5, swn(), flat_uv=brown).scale(1.0, 1.0, 0.86)
        arms = [lathe([(0.012, -0.05), (0.012, 0.05)], 5, swn(), flat_uv=brown).rotate("x", 90).rotate("y", a).translate(sx * 0.012, 0.004, 0.0)
                for sx, a in ((-1, 28), (1, -28))]
        pz = merge([ring] + arms)
        pz.tint(lambda p, c: c * (0.85 + 0.3 * np.clip(p[:, 1] / 0.014, -1, 1) * 0.5 + 0.15)[:, None])
        deb.append(piece(f"Pretzel{i + 1}", pz.rotate("x", rx).rotate("y", 40 * i).translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


def _jug_parts(seg=22, n=10):
    wr = ST["lemonade_jug"]
    glass = sw("glass", "#e2f6fc", GLASS)
    ys = np.linspace(-0.24, 0.10, n)

    def rad(y):
        t = (y + 0.24) / 0.34
        return float(np.interp(t, [0.0, 0.12, 0.3, 0.5, 0.75, 1.0], [0.116, 0.148, 0.16, 0.15, 0.118, 0.098]))
    body = wr.lathe([(rad(y), y) for y in ys], seg, crease=60)
    foot = lathe([(0, -0.26), (0.098, -0.26), (0.11, -0.252), (rad(-0.24), -0.24)], seg, swn(), flat_uv=sw("glass_foot", "#9fd3ea", GLASS), crease=50)
    r1 = rad(0.10)
    neck = lathe([(r1, 0.10), (0.088, 0.14), (0.086, 0.17), (0.094, 0.19), (0.1, 0.196)], seg, swn(), flat_uv=glass, crease=60)
    teal = sw("jug_lid", "#18a99c", PLASTIC)
    lid = lathe([(0.1, 0.196), (0.108, 0.2), (0.108, 0.222), (0.098, 0.23), (0.04, 0.234), (0.032, 0.242), (0.034, 0.254), (0.024, 0.26), (0, 0.26)],
                seg, swn(), flat_uv=teal, crease=50)
    hd = torus(0.07, 0.015, 0, 14, 6, swn(), flat_uv=glass).rotate("x", 90).translate(0.075, 0.035, 0)
    hd = hd.select(hd.P[:, :, 0].mean(axis=1) > 0.1)
    return body, foot, neck, lid, hd


@g.product("lemonade_jug")
def lemonade_jug():
    size = dims("lemonade_jug")
    intact = fit_box(fit(lambda sg: merge(_jug_parts(sg)), 1900, (24, 20, 16)), size, 0.06)
    body, foot, neck, lid, hd = _jug_parts(16, 8)
    shards = ml.shell_pieces(body, [(0.5, -0.1), (2.1, 0.02), (3.3, -0.12), (4.5, 0.03), (5.6, -0.08)], 0.008)
    deb = [piece("Lid", lid), piece("Handle", hd)] + [piece(f"Shard{i + 1}", sh) for i, sh in enumerate(shards)]
    rind, pulp = sw("lemon_rind", "#f4c61a", GLOSSY), sw("lemon_pulp", "#fff08a", GLOSSY)
    sl = merge([lathe([(0, -0.008), (0.06, -0.008), (0.064, 0.0), (0.06, 0.008)], 10, swn(), flat_uv=rind, crease=40),
                lathe([(0.06, 0.008), (0.0, 0.008)], 10, swn(), flat_uv=pulp)])
    deb.append(piece("Lemon", sl.rotate("x", 70).translate(0.02, -0.08, 0.03)))
    return {"intact": intact, "debris": deb}


@g.product("plush_box")
def plush_box():
    bs = ST["plush_box"]
    w, h, d = bs.size
    intact = bs.box(0.02)
    dm = g._damaged_box(bs, 39, r=0.02, dents=[((w * 0.3, h * 0.25, d * 0.5), 0.26, 0.07, (-0.3, -0.2, -1)),
                                               ((-w * 0.5, h * 0.4, d * 0.2), 0.22, 0.06, (1, -0.6, -0.2)),
                                               ((w * 0.5, -h * 0.2, -d * 0.2), 0.2, 0.05, (-1, 0, 0.3))])
    fur, belly = sw("plush", "#b8773e", CLOTH), sw("plush_belly", "#e8c08a", CLOTH)
    parts = [sphere(0.085, 0.095, 0.075, 8, 4, swn(), flat_uv=fur).translate(0, -0.03, 0),
             sphere(0.07, 0.066, 0.064, 8, 4, swn(), flat_uv=fur).translate(0, 0.095, 0),
             sphere(0.034, 0.028, 0.02, 6, 3, swn(), flat_uv=belly).translate(0, 0.082, 0.056),
             sphere(0.05, 0.058, 0.02, 6, 3, swn(), flat_uv=belly).translate(0, -0.03, 0.064)]
    for sx in (-1, 1):
        parts.append(sphere(0.028, 0.028, 0.018, 6, 3, swn(), flat_uv=fur).translate(sx * 0.055, 0.15, 0))
        parts.append(sphere(0.03, 0.045, 0.03, 6, 3, swn(), flat_uv=fur).translate(sx * 0.095, 0.0, 0.015).rotate("z", sx * -12))
        parts.append(sphere(0.036, 0.034, 0.045, 6, 3, swn(), flat_uv=fur).translate(sx * 0.055, -0.115, 0.03))
    deb = [piece("Plush", merge(parts).rotate("x", -15).translate(0, 0.0, 0.02)),
           piece("Flap", g.flap_mesh(w * 0.9, d * 0.5, bs.rect(bs.T), bs.name).rotate("x", -70).translate(0, h * 0.42, 0.02))]
    for i, (x, y, z, col) in enumerate(((0.14, 0.12, 0.08, "#ffcf3a"), (-0.15, -0.08, 0.1, "#18b5a8"), (0.1, -0.14, -0.06, "#ffcf3a"))):
        st = ml.extrude_poly(star_pts(0, 0, 0.045, 0.02, 5, 180)[::-1], 0.012, swn(), flat_uv=sw("confetti_" + col, col, GLOSSY))
        orient_out(st, lambda c: c * np.array([0.6, 0.6, 0.0]))
        deb.append(piece(f"Star{i + 1}", st.rotate("x", 40 * i + 20).rotate("y", 50 * i).translate(x, y, z)))
    return {"intact": intact, "damaged": dm, "debris": deb}


BOTTLE_POS = [(x, z) for z in (0.095, -0.095) for x in (-0.165, 0.0, 0.165)]
RING_COLS = ["#ff4b4b", "#2f8fe8", "#fff3dc"]


def _bottle_top(i, seg=8, y0=0.03):
    """Bottle shoulder + neck rising out of the crate (top at y = 0.22)."""
    col = ("#3fae5a", "#e0921e")[i % 2]
    uv = sw("bottle_" + col, col, GLASS)
    m = lathe([(0.056, y0), (0.056, y0 + 0.028), (0.034, y0 + 0.085), (0.025, y0 + 0.15), (0.03, y0 + 0.156)], seg, swn(), flat_uv=uv, crease=50)
    capm = lathe([(0.03, y0 + 0.156), (0.032, y0 + 0.16), (0.032, y0 + 0.182), (0.026, y0 + 0.19), (0.0, y0 + 0.19)], seg, swn(),
                 flat_uv=sw("cap_gold", "#ffcf3a", GOLD2), crease=50)
    m.tint(lambda p, c: c * (0.8 + 0.3 * np.clip((p[:, 1] - y0) / 0.15, 0, 1))[:, None])
    return merge([m, capm])


def _toss_ring(k, seg=10):
    col = RING_COLS[k % len(RING_COLS)]
    return torus(0.047, 0.0115, 0, seg, 4, swn(), flat_uv=sw("ring_" + col, col, PLASTIC))


def _crate_box(skew=0.0):
    w, h, d = dims("ring_toss_crate")
    yel = sw("slat", "#ffffff", WOOD)
    red = sw("post", "#e23a3a", WOOD)
    dark = sw("crate_in", "#3a2a4a", CARD)
    y_bot = -h / 2
    parts = []
    for k, yc in enumerate((y_bot + 0.0575, y_bot + 0.1925)):
        sl = rbox((w - 0.016, 0.115, d - 0.016), 0.012, swn(), bev=1, flat_uv=yel)
        c = lin(("#ffc021", "#ffd34f")[k])
        sl.tint(lambda p, cc, c=c: cc * c * (0.9 + 0.1 * np.sign(np.sin(p[:, 0] * 23.0 + p[:, 2] * 19.0)))[:, None])
        if skew and k == 1:
            sl.rotate("y", skew).rotate("z", skew * 0.5).translate(0.006, -0.004, 0.0)
        parts.append(sl.translate(0, yc, 0))
    parts.append(rbox((w - 0.09, 0.254, d - 0.07), 0.006, swn(), bev=1, flat_uv=dark).translate(0, y_bot + 0.127, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            post = rbox((0.06, 0.25, 0.06), 0.01, swn(), bev=1, flat_uv=red)
            if skew:
                post.rotate("z", skew * 0.6 * sx).rotate("x", skew * 0.5 * sz)
            parts.append(post.translate(sx * (w / 2 - 0.03), y_bot + 0.125, sz * (d / 2 - 0.03)))
    return merge(parts)


@g.product("ring_toss_crate")
def ring_toss_crate():
    size = dims("ring_toss_crate")
    half = np.array(size) / 2
    parts = [_crate_box()]
    for i, (x, z) in enumerate(BOTTLE_POS):
        parts.append(_bottle_top(i).translate(x, 0, z))
    for k, (bi, yy, tz) in enumerate(((0, 0.105, 10), (2, 0.075, -6), (4, 0.13, 14))):
        x, z = BOTTLE_POS[bi]
        parts.append(_toss_ring(k).rotate("z", tz).translate(x, yy, z))
    intact = merge(parts)
    ml.clamp_to(intact, half)
    intact = fit_box(intact, size, 0.03)
    parts = [_crate_box(5.0)]
    for i, (x, z) in enumerate(BOTTLE_POS):
        if i == 1:
            continue
        parts.append(_bottle_top(i).rotate("z", (9, 0, -12, 6, -8, 14)[i]).translate(x, -0.012, z))
    parts.append(_toss_ring(0).rotate("z", 30).translate(0.0, 0.05, 0.095))
    parts.append(_toss_ring(1).rotate("x", 24).translate(0.165, 0.07, 0.095))
    dm = merge(parts)
    nz = ml.Noise(12, 7.0, 3)
    dm.tint(lambda p, c: c * (1 - 0.2 * (np.abs(nz(p)) > 0.34) * (p[:, 1] < 0.04))[:, None])
    ml.clamp_to(dm, half)
    deb = []
    for i, (x, y, z, ry) in enumerate(((0.0, 0.0, 0.18, 6), (0.0, -0.14, -0.18, -5), (0.22, -0.08, 0.0, 84), (-0.22, -0.02, 0.0, 96))):
        pl = rbox((0.44 if i < 2 else 0.34, 0.1, 0.02), 0.006, swn(), bev=1, flat_uv=sw("slat", "#ffffff", WOOD))
        pl.tint(lambda p, c: c * lin("#ffc021"))
        deb.append(piece(f"Plank{i + 1}", pl.rotate("y", ry).rotate("z", 8 * (i - 1.5)).translate(x, y, z)))
    for i, (x, z) in enumerate((BOTTLE_POS[0], BOTTLE_POS[2], BOTTLE_POS[4])):
        col = ("#3fae5a", "#e0921e")[i % 2]
        body = lathe([(0, -0.19), (0.05, -0.19), (0.056, -0.18), (0.056, 0.0)], 8, swn(), flat_uv=sw("bottle_" + col, col, GLASS), crease=50)
        deb.append(piece(f"Bottle{i + 1}", merge([body, _bottle_top(i, 8, 0.0)]).rotate("z", 25 * (i - 1)).translate(x, -0.02, z)))
    deb.append(piece("Ring", _toss_ring(0).rotate("x", 40).translate(0.0, 0.12, 0.0)))
    return {"intact": intact, "damaged": dm, "debris": deb}
