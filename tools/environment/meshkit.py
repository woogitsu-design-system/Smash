"""meshkit - tiny procedural mesh toolkit for the Snack Smash environment generators.

Everything is numpy only. A Mesh carries positions, normals, vertex colour (sRGB rgb + roughness in alpha),
uv (wood-grain coords) and uv2 (x = grain strength, y = emission OR wind-sway weight, depending on material).
Meshes are exported as raw binary blobs + manifest.json and turned into Godot ArrayMesh resources by
tools/environment/build_world.gd.
"""
import json, math, os
import numpy as np

RNG = np.random.default_rng(7)


def seed(n):
    global RNG
    RNG = np.random.default_rng(n)


def rnd(a=0.0, b=1.0):
    return float(RNG.uniform(a, b))


def hexc(h, rough=0.7):
    h = h.lstrip('#')
    return np.array([int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, rough], dtype=np.float32)


def col(c, rough=None):
    if isinstance(c, str):
        c = hexc(c)
    c = np.array(c, dtype=np.float32).copy()
    if c.shape[0] == 3:
        c = np.append(c, 0.7)
    if rough is not None:
        c[3] = rough
    return c


def mixc(a, b, t):
    a = col(a); b = col(b)
    return a * (1 - t) + b * t


def jitter(c, amt=0.06, rough=None):
    """random brightness / warmth variation of a colour"""
    c = col(c, rough)
    f = 1.0 + rnd(-amt, amt)
    w = rnd(-amt, amt) * 0.4
    c[:3] = np.clip(c[:3] * f + np.array([w, 0, -w]), 0, 1)
    return c


def _norm(a):
    l = np.linalg.norm(a, axis=-1, keepdims=True)
    return a / np.maximum(l, 1e-9)


def rot_matrix(axis, ang):
    c, s = math.cos(ang), math.sin(ang)
    if axis == 0:
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=np.float64)
    if axis == 1:
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=np.float64)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=np.float64)


class Mesh:
    def __init__(self, v, n, f, c=None, uv=None, uv2=None):
        self.v = np.asarray(v, dtype=np.float64).reshape(-1, 3)
        self.n = np.asarray(n, dtype=np.float64).reshape(-1, 3)
        self.f = np.asarray(f, dtype=np.int64).reshape(-1, 3)
        k = len(self.v)
        self.c = np.tile(np.array([1, 1, 1, 0.7]), (k, 1)) if c is None else np.asarray(c, dtype=np.float64).reshape(-1, 4)
        self.uv = np.zeros((k, 2)) if uv is None else np.asarray(uv, dtype=np.float64).reshape(-1, 2)
        self.uv2 = np.zeros((k, 2)) if uv2 is None else np.asarray(uv2, dtype=np.float64).reshape(-1, 2)

    # ---------------------------------------------------------------- basics
    def copy(self):
        return Mesh(self.v.copy(), self.n.copy(), self.f.copy(), self.c.copy(), self.uv.copy(), self.uv2.copy())

    @staticmethod
    def empty():
        return Mesh(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64))

    @staticmethod
    def merge(meshes):
        meshes = [m for m in meshes if m is not None and len(m.v) > 0]
        if not meshes:
            return Mesh.empty()
        off = 0
        fs = []
        for m in meshes:
            fs.append(m.f + off)
            off += len(m.v)
        return Mesh(np.concatenate([m.v for m in meshes]), np.concatenate([m.n for m in meshes]), np.concatenate(fs),
                    np.concatenate([m.c for m in meshes]), np.concatenate([m.uv for m in meshes]),
                    np.concatenate([m.uv2 for m in meshes]))

    def __add__(self, o):
        return Mesh.merge([self, o])

    @property
    def tris(self):
        return len(self.f)

    def bounds(self):
        return self.v.min(axis=0), self.v.max(axis=0)

    # ------------------------------------------------------------ transforms
    def move(self, x=0.0, y=0.0, z=0.0):
        self.v += np.array([x, y, z])
        return self

    def apply(self, M):
        """apply 3x3 matrix (rotation / scale) with correct normal transform"""
        M = np.asarray(M, dtype=np.float64)
        self.v = self.v @ M.T
        Ni = np.linalg.inv(M).T
        self.n = _norm(self.n @ Ni.T)
        if np.linalg.det(M) < 0:
            self.f = self.f[:, ::-1].copy()
        return self

    def rot(self, axis, deg):
        return self.apply(rot_matrix(axis, math.radians(deg)))

    def rx(self, deg): return self.rot(0, deg)
    def ry(self, deg): return self.rot(1, deg)
    def rz(self, deg): return self.rot(2, deg)

    def scale(self, sx, sy=None, sz=None):
        if sy is None: sy = sx
        if sz is None: sz = sx
        return self.apply(np.diag([sx, sy, sz]))

    def placed(self, pos=(0, 0, 0), ry=0.0, s=1.0):
        m = self.copy()
        if s != 1.0: m.scale(s)
        if ry: m.ry(ry)
        return m.move(*pos)

    # ---------------------------------------------------------------- colour
    def paint(self, c, rough=None):
        c = col(c, rough)
        self.c[:] = c
        return self

    def paint_fn(self, fn):
        """fn(v) -> (k,4) colours"""
        self.c[:] = fn(self.v)
        return self

    def shade(self, fn):
        """multiply rgb by fn(v) -> (k,)"""
        self.c[:, :3] = np.clip(self.c[:, :3] * np.asarray(fn(self.v))[:, None], 0, 1)
        return self

    def grad_y(self, bottom=0.75, top=1.0, y0=None, y1=None):
        lo, hi = self.bounds()
        y0 = lo[1] if y0 is None else y0
        y1 = hi[1] if y1 is None else y1
        t = np.clip((self.v[:, 1] - y0) / max(y1 - y0, 1e-6), 0, 1)
        self.c[:, :3] = np.clip(self.c[:, :3] * (bottom + (top - bottom) * t)[:, None], 0, 1)
        return self

    def rough(self, r):
        self.c[:, 3] = r
        return self

    def wood(self, axis=None, su=0.36, sv=1.7, strength=1.0):
        lo, hi = self.bounds()
        ext = hi - lo
        a = int(np.argmax(ext)) if axis is None else axis
        b, c = [i for i in range(3) if i != a]
        self.uv[:, 0] = self.v[:, a] * su + rnd(0, 1)
        self.uv[:, 1] = (self.v[:, b] + self.v[:, c]) * sv + rnd(0, 1)
        self.uv2[:, 0] = strength
        return self

    def emit(self, e):
        self.uv2[:, 1] = e
        return self

    def sway(self, fn_or_val):
        """wind sway weight (wind material) stored in uv2.y"""
        self.uv2[:, 1] = fn_or_val(self.v) if callable(fn_or_val) else fn_or_val
        return self

    # ------------------------------------------------------------- topology
    def fix_winding(self):
        a, b, c = self.v[self.f[:, 0]], self.v[self.f[:, 1]], self.v[self.f[:, 2]]
        fn = np.cross(b - a, c - a)
        vn = self.n[self.f[:, 0]] + self.n[self.f[:, 1]] + self.n[self.f[:, 2]]
        # Godot front faces are clockwise: geometric normal (ccw cross) must point AGAINST the vertex normal
        flip = np.einsum('ij,ij->i', fn, vn) > 0
        self.f[flip] = self.f[flip][:, ::-1]
        area = np.linalg.norm(fn, axis=1)
        self.f = self.f[area > 1e-12]
        return self

    def double_sided(self, back_mul=0.8):
        b = self.copy()
        b.n = -b.n
        b.c[:, :3] *= back_mul
        return Mesh.merge([self, b])

    def recalc_normals(self, weld=1e-4):
        key = np.round(self.v / weld).astype(np.int64)
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        a, b, c = self.v[self.f[:, 0]], self.v[self.f[:, 1]], self.v[self.f[:, 2]]
        fn = np.cross(b - a, c - a)
        # orient using existing normals
        vn = self.n[self.f[:, 0]] + self.n[self.f[:, 1]] + self.n[self.f[:, 2]]
        fn[np.einsum('ij,ij->i', fn, vn) < 0] *= -1
        acc = np.zeros((inv.max() + 1, 3))
        for k in range(3):
            np.add.at(acc, inv[self.f[:, k]], fn)
        self.n = _norm(acc[inv])
        return self

    def flat(self):
        """unshare vertices and use face normals (faceted look)"""
        idx = self.f.reshape(-1)
        v = self.v[idx]; c = self.c[idx]; uv = self.uv[idx]; uv2 = self.uv2[idx]; n0 = self.n[idx]
        f = np.arange(len(idx)).reshape(-1, 3)
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        vn = n0[f[:, 0]] + n0[f[:, 1]] + n0[f[:, 2]]
        fn[np.einsum('ij,ij->i', fn, vn) < 0] *= -1
        n = np.repeat(_norm(fn), 3, axis=0)
        return Mesh(v, n, f, c, uv, uv2)


# =============================================================== primitives
def rbox(sx, sy, sz, b=0.02, c=None, center_y=False):
    """rounded (smooth-chamfered) box, base at y=0 unless center_y"""
    h = np.array([sx, sy, sz]) * 0.5
    b = min(b, h.min() * 0.95)
    vs = []; fs = []
    for k in range(3):
        u, w = [i for i in range(3) if i != k]
        for s in (-1, 1):
            base = len(vs)
            if b > 0:
                au = [-h[u], -h[u] + b, h[u] - b, h[u]]
                aw = [-h[w], -h[w] + b, h[w] - b, h[w]]
            else:
                au = [-h[u], h[u]]; aw = [-h[w], h[w]]
            nu, nw = len(au), len(aw)
            for i in range(nu):
                for j in range(nw):
                    p = [0, 0, 0]; p[k] = s * h[k]; p[u] = au[i]; p[w] = aw[j]
                    vs.append(p)
            for i in range(nu - 1):
                for j in range(nw - 1):
                    a0 = base + i * nw + j; a1 = a0 + 1; a2 = a0 + nw; a3 = a2 + 1
                    fs.append([a0, a1, a3]); fs.append([a0, a3, a2])
    v = np.array(vs, dtype=np.float64)
    if b > 0:
        q = np.clip(v, -(h - b), (h - b))
        n = _norm(v - q)
        v = q + n * b
    else:
        n = np.zeros_like(v)
        idx = 0
        for k in range(3):
            for s in (-1, 1):
                n[idx:idx + 4, k] = s
                idx += 4
    m = Mesh(v, n, fs)
    m.fix_winding()
    if not center_y:
        m.move(0, sy * 0.5, 0)
    if c is not None:
        m.paint(c)
    return m


def lathe(profile, seg=16, c=None, arc=1.0):
    """revolve [(r, y), ...] (bottom -> top on the outside) around Y. Repeat a point for a hard edge."""
    P = np.array(profile, dtype=np.float64)
    k = len(P)
    d = P[1:] - P[:-1]
    ln = np.linalg.norm(d, axis=1)
    sn = np.stack([d[:, 1], -d[:, 0]], axis=1)
    sn = np.where(ln[:, None] > 1e-9, sn / np.maximum(ln[:, None], 1e-9), 0)
    pn = np.zeros((k, 2))
    for i in range(k):
        prev_ok = i > 0 and ln[i - 1] > 1e-9
        next_ok = i < k - 1 and ln[i] > 1e-9
        if prev_ok and next_ok:
            pn[i] = sn[i - 1] + sn[i]
        elif prev_ok:
            pn[i] = sn[i - 1]
        elif next_ok:
            pn[i] = sn[i]
        else:
            pn[i] = [1, 0]
    pn = _norm(pn)
    ang = np.linspace(0, 2 * math.pi * arc, seg + 1)
    ca, sa = np.cos(ang), np.sin(ang)
    v = np.stack([np.outer(P[:, 0], ca), np.repeat(P[:, 1][:, None], seg + 1, axis=1), np.outer(P[:, 0], sa)], axis=2)
    n = np.stack([np.outer(pn[:, 0], ca), np.repeat(pn[:, 1][:, None], seg + 1, axis=1), np.outer(pn[:, 0], sa)], axis=2)
    cum = np.concatenate([[0], np.cumsum(ln)])
    uv = np.stack([np.repeat(np.linspace(0, 1, seg + 1)[None, :], k, axis=0), np.repeat(cum[:, None], seg + 1, axis=1)], axis=2)
    fs = []
    for i in range(k - 1):
        if ln[i] <= 1e-9:
            continue
        for j in range(seg):
            a0 = i * (seg + 1) + j; a1 = a0 + 1; a2 = a0 + seg + 1; a3 = a2 + 1
            fs.append([a0, a1, a3]); fs.append([a0, a3, a2])
    m = Mesh(v.reshape(-1, 3), n.reshape(-1, 3), fs, uv=uv.reshape(-1, 2))
    m.fix_winding()
    if c is not None:
        m.paint(c)
    return m


def cyl(r, h, seg=16, bevel=0.01, c=None, r_top=None):
    rt = r if r_top is None else r_top
    b = min(bevel, r * 0.5, h * 0.5)
    return lathe([(0, 0), (r - b, 0), (r - b, 0), (r, b), (rt, h - b), (rt - b, h), (rt - b, h), (0, h)], seg, c)


def sphere(r, seg=12, rings=7, c=None):
    pr = [(r * math.sin(math.pi * i / rings), -r * math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    pr[0] = (0, -r); pr[-1] = (0, r)
    return lathe(pr, seg, c)


def torus(R, r, seg=24, tseg=8, c=None):
    ang = np.linspace(0, 2 * math.pi, seg + 1)
    path = np.stack([R * np.cos(ang), np.zeros_like(ang), R * np.sin(ang)], axis=1)
    return tube(path, r, tseg, c=c, caps=False, closed=True)


def tube(path, r, seg=6, c=None, caps=True, closed=False):
    """sweep a circle along a polyline. r scalar or per-point array."""
    P = np.asarray(path, dtype=np.float64)
    k = len(P)
    rr = np.full(k, r, dtype=np.float64) if np.isscalar(r) else np.asarray(r, dtype=np.float64)
    T = np.zeros_like(P)
    T[1:-1] = P[2:] - P[:-2]
    T[0] = P[1] - P[0]; T[-1] = P[-1] - P[-2]
    if closed:
        T[0] = T[-1] = P[1] - P[-2]
    T = _norm(T)
    up = np.array([0, 1, 0.0]) if abs(T[0][1]) < 0.9 else np.array([1, 0, 0.0])
    N = np.zeros_like(P); B = np.zeros_like(P)
    N[0] = _norm(np.cross(np.cross(T[0], up), T[0]))
    B[0] = np.cross(T[0], N[0])
    for i in range(1, k):
        nprev = N[i - 1] - T[i] * np.dot(N[i - 1], T[i])
        if np.linalg.norm(nprev) < 1e-6:
            nprev = np.cross(T[i], B[i - 1])
        N[i] = _norm(nprev)
        B[i] = np.cross(T[i], N[i])
    ang = np.linspace(0, 2 * math.pi, seg + 1)
    ca, sa = np.cos(ang), np.sin(ang)
    dirs = N[:, None, :] * ca[None, :, None] + B[:, None, :] * sa[None, :, None]
    v = P[:, None, :] + dirs * rr[:, None, None]
    n = dirs.copy()
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(P[1:] - P[:-1], axis=1))])
    uv = np.stack([np.repeat(cum[:, None], seg + 1, axis=1), np.repeat(np.linspace(0, 1, seg + 1)[None, :], k, axis=0)], axis=2)
    fs = []
    for i in range(k - 1):
        for j in range(seg):
            a0 = i * (seg + 1) + j; a1 = a0 + 1; a2 = a0 + seg + 1; a3 = a2 + 1
            fs.append([a0, a1, a3]); fs.append([a0, a3, a2])
    v = v.reshape(-1, 3); n = n.reshape(-1, 3)
    if caps and not closed:
        base = len(v)
        v = np.concatenate([v, [P[0]], [P[-1]]]); n = np.concatenate([n, [-T[0]], [T[-1]]])
        uv = np.concatenate([uv.reshape(-1, 2), [[0, 0.5]], [[cum[-1], 0.5]]])
        for j in range(seg):
            fs.append([base, j, j + 1])
            e = (k - 1) * (seg + 1)
            fs.append([base + 1, e + j, e + j + 1])
        m = Mesh(v, n, fs, uv=uv)
        # cap normals: recompute so caps shade softly
    else:
        m = Mesh(v, n, fs, uv=uv.reshape(-1, 2))
    # fix winding using outward normals (caps use centre normal)
    a, b, cc = m.v[m.f[:, 0]], m.v[m.f[:, 1]], m.v[m.f[:, 2]]
    fn = np.cross(b - a, cc - a)
    cen = (a + b + cc) / 3.0
    # outward reference: from nearest path point
    ref = m.n[m.f[:, 0]] + m.n[m.f[:, 1]] + m.n[m.f[:, 2]]
    flip = np.einsum('ij,ij->i', fn, ref) > 0
    m.f[flip] = m.f[flip][:, ::-1]
    m.f = m.f[np.linalg.norm(fn, axis=1) > 1e-14]
    if c is not None:
        m.paint(c)
    return m


def surface(P, c=None, double=False, back_mul=0.8, flip=False, hint=None, outward_from=None):
    """P: (nu, nv, 3) grid of points -> smooth surface. Normal = dPu x dPv (flip to invert);
    hint = direction the surface should face on average, outward_from = point the normals point away from."""
    P = np.asarray(P, dtype=np.float64)
    nu, nv = P.shape[:2]
    du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1)
    n = _norm(np.cross(du, dv))
    bad = np.linalg.norm(np.cross(du, dv), axis=-1) < 1e-10
    if bad.any():
        n[bad] = np.array([0, 1, 0])
    if hint is not None and (n.reshape(-1, 3) @ np.asarray(hint, dtype=np.float64)).mean() < 0:
        n = -n
    if outward_from is not None:
        o = np.asarray(outward_from, dtype=np.float64)
        if np.einsum('ijk,ijk->ij', n, P - o).mean() < 0:
            n = -n
    if flip:
        n = -n
    fs = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            a0 = i * nv + j; a1 = a0 + 1; a2 = a0 + nv; a3 = a2 + 1
            fs.append([a0, a1, a3]); fs.append([a0, a3, a2])
    uu, vv = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')
    m = Mesh(P.reshape(-1, 3), n.reshape(-1, 3), fs, uv=np.stack([uu, vv], axis=2).reshape(-1, 2))
    m.fix_winding()
    if c is not None:
        m.paint(c)
    if double:
        m = m.double_sided(back_mul)
        m.fix_winding()
    return m


def poly(points, normal=(0, 0, 1), c=None, double=False, back_mul=0.8):
    """flat convex-ish polygon (fan from centroid), points (k,3)"""
    P = np.asarray(points, dtype=np.float64)
    k = len(P)
    cen = P.mean(axis=0)
    v = np.concatenate([P, [cen]])
    n = np.tile(_norm(np.array(normal, dtype=np.float64)), (k + 1, 1))
    fs = [[k, i, (i + 1) % k] for i in range(k)]
    m = Mesh(v, n, fs)
    m.fix_winding()
    if c is not None:
        m.paint(c)
    if double:
        m = m.double_sided(back_mul)
        m.fix_winding()
    return m


def prism(points2d, depth, c=None):
    """extrude a convex 2D polygon (x,y) along z, centred on z; flat shaded"""
    P = np.asarray(points2d, dtype=np.float64)
    k = len(P)
    f3 = np.concatenate([P, np.full((k, 1), depth / 2)], axis=1)
    b3 = np.concatenate([P, np.full((k, 1), -depth / 2)], axis=1)
    parts = [poly(f3, (0, 0, 1)), poly(b3, (0, 0, -1))]
    cen = P.mean(axis=0)
    for i in range(k):
        j = (i + 1) % k
        e = P[j] - P[i]
        nn = np.array([e[1], -e[0]])
        mid = (P[i] + P[j]) / 2
        if np.dot(nn, mid - cen) < 0:
            nn = -nn
        nn = nn / max(np.linalg.norm(nn), 1e-9)
        q = np.array([f3[i], f3[j], b3[j], b3[i]])
        mm = Mesh(q, np.tile([nn[0], nn[1], 0], (4, 1)), [[0, 1, 2], [0, 2, 3]])
        mm.fix_winding()
        parts.append(mm)
    m = Mesh.merge(parts)
    if c is not None:
        m.paint(c)
    return m


def blob(r, seg=10, rings=6, noise=0.18, c=None, squash=1.0, freq=2.0):
    """lumpy sphere (rocks, bushes, cloud puffs)"""
    m = sphere(1.0, seg, rings)
    ph = RNG.uniform(0, 6.28, size=(4, 3))
    d = np.ones(len(m.v))
    for i in range(4):
        fr = freq * (1 + i * 0.6)
        d += noise / (1 + i) * np.sin(m.v[:, 0] * fr + ph[i, 0]) * np.sin(m.v[:, 1] * fr + ph[i, 1]) * np.sin(m.v[:, 2] * fr + ph[i, 2])
    m.v = m.v * d[:, None] * r
    m.v[:, 1] *= squash
    m.recalc_normals()
    m.fix_winding()
    if c is not None:
        m.paint(c)
    return m


def catenary(p0, p1, sag, n=16):
    p0 = np.asarray(p0, dtype=np.float64); p1 = np.asarray(p1, dtype=np.float64)
    t = np.linspace(0, 1, n)
    P = p0[None, :] * (1 - t)[:, None] + p1[None, :] * t[:, None]
    P[:, 1] -= sag * 4 * t * (1 - t)
    return P


def helix(r, pitch, turns, n_per_turn=14, y0=0.0):
    k = int(turns * n_per_turn) + 1
    a = np.linspace(0, turns * 2 * math.pi, k)
    return np.stack([r * np.cos(a), y0 + pitch * a / (2 * math.pi), r * np.sin(a)], axis=1)


# ================================================================= AO bake
def _box_blur(g, r):
    for ax in range(3):
        cs = np.cumsum(g, axis=ax, dtype=np.float32)
        pad = [(0, 0)] * 3
        pad[ax] = (r + 1, r)
        cs = np.pad(cs, pad, mode='edge')
        n = g.shape[ax]
        hi = np.take(cs, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax)
        lo = np.take(cs, np.arange(0, n), axis=ax)
        g = (hi - lo) / (2 * r + 1)
    return g


def bake_ao(receivers, occluders=None, cell=0.06, radius=3, strength=0.9, edge=0.12, floor=0.42, dist=None):
    """Cheap voxel 'ambient occlusion': surfaces are splatted into a grid, blurred, and every receiver vertex
    looks up the blurred density one step along its normal. Concave corners / contact areas darken, convex
    edges brighten slightly (worn-edge highlight). Multiplies vertex rgb in place."""
    occluders = list(receivers) + list(occluders or [])
    allv = np.concatenate([m.v for m in occluders])
    lo = allv.min(axis=0) - cell * (radius * 4 + 2)
    hi = allv.max(axis=0) + cell * (radius * 4 + 2)
    dims = np.ceil((hi - lo) / cell).astype(int) + 1
    if dims.prod() > 60_000_000:
        raise RuntimeError('AO grid too large: %s' % dims)
    grid = np.zeros(dims, dtype=np.float32)
    step = cell * 0.5
    for m in occluders:
        if len(m.f) == 0:
            continue
        a, b, c = m.v[m.f[:, 0]], m.v[m.f[:, 1]], m.v[m.f[:, 2]]
        area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
        cnt = np.maximum(1, np.ceil(area / (step * step)).astype(int))
        cnt = np.minimum(cnt, 4000)
        idx = np.repeat(np.arange(len(m.f)), cnt)
        r1 = np.sqrt(RNG.uniform(0, 1, len(idx))); r2 = RNG.uniform(0, 1, len(idx))
        p = a[idx] * (1 - r1)[:, None] + b[idx] * (r1 * (1 - r2))[:, None] + c[idx] * (r1 * r2)[:, None]
        p = np.concatenate([p, a, b, c])
        ii = np.floor((p - lo) / cell).astype(int)
        grid[ii[:, 0], ii[:, 1], ii[:, 2]] = 1.0
    for _ in range(3):
        grid = _box_blur(grid, radius)
    # reference density of an infinite plane seen from distance d
    d = cell * radius * 1.6 if dist is None else dist
    ref_n = 64
    ref = np.zeros((1, ref_n, 1), dtype=np.float32); ref[0, ref_n // 2, 0] = 1.0
    line = ref[0, :, 0]
    for _ in range(3):
        cs = np.cumsum(np.pad(line, (radius + 1, radius)))
        line = (cs[2 * radius + 1:] - cs[:-(2 * radius + 1)]) / (2 * radius + 1)
    base = float(np.interp(ref_n // 2 + d / cell, np.arange(ref_n), line))
    for m in receivers:
        p = (m.v + m.n * d - lo) / cell - 0.5
        p = np.clip(p, 0, np.array(dims) - 1.001)
        i0 = np.floor(p).astype(int); fr = p - i0
        val = np.zeros(len(p))
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (fr[:, 0] if dx else 1 - fr[:, 0]) * (fr[:, 1] if dy else 1 - fr[:, 1]) * (fr[:, 2] if dz else 1 - fr[:, 2])
                    val += w * grid[i0[:, 0] + dx, i0[:, 1] + dy, i0[:, 2] + dz]
        x = val / base
        occ = np.clip(x - 1.0, 0, 3)
        f = 1.0 - strength * (1 - np.exp(-occ * 0.9))
        f += edge * np.clip(1.0 - x, 0, 1)
        f = np.clip(f, floor, 1.0 + edge)
        m.c[:, :3] = np.clip(m.c[:, :3] * f[:, None], 0, 1)


# =================================================================== export
class World:
    """collects geometry into named buckets (one bucket = one mesh = one draw call)"""

    def __init__(self, name):
        self.name = name
        self.buckets = {}       # name -> list[Mesh]
        self.meta = {}          # name -> dict(material, shadow, ...)
        self.multimeshes = []
        self.extra = {}

    def bucket(self, name, material='vcol', shadow=True, **kw):
        if name not in self.buckets:
            self.buckets[name] = []
            self.meta[name] = dict(material=material, shadow=shadow, **kw)
        return name

    def add(self, bucket, mesh, pos=None, ry=0.0, s=1.0):
        if mesh is None or len(mesh.v) == 0:
            return
        if pos is not None or ry or s != 1.0:
            mesh = mesh.placed(pos or (0, 0, 0), ry, s)
        self.buckets[bucket].append(mesh)

    def add_prop(self, prop, pos=(0, 0, 0), ry=0.0, s=1.0, mapping=None):
        """prop: dict kind -> Mesh; mapping: kind -> bucket name"""
        for kind, mesh in prop.items():
            b = (mapping or {}).get(kind, kind)
            if b is None:
                continue
            self.add(b, mesh, pos, ry, s)

    def merged(self, bucket):
        return Mesh.merge(self.buckets[bucket])

    def add_multimesh(self, name, mesh, transforms, colors=None, material='vcol', shadow=False, **kw):
        """transforms: list of (pos(3), ry_deg, scale) or 3x4 arrays"""
        self.multimeshes.append(dict(name=name, mesh=mesh, transforms=transforms, colors=colors, material=material,
                                     shadow=shadow, **kw))

    def export(self, out_dir):
        os.makedirs(out_dir, exist_ok=True)
        man = dict(world=self.name, meshes=[], multimeshes=[], extra=self.extra)
        total_t = 0

        def write_mesh(name, m):
            m = m.copy()
            data = np.concatenate([m.v, m.n, m.c, m.uv, m.uv2], axis=1).astype('<f4')
            with open(os.path.join(out_dir, name + '.bin'), 'wb') as fh:
                fh.write(data.tobytes())
                fh.write(m.f.astype('<u4').tobytes())
            lo, hi = m.bounds()
            return dict(name=name, file=name + '.bin', nv=int(len(m.v)), nf=int(len(m.f)),
                        aabb=[float(x) for x in lo] + [float(x) for x in hi])

        for b, lst in self.buckets.items():
            m = Mesh.merge(lst)
            if len(m.v) == 0:
                continue
            e = write_mesh(b, m)
            e.update(self.meta[b])
            man['meshes'].append(e)
            total_t += len(m.f)
            print('  bucket %-18s %7d verts %7d tris  mat=%s' % (b, len(m.v), len(m.f), self.meta[b]['material']))
        for mm in self.multimeshes:
            e = write_mesh('mm_' + mm['name'], mm['mesh'])
            xf = []
            for t in mm['transforms']:
                if isinstance(t, np.ndarray):
                    xf.append([float(x) for x in t.reshape(-1)])
                else:
                    pos, ry, s = t
                    R = rot_matrix(1, math.radians(ry)) * s
                    M = np.concatenate([R, np.array(pos, dtype=np.float64).reshape(3, 1)], axis=1)
                    xf.append([float(x) for x in M.reshape(-1)])
            e.update(dict(transforms=xf, colors=[[float(x) for x in col(c)] for c in mm['colors']] if mm['colors'] is not None else None))
            for k, v in mm.items():
                if k not in ('mesh', 'transforms', 'colors'):
                    e[k] = v
            man['multimeshes'].append(e)
            total_t += len(mm['mesh'].f) * len(xf)
            print('  multimesh %-15s %5d inst x %5d tris' % (mm['name'], len(xf), len(mm['mesh'].f)))
        with open(os.path.join(out_dir, 'manifest.json'), 'w') as fh:
            json.dump(man, fh)
        print('  total triangles: %d' % total_t)
        return man
