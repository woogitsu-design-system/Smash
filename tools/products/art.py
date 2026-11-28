"""Original illustration primitives used on the Snack Smash packaging (no text, no logos).
Every function draws on a paint.Sheet at (cx, cy) with a size in logical pixels."""
from __future__ import annotations
import math
import numpy as np
from paint import (ellipse_pts, bezier, xf, smooth_closed, star_pts, mix, lighten, darken, hx,
                   PRINT, PAPER, GLOSSY)


def _clip_poly(pts):
    return lambda m: m.poly(pts)


def _clip_ell(cx, cy, rx, ry=None, rot=0.0):
    return lambda m: m.ell(cx, cy, rx, ry, rot=rot)


def leaf(s, cx, cy, length, width, rot, col="#4caf3a", vein=True, pbr=None):
    pts = [(0, 0)] + bezier((0, 0), (length * 0.3, -width), (length * 0.8, -width * 0.7), (length, 0), 10) + \
          bezier((length, 0), (length * 0.8, width * 0.7), (length * 0.3, width), (0, 0), 10)
    p = xf(pts, cx, cy, 1, rot)
    s.poly(p, col, pbr)
    half = xf([(0, 0)] + bezier((0, 0), (length * 0.3, width), (length * 0.8, width * 0.7), (length, 0), 10),
              cx, cy, 1, rot)
    s.poly(half, darken(col, 0.16))
    if vein:
        s.line(xf([(length * 0.08, 0), (length * 0.9, 0)], cx, cy, 1, rot), max(0.8, width * 0.12),
               lighten(col, 0.35))


def strawberry(s, cx, cy, r, rot=0.0, pbr=None):
    body = smooth_closed(xf([(0, -0.72), (0.55, -0.86), (0.98, -0.35), (0.74, 0.38), (0.0, 1.06), (-0.74, 0.38),
                             (-0.98, -0.35), (-0.55, -0.86)], cx, cy, r, rot), 8)
    s.poly(body, "#e3223a", pbr)
    clip = _clip_poly(body)
    s.soft(lambda m: m.ell(cx + r * 0.45, cy + r * 0.45, r * 0.75), r * 0.25, "#a80f2c", 0.75, clip=clip)
    s.soft(lambda m: m.ell(cx - r * 0.35, cy - r * 0.3, r * 0.42, r * 0.5), r * 0.2, "#ff6a6a", 0.8, clip=clip)
    seeds = [(-0.45, -0.25), (0.05, -0.38), (0.5, -0.2), (-0.2, 0.08), (0.3, 0.12), (-0.5, 0.2), (0.6, 0.25),
             (0.05, 0.48), (-0.28, 0.5), (0.36, 0.56), (0.0, 0.82)]
    for sx, sy in seeds:
        px, py = xf([(sx, sy)], cx, cy, r, rot)[0]
        s.ell(px, py, r * 0.055, r * 0.085, "#ffe07a", rot=rot)
    for a in (-70, -35, 0, 35, 70):
        leaf(s, *xf([(0, -0.74)], cx, cy, r, rot)[0], r * 0.62, r * 0.2, rot + a - 90 + 180 * 0 + (180 if False else 0)
             , "#3fa536", vein=False)
    for a in (-60, -20, 20, 60):
        px, py = xf([(0, -0.74)], cx, cy, r, rot)[0]
        leaf(s, px, py, r * 0.55, r * 0.2, rot + 90 + a * 1.2, "#4fbf40", vein=False)
    px, py = xf([(0, -0.78)], cx, cy, r, rot)[0]
    qx, qy = xf([(0.1, -1.12)], cx, cy, r, rot)[0]
    s.line([(px, py), (qx, qy)], r * 0.1, "#2f8a2c")


def apricot(s, cx, cy, r, pbr=None):
    s.ell(cx + r * 0.62, cy - r * 0.18, r * 0.72, col="#f07f17", pbr=pbr)
    s.soft(lambda m: m.ell(cx + r * 0.85, cy + r * 0.1, r * 0.5), r * 0.2, "#d9590f", 0.7,
           clip=_clip_ell(cx + r * 0.62, cy - r * 0.18, r * 0.72))
    s.ell(cx - r * 0.2, cy + r * 0.08, r * 0.88, col="#ffa22a", pbr=pbr)
    clip = _clip_ell(cx - r * 0.2, cy + r * 0.08, r * 0.88)
    s.soft(lambda m: m.ell(cx + r * 0.3, cy + r * 0.5, r * 0.7), r * 0.3, "#f0601a", 0.65, clip=clip)
    s.soft(lambda m: m.ell(cx - r * 0.5, cy - r * 0.3, r * 0.3, r * 0.38), r * 0.16, "#ffe08a", 0.85, clip=clip)
    crease = bezier((cx - r * 0.12, cy - r * 0.78), (cx + r * 0.2, cy - r * 0.3), (cx + r * 0.12, cy + r * 0.3),
                    (cx - r * 0.2, cy + r * 0.9), 14)
    s.line(crease, r * 0.07, "#e0701a")
    leaf(s, cx - r * 0.1, cy - r * 0.72, r * 0.95, r * 0.33, -150, "#4caf3a")
    s.line([(cx - r * 0.1, cy - r * 0.72), (cx + r * 0.05, cy - r * 1.0)], r * 0.09, "#7a5a2a")


def blueberries(s, cx, cy, r, pbr=None):
    leaf(s, cx - r * 0.1, cy - r * 0.35, r * 1.05, r * 0.36, -160, "#4caf3a")
    leaf(s, cx + r * 0.2, cy - r * 0.45, r * 0.9, r * 0.32, -35, "#3f9f36")
    for (ox, oy, rr, col) in ((0.5, -0.05, 0.56, "#3340a8"), (-0.48, 0.0, 0.6, "#3a49b8"), (0.05, 0.42, 0.62, "#4254c8")):
        x, y, q = cx + ox * r, cy + oy * r, rr * r
        s.ell(x, y, q, col=col, pbr=pbr)
        clip = _clip_ell(x, y, q)
        s.soft(lambda m: m.ell(x + q * 0.35, y + q * 0.4, q * 0.8), q * 0.3, "#1f2670", 0.7, clip=clip)
        s.soft(lambda m: m.ell(x - q * 0.3, y - q * 0.35, q * 0.34), q * 0.18, "#9fb0ff", 0.8, clip=clip)
        s.poly(star_pts(x + q * 0.12, y - q * 0.1, q * 0.3, q * 0.13, 5, 12), "#1c2466")
        s.ell(x + q * 0.12, y - q * 0.1, q * 0.07, col="#3a49b8")


def orange_slice(s, cx, cy, r, rind="#f58a12", pulp="#ffb02e", seg="#ffc75a", pith="#fff0c8", rot=0.0, half=False,
                 pbr=None, n=8):
    a0, a1 = (rot, rot + 180) if half else (0, 360)
    if half:
        s.poly(ellipse_pts(cx, cy, r, r, 0, 40, a0, a1), rind, pbr)
        s.poly(ellipse_pts(cx, cy, r * 0.88, r * 0.88, 0, 40, a0, a1), pith)
        s.poly(ellipse_pts(cx, cy, r * 0.8, r * 0.8, 0, 40, a0, a1), pulp)
        k = n // 2
        span = 180.0 / k
    else:
        s.ell(cx, cy, r, col=rind, pbr=pbr)
        s.ell(cx, cy, r * 0.88, col=pith)
        s.ell(cx, cy, r * 0.8, col=pulp)
        k = n
        span = 360.0 / k
    for i in range(k):
        b0 = rot + i * span + span * 0.1
        b1 = rot + (i + 1) * span - span * 0.1
        pts = [(cx + r * 0.1 * math.cos(math.radians((b0 + b1) / 2)), cy + r * 0.1 * math.sin(math.radians((b0 + b1) / 2)))]
        pts += ellipse_pts(cx, cy, r * 0.74, r * 0.74, 0, 8, b0, b1)
        s.poly(pts, seg)
        mid = math.radians((b0 + b1) / 2)
        s.ell(cx + r * 0.5 * math.cos(mid), cy + r * 0.5 * math.sin(mid), r * 0.05, r * 0.05, lighten(seg, 0.55))
    s.ell(cx, cy, r * 0.07, col=pith)


def orange_whole(s, cx, cy, r, col="#ff9a1f", pbr=None, leaf_rot=-40):
    s.ell(cx, cy, r, col=col, pbr=pbr)
    clip = _clip_ell(cx, cy, r)
    s.soft(lambda m: m.ell(cx + r * 0.4, cy + r * 0.45, r * 0.8), r * 0.3, darken(col, 0.3), 0.6, clip=clip)
    s.soft(lambda m: m.ell(cx - r * 0.38, cy - r * 0.4, r * 0.3), r * 0.18, "#ffe6a0", 0.85, clip=clip)
    rng = np.random.default_rng(int(cx * 7 + cy))
    for _ in range(14):
        a = rng.uniform(0, 6.28)
        d = rng.uniform(0, 0.8) * r
        s.ell(cx + d * math.cos(a), cy + d * math.sin(a), r * 0.025, col=darken(col, 0.18), a=0.7)
    s.ell(cx + r * 0.05, cy - r * 0.82, r * 0.07, col="#5a7a2a")
    leaf(s, cx + r * 0.05, cy - r * 0.84, r * 0.85, r * 0.3, leaf_rot, "#4caf3a")


def apple(s, cx, cy, r, col="#e3262e", pbr=None):
    body = smooth_closed(xf([(0, -0.6), (0.5, -0.9), (1.0, -0.35), (0.86, 0.5), (0.36, 0.98), (0, 0.84),
                             (-0.36, 0.98), (-0.86, 0.5), (-1.0, -0.35), (-0.5, -0.9)], cx, cy, r), 8)
    s.poly(body, col, pbr)
    clip = _clip_poly(body)
    s.soft(lambda m: m.ell(cx + r * 0.5, cy + r * 0.4, r * 0.75), r * 0.3, darken(col, 0.35), 0.6, clip=clip)
    s.soft(lambda m: m.ell(cx - r * 0.45, cy - r * 0.3, r * 0.26, r * 0.4, rot=20), r * 0.14, "#ffb0a0", 0.85,
           clip=clip)
    s.line(bezier((cx, cy - r * 0.6), (cx, cy - r * 0.9), (cx + r * 0.1, cy - r * 1.05), (cx + r * 0.22, cy - r * 1.15), 8),
           r * 0.1, "#6a4424")
    leaf(s, cx + r * 0.08, cy - r * 0.86, r * 0.8, r * 0.3, -25, "#4caf3a")


def peanut(s, cx, cy, r, rot=0.0, pbr=None):
    base = [(-1, 0), (-0.86, -0.42), (-0.45, -0.56), (0, -0.36), (0.45, -0.56), (0.86, -0.42), (1, 0), (0.86, 0.42),
            (0.45, 0.56), (0, 0.36), (-0.45, 0.56), (-0.86, 0.42)]
    body = smooth_closed(xf(base, cx, cy, r, rot), 8)
    s.poly(body, "#e6b56c", pbr)
    clip = _clip_poly(body)
    sh = xf([(0.2, 0.5)], cx, cy, r, rot)[0]
    s.soft(lambda m: m.ell(sh[0], sh[1], r * 0.9, r * 0.35, rot=rot), r * 0.18, "#b98040", 0.7, clip=clip)
    hl = xf([(-0.35, -0.3)], cx, cy, r, rot)[0]
    s.soft(lambda m: m.ell(hl[0], hl[1], r * 0.4, r * 0.12, rot=rot), r * 0.1, "#fff0c0", 0.8, clip=clip)
    for yy in (-0.25, 0.0, 0.25):
        pts = [(x, yy * (0.75 + 0.35 * abs(x)) + 0.0) for x in np.linspace(-0.8, 0.8, 12)]
        s.line(xf(pts, cx, cy, r, rot), r * 0.035, "#c08a48")
    for xx in (-0.6, -0.3, 0.0, 0.3, 0.6):
        w = 0.42 if abs(xx) > 0.1 else 0.28
        s.line(xf([(xx - 0.04, -w), (xx + 0.04, w)], cx, cy, r, rot), r * 0.03, "#c08a48")


def lightning(s, cx, cy, h, rot=0.0, col="#ffd21f", inner="#fff6b0", shadow="#e07a10", pbr=None):
    base = [(0.12, -1.0), (-0.48, 0.12), (-0.06, 0.12), (-0.3, 1.0), (0.52, -0.26), (0.1, -0.26), (0.46, -1.0)]
    s.poly(xf(base, cx + h * 0.035, cy + h * 0.045, h / 2, rot), shadow, pbr)
    s.poly(xf(base, cx, cy, h / 2, rot), col, pbr)
    inner_pts = [(0.2, -0.82), (-0.3, 0.04), (0.06, 0.04), (-0.1, 0.6), (0.34, -0.18), (0.0, -0.18), (0.34, -0.82)]
    s.poly(xf(inner_pts, cx - h * 0.01, cy - h * 0.01, h / 2 * 0.9, rot), inner, a=0.85)


def bubble(s, cx, cy, r, col="#bfe6ff", a=0.9):
    s.ell(cx, cy, r, col=col, a=0.22 * a)
    s.ring(cx, cy, r, max(0.8, r * 0.16), col, a=a)
    s.ell(cx - r * 0.35, cy - r * 0.35, r * 0.2, col="#ffffff", a=a)


def sparkle(s, cx, cy, r, col="#ffffff", a=1.0, rot=0.0):
    s.poly(star_pts(cx, cy, r, r * 0.22, 4, rot), col, a=a)


def drop(s, cx, cy, r, col="#ffffff", rot=0.0, pbr=None):
    pts = [(0, -1.7)] + ellipse_pts(0, 0, 1, 1, 0, 20, -50, 230)
    s.poly(xf(pts, cx, cy, r, rot), col, pbr)


def tumbler(s, cx, cy, h, cola="#5a2010", glass="#fff6e6", straw="#e03a2e"):
    """A simple glass of fizzy cola with ice and a straw."""
    w_top, w_bot = h * 0.62, h * 0.44
    top, bot = cy - h * 0.5, cy + h * 0.5
    # straw behind
    s.line([(cx + h * 0.02, cy + h * 0.2), (cx + h * 0.34, top - h * 0.3)], h * 0.075, straw)
    s.line([(cx + h * 0.34, top - h * 0.3), (cx + h * 0.52, top - h * 0.3)], h * 0.075, straw)
    outer = [(cx - w_top / 2, top), (cx + w_top / 2, top), (cx + w_bot / 2, bot), (cx - w_bot / 2, bot)]
    s.poly(outer, glass)
    t = 0.2
    lw = w_top + (w_bot - w_top) * t
    inner = [(cx - lw / 2 + h * 0.05, top + h * t), (cx + lw / 2 - h * 0.05, top + h * t),
             (cx + w_bot / 2 - h * 0.05, bot - h * 0.07), (cx - w_bot / 2 + h * 0.05, bot - h * 0.07)]
    s.poly(inner, cola)
    s.line([inner[0], inner[1]], h * 0.05, "#f3d5a1")
    for (ox, oy, rr, ro) in ((-0.1, -0.12, 0.11, 20), (0.08, 0.02, 0.1, -15)):
        sq = xf([(-1, -1), (1, -1), (1, 1), (-1, 1)], cx + ox * h, cy + oy * h, rr * h, ro)
        s.poly(sq, "#ffe9d2", a=0.8)
    for (ox, oy, rr) in ((-0.08, 0.22, 0.03), (0.07, 0.28, 0.022), (0.0, 0.14, 0.018), (0.12, 0.17, 0.02)):
        s.ell(cx + ox * h, cy + oy * h, rr * h, col="#f3d5a1", a=0.9)
    s.line([(cx - w_top / 2 + h * 0.09, top + h * 0.3), (cx - w_bot / 2 + h * 0.1, bot - h * 0.18)], h * 0.03,
           "#ffffff", a=0.7)


def chip(s, cx, cy, rx, ry, rot=0.0, pbr=None):
    """Wavy potato crisp seen at 3/4."""
    out = ellipse_pts(cx, cy, rx, ry, rot, 40)
    s.poly(xf(ellipse_pts(0, 0, rx, ry, 0, 40), cx + rx * 0.04, cy + ry * 0.2, 1, rot), "#d88a12", pbr)
    s.poly(out, "#ffcf3a", pbr)
    clip = _clip_poly(out)
    c2 = xf([(0, ry * 0.75)], cx, cy, 1, rot)[0]
    s.soft(lambda m: m.ell(c2[0], c2[1], rx * 0.95, ry * 0.6, rot=rot), ry * 0.25, "#f0a020", 0.8, clip=clip)
    c3 = xf([(-rx * 0.2, -ry * 0.5)], cx, cy, 1, rot)[0]
    s.soft(lambda m: m.ell(c3[0], c3[1], rx * 0.6, ry * 0.3, rot=rot), ry * 0.2, "#fff0a0", 0.85, clip=clip)
    for k in (-0.5, 0.0, 0.5):
        pts = [(x, k * ry * 1.1 + 0.28 * ry * math.sin((x / rx) * 2.6 + k * 2)) for x in np.linspace(-rx * 0.72, rx * 0.72, 14)]
        s.line(xf(pts, cx, cy, 1, rot), max(0.8, ry * 0.07), "#e9a21c", a=0.9)


def cookie(s, cx, cy, r, tilt=0.0, squash=1.0, rot=0.0, cream="#fff4dc", pbr=None, emboss=True):
    """Dark sandwich cookie with an original embossed 'daisy + dots' pattern."""
    ry = r * squash

    def scal(rr, rry, oy, amp=0.035, n=20):
        t = np.linspace(0, 2 * np.pi, 120, endpoint=False)
        k = 1 + amp * np.cos(n * t)
        return [(cx + rr * k[i] * math.cos(t[i]), cy + oy + rry * k[i] * math.sin(t[i])) for i in range(len(t))]
    dark, mid, lite = "#2a1a13", "#3b261b", "#4f3426"
    if tilt > 0:
        s.poly(scal(r, ry, tilt * r * 2.0), darken(dark, 0.25), pbr)
        s.ell(cx, cy + tilt * r * 1.25, r * 0.97, ry * 0.97, cream, pbr)
        s.ell(cx, cy + tilt * r * 0.7, r * 0.97, ry * 0.97, lighten(cream, 0.5), pbr)
    top = scal(r, ry, 0)
    s.poly(top, dark, pbr)
    clip = _clip_poly(top)
    s.soft(lambda m: m.ell(cx - r * 0.3, cy - ry * 0.35, r * 0.6, ry * 0.5), r * 0.25, lite, 0.75, clip=clip)
    if emboss:
        s.poly(ellipse_pts(cx, cy, r * 0.86, ry * 0.86, 0, 48), mid, a=0.9)
        s.poly(ellipse_pts(cx, cy, r * 0.8, ry * 0.8, 0, 48), dark)
        s.soft(lambda m: m.ell(cx - r * 0.25, cy - ry * 0.3, r * 0.5, ry * 0.4), r * 0.2, mid, 0.8,
               clip=_clip_ell(cx, cy, r * 0.8, ry * 0.8))
        for i in range(12):
            a = 2 * math.pi * i / 12 + math.radians(rot)
            s.ell(cx + r * 0.63 * math.cos(a), cy + ry * 0.63 * math.sin(a), r * 0.06, ry * 0.06, lite)
        for i in range(6):
            a = 2 * math.pi * i / 6 + math.radians(rot)
            px, py = cx + r * 0.25 * math.cos(a), cy + ry * 0.25 * math.sin(a)
            s.poly(ellipse_pts(px, py, r * 0.17, r * 0.085, math.degrees(a), 16) if squash > 0.95 else
                   [(cx + (x - cx), cy + (y - cy) * squash) for x, y in
                    ellipse_pts(cx + r * 0.25 * math.cos(a), cy + r * 0.25 * math.sin(a), r * 0.17, r * 0.085,
                                math.degrees(a), 16)], lite)
        s.ell(cx, cy, r * 0.09, ry * 0.09, mid)


def cereal_ring(s, cx, cy, r, col="#f3b530", hole=None, pbr=None):
    s.ell(cx + r * 0.06, cy + r * 0.1, r, col=darken(col, 0.22), pbr=pbr)
    s.ell(cx, cy, r, col=col, pbr=pbr)
    s.soft(lambda m: m.ell(cx - r * 0.3, cy - r * 0.35, r * 0.45), r * 0.2, lighten(col, 0.5), 0.8,
           clip=_clip_ell(cx, cy, r))
    s.ell(cx + r * 0.03, cy + r * 0.04, r * 0.4, col=darken(col, 0.3))
    if hole is not None:
        s.ell(cx + r * 0.06, cy + r * 0.08, r * 0.33, col=hole)


def bowl(s, cx, cy, w, body="#ffffff", stripe="#2f7fe0", milk="#fffdf5", ring_col="#f3b530"):
    """Cereal bowl: rim ellipse at cy, body below."""
    rx, ry = w / 2, w * 0.16
    body_pts = ellipse_pts(cx, cy, rx, w * 0.52, 0, 40, 0, 180)
    s.poly(body_pts, body)
    clip = _clip_poly(body_pts)
    s.soft(lambda m: m.ell(cx + rx * 0.5, cy + w * 0.35, rx * 0.7, w * 0.3), w * 0.1, "#b9c8e6", 0.8, clip=clip)
    s.soft(lambda m: m.rect_(cx - rx, cy + w * 0.2, cx + rx, cy + w * 0.3), 0, stripe, 1.0, clip=clip)
    s.soft(lambda m: m.rect_(cx - rx, cy + w * 0.34, cx + rx, cy + w * 0.37), 0, stripe, 1.0, clip=clip)
    s.rrect(cx - w * 0.17, cy + w * 0.49, cx + w * 0.17, cy + w * 0.56, w * 0.02, "#dfe6f4")
    s.ell(cx, cy, rx, ry, "#e6ecf8")
    s.ell(cx, cy + ry * 0.12, rx * 0.93, ry * 0.86, milk)
    rng = np.random.default_rng(5)
    spots = [(-0.6, 0.0), (-0.3, -0.25), (0.05, -0.05), (0.38, -0.22), (0.62, 0.05), (-0.42, 0.3), (-0.05, 0.38),
             (0.3, 0.28), (-0.15, -0.5), (0.15, -0.55), (-0.5, -0.4), (0.52, -0.42), (0.0, -0.85), (-0.3, -0.8),
             (0.3, -0.82)]
    for i, (ox, oy) in enumerate(spots):
        cereal_ring(s, cx + ox * rx * 0.85, cy + oy * ry * 1.1 - ry * 0.15, w * 0.085 * rng.uniform(0.9, 1.1),
                    mix(ring_col, "#e8952a", rng.uniform(0, 0.5)), hole=None)


def milk_splash(s, cx, cy, w, col="#fffdf5", shade="#cfe0f5"):
    """Crown-like splash rising from (cx, cy)."""
    for (ox, hh, ww, lean) in ((-0.42, 0.55, 0.16, -0.25), (-0.16, 0.8, 0.17, -0.08), (0.14, 0.7, 0.16, 0.1),
                               (0.4, 0.5, 0.15, 0.28)):
        x0 = cx + ox * w
        tipx, tipy = x0 + lean * w, cy - hh * w
        pts = bezier((x0 - ww * w, cy), (x0 - ww * w * 0.6, cy - hh * w * 0.6), (tipx - ww * w * 0.5, tipy), (tipx, tipy), 10) + \
              bezier((tipx, tipy), (tipx + ww * w * 0.5, tipy), (x0 + ww * w * 0.6, cy - hh * w * 0.6), (x0 + ww * w, cy), 10)
        s.poly(pts, col)
        s.ell(tipx, tipy, ww * w * 0.55, col=col)
        s.ell(tipx + lean * w * 0.5, tipy - w * 0.14, ww * w * 0.3, col=col)
    s.ell(cx, cy, w * 0.6, w * 0.1, col)


def cracker(s, cx, cy, r, rot=0.0, pbr=None):
    t = np.linspace(0, 2 * np.pi, 96, endpoint=False)

    def scal(rr, ox=0.0, oy=0.0):
        k = 1 + 0.05 * np.cos(14 * t)
        return [(cx + ox + rr * k[i] * math.cos(t[i] + math.radians(rot)), cy + oy + rr * k[i] * math.sin(t[i] + math.radians(rot)))
                for i in range(len(t))]
    s.poly(scal(r, r * 0.05, r * 0.1), "#b97a28", pbr)
    top = scal(r)
    s.poly(top, "#f6c561", pbr)
    clip = _clip_poly(top)
    s.soft(lambda m: m.ell(cx + r * 0.4, cy + r * 0.45, r * 0.8), r * 0.3, "#e19a36", 0.7, clip=clip)
    s.soft(lambda m: m.ell(cx - r * 0.3, cy - r * 0.35, r * 0.45), r * 0.22, "#fff0b8", 0.8, clip=clip)
    for i in range(6):
        a = 2 * math.pi * i / 6 + math.radians(rot)
        s.ell(cx + r * 0.5 * math.cos(a), cy + r * 0.5 * math.sin(a), r * 0.07, col="#b97a28")
    s.ell(cx, cy, r * 0.07, col="#b97a28")


def arrow_up(s, cx, cy, h, col, a=0.85):
    w = h * 0.55
    s.poly([(cx, cy - h / 2), (cx + w / 2, cy - h * 0.08), (cx + w * 0.2, cy - h * 0.08), (cx + w * 0.2, cy + h * 0.36),
            (cx - w * 0.2, cy + h * 0.36), (cx - w * 0.2, cy - h * 0.08), (cx - w / 2, cy - h * 0.08)], col, a=a)
    s.rect_(cx - w * 0.5, cy + h * 0.42, cx + w * 0.5, cy + h * 0.5, col, a=a)


def fragile_glass(s, cx, cy, h, col, a=0.85):
    w = h * 0.5
    s.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w * 0.32, cy - h * 0.02), (cx + w * 0.06, cy + h * 0.06),
            (cx + w * 0.06, cy + h * 0.38), (cx + w * 0.34, cy + h * 0.44), (cx + w * 0.34, cy + h * 0.5),
            (cx - w * 0.34, cy + h * 0.5), (cx - w * 0.34, cy + h * 0.44), (cx - w * 0.06, cy + h * 0.38),
            (cx - w * 0.06, cy + h * 0.06), (cx - w * 0.32, cy - h * 0.02)], col, a=a)


def umbrella(s, cx, cy, h, col, a=0.85):
    w = h * 0.9
    s.poly(ellipse_pts(cx, cy - h * 0.05, w / 2, h * 0.42, 0, 24, 180, 360), col, a=a)
    s.line([(cx, cy - h * 0.05), (cx, cy + h * 0.38)], h * 0.07, col, a=a)
    s.line(ellipse_pts(cx + h * 0.09, cy + h * 0.38, h * 0.09, h * 0.1, 0, 10, 0, 180), h * 0.07, col, a=a)


def gingham(s, x0, y0, x1, y1, col, cell=10.0, white="#fff8f0", pbr=None, seed=3):
    c = np.array(hx(col), dtype=np.float32)
    w = np.array(hx(white), dtype=np.float32)
    half = c * 0.5 + w * 0.5
    rng = np.random.default_rng(seed)

    def fn(X, Y, rgb):
        a = (np.floor((X - x0) / cell) % 2).astype(bool)
        b = (np.floor((Y - y0) / cell) % 2).astype(bool)
        out = np.where((a & b)[..., None], c, np.where((a | b)[..., None], half, w))
        weave = 0.96 + 0.04 * np.sin(X * 3.1) * np.sin(Y * 3.1)
        return out * weave[..., None]
    s.apply(fn, x0, y0, x1, y1)
    if pbr is not None:
        s.rect_(x0, y0, x1, y1, None, pbr)
