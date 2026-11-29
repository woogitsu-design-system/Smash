"""Harbor-world props (concept 02): fish-market stall with a neon fish sign, lanterns, ice display, ivy, rope fence,
vegetable stall, fishing boat, lighthouse headland, seagulls, net.  Same conventions as props.py:
every function returns a Mesh or a dict  kind -> Mesh  ('s' static, 'w' wind foliage, 'g' glass) plus optional
'decals' [(x, z, sx, sz, ry, strength)], 'puffs' and 'halos' [(pos, scale, colour)] (additive glow sprites; the layout
script collects them, Kit.put does not know that key).  Local space: base on y = 0, front = +Z."""
import math
import numpy as np
from meshkit import *
import props as P

WOOD = '#B8733C'
WOOD_D = '#8A532C'
WOOD_L = '#D9A163'
WOOD_R = '#A85F34'          # reddish harbour timber
IRON = '#2C303A'
RED = '#E23A36'
WHITE = '#FFF9F0'
NAVY = '#24477A'
BLUE = '#2E6FD2'
NEON_C = '#7FF0FF'
NEON_P = '#FF7FD8'
LANTERN = '#FFB648'
IVY = ['#2F8F3A', '#46A83E', '#63BE48', '#8AD24E', '#3A9A44']


def ellipsoid(rx, ry, rz, seg=10, rings=6, c=None):
    m = sphere(1.0, seg, rings)
    m.scale(rx, ry, rz)
    if c is not None:
        m.paint(c)
    return m


def _stripe_rope(m, freq=70.0, amt=0.16):
    """twisted-rope look: diagonal light/dark bands from the tube uv (u = length, v = around)"""
    f = 1.0 - amt + amt * (0.5 + 0.5 * np.sin(m.uv[:, 0] * freq + m.uv[:, 1] * 2 * math.pi))
    m.c[:, :3] = np.clip(m.c[:, :3] * f[:, None], 0, 1)
    return m


# ------------------------------------------------------------------ rope fence (bollards + sagging rope)
def bollard(h=0.95, r=0.11, c=WOOD, band=IRON, wraps=True):
    b = lathe([(0, 0), (r * 1.12, 0), (r * 1.14, 0.03), (r * 1.02, 0.09), (r, 0.14), (r * 0.97, h - 0.06), (r * 0.9, h - 0.015),
               (r * 0.78, h), (0, h)], 12)
    b.paint(jitter(c, 0.05, 0.66))
    b.uv = np.stack([b.uv[:, 1] * 0.5 + rnd(0, 1), b.uv[:, 0] * 2.2], axis=1); b.uv2[:, 0] = 0.9
    b.grad_y(0.7, 1.0, 0, 0.4)
    top = b.v[:, 1] > h - 0.02
    b.c[top, :3] = np.clip(b.c[top, :3] * 1.12, 0, 1)
    parts = [b]
    parts.append(lathe([(r * 0.985, h - 0.2), (r * 1.02, h - 0.195), (r * 1.02, h - 0.145), (r * 0.985, h - 0.14)], 12, c=col(band, 0.4)))
    if wraps:
        for k in range(3):
            parts.append(_stripe_rope(torus(r + 0.022, 0.026, 14, 5, c=col(P.ROPE, 0.85)).move(0, h - 0.3 - k * 0.048, 0), 40))
    return Mesh.merge(parts)


def rope_fence(p0, p1, h=0.95, spacing=1.6, r=0.11, sag=0.15, rope_r=0.03, c=WOOD, end_posts=(True, True)):
    p0 = np.asarray(p0, dtype=np.float64); p1 = np.asarray(p1, dtype=np.float64)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    n = max(1, int(round(L / spacing)))
    parts = []; decals = []
    ry = h - 0.32
    for i in range(n + 1):
        q = p0 + d * i / n
        if (i == 0 and not end_posts[0]) or (i == n and not end_posts[1]):
            continue
        parts.append(bollard(h * rnd(0.97, 1.03), r, c).move(*q))
        decals.append((q[0], q[2], 0.5, 0.5, 0, 0.5))
    side = np.cross(d / L, [0, 1, 0]) * (r + 0.02)
    for i in range(n):
        a = p0 + d * i / n + np.array([0, ry, 0]) + side
        b = p0 + d * (i + 1) / n + np.array([0, ry, 0]) + side
        path = catenary(a, b, sag * rnd(0.8, 1.2), 11)
        parts.append(_stripe_rope(tube(path, rope_r, 6, c=jitter(P.ROPE, 0.04, 0.85), caps=False)))
    return {'s': Mesh.merge(parts), 'decals': decals}


# ------------------------------------------------------------------ lantern
def lantern(h=0.5, r=0.13, chain=0.25, frame=IRON, glass=LANTERN, emit=1.7):
    """hanging lantern: the hook point is the origin, the chain goes down `chain`, then the lantern body (height h)."""
    fc = col(frame, 0.42)
    parts = [tube(np.array([[0, 0, 0], [0, -chain, 0]]), 0.008, 4, c=fc, caps=False)]
    yt = -chain                      # top of the handle ring
    ring_r = r * 0.42
    parts.append(torus(ring_r, 0.012, 10, 4, c=fc).rx(90).move(0, yt - ring_r, 0))
    y1 = yt - ring_r * 2             # top of the cap
    y0 = y1 - h                      # bottom
    parts.append(lathe([(r * 0.8, y1 - h * 0.29), (r * 1.1, y1 - h * 0.29), (r * 1.08, y1 - h * 0.26), (r * 0.5, y1 - h * 0.1), (r * 0.2, y1 - h * 0.05),
                        (r * 0.16, y1), (0, y1 + 0.005)], 8, c=fc))
    gl = lathe([(r * 0.72, y0 + h * 0.1), (r * 0.9, y0 + h * 0.34), (r * 0.86, y0 + h * 0.58), (r * 0.7, y1 - h * 0.29)], 8)
    gl.paint(col(glass, 0.3)).emit(emit)
    gl.c[:, :3] = np.clip(gl.c[:, :3] * (0.9 + 0.25 * np.clip(1 - np.abs((gl.v[:, 1] - (y0 + h * 0.4)) / (h * 0.3)), 0, 1))[:, None], 0, 1)
    parts.append(gl)
    parts.append(lathe([(0, y0), (r * 0.9, y0), (r * 0.98, y0 + 0.015), (r * 0.98, y0 + h * 0.07), (r * 0.72, y0 + h * 0.1), (0, y0 + h * 0.1)], 8, c=fc))
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        ca, sa = math.cos(a), math.sin(a)
        path = np.array([[r * 0.9 * ca, y0 + h * 0.07, r * 0.9 * sa], [r * 1.02 * ca, y0 + h * 0.36, r * 1.02 * sa],
                         [r * 0.98 * ca, y0 + h * 0.58, r * 0.98 * sa], [r * 0.9 * ca, y1 - h * 0.28, r * 0.9 * sa]])
        parts.append(tube(path, 0.009, 4, c=fc, caps=False))
    parts.append(torus(r * 1.02, 0.008, 10, 4, c=fc).move(0, y0 + h * 0.36, 0))
    return {'s': Mesh.merge(parts), 'halos': [((0, y0 + h * 0.42, 0), h * 1.6, mixc(glass, '#FF8A1E', 0.4))]}


# ------------------------------------------------------------------ neon fish sign (shape only, no text)
def _neon(path, r, c, emit, closed=False):
    P_ = np.asarray(path, dtype=np.float64)
    m = tube(P_, r, 6, caps=not closed, closed=closed)
    m.paint(col(c, 0.25)).emit(emit)
    return m


def neon_fish(w=0.9, r=0.027, c=NEON_C, ring_c=NEON_P, emit=3.0, ring=True):
    """fish outline in the XY plane facing +Z (head to the left), centred on the origin. Returns dict with halos."""
    s = w / 0.9
    z = 0.05 * s
    parts = []
    # body: closed teardrop from the nose, over the back, to the tail joint and back along the belly
    n = 26
    body = []
    for i in range(n + 1):
        t = i / n
        a = math.pi - t * 2 * math.pi           # start at the nose (left), go over the top
        bx = -0.07 + 0.31 * math.cos(a)
        by = 0.15 * math.sin(a) * (1.0 - 0.25 * max(0.0, math.cos(a)))
        body.append([bx * s, by * s, z])
    body = np.array(body)
    parts.append(_neon(body, r * s, c, emit, closed=True))
    # tail fin (open V) joined at the body's right end
    jx = 0.24 * s
    tail = np.array([[jx, 0.0, z], [0.42 * s, 0.15 * s, z], [0.37 * s, 0.0, z], [0.42 * s, -0.15 * s, z], [jx, 0.0, z]])
    parts.append(_neon(tail, r * s, c, emit))
    # gill arc, eye, two little scale arcs, dorsal fin
    ga = np.linspace(-1.0, 1.0, 7)
    parts.append(_neon(np.stack([(-0.2 + 0.05 * np.cos(ga)) * s, 0.1 * np.sin(ga) * s, np.full(7, z)], axis=1), r * 0.8 * s, c, emit))
    ea = np.linspace(0, 2 * math.pi, 9)
    parts.append(_neon(np.stack([(-0.285 + 0.022 * np.cos(ea)) * s, (0.045 + 0.022 * np.sin(ea)) * s, np.full(9, z)], axis=1), r * 0.7 * s, '#FFFFFF', emit, closed=True))
    for cx in (-0.05, 0.08):
        parts.append(_neon(np.stack([(cx + 0.045 * np.cos(ga * 0.9)) * s, 0.07 * np.sin(ga * 0.9) * s, np.full(7, z)], axis=1), r * 0.7 * s, c, emit))
    fa = np.linspace(0, math.pi, 7)
    parts.append(_neon(np.stack([(-0.06 + 0.11 * np.cos(fa)) * s, (0.145 + 0.07 * np.sin(fa)) * s, np.full(7, z)], axis=1), r * 0.8 * s, c, emit))
    halos = []
    hc = mixc(c, '#1FA8FF', 0.55)
    for (hx, hy, hs) in ((-0.2, 0.0, 0.3), (0.02, 0.0, 0.32), (0.3, 0.0, 0.26)):
        halos.append(((hx * s, hy * s, z + 0.04), hs * s, hc))
    if ring:
        ra = np.linspace(0, 2 * math.pi, 37)
        rx_, ry_ = 0.56 * s, 0.3 * s
        parts.append(_neon(np.stack([0.03 * s + rx_ * np.cos(ra), ry_ * np.sin(ra), np.full(37, z)], axis=1), r * 0.85 * s, ring_c, emit * 0.9, closed=True))
        pc = mixc(ring_c, '#FF3FB8', 0.5)
        for a in (0.4, 1.57, 2.75, 3.6, 4.71, 5.9):
            halos.append(((0.03 * s + rx_ * math.cos(a), ry_ * math.sin(a), z + 0.04), 0.2 * s, pc * np.array([0.6, 0.6, 0.6, 1.0])))
    # stand-offs
    for (sx, sy) in ((-0.38, 0.0), (0.24, 0.0), (0.03, 0.3), (0.03, -0.3)):
        parts.append(cyl(0.012 * s, z, 5, 0.001, c=col(IRON, 0.5)).rx(90).move(sx * s, sy * s, 0))
    return {'s': Mesh.merge(parts), 'halos': halos}


# ------------------------------------------------------------------ fish + ice display
def fish(L=0.36, c_back='#2A5796', c_side='#8FB2D6', c_belly='#EEF3F8'):
    """market fish lying on its side: length along X (head at -X), flat in XZ, resting on y = 0"""
    m = sphere(1.0, 8, 6).rz(90)
    x = m.v[:, 0]
    taper = 1.0 - 0.55 * np.clip(x, 0, 1) ** 1.4 - 0.18 * np.clip(-x, 0, 1) ** 2.5
    hh = L * 0.17; th = L * 0.075
    m.v = np.stack([x * L * 0.42, m.v[:, 1] * hh * taper, m.v[:, 2] * th * taper], axis=1)
    m.recalc_normals()
    t = np.clip(m.v[:, 1] / hh * 0.5 + 0.5, 0, 1)
    cb = col(c_back, 0.22); cs = col(c_side, 0.18); cl = col(c_belly, 0.25)
    cc = np.where((t > 0.55)[:, None], cb[None, :] * (1 - (1 - t)[:, None] * 0.0), np.where((t > 0.3)[:, None], cs[None, :], cl[None, :]))
    m.c[:] = cc
    parts = [m]
    tail = np.array([[L * 0.36, 0, 0], [L * 0.52, L * 0.13, 0], [L * 0.47, 0, 0], [L * 0.52, -L * 0.13, 0]])
    parts.append(poly(tail, (0, 0, 1), c=col(mixc(c_back, '#22445F', 0.3), 0.3), double=True, back_mul=0.9))
    fin = np.array([[-L * 0.08, hh * 0.9, 0], [L * 0.1, hh * 1.45, 0], [L * 0.16, hh * 0.72, 0]])
    parts.append(poly(fin, (0, 0, 1), c=col(mixc(c_back, '#22445F', 0.3), 0.3), double=True, back_mul=0.9))
    for sz in (-1, 1):
        parts.append(sphere(L * 0.016, 5, 3, c=col('#1B1F28', 0.15)).move(-L * 0.33, hh * 0.18, sz * th * 0.62))
    f = Mesh.merge(parts)
    f.rx(-90)                  # lay it on its side (old +Y -> +Z ... back away, belly towards the viewer)
    f.move(0, th * 0.9, 0)
    return f


def ice_bed(w, d, h=0.07, nx=14, nz=7):
    xs = np.linspace(-w / 2, w / 2, nx); zs = np.linspace(-d / 2, d / 2, nz)
    Pg = np.zeros((nx, nz, 3))
    Pg[:, :, 0] = xs[:, None]; Pg[:, :, 2] = zs[None, :]
    bump = RNG.uniform(0.35, 1.0, size=(nx, nz))
    edge = np.minimum(1.0, np.minimum(np.minimum(np.arange(nx)[:, None], nx - 1 - np.arange(nx)[:, None]), np.minimum(np.arange(nz)[None, :], nz - 1 - np.arange(nz)[None, :])) * 1.0)
    Pg[:, :, 1] = h * bump * edge
    m = surface(Pg, hint=(0, 1, 0))
    tone = RNG.uniform(0.0, 1.0, len(m.v))
    ca = col('#F4FBFF', 0.2); cb = col('#B9E2F8', 0.16)
    m.c[:] = ca[None, :] * (1 - tone)[:, None] + cb[None, :] * tone[:, None]
    m.emit(0.12)
    return m


def ice_display(w=3.0, d=0.78, tilt=20.0, n_fish=8, wood=WOOD_L):
    """slanted tray of crushed ice with rows of fish. Origin = centre of the tray's back-bottom edge projected on the
    counter; the tray's low (front) edge is at +Z."""
    parts = []
    tray = rbox(w, 0.07, d, 0.015).paint(col('#E9F4FA', 0.35)).move(0, 0, d / 2)
    parts.append(tray)
    for sx in (-1, 1):
        parts.append(rbox(0.05, 0.16, d + 0.04, 0.012).paint(jitter(wood, 0.04, 0.6)).wood(2).move(sx * (w / 2), 0, d / 2))
    parts.append(rbox(w + 0.1, 0.16, 0.05, 0.012).paint(jitter(wood, 0.04, 0.6)).wood(0).move(0, 0, 0))
    parts.append(rbox(w + 0.1, 0.13, 0.05, 0.012).paint(jitter(wood, 0.04, 0.6)).wood(0).move(0, 0, d))
    parts.append(ice_bed(w - 0.06, d - 0.06).move(0, 0.07, d / 2))
    cols = [('#2A5796', '#8FB2D6'), ('#2A7488', '#9CC8CE'), ('#3A4FA2', '#A3ACDE'), ('#234A76', '#8CAACB')]
    nf = max(3, n_fish)
    for i in range(nf):
        cb, cs = cols[i % len(cols)]
        L = min(d * 0.98, rnd(0.56, 0.66))
        x = (i + 0.5) / nf * (w - 0.34) - (w - 0.34) / 2 + rnd(-0.02, 0.02)
        z = d * 0.5 + rnd(-0.03, 0.03)
        parts.append(fish(L, cb, cs).ry(rnd(62, 74)).move(x, 0.115 + rnd(0, 0.015), z))
        if i % 3 == 1:
            parts.append(fish(L * 0.6, cols[(i + 2) % 4][0], cols[(i + 2) % 4][1]).ry(rnd(20, 40)).move(x + 0.12, 0.15, z + d * 0.22))
    # a few lemon wedges / parsley dots for colour
    for i in range(7):
        x = rnd(-w / 2 + 0.15, w / 2 - 0.15); z = rnd(0.08, d - 0.08)
        if i % 2 == 0:
            parts.append(ellipsoid(0.05, 0.04, 0.04, 6, 4, c=col('#F9D53E', 0.4)).ry(rnd(0, 180)).move(x, 0.15, z))
        else:
            parts.append(blob(0.045, 6, 4, 0.3, c=col('#4FA83C', 0.7)).move(x, 0.14, z))
    m = Mesh.merge(parts)
    # glass guard (front + sides) in tray space
    g = [rbox(w + 0.06, 0.26, 0.012, 0.0).move(0, 0.12, d + 0.035)]
    for sx in (-1, 1):
        g.append(rbox(0.012, 0.26, d * 0.5, 0.0).move(sx * (w / 2 + 0.035), 0.12, d * 0.75))
    gm = Mesh.merge(g)
    # tilt about the back edge (front goes down): raise the back so the front sits on the counter
    rise = math.sin(math.radians(tilt)) * d
    for q in (m, gm):
        q.rx(tilt).move(0, rise + 0.02, 0)
    # wedge supports under the tray
    sup = []
    for sx in (-1, 0, 1):
        sup.append(prism([(0, 0), (d * math.cos(math.radians(tilt)), 0), (0, rise)], 0.06).ry(-90).move(sx * (w / 2 - 0.1), 0, 0))
    sm = Mesh.merge(sup); sm.paint(jitter(wood, 0.04, 0.65))
    return {'s': m + sm, 'g': gm}


# ------------------------------------------------------------------ ivy
def ivy_leaf(s=0.26, c='#46A83E'):
    """heart-ish ivy leaf hanging in the XY plane (stem at the origin, tip down), facing +Z, slightly folded"""
    pts = np.array([[0, 0, 0], [0.34, 0.1, 0], [0.5, -0.18, 0], [0.32, -0.58, 0], [0.0, -1.0, 0], [-0.32, -0.58, 0], [-0.5, -0.18, 0], [-0.34, 0.1, 0]]) * s
    m = poly(pts, (0, 0, 1))
    m.v[:, 2] -= 0.28 * np.abs(m.v[:, 0])
    m.v[:, 2] += 0.10 * s * np.sin(np.clip(-m.v[:, 1] / s, 0, 1) * math.pi)
    m.recalc_normals()
    cc = col(c, 0.5)
    m.c[:] = cc
    m.c[:, :3] *= (1.08 - 0.5 * np.abs(m.v[:, 0]) / s)[:, None]
    m.c[:, :3] = np.clip(m.c[:, :3], 0, 1)
    return m.double_sided(0.72)


def ivy(paths, per_m=9.0, size=(0.2, 0.32), spread=0.12, out=(0, 0, 1), colors=IVY, stems=True, droop=(15, 55)):
    """ivy along polylines: leaves hang down, facing roughly `out` (+ random yaw). Returns a wind mesh."""
    parts = []
    out = np.asarray(out, dtype=np.float64)
    yaw0 = math.degrees(math.atan2(out[0], out[2]))
    for path in paths:
        Pp = np.asarray(path, dtype=np.float64)
        seg = np.linalg.norm(Pp[1:] - Pp[:-1], axis=1)
        cum = np.concatenate([[0], np.cumsum(seg)])
        if stems:
            st = tube(Pp, 0.012, 4, c=col('#5A6B2E', 0.8), caps=False)
            st.sway(0.008)
            parts.append(st)
        n = max(1, int(cum[-1] * per_m))
        for i in range(n):
            t = (i + rnd(0.1, 0.9)) / n * cum[-1]
            k = min(int(np.searchsorted(cum, t, side='right')) - 1, len(seg) - 1)
            fr = (t - cum[k]) / max(seg[k], 1e-9)
            p = Pp[k] * (1 - fr) + Pp[k + 1] * fr
            s = rnd(*size)
            lf = ivy_leaf(s, colors[int(RNG.integers(len(colors)))])
            lf.rz(rnd(-35, 35)).rx(-rnd(*droop)).ry(yaw0 + rnd(-55, 55))
            lf.sway(lambda v, s=s: 0.012 + 0.03 * np.clip(-(v[:, 1]) / s, 0, 1.5))
            off = np.array([rnd(-spread, spread), rnd(-spread, spread) * 0.6, rnd(-spread, spread)]) + out * rnd(0.0, 0.08)
            lf.sway(0.02 + rnd(0, 0.02))
            parts.append(lf.move(*(p + off)))
    return Mesh.merge(parts).fix_winding()


# ------------------------------------------------------------------ produce
def produce_pile(w, d, kind='tomato', y=0.0, r=0.07, layers=2):
    cols = {'tomato': '#E8402C', 'lemon': '#FBD536', 'pepper': '#5DAE38', 'pepper_r': '#D93A2A', 'pepper_y': '#F5B62A',
            'orange': '#F6922A', 'apple': '#D8382F', 'lime': '#8CC63F'}
    parts = []
    nx = max(1, int(round(w / (r * 2.0)))); nz = max(1, int(round(d / (r * 2.0))))
    dx = w / nx; dz = d / nz
    for layer in range(layers):
        for i in range(nx - layer):
            for j in range(nz - layer):
                if layer > 0 and rnd() < 0.2:
                    continue
                k = kind if isinstance(kind, str) else kind[int(RNG.integers(len(kind)))]
                x = (i - (nx - layer - 1) / 2) * dx + rnd(-0.008, 0.008)
                z = (j - (nz - layer - 1) / 2) * dz + rnd(-0.008, 0.008)
                yy = y + r + layer * r * 1.5
                c = jitter(cols[k], 0.06, 0.3)
                if k.startswith('pepper'):
                    s = lathe([(0, -1.0), (0.45, -0.95), (0.7, -0.5), (0.86, 0.3), (0.8, 0.75), (0.5, 0.95), (0.12, 0.85), (0, 0.85)], 6).paint(c)
                    s.scale(r * 0.95, r * 1.25, r * 0.95)
                    s = s + cyl(r * 0.12, r * 0.4, 4, 0.002, c=col('#3E7A2A', 0.7)).move(0, r * 1.0, 0)
                    s.rz(rnd(50, 110)).ry(rnd(0, 360))
                elif k == 'lemon':
                    s = sphere(1.0, 7, 4).scale(r * 1.25, r * 0.9, r * 0.9).paint(c).ry(rnd(0, 180))
                else:
                    s = sphere(1.0, 7, 4).scale(r, r * 0.9, r).paint(c)
                    if k == 'tomato' and layer == layers - 1:
                        st = P.star_flower(r * 0.45, '#3E8A2E', '#3E8A2E').move(0, r * 0.88, 0)
                        st.uv2[:, 1] = 0.0
                        s = s + st
                s.shade(lambda v: 0.78 + 0.22 * np.clip(v[:, 1] / r * 0.5 + 0.5, 0, 1))
                parts.append(s.move(x, yy, z))
    return Mesh.merge(parts)


def light_crate(w=0.62, h=0.3, d=0.48, c=WOOD_L):
    """cheap slatted crate (hard-edged boards, ~200 triangles) for stacked market produce"""
    parts = [rbox(w - 0.04, h - 0.05, d - 0.04, 0.0).paint(jitter(mixc(c, '#6B4424', 0.5), 0.03, 0.8)).move(0, 0.01, 0)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(rbox(0.05, h, 0.05, 0.0).paint(jitter(c, 0.05, 0.66)).wood(1).move(sx * (w / 2 - 0.02), 0, sz * (d / 2 - 0.02)))
    n = 2
    sh = h / n - 0.02
    for i in range(n):
        y = i * (h / n) + 0.01
        for sz in (-1, 1):
            parts.append(rbox(w, sh, 0.028, 0.0).paint(jitter(c, 0.06, 0.66)).wood(0).move(0, y, sz * (d / 2)))
        for sx in (-1, 1):
            parts.append(rbox(0.028, sh, d, 0.0).paint(jitter(c, 0.06, 0.66)).wood(2).move(sx * (w / 2), y, 0))
    return Mesh.merge(parts)


def produce_crate(w=0.62, h=0.3, d=0.48, kind='tomato', c=WOOD_L, r=0.078, greens=False):
    """shallow crate filled with produce. Returns {'s', 'w'?}"""
    out = {'s': light_crate(w, h, d, c)}
    if greens:
        ws = []
        n = max(2, int(w / 0.22))
        for i in range(n):
            x = (i - (n - 1) / 2) * (w - 0.12) / n
            ws.append(P.leaf_clump(min(d, w / n) * 0.62, 14, '#4FA83C', '#A6DA55', 0.8).placed((x, h - 0.1, rnd(-0.03, 0.03))))
        out['w'] = Mesh.merge(ws)
    else:
        out['s'] = out['s'] + produce_pile(w - 0.08, d - 0.08, kind, y=h - 0.1, r=r)
    return out


def _tilt(prop, deg, pos):
    """tilt a prop dict about X (front edge down) and move it"""
    out = {}
    for k, m in prop.items():
        if isinstance(m, Mesh):
            out[k] = m.copy().rx(deg).move(*pos)
    return out


def _merge_into(dst, src):
    for k, m in src.items():
        if isinstance(m, Mesh):
            dst[k] = (dst[k] + m) if k in dst else m
        else:
            dst.setdefault(k, [])
            dst[k] = list(dst[k]) + list(m)
    return dst


def veg_rack(w=3.8, d=0.95, h_front=0.55, h_back=1.0, tilt=24.0, wood=WOOD):
    """two-tier slanted market rack with produce crates; back at z = 0, front at z = d"""
    parts = []
    out = {}
    # frame: legs + slanted rails
    nleg = max(2, int(round(w / 1.3)) + 1)
    for i in range(nleg):
        x = -w / 2 + 0.08 + i * (w - 0.16) / (nleg - 1)
        parts.append(rbox(0.08, h_back, 0.08, 0.015).paint(jitter(wood, 0.05, 0.66)).wood(1).move(x, 0, 0.05))
        parts.append(rbox(0.08, h_front, 0.08, 0.015).paint(jitter(wood, 0.05, 0.66)).wood(1).move(x, 0, d - 0.05))
        parts.append(P.beam_between((x, h_back - 0.04, 0.05), (x, h_front - 0.04, d - 0.05), 0.06, 0.06, wood))
        parts.append(P.beam_between((x, 0.18, 0.05), (x, 0.18, d - 0.05), 0.05, 0.05, wood))
    for (zz, yy) in ((0.05, h_back - 0.02), (d - 0.05, h_front - 0.02), (d - 0.05, 0.2)):
        parts.append(P.beam(w, 0.06, 0.07, wood).move(-w / 2, yy, zz))
    out['s'] = Mesh.merge(parts)
    # crates: back row (higher) and front row
    cw = 0.64
    n = max(1, int(w / (cw + 0.06)))
    kinds_back = ['greens', 'tomato', 'lemon', ('pepper', 'pepper_r'), 'greens', 'orange']
    kinds_front = [('pepper', 'pepper', 'tomato'), 'lemon', 'tomato', ('pepper_y', 'pepper_r'), 'lime', 'tomato']
    slope = math.atan2(h_back - h_front, d - 0.1)
    for row, kinds in ((0, kinds_back), (1, kinds_front)):
        for i in range(n):
            x = (i - (n - 1) / 2) * (w / n)
            k = kinds[i % len(kinds)]
            cr = produce_crate(cw, 0.26, 0.42, k if k != 'greens' else 'tomato', greens=(k == 'greens'))
            t = 0.27 if row == 0 else 0.76
            zz = 0.05 + (d - 0.1) * t
            yy = h_back - (h_back - h_front) * t + 0.03
            _merge_into(out, _tilt(cr, tilt, (x + rnd(-0.01, 0.01), yy, zz)))
    out['decals'] = [(0, d / 2, w + 0.5, d + 0.7, 0, 0.6)]
    return out


# ------------------------------------------------------------------ stalls
def _plank_wall(w, h, colors, horizontal=True, plank=0.2, t=0.06, rough=0.7, grain=0.6):
    """wall of planks in the XY plane (centred on x, base y = 0), front face at z = t/2"""
    parts = []
    if horizontal:
        n = max(1, int(round(h / plank)))
        ph = h / n
        for i in range(n):
            b = rbox(w, ph - 0.012, t, 0.012).paint(jitter(colors[i % len(colors)], 0.04, rough)).wood(0, strength=grain)
            parts.append(b.move(0, i * ph + 0.006, 0))
    else:
        n = max(1, int(round(w / plank)))
        pw = w / n
        for i in range(n):
            b = rbox(pw - 0.012, h, t, 0.012).paint(jitter(colors[i % len(colors)], 0.04, rough)).wood(1, strength=grain)
            parts.append(b.move(-w / 2 + (i + 0.5) * pw, 0, 0))
    return Mesh.merge(parts)


def fish_stall(W=3.6, D=1.9, ch=1.3, eave=3.1, top=4.95, sign_w=1.15, sign_x=None,
               c_panel='#5E7FC0', c_panel_l='#86A4DE', c_sign=('#4D4396', '#5A4FAB', '#463B88'),
               c_aw_a=RED, c_aw_b=WHITE, aw_depth=1.45, aw_drop=0.8):
    """Fish-market stall (front = +Z): timber frame, blue-grey counter with a slanted ice display, purple sign gable with
    a neon fish, red/white awning with hanging lanterns, plank roof. Returns prop dict (+ 'halos', 'ivy_anchor')."""
    S = []
    out = {}
    hw = W / 2
    sign_x = (hw - sign_w / 2 - 0.12) if sign_x is None else sign_x
    # plinth
    S.append(rbox(W + 0.2, 0.08, D + 0.2, 0.02).paint(col(WOOD_D, 0.7)).wood(0))
    # counter front + panels
    front = rbox(W - 0.06, ch - 0.14, 0.1, 0.02).paint(col(c_panel, 0.5)).move(0, 0.08, D / 2 - 0.05)
    front.grad_y(0.74, 1.0, 0.08, 0.6)
    S.append(front)
    npan = 4
    pw = (W - 0.36) / npan
    for i in range(npan):
        x = (i - (npan - 1) / 2) * (pw + 0.03)
        S.append(rbox(pw - 0.06, ch - 0.46, 0.04, 0.018).paint(col(c_panel_l, 0.45)).move(x, 0.24, D / 2 + 0.012))
        S.append(rbox(pw - 0.24, ch - 0.64, 0.035, 0.014).paint(col(mixc(c_panel_l, '#FFFFFF', 0.3), 0.45)).move(x, 0.33, D / 2 + 0.03))
    for sx in (-1, 1):
        side = rbox(0.1, ch - 0.14, D - 0.1, 0.02).paint(col(c_panel, 0.5)).move(sx * (hw - 0.05), 0.08, 0)
        side.grad_y(0.74, 1.0, 0.08, 0.6)
        S.append(side)
        S.append(rbox(0.04, ch - 0.46, D - 0.5, 0.018).paint(col(c_panel_l, 0.45)).move(sx * (hw + 0.012), 0.24, 0))
    # counter top (planks)
    S.append(rbox(W + 0.3, 0.09, 0.95, 0.025).paint(jitter(WOOD_L, 0.03, 0.5)).wood(0).move(0, ch - 0.06, D / 2 - 0.35))
    for sx in (-1, 1):
        S.append(rbox(0.36, 0.09, D - 0.3, 0.025).paint(jitter(WOOD_L, 0.03, 0.5)).wood(2).move(sx * (hw - 0.1), ch - 0.06, -0.2))
    # ice display on the counter
    ice = ice_display(W - 0.5, 0.8, 20.0, n_fish=max(4, int((W - 0.5) / 0.3)))
    for k in ('s', 'g'):
        out[k] = ice[k].move(0, ch + 0.03, D / 2 - 0.72)
    # back wall + warm interior + shelves
    back = _plank_wall(W - 0.1, eave, ['#5E3A1E', '#523018', '#684224'], horizontal=False, plank=0.3, t=0.07)
    back.grad_y(0.6, 1.0, 0, 2.4)
    S.append(back.move(0, 0, -D / 2 + 0.04))
    for (sy, sd) in ((ch + 0.75, 0.3), (ch + 1.3, 0.26)):
        S.append(rbox(W - 0.4, 0.045, sd, 0.012).paint(jitter(WOOD, 0.03, 0.6)).wood(0).move(0, sy, -D / 2 + 0.1 + sd / 2))
    shelf_y = ch + 0.795
    n_it = int((W - 0.7) / 0.42)
    for i in range(n_it):
        x = (i - (n_it - 1) / 2) * 0.42
        kind = ('lemon', 'lime', 'orange', 'tomato')[i % 4]
        b = rbox(0.34, 0.14, 0.24, 0.02).paint(jitter(WOOD_L, 0.05, 0.6)).wood(0).move(x, shelf_y, -D / 2 + 0.26)
        S.append(b)
        S.append(produce_pile(0.3, 0.2, kind, y=shelf_y + 0.08, r=0.05, layers=2).move(x, 0, -D / 2 + 0.26))
    for i in range(int((W - 0.8) / 0.3)):
        x = (i - (int((W - 0.8) / 0.3) - 1) / 2) * 0.3
        c = ['#E8573F', '#F4C542', '#5FAE8E', '#F2EEE6', '#3F6FB8'][i % 5]
        S.append(cyl(0.08, 0.2, 8, 0.012, c=col(c, 0.4)).move(x, ch + 1.345, -D / 2 + 0.24))
        S.append(cyl(0.065, 0.03, 8, 0.008, c=col('#F7F2E8', 0.4)).move(x, ch + 1.545, -D / 2 + 0.24))
    # posts
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = rbox(0.17, eave, 0.17, 0.03).paint(jitter(WOOD, 0.04, 0.62)).wood(1)
            p.grad_y(0.78, 1.0, 0, 0.7)
            S.append(p.move(sx * (hw - 0.03), 0, sz * (D / 2 - 0.03)))
    # knee braces at the front posts
    for sx in (-1, 1):
        S.append(P.beam_between((sx * (hw - 0.03), eave - 0.55, D / 2 - 0.03), (sx * (hw - 0.55), eave - 0.03, D / 2 - 0.03), 0.09, 0.09, WOOD))
    # lintel / frame beams
    S.append(rbox(W + 0.34, 0.2, 0.2, 0.03).paint(jitter(WOOD, 0.03, 0.6)).wood(0).move(0, eave, D / 2 - 0.03))
    S.append(rbox(W + 0.34, 0.2, 0.2, 0.03).paint(jitter(WOOD, 0.03, 0.6)).wood(0).move(0, eave, -D / 2 + 0.03))
    for sx in (-1, 1):
        S.append(rbox(0.2, 0.2, D + 0.3, 0.03).paint(jitter(WOOD, 0.03, 0.6)).wood(2).move(sx * (hw - 0.03), eave, 0))
    # sign gable: horizontal purple planks on the front, plain boards on the sides
    gy0 = eave + 0.2
    gh = top - gy0
    gable = _plank_wall(W - 0.12, gh, list(c_sign), horizontal=True, plank=0.21, t=0.07, rough=0.6, grain=0.35)
    S.append(gable.move(0, gy0, D / 2 - 0.05))
    for sx in (-1, 1):
        sidew = _plank_wall(D - 0.12, gh, [WOOD_D, '#7C4A28'], horizontal=True, plank=0.24, t=0.07).ry(90)
        S.append(sidew.move(sx * (hw - 0.05), gy0, 0))
    S.append(_plank_wall(W - 0.12, gh, [WOOD_D], horizontal=True, plank=0.4, t=0.06).move(0, gy0, -D / 2 + 0.05))
    # gable frame: corner posts, top beam, divider left of the sign
    for sx in (-1, 1):
        S.append(rbox(0.17, gh + 0.02, 0.17, 0.03).paint(jitter(WOOD, 0.04, 0.6)).wood(1).move(sx * (hw - 0.03), gy0, D / 2 - 0.03))
    S.append(rbox(0.13, gh, 0.12, 0.025).paint(jitter(WOOD, 0.04, 0.6)).wood(1).move(sign_x - sign_w / 2 - 0.1, gy0, D / 2 - 0.0))
    S.append(rbox(W + 0.34, 0.16, 0.2, 0.03).paint(jitter(WOOD, 0.03, 0.6)).wood(0).move(0, top - 0.02, D / 2 - 0.03))
    # neon fish
    nf = neon_fish(sign_w * 0.74)
    sign_pos = (sign_x, gy0 + gh * 0.5, D / 2 - 0.01)
    S.append(nf['s'].move(*sign_pos))
    out['halos'] = [(tuple(np.asarray(p) + np.asarray(sign_pos)), s, c) for (p, s, c) in nf['halos']]
    # roof: plank slab, slightly pitched to the front, generous overhang; underside darker
    roof_parts = []
    rw, rd = W + 0.6, D + 1.3
    nrp = int(rw / 0.42)
    for i in range(nrp):
        b = rbox(rw / nrp - 0.015, 0.09, rd, 0.02).paint(jitter([WOOD, WOOD_R, WOOD_L][i % 3], 0.05, 0.62)).wood(2)
        dark = b.n[:, 1] < -0.5
        b.c[dark, :3] *= 0.7
        roof_parts.append(b.move(-rw / 2 + (i + 0.5) * rw / nrp, 0, 0))
    for zz in (-rd / 2 + 0.25, 0.0, rd / 2 - 0.2):
        roof_parts.append(rbox(rw - 0.2, 0.1, 0.12, 0.02).paint(jitter(WOOD_D, 0.03, 0.66)).wood(0).move(0, -0.1, zz))
    roof = Mesh.merge(roof_parts).rx(7.0).move(0, top + 0.27, 0.12)
    S.append(roof)
    # awning + rail + arms
    yb = eave + 0.62
    n_str = max(7, int(round((W + 0.4) / 0.36)) | 1)
    aw = P.awning(W + 0.4, aw_depth, aw_drop, yb, n_stripes=n_str, c_a=c_aw_a, c_b=c_aw_b, valance=0.26, sag=0.06, rough=0.7)
    S.append(aw.move(0, 0, D / 2 + 0.07))
    S.append(rbox(W + 0.4, 0.1, 0.1, 0.02).paint(jitter(WOOD, 0.03, 0.6)).wood(0).move(0, yb - 0.02, D / 2 + 0.06))
    yf = yb - aw_drop
    zf = D / 2 + 0.07 + aw_depth
    for sx in (-1, 1):
        S.append(P.beam_between((sx * (hw + 0.1), eave - 0.5, D / 2 + 0.03), (sx * (hw + 0.1), yf - 0.03, zf - 0.03), 0.035, 0.035, IRON))
    rail = tube(np.stack([np.linspace(-hw - 0.12, hw + 0.12, 13), np.full(13, yf - 0.05), np.full(13, zf - 0.06)], axis=1), 0.016, 5, c=col(IRON, 0.45))
    S.append(rail)
    # lanterns under the awning front
    lx = [hw - 0.3, hw - 0.95, hw - 1.65, hw - 2.4, hw - 3.15]
    chains = [0.16, 0.36, 0.1, 0.3, 0.2]
    for i, x in enumerate(lx):
        if x < -hw + 0.2:
            continue
        ln = lantern(0.5 + 0.04 * (i % 2), 0.135, chains[i % 5])
        p = (x, yf - 0.06, zf - 0.06)
        # 'hung': (mesh, hook point, halos) - the layout script decides whether they swing (env_swing) or are just merged
        out.setdefault('hung', []).append((ln['s'].move(*p), p, [(tuple(np.asarray(q) + np.asarray(p)), s, c) for (q, s, c) in ln['halos']]))
    out['s'] = Mesh.merge(S) + out['s']
    out['decals'] = [(0, 0.1, W + 1.2, D + 1.2, 0, 0.8), (0, D / 2 + 0.8, W + 0.6, 1.5, 0, 0.4)]
    out['dims'] = dict(W=W, D=D, ch=ch, eave=eave, top=top, roof_y=top + 0.3, zf=zf, yf=yf, yb=yb, sign_x=sign_x, sign_w=sign_w)
    return out


def veg_stall(W=3.0, D=1.6, eave=2.95, over=0.7, c_aw_a=BLUE, c_aw_b=WHITE, aw_depth=1.25, aw_drop=0.7, rack=True):
    """open timber market stall with a blue/white awning and a slanted vegetable rack in front (front = +Z)"""
    S = []
    out = {}
    hw = W / 2
    S.append(rbox(W + 0.2, 0.07, D + 0.2, 0.02).paint(col(WOOD_D, 0.7)).wood(0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = rbox(0.16, eave, 0.16, 0.03).paint(jitter(WOOD, 0.04, 0.62)).wood(1)
            p.grad_y(0.78, 1.0, 0, 0.7)
            S.append(p.move(sx * (hw - 0.03), 0, sz * (D / 2 - 0.03)))
        S.append(P.beam_between((sx * (hw - 0.03), eave - 0.5, D / 2 - 0.03), (sx * (hw - 0.5), eave - 0.03, D / 2 - 0.03), 0.08, 0.08, WOOD))
        S.append(rbox(0.18, 0.18, D + 0.3, 0.03).paint(jitter(WOOD, 0.03, 0.6)).wood(2).move(sx * (hw - 0.03), eave, 0))
    for sz in (-1, 1):
        S.append(rbox(W + 2 * over, 0.18, 0.18, 0.03).paint(jitter(WOOD, 0.03, 0.6)).wood(0).move(0, eave, sz * (D / 2 - 0.03)))
    # low back wall + counter + shelf
    back = _plank_wall(W - 0.1, 1.5, ['#EADCC0', '#DCCBA8', '#F2E6CC'], horizontal=True, plank=0.25, t=0.06)
    S.append(back.move(0, 0.07, -D / 2 + 0.04))
    S.append(rbox(W - 0.1, 0.95, D - 0.5, 0.03).paint(col('#5E86C8', 0.55)).move(0, 0.07, -0.1).grad_y(0.75, 1.0, 0.07, 0.6))
    S.append(rbox(W + 0.1, 0.07, D - 0.3, 0.02).paint(jitter(WOOD_L, 0.03, 0.5)).wood(0).move(0, 1.02, -0.1))
    # flat roof boards under the awning top
    yb = eave + 0.6
    roof = rbox(W + 2 * over, 0.08, D + 0.4, 0.02).paint(jitter(WOOD_R, 0.03, 0.62)).wood(0)
    S.append(roof.rx(5).move(0, yb + 0.06, -0.05))
    for sx in (-1, 1):
        S.append(rbox(0.12, yb - eave, 0.12, 0.02).paint(jitter(WOOD, 0.04, 0.6)).wood(1).move(sx * (hw - 0.03), eave + 0.1, D / 2 - 0.03))
    aw_w = W + 2 * over
    n_str = max(7, int(round(aw_w / 0.36)) | 1)
    aw = P.awning(aw_w, aw_depth, aw_drop, yb, n_stripes=n_str, c_a=c_aw_a, c_b=c_aw_b, valance=0.24, sag=0.05, rough=0.7)
    S.append(aw.move(0, 0, D / 2 + 0.06))
    S.append(rbox(aw_w, 0.1, 0.1, 0.02).paint(jitter(WOOD, 0.03, 0.6)).wood(0).move(0, yb - 0.02, D / 2 + 0.05))
    yf = yb - aw_drop; zf = D / 2 + 0.06 + aw_depth
    for sx in (-1, 1):
        S.append(P.beam_between((sx * (hw + 0.1), eave - 0.45, D / 2 + 0.03), (sx * (hw + 0.1), yf - 0.03, zf - 0.03), 0.035, 0.035, IRON))
    out['s'] = Mesh.merge(S)
    out['decals'] = [(0, 0.1, W + 1.0, D + 1.0, 0, 0.75)]
    if rack:
        rk = veg_rack(aw_w - 0.3, 0.95)
        for k, m in rk.items():
            if isinstance(m, Mesh):
                m.move(0, 0, D / 2 + 0.08)
        rk['decals'] = [(0, D / 2 + 0.55, aw_w, 1.5, 0, 0.6)]
        _merge_into(out, rk)
    out['dims'] = dict(W=W, D=D, eave=eave, yb=yb, yf=yf, zf=zf, aw_w=aw_w)
    return out


# ------------------------------------------------------------------ planter
def half_barrel(r=0.4, h=0.52, c=WOOD, band=IRON):
    b = lathe([(0, 0), (r * 0.8, 0), (r * 0.84, 0.025), (r * 0.97, h * 0.55), (r, h), (r * 0.9, h), (r * 0.88, h - 0.05), (0, h - 0.05)], 16)
    b.paint(jitter(c, 0.04, 0.68))
    stave = np.floor(b.uv[:, 0] * 14.0 + 0.5)
    b.c[:, :3] = np.clip(b.c[:, :3] * (0.9 + 0.16 * ((stave % 2) == 0))[:, None], 0, 1)
    b.uv = np.stack([b.uv[:, 1] * 0.6, b.uv[:, 0] * 3.0], axis=1); b.uv2[:, 0] = 0.9
    b.grad_y(0.74, 1.0, 0, h * 0.6)
    parts = [b]
    for yy, rr in ((h * 0.22, r * 0.9), (h * 0.8, r * 0.992)):
        parts.append(lathe([(rr, yy - 0.03), (rr + 0.012, yy - 0.025), (rr + 0.012, yy + 0.025), (rr, yy + 0.03)], 16, c=col(band, 0.38)))
    soil = cyl(r * 0.88, 0.03, 12, 0.005, c=col('#4B3220', 0.95)).move(0, h - 0.07, 0)
    parts.append(soil)
    return Mesh.merge(parts)


def flower_barrel(r=0.4, h=0.52, colors=('#FF5FA8', '#FF7FBE', '#F23F96', '#FF9FD0'), n=26):
    out = {'s': half_barrel(r, h), 'decals': [(0, 0, r * 3.6, r * 3.6, 0, 0.6)]}
    parts = [P.leaf_clump(r * 0.95, 34, P.GREEN_D, P.GREEN).move(0, h - 0.08, 0)]
    rr = r * 0.95
    for i in range(n):
        th = rnd(0, 2 * math.pi); ph = rnd(0.0, 1.25)
        dirv = np.array([math.cos(th) * math.sin(ph), math.cos(ph) * 0.8, math.sin(th) * math.sin(ph)])
        p = dirv * rr * rnd(0.98, 1.18) + np.array([0, h - 0.08 + rr * 0.34, 0])
        f = P.star_flower(rr * rnd(0.22, 0.3), colors[int(RNG.integers(len(colors)))], '#FFE066')
        f.rx(math.degrees(ph) * 0.8).ry(-math.degrees(th) + 90).move(*p)
        f.sway(0.03)
        parts.append(f)
    out['w'] = Mesh.merge(parts).fix_winding()
    return out


# ------------------------------------------------------------------ net
def net_drape(w=1.3, d=1.1, hfun=None, cell=0.1, c='#3FB5A8', r=0.008, floats=True):
    """diamond fishing net draped over a height function hfun(x, z) -> y (default: flat with wrinkles)"""
    if hfun is None:
        hfun = lambda x, z: 0.03 + 0.02 * np.sin(x * 9) * np.cos(z * 7)
    parts = []
    span = w + d
    n = int(span / cell)
    for fam in (0, 1):
        for i in range(n + 1):
            o = -span / 2 + i * cell
            t = np.linspace(-span / 2, span / 2, int(span / (cell * 0.9)) + 2)
            if fam == 0:
                x = (t + o) * 0.7071; z = (t - o) * 0.7071
            else:
                x = (t + o) * 0.7071; z = -(t - o) * 0.7071
            ok = (np.abs(x) <= w / 2) & (np.abs(z) <= d / 2)
            if ok.sum() < 2:
                continue
            idx = np.where(ok)[0]
            x = x[idx[0]:idx[-1] + 1]; z = z[idx[0]:idx[-1] + 1]
            y = hfun(x, z) + r
            path = np.stack([x, y, z], axis=1)
            parts.append(tube(path, r, 3, c=jitter(c, 0.06, 0.8), caps=False))
    if floats:
        for i in range(6):
            x = -w / 2 + (i + 0.5) * w / 6
            z = d / 2 - 0.02
            y = float(hfun(np.array([x]), np.array([z]))[0])
            parts.append(ellipsoid(0.055, 0.045, 0.055, 7, 5, c=col('#F4862A' if i % 2 == 0 else '#FFF4E0', 0.45)).move(x, y + 0.045, z))
    return Mesh.merge(parts)


# ------------------------------------------------------------------ fishing boat
def fishing_boat(L=5.5, hull_c='#FFFDF6', stripe=RED, bottom='#2A63B8', cabin_c='#FFFDF6', trim='#2F6FD2'):
    """small fishing trawler, bow at +Z, waterline at y = 0. One static mesh."""
    nu = 13
    B = L * 0.17                      # half beam
    st = []                           # per station: (z, half width, depth below water, sheer height, t)
    for i in range(nu):
        t = i / (nu - 1)
        wb = B * (math.sin(math.pi * (t * 0.62 + 0.38)) ** 0.55) * (0.82 + 0.18 * min(1.0, t * 4)) + 0.02
        if t > 0.97:
            wb = 0.03
        st.append(((t - 0.5) * L, wb, 0.5 * (0.7 + 0.3 * math.sin(math.pi * t)), 0.75 + 0.5 * max(0.0, (t - 0.45) / 0.55) ** 2 + 0.08 * (1 - t) ** 2, t))

    def section(i, y):
        z, wb, dep, sheer, t = st[i]
        sa = min(1.0, max(0.0, (sheer - y) / (sheer + dep))) ** (1 / 0.85)
        a = math.asin(sa)
        return wb * math.cos(a) * (1.0 - 0.22 * sa * sa), z + 0.25 * max(0.0, y) * max(0.0, t - 0.6)
    bands = [(lambda sh, dep: [sh, sh - 0.17], col(stripe, 0.3)),
             (lambda sh, dep: [sh - 0.17, (sh - 0.17) * 0.6 + 0.34 * 0.4, 0.34], col(hull_c, 0.3)),
             (lambda sh, dep: [0.34, 0.1, -0.12], col(bottom, 0.32)),
             (lambda sh, dep: [-0.12, -dep * 0.6, -dep * 0.93, -dep], col(mixc(bottom, '#16356E', 0.5), 0.4))]
    parts = []
    gun = {-1: [], 1: []}
    for sgn in (-1, 1):
        for (lv, cc) in bands:
            nl = len(lv(1.0, 0.5))
            Pg = np.zeros((nu, nl, 3))
            for i in range(nu):
                ys = lv(st[i][3], st[i][2])
                for j, y in enumerate(ys):
                    x, z = section(i, y)
                    Pg[i, j] = [sgn * x, y, z]
            strip = surface(Pg, hint=(sgn, -0.25, 0))
            strip.paint(cc)
            parts.append(strip)
        for i in range(nu):
            x, z = section(i, st[i][3])
            gun[sgn].append([sgn * x, st[i][3], z])
    # gunwale rail (red) both sides
    for sgn in (-1, 1):
        path = np.array(gun[sgn]); path[:, 1] += 0.02
        parts.append(tube(path, 0.05, 5, c=col(stripe, 0.35), caps=False))
    deck_pts = gun[-1] + gun[1][::-1]
    dk = poly(np.array(deck_pts) - np.array([0, 0.14, 0]), (0, 1, 0), c=col('#D9B07A', 0.6))
    parts.append(dk)
    # wheelhouse
    cz = -L * 0.12
    cab = rbox(L * 0.2, 1.0, L * 0.26, 0.05).paint(col(cabin_c, 0.35)).move(0, 0.6, cz)
    parts.append(cab)
    cw, cd = L * 0.2, L * 0.26
    wc = col('#2B4E7E', 0.12)
    parts.append(rbox(cw * 0.8, 0.34, 0.03, 0.01).paint(wc).move(0, 1.1, cz + cd / 2))
    for sx in (-1, 1):
        for k in (-1, 1):
            parts.append(rbox(0.03, 0.3, cd * 0.3, 0.01).paint(wc).move(sx * cw / 2, 1.12, cz + k * cd * 0.2))
    parts.append(rbox(cw + 0.24, 0.09, cd + 0.3, 0.035).paint(col(trim, 0.35)).move(0, 1.6, cz + 0.04))
    parts.append(rbox(cw * 0.9, 0.1, 0.05, 0.02).paint(col(trim, 0.35)).move(0, 0.92, cz + cd / 2 + 0.01))
    # mast + boom + rigging
    mz = cz - cd / 2 - 0.1
    mh = L * 0.62
    parts.append(tube(np.array([[0, 0.6, mz], [0, 0.6 + mh, mz]]), 0.045, 6, c=col('#C8935A', 0.55)))
    parts.append(tube(np.array([[0, 1.55, mz], [0, 2.3, mz - L * 0.3]]), 0.03, 5, c=col('#C8935A', 0.55)))
    parts.append(tube(np.array([[0, 0.6 + mh, mz], [0, 1.2, L * 0.44]]), 0.012, 3, c=col('#4A4E58', 0.6), caps=False))
    parts.append(tube(np.array([[0, 0.6 + mh, mz], [0, 0.9, -L * 0.47]]), 0.012, 3, c=col('#4A4E58', 0.6), caps=False))
    parts.append(tube(np.array([[-0.3, 0.6 + mh * 0.78, mz], [0.3, 0.6 + mh * 0.78, mz]]), 0.022, 4, c=col('#C8935A', 0.55)))
    fl = poly(np.array([[0, 0.6 + mh, mz], [0, 0.6 + mh - 0.26, mz], [0, 0.6 + mh - 0.13, mz - 0.42]]), (1, 0, 0), c=col(stripe, 0.6), double=True)
    parts.append(fl)
    # deck clutter: life ring on the cabin, crates, buoys, bow post
    parts.append(P.life_ring(0.2, 0.06).ry(90).move(cw / 2 + 0.07, 1.05, cz - cd * 0.1))
    parts.append(rbox(0.5, 0.32, 0.5, 0.03).paint(col(WOOD_L, 0.6)).move(0.1, 0.62, L * 0.2))
    parts.append(rbox(0.4, 0.26, 0.36, 0.03).paint(col('#3FB5A8', 0.6)).move(-0.25, 0.62, L * 0.08))
    for i, c in enumerate(('#F4862A', '#F4862A', '#FFF4E0')):
        parts.append(sphere(0.14, 7, 5, c=col(c, 0.4)).move(-B * 0.7 + i * 0.05, 0.55 - i * 0.02, -L * 0.3 + i * 0.36))
    parts.append(cyl(0.05, 0.4, 6, 0.01, c=col('#C8935A', 0.55)).move(0, 1.0, L * 0.4))
    m = Mesh.merge(parts)
    return m.fix_winding()


def piling(h=2.6, r=0.14, c='#7A5236'):
    b = lathe([(0, 0), (r, 0), (r * 0.95, h - 0.05), (r * 0.8, h), (0, h)], 9)
    b.paint(jitter(c, 0.06, 0.8))
    b.shade(lambda v: 0.55 + 0.45 * np.clip(v[:, 1] / (h * 0.5), 0, 1))
    cap = lathe([(r * 0.82, h), (r * 0.6, h + 0.05), (0, h + 0.06)], 9, c=col('#F4EFE4', 0.6))
    rp = _stripe_rope(torus(r + 0.02, 0.03, 12, 5, c=col(P.ROPE, 0.85)).move(0, h - 0.4, 0), 40)
    return b + cap + rp


def buoy(r=0.3, c=RED):
    """channel buoy floating at y = 0: coloured float with a white band, short mast and a small lamp"""
    b = lathe([(0, -r * 0.5), (r * 0.8, -r * 0.3), (r, 0.1 * r), (r * 0.95, r * 0.7), (r * 0.6, r * 1.0), (r * 0.22, r * 1.25), (r * 0.18, r * 2.3), (0, r * 2.35)], 10)
    b.paint(col(c, 0.35))
    band = (b.v[:, 1] > r * 0.3) & (b.v[:, 1] < r * 0.75)
    b.c[band] = col('#FFF9F0', 0.35)
    return b + sphere(r * 0.22, 6, 4, c=col('#FFE27A', 0.3)).emit(0.8).move(0, r * 2.45, 0)


# ------------------------------------------------------------------ lighthouse + headland
def lighthouse(h=8.0, r=1.05, c_a=RED, c_b=WHITE, bands=5, annex=True):
    parts = []
    th = h * 0.72                       # tower height
    for i in range(bands):
        y0 = th * i / bands; y1 = th * (i + 1) / bands
        r0 = r * (1 - 0.38 * i / bands); r1 = r * (1 - 0.38 * (i + 1) / bands)
        b = lathe([(r0, y0), (r1, y1)], 14, c=col(c_a if i % 2 == 0 else c_b, 0.5))
        parts.append(b)
    rt = r * 0.62
    parts.append(lathe([(rt, th), (rt * 1.5, th + h * 0.012), (rt * 1.5, th + h * 0.03), (0, th + h * 0.03)], 14, c=col('#F4EFE4', 0.5)))
    parts.append(torus(rt * 1.42, h * 0.006, 14, 4, c=col(IRON, 0.5)).move(0, th + h * 0.075, 0))
    for i in range(8):
        a = i * math.pi / 4
        parts.append(tube(np.array([[rt * 1.42 * math.cos(a), th + h * 0.03, rt * 1.42 * math.sin(a)], [rt * 1.42 * math.cos(a), th + h * 0.075, rt * 1.42 * math.sin(a)]]), h * 0.004, 3, c=col(IRON, 0.5), caps=False))
    gl = lathe([(rt * 0.82, th + h * 0.03), (rt * 0.82, th + h * 0.15)], 10).paint(col('#FFF3C2', 0.2)).emit(0.9)
    parts.append(gl)
    parts.append(lathe([(rt * 1.0, th + h * 0.15), (rt * 1.02, th + h * 0.165), (rt * 0.7, th + h * 0.22), (rt * 0.2, th + h * 0.26), (0.02, th + h * 0.3), (0, th + h * 0.3)], 12, c=col(c_a, 0.45)))
    # keeper's annex
    if annex:
        parts.append(rbox(r * 1.5, h * 0.14, r * 1.3, 0.05).paint(col('#FFF6E8', 0.6)).move(r * 1.3, 0, 0.1))
        parts.append(prism([(-r * 0.85, 0), (r * 0.85, 0), (0, h * 0.08)], r * 1.4).paint(col('#D8563A', 0.6)).move(r * 1.3, h * 0.14, 0.1))
    m = Mesh.merge(parts)
    m.shade(lambda v: 0.9 + 0.1 * np.clip(v[:, 1] / h, 0, 1))
    return m


def house(w=2.4, h=1.6, d=2.0, wall='#FFF6E8', roof='#D8563A'):
    b = rbox(w, h, d, 0.04).paint(col(wall, 0.65))
    b.grad_y(0.85, 1.0)
    rf = prism([(-w * 0.56, 0), (w * 0.56, 0), (0, h * 0.55)], d * 1.08).paint(col(roof, 0.6)).move(0, h, 0)
    win = rbox(w * 0.2, h * 0.3, 0.04, 0.0).paint(col('#3D5F8A', 0.3)).move(-w * 0.2, h * 0.4, d / 2)
    win2 = rbox(w * 0.2, h * 0.3, 0.04, 0.0).paint(col('#3D5F8A', 0.3)).move(w * 0.2, h * 0.4, d / 2)
    return b + rf + win + win2


def headland(rx=30.0, rz=20.0, h=16.0, grass=('#3F9240', '#62B24A'), rock_c='#C4B08E', seed_=5, n_trees=70, n_houses=5,
             avoid=None):
    """green headland with pale rocky cliffs rising from the sea (base y = 0, local +X = long axis), faceted low-poly
    look with woods and a few small houses. Returns (mesh, ground(x, z) -> height). avoid = (x, z, r): keep clear."""
    rr = np.random.default_rng(seed_)
    na, nr = 36, 10
    ang = np.linspace(0, 2 * math.pi, na + 1)
    ph = rr.uniform(0, 6.28, 6)
    edge = 1.0 + 0.10 * np.sin(ang * 3 + ph[0]) + 0.07 * np.sin(ang * 5 + ph[1]) + 0.04 * np.sin(ang * 9 + ph[2])
    s = np.array([0.0, 0.2, 0.38, 0.54, 0.66, 0.74, 0.82, 0.9, 0.96, 1.0])
    prof = np.array([1.0, 0.97, 0.9, 0.8, 0.69, 0.58, 0.42, 0.2, 0.05, -0.03])       # dome, steeper foot, rocky shore
    Pg = np.zeros((na + 1, nr, 3))
    for j in range(nr):
        rad = s[j]
        lump = 1.0 + rr.uniform(-0.05, 0.05, na + 1) * (1.0 if 0 < j < nr - 1 else 0.0)
        wob = 1.0 + (0.06 * np.sin(ang * 4 + ph[4] + j) if 3 < j < nr - 1 else 0.0)
        Pg[:, j, 0] = rx * rad * edge * wob * np.cos(ang)
        Pg[:, j, 2] = rz * rad * edge * wob * np.sin(ang)
        Pg[:, j, 1] = h * prof[j] * lump + (0.08 * h * np.sin(ang * 2 + ph[3]) * (1 - rad) if j > 0 else 0.0)
    Pg[-1] = Pg[0]
    m = surface(Pg, hint=(0, 1, 0)).flat()
    g0 = col(grass[0], 0.85); g1 = col(grass[1], 0.85)
    r_hi = col(rock_c, 0.9); r_lo = col(mixc(rock_c, '#8C6E50', 0.6), 0.9)
    # per-face colour: grass on gentle slopes high up, strata-banded rock on the cliff, dark wet rock at the waterline
    fc = m.v.reshape(-1, 3, 3).mean(axis=1)
    fn = m.n.reshape(-1, 3, 3)[:, 0, :]
    yn = np.clip(fc[:, 1] / h, 0, 1)
    tone = rr.uniform(0, 1, len(fc))
    gcol = g0[None, :] * (1 - tone)[:, None] + g1[None, :] * tone[:, None]
    band = 0.5 + 0.5 * np.sin(fc[:, 1] * 1.9 + tone * 1.5)
    rcol = (r_lo[None, :] * (1 - yn)[:, None] + r_hi[None, :] * yn[:, None]) * (0.86 + 0.2 * band)[:, None]
    rocky = ((fn[:, 1] < 0.5) & (yn < 0.34)) | (yn < 0.13)
    fcol = np.where(rocky[:, None], rcol, gcol)
    fcol[:, 3] = 0.88
    wet = np.clip((0.06 - yn) / 0.06, 0, 1)
    fcol[:, :3] *= (1 - 0.35 * wet)[:, None]
    m.c[:] = np.repeat(np.clip(fcol, 0, 1), 3, axis=0)
    parts = [m]

    def ground(x, z):
        """approximate terrain height at local (x, z)"""
        rad = math.hypot(x / rx, z / rz)
        return h * float(np.interp(rad, s, prof))

    def clear(x, z, r=0.0):
        return avoid is None or math.hypot(x - avoid[0], z - avoid[1]) > avoid[2] + r
    k = 0
    while k < n_trees:
        a = rr.uniform(-0.5, math.pi + 0.5) if k % 4 else rr.uniform(0, 2 * math.pi)     # mostly the side facing the harbour (+Z)
        rad = rr.uniform(0.08, 0.86)
        x, z = rx * rad * math.cos(a), rz * rad * math.sin(a)
        k += 1
        if not clear(x, z, 2.0):
            continue
        tr_r = rr.uniform(1.4, 2.6)
        tr = blob(tr_r, 7, 5, 0.2, c=col(mixc('#256B33', '#43984A', rr.uniform(0, 1)), 0.85), squash=rr.uniform(0.8, 1.05))
        tr.shade(lambda v, tr_r=tr_r: 0.66 + 0.4 * np.clip(v[:, 1] / tr_r * 0.5 + 0.5, 0, 1))
        tr.c[:, :3] = np.clip(tr.c[:, :3], 0, 1)
        parts.append(tr.move(x, ground(x, z) + tr_r * 0.55, z))
    walls = ['#FFF6E8', '#FBE7C6', '#F6EFE2']; roofs = ['#D8563A', '#C9473A', '#E07A3F']
    for i in range(n_houses):
        a = math.radians(96 + 62 * i / max(1, n_houses - 1) + rr.uniform(-5, 5))     # the slope facing the harbour
        rad = rr.uniform(0.42, 0.7)
        x, z = rx * rad * math.cos(a), rz * rad * math.sin(a)
        if not clear(x, z, 2.5):
            x -= 5.0
        hs = house(rr.uniform(2.2, 3.0), rr.uniform(1.5, 2.0), rr.uniform(2.0, 2.6), walls[i % 3], roofs[i % 3]).ry(rr.uniform(-25, 25))
        parts.append(hs.move(x, ground(x, z) - 0.25, z))
    for i in range(14):
        a = rr.uniform(0, 2 * math.pi)
        x, z = rx * 1.0 * math.cos(a), rz * 1.0 * math.sin(a)
        parts.append(P.rock(rr.uniform(1.0, 2.4), mixc(rock_c, '#8C6E50', 0.4), 0.7).move(x, rr.uniform(-0.3, 0.4), z))
    out = Mesh.merge(parts)
    out.c[:, :3] = np.clip(out.c[:, :3], 0, 1)
    return out.fix_winding(), ground


# ------------------------------------------------------------------ seagull
def seagull(span=1.2, flying=True):
    """seagull, beak towards +X (scripts/world/orbit.gd moves a node along its local +X), centred on the origin"""
    s = span / 1.2
    parts = []
    body = ellipsoid(0.2, 0.075, 0.07, 9, 6, c=col('#FFFFFF', 0.6))
    body.c[body.v[:, 1] < -0.02, :3] *= 0.9
    parts.append(body)
    parts.append(sphere(0.062, 8, 5, c=col('#FFFFFF', 0.6)).move(0.19, 0.035, 0))
    parts.append(lathe([(0.022, 0), (0.014, 0.05), (0.0, 0.085)], 5, c=col('#F4A42A', 0.5)).rz(-90).move(0.24, 0.03, 0))
    for sz in (-1, 1):
        parts.append(sphere(0.009, 4, 3, c=col('#1B1F28', 0.3)).move(0.215, 0.05, sz * 0.045))
    tail = np.array([[-0.16, 0.0, -0.04], [-0.34, 0.01, -0.07], [-0.36, 0.01, 0.0], [-0.34, 0.01, 0.07], [-0.16, 0.0, 0.04]])
    parts.append(poly(tail, (0, 1, 0), c=col('#F4F4F4', 0.6), double=True, back_mul=0.9))
    if flying:
        for sz in (-1, 1):
            # wing: root -> elbow (raised) -> tip (level), chord tapers; grey top, black tip
            nseg = 6
            t = np.linspace(0, 1, nseg + 1)
            zz = sz * (0.05 + t * 0.56)
            yy = 0.03 + 0.14 * np.sin(np.clip(t / 0.55, 0, 1) * math.pi * 0.5) - 0.10 * np.clip((t - 0.55) / 0.45, 0, 1) ** 1.3
            sweep = -0.10 * np.clip((t - 0.45) / 0.55, 0, 1) ** 1.2
            chord = 0.16 * (1 - 0.72 * t ** 1.6)
            Pw = np.zeros((nseg + 1, 2, 3))
            Pw[:, 0, 0] = 0.07 + sweep + chord * 0.45; Pw[:, 1, 0] = 0.07 + sweep - chord * 0.55
            Pw[:, :, 1] = yy[:, None]; Pw[:, :, 2] = zz[:, None]
            w = surface(Pw, hint=(0, 1, 0))
            tt = np.repeat(t, 2)
            wc = np.where((tt > 0.82)[:, None], col('#2A2D36', 0.6)[None, :], np.where((tt > 0.12)[:, None], col('#C9D2DC', 0.6)[None, :], col('#FFFFFF', 0.6)[None, :]))
            w.c[:] = wc
            parts.append(w.double_sided(1.12))
    else:
        for sz in (-1, 1):
            wg = ellipsoid(0.17, 0.05, 0.02, 7, 4, c=col('#C9D2DC', 0.6)).move(-0.04, 0.02, sz * 0.068)
            parts.append(wg)
            parts.append(tube(np.array([[0.02, -0.06, sz * 0.03], [0.02, -0.17, sz * 0.03]]), 0.008, 4, c=col('#F4A42A', 0.5)))
    m = Mesh.merge(parts)
    m.c[:, :3] = np.clip(m.c[:, :3], 0, 1)
    m.scale(s)
    return m.fix_winding()
