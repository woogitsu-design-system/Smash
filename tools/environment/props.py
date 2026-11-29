"""Shared prop library for all Snack Smash worlds (boardwalk / harbor / alpine).
Every function returns a dict:  kind -> Mesh (local space, base on y=0, front = +Z) where kind is
  's' static vertex-colour geometry, 'w' wind-swayed foliage/cloth, 'g' glass,
plus optional instance lists: 'puffs' [(pos, scale, colour)], 'bulbs' [(pos, scale, colour)],
'decals' [(x, z, sx, sz, ry, strength)].  Kit.put() places a prop into the world buckets."""
import math
import numpy as np
from meshkit import *
import meshkit as mk

# ------------------------------------------------------------------ palette
WOOD_DECK = ['#C98848', '#D2924F', '#BE7C3E', '#D99A58', '#C58443', '#CE8D4B']
WOOD_LIGHT = '#DDB07A'
WOOD_MID = '#C8935A'
WOOD_DARK = '#9A6A3C'
CREAM = '#FBEBD0'
WHITE = '#FFF8F0'
PINK = '#F58FB3'
PINK_L = '#F9B8CE'
PINK_D = '#E96C9B'
GREEN = '#5FAE46'
GREEN_D = '#3E8F3E'
GREEN_L = '#93CF4C'
RED = '#E5463E'
NAVY = '#24476B'
TEAL = '#22AFC0'
GOLD = '#F7C34F'
ROPE = '#E2CB93'
PASTELS = ['#F9A8C4', '#8FD3F4', '#FFD86E', '#A5E3B0', '#FFB58A', '#C8A8F0']


def _xf_pt(p, pos, ry, s):
    R = rot_matrix(1, math.radians(ry))
    return (R @ (np.asarray(p, dtype=np.float64) * s)) + np.asarray(pos, dtype=np.float64)


class Kit:
    """World + standard bucket layout + instance lists"""

    def __init__(self, name):
        self.W = World(name)
        W = self.W
        W.bucket('deck', 'vcol', shadow=False)
        W.bucket('props', 'vcol', shadow=True)
        W.bucket('foliage', 'wind', shadow=True, cull_margin=0.5)
        W.bucket('glass', 'glass', shadow=False)
        W.bucket('decals', 'decal', shadow=False)
        self.puffs = []      # flower puff instances
        self.bulbs = []
        self.halos = []
        self.map = {'s': 'props', 'w': 'foliage', 'g': 'glass'}

    def put(self, prop, pos=(0, 0, 0), ry=0.0, s=1.0, mapping=None):
        mp = dict(self.map)
        if mapping:
            mp.update(mapping)
        for kind, val in prop.items():
            if kind == 'puffs':
                for (p, sc, c) in val:
                    self.puffs.append((_xf_pt(p, pos, ry, s), sc * s, c))
            elif kind == 'bulbs':
                for (p, sc, c) in val:
                    self.bulbs.append((_xf_pt(p, pos, ry, s), sc * s, c))
            elif kind == 'decals':
                for (x, z, sx, sz, r, st) in val:
                    q = _xf_pt((x, 0, z), pos, ry, s)
                    self.decal(q[0], q[2], sx * s, sz * s, r + ry, st)
            else:
                b = mp.get(kind, kind)
                if b is not None:
                    self.W.add(b, val, pos, ry, s)

    def decal(self, x, z, sx, sz, ry=0.0, strength=0.5, y=0.006):
        q = np.array([[-sx / 2, 0, -sz / 2], [sx / 2, 0, -sz / 2], [sx / 2, 0, sz / 2], [-sx / 2, 0, sz / 2]])
        m = Mesh(q, np.tile([0, 1, 0], (4, 1)), [[0, 1, 2], [0, 2, 3]], uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
        m.c[:] = [1, 1, 1, strength]
        m.fix_winding()
        m.ry(ry).move(x, y, z)
        self.W.add('decals', m)

    def finish_instances(self, puff_mesh=None, bulb_mesh=None, halo=True, bulb_sway=None):
        """bulb_sway: per bulb (drop, phase) -> the bulbs and their glow swing with their wire (env_swing / halo)"""
        W = self.W
        kw = {}
        if bulb_sway is not None:
            kw['custom'] = [[float(d), float(ph), 0.0, 0.0] for (d, ph) in bulb_sway]
        if self.puffs:
            W.add_multimesh('flower_puffs', puff_mesh or flower_puff_mesh(),
                            [(p, rnd(0, 360), s) for (p, s, c) in self.puffs], [c for (p, s, c) in self.puffs],
                            material='wind', shadow=False)
        if self.bulbs:
            bm = bulb_mesh or bulb_mesh_default()
            if bulb_sway is not None:
                bm = bm.copy(); bm.uv[:] = 0.0          # env_swing reads UV as (drop, phase): the instance data carries them
            W.add_multimesh('bulbs', bm, [(p, 0.0, s) for (p, s, c) in self.bulbs],
                            [c for (p, s, c) in self.bulbs], material='swing' if bulb_sway is not None else 'vcol', shadow=False, **kw)
            if halo:
                q = Mesh([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], np.tile([0, 0, 1], (4, 1)), [[0, 1, 2], [0, 2, 3]],
                         uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
                W.add_multimesh('bulb_halos', q, [(np.asarray(p) + np.array([0, -0.06 * s, 0]), 0.0, s * 0.34) for (p, s, c) in self.bulbs],
                                [c for (p, s, c) in self.bulbs], material='halo', shadow=False, **kw)


def hang(mesh, pivot_y, phase):
    """tag an already placed mesh for shaders/world/env_swing.gdshader: UV.x = drop below the hook (pivot_y), UV.y = phase
    (integer part = swing direction 0..15 in 22.5 deg steps, fraction = time offset). The grain channels are cleared."""
    m = mesh.copy()
    m.uv[:, 0] = np.clip(pivot_y - m.v[:, 1], 0.0, None)
    m.uv[:, 1] = phase
    m.uv2[:, 0] = 0.0
    return m


def hang_string(mesh, p0, p1, sag, phase):
    """tag a string-of-lights wire (catenary from p0 to p1) for env_swing: every vertex gets the sag of the wire at its
    place along the chord as its drop, so the whole string swings about the line p0-p1. Returns (mesh, drop(point))."""
    p0 = np.asarray(p0, dtype=np.float64); p1 = np.asarray(p1, dtype=np.float64)
    d = (p1 - p0)[[0, 2]]

    def drop(pts):
        pts = np.asarray(pts, dtype=np.float64).reshape(-1, 3)
        t = np.clip(((pts[:, [0, 2]] - p0[[0, 2]]) @ d) / float(d @ d), 0, 1)
        return sag * 4 * t * (1 - t)

    m = mesh.copy()
    m.uv[:, 0] = drop(m.v)
    m.uv[:, 1] = phase
    m.uv2[:, 0] = 0.0
    return m, drop


def sway_dir_across(p0, p1):
    """direction index k (0..15) for env_sway whose swing direction is square to the horizontal line p0 -> p1"""
    dx, dz = p1[0] - p0[0], p1[2] - p0[2]
    return int(round(math.degrees(math.atan2(dx, -dz)) / 22.5)) % 16


def afloat(mesh, phase, drift, ry, bob=0.07):
    """tag an already placed boat / buoy for shaders/world/env_float.gdshader. ry = the yaw (degrees) it was placed with
    (its long axis is local Z), drift = metres it wanders to and fro along that axis, bob = metres up and down."""
    m = mesh.copy()
    m.uv[:, 0] = phase
    m.uv[:, 1] = drift
    m.uv2[:, 0] = math.radians(ry - 90.0)
    m.uv2[:, 1] = bob
    return m


def flap(mesh, span, phase):
    """tag a flying seagull (props_harbor.seagull: beak +X, wings along +-Z) for shaders/world/env_flap.gdshader"""
    m = mesh.copy()
    m.uv[:, 0] = np.clip(np.abs(m.v[:, 2]) - 0.075 * span / 1.2, 0.0, None)
    m.uv[:, 1] = phase
    return m


# ------------------------------------------------------------------ instanced meshes
def flower_puff_mesh():
    m = blob(1.0, 8, 5, noise=0.22, freq=3.0)
    m.paint('#FFFFFF', 0.85)
    m.shade(lambda v: 0.72 + 0.28 * np.clip(v[:, 1] * 0.5 + 0.5, 0, 1))
    m.sway(0.012)
    return m


def bulb_mesh_default():
    sock = cyl(0.3, 0.42, 8, 0.05, c=col('#3B3F4A', 0.5)).move(0, -0.42, 0)
    glass = lathe([(0, -1.9), (0.42, -1.8), (0.7, -1.4), (0.74, -1.05), (0.55, -0.62), (0.3, -0.42), (0.3, -0.40)], 10)
    glass.paint('#FFFFFF', 0.25).emit(1.6)
    return sock + glass


# ------------------------------------------------------------------ deck
def plank_deck(x0, x1, z0, z1, plank_w=0.22, gap=0.008, bevel=0.012, seg_len=0.5, colors=WOOD_DECK,
               len_range=(1.8, 3.6), rough=0.62, along='x'):
    """merged plank strip mesh covering the rectangle; planks run along X (rows stacked in Z).
    along='z' builds it rotated (planks along Z)."""
    if along == 'z':
        m = plank_deck(z0, z1, -x1, -x0, plank_w, gap, bevel, seg_len, colors, len_range, rough, 'x')
        # rotate so local x -> world z
        m.apply(np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], dtype=np.float64))
        return m
    parts_v = []; parts_n = []; parts_c = []; parts_uv = []; parts_f = []
    off = 0
    z = z0
    ny = 0.6
    while z < z1 - 1e-6:
        w = min(plank_w, z1 - z)
        x = x0 - rnd(0, len_range[0])
        while x < x1:
            L = rnd(*len_range)
            xa, xb = max(x, x0), min(x + L, x1)
            x += L
            if xb - xa < 0.05:
                continue
            c = jitter(colors[int(RNG.integers(len(colors)))], 0.07, rough + rnd(-0.06, 0.06))
            nseg = max(1, int(round((xb - xa) / seg_len)))
            xs = np.concatenate([[xa + gap * 0.5, xa + gap * 0.5 + bevel], np.linspace(xa, xb, nseg + 1)[1:-1],
                                 [xb - gap * 0.5 - bevel, xb - gap * 0.5]])
            ys_end = np.zeros(len(xs)); ys_end[0] = ys_end[-1] = -bevel * 1.5
            zs = np.array([z + gap * 0.5, z + gap * 0.5 + bevel, z + w - gap * 0.5 - bevel, z + w - gap * 0.5])
            yz = np.array([-bevel * 1.5, 0, 0, -bevel * 1.5])
            nz = np.array([[0, ny, -0.8], [0, 1, -0.12], [0, 1, 0.12], [0, ny, 0.8]])
            X, Z = np.meshgrid(xs, zs, indexing='ij')
            Y = np.minimum(np.repeat(ys_end[:, None], 4, axis=1), np.repeat(yz[None, :], len(xs), axis=0))
            v = np.stack([X, Y, Z], axis=2).reshape(-1, 3)
            n = np.repeat(nz[None, :, :], len(xs), axis=0).copy()
            n[0, :, 0] = -0.8; n[-1, :, 0] = 0.8
            n = n.reshape(-1, 3)
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            cc = np.tile(c, (len(v), 1))
            tone = 1.0 + RNG.uniform(-0.035, 0.035, len(xs))
            cc[:, :3] *= np.repeat(tone, 4)[:, None]
            dark = (Y.reshape(-1) < -1e-6)
            cc[dark, :3] *= 0.42
            uo, vo = rnd(0, 1), rnd(0, 1)
            uv = np.stack([v[:, 0] * 0.36 + uo, v[:, 2] * 1.7 + vo], axis=1)
            k = len(xs)
            ii, jj = np.meshgrid(np.arange(k - 1), np.arange(3), indexing='ij')
            a0 = (ii * 4 + jj).reshape(-1) + off
            f = np.concatenate([np.stack([a0, a0 + 1, a0 + 5], axis=1), np.stack([a0, a0 + 5, a0 + 4], axis=1)])
            parts_v.append(v); parts_n.append(n); parts_c.append(cc); parts_uv.append(uv); parts_f.append(f)
            off += len(v)
        z += plank_w
    m = Mesh(np.concatenate(parts_v), np.concatenate(parts_n), np.concatenate(parts_f), np.clip(np.concatenate(parts_c), 0, 1),
             np.concatenate(parts_uv))
    m.uv2[:, 0] = 1.0
    m.fix_winding()
    return m


def under_plane(x0, x1, z0, z1, y=-0.03, c='#4A2A14'):
    q = np.array([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]])
    m = Mesh(q, np.tile([0, 1, 0], (4, 1)), [[0, 1, 2], [0, 2, 3]])
    m.paint(c, 0.9)
    return m.fix_winding()


def beam(length, w, h, c=WOOD_MID, bevel=0.012, rough=0.66, jit=0.05):
    """wooden beam along +X starting at x=0, centred in z, base y=0"""
    m = rbox(length, h, w, bevel).move(length / 2, 0, 0)
    m.paint(jitter(c, jit, rough)).wood(0)
    return m


def beam_between(p0, p1, w, h, c=WOOD_MID, bevel=0.012, rough=0.66):
    p0 = np.asarray(p0, dtype=np.float64); p1 = np.asarray(p1, dtype=np.float64)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    m = rbox(L, h, w, bevel, center_y=True).move(L / 2, 0, 0)
    m.paint(jitter(c, 0.05, rough)).wood(0)
    yaw = math.atan2(-d[2], d[0])
    pitch = math.asin(max(-1, min(1, d[1] / max(L, 1e-9))))
    m.rz(math.degrees(pitch)).ry(math.degrees(yaw)).move(*p0)
    return m


# ------------------------------------------------------------------ railing
def railing(p0, p1, h=1.0, spacing=1.5, c_post=WOOD_MID, c_rail=WOOD_LIGHT, finial=True, end_posts=(True, True),
            rails=(0.36, 0.68), post_w=0.13):
    p0 = np.asarray(p0, dtype=np.float64); p1 = np.asarray(p1, dtype=np.float64)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    n = max(1, int(round(L / spacing)))
    parts = []
    for i in range(n + 1):
        if (i == 0 and not end_posts[0]) or (i == n and not end_posts[1]):
            continue
        x = L * i / n
        big = (i == 0 or i == n)
        pw = post_w * (1.25 if big else 1.0)
        ph = h + (0.16 if big else 0.08)
        post = rbox(pw, ph, pw, 0.015).paint(jitter(c_post, 0.05, 0.68)).wood(1)
        post.grad_y(0.72, 1.0, 0, 0.35)
        parts.append(post.move(x, 0, 0))
        cap = rbox(pw + 0.05, 0.045, pw + 0.05, 0.015).paint(jitter(c_rail, 0.04, 0.6)).wood(0)
        parts.append(cap.move(x, ph, 0))
        if finial and big:
            parts.append(sphere(pw * 0.48, 10, 6, c=jitter(c_rail, 0.04, 0.5)).move(x, ph + 0.045 + pw * 0.42, 0))
    top = beam(L, 0.12, 0.07, c_rail).move(0, h - 0.035, 0)
    parts.append(top)
    for ry_ in rails:
        parts.append(beam(L, 0.05, 0.085, c_rail).move(0, ry_, 0))
    m = Mesh.merge(parts)
    yaw = math.degrees(math.atan2(-d[2], d[0]))
    m.ry(yaw).move(*p0)
    decals = []
    for i in range(n + 1):
        q = p0 + d * i / n
        decals.append((q[0], q[2], 0.42, 0.42, 0, 0.45))
    return {'s': m, 'decals': decals}


def rope_wrap(r=0.09, turns=4, y0=0.5, c=ROPE):
    return tube(helix(r, 0.05, turns, 12, y0), 0.022, 5, c=col(c, 0.85))


def rope_coil(R=0.2, n=5, c=ROPE):
    parts = [torus(R - 0.012 * i, 0.03, 16, 5, c=jitter(c, 0.05, 0.85)).move(0, 0.03 + i * 0.05, 0) for i in range(n)]
    return Mesh.merge(parts)


def life_ring(R=0.29, r=0.085):
    parts = []
    for i in range(8):
        a0 = i * math.pi / 4; a1 = a0 + math.pi / 4
        ang = np.linspace(a0, a1, 5)
        path = np.stack([R * np.cos(ang), R * np.sin(ang), np.zeros_like(ang)], axis=1)
        c = col(RED, 0.4) if i % 2 == 0 else col('#FFFAF2', 0.4)
        parts.append(tube(path, r, 10, c=c, caps=False))
    # rope loops around
    ang = np.linspace(0, 2 * math.pi, 41)
    rr = R + r + 0.02 + 0.03 * np.abs(np.sin(ang * 2))
    path = np.stack([rr * np.cos(ang), rr * np.sin(ang), np.zeros_like(ang)], axis=1)
    parts.append(tube(path, 0.014, 5, c=col(ROPE, 0.85), caps=False))
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        parts.append(torus(r + 0.012, 0.016, 10, 5, c=col(ROPE, 0.85)).rx(90).rz(math.degrees(a) + 90).move(R * math.cos(a), R * math.sin(a), 0))
    m = Mesh.merge(parts)
    m.shade(lambda v: 0.86 + 0.14 * np.clip(v[:, 1] / R * 0.5 + 0.5, 0, 1))
    return m


# ------------------------------------------------------------------ crates / planters / fruit
def crate(w=0.5, h=0.42, d=0.5, c=WOOD_LIGHT, open_top=True, cross=True):
    parts = []
    t = 0.035
    inner = jitter(mixc(c, '#6B4424', 0.45), 0.03, 0.8)
    parts.append(rbox(w - 0.03, h - 0.03, d - 0.03, 0.005).paint(inner).move(0, 0.01, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(rbox(0.06, h, 0.06, 0.012).paint(jitter(c, 0.05, 0.66)).wood(1).move(sx * (w / 2 - 0.02), 0, sz * (d / 2 - 0.02)))
    nsl = max(2, int(round(h / 0.14)))
    sh = h / nsl - 0.012
    for i in range(nsl):
        y = i * (h / nsl) + 0.006
        for sz in (-1, 1):
            parts.append(beam(w, t, sh, c).move(-w / 2, y, sz * (d / 2)))
        for sx in (-1, 1):
            parts.append(beam(d, t, sh, c).ry(90).move(sx * (w / 2), y, d / 2))
    if cross:
        for sz in (-1, 1):
            parts.append(beam_between((-w / 2 + 0.04, 0.04, sz * (d / 2 + 0.02)), (w / 2 - 0.04, h - 0.04, sz * (d / 2 + 0.02)), 0.02, 0.055, mixc(c, WOOD_MID, 0.4)))
    # top rim
    for sz in (-1, 1):
        parts.append(beam(w + 0.03, 0.05, 0.03, mixc(c, '#FFFFFF', 0.1)).move(-w / 2 - 0.015, h - 0.005, sz * (d / 2)))
    for sx in (-1, 1):
        parts.append(beam(d + 0.03, 0.05, 0.03, mixc(c, '#FFFFFF', 0.1)).ry(90).move(sx * (w / 2), h - 0.005, d / 2 + 0.015))
    m = Mesh.merge(parts)
    return {'s': m, 'decals': [(0, 0, w + 0.45, d + 0.45, 0, 0.6)]}


def fruit_pile(w, d, kinds=('orange',), y=0.0, n=14, r=0.062):
    cols = {'orange': '#F6922A', 'apple': '#E23B34', 'lemon': '#F9D53E', 'lime': '#8CC63F', 'peach': '#F9A66B',
            'tomato': '#E8452F', 'plum': '#7B4BA8', 'pear': '#C9D85A'}
    parts = []
    nx = max(1, int(w / (r * 2.05))); nz = max(1, int(d / (r * 2.05)))
    cnt = 0
    for layer in range(2):
        for i in range(nx - layer):
            for j in range(nz - layer):
                if layer == 1 and rnd() < 0.45:
                    continue
                k = kinds[int(RNG.integers(len(kinds)))]
                x = (i - (nx - layer - 1) / 2) * r * 2.05 + rnd(-0.008, 0.008)
                z = (j - (nz - layer - 1) / 2) * r * 2.05 + rnd(-0.008, 0.008)
                s = sphere(r * rnd(0.92, 1.05), 8, 5, c=jitter(cols[k], 0.06, 0.38))
                if k in ('lemon', 'pear'):
                    s.scale(1.2, 0.9, 0.9).ry(rnd(0, 180))
                s.shade(lambda v: 0.8 + 0.2 * np.clip(v[:, 1] / r * 0.5 + 0.5, 0, 1))
                parts.append(s.move(x, y + r + layer * r * 1.55, z))
                if k in ('apple', 'orange', 'tomato') and rnd() < 0.5:
                    parts.append(cyl(0.006, 0.03, 4, 0.001, c=col('#4E6B2A', 0.8)).move(x, y + r * 2 + layer * r * 1.55 - 0.008, z))
                cnt += 1
    return Mesh.merge(parts)


def fruit_crate(w=0.56, h=0.36, d=0.46, kinds=('orange',), c=WOOD_LIGHT):
    cr = crate(w, h, d, c)
    cr['s'] = cr['s'] + fruit_pile(w - 0.1, d - 0.1, kinds, y=h - 0.13)
    return cr


def planter_box(w=0.9, h=0.5, d=0.5, c=WOOD_MID):
    cr = crate(w, h, d, c, cross=True)
    soil = rbox(w - 0.06, 0.05, d - 0.06, 0.01).paint(col('#4B3220', 0.95)).move(0, h - 0.07, 0)
    cr['s'] = cr['s'] + soil
    return cr


def leaf_clump(r=0.3, n=26, c0=GREEN_D, c1=GREEN, squash=0.75):
    """low bush made of small leaf cards around a dark core (wind kind)"""
    parts = [blob(r * 0.78, 8, 5, noise=0.15, c=col(mixc(c0, '#1F5A2A', 0.4), 0.85), squash=squash).move(0, r * 0.25, 0)]
    for i in range(n):
        th = rnd(0, 2 * math.pi); ph = rnd(0.05, 1.25)
        dirv = np.array([math.cos(th) * math.sin(ph), math.cos(ph) * squash, math.sin(th) * math.sin(ph)])
        p = dirv * r * rnd(0.75, 1.0)
        L = r * rnd(0.55, 0.85); wd = L * 0.42
        t = np.linspace(0, 1, 4)
        wprof = np.sin(np.pi * (t * 0.9 + 0.05)) * wd
        P = np.zeros((4, 3, 3))
        P[:, 0, 0] = -wprof; P[:, 2, 0] = wprof
        P[:, :, 2] = (t * L)[:, None]
        P[:, 1, 1] = -0.03
        P[:, :, 1] += (-(t ** 2) * L * 0.35)[:, None]
        lf = surface(P, hint=(0, 1, 0))
        cc = mixc(c0, c1, rnd(0.2, 1.0)); cc[3] = 0.6
        lf.paint(cc)
        lf.c[:, :3] *= (0.8 + 0.3 * lf.uv[:, 0])[:, None]
        lf = lf.double_sided(0.7)
        lf.rx(-math.degrees(math.asin(max(-1, min(1, dirv[1])))) * 0.6 + 10).ry(-math.degrees(th) + 90)
        lf.move(p[0], p[1] + r * 0.3, p[2])
        parts.append(lf)
    m = Mesh.merge(parts)
    m.c[:, :3] = np.clip(m.c[:, :3], 0, 1)
    m.sway(lambda v: 0.012 + 0.02 * np.clip(v[:, 1] / max(r, 1e-6), 0, 1.5))
    return m.fix_winding()


def hydrangea(r=0.42, colors=('#F45FA4', '#F987BE', '#E9479A', '#FBA6CF'), n=11, leaf=(GREEN_D, GREEN)):
    """returns wind foliage + puff instances"""
    m = leaf_clump(r, 30, leaf[0], leaf[1])
    puffs = []
    for i in range(n):
        th = rnd(0, 2 * math.pi); ph = rnd(0.0, 1.15)
        dirv = np.array([math.cos(th) * math.sin(ph), math.cos(ph) * 0.8, math.sin(th) * math.sin(ph)])
        p = dirv * r * rnd(0.78, 0.98) + np.array([0, r * 0.38, 0])
        puffs.append((p, r * rnd(0.26, 0.36), colors[int(RNG.integers(len(colors)))]))
    return {'w': m, 'puffs': puffs}


def star_flower(r=0.05, c='#9B6BE0', centre='#FFE27A'):
    parts = []
    for i in range(5):
        a = i * 2 * math.pi / 5
        pts = np.array([[0, 0, 0], [r * 0.45, 0.012, -r * 0.3], [r, 0.02, 0], [r * 0.45, 0.012, r * 0.3]])
        parts.append(poly(pts, (0, 1, 0), c=jitter(c, 0.06, 0.6), double=True, back_mul=0.75).ry(math.degrees(a)))
    parts.append(sphere(r * 0.24, 6, 4, c=col(centre, 0.5)).scale(1, 0.6, 1).move(0, 0.012, 0))
    return Mesh.merge(parts)


def star_flower_bush(r=0.36, n=16, colors=('#9B6BE0', '#B48AF0', '#7E55D0', '#C7A3F5'), leaf=(GREEN_D, GREEN)):
    m = [leaf_clump(r, 28, leaf[0], leaf[1])]
    for i in range(n):
        th = rnd(0, 2 * math.pi); ph = rnd(0.0, 1.2)
        dirv = np.array([math.cos(th) * math.sin(ph), math.cos(ph) * 0.8, math.sin(th) * math.sin(ph)])
        p = dirv * r * rnd(0.95, 1.12) + np.array([0, r * 0.36, 0])
        f = star_flower(r * rnd(0.17, 0.24), colors[int(RNG.integers(len(colors)))])
        f.rx(math.degrees(ph) * 0.8).ry(-math.degrees(th) + 90).move(*p)
        f.sway(0.03)
        m.append(f)
    return {'w': Mesh.merge(m).fix_winding()}


def flower_planter(w=0.9, h=0.5, d=0.5, kind='hydrangea', colors=None, c=WOOD_MID):
    box = planter_box(w, h, d, c)
    out = dict(box)
    n = max(1, int(round(w / 0.55)))
    wparts = []; puffs = []
    for i in range(n):
        x = (i - (n - 1) / 2) * (w / n)
        r = min(w / n, d) * rnd(0.62, 0.72)
        if kind == 'hydrangea':
            b = hydrangea(r, colors or ('#F45FA4', '#F987BE', '#E9479A', '#FBA6CF'))
        else:
            b = star_flower_bush(r, 16, colors or ('#9B6BE0', '#B48AF0', '#7E55D0', '#C7A3F5'))
        wparts.append(b['w'].placed((x, h - 0.06, rnd(-0.03, 0.03))))
        for (p, s, cc) in b.get('puffs', []):
            puffs.append((np.asarray(p) + np.array([x, h - 0.06, 0]), s, cc))
    out['w'] = Mesh.merge(wparts)
    if puffs:
        out['puffs'] = puffs
    return out


def flower_pot(r=0.2, h=0.3, kind='hydrangea', colors=None, pot='#D9794F'):
    p = lathe([(0, 0), (r * 0.7, 0), (r * 0.72, 0.01), (r, h - 0.05), (r * 1.08, h - 0.05), (r * 1.08, h), (r * 0.92, h), (r * 0.9, h - 0.03), (0, h - 0.03)], 14)
    p.paint(col(pot, 0.75)).grad_y(0.8, 1.0)
    b = hydrangea(r * 1.5, colors or ('#F45FA4', '#F987BE', '#E9479A')) if kind == 'hydrangea' else star_flower_bush(r * 1.4, 12, colors or ('#9B6BE0', '#B48AF0'))
    out = {'s': p, 'w': b['w'].placed((0, h - 0.04, 0)), 'decals': [(0, 0, r * 3.4, r * 3.4, 0, 0.55)]}
    if 'puffs' in b:
        out['puffs'] = [(np.asarray(q) + np.array([0, h - 0.04, 0]), s, c) for (q, s, c) in b['puffs']]
    return out


# ------------------------------------------------------------------ cloth: awning, bunting
def awning(width, depth, drop, y_back, n_stripes=9, c_a=PINK, c_b=WHITE, valance=0.2, sag=0.05, rough=0.78, under_mul=0.86):
    """striped awning: back edge at z=0,y=y_back (x centred), sloping to z=depth, y=y_back-drop, scalloped valance."""
    parts = []
    sw = width / n_stripes
    nt = 6
    for i in range(n_stripes):
        xa = -width / 2 + i * sw; xb = xa + sw
        c = col(c_a if i % 2 == 0 else c_b, rough)
        t = np.linspace(0, 1, nt)
        P = np.zeros((nt, 2, 3))
        P[:, 0, 0] = xa; P[:, 1, 0] = xb
        P[:, :, 2] = (t * depth)[:, None]
        P[:, :, 1] = (y_back - drop * t - sag * np.sin(np.pi * t))[:, None]
        top = surface(P, hint=(0, 1, 0.3))
        top.paint(c)
        top.c[:, :3] *= (0.93 + 0.07 * (1 - np.abs(top.uv[:, 0] - 0.5) * 2))[:, None]
        under = top.copy(); under.n = -under.n; under.c[:, :3] *= under_mul
        under.c[:, :3] = under.c[:, :3] * np.array([1.0, 0.93, 0.9])
        parts += [top, under]
        # valance with a round scallop
        yv = y_back - drop
        k = 7
        ang = np.linspace(0, math.pi, k)
        pts = [[xa, yv, depth], [xb, yv, depth]]
        for a in ang:
            pts.append([xb - (sw / 2) * (1 - math.cos(a)), yv - valance * 0.55 - (sw / 2) * math.sin(a) * (valance * 0.45 / (sw / 2)), depth + 0.005])
        v = poly(np.array(pts), (0, 0.1, 1), c=c, double=True, back_mul=under_mul)
        v.shade(lambda q: 0.9 + 0.1 * np.clip((q[:, 1] - (yv - valance)) / valance, 0, 1))
        parts.append(v)
    m = Mesh.merge(parts)
    m.fix_winding()
    return m


def bunting(p0, p1, sag=0.25, n=9, colors=PASTELS, size=(0.2, 0.26), string_c='#F4EFE4', string_r=0.008):
    path = catenary(p0, p1, sag, n * 2 + 1)
    s = tube(path, string_r, 4, c=col(string_c, 0.8))
    flags = []
    d = np.asarray(p1, dtype=np.float64) - np.asarray(p0, dtype=np.float64)
    side = _n3(np.cross(d, [0, 1, 0]))
    for i in range(n):
        a = path[i * 2 + 0] * 0.15 + path[i * 2 + 1] * 0.85 if False else path[i * 2 + 1]
        t = _n3(path[min(i * 2 + 2, len(path) - 1)] - path[i * 2])
        w, h = size
        pts = np.array([a - t * w / 2, a + t * w / 2, a + np.array([0, -h, 0]) + side * rnd(-0.03, 0.03)])
        c = col(colors[i % len(colors)], 0.75)
        f = poly(pts, side, c=c, double=True, back_mul=0.85)
        f.sway(lambda v, ay=a[1], hh=h: np.clip((ay - v[:, 1]) / hh, 0, 1) * 0.035)
        flags.append(f)
    return {'s': s, 'w': Mesh.merge(flags).fix_winding()}


def _n3(a):
    a = np.asarray(a, dtype=np.float64)
    return a / max(np.linalg.norm(a), 1e-9)


def string_lights(p0, p1, sag=0.5, n=8, bulb_scale=0.11, colors=('#FFE7A3',), wire_c='#3A3D48', wire_r=0.013):
    path = catenary(p0, p1, sag, max(n * 2 + 1, 12))
    wire = tube(path, wire_r, 4, c=col(wire_c, 0.6), caps=False)
    bulbs = []
    for i in range(n):
        t = (i + 0.5) / n
        fi = t * (len(path) - 1)
        i0 = int(fi); fr = fi - i0
        p = path[i0] * (1 - fr) + path[min(i0 + 1, len(path) - 1)] * fr
        bulbs.append((p, bulb_scale, colors[i % len(colors)]))
    return {'s_noshadow': wire, 'bulbs': bulbs}


# ------------------------------------------------------------------ ice-cream sculpture
def soft_serve(h=1.5, c_a=PINK_L, c_b='#FFF6EE'):
    """giant soft-serve cone, total height h, base (cone tip) at y=0"""
    ch = h * 0.46                      # waffle cone height
    cr = h * 0.2
    parts = []
    cone = lathe([(0.02, 0), (cr * 0.2, ch * 0.18), (cr, ch), (cr * 1.07, ch), (cr * 1.07, ch + h * 0.035), (cr * 0.9, ch + h * 0.035), (0, ch + h * 0.035)], 20)
    cone.paint(col('#E3A452', 0.7))
    cone.shade(lambda v: 0.8 + 0.2 * np.clip(v[:, 1] / ch, 0, 1))
    parts.append(cone)
    # waffle ridges: two families of spirals
    for sgn in (-1, 1):
        for k in range(7):
            t = np.linspace(0.12, 1.0, 9)
            a = sgn * t * 2.2 + k * 2 * math.pi / 7
            rr = cr * t * 1.012
            path = np.stack([rr * np.cos(a), t * ch, rr * np.sin(a)], axis=1)
            parts.append(tube(path, h * 0.011, 4, c=col('#C98538', 0.7), caps=False))
    # swirl
    sh = h - ch - h * 0.02
    nu, nv = 40, 22
    u = np.linspace(0, 1, nu)[:, None]
    th = np.linspace(0, 2 * math.pi, nv)[None, :]
    tiers = 3.2
    env = (1 - u) ** 0.65
    bulge = 0.80 + 0.20 * np.abs(np.sin(np.pi * u * tiers)) ** 0.7
    twist = u * 5.0
    lobes = 1.0 + 0.085 * np.cos(5 * (th + twist))
    R = cr * 1.22 * env * bulge * lobes + 0.004
    y = ch + h * 0.03 + sh * (u ** 0.92) + 0 * th
    tipx = (u ** 3) * cr * 0.28
    P = np.stack([R * np.cos(th) + tipx, y, R * np.sin(th)], axis=2)
    sw = surface(P, outward_from=(0, ch + sh * 0.4, 0))
    stripe = (np.cos(2.5 * (th + twist * 1.0) + 0.6) > 0.15) & (u > 0.0)
    ca = col(c_a, 0.42); cb = col(c_b, 0.42)
    cc = np.where(stripe.reshape(-1)[:, None], ca[None, :], cb[None, :])
    sw.c[:] = cc
    groove = (0.80 + 0.20 * (0.5 + 0.5 * np.cos(5 * (th + twist)))) * (0.90 + 0.10 * np.abs(np.sin(np.pi * u * tiers)))
    sw.c[:, :3] *= groove.reshape(-1)[:, None]
    parts.append(sw)
    return Mesh.merge(parts).fix_winding()


def donut(R=0.45, r=0.2):
    """giant frosted donut standing upright (ring in XY plane)"""
    d = torus(R, r, 28, 12, c=col('#E7A95B', 0.6)).rx(90)
    ang = np.linspace(0, 2 * math.pi, 29)
    wob = 1 + 0.10 * np.sin(ang * 6)
    icing_path = np.stack([R * np.cos(ang), R * np.sin(ang), np.full_like(ang, r * 0.32)], axis=1)
    ic = tube(icing_path, r * 0.86 * wob, 10, c=col('#F58FB3', 0.3), caps=False, closed=True)
    parts = [d, ic]
    cols = ['#FFFFFF', '#FFE066', '#7FD6F2', '#9BE08A', '#FF9E6B']
    for i in range(26):
        a = rnd(0, 2 * math.pi); rr = R + rnd(-0.55, 0.55) * r
        s = rbox(0.022, 0.07, 0.022, 0.009, center_y=True).paint(col(cols[i % 5], 0.4)).rz(rnd(0, 180))
        parts.append(s.move(rr * math.cos(a), rr * math.sin(a), r * 0.32 + r * 0.84 * math.sqrt(max(0.05, 1 - ((rr - R) / (r * 0.9)) ** 2))))
    return Mesh.merge(parts)


def candy_jar(r=0.11, h=0.26, lid=RED, candies=('#F45F7A', '#FFD34F', '#7FD67A', '#6FC7F2', '#FF9F4F', '#C78AF0')):
    glass = lathe([(0, 0.005), (r * 0.85, 0.005), (r, 0.03), (r * 1.04, h * 0.45), (r * 0.98, h * 0.78), (r * 0.72, h * 0.92), (r * 0.72, h)], 14)
    parts = []
    for i in range(46):
        yy = rnd(0.03, h * 0.72)
        rr = r * 0.82 * math.sqrt(rnd(0.05, 1))
        a = rnd(0, 2 * math.pi)
        parts.append(sphere(r * 0.2, 6, 4, c=jitter(candies[i % len(candies)], 0.05, 0.35)).move(rr * math.cos(a), yy, rr * math.sin(a)))
    parts.append(cyl(r * 0.8, 0.045, 12, 0.012, c=col(lid, 0.35)).move(0, h - 0.005, 0))
    parts.append(sphere(r * 0.2, 8, 5, c=col(lid, 0.35)).move(0, h + 0.05, 0))
    return {'s': Mesh.merge(parts), 'g': glass}


def chalkboard(w=0.5, h=0.68, lean=12, motif='icecream'):
    """wooden framed chalkboard leaning back, chalk drawing made of thin tubes (no text)"""
    parts = []
    slate = rbox(w, h, 0.03, 0.006).paint(col('#2E3B46', 0.85))
    slate.shade(lambda v: 0.9 + 0.2 * np.clip(v[:, 1] / h, 0, 1))
    parts.append(slate)
    fw = 0.045
    fc = '#D9A766'
    parts.append(beam(w + fw, 0.05, fw, fc).move(-(w + fw) / 2, -fw / 2 + 0.0, 0))
    parts.append(beam(w + fw, 0.05, fw, fc).move(-(w + fw) / 2, h - fw / 2, 0))
    for sx in (-1, 1):
        parts.append(beam(h, 0.05, fw, fc).rz(90).move(sx * w / 2 + fw / 2 * 0 , 0, 0).move(-fw / 2 * 0, 0, 0))
    z = 0.02
    chalk = col('#F7F3EA', 0.9)

    def line(pts, c=chalk, r=0.007):
        P = np.array([[p[0], p[1], z] for p in pts], dtype=np.float64)
        return tube(P, r, 4, c=c, caps=False)
    cx, by = 0.0, h * 0.14
    if motif == 'icecream':
        cw, chh = w * 0.2, h * 0.36
        parts.append(line([(cx - cw, by + chh), (cx, by), (cx + cw, by + chh), (cx - cw, by + chh)]))
        for k in (0.33, 0.66):
            parts.append(line([(cx - cw * (1 - k), by + chh * (1 - k)), (cx + cw * k, by + chh)], r=0.004))
            parts.append(line([(cx + cw * (1 - k), by + chh * (1 - k)), (cx - cw * k, by + chh)], r=0.004))
        y0 = by + chh
        for i, (rw, rh) in enumerate([(1.25, 0.11), (0.95, 0.10), (0.62, 0.09)]):
            a = np.linspace(-0.25, math.pi + 0.25, 12)
            pts = [(cx + cw * rw * math.cos(t), y0 + h * rh * 0.9 * math.sin(t) + 0.0) for t in a]
            parts.append(line(pts, c=col('#F9B8CE', 0.9) if i % 2 == 0 else chalk))
            y0 += h * rh * 0.82
        parts.append(line([(cx, y0), (cx + cw * 0.25, y0 + h * 0.05), (cx - cw * 0.05, y0 + h * 0.07)]))
    elif motif == 'fish':
        a = np.linspace(0, 2 * math.pi, 20)
        parts.append(line([(cx - 0.02 + w * 0.26 * math.cos(t), h * 0.5 + h * 0.14 * math.sin(t)) for t in a]))
        parts.append(line([(cx + w * 0.22, h * 0.5), (cx + w * 0.36, h * 0.62), (cx + w * 0.36, h * 0.38), (cx + w * 0.22, h * 0.5)]))
    m = Mesh.merge(parts)
    m.rx(-lean)
    # back leg
    leg = beam(h * 0.95, 0.04, 0.03, '#C8935A').rz(90).rx(lean * 1.6).move(0, 0, -0.02)
    return {'s': m + leg, 'decals': [(0, -0.08, w + 0.3, 0.5, 0, 0.5)]}


# ------------------------------------------------------------------ stall
def stall(W=2.6, D=1.6, c_base=PINK, c_panel=PINK_L, c_trim=CREAM, c_aw_a=PINK, c_aw_b=WHITE, wood=WOOD_LIGHT,
          topper=None, counter_items=True, interior='#FFE2A0'):
    """market stall: front = +Z. Returns prop dict. topper: Mesh placed on the roof."""
    P = []
    ch = 0.98                                  # counter height
    post_h = 2.35
    # floor / plinth
    P.append(rbox(W + 0.1, 0.06, D + 0.1, 0.02).paint(col(c_trim, 0.6)))
    # front base with panels
    front = rbox(W, ch - 0.06, 0.1, 0.02).paint(col(c_base, 0.55)).move(0, 0.06, D / 2 - 0.05)
    front.grad_y(0.78, 1.0, 0.06, 0.5)
    P.append(front)
    npan = 3
    pw = (W - 0.3) / npan
    for i in range(npan):
        x = (i - (npan - 1) / 2) * (pw + 0.04)
        P.append(rbox(pw - 0.06, ch - 0.34, 0.035, 0.016).paint(col(c_panel, 0.5)).move(x, 0.2, D / 2 + 0.01))
        P.append(rbox(pw - 0.2, ch - 0.48, 0.03, 0.012).paint(col(mixc(c_panel, '#FFFFFF', 0.35), 0.5)).move(x, 0.27, D / 2 + 0.03))
    for sx in (-1, 1):
        side = rbox(0.1, ch - 0.06, D, 0.02).paint(col(c_base, 0.55)).move(sx * (W / 2 - 0.05), 0.06, 0)
        side.grad_y(0.78, 1.0, 0.06, 0.5)
        P.append(side)
        P.append(rbox(0.035, ch - 0.34, D - 0.4, 0.016).paint(col(c_panel, 0.5)).move(sx * (W / 2 + 0.01), 0.2, 0))
    # counter top
    top = rbox(W + 0.22, 0.07, 0.62, 0.025).paint(col('#FFF4E2', 0.4)).move(0, ch, D / 2 - 0.2)
    P.append(top)
    P.append(rbox(W + 0.18, 0.05, 0.56, 0.02).paint(col(wood, 0.6)).wood(0).move(0, ch - 0.05, D / 2 - 0.2))
    for sx in (-1, 1):
        P.append(rbox(0.3, 0.07, D - 0.3, 0.025).paint(col('#FFF4E2', 0.4)).move(sx * (W / 2 - 0.08), ch, -0.2))
    # back wall (planks) + warm interior
    nb = 8
    for i in range(nb):
        x = -W / 2 + (i + 0.5) * W / nb
        b = rbox(W / nb - 0.012, post_h, 0.07, 0.012).paint(jitter(mixc(c_trim, interior, 0.35), 0.03, 0.7)).wood(1, strength=0.5)
        b.grad_y(0.62, 1.0, 0, 1.3)
        P.append(b.move(x, 0, -D / 2 + 0.035))
    glow = rbox(W - 0.3, post_h - ch - 0.25, 0.02, 0.0).paint(col(interior, 0.8)).emit(0.55).move(0, ch + 0.1, -D / 2 + 0.085)
    P.append(glow)
    # shelf with cups / cones
    P.append(rbox(W - 0.5, 0.04, 0.24, 0.012).paint(col(wood, 0.6)).wood(0).move(0, ch + 0.62, -D / 2 + 0.2))
    cupc = ['#F9A8C4', '#8FD3F4', '#FFD86E', '#A5E3B0', '#FFFFFF']
    nc = int((W - 0.7) / 0.17)
    for i in range(nc):
        x = (i - (nc - 1) / 2) * 0.17
        if i % 4 == 3:
            P.append(lathe([(0.005, 0), (0.045, 0.16), (0.0, 0.16)], 8, c=col('#E3A452', 0.7)).move(x, ch + 0.66, -D / 2 + 0.2))
        else:
            P.append(cyl(0.05, 0.11, 8, 0.01, c=col(cupc[i % 5], 0.45), r_top=0.062).move(x, ch + 0.66, -D / 2 + 0.2))
    # posts
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = rbox(0.1, post_h, 0.1, 0.02).paint(col(c_trim, 0.5))
            p.grad_y(0.85, 1.0, 0, 0.6)
            P.append(p.move(sx * (W / 2 - 0.05), 0, sz * (D / 2 - 0.05)))
    # roof: fascia + slab
    P.append(rbox(W + 0.16, 0.2, D + 0.16, 0.03).paint(col(c_trim, 0.55)).move(0, post_h, 0))
    P.append(rbox(W + 0.3, 0.07, D + 0.3, 0.03).paint(col(wood, 0.6)).wood(0).move(0, post_h + 0.2, 0))
    P.append(rbox(W + 0.02, 0.06, D + 0.02, 0.02).paint(col(c_base, 0.55)).move(0, post_h + 0.27, 0))
    static = Mesh.merge(P)
    out = {'s': static}
    # awning (cloth -> static bucket for crisp AO, valance sways little so keep static)
    aw = awning(W + 0.36, 1.05, 0.5, post_h + 0.2, n_stripes=max(7, int(round((W + 0.36) / 0.3)) | 1), c_a=c_aw_a, c_b=c_aw_b)
    aw.move(0, 0, D / 2 + 0.05)
    out['s'] = out['s'] + aw
    # awning support arms
    for sx in (-1, 1):
        arm = beam_between((sx * (W / 2 + 0.12), post_h - 0.25, D / 2), (sx * (W / 2 + 0.12), post_h - 0.34, D / 2 + 1.05), 0.03, 0.03, '#FFFFFF')
        out['s'] = out['s'] + arm
    if topper is not None:
        out['s'] = out['s'] + topper.placed((0, post_h + 0.33, 0))
    out['decals'] = [(0, 0.1, W + 1.0, D + 1.0, 0, 0.75), (0, D / 2 + 0.6, W + 0.4, 1.1, 0, 0.35)]
    out['dims'] = None
    del out['dims']
    return out


# ------------------------------------------------------------------ trees
def palm_frond(L=1.9, width=0.5, droop=1.0, n=14, c0=GREEN_D, c1=GREEN_L):
    """frond along +Z from origin, arcing up then drooping"""
    t = np.linspace(0, 1, n + 1)
    ang = np.radians(38) - np.radians(38 + 62 * droop) * (t ** 1.25)
    dz = np.cos(ang); dy = np.sin(ang)
    seg = L / n
    z = np.concatenate([[0], np.cumsum(dz[:-1] * seg)]); y = np.concatenate([[0], np.cumsum(dy[:-1] * seg)])
    rib_pts = np.stack([np.zeros(n + 1), y, z], axis=1)
    parts = [tube(rib_pts, np.linspace(0.028, 0.006, n + 1), 4, c=col(mixc(c0, '#C9C05A', 0.35), 0.6), caps=False)]
    leaf = []
    for i in range(1, n + 1):
        tt = t[i]
        l = width * (math.sin(math.pi * (tt * 0.82 + 0.12)) ** 0.6) * rnd(0.9, 1.08)
        b0 = rib_pts[i - 1] * 0.35 + rib_pts[i] * 0.65; b1 = rib_pts[i]
        fwd = _n3(rib_pts[i] - rib_pts[i - 1])
        for sx in (-1, 1):
            out = np.array([sx, 0, 0.0])
            mid = (b0 + b1) / 2 + out * l * 0.5 + fwd * l * 0.16 + np.array([0, -l * 0.10, 0])
            tip = (b0 + b1) / 2 + out * l + fwd * l * 0.34 + np.array([0, -l * 0.42, 0])
            wv = fwd * (seg * 0.42)
            pts = np.array([b0, b1 + fwd * seg * 0.1, mid + wv, tip, mid - wv * 0.6])
            cc = mixc(c0, c1, min(1.0, tt * 0.75 + rnd(0, 0.3))); cc[3] = 0.55
            f = poly(pts, (0, 1, 0), c=cc)
            f.c[3:4, :3] *= 1.15
            f.recalc_normals()
            f.sway(lambda v, tt=tt: 0.02 + 0.07 * tt + 0.05 * np.abs(v[:, 0]) / max(width, 1e-6))
            leaf.append(f)
    lm = Mesh.merge(leaf)
    lm.c[:, :3] = np.clip(lm.c[:, :3], 0, 1)
    lm = lm.double_sided(0.72)
    rib = parts[0]; rib.sway(lambda v: 0.02 + 0.07 * np.clip(v[:, 2] / L, 0, 1))
    return (rib + lm).fix_winding()


def palm(h=5.5, lean=0.6, fronds=11, frond_len=2.0, crown_only=False, trunk_c=('#B98A55', '#9C7044')):
    k = 16
    t = np.linspace(0, 1, k + 1)
    path = np.stack([lean * (t ** 1.6), h * t, 0.25 * lean * np.sin(t * 2.0)], axis=1)
    r = 0.17 * (1 - 0.42 * t) * (1 + 0.07 * ((np.arange(k + 1) % 2) * 2 - 1)) + 0.05 * np.exp(-t * 9)
    trunk = tube(path, r, 9, caps=False)
    ring = (np.floor(trunk.uv[:, 0] / (h / k) + 0.5).astype(int) % 2)
    ca = col(trunk_c[0], 0.8); cb = col(trunk_c[1], 0.8)
    trunk.c[:] = np.where(ring[:, None] == 0, ca[None, :], cb[None, :])
    trunk.shade(lambda v: 0.8 + 0.2 * np.clip(v[:, 1] / h, 0, 1))
    top = path[-1]
    fr = []
    for i in range(fronds):
        a = i * 360.0 / fronds + rnd(-12, 12)
        f = palm_frond(frond_len * rnd(0.85, 1.1), frond_len * 0.27, droop=rnd(0.75, 1.15))
        f.rx(-rnd(-8, 28)).ry(a).move(*top)
        fr.append(f)
    # coconuts / crown knob
    knob = blob(0.2, 8, 5, 0.1, c=col('#7A5A34', 0.8)).move(top[0], top[1] - 0.05, top[2])
    out = {'w': Mesh.merge(fr)}
    if not crown_only:
        out['s'] = trunk + knob
        out['decals'] = [(0, 0, 0.9, 0.9, 0, 0.6)]
    return out


def broad_leaf_plant(n=7, L=1.1, w=0.34, c0=GREEN_D, c1=GREEN_L):
    """tropical broad-leaf plant (banana / bird-of-paradise like)"""
    parts = []
    for i in range(n):
        a = i * 360.0 / n + rnd(-15, 15)
        ll = L * rnd(0.75, 1.1)
        nu = 8
        t = np.linspace(0, 1, nu)
        ang = np.radians(rnd(55, 78)) - np.radians(rnd(60, 105)) * (t ** 1.3)
        seg = ll / (nu - 1)
        z = np.concatenate([[0], np.cumsum(np.cos(ang[:-1]) * seg)]); y = np.concatenate([[0], np.cumsum(np.sin(ang[:-1]) * seg)])
        wp = w * np.sin(np.pi * np.clip(t * 1.02, 0, 1)) ** 0.55 * (t > 0.16) + 0.012
        P = np.zeros((nu, 3, 3))
        P[:, 0, 0] = -wp; P[:, 2, 0] = wp
        P[:, :, 1] = y[:, None]; P[:, :, 2] = z[:, None]
        P[:, 0, 1] += wp * 0.28; P[:, 2, 1] += wp * 0.28
        lf = surface(P, hint=(0, 1, 0))
        cc = mixc(c0, c1, rnd(0.25, 0.95)); cc[3] = 0.5
        lf.paint(cc)
        lf.c[:, :3] *= (0.82 + 0.25 * (1 - np.abs(lf.uv[:, 1] - 0.5) * 2))[:, None]
        lf.c[:, :3] = np.clip(lf.c[:, :3], 0, 1)
        lf = lf.double_sided(0.7)
        lf.sway(lambda v, ll=ll: 0.015 + 0.05 * np.clip(v[:, 2] / ll, 0, 1))
        lf.ry(a)
        parts.append(lf)
    return {'w': Mesh.merge(parts).fix_winding()}


def round_tree(h=2.2, r=0.9, c0=GREEN_D, c1=GREEN, trunk='#8A5E3A'):
    tr = tube(np.array([[0, 0, 0], [0.03, h * 0.5, 0], [0, h * 0.7, 0]]), [0.09, 0.07, 0.05], 7, c=col(trunk, 0.8))
    parts = []
    for i in range(5):
        b = blob(r * rnd(0.55, 0.8), 9, 6, 0.16, c=col(mixc(c0, c1, rnd(0.2, 0.9)), 0.8))
        b.shade(lambda v: 0.7 + 0.3 * np.clip((v[:, 1] + r) / (2 * r), 0, 1))
        a = rnd(0, 2 * math.pi)
        parts.append(b.move(math.cos(a) * r * 0.42 * (i > 0), h * 0.72 + rnd(-0.1, 0.3) * r + (0.3 * r if i == 0 else 0), math.sin(a) * r * 0.42 * (i > 0)))
    return {'s': tr + Mesh.merge(parts)}


def pine(h=3.0, r=0.9, c0='#2F7A4A', c1='#4E9A57', tiers=5):
    parts = [cyl(0.09 * h / 3, h * 0.25, 7, 0.01, c=col('#7A5236', 0.85))]
    for i in range(tiers):
        t = i / (tiers - 1)
        rr = r * (1 - 0.72 * t)
        y0 = h * (0.16 + 0.62 * t)
        hh = h * 0.36 * (1 - 0.3 * t)
        cone = lathe([(0, y0 - 0.02), (rr * 0.5, y0 - 0.02), (rr, y0), (rr * 0.55, y0 + hh * 0.45), (0.02, y0 + hh), (0, y0 + hh)], 9)
        cc = mixc(c0, c1, t * 0.8 + rnd(0, 0.2)); cc[3] = 0.85
        cone.paint(cc)
        cone.shade(lambda v, y0=y0, hh=hh: 0.72 + 0.34 * np.clip((v[:, 1] - y0) / hh, 0, 1))
        parts.append(cone)
    m = Mesh.merge(parts)
    m.c[:, :3] = np.clip(m.c[:, :3], 0, 1)
    return m


# ------------------------------------------------------------------ sky / far
def cloud(w=30.0, h=7.0, d=8.0, n=7):
    parts = []
    for i in range(n):
        t = (i + 0.5) / n
        env = math.sin(math.pi * (t * 0.9 + 0.05)) ** 0.8
        r = h * 0.5 * (0.45 + 0.55 * env) * rnd(0.85, 1.15)
        b = blob(r, 12, 8, 0.10, freq=1.6)
        b.v[:, 1] = np.maximum(b.v[:, 1], -r * 0.22)
        b.scale(1.25, 0.9, d / h * 0.8)
        b.recalc_normals()
        parts.append(b.move((t - 0.5) * w, r * 0.22 + rnd(-0.1, 0.25) * h * env, rnd(-0.15, 0.15) * d))
    for i in range(n // 2):
        t = rnd(0.2, 0.8)
        r = h * 0.3 * rnd(0.8, 1.2)
        b = blob(r, 10, 7, 0.10, freq=1.6).scale(1.2, 0.85, 1.0)
        parts.append(b.move((t - 0.5) * w, h * 0.42 * rnd(0.7, 1.1), rnd(-0.1, 0.3) * d))
    m = Mesh.merge(parts)
    m.paint('#FFFFFF', 0.0)
    return m.fix_winding()


def hills_ring(R=300.0, a0=0, a1=360, h=18.0, n=90, c_top='#8FC3D8', c_bot='#A9D4E6', seed_=3, y0=-2.0, rough=0.95):
    rr = np.random.default_rng(seed_)
    a = np.radians(np.linspace(a0, a1, n))
    ph = rr.uniform(0, 6.28, 5)
    prof = np.zeros(n)
    for k in range(5):
        prof += (0.5 ** k) * np.sin(a * (3 + k * 4.3) * (360.0 / max(a1 - a0, 1)) * 0.5 + ph[k])
    prof = (prof - prof.min()) / (prof.max() - prof.min())
    prof = 0.25 + 0.75 * prof ** 1.3
    P = np.zeros((n, 3, 3))
    for j, (f, off) in enumerate([(0.0, 0.0), (0.75, 0.0), (1.0, 6.0)]):
        P[:, j, 0] = (R + off * 3) * np.cos(a); P[:, j, 2] = (R + off * 3) * np.sin(a)
        P[:, j, 1] = y0 + h * prof * f
    m = surface(P, outward_from=(0, 1e5, 0))
    m.n = -m.n
    # face toward centre
    cen = np.array([0, 0, 0.0])
    to_c = cen - m.v; to_c[:, 1] = 0
    dots = np.einsum('ij,ij->i', m.n, to_c)
    if dots.mean() < 0:
        m.n = -m.n
    ct = col(c_top, rough); cb = col(c_bot, rough)
    tt = np.clip((m.v[:, 1] - y0) / h, 0, 1)
    m.c[:] = cb[None, :] * (1 - tt)[:, None] + ct[None, :] * tt[:, None]
    return m.fix_winding()


def rock(r=1.0, c='#9B9488', squash=0.75, flat=True):
    b = blob(r, 8, 5, 0.3, c=jitter(c, 0.06, 0.9), squash=squash, freq=1.7)
    b.shade(lambda v: 0.72 + 0.34 * np.clip(v[:, 1] / (r * squash) * 0.5 + 0.5, 0, 1))
    b.c[:, :3] = np.clip(b.c[:, :3], 0, 1)
    return b.flat() if flat else b


def island(r=7.0, h=2.6, rock_c='#A39A8C', grass=(GREEN_D, GREEN), trees=5):
    parts = []
    for i in range(11):
        a = i * 2 * math.pi / 11 + rnd(-0.2, 0.2)
        rr = r * rnd(0.55, 0.85)
        parts.append(rock(r * rnd(0.28, 0.42), rock_c, rnd(0.6, 0.9)).move(rr * math.cos(a), rnd(-0.2, 0.3), rr * math.sin(a)))
    core = blob(r * 0.8, 12, 7, 0.14, c=col(mixc(rock_c, '#7C6F5E', 0.3), 0.9), squash=h / r * 0.9)
    parts.append(core.move(0, 0.1, 0))
    g = blob(r * 0.74, 12, 7, 0.12, c=col(grass[1], 0.85), squash=h / r * 0.75).move(0, h * 0.42, 0)
    g.shade(lambda v: 0.75 + 0.3 * np.clip(v[:, 1] / h, 0, 1))
    g.c[:, :3] = np.clip(g.c[:, :3], 0, 1)
    parts.append(g)
    for i in range(9):
        a = rnd(0, 2 * math.pi); rr = r * rnd(0.15, 0.62)
        b = blob(r * rnd(0.11, 0.2), 8, 5, 0.18, c=col(mixc(grass[0], grass[1], rnd(0, 1)), 0.85))
        b.shade(lambda v: 0.8 + 0.25 * np.clip(v[:, 1], -1, 1))
        b.c[:, :3] = np.clip(b.c[:, :3], 0, 1)
        parts.append(b.move(rr * math.cos(a), h * (0.95 - 0.5 * (rr / r) ** 2), rr * math.sin(a)))
    for i in range(trees):
        a = rnd(0, 2 * math.pi); rr = r * rnd(0.1, 0.5)
        t = round_tree(rnd(1.8, 2.8), rnd(0.8, 1.2))['s']
        parts.append(t.move(rr * math.cos(a), h * (0.9 - 0.5 * (rr / r) ** 2), rr * math.sin(a)))
    return Mesh.merge(parts)


def sailboat(L=3.4, hull_c='#FFFFFF', stripe='#E5463E', sail_c='#FFFDF6', sail2='#FFFDF6'):
    nu, nv = 11, 9
    P = np.zeros((nu, nv, 3))
    for i in range(nu):
        t = i / (nu - 1)
        z = (t - 0.5) * L
        wb = 0.5 * (math.sin(math.pi * (t * 0.86 + 0.14)) ** 0.7) * L * 0.3 + 0.01
        dep = 0.42 * (0.55 + 0.45 * math.sin(math.pi * t))
        sheer = 0.16 * (2 * t - 1) ** 2
        for j in range(nv):
            a = math.pi * j / (nv - 1)
            P[i, j] = [-wb * math.cos(a), -dep * math.sin(a) ** 0.8 + sheer + 0.38, z]
    hull = surface(P, outward_from=(0, 2.0, 0))
    hull.n = -hull.n
    hull.paint(col(hull_c, 0.35))
    top = np.isclose(hull.uv[:, 1], 0) | np.isclose(hull.uv[:, 1], 1) | np.isclose(hull.uv[:, 1], 1 / (nv - 1)) | np.isclose(hull.uv[:, 1], 1 - 1 / (nv - 1))
    hull.c[top] = col(stripe, 0.35)
    low = (hull.uv[:, 1] > 0.3) & (hull.uv[:, 1] < 0.7)
    hull.c[low] = col('#2F6FA8', 0.4)
    deck = poly(P[:, 0][::1].tolist() + P[::-1, -1].tolist(), (0, 1, 0), c=col('#E2B983', 0.6))
    deck.move(0, -0.03, 0)
    cabin = rbox(0.42, 0.2, 0.8, 0.05).paint(col('#FFFFFF', 0.4)).move(0, 0.42, -0.25)
    mast_h = L * 1.02
    mast = tube(np.array([[0, 0.4, 0.2], [0, 0.4 + mast_h, 0.2]]), 0.03, 6, c=col('#C8935A', 0.6))
    boom = tube(np.array([[0, 0.75, 0.2], [0, 0.72, -L * 0.46]]), 0.022, 5, c=col('#C8935A', 0.6))

    def sail(a, b, c_, belly, cc):
        n = 6
        Q = np.zeros((n, n, 3))
        for i in range(n):
            for j in range(n):
                u = i / (n - 1); v = j / (n - 1) * (1 - u)
                p = np.asarray(a) * (1 - u - v) + np.asarray(b) * u + np.asarray(c_) * v
                p = p + np.array([belly * math.sin(math.pi * u) * math.sin(math.pi * (j / (n - 1))) * (1 - u * 0.5), 0, 0])
                Q[i, j] = p
        s = surface(Q, hint=(1, 0, 0))
        s.paint(col(cc, 0.75))
        s.c[:, :3] *= (0.88 + 0.12 * s.uv[:, 0])[:, None]
        return s.double_sided(0.86)
    main = sail((0, 0.8, 0.14), (0, 0.4 + mast_h * 0.98, 0.14), (0, 0.78, -L * 0.44), 0.16, sail_c)
    jib = sail((0, 0.62, L * 0.47), (0, 0.4 + mast_h * 0.9, 0.26), (0, 0.7, 0.3), 0.12, sail2)
    flag = poly(np.array([[0, 0.4 + mast_h, 0.2], [0, 0.4 + mast_h - 0.14, 0.2], [0, 0.4 + mast_h - 0.07, -0.2]]), (1, 0, 0), c=col(stripe, 0.6), double=True)
    m = Mesh.merge([hull, deck, cabin, mast, boom, main, jib, flag])
    return m.fix_winding()


# ------------------------------------------------------------------ ferris wheel
def ferris_wheel(R=5.0, n_gond=10, c_rim=PINK, c_spoke='#FFF4F8', c_hub=PINK_D):
    """returns (wheel_mesh [rotating, axle = Z, hub at origin], support_mesh [static], gondola_mesh [pivot at origin])"""
    zs = 0.5
    parts = []
    for z in (-zs, zs):
        parts.append(torus(R, 0.11, 48, 7, c=col(c_rim, 0.45)).rx(90).move(0, 0, z))
        parts.append(torus(R * 0.6, 0.06, 36, 6, c=col(c_spoke, 0.45)).rx(90).move(0, 0, z))
        parts.append(torus(R * 0.22, 0.06, 20, 6, c=col(c_rim, 0.45)).rx(90).move(0, 0, z))
        ns = n_gond * 2
        for i in range(ns):
            a = i * 2 * math.pi / ns
            c = col(c_spoke if i % 2 == 0 else c_rim, 0.45)
            parts.append(tube(np.array([[0.3 * math.cos(a), 0.3 * math.sin(a), z * 0.8], [R * math.cos(a), R * math.sin(a), z]]), 0.045, 5, c=c, caps=False))
            for k in range(1, 6):
                rr = R * (0.2 + 0.16 * k)
                parts.append(sphere(0.085, 6, 4, c=col('#FFFDF0', 0.3)).emit(0.9).move(rr * math.cos(a), rr * math.sin(a), z + math.copysign(0.06, z)))
    for i in range(n_gond):
        a = i * 2 * math.pi / n_gond
        parts.append(tube(np.array([[R * math.cos(a), R * math.sin(a), -zs], [R * math.cos(a), R * math.sin(a), zs]]), 0.055, 5, c=col('#FFFFFF', 0.45), caps=False))
        a2 = a + math.pi / n_gond
        parts.append(tube(np.array([[R * 0.6 * math.cos(a2), R * 0.6 * math.sin(a2), -zs], [R * 0.6 * math.cos(a2), R * 0.6 * math.sin(a2), zs]]), 0.04, 4, c=col(c_spoke, 0.45), caps=False))
    hub = cyl(0.42, zs * 2 + 0.5, 14, 0.06, c=col(c_hub, 0.4)).move(0, -zs - 0.25, 0).rx(90)
    cap = cyl(0.26, zs * 2 + 0.7, 12, 0.05, c=col('#FFFFFF', 0.4)).move(0, -zs - 0.35, 0).rx(90)
    wheel = Mesh.merge(parts + [hub, cap])
    # support
    sp = []
    H = R + 1.6
    for z in (-zs - 0.45, zs + 0.45):
        for sx in (-1, 1):
            sp.append(tube(np.array([[0, 0, z], [sx * R * 0.5, -H, z * 1.6]]), 0.16, 7, c=col(c_rim, 0.5)))
        sp.append(tube(np.array([[-R * 0.26, -H * 0.52, z * 1.3], [R * 0.26, -H * 0.52, z * 1.3]]), 0.09, 6, c=col('#FFFFFF', 0.5)))
    sp.append(tube(np.array([[0, 0, -zs - 0.6], [0, 0, zs + 0.6]]), 0.2, 8, c=col('#FFFFFF', 0.4)))
    base = rbox(R * 1.5, 0.5, 3.4, 0.08).paint(col('#F3D5A1', 0.7)).move(0, -H - 0.4, 0)
    booth = rbox(1.2, 1.3, 1.0, 0.06).paint(col('#FFF4E2', 0.6)).move(R * 0.45, -H + 0.1, 1.0)
    broof = rbox(1.5, 0.16, 1.3, 0.05).paint(col(c_rim, 0.5)).move(R * 0.45, -H + 1.4, 1.0)
    support = Mesh.merge(sp + [base, booth, broof])
    # gondola (tinted by instance colour; trims stay near-white -> pastel tint)
    g = []
    g.append(tube(np.array([[0, 0, 0], [0, -0.42, 0]]), 0.04, 5, c=col('#FFFFFF', 0.5)))
    roof = lathe([(0, -0.36), (0.52, -0.52), (0.6, -0.56), (0.6, -0.6), (0, -0.6)], 10).paint(col('#FFFFFF', 0.45))
    g.append(roof)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        g.append(tube(np.array([[0.48 * math.cos(a), -0.58, 0.48 * math.sin(a)], [0.48 * math.cos(a), -1.0, 0.48 * math.sin(a)]]), 0.03, 4, c=col('#DDDDDD', 0.5)))
    tub = lathe([(0, -1.42), (0.44, -1.42), (0.5, -1.36), (0.6, -1.0), (0.62, -0.96), (0.56, -0.96), (0.5, -1.05), (0, -1.05)], 10).paint(col('#F4F4F4', 0.45))
    tub.shade(lambda v: 0.82 + 0.18 * np.clip((v[:, 1] + 1.42) / 0.46, 0, 1))
    g.append(tub)
    gond = Mesh.merge(g)
    return wheel, support, gond


# ------------------------------------------------------------------ misc
def barrel(r=0.3, h=0.75, c=WOOD_MID, band='#5A5F6A'):
    b = lathe([(0, 0), (r * 0.8, 0), (r * 0.82, 0.02), (r * 0.98, h * 0.3), (r, h * 0.5), (r * 0.98, h * 0.7), (r * 0.82, h - 0.02), (r * 0.8, h), (r * 0.74, h), (r * 0.72, h - 0.04), (0, h - 0.04)], 16)
    b.paint(jitter(c, 0.04, 0.7))
    b.uv[:, 0] = b.uv[:, 0] * 6.0; b.uv = b.uv[:, ::-1].copy(); b.uv2[:, 0] = 0.9
    b.grad_y(0.78, 1.0, 0, h * 0.5)
    parts = [b]
    for yy, rr in ((h * 0.16, r * 0.91), (h * 0.84, r * 0.91), (h * 0.5, r * 1.005)):
        parts.append(lathe([(rr, yy - 0.025), (rr + 0.012, yy - 0.02), (rr + 0.012, yy + 0.02), (rr, yy + 0.025)], 16, c=col(band, 0.35)))
    return {'s': Mesh.merge(parts), 'decals': [(0, 0, r * 3.6, r * 3.6, 0, 0.6)]}


def lamp_post(h=3.0, c='#2E3440', glass='#FFE7A8', arm=0.0):
    parts = [lathe([(0, 0), (0.16, 0), (0.17, 0.03), (0.12, 0.12), (0.07, 0.3), (0.055, 0.34), (0.05, h - 0.5), (0.07, h - 0.46), (0.07, h - 0.42), (0.03, h - 0.4), (0.03, h - 0.3)], 10, c=col(c, 0.45))]
    ly = h - 0.3
    parts.append(lathe([(0.03, ly), (0.14, ly + 0.02), (0.15, ly + 0.05), (0.03, ly + 0.05)], 8, c=col(c, 0.45)))
    lg = lathe([(0.1, ly + 0.05), (0.17, ly + 0.36), (0.1, ly + 0.36)], 6).paint(col(glass, 0.3)).emit(1.3).flat()
    parts.append(lg)
    parts.append(lathe([(0.2, ly + 0.36), (0.21, ly + 0.38), (0.06, ly + 0.52), (0.03, ly + 0.58), (0.0, ly + 0.6)], 6, c=col(c, 0.45)).flat())
    return {'s': Mesh.merge(parts), 'bulbs_halo': [((0, ly + 0.2, 0), 1.3, glass)], 'decals': [(0, 0, 0.7, 0.7, 0, 0.55)]}
