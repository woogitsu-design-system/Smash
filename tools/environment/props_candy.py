"""Candy Works props (levels 61-80: a cheerful toy confectionery hall). Same conventions as props.py:
every function returns a Mesh or a dict kind -> Mesh ('s' static, 'g' glass, 'w' cloth) in local space, base on y = 0,
front = +Z, plus optional 'halos' / 'dims'. No text, numerals, logos or brand shapes anywhere (dials have ticks only).
Motion helpers: spin() tags a mesh for shaders/world/env_spin.gdshader, convey() for env_convey.gdshader."""
import math
import numpy as np
from meshkit import *
import props as P

# ------------------------------------------------------------------ palette (pastel, warm; calmer than the products)
MINT = '#62D2BC'
MINT_D = '#2FB5A0'
MINT_L = '#A9E6DA'
PINK = '#F77FA8'
PINK_D = '#EC4F8B'
PINK_L = '#FBB4CB'
CREAM = '#FFF1D8'
BUTTER = '#FFD466'
CORAL = '#EE6B4F'
GOLD = '#F5B93A'
LILAC = '#B79BEA'
SKY = '#63BDEE'
CHOC = '#7A4A32'
WHITE = '#FFF9F2'
BELT = '#7B6A78'
CANDY = ['#F45F7A', '#FFD34F', '#7FD67A', '#6FC7F2', '#FF9F4F', '#C78AF0']
PASTEL = [PINK, BUTTER, MINT, SKY, LILAC, '#FFC49A']


# ------------------------------------------------------------------ motion tags
def spin(mesh, pivot_xy, speed):
    """tag an already placed mesh for env_spin: it turns about the world Z axis through pivot_xy at `speed` rad/s"""
    m = mesh.copy()
    m.uv[:, 0] = pivot_xy[0]
    m.uv[:, 1] = pivot_xy[1]
    m.uv2[:, 0] = speed
    return m


def convey(mesh, phase, hop=0.0):
    """tag a mesh placed at the START of a conveyor run for env_convey (phase 0..1 = where it is at time 0)"""
    m = mesh.copy()
    m.uv[:, 0] = phase
    m.uv[:, 1] = hop
    m.uv2[:, 0] = 0.0
    return m


# ------------------------------------------------------------------ floor + walls
def tile_floor(x0, x1, z0, z1, tile=0.8, colors=('#F4E2C4', '#EFB7A6'), gap=0.014, rough=0.3, pillow=0.05, jit=0.03):
    """glazed checker tiles: one quad per tile, corner normals lean outwards a little (pillowed glaze catches the light)"""
    nx = int(math.ceil((x1 - x0) / tile)); nz = int(math.ceil((z1 - z0) / tile))
    vs = []; ns = []; cs = []; fs = []
    k = 0
    for i in range(nx):
        for j in range(nz):
            xa = x0 + i * tile + gap / 2; xb = min(x0 + (i + 1) * tile, x1) - gap / 2
            za = z0 + j * tile + gap / 2; zb = min(z0 + (j + 1) * tile, z1) - gap / 2
            if xb - xa < 0.05 or zb - za < 0.05:
                continue
            c = jitter(colors[(i + j) % len(colors)], jit, rough + rnd(-0.04, 0.04))
            for (x, z, sx, sz) in ((xa, za, -1, -1), (xb, za, 1, -1), (xb, zb, 1, 1), (xa, zb, -1, 1)):
                vs.append([x, 0.0, z]); ns.append([sx * pillow, 1.0, sz * pillow]); cs.append(c)
            fs += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
            k += 4
    n = np.array(ns); n /= np.linalg.norm(n, axis=1, keepdims=True)
    m = Mesh(np.array(vs), n, fs, np.array(cs))
    return m.fix_winding()


def _quad(p0, p1, p2, p3, n, c):
    m = Mesh(np.array([p0, p1, p2, p3], dtype=np.float64), np.tile(np.asarray(n, dtype=np.float64), (4, 1)), [[0, 1, 2], [0, 2, 3]])
    m.paint(c)
    return m.fix_winding()


def window_wall(x0, x1, h, windows, t=0.45, c=MINT_L, c_reveal=WHITE, frame=WHITE, seg=14, rough=0.85):
    """wall in the plane z = 0 facing +Z with round-arched openings. windows = [(cx, width, sill_y, spring_y)].
    Real holes (the sky shows through), reveals of depth t, a slim frame with a mullion and a transom."""
    parts = []
    cc = col(c, rough)
    wins = sorted(windows)
    x = x0
    for (cx, w, sill, spring) in wins:
        xa, xb = cx - w / 2, cx + w / 2
        if xa > x:
            parts.append(_quad((x, 0, 0), (xa, 0, 0), (xa, h, 0), (x, h, 0), (0, 0, 1), cc))
        parts.append(_quad((xa, 0, 0), (xb, 0, 0), (xb, sill, 0), (xa, sill, 0), (0, 0, 1), cc))
        xs = cx + (w / 2) * np.cos(np.linspace(math.pi, 0, seg + 1))
        ya = spring + (w / 2) * np.sin(np.linspace(math.pi, 0, seg + 1))
        Pg = np.zeros((seg + 1, 2, 3))
        Pg[:, 0, 0] = xs; Pg[:, 0, 1] = ya
        Pg[:, 1, 0] = xs; Pg[:, 1, 1] = h
        parts.append(surface(Pg, c=cc, hint=(0, 0, 1)))
        # reveals: sill, jambs, arch soffit
        rc = col(c_reveal, rough)
        parts.append(_quad((xa, sill, -t), (xb, sill, -t), (xb, sill, 0), (xa, sill, 0), (0, 1, 0), rc))
        parts.append(_quad((xa, sill, -t), (xa, sill, 0), (xa, spring, 0), (xa, spring, -t), (1, 0, 0), rc * np.array([0.93, 0.93, 0.95, 1])))
        parts.append(_quad((xb, sill, 0), (xb, sill, -t), (xb, spring, -t), (xb, spring, 0), (-1, 0, 0), rc * np.array([0.9, 0.9, 0.93, 1])))
        Sg = np.zeros((seg + 1, 2, 3))
        Sg[:, 0, 0] = xs; Sg[:, 0, 1] = ya; Sg[:, 0, 2] = 0
        Sg[:, 1, 0] = xs; Sg[:, 1, 1] = ya; Sg[:, 1, 2] = -t
        sf = surface(Sg, c=rc * np.array([0.86, 0.86, 0.9, 1]), outward_from=(cx, spring + w, -t / 2))
        sf.n = -sf.n
        parts.append(sf.fix_winding())
        # frame: arch ring, mullion, transom, sill board
        fc = col(frame, 0.5)
        ring = np.stack([xs, ya, np.full_like(xs, 0.03)], axis=1)
        parts.append(tube(np.concatenate([[[xa, sill, 0.03]], ring, [[xb, sill, 0.03]]]), 0.07, 5, c=fc))
        parts.append(tube(np.array([[cx, sill, -t / 2], [cx, spring + w / 2, -t / 2]]), 0.05, 4, c=fc, caps=False))
        parts.append(tube(np.array([[xa, spring, -t / 2], [xb, spring, -t / 2]]), 0.05, 4, c=fc, caps=False))
        parts.append(rbox(w + 0.3, 0.12, 0.22, 0.03).paint(fc).move(cx, sill - 0.12, 0.08))
        x = xb
    if x < x1:
        parts.append(_quad((x, 0, 0), (x1, 0, 0), (x1, h, 0), (x, h, 0), (0, 0, 1), cc))
    m = Mesh.merge(parts)
    m.shade(lambda v: 0.8 + 0.2 * np.clip(v[:, 1] / 6.0, 0, 1))
    return m


def wainscot(x0, x1, h=1.5, stripe=0.55, c_a=CREAM, c_b=PINK_L, rail=PINK, rough=0.7):
    """low candy-striped dado in the plane z = 0 (facing +Z) with a skirting board and a rail on top"""
    parts = []
    n = max(1, int(round((x1 - x0) / stripe)))
    sw = (x1 - x0) / n
    for i in range(n):
        xa = x0 + i * sw
        parts.append(_quad((xa, 0.16, 0.02), (xa + sw, 0.16, 0.02), (xa + sw, h, 0.02), (xa, h, 0.02), (0, 0, 1), col(c_a if i % 2 == 0 else c_b, rough)))
    L = x1 - x0
    parts.append(rbox(L, 0.16, 0.08, 0.02).paint(col(mixc(rail, '#FFFFFF', 0.2), 0.6)).move((x0 + x1) / 2, 0, 0.04))
    parts.append(rbox(L, 0.1, 0.1, 0.03).paint(col(rail, 0.5)).move((x0 + x1) / 2, h, 0.05))
    return Mesh.merge(parts)


# ------------------------------------------------------------------ lollipop
def lollipop_disc(R=0.55, c_a=PINK_D, c_b=WHITE, arms=4, twist=3.4, thick=0.2, nu=9, nv=3):
    """swirl lollipop head in the XY plane, centred on the origin, front = +Z: `arms` pairs of spiral wedges, each one
    colour (crisp stripes). Only the front and the rim are modelled (it always faces the camera)."""
    parts = []
    T = R * thick
    u = np.linspace(0.04, 1.0, nu)
    for k in range(arms * 2):
        v = np.linspace(k, k + 1, nv + 1) * (math.pi / arms)
        U, V = np.meshgrid(u, v, indexing='ij')
        th = V + twist * U
        Pg = np.stack([R * U * np.cos(th), R * U * np.sin(th), T * np.sqrt(np.clip(1 - U ** 4, 0, 1))], axis=2)
        s = surface(Pg, hint=(0, 0, 1))
        s.paint(col(c_a if k % 2 == 0 else c_b, 0.22))
        parts.append(s)
    parts.append(sphere(R * 0.07, 8, 4, c=col(c_b, 0.22)).move(0, 0, T * 0.98))
    m = Mesh.merge(parts)
    m.shade(lambda q: 0.9 + 0.1 * np.clip(q[:, 1] / R * 0.5 + 0.5, 0, 1))
    return m.fix_winding()


def lollipop_stick(h, r=0.045, c=WHITE):
    m = cyl(r, h, 8, 0.01, c=col(c, 0.5))
    m.grad_y(0.86, 1.0)
    base = lathe([(0, 0), (r * 4.2, 0), (r * 4.2, 0.03), (r * 3.2, 0.09), (r * 1.3, 0.14), (0, 0.14)], 14, c=col(GOLD, 0.35))
    return m + base


# ------------------------------------------------------------------ gears
def gear(R=0.4, teeth=10, thick=0.1, c=GOLD, hub=CORAL, phase=0.0):
    """toy gear in the XY plane (axis Z), centred on the origin; phase in tooth pitches"""
    pts = []
    ri = R * 0.8
    for i in range(teeth):
        a0 = (i + phase) * 2 * math.pi / teeth
        da = 2 * math.pi / teeth
        for (f, r) in ((0.0, ri), (0.14, R), (0.42, R), (0.56, ri)):
            a = a0 + f * da
            pts.append((r * math.cos(a), r * math.sin(a)))
    m = prism(np.array(pts), thick, c=col(c, 0.32))
    hubm = cyl(R * 0.3, thick * 1.5, 12, 0.02, c=col(hub, 0.3)).rx(90).move(0, 0, -thick * 0.25)
    cap = sphere(R * 0.12, 8, 4, c=col(WHITE, 0.3)).move(0, 0, thick * 1.2)
    holes = []
    for i in range(5):
        a = (i + phase * 0.0) * 2 * math.pi / 5 + 0.3
        holes.append(cyl(R * 0.13, 0.012, 8, 0.0, c=col(mixc(c, '#5A3A1A', 0.55), 0.6)).rx(90).move(R * 0.53 * math.cos(a), R * 0.53 * math.sin(a), thick / 2))
    return Mesh.merge([m, hubm, cap] + holes).fix_winding()


# ------------------------------------------------------------------ candy-striped pipes
def candy_pipe(path, r=0.11, c_a=PINK_D, c_b=WHITE, band=0.3, joint=GOLD, seg=10):
    """pipe along a polyline with alternating colour rings (candy cane), ball joints at the bends, flanges at both ends"""
    Pp = np.asarray(path, dtype=np.float64)
    parts = []
    k = 0
    for a, b in zip(Pp[:-1], Pp[1:]):
        L = float(np.linalg.norm(b - a))
        n = max(1, int(round(L / band)))
        for i in range(n):
            p0 = a + (b - a) * (i / n); p1 = a + (b - a) * ((i + 1) / n)
            parts.append(tube(np.array([p0, p1]), r, seg, c=col(c_a if k % 2 == 0 else c_b, 0.3), caps=False))
            k += 1
    for p in Pp[1:-1]:
        parts.append(sphere(r * 1.35, 10, 6, c=col(joint, 0.3)).move(*p))
    for (p, q) in ((Pp[0], Pp[1]), (Pp[-1], Pp[-2])):
        d = (q - p) / max(np.linalg.norm(q - p), 1e-9)
        parts.append(tube(np.array([p, p + d * 0.07]), r * 1.4, seg, c=col(joint, 0.3)))
    return Mesh.merge(parts)


# ------------------------------------------------------------------ sweets (base on y = 0, centred; ~150-450 tris)
def sw_donut(r=0.2, icing=PINK, dough='#E2A55C'):
    R = r * 0.64; rr = r * 0.36
    d = torus(R, rr, 14, 7, c=col(dough, 0.6))
    ang = np.linspace(0, 2 * math.pi, 15)
    ic = tube(np.stack([R * np.cos(ang), np.full_like(ang, rr * 0.3), R * np.sin(ang)], axis=1), rr * 0.86 * (1 + 0.1 * np.sin(ang * 5)), 6,
              c=col(icing, 0.28), caps=False, closed=True)
    parts = [d, ic]
    for i in range(7):
        a = rnd(0, 2 * math.pi)
        parts.append(rbox(0.016, 0.016, 0.055, 0.0, center_y=True).paint(col(CANDY[i % 6], 0.4)).ry(rnd(0, 180))
                     .move(R * math.cos(a), rr * 1.12, R * math.sin(a)))
    return Mesh.merge(parts).move(0, rr, 0).fix_winding()


def sw_cupcake(r=0.17, cup=SKY, frost=PINK_L, cherry='#E5463E'):
    h = r * 1.0
    parts = [lathe([(0, 0), (r * 0.7, 0), (r * 0.7, 0), (r, h), (r * 0.9, h), (0, h)], 12, c=col(cup, 0.55))]
    y = h
    for (k, rr) in enumerate((1.12, 0.86, 0.56)):
        hh = r * 0.42
        parts.append(lathe([(0, y - 0.01), (r * rr * 0.9, y), (r * rr, y + hh * 0.5), (r * rr * 0.6, y + hh), (0, y + hh)], 12, c=col(frost, 0.35)))
        y += hh * 0.8
    parts.append(sphere(r * 0.24, 8, 5, c=col(cherry, 0.2)).move(0, y + r * 0.2, 0))
    return Mesh.merge(parts).fix_winding()


def sw_candy(L=0.42, c=MINT_D, wrap=WHITE):
    rb = L * 0.24
    body = sphere(1.0, 10, 6, c=col(c, 0.25))
    body.v *= np.array([L * 0.3, rb, rb]); body.recalc_normals()
    parts = [body]
    for s in (-1, 1):
        fan = lathe([(rb * 0.16, 0), (rb * 0.22, L * 0.05), (rb * 0.85, L * 0.2), (rb * 0.8, L * 0.2), (0, L * 0.06)], 9, c=col(wrap, 0.4))
        fan.rz(-90 * s).move(s * L * 0.27, 0, 0)
        parts.append(fan)
    band = torus(rb * 1.0, rb * 0.09, 10, 4, c=col(wrap, 0.3)).rz(90)
    parts.append(band)
    return Mesh.merge(parts).move(0, rb, 0).fix_winding()


def sw_macaron(r=0.18, c=LILAC, cream=WHITE):
    parts = []
    for s in (0, 1):
        dome = lathe([(0, 0), (r * 0.96, 0), (r, r * 0.12), (r * 0.9, r * 0.3), (r * 0.5, r * 0.42), (0, r * 0.45)], 12, c=col(c, 0.5))
        if s == 0:
            dome.apply(np.diag([1.0, -1.0, 1.0])).move(0, r * 0.45, 0)
        else:
            dome.move(0, r * 0.62, 0)
        parts.append(dome)
    parts.append(cyl(r * 0.9, r * 0.2, 12, 0.02, c=col(cream, 0.45)).move(0, r * 0.44, 0))
    return Mesh.merge(parts).fix_winding()


def sw_choc(w=0.36, d=0.24, h=0.07, c=CHOC):
    parts = [rbox(w, h * 0.6, d, 0.012).paint(col(c, 0.3))]
    for i in range(3):
        for j in range(2):
            parts.append(rbox(w / 3 - 0.02, h * 0.5, d / 2 - 0.02, 0.012).paint(col(mixc(c, '#B07A52', 0.25), 0.25))
                         .move((i - 1) * w / 3, h * 0.5, (j - 0.5) * d / 2))
    return Mesh.merge(parts).fix_winding()


def sw_swirl(r=0.19, c_a=CORAL, c_b=WHITE):
    """flat swirl candy lying on the belt"""
    return lollipop_disc(r, c_a, c_b, arms=3, twist=2.6, thick=0.3, nu=6, nv=2).rx(-90)


def sweet(i):
    """i-th sweet of an endless, mixed assortment"""
    k = i % 6
    if k == 0:
        return sw_donut(0.21, icing=(PINK, WHITE, '#B9E6A8')[(i // 6) % 3])
    if k == 1:
        return sw_cupcake(0.17, cup=(SKY, BUTTER, MINT)[(i // 6) % 3], frost=(PINK_L, WHITE, PINK)[(i // 6) % 3])
    if k == 2:
        return sw_candy(0.44, c=(MINT_D, PINK_D, '#FFC94F')[(i // 6) % 3]).ry(rnd(-25, 25))
    if k == 3:
        return sw_macaron(0.18, c=(LILAC, PINK, MINT)[(i // 6) % 3])
    if k == 4:
        return sw_swirl(0.19, (CORAL, MINT_D, PINK_D)[(i // 6) % 3])
    return sw_choc().ry(rnd(-20, 20))


# ------------------------------------------------------------------ conveyor
def conveyor(L, w=0.8, h=0.9, frame=MINT_D, belt=BELT, leg_step=1.5):
    """belt along +X from x = 0 to L, centred on z = 0, top of the belt at y = h"""
    parts = [rbox(L, 0.09, w, 0.0).paint(col(belt, 0.62)).move(L / 2, h - 0.09, 0)]
    for sz in (-1, 1):
        parts.append(rbox(L, 0.16, 0.07, 0.02).paint(col(frame, 0.4)).move(L / 2, h - 0.1, sz * (w / 2 + 0.035)))
        parts.append(rbox(L, 0.035, 0.035, 0.012).paint(col(GOLD, 0.3)).move(L / 2, h + 0.1, sz * (w / 2 + 0.035)))
    n = max(2, int(round(L / leg_step)) + 1)
    for i in range(n):
        x = 0.12 + (L - 0.24) * i / (n - 1)
        for sz in (-1, 1):
            parts.append(rbox(0.09, h - 0.1, 0.09, 0.02).paint(col(frame, 0.45)).move(x, 0, sz * (w / 2 - 0.02)))
            parts.append(tube(np.array([[x, h + 0.02, sz * (w / 2 + 0.035)], [x, h + 0.1, sz * (w / 2 + 0.035)]]), 0.014, 4, c=col(GOLD, 0.3), caps=False))
        parts.append(rbox(0.07, 0.07, w, 0.02).paint(col(frame, 0.45)).move(x, 0.22, 0))
        parts.append(rbox(0.2, 0.05, w + 0.2, 0.02).paint(col(mixc(frame, '#FFFFFF', 0.25), 0.45)).move(x, 0, 0))
    m = Mesh.merge(parts)
    return {'s': m, 'decals': [(L / 2, 0, L + 0.5, w + 0.7, 0, 0.45)]}


def cleat(w=0.8):
    return rbox(0.045, 0.02, w - 0.08, 0.0).paint(col(mixc(BELT, '#FFFFFF', 0.28), 0.55))


# ------------------------------------------------------------------ machines
def _dark_arch(w, h, c='#3A2A36'):
    """dark opening (a flat arch polygon in the XY plane facing +Z, base on y = 0)"""
    a = np.linspace(0, math.pi, 9)
    pts = [[w / 2, 0, 0]] + [[w / 2 * math.cos(t), h - w / 2 + w / 2 * math.sin(t), 0] for t in a] + [[-w / 2, 0, 0]]
    return poly(np.array(pts), (0, 0, 1), c=col(c, 0.9))


def gauge(r=0.22, needle_deg=35.0):
    """round dial facing +Z: cream face, gold rim, tick marks (no numerals), red needle"""
    parts = [cyl(r, 0.04, 16, 0.008, c=col(CREAM, 0.4)).rx(90), torus(r, r * 0.13, 16, 5, c=col(GOLD, 0.3)).rx(90).move(0, 0, 0.03)]
    for i in range(7):
        a = math.radians(210 - i * 40)
        parts.append(rbox(0.018, r * 0.2, 0.01, 0.0, center_y=True).paint(col('#6A5560', 0.6)).rz(math.degrees(a) - 90)
                     .move(r * 0.72 * math.cos(a), r * 0.72 * math.sin(a), 0.045))
    nd = rbox(0.026, r * 0.75, 0.012, 0.004).paint(col('#E5463E', 0.35)).rz(-needle_deg).move(0, 0, 0.055)
    parts += [nd, sphere(r * 0.12, 8, 4, c=col(GOLD, 0.3)).move(0, 0, 0.05)]
    return Mesh.merge(parts).fix_winding()


def gumball_dome(R=0.7, n=70, colors=CANDY):
    """glass globe full of gumballs, base ring at y = 0 (the globe's centre is at y = R * 0.82)"""
    yc = R * 0.82
    glass = lathe([(R * math.sin(math.radians(t)), yc + R * math.cos(math.radians(t))) for t in (145, 125, 105, 85, 65, 45, 25, 10, 0.5)], 18)
    balls = []
    rb = R * 0.15
    tries = 0
    pts = []
    while len(pts) < n and tries < 4000:
        tries += 1
        p = np.array([rnd(-1, 1), rnd(-0.8, 0.35), rnd(-1, 1)]) * (R - rb * 1.15)
        if np.linalg.norm(p) > R - rb * 1.15:
            continue
        if any(np.linalg.norm(p - q) < rb * 1.55 for q in pts):
            continue
        pts.append(p)
    for i, p in enumerate(pts):
        balls.append(sphere(rb, 7, 4, c=jitter(colors[i % len(colors)], 0.04, 0.25)).move(p[0], yc + p[1], p[2]))
    ring = lathe([(R * 0.5, 0), (R * 0.72, 0), (R * 0.72, R * 0.1), (R * 0.6, R * 0.26), (R * 0.5, R * 0.26)], 18, c=col(GOLD, 0.3))
    capm = lathe([(R * 0.3, yc + R * 0.95), (R * 0.32, yc + R * 1.02), (R * 0.12, yc + R * 1.1), (0, yc + R * 1.12)], 12, c=col(CORAL, 0.3))
    knob = sphere(R * 0.09, 8, 5, c=col(GOLD, 0.3)).move(0, yc + R * 1.17, 0)
    return {'s': Mesh.merge(balls + [ring, capm, knob]), 'g': glass, 'dims': dict(top=yc + R * 1.25)}


def candy_machine(w=2.2, h=2.6, d=1.6, body=MINT, trim=CORAL, panel=CREAM):
    """the big pastel sweet-making machine: rounded body on a plinth, cream control panel with a dial and buttons, a
    porthole, a gumball globe on top, an outlet on its right side (+X). Returns anchors in 'dims'."""
    parts = []
    parts.append(rbox(w + 0.16, 0.24, d + 0.16, 0.05).paint(col(trim, 0.45)))
    b = rbox(w, h - 0.2, d, 0.16).paint(col(body, 0.38)).move(0, 0.2, 0)
    b.shade(lambda v: 0.86 + 0.14 * np.clip(v[:, 1] / h, 0, 1))
    parts.append(b)
    parts.append(rbox(w * 0.92, 0.12, d * 0.92, 0.05).paint(col(panel, 0.4)).move(0, h - 0.03, 0))
    zf = d / 2
    # control panel (left half of the front) with dial + buttons
    parts.append(rbox(w * 0.42, h * 0.52, 0.05, 0.02).paint(col(panel, 0.45)).move(-w * 0.22, h * 0.3, zf + 0.01))
    parts.append(gauge(0.21, 30).move(-w * 0.22, h * 0.63, zf + 0.05))
    for i, cc in enumerate((CORAL, GOLD, PINK_D)):
        bt = sphere(0.065, 8, 5, c=col(cc, 0.25)).emit(0.35)
        bt.v[:, 2] *= 0.6
        parts.append(bt.move(-w * 0.22 + (i - 1) * 0.2, h * 0.42, zf + 0.05))
    # porthole (right half): gold ring, dark inside with a few sweets showing
    px, py, pr = w * 0.24, h * 0.34, 0.3
    parts.append(torus(pr, 0.055, 18, 6, c=col(GOLD, 0.3)).rx(90).move(px, py, zf + 0.03))
    parts.append(cyl(pr, 0.02, 18, 0.0, c=col('#4A3550', 0.8)).rx(90).move(px, py, zf + 0.005))
    for i in range(7):
        a = rnd(0, 6.28); rr = rnd(0, pr * 0.62)
        parts.append(sphere(0.07, 6, 4, c=col(CANDY[i % 6], 0.3)).move(px + rr * math.cos(a), py - pr * 0.25 + rr * math.sin(a) * 0.6, zf + 0.03))
    glass = cyl(pr * 0.98, 0.02, 18, 0.0).rx(90).move(px, py, zf + 0.07)
    # pastel stripe band + rivets
    parts.append(rbox(w + 0.02, 0.1, d + 0.02, 0.03).paint(col(PINK, 0.4)).move(0, h * 0.9, 0))
    for i in range(9):
        parts.append(sphere(0.028, 6, 3, c=col(GOLD, 0.3)).move(-w / 2 + 0.14 + i * (w - 0.28) / 8, h * 0.9 + 0.05, zf + 0.01))
    # outlet on the right side: hood + dark opening (sweets come out here onto the belt)
    oh = 1.42
    hood = rbox(0.34, 0.74, 1.04, 0.06).paint(col(trim, 0.42)).move(w / 2 + 0.12, 0.88, 0)
    parts.append(hood)
    parts.append(_dark_arch(0.82, 0.56).ry(90).move(w / 2 + 0.295, 0.9, 0))
    dome = gumball_dome(0.68, 64)
    top = h + 0.09
    parts.append(dome['s'].copy().move(-w * 0.1, top, 0))
    g = Mesh.merge([glass, dome['g'].copy().move(-w * 0.1, top, 0)])
    return {'s': Mesh.merge(parts), 'g': g, 'decals': [(0, 0, w + 0.9, d + 0.9, 0, 0.55)],
            'dims': dict(w=w, h=h, d=d, zf=zf, top=top, dome_top=top + dome['dims']['top'], outlet_y=oh,
                         gear_a=(w * 0.24, h * 0.7), pipe=(w * 0.34, top))}


def icing_drips(L, drop=0.3, n=None, c=PINK, t=0.06):
    """band of icing that runs along +X (x = 0..L) in the plane z = 0 facing +Z, top at y = 0, with round drips"""
    n = n or max(3, int(round(L / 0.42)))
    sw = L / n
    r = sw * 0.33
    drips = []
    for i in range(n):
        dl = drop * (0.55 + 0.45 * ((i * 7) % 5) / 4.0)
        cx = (i + 0.5) * sw
        drips.append(tube(np.array([[cx, -drop * 0.3, 0], [cx, -dl, 0]]), r, 8, c=col(c, 0.28)))
        drips.append(sphere(r, 8, 5, c=col(c, 0.28)).move(cx, -dl, 0))
    dm = Mesh.merge(drips)
    dm.apply(np.diag([1.0, 1.0, min(1.0, t / (2 * r))]))
    band = rbox(L, drop * 0.45, t, 0.02).paint(col(c, 0.28)).move(L / 2, -drop * 0.45, 0)
    return Mesh.merge([band, dm]).fix_winding()


def glaze_tunnel(L=2.6, h=1.75, d=1.5, c=BUTTER, icing=PINK, belt_y=0.9):
    """long low housing the belt runs through (centred on x = 0): calm cream box with a round top, pink icing dripping
    over the front edge, three warm portholes, dark arches where the belt goes in and out"""
    parts = []
    parts.append(rbox(L + 0.12, 0.2, d + 0.12, 0.04).paint(col(CORAL, 0.45)))
    b = rbox(L, h - 0.2, d, 0.2).paint(col(c, 0.42)).move(0, 0.2, 0)
    b.shade(lambda v: 0.88 + 0.12 * np.clip(v[:, 1] / h, 0, 1))
    parts.append(b)
    parts.append(icing_drips(L - 0.1, 0.34, c=icing).move(-(L - 0.1) / 2, h - 0.02, d / 2 + 0.02))
    parts.append(rbox(L - 0.06, 0.1, d - 0.06, 0.05).paint(col(icing, 0.28)).move(0, h - 0.06, 0))
    for i in (-1, 0, 1):
        x = i * L * 0.3
        parts.append(torus(0.2, 0.04, 14, 5, c=col(GOLD, 0.3)).rx(90).move(x, h * 0.5, d / 2 + 0.02))
        parts.append(cyl(0.2, 0.02, 14, 0.0, c=col('#FFD890', 0.3)).emit(0.75).rx(90).move(x, h * 0.5, d / 2 + 0.006))
    for s in (-1, 1):
        parts.append(_dark_arch(0.86, 0.6).ry(90 * s).move(s * (L / 2 + 0.006), belt_y - 0.02, 0))
    return {'s': Mesh.merge(parts), 'decals': [(0, 0, L + 0.8, d + 0.8, 0, 0.5)]}


def candy_lift(H=4.5, w=1.0, d=1.1, body=SKY, trim=PINK, belt_y=0.9):
    """bucket lift: a low intake housing (the belt enters on its left, -X), two posts with a cream back board, a top
    housing. The trays are separate (lift_tray, env_convey). Returns anchors in 'dims'."""
    parts = []
    hb = 1.62; ht = 0.95        # the intake must be taller than belt + the tallest sweet (they wrap inside it)
    parts.append(rbox(w + 0.14, 0.2, d + 0.14, 0.04).paint(col(CORAL, 0.45)))
    parts.append(rbox(w, hb - 0.2, d, 0.12).paint(col(body, 0.4)).move(0, 0.2, 0))
    parts.append(_dark_arch(0.86, 0.6).ry(-90).move(-w / 2 - 0.006, belt_y - 0.02, 0))
    parts.append(rbox(w * 0.74, 0.02, d * 0.5, 0.0).paint(col('#3A2A36', 0.9)).move(0, hb - 0.012, 0.08))
    parts.append(rbox(w + 0.04, 0.09, d + 0.04, 0.03).paint(col(trim, 0.4)).move(0, hb * 0.62, 0))
    parts.append(gauge(0.16, -20).move(w * 0.2, hb * 0.33, d / 2 + 0.04))
    yt = H - ht
    parts.append(rbox(w, ht, d, 0.14).paint(col(body, 0.4)).move(0, yt, 0))
    parts.append(rbox(w * 0.74, 0.02, d * 0.5, 0.0).paint(col('#3A2A36', 0.9)).move(0, yt - 0.008, 0.08))
    parts.append(icing_drips(w - 0.08, 0.26, n=4, c=WHITE).move(-(w - 0.08) / 2, H - 0.02, d / 2 + 0.02))
    parts.append(rbox(w - 0.05, 0.08, d - 0.05, 0.04).paint(col(WHITE, 0.3)).move(0, H - 0.05, 0))
    bb = rbox(w * 0.86, yt - hb + 0.2, 0.1, 0.03).paint(col(CREAM, 0.5)).move(0, hb - 0.1, -d * 0.3)
    parts.append(bb)
    for sx in (-1, 1):
        parts.append(cyl(0.055, yt - hb + 0.1, 8, 0.0, c=col(GOLD, 0.3)).move(sx * (w / 2 - 0.1), hb - 0.05, d * 0.36))
        parts.append(cyl(0.04, yt - hb + 0.1, 6, 0.0, c=col(mixc(body, '#FFFFFF', 0.3), 0.4)).move(sx * (w / 2 - 0.1), hb - 0.05, -d * 0.22))
    # stripes on the back board (chevrons pointing up, no text)
    for i in range(5):
        y = hb + 0.35 + i * (yt - hb - 0.5) / 4.0
        for sx in (-1, 1):
            parts.append(rbox(0.3, 0.07, 0.02, 0.0, center_y=True).paint(col(PINK_L, 0.5)).rz(28 * sx).move(sx * 0.14, y, -d * 0.3 + 0.055))
    return {'s': Mesh.merge(parts), 'decals': [(0, 0, w + 0.8, d + 0.8, 0, 0.5)],
            'dims': dict(hb=hb, yt=yt, tray_y0=hb - 0.82, tray_y1=yt + 0.25, tray_z=0.08, pipe=(0.0, H))}


def lift_tray(i, w=0.72, d=0.46):
    """one tray of the lift with a sweet on it (modelled at the start of the run)"""
    t = rbox(w, 0.05, d, 0.015).paint(col(GOLD, 0.32))
    lip = rbox(w, 0.07, 0.03, 0.01).paint(col(GOLD, 0.32)).move(0, 0.03, d / 2 - 0.015)
    return Mesh.merge([t, lip, sweet(i).scale(1.3).move(0, 0.05, 0)])


# ------------------------------------------------------------------ lamps, jars, boxes
def pendant_lamp(cord=1.6, r=0.42, c=PINK, glass='#FFD98A', emit=1.5):
    """hanging factory lamp: the hook is the origin; cord, enamel shade (pastel outside, cream inside), warm globe"""
    cc = col(c, 0.3)
    parts = [tube(np.array([[0, 0, 0], [0, -cord, 0]]), 0.014, 5, c=col('#5A4A5A', 0.5), caps=False)]
    y1 = -cord
    shade = lathe([(r, y1 - r * 0.62), (r * 0.97, y1 - r * 0.56), (r * 0.72, y1 - r * 0.28), (r * 0.3, y1 - r * 0.08), (r * 0.14, y1), (0, y1 + 0.01)], 16, c=cc)
    inner = lathe([(r * 0.95, y1 - r * 0.6), (r * 0.68, y1 - r * 0.3), (r * 0.26, y1 - r * 0.1), (0, y1 - r * 0.06)], 16, c=col(CREAM, 0.5))
    inner.n = -inner.n
    inner.fix_winding()
    inner.emit(0.5)
    bulb = sphere(r * 0.3, 10, 6, c=col(glass, 0.3)).emit(emit).move(0, y1 - r * 0.5, 0)
    rim = torus(r, r * 0.04, 16, 4, c=col(GOLD, 0.3)).move(0, y1 - r * 0.62, 0)
    return {'s': Mesh.merge(parts + [shade, inner, bulb, rim]), 'halos': [((0, y1 - r * 0.55, 0), r * 2.6, mixc(glass, '#FF9A3A', 0.35))]}


def gift_box(w=0.5, h=0.4, d=0.5, c=PINK, ribbon=WHITE, bow=True):
    parts = [rbox(w, h, d, 0.025).paint(col(c, 0.5)), rbox(w + 0.03, h * 0.22, d + 0.03, 0.02).paint(col(mixc(c, '#FFFFFF', 0.18), 0.5)).move(0, h * 0.8, 0)]
    rc = col(ribbon, 0.35)
    parts.append(rbox(w * 0.16, h + 0.035, d + 0.04, 0.01).paint(rc).move(0, 0, 0))
    parts.append(rbox(w + 0.04, h + 0.035, d * 0.16, 0.01).paint(rc).move(0, 0, 0))
    if bow:
        for s in (-1, 1):
            lp = torus(w * 0.13, w * 0.045, 10, 5, c=rc).rx(90).rz(30 * s).move(s * w * 0.13, h + 0.04 + w * 0.09, 0)
            parts.append(lp)
        parts.append(sphere(w * 0.07, 8, 5, c=rc).move(0, h + 0.06, 0))
    return {'s': Mesh.merge(parts), 'decals': [(0, 0, w + 0.4, d + 0.4, 0, 0.55)]}


def big_jar(r=0.3, h=0.7, lid=PINK_D, candies=CANDY):
    j = P.candy_jar(r, h, lid=lid, candies=candies)
    j['decals'] = [(0, 0, r * 3.2, r * 3.2, 0, 0.5)]
    return j


def cart(w=1.1, h=0.62, d=0.7, c=MINT, trim=PINK):
    """little pastel display cart (a box on four wheels) for jars and boxes"""
    parts = [rbox(w, h - 0.16, d, 0.05).paint(col(c, 0.45)).move(0, 0.16, 0),
             rbox(w + 0.08, 0.06, d + 0.08, 0.02).paint(col(CREAM, 0.45)).move(0, h - 0.04, 0),
             rbox(w + 0.02, 0.08, d + 0.02, 0.02).paint(col(trim, 0.45)).move(0, 0.3, 0)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(cyl(0.1, 0.06, 10, 0.01, c=col(CORAL, 0.4)).rx(90).move(sx * (w / 2 - 0.16), 0.1, sz * (d / 2 + 0.0) - 0.03 * sz))
    return {'s': Mesh.merge(parts), 'decals': [(0, 0, w + 0.5, d + 0.5, 0, 0.55)], 'dims': dict(top=h + 0.02)}
