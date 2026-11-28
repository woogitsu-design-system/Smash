"""Tiny procedural mesh kit for the Snack Smash product library (numpy only).

Meshes are triangle soups with per-corner position / uv / colour / (optional) normal, plus per-triangle
sheet name (which texture sheet the uv lives in), material name and smoothing group.
Y up, metres, product front faces +Z. Triangles are stored counter-clockwise (outward normal by the
right-hand rule); the exporter flips the winding for Godot (clockwise = front).
"""
from __future__ import annotations
import base64
import math
import numpy as np

_SG = [0]


def _new_sg() -> int:
    _SG[0] += 1
    return _SG[0]


class Mesh:
    def __init__(self):
        self.P = np.zeros((0, 3, 3))
        self.UV = np.zeros((0, 3, 2))
        self.C = np.ones((0, 3, 3))
        self.N = np.full((0, 3, 3), np.nan)
        self.sheet = np.zeros(0, dtype=object)
        self.mat = np.zeros(0, dtype=object)
        self.sg = np.zeros(0, dtype=int)
        self.crease = np.zeros(0)

    # ---- construction -------------------------------------------------------------------------------
    @staticmethod
    def from_tris(P, UV, sheet, mat="main", N=None, C=None, crease=50.0, sg=None):
        m = Mesh()
        P = np.asarray(P, dtype=float).reshape(-1, 3, 3)
        UV = np.asarray(UV, dtype=float).reshape(-1, 3, 2)
        # drop degenerate triangles
        a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
        keep = a > 1e-10
        m.P = P[keep]
        m.UV = UV[keep]
        n = len(m.P)
        m.C = np.ones((n, 3, 3)) if C is None else np.asarray(C, dtype=float).reshape(-1, 3, 3)[keep]
        m.N = np.full((n, 3, 3), np.nan) if N is None else np.asarray(N, dtype=float).reshape(-1, 3, 3)[keep]
        m.sheet = np.array([sheet] * n, dtype=object)
        m.mat = np.array([mat] * n, dtype=object)
        m.sg = np.full(n, _new_sg() if sg is None else sg, dtype=int)
        m.crease = np.full(n, float(crease))
        return m

    def copy(self):
        m = Mesh()
        for k in ("P", "UV", "C", "N", "sheet", "mat", "sg", "crease"):
            setattr(m, k, getattr(self, k).copy())
        return m

    def __add__(self, o):
        m = Mesh()
        for k in ("P", "UV", "C", "N", "sheet", "mat", "sg", "crease"):
            setattr(m, k, np.concatenate([getattr(self, k), getattr(o, k)]))
        return m

    def __radd__(self, o):
        return self if o == 0 else o.__add__(self)

    @property
    def tris(self) -> int:
        return len(self.P)

    def select(self, mask):
        m = Mesh()
        for k in ("P", "UV", "C", "N", "sheet", "mat", "sg", "crease"):
            setattr(m, k, getattr(self, k)[mask].copy())
        return m

    # ---- transforms ---------------------------------------------------------------------------------
    def translate(self, x=0.0, y=0.0, z=0.0):
        self.P = self.P + np.array([x, y, z])
        return self

    def scale(self, sx, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self.P = self.P * np.array([sx, sy, sz])
        if sx != sy or sy != sz:
            self.N[:] = np.nan
        if sx * sy * sz < 0:
            self.flip()
        return self

    def rotate(self, axis, deg):
        R = rot_matrix(axis, deg)
        self.P = self.P @ R.T
        self.N = self.N @ R.T
        return self

    def flip(self):
        self.P = self.P[:, ::-1].copy()
        self.UV = self.UV[:, ::-1].copy()
        self.C = self.C[:, ::-1].copy()
        self.N = -self.N[:, ::-1].copy()
        return self

    def deform(self, fn):
        """fn(points (n,3)) -> points (n,3). Normals are recomputed at export."""
        self.P = np.asarray(fn(self.P.reshape(-1, 3))).reshape(-1, 3, 3)
        self.N[:] = np.nan
        return self

    def tint(self, fn):
        """fn(points (n,3), colours (n,3)) -> colours (n,3) (vertex colour multiplies albedo)."""
        self.C = np.clip(np.asarray(fn(self.P.reshape(-1, 3), self.C.reshape(-1, 3))).reshape(-1, 3, 3), 0, 1)
        return self

    def set_mat(self, mat):
        self.mat[:] = mat
        return self

    def set_crease(self, deg):
        self.crease[:] = deg
        self.N[:] = np.nan
        return self

    def one_group(self):
        self.sg[:] = _new_sg()
        self.N[:] = np.nan
        return self

    def bounds(self):
        p = self.P.reshape(-1, 3)
        return p.min(axis=0), p.max(axis=0)

    def recenter(self):
        lo, hi = self.bounds()
        c = (lo + hi) / 2
        self.P = self.P - c
        return c

    # ---- normals ------------------------------------------------------------------------------------
    def compute_normals(self):
        need = np.isnan(self.N).any(axis=(1, 2))
        if not need.any():
            return self
        P = self.P
        e1 = P[:, 1] - P[:, 0]
        e2 = P[:, 2] - P[:, 0]
        fn = np.cross(e1, e2)
        area = np.linalg.norm(fn, axis=1)
        fn = fn / np.maximum(area, 1e-20)[:, None]
        # corner angles
        ang = np.zeros((len(P), 3))
        for k in range(3):
            a = P[:, (k + 1) % 3] - P[:, k]
            b = P[:, (k + 2) % 3] - P[:, k]
            a /= np.maximum(np.linalg.norm(a, axis=1), 1e-20)[:, None]
            b /= np.maximum(np.linalg.norm(b, axis=1), 1e-20)[:, None]
            ang[:, k] = np.arccos(np.clip((a * b).sum(axis=1), -1, 1))
        q = np.round(P.reshape(-1, 3) * 20000).astype(np.int64)
        sgc = np.repeat(self.sg, 3)
        key = np.concatenate([q, sgc[:, None]], axis=1)
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        order = np.argsort(inv, kind="stable")
        bounds = np.flatnonzero(np.diff(inv[order])) + 1
        groups = np.split(order, bounds)
        N = self.N.reshape(-1, 3).copy()
        w = (area[:, None] * ang).reshape(-1)
        cosc = np.cos(np.radians(np.repeat(self.crease, 3)))
        tri_of = np.arange(len(P) * 3) // 3
        needc = np.repeat(need, 3)
        for g in groups:
            t = tri_of[g]
            f = fn[t]
            if len(g) == 1:
                if needc[g[0]]:
                    N[g[0]] = f[0]
                continue
            dots = f @ f.T
            wg = w[g]
            for i, ci in enumerate(g):
                if not needc[ci]:
                    continue
                sel = dots[i] >= cosc[ci] - 1e-9
                v = (f[sel] * wg[sel][:, None]).sum(axis=0)
                ln = np.linalg.norm(v)
                N[ci] = v / ln if ln > 1e-12 else f[i]
        self.N = N.reshape(-1, 3, 3)
        return self


def rot_matrix(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    if axis == "z":
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    ax = np.asarray(axis, dtype=float)
    ax = ax / np.linalg.norm(ax)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + s * K + (1 - c) * (K @ K)


def merge(meshes):
    out = Mesh()
    for m in meshes:
        if m is not None:
            out = out + m
    return out


# =====================================================================================================
# profile helpers
# =====================================================================================================
def round_profile(pts, radii, n=4):
    """Fillet the corners of a polyline. radii: one per point (0 = keep sharp); end points are kept."""
    pts = [np.asarray(p, dtype=float) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        r = radii[i] if i < len(radii) else 0.0
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        if r <= 1e-9:
            out.append(p1)
            continue
        d0 = p0 - p1
        d2 = p2 - p1
        l0 = np.linalg.norm(d0)
        l2 = np.linalg.norm(d2)
        if l0 < 1e-9 or l2 < 1e-9:
            out.append(p1)
            continue
        d0 /= l0
        d2 /= l2
        cosang = float(np.clip(np.dot(d0, d2), -1, 1))
        ang = math.acos(cosang)
        if ang > math.pi - 1e-3:
            out.append(p1)
            continue
        t = min(r / math.tan(ang / 2), l0 * 0.5, l2 * 0.5)
        a = p1 + d0 * t
        b = p1 + d2 * t
        for k in range(n + 1):
            s = k / n
            out.append((1 - s) ** 2 * a + 2 * (1 - s) * s * p1 + s ** 2 * b)
    out.append(pts[-1])
    # remove duplicates
    res = [out[0]]
    for p in out[1:]:
        if np.linalg.norm(p - res[-1]) > 1e-7:
            res.append(p)
    return np.array(res)


def subdivide_polyline(pts, max_len):
    pts = np.asarray(pts, dtype=float)
    out = [pts[0]]
    for i in range(1, len(pts)):
        d = np.linalg.norm(pts[i] - pts[i - 1])
        k = max(1, int(math.ceil(d / max_len)))
        for j in range(1, k + 1):
            out.append(pts[i - 1] + (pts[i] - pts[i - 1]) * j / k)
    return np.array(out)


# =====================================================================================================
# loft / lathe
# =====================================================================================================
def loft(rings, us, vs, sheet, mat="main", closed=True, crease=50.0, flip=False, flat_uv=None, uv_fn=None,
         sg=None):
    """Skin a list of rings (each (K,3)). us: (K+1,) when closed else (K,). vs: scalar or array per ring.
    flat_uv=(u,v): constant uv (colour swatch). uv_fn(points)->(n,2) overrides uv (planar mapping)."""
    rings = [np.asarray(r, dtype=float) for r in rings]
    K = len(rings[0])
    us = np.asarray(us, dtype=float)
    cols = K if closed else K - 1
    Ps, UVs = [], []
    for j in range(len(rings) - 1):
        r0, r1 = rings[j], rings[j + 1]
        v0 = np.broadcast_to(np.asarray(vs[j], dtype=float), us.shape)
        v1 = np.broadcast_to(np.asarray(vs[j + 1], dtype=float), us.shape)
        i0 = np.arange(cols)
        i1 = (i0 + 1) % K
        a, b, c, d = r0[i0], r0[i1], r1[i1], r1[i0]
        ua, ub = us[i0], us[i0 + 1]
        uva = np.stack([ua, v0[i0]], axis=1)
        uvb = np.stack([ub, v0[i0 + 1]], axis=1)
        uvc = np.stack([ub, v1[i0 + 1]], axis=1)
        uvd = np.stack([ua, v1[i0]], axis=1)
        Ps.append(np.stack([a, b, c], axis=1))
        UVs.append(np.stack([uva, uvb, uvc], axis=1))
        Ps.append(np.stack([a, c, d], axis=1))
        UVs.append(np.stack([uva, uvc, uvd], axis=1))
    P = np.concatenate(Ps)
    UV = np.concatenate(UVs)
    if flat_uv is not None:
        UV = np.broadcast_to(np.asarray(flat_uv, dtype=float), UV.shape).copy()
    if uv_fn is not None:
        UV = np.asarray(uv_fn(P.reshape(-1, 3))).reshape(-1, 3, 2)
    m = Mesh.from_tris(P, UV, sheet, mat, crease=crease, sg=sg)
    if flip:
        m.flip()
    return m


def ring_circle(r, y, seg, rmod=None):
    """Circle of `seg` points, u=0 at the back (-Z), u=0.5 at the front (+Z), u=0.25 at -X."""
    phi = np.arange(seg) / seg * 2 * np.pi
    rr = np.full(seg, float(r))
    if rmod is not None:
        rr = rr * rmod(phi)
    return np.stack([-rr * np.sin(phi), np.full(seg, float(y)), -rr * np.cos(phi)], axis=1)


def lathe(profile, seg, sheet, mat="main", u0=0.0, u1=1.0, vs=None, vmap=None, flat_uv=None, planar=None,
          crease=50.0, rmod=None, sg=None, flip=False):
    """profile: sequence of (r, y) going bottom -> top for an outward-facing surface.
    vmap=(y_a, v_a, y_b, v_b): v linear in y.  vs: explicit v per profile point.
    planar=(cu, cv, su, sv): uv = (cu + x*su, cv + z*sv) (top-down projection, front at image bottom).
    rmod(phi, r, y) -> radius multiplier array (flutes, cloth folds)."""
    profile = np.asarray(profile, dtype=float)
    rings = []
    for r, y in profile:
        f = (lambda ph, r=r, y=y: rmod(ph, r, y)) if rmod is not None else None
        rings.append(ring_circle(max(r, 0.0), y, seg, f))
    us = u0 + (u1 - u0) * np.arange(seg + 1) / seg
    if vs is None:
        if vmap is not None:
            ya, va, yb, vb = vmap
            vs = va + (profile[:, 1] - ya) / (yb - ya) * (vb - va)
        else:
            vs = np.zeros(len(profile))
    uv_fn = None
    if planar is not None:
        cu, cv, su, sv = planar
        uv_fn = lambda p: np.stack([cu + p[:, 0] * su, cv + p[:, 2] * sv], axis=1)
    return loft(rings, us, vs, sheet, mat, closed=True, crease=crease, flat_uv=flat_uv, uv_fn=uv_fn, sg=sg,
                flip=flip)


def disc(r, y, seg, sheet, mat="main", up=True, flat_uv=None, planar=None, rings=1):
    prof = [(r * k / rings, y) for k in range(rings + 1)]
    if up:
        prof = prof[::-1]
    return lathe(prof, seg, sheet, mat, flat_uv=flat_uv, planar=planar)


def torus(R, r, y, seg, tube_seg, sheet, mat="main", flat_uv=(0, 0), squash=1.0):
    prof = []
    for k in range(tube_seg + 1):
        a = -math.pi / 2 + 2 * math.pi * k / tube_seg
        prof.append((R + r * math.cos(a), y + r * squash * math.sin(a)))
    return lathe(prof, seg, sheet, mat, flat_uv=flat_uv, crease=80)


def sphere(rx, ry, rz, seg, rows, sheet, mat="main", flat_uv=(0, 0), crease=80.0):
    prof = []
    for k in range(rows + 1):
        a = -math.pi / 2 + math.pi * k / rows
        prof.append((math.cos(a), math.sin(a)))
    m = lathe(prof, seg, sheet, mat, flat_uv=flat_uv, crease=crease)
    m.scale(rx, ry, rz)
    return m


# =====================================================================================================
# rounded box
# =====================================================================================================
_FACES = {
    #        normal        u axis         v axis (direction of increasing v = image "down")
    "+z": ((0, 0, 1), (1, 0, 0), (0, -1, 0)),
    "-z": ((0, 0, -1), (-1, 0, 0), (0, -1, 0)),
    "+x": ((1, 0, 0), (0, 0, -1), (0, -1, 0)),
    "-x": ((-1, 0, 0), (0, 0, 1), (0, -1, 0)),
    "+y": ((0, 1, 0), (1, 0, 0), (0, 0, 1)),
    "-y": ((0, -1, 0), (1, 0, 0), (0, 0, -1)),
}


def _axis_coords(L, r, bev, grid):
    h = L / 2
    out = []
    for k in range(bev):
        a = math.radians(45.0 * (1 - k / bev))
        out.append(-h + r * (1 - math.tan(a)))
    inner = np.linspace(-h + r, h - r, grid + 1)
    out.extend(inner.tolist())
    for k in range(1, bev + 1):
        a = math.radians(45.0 * k / bev)
        out.append(h - r * (1 - math.tan(a)))
    return np.array(out)


def rbox(size, r, sheet, faces=None, bev=3, grid=(1, 1, 1), mat="main", flat_uv=None, skip=(), sg=None):
    """Rounded box centred at the origin. faces: {'+z': (u0, v0, u1, v1), ...} sheet-normalised rects.
    The art of each face covers the whole (pre-rounding) cube face, so its outer margin wraps the bevel.
    Normals are analytic (perfectly smooth bevels)."""
    w, h, d = size
    half = np.array([w, h, d]) / 2
    r = min(r, half.min() * 0.999)
    dims = {"x": w, "y": h, "z": d}
    gr = {"x": grid[0], "y": grid[1], "z": grid[2]}
    sg = _new_sg() if sg is None else sg
    parts = []
    for name, (n, ua, va) in _FACES.items():
        if name in skip:
            continue
        n = np.array(n, dtype=float)
        ua = np.array(ua, dtype=float)
        va = np.array(va, dtype=float)
        au = "xyz"[int(np.argmax(np.abs(ua)))]
        av = "xyz"[int(np.argmax(np.abs(va)))]
        an = "xyz"[int(np.argmax(np.abs(n)))]
        su = _axis_coords(dims[au], r, bev, gr[au])
        sv = _axis_coords(dims[av], r, bev, gr[av])
        S, T = np.meshgrid(su, sv, indexing="xy")
        pts = n * (dims[an] / 2) + S[..., None] * ua + T[..., None] * va
        q = np.clip(pts, -half + r, half - r)
        dvec = pts - q
        ln = np.linalg.norm(dvec, axis=-1, keepdims=True)
        nrm = dvec / np.maximum(ln, 1e-12)
        pos = q + nrm * r
        if faces is not None and name in faces:
            u0, v0, u1, v1 = faces[name]
        else:
            u0, v0, u1, v1 = 0, 0, 1, 1
        uv = np.stack([u0 + (S / dims[au] + 0.5) * (u1 - u0), v0 + (T / dims[av] + 0.5) * (v1 - v0)], axis=-1)
        if flat_uv is not None:
            uv = np.broadcast_to(np.asarray(flat_uv, dtype=float), uv.shape).copy()
        a, b, c, dd = (slice(None, -1), slice(None, -1)), (slice(None, -1), slice(1, None)), \
                      (slice(1, None), slice(1, None)), (slice(1, None), slice(None, -1))

        def tri(x, i, j, k):
            return np.stack([x[i].reshape(-1, x.shape[-1]), x[j].reshape(-1, x.shape[-1]),
                             x[k].reshape(-1, x.shape[-1])], axis=1)
        # ua x va = -n, so reverse order for an outward normal
        P = np.concatenate([tri(pos, a, c, b), tri(pos, a, dd, c)])
        U = np.concatenate([tri(uv, a, c, b), tri(uv, a, dd, c)])
        N = np.concatenate([tri(nrm, a, c, b), tri(nrm, a, dd, c)])
        parts.append(Mesh.from_tris(P, U, sheet, mat, N=N, crease=75.0, sg=sg))
    return merge(parts)


def slab(size, c, sheet, face_uv=None, side_uv=None, mat="main", flat_uv=None, back=False):
    """Cheap board: front face (+Z) inset by chamfer c, 4 chamfer quads, 4 side quads, optional back.
    size = (w, h, t); board lies in XY, thickness along Z, centred. ~18 triangles.
    face_uv: rect for the front face (u0,v0,u1,v1); sides reuse the nearest edge strip."""
    w, h, t = size
    hw, hh, ht = w / 2, h / 2, t / 2
    u0, v0, u1, v1 = face_uv if face_uv is not None else (0, 0, 1, 1)

    def uv(x, y):
        return (u0 + (x / w + 0.5) * (u1 - u0), v0 + (0.5 - y / h) * (v1 - v0))
    f = [(-hw + c, -hh + c), (hw - c, -hh + c), (hw - c, hh - c), (-hw + c, hh - c)]   # inner front loop
    o = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]                                     # outer loop
    P, U = [], []

    def quad(p, q):  # p,q lists of ((x,y,z),(u,v)) CCW
        P.extend([p[0][0], p[1][0], p[2][0], p[0][0], p[2][0], p[3][0]])
        U.extend([p[0][1], p[1][1], p[2][1], p[0][1], p[2][1], p[3][1]])
    quad([((x, y, ht), uv(x, y)) for x, y in f], None)
    for i in range(4):
        j = (i + 1) % 4
        quad([((o[i][0], o[i][1], ht - c), uv(*o[i])), ((o[j][0], o[j][1], ht - c), uv(*o[j])),
              ((f[j][0], f[j][1], ht), uv(*f[j])), ((f[i][0], f[i][1], ht), uv(*f[i]))], None)
        # side: reuse a thin strip of the face art near the edge
        ia = (o[i][0] * 0.9, o[i][1] * 0.9)
        ib = (o[j][0] * 0.9, o[j][1] * 0.9)
        quad([((o[i][0], o[i][1], -ht), uv(*ia)), ((o[j][0], o[j][1], -ht), uv(*ib)),
              ((o[j][0], o[j][1], ht - c), uv(*o[j])), ((o[i][0], o[i][1], ht - c), uv(*o[i]))], None)
    if back:
        quad([((o[k][0], o[k][1], -ht), uv(*o[k])) for k in (3, 2, 1, 0)], None)
    P = np.array(P, dtype=float).reshape(-1, 3, 3)
    U = np.array(U, dtype=float).reshape(-1, 3, 2)
    if flat_uv is not None:
        U = np.broadcast_to(np.asarray(flat_uv, dtype=float), U.shape).copy()
    return Mesh.from_tris(P, U, sheet, mat, crease=30.0)


def quad_grid(fn, nu, nv, sheet, mat="main", uv_rect=(0, 0, 1, 1), flat_uv=None, crease=60.0, two_sided=0.0,
              mask=None, sg=None):
    """Parametric patch: fn(s, t) -> (…,3) for s,t in [0,1] grids. two_sided>0 adds a back side offset
    by that thickness. mask(s,t)->bool grid of cells to keep (evaluated at cell centres)."""
    s = np.linspace(0, 1, nu + 1)
    t = np.linspace(0, 1, nv + 1)
    S, T = np.meshgrid(s, t, indexing="xy")
    pos = np.asarray(fn(S, T), dtype=float)
    u0, v0, u1, v1 = uv_rect
    uv = np.stack([u0 + S * (u1 - u0), v0 + T * (v1 - v0)], axis=-1)
    a, b, c, d = (slice(None, -1), slice(None, -1)), (slice(None, -1), slice(1, None)), \
                 (slice(1, None), slice(1, None)), (slice(1, None), slice(None, -1))
    keep = None
    if mask is not None:
        keep = np.asarray(mask((S[a] + S[c]) / 2, (T[a] + T[c]) / 2)).reshape(-1)

    def tri(x, i, j, k):
        o = np.stack([x[i].reshape(-1, x.shape[-1]), x[j].reshape(-1, x.shape[-1]),
                      x[k].reshape(-1, x.shape[-1])], axis=1)
        return o if keep is None else o[keep]
    P = np.concatenate([tri(pos, a, b, c), tri(pos, a, c, d)])
    U = np.concatenate([tri(uv, a, b, c), tri(uv, a, c, d)])
    if flat_uv is not None:
        U = np.broadcast_to(np.asarray(flat_uv, dtype=float), U.shape).copy()
    m = Mesh.from_tris(P, U, sheet, mat, crease=crease, sg=sg)
    if two_sided > 0:
        m.compute_normals()
        b2 = m.copy()
        b2.P = b2.P - b2.N * two_sided
        b2.flip()
        b2.sg[:] = _new_sg()
        m = m + b2
    return m


def extrude_poly(pts2d, t, sheet, mat="main", flat_uv=(0, 0), uv_fn=None):
    """Extrude a convex-ish polygon (list of (x,y), CCW) along Z by thickness t (centred)."""
    pts = np.asarray(pts2d, dtype=float)
    n = len(pts)
    c = pts.mean(axis=0)
    P = []
    for i in range(n):
        j = (i + 1) % n
        a, b = pts[i], pts[j]
        P += [(c[0], c[1], t / 2), (a[0], a[1], t / 2), (b[0], b[1], t / 2)]
        P += [(c[0], c[1], -t / 2), (b[0], b[1], -t / 2), (a[0], a[1], -t / 2)]
        P += [(a[0], a[1], -t / 2), (b[0], b[1], -t / 2), (b[0], b[1], t / 2)]
        P += [(a[0], a[1], -t / 2), (b[0], b[1], t / 2), (a[0], a[1], t / 2)]
    P = np.array(P).reshape(-1, 3, 3)
    if uv_fn is not None:
        U = np.asarray(uv_fn(P.reshape(-1, 3))).reshape(-1, 3, 2)
    else:
        U = np.broadcast_to(np.asarray(flat_uv, dtype=float), (len(P), 3, 2)).copy()
    return Mesh.from_tris(P, U, sheet, mat, crease=30.0)


# =====================================================================================================
# deformers
# =====================================================================================================
class Noise:
    """Cheap smooth 3D noise: sum of random sinusoids. Returns values roughly in [-1, 1]."""

    def __init__(self, seed, freq=6.0, octaves=5):
        rng = np.random.default_rng(seed)
        self.k = rng.normal(size=(octaves, 3)) * freq
        self.ph = rng.uniform(0, 2 * np.pi, octaves)
        self.a = rng.uniform(0.6, 1.0, octaves)
        self.a /= self.a.sum()

    def __call__(self, p):
        return (np.sin(p @ self.k.T + self.ph) * self.a).sum(axis=1)


def dent(mesh, centre, radius, depth, direction=None, darken=0.25):
    """Push vertices near `centre` along `direction` (default: toward the Y axis through the origin)."""
    centre = np.asarray(centre, dtype=float)
    p = mesh.P.reshape(-1, 3)
    d = np.linalg.norm(p - centre, axis=1)
    f = np.clip(1 - (d / radius) ** 2, 0, 1) ** 2
    if direction is None:
        dirv = -centre.copy()
        dirv[1] = 0
    else:
        dirv = np.asarray(direction, dtype=float)
    dirv = dirv / max(np.linalg.norm(dirv), 1e-9)
    mesh.P = (p + dirv * (f * depth)[:, None]).reshape(-1, 3, 3)
    c = mesh.C.reshape(-1, 3) * (1 - darken * f)[:, None]
    mesh.C = c.reshape(-1, 3, 3)
    mesh.N[:] = np.nan
    return mesh


def crumple(mesh, seed, amount, freq=9.0, darken=0.3, lo=None, hi=None):
    """Wrinkle inward (towards the bounding-box centre) with smooth noise; never grows the AABB."""
    nz = Noise(seed, freq)
    p = mesh.P.reshape(-1, 3)
    blo, bhi = p.min(axis=0), p.max(axis=0)
    cen = (blo + bhi) / 2
    f = np.abs(nz(p)) ** 1.3
    dirv = cen - p
    dirv /= np.maximum(np.linalg.norm(dirv, axis=1), 1e-9)[:, None]
    p2 = p + dirv * (f * amount)[:, None]
    mesh.P = p2.reshape(-1, 3, 3)
    mesh.C = (mesh.C.reshape(-1, 3) * (1 - darken * np.clip(f, 0, 1))[:, None]).reshape(-1, 3, 3)
    mesh.N[:] = np.nan
    return mesh


def clamp_to(mesh, half):
    half = np.asarray(half, dtype=float)
    mesh.P = np.clip(mesh.P, -half, half)
    return mesh


def shell_pieces(mesh, seeds, thickness, metric=(1.0, 1.0)):
    """Split a (roughly cylindrical) shell into Voronoi pieces in (angle, height) space and give each an
    inner surface. seeds: list of (phi, y). Returns a list of Mesh."""
    mesh = mesh.copy().compute_normals()
    cen = mesh.P.mean(axis=1)
    phi = np.arctan2(-cen[:, 0], -cen[:, 2]) % (2 * np.pi)
    rad = np.hypot(cen[:, 0], cen[:, 2]).mean()
    best = np.full(len(cen), 1e9)
    owner = np.zeros(len(cen), dtype=int)
    for i, (sp, sy) in enumerate(seeds):
        dphi = np.abs(phi - sp)
        dphi = np.minimum(dphi, 2 * np.pi - dphi) * rad * metric[0]
        dd = np.hypot(dphi, (cen[:, 1] - sy) * metric[1])
        upd = dd < best
        best[upd] = dd[upd]
        owner[upd] = i
    out = []
    for i in range(len(seeds)):
        sel = owner == i
        if not sel.any():
            continue
        outer = mesh.select(sel)
        inner = outer.copy()
        inner.P = inner.P - inner.N * thickness
        inner.flip()
        inner.sg[:] = inner.sg + 100000
        out.append(outer + inner)
    return out


# =====================================================================================================
# export
# =====================================================================================================
def _b64(a, dtype):
    return base64.b64encode(np.ascontiguousarray(a, dtype=dtype).tobytes()).decode("ascii")


def export_mesh(mesh, sheet_rects, mat_order=("main", "glass", "ice")):
    """-> dict with one surface per material; uv transformed into atlas space.
    sheet_rects: {sheet: (u_offset, v_offset, u_scale, v_scale)}."""
    mesh.compute_normals()
    surfaces = []
    mats = [m for m in mat_order if (mesh.mat == m).any()] + sorted(set(mesh.mat) - set(mat_order))
    for mat in mats:
        sel = mesh.mat == mat
        P = mesh.P[sel][:, ::-1].reshape(-1, 3)        # flip winding for Godot
        N = mesh.N[sel][:, ::-1].reshape(-1, 3)
        UV = mesh.UV[sel][:, ::-1].reshape(-1, 2).copy()
        C = mesh.C[sel][:, ::-1].reshape(-1, 3)
        sh = np.repeat(mesh.sheet[sel], 3)
        for name in set(sh):
            ou, ov, su, sv = sheet_rects[name]
            k = sh == name
            UV[k, 0] = ou + UV[k, 0] * su
            UV[k, 1] = ov + UV[k, 1] * sv
        rows = np.concatenate([np.round(P, 5), np.round(N, 3), np.round(UV, 5), np.round(C, 2)], axis=1)
        uniq, inv = np.unique(rows, axis=0, return_inverse=True)
        n = uniq[:, 3:6]
        n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        col = np.concatenate([uniq[:, 8:11], np.ones((len(uniq), 1))], axis=1)
        surfaces.append({
            "material": mat,
            "vcount": int(len(uniq)),
            "tris": int(len(inv) // 3),
            "v": _b64(uniq[:, 0:3], "<f4"),
            "n": _b64(n, "<f4"),
            "uv": _b64(uniq[:, 6:8], "<f4"),
            "c": _b64(col, "<f4"),
            "i": _b64(inv.reshape(-1), "<i4"),
        })
    lo, hi = mesh.bounds()
    return {"surfaces": surfaces, "tris": int(mesh.tris), "aabb": [lo.tolist(), hi.tolist()]}
