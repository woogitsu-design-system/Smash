"""Alpine world props (concept 03: alpine wooden railway station, red train, snowy peaks, viaduct, pine forest).
Same conventions as props.py / props_harbor.py: functions return Mesh or a dict kind -> Mesh ('s' static, 'w' wind
foliage) plus optional instance lists:
  'halos'   [(pos, size, colour)]            additive glow sprites (lanterns, lamps, windows)
  'flowers' [(3x4 transform, colour)]         instances of daisy_mesh() (MultiMesh)
  'decals'  [(x, z, sx, sz, ry, strength)]    contact shadow blobs
Local space: base on y = 0, front = +Z unless stated otherwise."""
import math
import numpy as np
from meshkit import *
import props as P
import props_harbor as H

WOOD = '#A9631F'          # honey timber
WOOD_L = '#CF8E45'
WOOD_D = '#8E5428'
WOOD_DD = '#5F3619'
RED = '#B8271F'
RED_D = '#8F1E18'
CREAM = '#F7E8CB'
IRON = '#22252D'
STONE = ['#BDB5A6', '#A9A195', '#CCC4B4', '#9D958A', '#B6AA96', '#C6BAA4', '#AFA79F']
WARM = '#FFC25E'
FLOWERS = ('#FF4F9A', '#FF7FBE', '#F0306E', '#FFA9D2', '#FFFFFF', '#E8334F', '#FF5FA8')
LEAF = ('#2F8A3C', '#57AD45')


def _unit(a):
    a = np.asarray(a, dtype=np.float64)
    return a / max(float(np.linalg.norm(a)), 1e-9)


# ------------------------------------------------------------------ flowers (MultiMesh instances)
def daisy_mesh(petals=5):
    """five rounded petals in the XZ plane facing +Y (radius 1), slightly cupped, + a raised centre. White vertex
    colour: the MultiMesh instance colour tints it (the centre stays yellowish). Single sided (26 triangles): the
    instances always face outward from their bush."""
    pts = []
    for i in range(petals):
        a = i * 2 * math.pi / petals
        for da, r, y in ((-0.44, 0.86, 0.10), (0.0, 1.0, 0.16), (0.44, 0.86, 0.10)):
            pts.append([r * math.cos(a + da), y, r * math.sin(a + da)])
        an = a + math.pi / petals
        pts.append([0.36 * math.cos(an), 0.03, 0.36 * math.sin(an)])
    m = poly(np.array(pts), (0, 1, 0))
    m.paint('#FFFFFF', 0.55)
    rad = np.linalg.norm(m.v[:, [0, 2]], axis=1)
    m.c[:, :3] *= (0.8 + 0.2 * np.clip(rad, 0, 1))[:, None]
    k = 6
    cp = [[0.3 * math.cos(i * 2 * math.pi / k), 0.14, 0.3 * math.sin(i * 2 * math.pi / k)] for i in range(k)]
    c = poly(np.array(cp), (0, 1, 0))
    c.v[-1, 1] = 0.24
    c.paint('#FFE23A', 0.5)
    c.c[:, :3] *= np.array([1.0, 0.9, 0.35])        # stays yellow-orange under pink / red instance tints
    out = Mesh.merge([m, c])
    out.sway(0.02)
    return out.fix_winding()


def flower_xf(p, n, size):
    """3x4 instance transform: daisy +Y -> n, random roll, uniform scale"""
    n = _unit(n)
    ref = np.array([1.0, 0, 0]) if abs(n[0]) < 0.8 else np.array([0, 0, 1.0])
    x = _unit(np.cross(n, ref))
    z = np.cross(x, n)
    a = rnd(0, 2 * math.pi)
    x2 = x * math.cos(a) + z * math.sin(a)
    z2 = np.cross(x2, n)
    M = np.zeros((3, 4))
    M[:, 0] = x2 * size; M[:, 1] = n * size; M[:, 2] = z2 * size; M[:, 3] = np.asarray(p, dtype=np.float64)
    return M


def _flower_dome(centre, rx, ry, rz, n, size=(0.07, 0.1), colors=FLOWERS, front_bias=0.0, lift=1.05):
    """flowers spread over the upper half of an ellipsoid; front_bias > 0 pushes them toward +Z"""
    out = []
    centre = np.asarray(centre, dtype=np.float64)
    for i in range(n):
        th = rnd(0, 2 * math.pi)
        ph = rnd(0.05, 1.45)
        d = np.array([math.cos(th) * math.sin(ph), math.cos(ph), math.sin(th) * math.sin(ph)])
        if front_bias and d[2] < 0 and rnd() < front_bias:
            d[2] = -d[2]
        p = centre + d * np.array([rx, ry, rz]) * lift * rnd(0.94, 1.1)
        nn = _unit(d * np.array([1 / rx, 1 / ry, 1 / rz]) + np.array([0, 0.35, 0.15 * (front_bias > 0)]))
        out.append((flower_xf(p, nn, rnd(*size)), colors[int(RNG.integers(len(colors)))]))
    return out


def flower_box(w=1.2, d=0.3, h=0.24, colors=FLOWERS, n=None, wood=WOOD_D, trail=True):
    """wooden trough full of flowers (centred on x, base y = 0, front +Z)"""
    box = rbox(w, h, d, 0.02).paint(jitter(wood, 0.04, 0.62)).wood(0)
    box.grad_y(0.8, 1.0)
    parts = [box, rbox(w + 0.05, 0.035, d + 0.05, 0.012).paint(jitter(mixc(wood, WOOD_L, 0.5), 0.03, 0.55)).wood(0).move(0, h - 0.01, 0)]
    for sx in (-1, 1):
        parts.append(rbox(0.05, h + 0.02, d + 0.03, 0.012).paint(jitter(mixc(wood, '#000000', 0.2), 0.03, 0.6)).move(sx * (w / 2 - 0.12), 0, 0))
    k = max(2, int(round(w / 0.36)))
    wp = []
    for i in range(k):
        x = (i - (k - 1) / 2) * (w / k)
        wp.append(P.leaf_clump(min(w / k, 0.3) * rnd(0.7, 0.82), 16, LEAF[0], LEAF[1], squash=0.8).move(x, h - 0.03, rnd(-0.02, 0.03)))
    n = n or int(w * 26)
    fl = _flower_dome((0, h + 0.02, 0.01), w * 0.5, 0.2, d * 0.72, n, (0.062, 0.095), colors, front_bias=0.6)
    if trail:
        for i in range(int(w * 7)):
            x = rnd(-w / 2 + 0.05, w / 2 - 0.05)
            fl.append((flower_xf((x, h - rnd(0.02, 0.16), d / 2 + rnd(0.03, 0.07)), (rnd(-0.3, 0.3), 0.25, 1.0), rnd(0.055, 0.08)), colors[int(RNG.integers(len(colors)))]))
    return {'s': Mesh.merge(parts), 'w': Mesh.merge(wp).fix_winding(), 'flowers': fl}


def hanging_basket(r=0.34, chain=0.75, colors=FLOWERS, n=30):
    """hanging flower basket: origin = hook, the bowl hangs `chain` below"""
    fc = col(IRON, 0.45)
    y_rim = -chain
    parts = [torus(0.03, 0.008, 8, 4, c=fc).rx(90).move(0, -0.03, 0)]
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.4
        parts.append(tube(np.array([[0, -0.06, 0], [r * 0.95 * math.cos(a), y_rim, r * 0.95 * math.sin(a)]]), 0.007, 4, c=fc, caps=False))
    bowl = lathe([(0, y_rim - r * 0.72), (r * 0.45, y_rim - r * 0.66), (r * 0.82, y_rim - r * 0.38), (r, y_rim - 0.02), (r * 1.03, y_rim),
                  (r * 0.96, y_rim + 0.01)], 12)
    bowl.paint(col('#7A5230', 0.85))
    band = np.floor(bowl.uv[:, 1] * 22.0)
    bowl.c[:, :3] = np.clip(bowl.c[:, :3] * (0.86 + 0.2 * (band % 2))[:, None], 0, 1)      # woven look
    bowl.grad_y(0.75, 1.0)
    parts.append(bowl)
    wp = [P.leaf_clump(r * 0.98, 24, LEAF[0], LEAF[1], squash=0.85).move(0, y_rim - 0.02, 0)]
    # trailing greens over the rim
    paths = []
    for i in range(6):
        a = rnd(0, 2 * math.pi)
        L = rnd(0.25, 0.55)
        paths.append([(r * 0.9 * math.cos(a), y_rim, r * 0.9 * math.sin(a)), (r * 1.08 * math.cos(a), y_rim - L * 0.5, r * 1.08 * math.sin(a)),
                      (r * 0.98 * math.cos(a), y_rim - L, r * 0.98 * math.sin(a))])
    wp.append(H.ivy(paths, per_m=9.0, size=(0.1, 0.16), spread=0.03, colors=['#3E9A3E', '#63BE48', '#2F8F3A']))
    fl = _flower_dome((0, y_rim + 0.02, 0), r * 1.02, r * 0.74, r * 1.02, n, (r * 0.2, r * 0.3), colors)
    for i in range(n // 3):
        a = rnd(0, 2 * math.pi)
        y = y_rim - rnd(0.02, 0.3)
        rr = r * (1.06 - 0.3 * (y_rim - y))
        fl.append((flower_xf((rr * math.cos(a), y, rr * math.sin(a)), (math.cos(a), 0.2, math.sin(a)), r * rnd(0.18, 0.26)), colors[int(RNG.integers(len(colors)))]))
    return {'s': Mesh.merge(parts), 'w': Mesh.merge(wp).fix_winding(), 'flowers': fl}


# ------------------------------------------------------------------ masonry / timber
def stone_block(w, h, d, b, c):
    """rough-cut stone: front face + four chamfers (10 triangles, flat shaded). Centred on x, base y = 0, front at z = d"""
    hw = w / 2
    b = min(b, hw * 0.6, h * 0.3)
    f = np.array([[-hw + b, b, d], [hw - b, b, d], [hw - b, h - b, d], [-hw + b, h - b, d]])
    o = np.array([[-hw, 0, 0], [hw, 0, 0], [hw, h, 0], [-hw, h, 0]])
    cc = col(c)
    parts = [poly(f, (0, 0, 1), c=cc)]
    shade = (0.74, 0.9, 1.1, 0.9)                         # bottom, right, top, left chamfers
    nrm = ((0, -1, 0.7), (1, 0, 0.7), (0, 1, 0.7), (-1, 0, 0.7))
    for i in range(4):
        j = (i + 1) % 4
        q = np.array([o[i], o[j], f[j], f[i]])
        m = Mesh(q, np.tile(_unit(nrm[i]), (4, 1)), [[0, 1, 2], [0, 2, 3]])
        m.c[:] = cc
        m.c[:, :3] = np.clip(m.c[:, :3] * shade[i], 0, 1)
        parts.append(m.fix_winding())
    return Mesh.merge(parts)


def planks(w, h, colors, horizontal=True, plank=0.25, t=0.08, rough=0.62, grain=0.8):
    """cheap plank wall in the XY plane (centred on x, base y = 0, front at z = t/2): plain boxes, the gaps draw the lines"""
    parts = []
    if horizontal:
        n = max(1, int(round(h / plank))); ph = h / n
        for i in range(n):
            parts.append(rbox(w, ph - 0.014, t, 0.0).paint(jitter(colors[i % len(colors)], 0.04, rough)).wood(0, strength=grain).move(0, i * ph + 0.007, 0))
    else:
        n = max(1, int(round(w / plank))); pw = w / n
        for i in range(n):
            parts.append(rbox(pw - 0.014, h, t, 0.0).paint(jitter(colors[i % len(colors)], 0.04, rough)).wood(1, strength=grain).move(-w / 2 + (i + 0.5) * pw, 0, 0))
    return Mesh.merge(parts)


def stone_wall(w, h, t=0.3, row_h=0.31, detail_x0=0.0, mortar='#8B8377'):
    """ashlar wall in the XY plane: x from 0 to w, base y = 0, stones proud of z = 0. Stones left of detail_x0 are
    plain boxes (cheap, for parts the gameplay camera never sees)."""
    parts = [rbox(w, h, t, 0.0).paint(col(mortar, 0.92)).move(w / 2, 0, -t / 2 - 0.03)]
    y = 0.0
    while y < h - 0.08:
        rh = row_h * rnd(0.86, 1.14)
        if h - (y + rh) < 0.12:
            rh = h - y
        x = -rnd(0.0, 0.35)
        while x < w:
            sw = rnd(0.34, 0.74)
            xa, xb = max(x, 0.0), min(x + sw, w)
            x += sw
            if xb - xa < 0.1:
                continue
            fine = (xa + xb) / 2 >= detail_x0
            c = jitter(STONE[int(RNG.integers(len(STONE)))], 0.05, 0.86)
            if fine:
                st = stone_block(xb - xa - 0.026, rh - 0.026, 0.07, 0.035, c)
                parts.append(st.move((xa + xb) / 2, y + 0.013, -0.03 + 0.025 + rnd(-0.012, 0.022)))
            else:
                st = rbox(xb - xa - 0.026, rh - 0.026, 0.14, 0.0).paint(c)
                parts.append(st.move((xa + xb) / 2, y + 0.013, -0.045 + rnd(-0.012, 0.022)))
        y += rh
    return Mesh.merge(parts)


def arc_brace(center, r, a0, a1, u=(1, 0, 0), v=(0, 1, 0), w=0.12, t=0.13, c=WOOD, n=7):
    """curved timber brace: centre line = center + r * (cos a * u + sin a * v), a in degrees"""
    center = np.asarray(center, dtype=np.float64); u = np.asarray(u, dtype=np.float64); v = np.asarray(v, dtype=np.float64)
    ang = np.radians(np.linspace(a0, a1, n + 1))
    pts = [center + r * (math.cos(a) * u + math.sin(a) * v) for a in ang]
    cc = jitter(c, 0.04, 0.6)
    parts = []
    for i in range(n):
        d = _unit(pts[i + 1] - pts[i]) * 0.02
        b = P.beam_between(pts[i] - d, pts[i + 1] + d, w, t, cc, bevel=0.0)
        parts.append(b)
    return Mesh.merge(parts)


def window(w=1.25, h=1.55, nx=3, ny=4, frame=WOOD_L, shutter=RED, emit=0.95):
    """lit station window in the XY plane (centred on x, sill at y = 0, facing +Z): warm glowing panes, lattice,
    frame with sill + cornice, open shutters."""
    parts = []
    # glowing pane: brighter toward the lower middle (a lamp inside)
    k = 6
    Pg = np.zeros((k, k, 3))
    xs = np.linspace(-w / 2, w / 2, k); ys = np.linspace(0, h, k)
    Pg[:, :, 0] = xs[:, None]; Pg[:, :, 1] = ys[None, :]; Pg[:, :, 2] = 0.0
    pane = surface(Pg, hint=(0, 0, 1))
    dx = pane.v[:, 0] / (w / 2); dy = (pane.v[:, 1] - h * 0.42) / (h * 0.6)
    glow = np.clip(1.0 - 0.55 * (dx * dx + dy * dy), 0.35, 1.0)
    c0 = col('#E8791A', 0.25); c1 = col('#FFCB55', 0.25)
    pane.c[:] = c0[None, :] * (1 - glow)[:, None] + c1[None, :] * glow[:, None]
    pane.uv2[:, 1] = emit * (0.55 + 0.6 * glow)
    parts.append(pane)
    fc = jitter(frame, 0.03, 0.5)
    for i in range(1, nx):
        parts.append(rbox(0.035, h, 0.03, 0.0).paint(fc).move(-w / 2 + i * w / nx, 0, 0.012))
    for j in range(1, ny):
        parts.append(rbox(w, 0.035, 0.03, 0.0).paint(fc).move(0, j * h / ny - 0.017, 0.012))
    ft = 0.11
    for sx in (-1, 1):
        parts.append(rbox(ft, h + ft * 2, 0.1, 0.02).paint(fc).wood(1).move(sx * (w / 2 + ft / 2), -ft, 0.02))
    parts.append(rbox(w + ft * 2, ft, 0.1, 0.02).paint(fc).wood(0).move(0, h, 0.02))
    parts.append(rbox(w + ft * 2 + 0.16, 0.07, 0.2, 0.02).paint(jitter(frame, 0.03, 0.5)).wood(0).move(0, -ft, 0.06))            # sill
    parts.append(rbox(w + ft * 2 + 0.22, 0.08, 0.17, 0.02).paint(jitter(WOOD_D, 0.03, 0.55)).wood(0).move(0, h + ft, 0.05))       # cornice
    # shutters, opened flat against the wall
    sw = w * 0.46
    for sx in (-1, 1):
        x0 = sx * (w / 2 + ft + sw / 2 + 0.02)
        parts.append(rbox(sw, h + 0.06, 0.045, 0.012).paint(jitter(shutter, 0.03, 0.5)).move(x0, -0.03, 0.0))
        nl = 7
        for j in range(nl):
            parts.append(rbox(sw - 0.1, h / nl * 0.5, 0.03, 0.0).paint(jitter(mixc(shutter, '#000000', 0.18), 0.03, 0.5)).move(x0, 0.03 + j * (h / nl), 0.02))
        parts.append(rbox(sw, 0.05, 0.06, 0.01).paint(col(mixc(shutter, '#FFFFFF', 0.12), 0.5)).move(x0, h * 0.5, 0.012))
    return Mesh.merge(parts)


def door(w=1.15, h=2.45, c=RED_D, frame=WOOD_L):
    """panelled station door with a small lit transom window (centred on x, base y = 0, facing +Z)"""
    parts = [rbox(w, h, 0.06, 0.012).paint(jitter(c, 0.03, 0.5))]
    for sx in (-1, 1):
        for (y0, hh) in ((0.14, 0.8), (1.06, 0.72)):
            parts.append(rbox(w / 2 - 0.14, hh, 0.03, 0.012).paint(jitter(mixc(c, '#000000', 0.15), 0.03, 0.5)).move(sx * w / 4, y0, 0.035))
    tr = rbox(w - 0.18, 0.42, 0.02, 0.0).paint(col('#FFC14D', 0.25)).emit(1.0).move(0, h - 0.56, 0.036)
    parts.append(tr)
    parts.append(sphere(0.04, 8, 5, c=col('#D9B45A', 0.3)).move(w / 2 - 0.13, 1.0, 0.07))
    ft = 0.12
    for sx in (-1, 1):
        parts.append(rbox(ft, h + ft, 0.12, 0.02).paint(jitter(frame, 0.03, 0.5)).wood(1).move(sx * (w / 2 + ft / 2), 0, 0.02))
    parts.append(rbox(w + ft * 2 + 0.12, ft, 0.15, 0.02).paint(jitter(frame, 0.03, 0.5)).wood(0).move(0, h, 0.03))
    return Mesh.merge(parts)


def station(L=8.4, D=3.4, base_h=1.25, wall_h=5.2, eave_y=4.15, canopy=2.4, post_z=1.95, posts=(1.3, 4.3, 7.3),
            windows=(6.55,), doors=(3.75,), win_sill=1.95, detail_x0=2.4, roof_c='#7C3A2A'):
    """Alpine station building. Local frame: the platform facade lies in the plane z = 0 (facing +Z), x runs along it
    from 0 to L, the building body is behind (z < 0) and the canopy roof projects over the platform to z = canopy,
    carried by timber posts at z = post_z with arched braces. Lanterns / baskets / clock / bench are placed by the layout
    script (see 'dims')."""
    S = []
    slope = (wall_h - eave_y) / canopy
    a_deg = math.degrees(math.atan(slope))
    # ---- body (closing volume) + stone base
    S.append(rbox(L - 0.08, wall_h + 0.3, D, 0.0).paint(col(WOOD_DD, 0.8)).move(L / 2, 0, -D / 2 - 0.07))
    S.append(stone_wall(L, base_h, detail_x0=detail_x0))
    S.append(stone_wall(D, base_h, detail_x0=99.0).ry(90).move(L, 0, 0))
    S.append(rbox(L + 0.12, 0.09, 0.44, 0.02).paint(col('#D4CCBD', 0.8)).move(L / 2, base_h, -0.12))
    # ---- timber wall above the stone
    y0 = base_h + 0.09
    wall = planks(L, wall_h - y0, ['#B8702F', '#AD652A', '#C27C3A', '#B36B2E'], horizontal=True, plank=0.25, t=0.08, rough=0.62, grain=0.8)
    wall.grad_y(0.92, 0.7, win_sill + 1.4, wall_h)        # darker up under the roof
    S.append(wall.move(L / 2, y0, -0.05))
    fx = sorted(set([0.1, L - 0.1] + [x for wx in windows for x in (wx - 1.42, wx + 1.42)] + [x for dx in doors for x in (dx - 0.86, dx + 0.86)]))
    for x in fx:
        if 0.05 <= x <= L - 0.05:
            p = rbox(0.2, wall_h - y0, 0.14, 0.025).paint(jitter(WOOD_D, 0.04, 0.6)).wood(1)
            S.append(p.move(x, y0, 0.01))
    S.append(rbox(L, 0.18, 0.15, 0.025).paint(jitter(WOOD_D, 0.03, 0.6)).wood(0).move(L / 2, y0, 0.012))
    S.append(rbox(L, 0.2, 0.15, 0.025).paint(jitter(WOOD_D, 0.03, 0.6)).wood(0).move(L / 2, win_sill + 1.86, 0.012))
    # red painted panels below the window band
    for i in range(len(fx) - 1):
        xa, xb = fx[i] + 0.1, fx[i + 1] - 0.1
        if xb - xa < 0.3 or any(abs((xa + xb) / 2 - dx) < 0.8 for dx in doors):
            continue
        pn = rbox(xb - xa, win_sill - 0.2 - (y0 + 0.2), 0.05, 0.015).paint(jitter(RED_D, 0.03, 0.55)).move((xa + xb) / 2, y0 + 0.2, 0.0)
        S.append(pn)
    for wx in windows:
        S.append(window().move(wx, win_sill, 0.03))
    for dx in doors:
        S.append(rbox(1.55, 0.16, 0.5, 0.03).paint(col('#C9C1B1', 0.85)).move(dx, 0, 0.2))             # stone step
        S.append(rbox(1.5, 2.62, 0.2, 0.0).paint(col(WOOD_DD, 0.7)).move(dx, 0.1, -0.06))
        S.append(door().move(dx, 0.16, 0.05))
    # ---- canopy (built flat, then tilted): underside boards, rafters with carved tails, red fascia + scalloped trim
    cz = canopy / math.cos(math.radians(a_deg))
    zr = (D / 2 + 0.1) / math.cos(math.radians(a_deg))
    C = []
    nb = 8
    for i in range(nb):
        b = rbox(L + 0.9, 0.045, cz / nb - 0.012, 0.0).paint(jitter(['#E2AE6C', '#D9A05C', '#E8B878'][i % 3], 0.03, 0.6)).wood(0, strength=0.7)
        C.append(b.move(L / 2, 0, (i + 0.5) * cz / nb))
    nr = int(round((L + 0.5) / 0.72))
    for i in range(nr + 1):
        x = -0.25 + i * (L + 0.5) / nr
        r = rbox(0.11, 0.17, cz + 0.08, 0.0).paint(jitter(WOOD, 0.04, 0.58)).wood(2)
        C.append(r.move(x, -0.17, cz / 2 + 0.04))
        tail = cyl(0.085, 0.11, 6, 0.012, c=jitter(WOOD, 0.04, 0.55)).rz(90).move(x + 0.055, -0.17, cz + 0.07)
        C.append(tail)
    C.append(rbox(L + 0.94, 0.27, 0.055, 0.014).paint(jitter(RED, 0.02, 0.45)).move(L / 2, -0.2, cz + 0.13))
    C.append(rbox(L + 0.98, 0.05, 0.09, 0.014).paint(col(CREAM, 0.5)).move(L / 2, 0.06, cz + 0.13))
    ns = int((L + 0.9) / 0.2)
    ang = np.radians(np.linspace(180, 360, 7))
    for i in range(ns):
        x = -0.45 + (i + 0.5) * (L + 0.9) / ns
        pts = np.stack([x + 0.092 * np.cos(ang), -0.2 + 0.1 * np.sin(ang), np.full(7, cz + 0.16)], axis=1)
        C.append(poly(pts, (0, 0, 1), c=col(CREAM if i % 2 == 0 else '#F0D9A8', 0.5), double=True, back_mul=0.8))
    top = rbox(L + 1.0, 0.12, cz + zr + 0.2, 0.02).paint(col(roof_c, 0.7)).move(L / 2, 0.045, (cz - zr) / 2 + 0.05)
    C.append(top)
    can = Mesh.merge(C).rx(a_deg).move(0, wall_h, 0)
    S.append(can)
    # back roof slope + ridge
    ridge_y = wall_h + (D / 2 + 0.1) * slope
    back = rbox(L + 1.0, 0.12, zr + 0.6, 0.02).paint(col(roof_c, 0.7)).move(L / 2, 0.045, -(zr + 0.6) / 2).rx(-a_deg)
    S.append(back.move(0, ridge_y, -D / 2 - 0.1))
    S.append(rbox(L + 1.06, 0.14, 0.26, 0.04).paint(col(mixc(roof_c, '#000000', 0.2), 0.7)).move(L / 2, ridge_y + 0.06, -D / 2 - 0.1))
    for xe in (0.02, L - 0.02):
        g = prism([(D + 0.14, wall_h - 0.2), (0.0, wall_h + 0.3), (D / 2 + 0.1, ridge_y + 0.02)], 0.1, c=col(WOOD_D, 0.7)).ry(90)
        S.append(g.move(xe, 0, 0))
    # ---- posts, purlin, arched braces, tie beams
    und = wall_h - post_z * slope                     # canopy underside above the post line
    py = und - 0.19 - 0.26                            # purlin bottom = post top
    pur = rbox(L + 0.9, 0.26, 0.2, 0.03).paint(jitter(WOOD, 0.03, 0.56)).wood(0)
    S.append(pur.move(L / 2, py, post_z))
    R = 0.88
    for px in posts:
        S.append(rbox(0.38, 0.36, 0.38, 0.045).paint(jitter(STONE[2], 0.03, 0.85)).move(px, 0, post_z))
        S.append(rbox(0.3, 0.07, 0.3, 0.02).paint(jitter(STONE[0], 0.03, 0.85)).move(px, 0.36, post_z))
        post = rbox(0.21, py - 0.4, 0.21, 0.04).paint(jitter(WOOD, 0.04, 0.55)).wood(1)
        post.grad_y(0.82, 1.0, 0, 0.8)
        S.append(post.move(px, 0.4, post_z))
        S.append(rbox(0.27, 0.07, 0.27, 0.02).paint(jitter(WOOD_D, 0.03, 0.55)).move(px, py - R - 0.1, post_z))
        S.append(rbox(0.3, 0.09, 0.3, 0.025).paint(jitter(WOOD_D, 0.03, 0.55)).move(px, py - 0.09, post_z))
        for sx in (-1, 1):
            if px + sx * R < -0.5 or px + sx * R > L + 0.5:
                continue
            S.append(arc_brace((px + sx * R, py - R, post_z), R, 180 if sx > 0 else 0, 90, w=0.12, t=0.13, c=WOOD, n=6))
            # small carved pendant where the brace meets the purlin
            S.append(lathe([(0.0, -0.14), (0.035, -0.11), (0.05, -0.06), (0.03, -0.02), (0.045, 0.0)], 8, c=jitter(WOOD_D, 0.03, 0.5)).move(px + sx * R, py, post_z))
        # tie beam back to the wall + wall brace
        tb = rbox(0.15, 0.19, post_z - 0.05, 0.025).paint(jitter(WOOD, 0.04, 0.58)).wood(2)
        S.append(tb.move(px, py - 0.2, (post_z - 0.05) / 2 + 0.0))
        S.append(arc_brace((px, py - 0.2 - 0.72, 0.72 + 0.06), 0.72, 180, 90, u=(0, 0, 1), v=(0, 1, 0), w=0.11, t=0.12, c=WOOD, n=5))
        S.append(rbox(0.13, wall_h - (post_z * 0.5) * slope - 0.19 - (py - 0.01), 0.13, 0.02).paint(jitter(WOOD, 0.04, 0.58)).wood(1).move(px, py - 0.01, post_z * 0.5))
    m = Mesh.merge(S)
    dec = [(L / 2, post_z * 0.5, L + 1.0, post_z + 1.6, 0, 0.42)] + [(px, post_z, 0.9, 0.9, 0, 0.55) for px in posts]
    return {'s': m, 'decals': dec,
            'dims': dict(L=L, D=D, post_z=post_z, posts=tuple(posts), purlin_y=py, wall_h=wall_h, eave_y=eave_y, canopy=canopy,
                         slope=slope, base_h=base_h, win_sill=win_sill, windows=tuple(windows), doors=tuple(doors))}


def _roof_slope(sl, depth, ang, roof_c, z_front, barge=True):
    """one roof slope built flat (x = 0 at the ridge .. sl at the eave, z from z_front back by depth), then pitched by
    -ang around Z: shingle slab with a honey underside, eave fascia, and on the front verge a red bargeboard with a
    scalloped cream trim."""
    Rf = []
    slab = rbox(sl, 0.14, depth, 0.02).move(sl / 2, -0.07 + 0.07, z_front - depth / 2)
    slab.paint(col(roof_c, 0.72))
    under = slab.n[:, 1] < -0.5
    slab.c[under] = col('#D9A566', 0.6)
    Rf.append(slab)
    nb = 6
    for i in range(nb):                                   # shingle courses on top (also break the long slab visually)
        Rf.append(rbox(sl / nb + 0.04, 0.035, depth + 0.02, 0.0).paint(jitter(roof_c, 0.05, 0.72)).move((i + 0.5) * sl / nb, 0.14 + 0.012 * (nb - i) / nb, z_front - depth / 2))
    Rf.append(rbox(0.06, 0.2, depth + 0.04, 0.012).paint(jitter(RED, 0.02, 0.45)).move(sl + 0.02, -0.06, z_front - depth / 2))     # eave fascia
    if barge:
        zb = z_front + 0.04
        Rf.append(rbox(sl + 0.12, 0.3, 0.06, 0.014).paint(jitter(RED, 0.02, 0.45)).move(sl / 2 + 0.04, -0.14, zb))
        Rf.append(rbox(sl + 0.16, 0.05, 0.1, 0.014).paint(col(CREAM, 0.5)).move(sl / 2 + 0.04, 0.16, zb))
        ns = int(sl / 0.22)
        ang_ = np.radians(np.linspace(180, 360, 7))
        for i in range(ns):
            x = (i + 0.5) * sl / ns + 0.04
            pts = np.stack([x + 0.1 * np.cos(ang_), -0.14 + 0.11 * np.sin(ang_), np.full(7, zb + 0.034)], axis=1)
            Rf.append(poly(pts, (0, 0, 1), c=col(CREAM if i % 2 == 0 else '#F0D9A8', 0.5), double=True, back_mul=0.8))
        # verge rafter under the bargeboard (the carved gable truss sits on it)
        Rf.append(rbox(sl, 0.2, 0.15, 0.025).paint(jitter(WOOD, 0.03, 0.56)).wood(0).move(sl / 2, -0.27, z_front - 0.14))
    return Mesh.merge(Rf).rz(-ang)


def station_house(Wd=5.5, D=5.2, base_h=1.25, eave_y=4.9, apex_y=7.75, over_x=0.6, over_z=1.05, windows=((2.4, 1.6, 0.9, 1.35),),
                  detail_x0=1.0, roof_c='#7C3A2A'):
    """Gable-fronted alpine station house. Local frame: the front lies in the plane z = 0 facing +Z, x from 0 (left) to
    Wd (right), the body goes back to z = -D. Stone base, honey timber walls with dark frame posts and red panels, lit
    windows (x, sill, w, h), a wide roof with a red scalloped bargeboard and an open carved truss under the verge."""
    S = []
    cx = Wd / 2
    S.append(rbox(Wd - 0.08, eave_y + 0.3, D, 0.0).paint(col(WOOD_DD, 0.8)).move(cx, 0, -D / 2 - 0.07))
    # stone base: front + right flank + quoins at the corner
    S.append(stone_wall(Wd, base_h, detail_x0=detail_x0))
    S.append(stone_wall(D, base_h, detail_x0=99.0).ry(90).move(Wd, 0, 0))
    for i in range(4):
        q = rbox(0.4, base_h / 4 - 0.02, 0.4, 0.04).paint(jitter(STONE[2], 0.04, 0.85))
        S.append(q.move(Wd - 0.1 + (0.03 if i % 2 else 0.0), i * base_h / 4 + 0.01, -0.1 + (0.0 if i % 2 else 0.03)))
    S.append(rbox(Wd + 0.14, 0.09, 0.44, 0.02).paint(col('#D4CCBD', 0.8)).move(cx, base_h, -0.12))
    S.append(rbox(0.44, 0.09, D + 0.1, 0.02).paint(col('#D4CCBD', 0.8)).move(Wd - 0.12, base_h, -D / 2))
    # timber walls
    y0 = base_h + 0.09
    cols_ = ['#B8702F', '#AD652A', '#C27C3A', '#B36B2E']
    wall = planks(Wd, eave_y - y0, cols_, horizontal=True, plank=0.25, t=0.08, rough=0.62, grain=0.8)
    S.append(wall.move(cx, y0, -0.05))
    side = planks(D, eave_y - y0, cols_, horizontal=True, plank=0.25, t=0.08, rough=0.62, grain=0.8).ry(90)
    S.append(side.move(Wd - 0.05, y0, -D / 2))
    fx = sorted(set([0.1, Wd - 0.1] + [x for (wx, sy, ww, wh) in windows for x in (wx - ww / 2 - 0.62, wx + ww / 2 + 0.62)]))
    for x in fx:
        if 0.05 <= x <= Wd - 0.05:
            S.append(rbox(0.2, eave_y - y0, 0.14, 0.025).paint(jitter(WOOD_D, 0.04, 0.6)).wood(1).move(x, y0, 0.01))
    for z in (-0.1, -D * 0.5, -D + 0.1):
        S.append(rbox(0.14, eave_y - y0, 0.2, 0.025).paint(jitter(WOOD_D, 0.04, 0.6)).wood(1).move(Wd - 0.01, y0, z))
    S.append(rbox(Wd, 0.18, 0.15, 0.025).paint(jitter(WOOD_D, 0.03, 0.6)).wood(0).move(cx, y0, 0.012))
    S.append(rbox(Wd + 0.1, 0.22, 0.17, 0.025).paint(jitter(WOOD_D, 0.03, 0.6)).wood(0).move(cx, eave_y - 0.2, 0.014))
    S.append(rbox(0.15, 0.18, D, 0.025).paint(jitter(WOOD_D, 0.03, 0.6)).wood(2).move(Wd - 0.012, y0, -D / 2))
    S.append(rbox(0.17, 0.22, D + 0.1, 0.025).paint(jitter(WOOD_D, 0.03, 0.6)).wood(2).move(Wd - 0.014, eave_y - 0.2, -D / 2))
    sill0 = min(w[1] for w in windows) if windows else 1.8
    for i in range(len(fx) - 1):
        xa, xb = fx[i] + 0.1, fx[i + 1] - 0.1
        if xb - xa < 0.3:
            continue
        S.append(rbox(xb - xa, sill0 - 0.2 - (y0 + 0.2), 0.05, 0.015).paint(jitter(RED_D, 0.03, 0.55)).move((xa + xb) / 2, y0 + 0.2, 0.0))
    for (wx, sy, ww, wh) in windows:
        S.append(window(ww, wh).move(wx, sy, 0.03))
    S.append(window(0.8, 1.2, 2, 3).ry(90).move(Wd + 0.03, 1.9, -D * 0.28))           # a lit window on the flank
    # gable: vertical boards up to the roof line + a small round lit window
    rise = apex_y - eave_y
    hw = cx + over_x
    ang = math.degrees(math.atan2(rise, hw))
    npl = int(round(Wd / 0.27))
    for i in range(npl):
        x = (i + 0.5) * Wd / npl
        hh = rise * (1 - abs(x - cx) / hw) - 0.1
        if hh < 0.08:
            continue
        b = rbox(Wd / npl - 0.012, hh, 0.08, 0.0).paint(jitter(['#B5713A', '#A9682F', '#C17E44'][i % 3], 0.04, 0.62)).wood(1, strength=0.8)
        S.append(b.move(x, eave_y, -0.05))
    S.append(cyl(0.34, 0.06, 16, 0.01, c=col('#FFC14D', 0.25)).emit(1.0).rx(90).move(cx, eave_y + rise * 0.42, 0.0))
    S.append(torus(0.36, 0.05, 18, 6, c=jitter(WOOD_L, 0.03, 0.5)).rx(90).move(cx, eave_y + rise * 0.42, 0.03))
    for a in (0, 90):
        S.append(rbox(0.7, 0.04, 0.03, 0.008).paint(jitter(WOOD_L, 0.03, 0.5)).move(0, -0.02, 0).rz(a).move(cx, eave_y + rise * 0.42, 0.04))
    # roof: two slopes, ridge along z, generous overhangs
    sl = math.hypot(hw, rise) + 0.25
    depth = D + over_z + 0.6
    right = _roof_slope(sl, depth, ang, roof_c, over_z)
    left = right.copy().scale(-1, 1, 1)
    S.append(right.move(cx, apex_y, 0))
    S.append(left.move(cx, apex_y, 0))
    S.append(rbox(0.3, 0.16, depth + 0.06, 0.05).paint(col(mixc(roof_c, '#000000', 0.25), 0.7)).move(cx, apex_y + 0.05, over_z - depth / 2))
    # carved truss under the verge: collar beam, king post with pendant, curved struts, purlin ends on brackets
    zt = over_z - 0.14
    yc = eave_y + rise * 0.36
    half = hw * (1 - (yc - eave_y) / rise) - 0.1
    S.append(rbox(half * 2, 0.19, 0.15, 0.025).paint(jitter(WOOD, 0.03, 0.56)).wood(0).move(cx, yc - 0.1, zt))
    S.append(rbox(0.17, apex_y - 0.5 - yc, 0.15, 0.025).paint(jitter(WOOD, 0.03, 0.56)).wood(1).move(cx, yc, zt))
    S.append(lathe([(0.0, -0.3), (0.05, -0.24), (0.085, -0.14), (0.05, -0.05), (0.09, 0.0)], 8, c=jitter(WOOD_D, 0.03, 0.5)).move(cx, yc - 0.1, zt))
    Rb = min(half * 0.8, (apex_y - 0.6 - yc) * 0.95)
    for sx in (-1, 1):
        S.append(arc_brace((cx + sx * Rb, yc + 0.08, zt), Rb, 180 if sx > 0 else 0, 90, w=0.11, t=0.12, c=WOOD, n=6))
    for sx in (-1, 1):
        for fr in (0.0, 0.5):
            xx = cx + sx * (hw - 0.32) * (1 - fr) if fr == 0.0 else cx + sx * hw * 0.5
            yy = eave_y + rise * (1 - abs(xx - cx) / hw) - 0.34
            pb = rbox(0.17, 0.2, over_z + 0.3, 0.025).paint(jitter(WOOD, 0.04, 0.56)).wood(2)
            S.append(pb.move(xx, yy, (over_z - 0.3) / 2 + 0.02))
            S.append(cyl(0.1, 0.17, 8, 0.012, c=jitter(WOOD, 0.04, 0.55)).rz(90).move(xx + 0.085, yy - 0.0, over_z + 0.12))
            if fr == 0.0 and 0.0 <= xx <= Wd + 0.01:
                S.append(arc_brace((xx, yy - 0.75, 0.75 + 0.06), 0.75, 180, 90, u=(0, 0, 1), v=(0, 1, 0), w=0.11, t=0.12, c=WOOD, n=5))
    S.append(lathe([(0.0, -0.5), (0.04, -0.42), (0.07, -0.3), (0.04, -0.2), (0.08, -0.1), (0.08, 0.3), (0.05, 0.4), (0.07, 0.48), (0.0, 0.62)], 8,
                   c=jitter(WOOD_D, 0.03, 0.5)).move(cx, apex_y + 0.05, over_z + 0.02))
    m = Mesh.merge(S)
    return {'s': m, 'decals': [(cx, 0.4, Wd + 1.0, 1.8, 0, 0.45)],
            'dims': dict(Wd=Wd, D=D, eave_y=eave_y, apex_y=apex_y, base_h=base_h, over_x=over_x, over_z=over_z, windows=tuple(windows))}


# ------------------------------------------------------------------ platform furniture
def bench(L=1.7, wood=WOOD_L, iron=IRON):
    """station bench: honey slats on curled cast-iron sides (centred, front +Z, base y = 0)"""
    parts = []
    fc = col(iron, 0.4)
    for i in range(4):                                   # seat slats
        z = 0.2 - i * 0.125
        y = 0.47 + 0.012 * abs(i - 1.5)
        parts.append(rbox(L, 0.035, 0.105, 0.012).paint(jitter(wood, 0.04, 0.42)).wood(0).move(0, y, z))
    for i in range(3):                                   # back slats (leaning back)
        y = 0.63 + i * 0.15
        z = -0.25 - i * 0.045
        parts.append(rbox(L, 0.11, 0.035, 0.012).paint(jitter(wood, 0.04, 0.42)).wood(0).rx(-14).move(0, y, z))
    for sx in (-1, 0, 1):
        x = sx * (L / 2 - 0.12)
        if sx == 0:
            parts.append(tube(np.array([[0, 0.45, 0.24], [0, 0.44, -0.2]]), 0.02, 5, c=fc))
            continue
        front = np.array([[x, 0.0, 0.33], [x, 0.03, 0.3], [x, 0.3, 0.24], [x, 0.45, 0.27], [x, 0.62, 0.3], [x, 0.71, 0.22], [x, 0.71, 0.0], [x, 0.7, -0.24]])
        back = np.array([[x, 0.0, -0.36], [x, 0.03, -0.33], [x, 0.3, -0.24], [x, 0.5, -0.22], [x, 0.8, -0.3], [x, 1.02, -0.37], [x, 1.08, -0.4]])
        parts.append(tube(front, 0.026, 6, c=fc))
        parts.append(tube(back, 0.026, 6, c=fc))
        parts.append(tube(np.array([[x, 0.44, 0.27], [x, 0.43, -0.22]]), 0.022, 5, c=fc))
        parts.append(tube(np.array([[x, 0.18, 0.27], [x, 0.18, -0.28]]), 0.016, 5, c=fc))
        # scroll under the armrest
        a = np.linspace(0, 1.6 * math.pi, 12)
        rr = 0.085 * (1 - a / (2.4 * math.pi))
        sc = np.stack([np.full(12, x), 0.6 + rr * np.sin(a) - 0.02, 0.1 + rr * np.cos(a)], axis=1)
        parts.append(tube(sc, 0.013, 5, c=fc))
        parts.append(sphere(0.035, 8, 5, c=fc).move(x, 0.71, 0.24))
    return {'s': Mesh.merge(parts), 'decals': [(0, -0.02, L + 0.4, 1.0, 0, 0.6)]}


def station_clock(r=0.36, case=IRON, face=CREAM, hands=(10, 9)):
    """double-faced round station clock (axis = Z, centre at the origin): no numerals, just ticks and hands."""
    fc = col(case, 0.38)
    parts = [cyl(r, 0.2, 20, 0.03, c=fc).rx(90).move(0, 0, -0.1)]
    parts.append(torus(r * 0.985, 0.038, 24, 6, c=col('#3A3E49', 0.3)).rx(90).move(0, 0, 0.1))
    parts.append(torus(r * 0.985, 0.038, 24, 6, c=col('#3A3E49', 0.3)).rx(90).move(0, 0, -0.1))
    one = []
    disc = cyl(r * 0.9, 0.012, 24, 0.002, c=col(face, 0.45)).rx(90)
    disc.shade(lambda v: 0.9 + 0.1 * np.clip(1 - np.hypot(v[:, 0], v[:, 1]) / r, 0, 1))
    one.append(disc.move(0, 0, 0.1))
    for i in range(12):
        big = i % 3 == 0
        tk = rbox(0.03 if big else 0.016, r * (0.17 if big else 0.1), 0.008, 0.0).paint(col('#2A2D36', 0.4))
        tk.move(0, r * (0.68 if big else 0.75), 0.113).rz(i * 30)
        one.append(tk)
    hr, mn = hands
    ha = -(hr % 12 + mn / 60.0) * 30.0
    ma = -mn * 6.0
    one.append(rbox(0.036, r * 0.5, 0.008, 0.0).paint(col('#1F222A', 0.4)).move(0, -r * 0.06, 0.118).rz(ha))
    one.append(rbox(0.024, r * 0.74, 0.008, 0.0).paint(col('#1F222A', 0.4)).move(0, -r * 0.08, 0.124).rz(ma))
    one.append(cyl(0.03, 0.02, 8, 0.004, c=col('#B8862F', 0.3)).rx(90).move(0, 0, 0.115))
    f = Mesh.merge(one)
    parts.append(f)
    parts.append(f.copy().ry(180))
    # crown + hanging stem
    parts.append(lathe([(0.0, r), (0.07, r + 0.005), (0.05, r + 0.05), (0.022, r + 0.08), (0.022, r + 0.2)], 8, c=fc))
    parts.append(sphere(0.045, 8, 5, c=fc).move(0, -r - 0.03, 0))
    return Mesh.merge(parts)


def scroll_bracket(length=0.9, c=IRON):
    """wrought-iron wall bracket: starts at the origin (on the post), arm along +X, with a scroll underneath.
    The hanging point is (length - 0.12, -0.03, 0)."""
    fc = col(c, 0.4)
    parts = [tube(np.array([[0, 0, 0], [length, 0, 0]]), 0.024, 6, c=fc)]
    parts.append(sphere(0.04, 8, 5, c=fc).move(length, 0, 0))
    # diagonal stay ending in a spiral
    a = np.linspace(0, 2.2 * math.pi, 18)
    rr = 0.13 * (1 - a / (3.2 * math.pi))
    cx, cy = length * 0.62, -0.2
    sp = np.stack([cx + rr * np.cos(a + 1.4), cy + rr * np.sin(a + 1.4), np.zeros(18)], axis=1)
    stay = np.array([[0, -length * 0.62, 0], [length * 0.16, -length * 0.5, 0], [length * 0.36, -length * 0.3, 0]])
    parts.append(tube(np.concatenate([stay, sp]), 0.016, 5, c=fc))
    parts.append(rbox(0.05, length * 0.8, 0.09, 0.012).paint(fc).move(-0.01, -length * 0.7, 0))
    return Mesh.merge(parts)


def street_lamp(h=4.0, c=IRON, glass='#FFAE3C', emit=1.5):
    """ornate cast-iron street lamp: stepped base, fluted shaft with collars, ladder bar, tapered glass lantern"""
    fc = col(c, 0.36)
    parts = []
    base = lathe([(0, 0), (0.25, 0), (0.26, 0.05), (0.2, 0.09), (0.2, 0.2), (0.15, 0.3), (0.13, 0.62), (0.16, 0.66), (0.16, 0.72), (0.1, 0.78),
                  (0.085, 0.9)], 8, c=fc)
    parts.append(base.flat())
    hs = h - 0.75                                         # shaft top (lantern seat)
    shaft = lathe([(0.075, 0.88), (0.06, hs * 0.55), (0.05, hs - 0.1)], 10, c=fc)
    flute = np.floor(shaft.uv[:, 0] * 10.0 + 0.5)
    shaft.c[:, :3] = np.clip(shaft.c[:, :3] * (0.85 + 0.5 * ((flute % 2) == 0))[:, None], 0, 1)
    parts.append(shaft)
    for yy, rr in ((hs * 0.55, 0.085), (hs - 0.42, 0.075), (hs - 0.1, 0.085)):
        parts.append(lathe([(rr * 0.75, yy - 0.04), (rr, yy - 0.02), (rr, yy + 0.02), (rr * 0.75, yy + 0.04)], 10, c=fc))
    parts.append(tube(np.array([[-0.34, hs - 0.42, 0], [0.34, hs - 0.42, 0]]), 0.02, 5, c=fc))
    for sx in (-1, 1):
        parts.append(sphere(0.034, 8, 5, c=fc).move(sx * 0.34, hs - 0.42, 0))
    # lantern: cup, tapered glass, corner bars, pagoda cap, finial
    y0 = hs - 0.06
    parts.append(lathe([(0.04, y0 - 0.04), (0.09, y0), (0.15, y0 + 0.06), (0.15, y0 + 0.09)], 6, c=fc).flat())
    gh = 0.48
    gl = lathe([(0.13, y0 + 0.09), (0.215, y0 + 0.09 + gh)], 6)
    t = (gl.v[:, 1] - (y0 + 0.09)) / gh
    cg = col(glass, 0.25); ch = col('#FFDD96', 0.25)
    gl.c[:] = cg[None, :] * (1 - np.clip(1 - np.abs(t - 0.4) * 2.0, 0, 1))[:, None] + ch[None, :] * np.clip(1 - np.abs(t - 0.4) * 2.0, 0, 1)[:, None]
    gl.emit(emit)
    parts.append(gl.flat())
    for i in range(6):
        a = i * math.pi / 3
        ca, sa = math.cos(a), math.sin(a)
        parts.append(tube(np.array([[0.135 * ca, y0 + 0.08, 0.135 * sa], [0.222 * ca, y0 + 0.1 + gh, 0.222 * sa]]), 0.012, 4, c=fc, caps=False))
    yc = y0 + 0.09 + gh
    parts.append(lathe([(0.25, yc - 0.01), (0.255, yc + 0.02), (0.13, yc + 0.13), (0.07, yc + 0.17), (0.07, yc + 0.21), (0.03, yc + 0.25), (0.0, yc + 0.26)], 6, c=fc).flat())
    parts.append(sphere(0.04, 8, 5, c=fc).move(0, yc + 0.29, 0))
    parts.append(lathe([(0.012, yc + 0.31), (0.0, yc + 0.4)], 5, c=fc))
    return {'s': Mesh.merge(parts), 'halos': [((0, y0 + 0.09 + gh * 0.45, 0), 0.6, mixc(glass, '#FF9A2E', 0.3) * 0.9)],
            'decals': [(0, 0, 0.9, 0.9, 0, 0.6)], 'dims': dict(lamp_y=y0 + 0.09 + gh * 0.45)}


def suitcase(w=0.62, h=0.42, d=0.22, c='#8A5A34', strap='#5B3A22'):
    """old leather suitcase standing on its long edge (centred, base y = 0)"""
    parts = [rbox(w, h, d, 0.035).paint(jitter(c, 0.05, 0.55))]
    for sx in (-1, 1):
        parts.append(rbox(0.045, h + 0.008, d + 0.01, 0.01).paint(col(strap, 0.6)).move(sx * w * 0.27, 0, 0))
        parts.append(rbox(0.06, 0.035, 0.012, 0.004).paint(col('#D9B45A', 0.3)).move(sx * w * 0.27, h * 0.62, d / 2 + 0.006))
    for sx in (-1, 1):
        for sy in (0, 1):
            parts.append(sphere(0.04, 6, 4, c=col(strap, 0.5)).scale(1, 1, 0.9).move(sx * (w / 2 - 0.02), 0.03 + sy * (h - 0.06), d / 2 - 0.02))
    hd = np.array([[-0.09, h, 0], [-0.07, h + 0.05, 0], [0.07, h + 0.05, 0], [0.09, h, 0]])
    parts.append(tube(hd, 0.013, 5, c=col(strap, 0.5)))
    return {'s': Mesh.merge(parts), 'decals': [(0, 0, w + 0.35, d + 0.4, 0, 0.55)]}


def milk_churn(h=0.62, r=0.17, c='#B9C0C8'):
    """alpine milk churn (steel can with a lid and two handles)"""
    b = lathe([(0, 0), (r * 0.92, 0), (r, 0.03), (r, h * 0.62), (r * 0.62, h * 0.8), (r * 0.6, h * 0.9), (r * 0.74, h * 0.93), (r * 0.74, h * 0.97),
               (r * 0.5, h), (0, h)], 14)
    b.paint(col(c, 0.3))
    b.shade(lambda v: 0.82 + 0.2 * np.clip(v[:, 1] / h, 0, 1))
    parts = [b]
    for yy in (h * 0.12, h * 0.5):
        parts.append(lathe([(r, yy - 0.012), (r + 0.01, yy), (r, yy + 0.012)], 14, c=col('#8E96A0', 0.3)))
    for sx in (-1, 1):
        hd = np.array([[sx * r * 0.95, h * 0.56, 0], [sx * (r + 0.07), h * 0.6, 0], [sx * (r + 0.07), h * 0.72, 0], [sx * r * 0.72, h * 0.76, 0]])
        parts.append(tube(hd, 0.012, 5, c=col('#8E96A0', 0.3)))
    return {'s': Mesh.merge(parts), 'decals': [(0, 0, r * 3.6, r * 3.6, 0, 0.55)]}


# ------------------------------------------------------------------ railway
def track(L, gauge=1.44, sleeper_step=0.64, y_rail=0.0, sleepers_to=None, ballast_c='#9A9282'):
    """straight track along +X from x = 0 (centred on z), rail top at y = y_rail: ballast bed, sleepers, two rails"""
    yb = y_rail - 0.17
    bal = prism([(-1.75, yb - 0.62), (1.75, yb - 0.62), (1.22, yb), (-1.22, yb)], L, c=col(ballast_c, 0.95)).ry(90).move(L / 2, 0, 0)
    bal.shade(lambda v: 0.9 + 0.08 * np.sin(v[:, 0] * 7.0) * np.sin(v[:, 2] * 9.0))
    parts = [bal]
    n = int((sleepers_to if sleepers_to is not None else L) / sleeper_step)
    for i in range(n):
        parts.append(rbox(0.24, 0.1, 2.3, 0.0).paint(jitter('#6B4A32', 0.08, 0.85)).move((i + 0.5) * sleeper_step, yb - 0.02, 0))
    for sz in (-1, 1):
        r = rbox(L, 0.14, 0.07, 0.014).paint(col('#5F6670', 0.3)).move(L / 2, yb + 0.03, sz * gauge / 2)
        top = r.n[:, 1] > 0.6
        r.c[top, :3] = col('#C9D2DC')[:3]
        parts.append(r)
    return Mesh.merge(parts)


def carriage(L=8.6, W=2.5, body='#B5221B', band=CREAM, roof_c='#5C5552', n_win=7, emit=0.85, lit_side=1):
    """passenger carriage: length along X (centred), rail top at y = 0, sides at z = +-W/2.
    lit_side: +1 / -1 = which side gets the detailed lit windows (the other side gets plain dark panes)."""
    parts = []
    y0, y1 = 0.62, 2.62
    b = rbox(L, y1 - y0, W, 0.09).paint(col(body, 0.52)).move(0, y0, 0)
    b.shade(lambda v: 0.86 + 0.14 * np.clip((v[:, 1] - y0) / (y1 - y0) * 1.6, 0, 1))
    b.emit(0.16)                                         # keeps the red vivid when the side is only grazed by the sun
    parts.append(b)
    parts.append(rbox(L + 0.012, 0.3, W + 0.012, 0.03).paint(col(mixc(body, '#000000', 0.28), 0.4)).move(0, y0 - 0.04, 0))     # dark skirt
    for yy, hh, cc in ((y0 + 0.74, 0.07, band), (y1 - 0.2, 0.05, '#E8B84A')):
        parts.append(rbox(L + 0.02, hh, W + 0.024, 0.01).paint(col(cc, 0.4)).move(0, yy, 0))
    # windows: cream frame, warm lit pane (darker toward the seats), mullion + transom
    wy0, wh = y0 + 0.95, 0.72
    pitch = (L - 2.5) / n_win
    ww = pitch * 0.66
    for sz in (-1, 1):
        zz = sz * (W / 2 + 0.006)
        for i in range(n_win):
            x = (i - (n_win - 1) / 2) * pitch
            parts.append(rbox(ww + 0.11, wh + 0.11, 0.02, 0.0).paint(col(band, 0.45)).move(x, wy0 - 0.055, zz))
            if sz == lit_side:
                pane = rbox(ww, wh, 0.02, 0.0).move(x, wy0, zz + sz * 0.008)
                t = np.clip((pane.v[:, 1] - wy0) / wh, 0, 1)
                c0 = col('#E79A3C', 0.2); c1 = col('#FFDC90', 0.2)
                pane.c[:] = c0[None, :] * (1 - t)[:, None] + c1[None, :] * t[:, None]
                pane.emit(emit)
                parts.append(pane)
                parts.append(rbox(0.035, wh, 0.03, 0.0).paint(col(band, 0.45)).move(x, wy0, zz + sz * 0.012))
                parts.append(rbox(ww + 0.02, 0.03, 0.03, 0.0).paint(col(band, 0.45)).move(x, wy0 + wh * 0.7, zz + sz * 0.012))
                parts.append(rbox(ww, 0.14, 0.025, 0.0).paint(col('#8C4A2A', 0.5)).move(x, wy0, zz + sz * 0.011))          # seat backs
            else:
                parts.append(rbox(ww, wh, 0.02, 0.0).paint(col('#2B3A4A', 0.2)).move(x, wy0, zz + sz * 0.008))
        for sx in (-1, 1):                                # doors near both ends
            x = sx * (L / 2 - 0.62)
            parts.append(rbox(0.62, y1 - y0 - 0.36, 0.02, 0.0).paint(col(mixc(body, '#000000', 0.16), 0.5)).emit(0.12).move(x, y0 + 0.1, zz))
            dw = rbox(0.34, 0.5, 0.02, 0.0).move(x, wy0 + 0.2, zz + sz * 0.008)
            if sz == lit_side:
                dw.paint(col('#FFD98E', 0.2)).emit(emit * 0.9)
            else:
                dw.paint(col('#2B3A4A', 0.2))
            parts.append(dw)
            parts.append(rbox(0.035, 0.6, 0.03, 0.008).paint(col('#D9B45A', 0.3)).move(x - sx * 0.38, y0 + 0.5, zz + sz * 0.012))
    # roof: elliptical arc
    k = 9
    th = np.radians(np.linspace(-90, 90, k))
    Pr = np.zeros((2, k, 3))
    for i, x in enumerate((-L / 2 - 0.02, L / 2 + 0.02)):
        Pr[i, :, 0] = x
        Pr[i, :, 1] = y1 - 0.03 + 0.36 * np.cos(th)
        Pr[i, :, 2] = (W / 2 + 0.03) * np.sin(th)
    roof = surface(Pr, hint=(0, 1, 0))
    roof.paint(col(roof_c, 0.42))
    roof.shade(lambda v: 0.86 + 0.5 * np.clip((v[:, 1] - y1) / 0.36, 0, 1))
    parts.append(roof)
    for x in (-L / 2 - 0.02, L / 2 + 0.02):
        pts = np.stack([np.full(k, x), y1 - 0.03 + 0.36 * np.cos(th), (W / 2 + 0.03) * np.sin(th)], axis=1)
        parts.append(poly(pts, (np.sign(x), 0, 0), c=col(mixc(roof_c, '#000000', 0.2), 0.5)))
    for x in (-L * 0.28, 0.0, L * 0.28):
        parts.append(rbox(0.5, 0.09, 0.3, 0.03).paint(col(mixc(roof_c, '#FFFFFF', 0.1), 0.4)).move(x, y1 + 0.3, 0))
    # ends: dark gangway
    for sx in (-1, 1):
        parts.append(rbox(0.16, 1.9, 0.86, 0.03).paint(col('#2A2623', 0.7)).move(sx * (L / 2 + 0.06), y0 + 0.05, 0))
    # underframe + bogies
    parts.append(rbox(L - 1.0, 0.3, W - 0.7, 0.03).paint(col('#2B2826', 0.7)).move(0, 0.34, 0))
    for sx in (-1, 1):
        bx = sx * (L / 2 - 1.55)
        parts.append(rbox(1.9, 0.26, W - 0.5, 0.04).paint(col('#33302E', 0.6)).move(bx, 0.2, 0))
        for dx in (-0.6, 0.6):
            for sz in (-1, 1):
                wl = cyl(0.3, 0.12, 12, 0.02, c=col('#3D3A38', 0.4)).rx(90).move(bx + dx, 0.3, sz * 0.72 - 0.06)
                parts.append(wl)
    return Mesh.merge(parts)


# ------------------------------------------------------------------ far scenery
def viaduct(n=12, span=9.4, pier_w=2.0, y_top=16.0, y_spring=9.0, depth=4.2, c='#C9B899', c_dark='#7E6F5C'):
    """stone arch viaduct along +X from x = 0 (base y = 0, front face z = +depth/2). Faceted, front + undersides."""
    parts = []
    r = (span - pier_w) / 2
    zf = depth / 2
    k = 11
    for b in range(n):
        x0 = b * span
        xs = np.concatenate([[x0, x0 + pier_w / 2], x0 + span / 2 + r * np.cos(np.radians(np.linspace(180, 0, k)))[1:-1], [x0 + span - pier_w / 2, x0 + span]])
        ya = np.concatenate([[y_spring, y_spring], y_spring + r * np.sin(np.radians(np.linspace(180, 0, k)))[1:-1], [y_spring, y_spring]])
        Pf = np.zeros((len(xs), 2, 3))
        Pf[:, 0, 0] = xs; Pf[:, 1, 0] = xs
        Pf[:, 0, 1] = ya; Pf[:, 1, 1] = y_top
        Pf[:, :, 2] = zf
        face = surface(Pf, hint=(0, 0, 1))
        cc = jitter(c, 0.05, 0.88)
        face.paint(cc)
        face.c[:, :3] *= (0.9 + 0.1 * (face.v[:, 1] - y_spring) / (y_top - y_spring))[:, None]
        parts.append(face)
        # intrados (arch underside) + the pier flanks inside the opening
        xi = xs[1:-1]; yi = ya[1:-1]
        Pi = np.zeros((len(xi), 2, 3))
        Pi[:, 0, 0] = xi; Pi[:, 1, 0] = xi; Pi[:, 0, 1] = yi; Pi[:, 1, 1] = yi
        Pi[:, 0, 2] = zf; Pi[:, 1, 2] = -zf
        parts.append(surface(Pi, hint=(0, -1, 0), c=col(mixc(c, c_dark, 0.75), 0.9)))
        # piers (slightly battered), front + the two flanks
        for (xa, xb) in ((x0, x0 + pier_w / 2), (x0 + span - pier_w / 2, x0 + span)):
            parts.append(poly(np.array([[xa, 0, zf + 0.25], [xb, 0, zf + 0.25], [xb, y_spring, zf], [xa, y_spring, zf]]), (0, 0, 1), c=jitter(c, 0.03, 0.88)))
        for (xx, nx) in ((x0 + pier_w / 2, 1), (x0 + span - pier_w / 2, -1)):
            parts.append(poly(np.array([[xx, 0, zf + 0.25], [xx, 0, -zf], [xx, y_spring, -zf], [xx, y_spring, zf]]), (nx, 0, 0), c=col(mixc(c, c_dark, 0.55), 0.9)))
        # arch ring (voussoirs), a thin lighter band proud of the face
        ring = np.zeros((k, 2, 3))
        aa = np.radians(np.linspace(180, 0, k))
        ring[:, 0, 0] = x0 + span / 2 + r * np.cos(aa); ring[:, 0, 1] = y_spring + r * np.sin(aa)
        ring[:, 1, 0] = x0 + span / 2 + (r + 0.55) * np.cos(aa); ring[:, 1, 1] = y_spring + (r + 0.55) * np.sin(aa)
        ring[:, :, 2] = zf + 0.08
        parts.append(surface(ring, hint=(0, 0, 1), c=col(mixc(c, '#FFFFFF', 0.28), 0.85)))
    Ltot = n * span
    for b in range(n):                                   # pier caps at the springing line
        for xc in (b * span + pier_w / 4, (b + 1) * span - pier_w / 4):
            parts.append(rbox(pier_w / 2 + 0.3, 0.4, depth + 0.5, 0.0).paint(col(mixc(c, '#FFFFFF', 0.25), 0.85)).move(xc, y_spring - 0.4, 0.1))
    parts.append(rbox(Ltot + 1.0, 0.45, depth + 0.5, 0.0).paint(col(mixc(c, '#FFFFFF', 0.2), 0.85)).move(Ltot / 2, y_top - 0.2, 0))
    parts.append(rbox(Ltot + 1.0, 1.0, 0.4, 0.0).paint(col(mixc(c, '#FFFFFF', 0.08), 0.85)).move(Ltot / 2, y_top + 0.25, zf))
    m = Mesh.merge(parts)
    m.c[:, :3] = np.clip(m.c[:, :3], 0, 1)
    lo = m.v[:, 1] < y_spring * 0.5
    m.c[lo, :3] *= 0.9
    return m.fix_winding()


def peak(R=70.0, h=60.0, seed_=1, snow=0.5, na=34, nr=11, sharp=1.25, rock=('#4C6490', '#6F84A8'), base=('#3F7F50', '#6FA85A'),
         light=(-0.82, 0.5, 0.28)):
    """faceted alpine peak: radial ridges, a shoulder, snow cap with a ragged snowline, blue-grey rock, green foot.
    The sun shading is baked into the colours as well (crisp lit / blue shadow facets). Base y = 0."""
    rr = np.random.default_rng(seed_)
    ang = np.linspace(0, 2 * math.pi, na + 1)
    ph = rr.uniform(0, 6.28, 6)
    k1 = int(rr.integers(4, 7))
    ridge = 0.5 + 0.5 * np.abs(np.sin(ang * k1 * 0.5 + ph[0]))               # 0 in the gullies, 1 on the ridges
    ridge = 0.7 + 0.3 * ridge + 0.08 * np.sin(ang * 9 + ph[1])
    sh_a = rr.uniform(0, 6.28); sh_t = rr.uniform(0.3, 0.45); sh_h = rr.uniform(0.12, 0.22)
    dang = np.angle(np.exp(1j * (ang - sh_a)))
    s = np.linspace(0, 1, nr) ** 0.9
    Pg = np.zeros((na + 1, nr, 3))
    off = rr.uniform(-0.12, 0.12, 2)                                          # summit off-centre
    for j in range(nr):
        t = s[j]
        prof = (1 - t) ** sharp
        rad = R * t * (1.0 + (ridge - 1.0) * min(1.0, t * 2.2) + 0.1 * np.sin(ang * 3 + ph[2]) * t)
        hh = h * prof * (1.0 + 0.55 * (ridge - 0.86) * (4 * t * (1 - t)) + rr.uniform(-0.04, 0.04, na + 1) * (0 < j < nr - 1))
        hh = hh + h * sh_h * np.exp(-(dang / 0.5) ** 2) * math.exp(-((t - sh_t) / 0.16) ** 2)       # a secondary shoulder / fore-summit
        Pg[:, j, 0] = rad * np.cos(ang) + off[0] * R * (1 - t)
        Pg[:, j, 2] = rad * np.sin(ang) + off[1] * R * (1 - t)
        Pg[:, j, 1] = hh
    Pg[-1] = Pg[0]
    m = surface(Pg, hint=(0, 1, 0)).flat()
    fc = m.v.reshape(-1, 3, 3).mean(axis=1)
    fn = m.n.reshape(-1, 3, 3)[:, 0, :]
    yn = np.clip(fc[:, 1] / h, 0, 1)
    tone = rr.uniform(0, 1, len(fc))
    r0 = col(rock[0], 0.9); r1 = col(rock[1], 0.9)
    rcol = r0[None, :] * (1 - tone)[:, None] + r1[None, :] * tone[:, None]
    g0 = col(base[0], 0.9); g1 = col(base[1], 0.9)
    gcol = g0[None, :] * (1 - tone)[:, None] + g1[None, :] * tone[:, None]
    scol = np.tile(col('#FFFFFF', 0.6), (len(fc), 1))
    snowy = (yn > snow + 0.2 * (tone - 0.5) + 0.2 * (0.7 - fn[:, 1])) & (fn[:, 1] > 0.22)
    green = yn < 0.14 + 0.1 * (tone - 0.5)
    fcol = np.where(snowy[:, None], scol, np.where(green[:, None], gcol, rcol))
    # baked light: sunlit facets stay bright, the others fall to a blue shadow tone
    ndl = np.clip(fn @ _unit(light) * 1.25 + 0.12, 0, 1)
    lit = (0.5 + 0.5 * ndl)[:, None]
    shadow = np.where(snowy[:, None], col('#7C9FE0')[None, :3], fcol[:, :3] * np.array([0.5, 0.6, 0.86]))
    fcol[:, :3] = shadow * (1 - ndl)[:, None] + fcol[:, :3] * lit * ndl[:, None] / np.maximum(lit, 1e-6) * lit
    m.c[:] = np.repeat(np.clip(fcol, 0, 1), 3, axis=0)
    return m.fix_winding()


def chalet(w=7.0, d=6.0, h=3.4, wall=CREAM, wood=WOOD_D, roof='#8A4630'):
    """small alpine chalet: plaster ground floor, dark timber upper floor, wide low roof, lit windows (front = +Z)"""
    parts = [rbox(w, h * 0.5, d, 0.0).paint(col(wall, 0.8))]
    up = rbox(w + 0.25, h * 0.5, d + 0.25, 0.0).paint(col(wood, 0.75)).move(0, h * 0.5, 0)
    parts.append(up)
    parts.append(rbox(w + 0.9, 0.12, 0.7, 0.0).paint(col(mixc(wood, '#000000', 0.2), 0.75)).move(0, h * 0.5 - 0.06, d / 2 + 0.3))      # balcony
    rf = prism([(-w * 0.72, -0.2), (w * 0.72, -0.2), (0, h * 0.62)], d + 1.6, c=col(roof, 0.75)).move(0, h, 0)
    parts.append(rf)
    gb = prism([(-w * 0.52, 0), (w * 0.52, 0), (0, h * 0.45)], d + 0.2, c=col(wood, 0.75)).move(0, h, 0)
    parts.append(gb)
    for sx in (-1, 0, 1):
        for (yy, lit) in ((h * 0.16, sx != 0), (h * 0.62, True)):
            wn = rbox(w * 0.14, h * 0.2, 0.08, 0.0).paint(col('#FFD98A' if lit else '#5A4030', 0.3)).move(sx * w * 0.3, yy, d / 2 + 0.14)
            if lit:
                wn.emit(0.8)
            parts.append(wn)
    parts.append(rbox(0.6, 1.2, 0.6, 0.0).paint(col('#B9B2A4', 0.85)).move(w * 0.25, h + h * 0.25, -d * 0.15))                       # chimney
    return Mesh.merge(parts)


def pine_mesh(tiers=4, seg=7):
    """low-poly pine, height 1, radius ~0.26: MultiMesh source (instance colour tints it)"""
    parts = [lathe([(0.035, 0.0), (0.028, 0.22)], 6, c=col('#8A6240', 0.85))]
    for i in range(tiers):
        t = i / (tiers - 1)
        rr = 0.27 * (1 - 0.7 * t)
        y0 = 0.14 + 0.6 * t
        hh = 0.36 * (1 - 0.28 * t)
        cone = lathe([(0, y0 + 0.03), (rr * 0.5, y0 + 0.012), (rr, y0), (rr * 0.5, y0 + hh * 0.48), (0, y0 + hh)], seg)
        cc = mixc('#D8F0D0', '#FFFFFF', t * 0.6); cc[3] = 0.85
        cone.paint(cc)
        cone.shade(lambda v, y0=y0, hh=hh: 0.62 + 0.42 * np.clip((v[:, 1] - y0) / hh, 0, 1))
        parts.append(cone)
    m = Mesh.merge(parts)
    m.c[:, :3] = np.clip(m.c[:, :3], 0, 1)
    return m.fix_winding()


def tunnel_hill(L=17.0, half_w=5.2, h=5.8, in_w=1.75, wall_h=2.0, ring_t=0.45, ring_d=1.1, base_y=-1.6,
                grass=('#539A3A', '#7CB948'), seed_=23):
    """small grassy hill with a stone tunnel portal: the track runs along +X (rail top y = 0, centred on z = 0), the
    portal face is the plane x = 0 and the hill covers x = 0.6 .. L.  The opening is a dark panel (not a hole), so a
    carriage that drives in simply disappears behind it.  Returns one mesh."""
    rr = np.random.default_rng(seed_)
    parts = []
    # hill: flat-topped dome, faceted, cut flat at the retaining wall (x = 0.6)
    cx, a = L * 0.47, L * 0.53
    nu, nv = 11, 9
    Pg = np.zeros((nu, nv, 3))
    for i in range(nu):
        x = 0.6 + (L - 0.6) * i / (nu - 1)
        u = (x - cx) / a
        sc = math.sqrt(max(1.0 - u ** 4, 0.0)) if i < nu - 1 else 0.02
        for j in range(nv):
            ang = math.pi * j / (nv - 1)
            k = 1.0 + (0.07 * rr.uniform(-1, 1) if 0 < j < nv - 1 and 0 < i < nu - 1 else 0.0)
            Pg[i, j] = (x, base_y + (h - base_y) * sc * math.sin(ang) * k, half_w * sc * math.cos(ang) * (1.25 - 0.25 * math.sin(ang)))
    hill = surface(Pg, outward_from=(cx, 0, 0)).flat()
    fc = hill.v.reshape(-1, 3, 3).mean(axis=1)
    fn = hill.n.reshape(-1, 3, 3)[:, 0, :]
    tone = rr.uniform(0, 1, len(fc))
    g0 = col(grass[0], 0.9); g1 = col(grass[1], 0.9)
    c = g0[None, :] * (1 - tone)[:, None] + g1[None, :] * tone[:, None]
    c[:, :3] *= (0.74 + 0.26 * np.clip(fn[:, 1], 0, 1) ** 2)[:, None]
    c[:, 3] = 0.9
    hill.c[:] = np.repeat(np.clip(c, 0, 1), 3, axis=0)
    parts.append(hill)
    # retaining wall: the hill's cross-section at x = 0.6, stone coloured
    wall = np.array([Pg[0, j] for j in range(nv)])
    parts.append(poly(wall, (-1, 0, 0), c=col(STONE[3], 0.9)).flat())
    # opening: dark panel in front of the wall + a ring of stones around it
    rin = in_w
    op = [(0.5, -0.2, -rin), (0.5, wall_h, -rin)] + [(0.5, wall_h + rin * math.sin(t), -rin * math.cos(t)) for t in np.linspace(0, math.pi, 9)[1:-1]] + \
         [(0.5, wall_h, rin), (0.5, -0.2, rin)]
    dark = poly(np.array(op), (-1, 0, 0), c=col('#120F0E', 1.0))
    dark.c[dark.v[:, 1] < 0.4, :3] = col('#2A2420')[:3]               # a little light falls on the ballast at the mouth
    parts.append(dark)
    rm = rin + ring_t / 2
    for sz in (-1, 1):
        for k in range(4):
            hh = (wall_h + 0.2) / 4
            parts.append(rbox(ring_d, hh - 0.03, ring_t, 0.05).paint(jitter(STONE[int(rr.integers(len(STONE)))], 0.04, 0.86)).move(ring_d / 2, -0.2 + k * hh, sz * rm))
    nst = 9
    for k in range(nst):
        t = math.pi * (k + 0.5) / nst
        st = rbox(ring_d + (0.12 if k == nst // 2 else 0.0), ring_t + (0.14 if k == nst // 2 else 0.0), math.pi * rm / nst - 0.03, 0.05, center_y=True)
        st.paint(jitter(STONE[int(rr.integers(len(STONE)))], 0.04, 0.86))
        st.rx(math.degrees(t) - 90.0).move(ring_d / 2, wall_h + rm * math.sin(t), -rm * math.cos(t))
        parts.append(st)
    return Mesh.merge(parts).fix_winding()


def terrain(hfun, xs, zs, cfun):
    """faceted height-field. hfun(X, Z) -> Y (arrays), cfun(centres (k,3), normals (k,3)) -> (k,4) face colours"""
    X, Z = np.meshgrid(np.asarray(xs, dtype=np.float64), np.asarray(zs, dtype=np.float64), indexing='ij')
    Pg = np.stack([X, hfun(X, Z), Z], axis=2)
    m = surface(Pg, hint=(0, 1, 0)).flat()
    fc = m.v.reshape(-1, 3, 3).mean(axis=1)
    fn = m.n.reshape(-1, 3, 3)[:, 0, :]
    m.c[:] = np.repeat(np.clip(cfun(fc, fn), 0, 1), 3, axis=0)
    return m.fix_winding()


if __name__ == '__main__':
    seed(1)
    for name, fn in [('daisy', daisy_mesh), ('flower_box', flower_box), ('basket', hanging_basket), ('station', station), ('house', station_house), ('bench', bench),
                     ('clock', station_clock), ('bracket', scroll_bracket), ('lamp', street_lamp), ('suitcase', suitcase), ('churn', milk_churn),
                     ('track', lambda: track(30.0)), ('carriage', carriage), ('viaduct', viaduct), ('peak', peak), ('chalet', chalet),
                     ('pine', pine_mesh)]:
        r = fn()
        if isinstance(r, dict):
            t = sum(v.tris for v in r.values() if isinstance(v, Mesh))
            extra = {k: len(v) for k, v in r.items() if isinstance(v, list)}
        else:
            t = r.tris; extra = ''
        print('%-12s %6d tris %s' % (name, t, extra))
