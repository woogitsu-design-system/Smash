"""Rooftop Fair props (levels 81-100: a cheerful toy fair on a city rooftop at golden hour). Same conventions as props.py:
every function returns a Mesh or a dict kind -> Mesh ('s' static, 'w' cloth, 'turn' = rides the carousel) in local space,
base on y = 0, front = +Z, plus optional 'bulbs' / 'decals' / 'dims'. No text, numerals, logos or brand shapes anywhere.
Motion helpers: turn() tags a mesh for shaders/world/env_turn.gdshader, tether() tags a balloon for env_swing."""
import math
import numpy as np
from meshkit import *
import props as P
from props_harbor import ellipsoid

# ------------------------------------------------------------------ palette (worlds.json: orange primary, blue accent)
ORANGE = '#F39832'
ORANGE_D = '#E2701F'
BLUE = '#28A8DF'
BLUE_D = '#1B7FBF'
TEAL = '#14A4AF'
RED = '#E54E42'
GOLD = '#F7C34F'
CREAM = '#FFF1D8'
WHITE = '#FFF9F0'
NAVY = '#24476B'
BRICK = '#C8694A'
BRICK_D = '#A9523A'
STONE = '#E9D3B4'
IRON = '#3E4658'
WOOD = '#B57A46'
WOOD_L = '#D9A56A'
GREEN = '#5FAE46'
BALLOONS = ['#E54E42', '#F7C34F', '#28A8DF', '#F39832', '#6EAD46', '#FFF4E2', '#14A4AF']
FAIR = [RED, GOLD, BLUE, ORANGE, TEAL, CREAM]
WARM_WIN = '#FFD27A'


# ------------------------------------------------------------------ motion tags
def turn(mesh, pivot_xz, bob_phase=0.0):
    """tag an already placed mesh for env_turn: it turns about the vertical axis through pivot_xz (world x, z);
    bob_phase != 0 makes it ride up and down as well (carousel horses)"""
    m = mesh.copy()
    m.uv[:, 0] = pivot_xz[0]
    m.uv[:, 1] = pivot_xz[1]
    m.uv2[:, 0] = bob_phase
    return m


def tether(mesh, anchor_y, phase):
    """tag an already placed balloon bunch for env_swing, upside down: the 'drop' is the height above the knot where
    the strings are tied, so the balloons lean to and fro about it. phase as in props.hang()."""
    m = mesh.copy()
    m.uv[:, 0] = np.clip(m.v[:, 1] - anchor_y, 0.0, None)
    m.uv[:, 1] = phase
    m.uv2[:, 0] = 0.0
    return m


def _wedges(profile, n, colors, rough=0.5, seg=2):
    """lathe profile split into n wedges with alternating colours (hard stripe edges: fair canopies, drums)"""
    parts = []
    for i in range(n):
        w = lathe(profile, seg, arc=1.0 / n).ry(360.0 * i / n)
        parts.append(w.paint(col(colors[i % len(colors)], rough)))
    return Mesh.merge(parts)


def _quad(p0, p1, p2, p3, n, c):
    m = Mesh(np.array([p0, p1, p2, p3], dtype=np.float64), np.tile(np.asarray(n, dtype=np.float64), (4, 1)), [[0, 1, 2], [0, 2, 3]])
    m.paint(c)
    return m.fix_winding()


def star(R=0.3, r=None, depth=0.08, c=GOLD, points=5):
    """five-pointed star standing in the XY plane (a shape, not a sign)"""
    r = R * 0.45 if r is None else r
    pts = []
    for i in range(points * 2):
        a = math.pi / 2 + i * math.pi / points
        rr = R if i % 2 == 0 else r
        pts.append([rr * math.cos(a), rr * math.sin(a)])
    P3 = np.array(pts)
    f3 = np.concatenate([P3, np.full((len(P3), 1), depth / 2)], axis=1)
    b3 = np.concatenate([P3, np.full((len(P3), 1), -depth / 2)], axis=1)
    parts = [poly(f3, (0, 0, 1)), poly(b3, (0, 0, -1))]
    k = len(P3)
    for i in range(k):
        j = (i + 1) % k
        e = P3[j] - P3[i]
        nn = np.array([e[1], -e[0], 0.0]); nn /= max(np.linalg.norm(nn), 1e-9)
        q = Mesh(np.array([f3[i], f3[j], b3[j], b3[i]]), np.tile(nn, (4, 1)), [[0, 1, 2], [0, 2, 3]])
        parts.append(q.fix_winding())
    return Mesh.merge(parts).paint(col(c, 0.3))


# ------------------------------------------------------------------ roof: pavers, parapet, chimneys, tank, stair hut
def paver_floor(x0, x1, z0, z1, w=0.9, d=0.45, colors=('#5E93AD', '#4F829C', '#6AA0B8'), gap=0.014, rough=0.34, pillow=0.05, jit=0.03):
    """roof terrace pavers in running bond: one quad per paver, pillowed corner normals (the glaze catches the low sun)"""
    nz = int(math.ceil((z1 - z0) / d))
    vs = []; ns = []; cs = []; fs = []
    k = 0
    for j in range(nz):
        off = (j % 2) * w * 0.5
        nx = int(math.ceil((x1 - x0 + off) / w))
        for i in range(nx):
            xa = max(x0 + i * w - off, x0) + gap / 2; xb = min(x0 + (i + 1) * w - off, x1) - gap / 2
            za = z0 + j * d + gap / 2; zb = min(z0 + (j + 1) * d, z1) - gap / 2
            if xb - xa < 0.05 or zb - za < 0.05:
                continue
            c = jitter(colors[int(rnd(0, len(colors) - 0.001))], jit, rough + rnd(-0.05, 0.05))
            for (x, z, sx, sz) in ((xa, za, -1, -1), (xb, za, 1, -1), (xb, zb, 1, 1), (xa, zb, -1, 1)):
                vs.append([x, 0.0, z]); ns.append([sx * pillow, 1.0, sz * pillow]); cs.append(c)
            fs += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
            k += 4
    n = np.array(ns); n /= np.linalg.norm(n, axis=1, keepdims=True)
    return Mesh(np.array(vs), n, fs, np.array(cs)).fix_winding()


def parapet(L, h=0.92, t=0.34, c=STONE, cap=CREAM, base=BRICK, pier_step=2.6, rail=TEAL):
    """low roof-edge wall along X (centred), inner face at z = +t/2: brick plinth, rendered wall, coping, piers with caps"""
    parts = [rbox(L, 0.22, t + 0.04, 0.02).paint(col(base, 0.7)),
             rbox(L, h - 0.3, t, 0.02).paint(col(c, 0.75)).move(0, 0.2, 0),
             rbox(L + 0.04, 0.12, t + 0.14, 0.035).paint(col(cap, 0.55)).move(0, h - 0.12, 0)]
    parts[1].grad_y(0.84, 1.0, 0.2, h * 0.8)
    n = max(2, int(round(L / pier_step)) + 1)
    for i in range(n):
        x = -L / 2 + i * L / (n - 1)
        parts.append(rbox(0.46, h + 0.1, t + 0.12, 0.03).paint(col(c, 0.72)).move(x, 0, 0))
        parts.append(rbox(0.56, 0.1, t + 0.22, 0.03).paint(col(cap, 0.5)).move(x, h + 0.1, 0))
        parts.append(sphere(0.11, 8, 5, c=col(ORANGE, 0.35)).move(x, h + 0.28, 0))
    if rail:                       # painted safety rail between the piers: the roof edge reads at a glance
        yr = h + 0.46
        parts.append(tube(np.array([[-L / 2, yr, 0], [L / 2, yr, 0]]), 0.035, 6, c=col(rail, 0.35), caps=False))
        parts.append(tube(np.array([[-L / 2, yr - 0.22, 0], [L / 2, yr - 0.22, 0]]), 0.022, 5, c=col(rail, 0.35), caps=False))
        m_ = int(L / 0.65)
        for i in range(m_ + 1):
            x = -L / 2 + i * L / m_
            parts.append(tube(np.array([[x, h - 0.02, 0], [x, yr, 0]]), 0.022, 4, c=col(rail, 0.35), caps=False))
    return Mesh.merge(parts)


def chimney(h=1.9, w=0.62, d=0.5, pots=2, c=BRICK):
    """brick chimney stack: banded shaft, stone cap, clay pots"""
    parts = []
    rows = max(3, int(h / 0.22))
    for i in range(rows):
        y0 = i * h / rows
        b = rbox(w, h / rows - 0.012, d, 0.012).paint(jitter(mixc(c, BRICK_D, 0.25 * (i % 2)), 0.03, 0.8)).move(0, y0, 0)
        parts.append(b)
    parts.append(rbox(w + 0.14, 0.1, d + 0.14, 0.03).paint(col(STONE, 0.6)).move(0, h, 0))
    for i in range(pots):
        x = (i - (pots - 1) / 2) * (w * 0.5)
        parts.append(lathe([(0.1, h + 0.1), (0.085, h + 0.36), (0.1, h + 0.38), (0.1, h + 0.42), (0.07, h + 0.42)], 10, c=col('#D9794F', 0.65)).move(x, 0, 0))
    m = Mesh.merge(parts)
    m.grad_y(0.86, 1.0, 0, h * 0.5)
    return {'s': m, 'decals': [(0, 0, w + 0.5, d + 0.5, 0, 0.55)]}


def water_tank(legs=2.1, r=0.95, h=1.7, wood=WOOD, roof=ORANGE_D, frame=IRON):
    """the classic rooftop water tank: braced legs, a barrel of staves with iron hoops, a conical roof with a ball"""
    parts = []
    s = r * 0.72
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(tube(np.array([[sx * s * 1.12, 0, sz * s * 1.12], [sx * s, legs, sz * s]]), 0.055, 6, c=col(frame, 0.5)))
    for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        for (ya, yb) in ((0.12, legs * 0.95), (legs * 0.95, 0.12)):
            parts.append(tube(np.array([[a[0] * s * 1.1, ya, a[1] * s * 1.1], [b[0] * s * 1.1, yb, b[1] * s * 1.1]]), 0.025, 4, c=col(frame, 0.5), caps=False))
        parts.append(tube(np.array([[a[0] * s, legs * 0.97, a[1] * s], [b[0] * s, legs * 0.97, b[1] * s]]), 0.05, 5, c=col(frame, 0.5), caps=False))
    parts.append(cyl(r * 1.04, 0.1, 18, 0.02, c=col(WOOD_L, 0.65)).move(0, legs, 0))
    y0 = legs + 0.1
    n = 18
    body = _wedges([(0, y0), (r * 0.97, y0), (r, y0 + 0.03), (r * 0.94, y0 + h), (0, y0 + h)], n, (wood, mixc(wood, '#FFFFFF', 0.1), mixc(wood, '#000000', 0.08)), 0.7, seg=1)
    body.grad_y(0.82, 1.0, y0, y0 + h * 0.6)
    parts.append(body)
    for f in (0.14, 0.5, 0.86):
        rr = r * (1.0 - 0.06 * f) + 0.012
        parts.append(torus(rr, 0.022, 20, 4, c=col(frame, 0.4)).move(0, y0 + h * f, 0))
    y1 = y0 + h
    parts.append(lathe([(r * 1.1, y1 - 0.04), (r * 1.12, y1), (0.06, y1 + r * 0.62), (0, y1 + r * 0.64)], 18, c=col(roof, 0.5)))
    parts.append(sphere(0.09, 8, 5, c=col(GOLD, 0.3)).move(0, y1 + r * 0.7, 0))
    # ladder on the front
    for sx in (-1, 1):
        parts.append(tube(np.array([[sx * 0.14, 0, s * 1.14 + 0.04], [sx * 0.14, y1 - 0.1, r + 0.05]]), 0.018, 4, c=col(frame, 0.5), caps=False))
    return {'s': Mesh.merge(parts), 'decals': [(0, 0, r * 3.0, r * 3.0, 0, 0.5)], 'dims': dict(top=y1 + r * 0.7)}


def stair_hut(w=2.3, h=2.5, d=1.8, wall=STONE, door=TEAL, roof=ORANGE_D):
    """roof-access hut: rendered box, lean-to roof, a door with a round window, a small striped canopy, a wall lamp"""
    parts = [rbox(w, h, d, 0.04).paint(col(wall, 0.75)), rbox(w + 0.06, 0.24, d + 0.06, 0.02).paint(col(BRICK, 0.7))]
    parts[0].grad_y(0.82, 1.0, 0, h * 0.7)
    rf = prism([(-d / 2 - 0.18, 0), (d / 2 + 0.22, 0), (d / 2 + 0.22, 0.12), (-d / 2 - 0.18, 0.5)], w + 0.3).paint(col(roof, 0.55)).ry(-90).move(0, h, 0)
    parts.append(rf)
    dz = d / 2
    parts.append(rbox(0.92, 1.86, 0.06, 0.02).paint(col(CREAM, 0.5)).move(-0.4, 0.06, dz))
    parts.append(rbox(0.78, 1.74, 0.06, 0.02).paint(col(door, 0.42)).move(-0.4, 0.1, dz + 0.02))
    parts.append(cyl(0.2, 0.05, 14, 0.01, c=col(CREAM, 0.4)).rx(90).move(-0.4, 1.4, dz + 0.04))
    parts.append(cyl(0.15, 0.05, 14, 0.01, c=col(WARM_WIN, 0.3)).emit(0.9).rx(90).move(-0.4, 1.4, dz + 0.05))
    parts.append(sphere(0.045, 8, 5, c=col(GOLD, 0.3)).move(-0.1, 0.98, dz + 0.08))
    aw = P.awning(1.3, 0.55, 0.22, 0.0, n_stripes=7, c_a=ORANGE, c_b=WHITE, valance=0.13).move(-0.4, 2.2, dz)
    parts.append(aw)
    # square window with a flower box
    parts.append(rbox(0.62, 0.7, 0.05, 0.02).paint(col(CREAM, 0.5)).move(0.62, 1.05, dz))
    parts.append(rbox(0.5, 0.58, 0.05, 0.01).paint(col(WARM_WIN, 0.3)).emit(0.8).move(0.62, 1.11, dz + 0.012))
    parts.append(rbox(0.04, 0.58, 0.06, 0.0).paint(col(CREAM, 0.5)).move(0.62, 1.11, dz + 0.016))
    parts.append(rbox(0.7, 0.16, 0.2, 0.03).paint(col(BLUE_D, 0.5)).move(0.62, 0.88, dz + 0.1))
    puffs = [((0.62 + dx, 1.08, dz + 0.12), 0.1, c) for (dx, c) in ((-0.22, '#FF7F6A'), (0.0, '#FFD34F'), (0.22, '#FF7F6A'))]
    return {'s': Mesh.merge(parts), 'puffs': puffs, 'decals': [(0, 0.2, w + 0.9, d + 0.9, 0, 0.6)]}


# ------------------------------------------------------------------ carousel
def horse(c=WHITE, saddle=RED, mane=GOLD, L=0.62):
    """toy carousel horse, nose towards +X, hooves near y = 0, pole through the saddle (pole not included)"""
    s = L / 0.62
    cc = col(c, 0.32)
    parts = [ellipsoid(0.3 * s, 0.15 * s, 0.12 * s, 10, 6, c=cc).move(0, 0.42 * s, 0)]
    neck = tube(np.array([[0.2 * s, 0.46 * s, 0], [0.33 * s, 0.7 * s, 0]]), np.array([0.105 * s, 0.075 * s]), 8, c=cc)
    parts.append(neck)
    parts.append(ellipsoid(0.14 * s, 0.075 * s, 0.07 * s, 8, 5, c=cc).rz(-28).move(0.4 * s, 0.72 * s, 0))
    for (x, lean) in ((0.2, 0.12), (-0.2, -0.1)):
        for z in (-0.06, 0.06):
            parts.append(tube(np.array([[x * s, 0.36 * s, z * s], [(x + lean) * s, 0.04 * s, z * s]]), np.array([0.05 * s, 0.035 * s]), 6, c=cc))
            parts.append(sphere(0.042 * s, 6, 4, c=col(mane, 0.35)).move((x + lean) * s, 0.035 * s, z * s))
    parts.append(tube(np.array([[-0.28 * s, 0.46 * s, 0], [-0.4 * s, 0.4 * s, 0], [-0.43 * s, 0.22 * s, 0]]), np.array([0.05, 0.045, 0.02]) * s, 6, c=col(mane, 0.5)))
    parts.append(tube(np.array([[0.2 * s, 0.56 * s, 0], [0.3 * s, 0.78 * s, 0]]), 0.035 * s, 5, c=col(mane, 0.5)).move(-0.05 * s, 0.03 * s, 0))
    for sz in (-1, 1):       # ears
        parts.append(lathe([(0.025 * s, 0), (0, 0.07 * s)], 5, c=cc).move(0.34 * s, 0.77 * s, sz * 0.04 * s))
    sad = ellipsoid(0.14 * s, 0.05 * s, 0.135 * s, 8, 5, c=col(saddle, 0.4)).move(-0.02 * s, 0.55 * s, 0)
    parts.append(sad)
    parts.append(torus(0.125 * s, 0.022 * s, 12, 4, c=col(mane, 0.35)).rx(90).ry(90).scale(1, 1.25, 1).move(0.1 * s, 0.4 * s, 0))
    return Mesh.merge(parts)


def carousel(R=1.35, H=2.35, n_horses=6, c_a=RED, c_b=WHITE, trim=GOLD, base=BLUE):
    """small fair carousel. Returns {'s': the static plinth, 'turn': everything that turns (deck, drum, poles,
    canopy, bulbs), 'horses': [(mesh, phase)] (they also bob), 'bulbs': [...], 'dims': {...}}. Axis = local Y."""
    st = [cyl(R + 0.22, 0.1, 28, 0.03, c=col(mixc(base, '#000000', 0.12), 0.5)),
          _wedges([(R + 0.14, 0.1), (R + 0.14, 0.2), (R + 0.1, 0.22)], 24, (base, CREAM), 0.45, seg=1)]
    tn = [cyl(R + 0.08, 0.07, 28, 0.02, c=col(CREAM, 0.4)).move(0, 0.2, 0),
          _wedges([(0.18, 0.272), (R + 0.02, 0.272), (R + 0.02, 0.274)], 12, ('#FBE3B8', '#F6C98A'), 0.45, seg=2)]
    yd = 0.27                      # deck top
    # centre drum: striped panels, mirrors, gold bands
    dr = R * 0.3
    tn.append(_wedges([(dr, yd), (dr, H)], 12, (c_a, c_b), 0.45, seg=1))
    for y in (yd + 0.06, H * 0.52, H - 0.08):
        tn.append(torus(dr + 0.015, 0.035, 16, 5, c=col(trim, 0.3)).move(0, y, 0))
    for i in range(6):
        a = i * math.pi / 3 + math.pi / 6
        mir = ellipsoid(0.02, 0.22, 0.11, 8, 5, c=col('#FFF3C4', 0.15)).emit(0.55).move(dr + 0.02, yd + (H - yd) * 0.3, 0).ry(math.degrees(a))
        tn.append(mir)
    # canopy: striped cone, deep rim, finial
    yc = H
    tn.append(_wedges([(R + 0.16, yc - 0.02), (R + 0.2, yc + 0.06), (R * 0.55, yc + 0.5), (0.08, yc + 0.92), (0, yc + 0.94)], 12, (c_a, c_b), 0.5, seg=2))
    under = lathe([(dr, yc - 0.02), (R + 0.16, yc - 0.02)], 24, c=col(CREAM, 0.6))
    under.emit(0.35)
    tn.append(under)
    tn.append(_wedges([(R + 0.17, yc - 0.3), (R + 0.2, yc - 0.28), (R + 0.2, yc + 0.06)], 24, (trim, base), 0.4, seg=1))
    # scalloped valance drops under the rim
    for i in range(24):
        a = (i + 0.5) * 2 * math.pi / 24
        sc = sphere(0.085, 6, 4, c=col(c_b if i % 2 else c_a, 0.4)).scale(1.0, 0.75, 0.55).move(R + 0.19, yc - 0.33, 0).ry(-math.degrees(a))
        tn.append(sc)
    tn.append(lathe([(0.1, yc + 0.9), (0.13, yc + 0.98), (0.04, yc + 1.1), (0.03, yc + 1.26)], 10, c=col(trim, 0.3)))
    tn.append(star(0.2, depth=0.07, c=trim).move(0, yc + 1.44, 0))
    bulbs = []
    for i in range(12):
        a = (i + 0.5) * 2 * math.pi / 12
        bulbs.append(((math.cos(a) * (R + 0.23), yc - 0.1, math.sin(a) * (R + 0.23)), 0.085, '#FFD27A'))
    horses = []
    hc = [(WHITE, RED), ('#FFE1A8', BLUE_D), (WHITE, TEAL), ('#F7B6A6', GOLD), (WHITE, ORANGE_D), ('#BFE3F5', RED)]
    for i in range(n_horses):
        a = i * 2 * math.pi / n_horses
        rr = R * 0.72
        px, pz = rr * math.cos(a), rr * math.sin(a)
        tn.append(tube(np.array([[px, yd, pz], [px, yc, pz]]), 0.024, 6, c=col(trim, 0.25), caps=False))
        h = horse(hc[i % len(hc)][0], hc[i % len(hc)][1], trim, 0.6)
        # tangent heading (rides the turn direction), lifted on the pole
        h.ry(-math.degrees(a) - 90).move(px, yd + 0.42, pz)
        horses.append((h, 0.11 + (i * 0.37) % 0.85))
    return {'s': Mesh.merge(st), 'turn': Mesh.merge(tn), 'horses': horses, 'bulbs': bulbs,
            'decals': [(0, 0, R * 2.9, R * 2.9, 0, 0.7)], 'dims': dict(top=yc + 1.64, rim=R + 0.22, canopy=yc)}


# ------------------------------------------------------------------ game stall (tin-can alley)
def can_pyramid(r=0.075, h=0.19, rows=3, colors=FAIR):
    """pyramid of plain painted tins (no labels): the fair's own little snack tower"""
    parts = []
    k = 0
    for row in range(rows):
        n = rows - row
        for i in range(n):
            x = (i - (n - 1) / 2) * (r * 2.08)
            c = colors[k % len(colors)]; k += 1
            can = cyl(r, h, 10, 0.012, c=col(c, 0.3))
            band = lathe([(r + 0.002, h * 0.36), (r + 0.004, h * 0.4), (r + 0.004, h * 0.6), (r + 0.002, h * 0.64)], 10, c=col(WHITE, 0.35))
            parts.append((can + band).move(x, row * h, 0))
    return Mesh.merge(parts)


def bullseye(R=0.3, rings=(RED, WHITE, BLUE_D, WHITE, RED)):
    """round target of plain rings, facing +Z"""
    parts = []
    n = len(rings)
    for i, c in enumerate(rings):
        r1 = R * (n - i) / n
        parts.append(cyl(r1, 0.03 + 0.008 * i, 20, 0.006, c=col(c, 0.5)))
    return Mesh.merge(parts).rx(90)


def game_stall(W=2.5, D=1.5, c_a=RED, c_b=WHITE, body=BLUE, trim=CREAM, post_h=2.3):
    """fair game stall, front = +Z: striped skirt, counter, shelves with tin pyramids and targets, striped awning,
    a row of warm bulbs under the eave and a gold star on the fascia"""
    ch = 0.95
    parts = [rbox(W + 0.1, 0.06, D + 0.1, 0.02).paint(col(trim, 0.6))]
    ns = 9                                             # striped skirt boards
    for i in range(ns):
        x = -W / 2 + (i + 0.5) * W / ns
        b = rbox(W / ns - 0.008, ch - 0.08, 0.08, 0.012).paint(col(c_a if i % 2 == 0 else c_b, 0.5)).move(x, 0.06, D / 2 - 0.04)
        b.grad_y(0.8, 1.0, 0.06, 0.5)
        parts.append(b)
    for sx in (-1, 1):
        sd = rbox(0.08, ch - 0.08, D, 0.012).paint(col(body, 0.5)).move(sx * (W / 2 - 0.04), 0.06, 0)
        sd.grad_y(0.8, 1.0, 0.06, 0.5)
        parts.append(sd)
    parts.append(rbox(W + 0.24, 0.07, 0.6, 0.025).paint(col(CREAM, 0.4)).move(0, ch - 0.02, D / 2 - 0.18))
    parts.append(rbox(W + 0.2, 0.06, 0.1, 0.02).paint(col(GOLD, 0.35)).move(0, ch - 0.07, D / 2 + 0.1))
    # back wall + warm interior + shelves
    back = rbox(W, post_h, 0.07, 0.012).paint(col(body, 0.6)).move(0, 0, -D / 2 + 0.035)
    back.grad_y(0.7, 1.0, 0, 1.4)
    parts.append(back)
    parts.append(rbox(W - 0.24, post_h - ch - 0.2, 0.02, 0.0).paint(col('#FFE0A0', 0.8)).emit(0.6).move(0, ch + 0.08, -D / 2 + 0.085))
    for (y, n_p) in ((ch + 0.12, 3), (ch + 0.78, 2)):
        parts.append(rbox(W - 0.3, 0.045, 0.3, 0.012).paint(col(WOOD_L, 0.6)).move(0, y, -D / 2 + 0.24))
        for i in range(n_p):
            x = (i - (n_p - 1) / 2) * (W - 0.9) / max(n_p - 1, 1) * (1.0 if n_p > 2 else 0.62)
            if y > ch + 0.5:
                parts.append(bullseye(0.21).move(x, y + 0.3, -D / 2 + 0.2))
            else:
                parts.append(can_pyramid(rows=3 if i != 1 else 2, colors=FAIR[i:] + FAIR[:i]).move(x, y + 0.045, -D / 2 + 0.24))
    # toy balls on the counter
    for i, c in enumerate((RED, GOLD, BLUE)):
        parts.append(sphere(0.075, 10, 6, c=col(c, 0.3)).move(-W * 0.34 + i * 0.17, ch + 0.125, D / 2 - 0.08 - 0.05 * (i % 2)))
    # posts + roof
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = rbox(0.1, post_h, 0.1, 0.02).paint(col(trim, 0.5))
            p.grad_y(0.85, 1.0, 0, 0.6)
            parts.append(p.move(sx * (W / 2 - 0.05), 0, sz * (D / 2 - 0.05)))
    parts.append(rbox(W + 0.16, 0.26, D + 0.16, 0.03).paint(col(trim, 0.55)).move(0, post_h, 0))
    parts.append(rbox(W + 0.3, 0.07, D + 0.3, 0.03).paint(col(c_a, 0.5)).move(0, post_h + 0.26, 0))
    parts.append(star(0.19, depth=0.05, c=GOLD).move(0, post_h + 0.5, D / 2 + 0.1))
    nstr = max(7, int(round((W + 0.36) / 0.3)) | 1)
    aw = P.awning(W + 0.36, 1.0, 0.46, post_h + 0.2, n_stripes=nstr, c_a=c_a, c_b=c_b)
    parts.append(aw.move(0, 0, D / 2 + 0.05))
    for sx in (-1, 1):
        parts.append(P.beam_between((sx * (W / 2 + 0.12), post_h - 0.25, D / 2), (sx * (W / 2 + 0.12), post_h - 0.3, D / 2 + 1.0), 0.03, 0.03, '#FFFFFF'))
    # hanging prizes under the eave: plain toy balls and stars on short strings
    for i in range(5):
        x = (i - 2) * (W - 0.5) / 4
        yb = post_h - 0.42 - 0.08 * (i % 2)
        parts.append(tube(np.array([[x, post_h, D / 2 - 0.12], [x, yb, D / 2 - 0.12]]), 0.007, 4, c=col(CREAM, 0.6), caps=False))
        if i % 2 == 0:
            parts.append(sphere(0.1, 10, 6, c=col(FAIR[(i + 2) % 5], 0.3)).move(x, yb - 0.1, D / 2 - 0.12))
        else:
            parts.append(star(0.12, depth=0.05, c=GOLD).move(x, yb - 0.12, D / 2 - 0.12))
    bulbs = [(((i - 3) * (W + 0.2) / 6, post_h + 0.14, D / 2 + 0.12), 0.075, '#FFD27A') for i in range(7)]
    return {'s': Mesh.merge(parts), 'bulbs': bulbs,
            'decals': [(0, 0.1, W + 1.0, D + 1.0, 0, 0.75), (0, D / 2 + 0.55, W + 0.4, 1.0, 0, 0.35)], 'dims': dict(top=post_h + 0.7)}


# ------------------------------------------------------------------ balloons
def balloon(r=0.17, c=RED):
    """toy balloon, the knot at the origin, the body above it"""
    h = r * 2.5
    b = lathe([(0.0, 0.0), (0.02, 0.012), (0.012, 0.03), (r * 0.42, h * 0.22), (r * 0.86, h * 0.45), (r, h * 0.66), (r * 0.84, h * 0.87), (r * 0.45, h * 0.98), (0.0, h)], 12)
    b.paint(col(c, 0.16))
    b.shade(lambda v: 0.86 + 0.14 * np.clip(v[:, 1] / h, 0, 1))
    return b


def balloon_bunch(n=5, h=1.6, spread=0.34, r=0.17, colors=BALLOONS, string_c='#FFF4E2'):
    """bunch of balloons tied at the origin: strings fan out upwards. One mesh (tether() makes it lean about the knot)"""
    parts = []
    for i in range(n):
        a = i * 2.4 + rnd(0, 0.6)
        rad = spread * (0.25 + 0.75 * math.sqrt((i + 0.5) / n))
        top = np.array([rad * math.cos(a), h * (0.72 + 0.28 * ((i * 0.618) % 1.0)), rad * math.sin(a) * 0.8])
        parts.append(tube(np.array([[0, 0, 0], top * 0.5 + np.array([0, -0.05, 0]), top]), 0.006, 3, c=col(string_c, 0.7), caps=False))
        b = balloon(r * rnd(0.9, 1.1), colors[(i * 3 + int(rnd(0, 3))) % len(colors)])
        lean = math.degrees(math.atan2(rad, h)) * 0.8
        b.rz(-lean).ry(-math.degrees(a))
        parts.append(b.move(*top))
    return Mesh.merge(parts)


def weight_drum(r=0.24, h=0.34, c_a=RED, c_b=WHITE):
    """small striped circus drum (balloon weight / foreground prop)"""
    m = _wedges([(r * 0.94, 0.0), (r, 0.03), (r, h - 0.03), (r * 0.94, h), (0, h)], 12, (c_a, c_b), 0.42, seg=1)
    m = m + torus(r, 0.022, 14, 4, c=col(GOLD, 0.3)).move(0, 0.03, 0) + torus(r, 0.022, 14, 4, c=col(GOLD, 0.3)).move(0, h - 0.03, 0)
    return {'s': m, 'decals': [(0, 0, r * 3.4, r * 3.4, 0, 0.55)]}


def ball_crate(w=0.5, h=0.34, d=0.42, c=WOOD_L):
    """open crate of plain toy balls"""
    cr = P.crate(w, h, d, c=c, cross=False)
    parts = []
    k = 0
    for ix in range(3):
        for iz in range(2):
            parts.append(sphere(0.085, 8, 5, c=col(FAIR[k % 5], 0.28)).move((ix - 1) * w * 0.28 + rnd(-0.01, 0.01), h + 0.02 + rnd(0, 0.03), (iz - 0.5) * d * 0.42))
            k += 1
    parts.append(sphere(0.085, 8, 5, c=col(GOLD, 0.28)).move(0.03, h + 0.14, 0.0))
    cr['s'] = cr['s'] + Mesh.merge(parts)
    return cr


def flag_pole(h=4.8, c=CREAM, flag=RED, ball=GOLD):
    """slim fair pole with a ball and a pennant (the pennant goes to the cloth bucket)"""
    s = lathe([(0, 0), (0.13, 0), (0.14, 0.03), (0.07, 0.14), (0.045, 0.2), (0.035, h), (0, h)], 8, c=col(c, 0.45))
    s = s + sphere(0.085, 10, 6, c=col(ball, 0.3)).move(0, h + 0.06, 0)
    pts = np.array([[0.03, h - 0.08, 0], [0.03, h - 0.5, 0], [0.62, h - 0.29, 0]])
    f = poly(pts, (0, 0, 1), c=col(flag, 0.7), double=True, back_mul=0.85)
    f.sway(lambda v: np.clip(v[:, 0] / 0.62, 0, 1) * 0.05)
    return {'s': s, 'w': f.fix_winding(), 'decals': [(0, 0, 0.6, 0.6, 0, 0.5)]}


def umbrella(r=0.9, h=2.1, c_a=ORANGE, c_b=WHITE):
    """terrace parasol (neighbouring roofs)"""
    m = lathe([(0, 0), (0.03, 0), (0.03, h), (0, h)], 5, c=col(CREAM, 0.5))
    m = m + _wedges([(r, h - 0.34), (r * 0.6, h - 0.1), (0.03, h + 0.06), (0, h + 0.06)], 8, (c_a, c_b), 0.6, seg=1)
    return m


# ------------------------------------------------------------------ skyline of toy buildings
def toy_building(w=5.0, h=12.0, d=5.0, wall='#F2B98A', roof_c=ORANGE_D, rows=5, cols=3, lit=0.6, win_h=1.0, top='flat', y_base=-14.0,
                 trim=CREAM, sides=True):
    """toy town block seen from the fair: the roof is at local y = 0 .. the body hangs down to y_base (below the fair's
    parapet line), windows are single emissive quads (lit ones glow warm, the others mirror the evening sky)"""
    parts = []
    body = rbox(w, h - y_base, d, 0.08).paint(col(wall, 0.8)).move(0, y_base, 0)
    body.grad_y(0.62, 1.0, h - 9.0, h)
    parts.append(body)
    parts.append(rbox(w + 0.3, 0.3, d + 0.3, 0.06).paint(col(trim, 0.6)).move(0, h - 0.1, 0))
    if top == 'gable':
        parts.append(prism([(-w * 0.54, 0), (w * 0.54, 0), (0, w * 0.3)], d * 1.04).paint(col(roof_c, 0.6)).move(0, h + 0.2, 0))
    elif top == 'hip':
        parts.append(lathe([(w * 0.76, h + 0.2), (w * 0.2, h + 0.2 + w * 0.4), (0, h + 0.2 + w * 0.4)], 4, c=col(roof_c, 0.6)).ry(45).flat())
    elif top == 'step':
        parts.append(rbox(w * 0.62, 1.6, d * 0.62, 0.06).paint(col(mixc(wall, '#FFFFFF', 0.18), 0.8)).move(0, h + 0.2, 0))
        parts.append(rbox(w * 0.66, 0.2, d * 0.66, 0.05).paint(col(roof_c, 0.6)).move(0, h + 1.8, 0))
    else:
        parts.append(rbox(w - 0.3, 0.12, d - 0.3, 0.02).paint(col(roof_c, 0.7)).move(0, h + 0.18, 0))
    # windows: front (+Z) and both sides
    ww = w / cols * 0.5
    dark = mixc('#35507A', '#F2A56A', 0.18)
    faces = [(0.0, w, d / 2 + 0.012)]
    if sides:
        faces += [(90.0, d, w / 2 + 0.012), (-90.0, d, w / 2 + 0.012)]
    quads = []
    for (ang, fw, off) in faces:
        nc = max(1, int(round(cols * fw / w)))
        for r_ in range(rows):
            yb = h - 0.4 - (r_ + 1) * (win_h + 0.55) + 0.55
            for c_ in range(nc):
                x = (c_ - (nc - 1) / 2) * fw / nc
                on = rnd() < lit
                q = _quad((x - ww / 2, yb, off), (x + ww / 2, yb, off), (x + ww / 2, yb + win_h, off), (x - ww / 2, yb + win_h, off), (0, 0, 1),
                          col(WARM_WIN if on else dark, 0.3))
                if on:
                    q.emit(rnd(1.1, 1.6))
                quads.append(q.ry(ang) if ang else q)
    return Mesh.merge(parts + quads)


def mini_tank(r=0.7, h=1.2, legs=1.0, wood=WOOD, roof=ORANGE_D):
    """cheap far water tank for the skyline roofs"""
    parts = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(tube(np.array([[sx * r * 0.7, 0, sz * r * 0.7], [sx * r * 0.62, legs, sz * r * 0.62]]), 0.06, 4, c=col(IRON, 0.5), caps=False))
    parts.append(lathe([(0, legs), (r, legs), (r * 0.95, legs + h), (0, legs + h)], 10, c=col(wood, 0.7)))
    parts.append(lathe([(r * 1.08, legs + h), (0, legs + h + r * 0.6)], 10, c=col(roof, 0.55)))
    return Mesh.merge(parts)


def mini_chimney(h=1.4, w=0.6):
    return rbox(w, h, w * 0.8, 0.03).paint(col(BRICK, 0.8)) + rbox(w + 0.14, 0.12, w * 0.8 + 0.14, 0.03).paint(col(STONE, 0.6)).move(0, h, 0)
