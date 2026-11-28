"""Tiny procedural mesh toolkit (numpy only) used to model the Snack Smash toy props.

Everything is original geometry: lathes with filleted profiles, rounded boxes, bevelled
extrusions. Normals are auto-smoothed with a crease angle, UVs are generated, and the
result is written as Wavefront OBJ (one surface per material slot) which Godot imports
as an ArrayMesh.

Conventions: metres, +Y up, right-handed, triangles are CCW seen from outside.
"""
from __future__ import annotations

import math
import os
from typing import Callable, Iterable, Sequence

import numpy as np

# --------------------------------------------------------------------------- transforms


def translate(x: float, y: float, z: float) -> np.ndarray:
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def scale(x: float, y: float | None = None, z: float | None = None) -> np.ndarray:
    if y is None:
        y = x
    if z is None:
        z = x
    return np.diag([x, y, z, 1.0])


def rot_x(deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    m[1, 1], m[1, 2], m[2, 1], m[2, 2] = c, -s, s, c
    return m


def rot_y(deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c
    return m


def rot_z(deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    m[0, 0], m[0, 1], m[1, 0], m[1, 1] = c, -s, s, c
    return m


# --------------------------------------------------------------------------- part


class Part:
    """Triangle soup: tris (T,3,3), uvs (T,3,2), mats (T,) of str."""

    def __init__(self, tris, mats, uvs=None):
        self.tris = np.asarray(tris, dtype=np.float64).reshape(-1, 3, 3)
        if isinstance(mats, str):
            mats = [mats] * len(self.tris)
        self.mats = np.asarray(list(mats), dtype=object)
        if uvs is None:
            uvs = np.zeros((len(self.tris), 3, 2))
        self.uvs = np.asarray(uvs, dtype=np.float64).reshape(-1, 3, 2)
        self.normals: np.ndarray | None = None

    def xf(self, *mats4: np.ndarray) -> "Part":
        """Apply transforms left-to-right as written: p.xf(A, B) == B·A·p."""
        m = np.eye(4)
        for t in mats4:
            m = t @ m
        p = self.tris.reshape(-1, 3)
        p = p @ m[:3, :3].T + m[:3, 3]
        tris = p.reshape(-1, 3, 3)
        uvs = self.uvs
        if np.linalg.det(m[:3, :3]) < 0:
            tris = tris[:, ::-1, :]
            uvs = uvs[:, ::-1, :]
        out = Part(tris, self.mats.copy(), uvs.copy())
        return out

    def remat(self, mapping: dict[str, str] | str) -> "Part":
        if isinstance(mapping, str):
            mats = [mapping] * len(self.tris)
        else:
            mats = [mapping.get(m, m) for m in self.mats]
        return Part(self.tris.copy(), mats, self.uvs.copy())

    def planar_uv(self, scale_m: float = 1.0) -> "Part":
        """Box-projected UVs in metres."""
        n = np.cross(self.tris[:, 1] - self.tris[:, 0], self.tris[:, 2] - self.tris[:, 0])
        ax = np.argmax(np.abs(n), axis=1)
        uvs = np.zeros((len(self.tris), 3, 2))
        for a, (u, v) in enumerate(((2, 1), (0, 2), (0, 1))):
            sel = ax == a
            uvs[sel, :, 0] = self.tris[sel][:, :, u] / scale_m
            uvs[sel, :, 1] = self.tris[sel][:, :, v] / scale_m
        self.uvs = uvs
        return self

    @staticmethod
    def join(parts: Iterable["Part"]) -> "Part":
        parts = list(parts)
        return Part(
            np.concatenate([p.tris for p in parts]),
            np.concatenate([p.mats for p in parts]),
            np.concatenate([p.uvs for p in parts]),
        )

    def smooth(self, crease_deg: float = 40.0) -> "Part":
        """Auto-smooth: per-corner normals averaged over adjacent faces within the crease angle."""
        t = self.tris
        fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        area = np.linalg.norm(fn, axis=1)
        keep = area > 1e-12
        self.tris, self.mats, self.uvs = t[keep], self.mats[keep], self.uvs[keep]
        t = self.tris
        fn = fn[keep] / area[keep][:, None]
        # corner angles as weights
        ang = np.zeros((len(t), 3))
        for c in range(3):
            a = t[:, (c + 1) % 3] - t[:, c]
            b = t[:, (c + 2) % 3] - t[:, c]
            cosv = np.einsum("ij,ij->i", a, b) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-20)
            ang[:, c] = np.arccos(np.clip(cosv, -1, 1))
        keys = np.round(t.reshape(-1, 3) / 2e-5).astype(np.int64)
        _, inv = np.unique(keys, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        order = np.argsort(inv, kind="stable")
        bounds = np.flatnonzero(np.diff(inv[order])) + 1
        groups = np.split(order, bounds)
        cos_c = math.cos(math.radians(crease_deg))
        normals = np.zeros((len(t), 3, 3))
        for g in groups:
            f = g // 3
            c = g % 3
            n = fn[f]
            w = ang[f, c][:, None] * n
            if len(g) == 1:
                normals[f[0], c[0]] = n[0]
                continue
            d = n @ n.T
            m = (d >= cos_c).astype(np.float64)
            s = m @ w
            ln = np.linalg.norm(s, axis=1)
            bad = ln < 1e-12
            s[bad] = n[bad]
            ln[bad] = 1.0
            normals[f, c] = s / ln[:, None]
        self.normals = normals
        return self

    @property
    def tri_count(self) -> int:
        return len(self.tris)

    def bounds(self):
        p = self.tris.reshape(-1, 3)
        return p.min(axis=0), p.max(axis=0)


# --------------------------------------------------------------------------- 2D helpers


def fillet(points: Sequence[Sequence[float]], closed: bool = False, n: int = 4):
    """Round the corners of a 2D polyline. points: (x, y[, radius]). Returns (pts, src_index)
    where src_index[k] is the index of the original point that produced output point k."""
    pts = [(float(p[0]), float(p[1])) for p in points]
    rad = [float(p[2]) if len(p) > 2 else 0.0 for p in points]
    cnt = len(pts)
    out: list[tuple[float, float]] = []
    src: list[int] = []
    for i in range(cnt):
        p = np.array(pts[i])
        r = rad[i]
        is_end = (not closed) and (i == 0 or i == cnt - 1)
        if r <= 0 or is_end:
            out.append(tuple(p))
            src.append(i)
            continue
        a = np.array(pts[(i - 1) % cnt])
        b = np.array(pts[(i + 1) % cnt])
        d1, d2 = a - p, b - p
        l1, l2 = np.linalg.norm(d1), np.linalg.norm(d2)
        if l1 < 1e-9 or l2 < 1e-9:
            out.append(tuple(p))
            src.append(i)
            continue
        d1, d2 = d1 / l1, d2 / l2
        cosang = float(np.clip(np.dot(d1, d2), -1, 1))
        theta = math.acos(cosang)
        if theta < 1e-3 or abs(theta - math.pi) < 1e-3:
            out.append(tuple(p))
            src.append(i)
            continue
        t = r / math.tan(theta / 2)
        tmax = 0.499 * min(l1, l2)
        if t > tmax:
            t = tmax
            r = t * math.tan(theta / 2)
        bis = d1 + d2
        bis /= np.linalg.norm(bis)
        c = p + bis * (r / math.sin(theta / 2))
        s = p + d1 * t
        e = p + d2 * t
        a0 = math.atan2(s[1] - c[1], s[0] - c[0])
        a1 = math.atan2(e[1] - c[1], e[0] - c[0])
        da = a1 - a0
        while da > math.pi:
            da -= 2 * math.pi
        while da < -math.pi:
            da += 2 * math.pi
        steps = max(1, int(round(n * abs(da) / (math.pi / 2))))
        for k in range(steps + 1):
            aa = a0 + da * k / steps
            out.append((c[0] + r * math.cos(aa), c[1] + r * math.sin(aa)))
            src.append(i)
    return out, src


def circle_pts(r: float, n: int, cx: float = 0.0, cy: float = 0.0, start_deg: float = 0.0):
    return [
        (cx + r * math.cos(math.radians(start_deg) + 2 * math.pi * k / n), cy + r * math.sin(math.radians(start_deg) + 2 * math.pi * k / n))
        for k in range(n)
    ]


# --------------------------------------------------------------------------- primitives


def lathe(
    profile: Sequence,
    seg: int = 32,
    mat: str = "body",
    mat_fn: Callable[[str, int, int], str] | None = None,
    closed: bool = False,
    fillet_n: int = 4,
    arc: tuple[float, float] = (0.0, 360.0),
) -> Part:
    """Revolve a profile around +Y.

    profile items: (r, y) or (r, y, fillet_radius), or a string that switches the material of the
    following segments. Traverse the profile counter-clockwise around the solid in the (r, y)
    half-plane (bottom axis -> out -> up -> back to the axis) so that normals face outwards.
    mat_fn(material, profile_segment_index, angular_index) may override the material per quad.
    """
    pts_in: list[tuple] = []
    mat_at: list[str] = []
    cur = mat
    for item in profile:
        if isinstance(item, str):
            cur = item
            if mat_at:
                mat_at[-1] = cur  # material of the segment starting at the previous point
            continue
        pts_in.append(tuple(item))
        mat_at.append(cur)
    pts, src = fillet(pts_in, closed=closed, n=fillet_n)
    cnt = len(pts)
    seg_mats: list[str] = []
    nseg = cnt if closed else cnt - 1
    for i in range(nseg):
        j = (i + 1) % cnt
        # arc points belong to the incoming material; the segment leaving a corner uses the corner's material
        if src[i] == src[j]:
            prev = (src[i] - 1) % len(pts_in)
            seg_mats.append(mat_at[prev] if (src[i] > 0 or closed) else mat_at[src[i]])
        else:
            seg_mats.append(mat_at[src[i]])
    a0, a1 = math.radians(arc[0]), math.radians(arc[1])
    angs = a0 + (a1 - a0) * np.arange(seg + 1) / seg
    cs, sn = np.cos(angs), np.sin(angs)
    # cumulative profile length for V
    lens = [0.0]
    for i in range(nseg):
        p, q = pts[i], pts[(i + 1) % cnt]
        lens.append(lens[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    total = max(lens[-1], 1e-9)
    tris, uvs, mats = [], [], []
    for i in range(nseg):
        (r0, y0), (r1, y1) = pts[i], pts[(i + 1) % cnt]
        r0, r1 = max(r0, 0.0), max(r1, 0.0)
        if r0 < 1e-9 and r1 < 1e-9:
            continue
        v0, v1 = lens[i] / total, lens[i + 1] / total
        for j in range(seg):
            a = (r0 * cs[j], y0, r0 * sn[j])
            b = (r1 * cs[j], y1, r1 * sn[j])
            c = (r1 * cs[j + 1], y1, r1 * sn[j + 1])
            d = (r0 * cs[j + 1], y0, r0 * sn[j + 1])
            u0, u1 = j / seg, (j + 1) / seg
            m = seg_mats[i]
            if mat_fn is not None:
                m = mat_fn(m, i, j)
            if r0 >= 1e-9:
                tris.append((a, b, d))
                uvs.append(((u0, v0), (u0, v1), (u1, v0)))
                mats.append(m)
            if r1 >= 1e-9:
                tris.append((b, c, d))
                uvs.append(((u0, v1), (u1, v1), (u1, v0)))
                mats.append(m)
    return Part(tris, mats, uvs)


def sphere(radius: float, seg: int = 24, rings: int = 12, mat: str = "body", mat_fn=None) -> Part:
    prof = [(radius * math.cos(a), radius * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, rings + 1)]
    prof[0] = (0.0, -radius)
    prof[-1] = (0.0, radius)
    return lathe(prof, seg=seg, mat=mat, mat_fn=mat_fn)


def torus(R: float, r: float, seg: int = 32, ring: int = 10, mat: str = "body", y: float = 0.0) -> Part:
    prof = [(R + r * math.cos(a), y + r * math.sin(a)) for a in -math.pi / 2 + 2 * math.pi * np.arange(ring) / ring]
    return lathe(prof, seg=seg, mat=mat, closed=True)


def dome(radius: float, height: float, seg: int = 10, rings: int = 3, mat: str = "metal") -> Part:
    """Rivet / bolt head sitting on the XZ plane, bulging toward +Y."""
    prof = [(radius, 0.0)]
    for k in range(1, rings + 1):
        a = (math.pi / 2) * k / rings
        prof.append((radius * math.cos(a), height * math.sin(a)))
    prof[-1] = (0.0, height)
    return lathe(prof, seg=seg, mat=mat)


def rounded_box(sx: float, sy: float, sz: float, r: float, k: int = 3, mat: str = "body") -> Part:
    h = np.array([sx, sy, sz]) / 2.0
    r = min(r, float(h.min()) * 0.999)
    inner = h - r

    def coords(axis: int):
        th = np.linspace(0, math.pi / 2, k + 1)
        lo = -inner[axis] - r * np.sin(th[::-1])  # -h .. -inner
        hi = inner[axis] + r * np.sin(th)  # inner .. h
        if inner[axis] < 1e-9:
            return np.concatenate([lo, hi[1:]])
        return np.concatenate([lo, hi])

    def project(p):
        q = np.clip(p, -inner, inner)
        d = p - q
        ln = np.linalg.norm(d, axis=-1, keepdims=True)
        ln[ln < 1e-12] = 1.0
        return q + d / ln * r

    tris = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        cu, cv = coords(u), coords(v)
        for sgn in (-1.0, 1.0):
            gu, gv = np.meshgrid(cu, cv, indexing="ij")
            p = np.zeros(gu.shape + (3,))
            p[..., axis] = sgn * h[axis]
            p[..., u] = gu
            p[..., v] = gv
            p = project(p)
            for i in range(len(cu) - 1):
                for j in range(len(cv) - 1):
                    a, b, c, d = p[i, j], p[i + 1, j], p[i + 1, j + 1], p[i, j + 1]
                    if sgn > 0:
                        tris += [(a, b, c), (a, c, d)]
                    else:
                        tris += [(a, c, b), (a, d, c)]
    return Part(tris, mat).planar_uv()


def _poly_area(poly: np.ndarray) -> float:
    x, y = poly[:, 0], poly[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def _inset(poly: np.ndarray, d: float) -> np.ndarray:
    """Move every vertex of a CCW polygon inwards by d along the averaged edge normals."""
    prev = np.roll(poly, 1, axis=0)
    nxt = np.roll(poly, -1, axis=0)
    e1 = poly - prev
    e2 = nxt - poly
    n1 = np.stack([-e1[:, 1], e1[:, 0]], axis=1)
    n2 = np.stack([-e2[:, 1], e2[:, 0]], axis=1)
    n1 /= np.linalg.norm(n1, axis=1, keepdims=True) + 1e-20
    n2 /= np.linalg.norm(n2, axis=1, keepdims=True) + 1e-20
    n = n1 + n2
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    n = n / (ln + 1e-20)
    cos_half = np.clip(np.einsum("ij,ij->i", n, n1), 0.35, 1.0)[:, None]
    return poly + n * d / cos_half


def triangulate(poly: np.ndarray) -> list[tuple[int, int, int]]:
    """Ear-clipping triangulation of a simple CCW polygon. Returns index triples (CCW)."""
    idx = list(range(len(poly)))
    out: list[tuple[int, int, int]] = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        found = False
        m = len(idx)
        for k in range(m):
            i0, i1, i2 = idx[(k - 1) % m], idx[k], idx[(k + 1) % m]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if cross(a, b, c) <= 1e-14:
                continue
            ok = True
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                p = poly[j]
                if cross(a, b, p) >= -1e-14 and cross(b, c, p) >= -1e-14 and cross(c, a, p) >= -1e-14:
                    ok = False
                    break
            if ok:
                out.append((i0, i1, i2))
                idx.pop(k)
                found = True
                break
        if not found:
            idx.pop(0)
    if len(idx) == 3:
        out.append((idx[0], idx[1], idx[2]))
    return out


def extrude(poly, depth: float, bevel: float = 0.0, mat: str = "body", cap_mat: str | None = None, center=None) -> Part:
    """Extrude a simple 2D polygon in the XY plane along Z, centred on z=0, with bevelled caps
    (caps are ear-clipped)."""
    poly = np.asarray(poly, dtype=np.float64)
    if _poly_area(poly) < 0:
        poly = poly[::-1]
    cap_mat = cap_mat or mat
    n = len(poly)
    h = depth / 2.0
    if bevel > 0:
        inner = _inset(poly, bevel)
        layers = [(inner, -h), (poly, -h + bevel), (poly, h - bevel), (inner, h)]
    else:
        layers = [(poly, -h), (poly, h)]
    tris, mats = [], []
    for li in range(len(layers) - 1):
        (p0, z0), (p1, z1) = layers[li], layers[li + 1]
        for i in range(n):
            j = (i + 1) % n
            a = (p0[i, 0], p0[i, 1], z0)
            b = (p0[j, 0], p0[j, 1], z0)
            c = (p1[j, 0], p1[j, 1], z1)
            d = (p1[i, 0], p1[i, 1], z1)
            tris += [(a, b, c), (a, c, d)]
            mats += [mat, mat]
    pb, zb = layers[0]
    pt, zt = layers[-1]
    for (i, j, k) in triangulate(pt):
        tris.append(((pb[i, 0], pb[i, 1], zb), (pb[k, 0], pb[k, 1], zb), (pb[j, 0], pb[j, 1], zb)))
        tris.append(((pt[i, 0], pt[i, 1], zt), (pt[j, 0], pt[j, 1], zt), (pt[k, 0], pt[k, 1], zt)))
        mats += [cap_mat, cap_mat]
    return Part(tris, mats).planar_uv()


def gear_poly(r_root: float, r_tip: float, teeth: int, duty: float = 0.5, slope: float = 0.18):
    """2D gear outline (CCW)."""
    pts = []
    step = 2 * math.pi / teeth
    for k in range(teeth):
        a = k * step
        w = step * duty
        s = step * slope * 0.5
        for ang, rr in ((a - w / 2 - s, r_root), (a - w / 2 + s, r_tip), (a + w / 2 - s, r_tip), (a + w / 2 + s, r_root)):
            pts.append((rr * math.cos(ang), rr * math.sin(ang)))
    return pts


# --------------------------------------------------------------------------- model / export


class Model:
    def __init__(self, name: str):
        self.name = name
        self.parts: list[Part] = []

    def add(self, part: Part, crease: float = 40.0) -> Part:
        part.smooth(crease)
        self.parts.append(part)
        return part

    @property
    def tri_count(self) -> int:
        return sum(p.tri_count for p in self.parts)

    def bounds(self):
        lo = np.min([p.bounds()[0] for p in self.parts], axis=0)
        hi = np.max([p.bounds()[1] for p in self.parts], axis=0)
        return lo, hi

    def material_order(self, preferred: Sequence[str] = ()) -> list[str]:
        used: list[str] = []
        for p in self.parts:
            for m in p.mats:
                if m not in used:
                    used.append(m)
        ordered = [m for m in preferred if m in used] + [m for m in used if m not in preferred]
        return ordered

    def write_obj(self, path: str, preferred: Sequence[str] = (), colors: dict[str, tuple] | None = None,
                  palette: Sequence[str] | None = None, palette_width: int = 16) -> list[str]:
        """Write OBJ (+MTL). Returns the surface/material order.
        With `palette`, the mesh gets ONE surface ("toy") and every triangle's UV points at the texel of its
        slot in a palette_width x 1 palette texture (skins then only swap that texture)."""
        if palette is not None:
            for p in self.parts:
                unknown = sorted(set(p.mats) - set(palette))
                if unknown:
                    raise ValueError(f"{self.name}: slots not in palette: {unknown}")
                u = np.array([(palette.index(m) + 0.5) / palette_width for m in p.mats])
                p.uvs = np.stack([np.repeat(u[:, None], 3, axis=1), np.full((len(u), 3), 0.5)], axis=2)
                p.mats = np.asarray(["toy"] * len(p.mats), dtype=object)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pos = np.concatenate([p.tris.reshape(-1, 3) for p in self.parts])
        nrm = np.concatenate([p.normals.reshape(-1, 3) for p in self.parts])
        uv = np.concatenate([p.uvs.reshape(-1, 2) for p in self.parts])
        mats = np.concatenate([np.repeat(p.mats, 3) for p in self.parts])

        def uniq(arr, q):
            keys = np.round(arr / q).astype(np.int64)
            _, first, inv = np.unique(keys, axis=0, return_index=True, return_inverse=True)
            return arr[first], inv.reshape(-1)

        v, vi = uniq(pos, 1e-5)
        vn, ni = uniq(nrm, 1e-4)
        vt, ti = uniq(uv, 1e-5)
        order = self.material_order(preferred)
        base = os.path.splitext(os.path.basename(path))[0]
        lines = [f"# {self.name} - generated by tools/cannon (original procedural model)", f"mtllib {base}.mtl", f"o {self.name}"]
        lines += ["v %.5f %.5f %.5f" % tuple(p) for p in v]
        lines += ["vt %.5f %.5f" % tuple(t) for t in vt]
        lines += ["vn %.4f %.4f %.4f" % tuple(n) for n in vn]
        corner = np.arange(len(pos)).reshape(-1, 3)
        tri_mats = mats.reshape(-1, 3)[:, 0]
        for m in order:
            lines.append(f"usemtl {m}")
            lines.append("s 1")
            for tri in corner[tri_mats == m]:
                lines.append("f " + " ".join(f"{vi[c] + 1}/{ti[c] + 1}/{ni[c] + 1}" for c in tri))
        with open(path, "w") as fh:
            fh.write("\n".join(lines) + "\n")
        with open(os.path.join(os.path.dirname(path), base + ".mtl"), "w") as fh:
            for m in order:
                col = (colors or {}).get(m, (0.8, 0.8, 0.8))
                fh.write(f"newmtl {m}\nKd {col[0]:.4f} {col[1]:.4f} {col[2]:.4f}\nKa 0 0 0\nKs 0.3 0.3 0.3\nNs 60\nd 1\nillum 2\n\n")
        return order
