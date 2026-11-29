"""Alpine Station world layout (concept 03: design/01_CONCEPT_ART/03_alpine_station.png).  python3 tools/environment/gen_alpine.py
Writes tools/environment/_build/alpine/{*.bin,manifest.json}; build_world.gd turns that into scenes/world/alpine/Alpine.tscn.

Cameras: contract (0, 2.25, 6.6) -> (0, 1.85, 0), FOV 46; gameplay's own rig for this world sits at (0, 2.75, 7.1), looks down
~9 deg, FOV ~48 (scripts/gameplay/camera_rig.gd), far plane 400 m. On 9:16 the visible half-width at distance d is ~0.25 * d
and the toy table / tower hide |ndc_x| < 0.61, so each side has a strip ~20 % of the screen wide:
  left strip  = the station (canopy with carved beams on top, hanging lantern + flower basket, clock, lit window with a
                flower box, bench, stone base),
  right strip = snowy peaks, pine hills, viaduct, the red train behind the flower-box railing, the street lamp.
The platform is wedge shaped (a "Keilbahnhof"): the station facade runs 30 deg to the view axis on the left, the track
6 deg on the right, which gives the strong perspective convergence of the concept with a narrow phone lens.
Play lane v2 (CONTRACTS section 8): |x| < 1.6 for z in [-2.2, 2.2], |x| < 0.85 for z in [2.2, 7.5]; props beside the
cannon lane stay below y = 1.3.  `SCREEN=1 python3 gen_alpine.py` prints where the key props land on a phone / tablet."""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import *
import props as P
import props_harbor as H
import props_alpine as A

HERE = os.path.dirname(os.path.abspath(__file__))
seed(303)
K = P.Kit('alpine')
W = K.W
W.meta['deck']['material'] = 'deck_gloss'
W.bucket('props_ns', 'vcol', shadow=False)
W.bucket('far', 'vcol', shadow=False)
W.bucket('clouds', 'cloud', shadow=False, cull_margin=40.0)
W.bucket('glowpools', 'glow_decal', shadow=False)
W.bucket('swing', 'swing', shadow=True, cull_margin=0.3)            # hanging lanterns (vertex-shader pendulum)
W.bucket('tunnel', 'vcol', shadow=False)
K.map['s_noshadow'] = 'props_ns'
SUN = np.array([0.24, -0.62, -0.75])      # direction the sunlight travels: from behind the camera, a little from the left
HALOS = []
HALO_SW = []        # per glow sprite: (drop below the hook, phase) for env_sway, (0, 0) = static
FLOWERS = []
LAMPS = []          # (world pos, radius, strength): warm light baked into the vertex emission of nearby props


def put(prop, pos=(0, 0, 0), ry=0.0, s=1.0, mapping=None):
    """Kit.put + collects 'halos' (glow sprites) and 'flowers' (daisy instances), drops non-geometry keys"""
    prop = dict(prop)
    R = rot_matrix(1, math.radians(ry)) * s
    sw = prop.pop('swing', None)             # phase (env_sway.gdshaderinc): the prop hangs from its origin and sways
    if sw is not None:
        W.add('swing', P.hang(prop.pop('s').placed(pos, ry, s), pos[1], sw))
    for (p, sc, c) in prop.pop('halos', []):
        q = P._xf_pt(p, pos, ry, s)
        HALOS.append((q, sc * s, c))
        HALO_SW.append((max(pos[1] - q[1], 0.0), sw) if sw is not None else (0.0, 0.0))
    for (M, c) in prop.pop('flowers', []):
        M2 = np.zeros((3, 4))
        M2[:, :3] = R @ M[:, :3]
        M2[:, 3] = R @ M[:, 3] + np.asarray(pos, dtype=np.float64)
        FLOWERS.append((M2, c))
    prop.pop('dims', None)
    K.put(prop, pos, ry, s, mapping)


def at(local, pos, ry, s=1.0):
    return tuple(P._xf_pt(local, pos, ry, s))


def scr(p, aspect=9 / 16, top_y=3.6):
    """screen position (fractions from the left / top) of a world point for the gameplay camera rig"""
    pos = np.array([0.0, 2.25 + 0.45 + 0.05, 6.6 + 0.5])
    t = 0.45
    frac = 0.11
    if aspect < 9 / 16:
        k = (9 / 16) / aspect
        t *= k ** 0.7
        frac = 0.11 + 0.04 * min(1.0, (k - 1) / 0.22)
    elif aspect > 9 / 16:
        t *= 1.0 - 0.04 * min(1.0, (aspect - 9 / 16) / 0.19)
    s = min(1.0, max(0.0, (4.0 - top_y) / 1.5))
    t *= 1.0 - 0.05 * s
    pitch = math.atan2(pos[1] - (4.10 - 0.2 * s), pos[2]) + math.atan((1 - 2 * frac) * t)
    d = np.asarray(p, dtype=np.float64) - pos
    cz = -(d[2] * math.cos(pitch) + d[1] * math.sin(pitch))          # depth along the view axis
    cy = d[1] * math.cos(pitch) - d[2] * math.sin(pitch) * -1.0 * 0 + (-d[2]) * 0
    # camera basis: forward f = (0, -sin p, -cos p), up u = (0, cos p, -sin p)
    fwd = np.array([0, -math.sin(pitch), -math.cos(pitch)]); up = np.array([0, math.cos(pitch), -math.sin(pitch)])
    depth = float(d @ fwd)
    if depth <= 0.01:
        return (9.0, 9.0)
    return (0.5 + 0.5 * d[0] / depth / (t * aspect), 0.5 - 0.5 * float(d @ up) / depth / t)


REPORT = []


def mark(name, p):
    REPORT.append((name, tuple(float(x) for x in p)))


# ------------------------------------------------------------------ frames
# station wing (platform canopy): local +X runs along its wall away from the camera, +Z = out over the platform (+x world)
ST = (-3.95, 0.0, 1.6); SRY = 90.0
# station house (gable front) at the far end of the wing: local frame = world axes, front in the plane z = HS z
HS = (-7.0, 0.0, -8.6)
# track / platform edge: local +X runs along the edge away from the camera, +Z = out over the track
TR = (3.93, 0.0, 9.0); TRY = 96.0
TAN_E = math.tan(math.radians(6.0))


def sl(x, y, z):
    return at((x, y, z), ST, SRY)


def hl(x, y, z):
    return (HS[0] + x, HS[1] + y, HS[2] + z)


def tl(x, y, z):
    return at((x, y, z), TR, TRY)


def edge_x(z):
    """world x of the platform edge at world z"""
    return TR[0] + (np.asarray(z, dtype=np.float64) - TR[2]) * TAN_E


# ------------------------------------------------------------------ station (left): wing with the platform canopy + gable house
seed(311)
st = A.station(L=10.2, D=3.4, canopy=2.0, post_z=1.72, posts=(1.0, 4.2, 7.5), windows=(8.5,), doors=(5.2,), detail_x0=6.2)
SD = st['dims']
put(st, ST, SRY)
PZ = SD['post_z']; PY = SD['purlin_y']; SL = SD['L']
for i, px in enumerate(SD['posts']):
    mark('canopy post %d foot' % i, sl(px, 0, PZ)); mark('canopy post %d top' % i, sl(px, PY, PZ))
mark('canopy eave near (z=0)', sl(2.0, SD['eave_y'], SD['canopy'])); mark('canopy eave far end', sl(SL, SD['eave_y'], SD['canopy']))
seed(312)
WIN = (3.9, 1.6, 0.9, 1.35)              # the window the phone sees: x, sill, w, h (house-local)
hs = A.station_house(Wd=5.5, D=5.2, windows=(WIN, (1.45, 1.6, 0.9, 1.35)), detail_x0=1.6)
HD = hs['dims']
put(hs, HS, 0.0)
mark('house right corner (ground)', hl(HD['Wd'], 0, 0)); mark('house right eave (front)', hl(HD['Wd'] + HD['over_x'], HD['eave_y'], HD['over_z']))
mark('house gable apex', hl(HD['Wd'] / 2, HD['apex_y'], HD['over_z']))
mark('window centre', hl(WIN[0], WIN[1] + WIN[3] / 2, 0)); mark('window sill', hl(WIN[0], WIN[1], 0))

# lanterns under the canopy (hung from the purlin) + their light
for (lx, ch, swp) in ((8.85, 0.3, 3.3), (2.2, 0.26, 5.7)):
    ln = H.lantern(0.72, 0.2, ch, glass='#FFAA3A', emit=1.6)
    p = sl(lx, PY, PZ)
    if p[2] < -2.7:                          # only the far lantern sways: the near one hangs beside the play volume (|x| < 2.3)
        ln['swing'] = swp
    hsz = 1.05 if p[2] < -3.9 else min(1.05, -1.64 - p[0])      # glow sprites are geometry too: keep them out of the table lane
    ln['halos'] = [(q, hsz, np.asarray(c) * 1.25) for (q, sz, c) in ln['halos']]
    put(ln, p, 0.0)
    yl = PY - ch - 0.17 - 0.72 * 0.55
    LAMPS.append((np.array([p[0], yl, p[2]]), 2.4, 0.8))
    mark('lantern xl=%.1f' % lx, (p[0], yl, p[2]))
# hanging flower baskets (on long chains from the canopy rafters)
seed(313)
for (bx, bz, yr, r) in ((8.7, 0.9, 3.38, 0.46), (5.7, 0.95, 3.3, 0.38), (1.9, 0.95, 3.3, 0.38)):
    yh = SD['wall_h'] - bz * SD['slope'] - 0.2
    p = sl(bx, yh, bz)
    put(A.hanging_basket(r, yh - yr), p, rnd(0, 360))
    mark('basket xl=%.1f' % bx, (p[0], yr, p[2]))
# round station clock on the house wall, right of the window
cw = np.array(hl(4.78, 2.42, 0.0))
W.add('props', A.station_clock(0.36).move(0, 0, 0.14), tuple(cw))
W.add('props', rbox(0.16, 0.5, 0.1, 0.02).paint(col(A.IRON, 0.4)).move(0, 0.3, 0.05), tuple(cw))
mark('wall clock', cw)
# window flower boxes, bench under the window, flower barrel at the house corner, a few station things
seed(314)
for (wx, sy, ww, wh) in HD['windows']:
    put(A.flower_box(ww + 0.5, 0.3, 0.24), hl(wx, sy - 0.4, 0.27), 0.0)
put(A.bench(1.6), hl(WIN[0] - 0.05, 0, 0.62), 0.0)
mark('bench seat', hl(WIN[0], 0.5, 0.62))
LAMPS.append((np.array(hl(WIN[0], WIN[1] + 0.5, 0.6)), 1.6, 0.5))
put(H.flower_barrel(0.36, 0.48, n=0), hl(HD['Wd'] + 0.25, 0, 0.55), 30)
put({'flowers': A._flower_dome((0, 0.58, 0), 0.36, 0.3, 0.36, 26, (0.07, 0.1))}, hl(HD['Wd'] + 0.25, 0, 0.55), 30)
put(A.milk_churn(0.7, 0.19), hl(1.0, 0, 0.5), 20)
put(A.milk_churn(0.62, 0.17), hl(0.55, 0, 0.42), 80)
put(A.bench(1.7), sl(5.9, 0, 0.6), SRY)
put(A.suitcase(0.7, 0.46, 0.24), sl(4.55, 0, 0.42), 100)
put(A.suitcase(0.5, 0.36, 0.2, '#6E8B4A', '#3F5228'), sl(4.5, 0.47, 0.42), 80)

# ------------------------------------------------------------------ platform edge (right): kerb, railing, flower boxes, lamps
seed(321)
E0, E1 = 0.4, 21.6                       # edge extent along the track frame (world z 8.6 .. -12.5)
kerb = rbox(E1 - E0, 0.5, 0.34, 0.0).paint(col('#CFC7B6', 0.8)).move((E0 + E1) / 2, -0.488, -0.17)
W.add('props_ns', kerb, TR, TRY)
W.add('props_ns', rbox(E1 - E0, 0.6, 0.2, 0.0).paint(col('#8C8478', 0.9)).move((E0 + E1) / 2, -1.05, -0.1), TR, TRY)
RZ = -0.52                               # railing line, local z
RSP = 1.69
for i in range(0, 12, 2):                # two spans per piece (long triangles would trip the bounding-box lane test)
    put(P.railing(tl(1.0 + i * RSP, 0, RZ), tl(1.0 + (i + 2) * RSP, 0, RZ), h=0.94, spacing=RSP, c_post=A.WOOD, c_rail=A.WOOD_L,
                  end_posts=(i == 0, True)))
for k in (5.5, 6.5, 7.5, 8.5, 10.5):
    bxl = 1.0 + k * RSP
    seed(int(bxl * 10))
    put(A.flower_box(1.15, 0.28, 0.22, n=30), tl(bxl, 0.63, RZ - 0.2), TRY + 180)
    mark('flower box xl=%.1f' % bxl, tl(bxl, 1.0, RZ - 0.2))
# one street lamp, standing on the railing line (it replaces the post there): on a phone its whole head stays right of the
# strip a full-width tower can cover (|ndc x| < 0.61 -> 80.5 %), see `SCREEN=1`. The second lamp further down the platform
# was removed: it stood at 61 % of the width, i.e. always behind the tower.
for (k, hh) in ((7.0, 4.2),):
    lxl = 1.0 + k * RSP
    lp = A.street_lamp(hh)
    p = tl(lxl, 0, RZ + 0.06)
    put(lp, p, TRY)
    LAMPS.append((np.array([p[0], lp['dims']['lamp_y'], p[2]]), 2.0, 0.5))
    mark('street lamp xl=%.1f top' % lxl, (p[0], hh, p[2])); mark('street lamp xl=%.1f foot' % lxl, p)
    for (dx_, nm) in ((-0.34, 'left arm'), (0.34, 'right arm')):
        mark('street lamp xl=%.1f %s' % (lxl, nm), (p[0] + dx_, hh - 0.6, p[2]))
# end of the platform: short railing across
ez = -12.2
put(P.railing((HS[0] + HD['Wd'] + 0.5, 0, ez), (float(edge_x(ez)) - 0.6, 0, ez), h=0.94, spacing=1.4, c_post=A.WOOD, c_rail=A.WOOD_L))

# ------------------------------------------------------------------ track + red train
seed(331)
RAIL_Y = -0.42
CS = 1.15                                # carriage scale
TZ = 0.3 + 1.25 * CS                     # track centre, local z (near side 0.3 off the platform edge)
PORTAL = 57.0                            # tunnel portal, local x along the track
W.add('props_ns', A.track(PORTAL + 2.0 + 2.0, y_rail=RAIL_Y, sleepers_to=PORTAL + 2.6).move(-2.0, 0, TZ), TR, TRY)
# the train = 4 instances of one carriage under Scenery/Train (scripts/world/train.gd): parked here, it leaves along +X
# (away from the camera) into the tunnel and comes back. Instance transforms are local to the Train node (= track frame).
CAR_X = (16.5, 26.9, 37.3, 47.7)
CAR_HALF = 4.3 * CS + 0.03
car_mesh = A.carriage(8.6, 2.5, lit_side=-1)
TRAIN_XF = []
for i, xl in enumerate(CAR_X):
    M = np.zeros((3, 4)); M[:, :3] = np.eye(3) * CS; M[:, 3] = (xl, RAIL_Y, TZ)
    TRAIN_XF.append(M)
    mark('carriage %d near end (roof)' % i, tl(xl - 4.3 * CS, RAIL_Y + 2.95 * CS, TZ - 1.25 * CS))
    mark('carriage %d far end (floor)' % i, tl(xl + 4.3 * CS, RAIL_Y + 0.62 * CS, TZ - 1.25 * CS))
TRAIN_HIDE = PORTAL + 0.6 + CAR_HALF + 0.1           # carriage centre from which it is completely behind the portal wall
TRAIN_TRAVEL = TRAIN_HIDE - CAR_X[0] + 1.0
W.add('tunnel', A.tunnel_hill().move(PORTAL, RAIL_Y, TZ), TR, TRY)
mark('tunnel portal (crown)', tl(PORTAL, RAIL_Y + 4.0, TZ)); mark('tunnel hill top', tl(PORTAL + 8.0, RAIL_Y + 5.8, TZ))

# ------------------------------------------------------------------ deck: polished planks, clipped to the wedge
DX0, DX1, DZ0, DZ1 = -8.0, 4.2, -12.5, 8.6
DECK_COLS = ['#7C4119', '#86491C', '#753C17', '#8D4F1F', '#81461B', '#783F18', '#915221', '#6F3815']
seed(341)
dk = P.plank_deck(DX0, DX1, DZ0, DZ1, plank_w=0.245, seg_len=1.7, colors=DECK_COLS, rough=0.44, len_range=(2.2, 4.4))


def _left_x(z):
    z = np.asarray(z, dtype=np.float64)
    return np.where(z > ST[2] + 0.2, DX0, np.where(z > HS[2] - 0.15, ST[0] - 0.3, HS[0] + HD['Wd'] - 0.3))     # never under the buildings


def clip_deck(m):
    hi = edge_x(m.v[:, 2]) - 0.33
    lo = _left_x(m.v[:, 2])
    m.v[:, 0] = np.clip(m.v[:, 0], lo, np.maximum(hi, lo))
    a, b, c = m.v[m.f[:, 0]], m.v[m.f[:, 1]], m.v[m.f[:, 2]]
    m.f = m.f[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-7]
    return m


W.add('deck', clip_deck(dk))
und = P.under_plane(DX0, DX1, DZ0, DZ1, c='#4A2812')
und.v[:, 0] = np.minimum(und.v[:, 0], edge_x(und.v[:, 2]) - 0.3)
W.add('deck', und)
W.add('props_ns', rbox(float(edge_x(DZ0)) + 1.6, 0.9, 0.12, 0.0).paint(col(A.WOOD_DD, 0.8)).move((float(edge_x(DZ0)) - 1.6) / 2, -0.93, DZ0 - 0.06))

# ------------------------------------------------------------------ foreground, beside the cannon lane (all below y = 1.3)
seed(351)


def planter(w, h, d, n):
    pb = P.planter_box(w, h, d, A.WOOD)
    out = dict(pb)
    k = max(1, int(round(w / 0.4)))
    out['w'] = Mesh.merge([P.leaf_clump(min(w / k, d) * 0.6, 20, A.LEAF[0], A.LEAF[1]).move((i - (k - 1) / 2) * w / k, h - 0.05, 0) for i in range(k)])
    out['flowers'] = A._flower_dome((0, h + 0.02, 0), w * 0.5, 0.26, d * 0.55, n, (0.075, 0.11))
    return out


put(planter(0.95, 0.5, 0.46, 34), (1.6, 0, 2.95), -8)
put(planter(0.7, 0.42, 0.42, 24), (2.3, 0, 3.8), 12)
put(A.suitcase(0.66, 0.44, 0.24, '#8A5A34'), (-1.32, 0, 2.72), 22)
put(A.suitcase(0.52, 0.36, 0.2, '#A0463A', '#5B2A22'), (-1.62, 0, 3.02), -30)
put(A.milk_churn(0.66, 0.18), (-1.2, 0, 3.4), 0)
put(H.flower_barrel(0.38, 0.5, n=0), (-2.2, 0, 2.6), 60)
put({'flowers': A._flower_dome((0, 0.6, 0), 0.38, 0.32, 0.38, 28, (0.075, 0.105))}, (-2.2, 0, 2.6), 60)

# ------------------------------------------------------------------ terrain, viaduct, chalets, peaks
def smooth(a, b, x):
    t = np.clip((np.asarray(x, dtype=np.float64) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ground(X, Z):
    X = np.asarray(X, dtype=np.float64); Z = np.asarray(Z, dtype=np.float64)
    dx = np.maximum(np.abs(X + 1.0) - 14.0, 0)
    dz = np.maximum(np.maximum(Z - 12.0, -48.0 - Z), 0)
    b = smooth(0, 30, np.hypot(dx, dz))                                  # 0 inside the flat station zone
    roll = 1.4 * np.sin(X * 0.045 + 1.0) * np.sin(Z * 0.04 + 2.0) + 0.7 * np.sin(X * 0.1 + Z * 0.07 + 0.5)
    valley = -9.0 * np.exp(-((Z + 94.0) / 20.0) ** 2) * (0.75 + 0.25 * np.cos(X * 0.02))
    rise = 21.0 * smooth(-108, -205, Z) + 6.0 * np.sin(X * 0.028 + 0.6) * smooth(-105, -160, Z) + 3.5 * np.sin(X * 0.06 + 2.1) * smooth(-120, -200, Z)
    side = 9.0 * smooth(38, 130, np.abs(X)) * smooth(10, -60, Z)
    return -0.95 + b * (roll + valley + rise + side)


def ground_col(fc, fn):
    rr = np.random.default_rng(17)
    tone = rr.uniform(0, 1, len(fc))
    g0 = col('#539A3A', 0.9); g1 = col('#7CB948', 0.9); gd = col('#2C7340', 0.9)
    c = g0[None, :] * (1 - tone)[:, None] + g1[None, :] * tone[:, None]
    forest = (np.sin(fc[:, 0] * 0.043 + 1.3) * np.sin(fc[:, 2] * 0.05 + 0.4) + 0.35 * np.sin(fc[:, 0] * 0.11 + fc[:, 2] * 0.09) > -0.05) & (fc[:, 2] < -105)
    c = np.where(forest[:, None], gd[None, :] * (0.85 + 0.3 * tone)[:, None], c)
    c[:, :3] *= (0.78 + 0.22 * np.clip(fn[:, 1], 0, 1) ** 3)[:, None]
    c[:, 3] = 0.9
    return c


c1 = [0, 7, 14, 21, 29, 38, 48, 60, 74, 90, 110, 135, 165, 200, 245]
xs = np.array([-v for v in c1[:0:-1]] + c1, dtype=np.float64)
zs = np.array([16, 8, 0, -8, -16, -24, -32, -40, -48, -56, -64, -72, -80, -88, -96, -104, -113, -123, -134, -146, -160, -176, -194,
               -214, -236, -260, -288, -335], dtype=np.float64)
W.add('far', A.terrain(ground, xs, zs, ground_col))

seed(361)
VIA = (-86.0, -4.4, -99.0); VRY = 5.0
W.add('far', A.viaduct(n=16, span=9.4, y_top=16.0, y_spring=9.2), VIA, VRY)
mark('viaduct top (centre)', at((75.0, 16.0, 2.1), VIA, VRY)); mark('viaduct arch crown', at((70.5 + 4.7, 12.9, 2.1), VIA, VRY))
for (x, z, s, ry) in ((-30.0, -152.0, 1.0, 20), (24.0, -168.0, 1.1, -15), (62.0, -146.0, 0.95, -30), (-66.0, -172.0, 1.1, 35), (40.0, -205.0, 1.2, 10),
                      (16.0, -131.0, 0.9, -5)):
    W.add('far', A.chalet(), (x, float(ground(x, z)) - 0.3, z), ry, s)
    mark('chalet %d' % x, (x, float(ground(x, z)) + 3.0, z))
for (x, z, R, h, sd, sn) in ((50.0, -296.0, 92.0, 56.0, 3, 0.56), (-36.0, -302.0, 86.0, 52.0, 5, 0.6), (-122.0, -286.0, 92.0, 44.0, 7, 0.64),
                             (132.0, -282.0, 96.0, 46.0, 9, 0.62), (6.0, -322.0, 74.0, 39.0, 11, 0.66), (-80.0, -316.0, 72.0, 37.0, 13, 0.66),
                             (92.0, -318.0, 74.0, 41.0, 15, 0.64)):
    W.add('far', A.peak(R, h, sd, snow=sn), (x, 11.0, z))
    mark('peak x=%d summit' % x, (x, 11.0 + h, z))

# ------------------------------------------------------------------ pines (MultiMesh)
seed(371)
PINES = []
PCOL = ['#1F6A3C', '#2A7B45', '#1B5E38', '#34884B', '#246F40']


def pine(x, z, h, y=None):
    yy = float(ground(x, z)) - 0.15 if y is None else y
    PINES.append(((x, yy, z), rnd(0, 360), h, PCOL[int(RNG.integers(len(PCOL)))]))


for (x, z, h) in ((7.6, -20.0, 5.6), (9.5, -26.0, 6.6), (6.6, -31.0, 5.0), (11.5, -17.0, 6.0), (8.4, -37.0, 6.4), (13.0, -30.0, 7.0), (6.2, -12.0, 4.4),
                  (10.5, -9.0, 5.4), (14.5, -22.0, 6.2), (9.0, -4.0, 5.0), (12.5, 1.0, 5.6),
                  (-4.2, -15.5, 6.2), (-2.4, -18.5, 5.4), (-6.5, -19.0, 7.0), (-3.6, -23.0, 6.0), (-8.5, -15.0, 6.6), (-10.0, -24.0, 7.2), (-12.0, -8.0, 6.0),
                  (-1.2, -27.0, 5.0), (-5.6, -31.0, 6.4), (-13.5, -18.0, 6.8), (-11.0, -2.0, 5.6)):
    pine(x, z, h * rnd(0.92, 1.08))
for i in range(34):                                       # the valley in front of the viaduct
    x = rnd(-60, 62); z = rnd(-88, -52)
    if abs(x + 2.4 + (z + 46.0) * 0.1) < 4.0 and z > -60:
        continue
    pine(x, z, rnd(6.0, 9.5))
for i in range(150):                                      # forests on the hills beyond
    x = rnd(-150, 150); z = rnd(-225, -118)
    k = math.sin(x * 0.043 + 1.3) * math.sin(z * 0.05 + 0.4)
    if k < -0.2 and rnd() < 0.6:
        continue
    pine(x, z, rnd(7.0, 11.0))
for i in range(22):                                       # side slopes framing the view
    sgn = -1 if i % 2 else 1
    x = sgn * rnd(22, 70); z = rnd(-60, -8)
    pine(x, z, rnd(6.0, 9.0))

# ------------------------------------------------------------------ invisible branch that dapples the foreground deck (bottom right)
seed(376)
W.bucket('dapple', 'wind', shadow=True, shadow_only=True, cull_margin=1.0)
SUNV = SUN
for (sx_, sz_, hh, r) in ((1.95, 1.9, 6.0, 0.5), (2.7, 1.1, 6.6, 0.62), (1.55, 2.7, 5.6, 0.45), (3.0, 2.3, 6.2, 0.55), (2.3, 0.2, 7.0, 0.5), (2.45, 2.9, 6.4, 0.4),
                          (-1.95, 2.2, 6.0, 0.5), (-2.7, 1.3, 6.5, 0.6), (-1.5, 2.9, 5.6, 0.42), (-3.1, 2.5, 6.2, 0.5)):
    cpos = np.array([sx_, 0.0, sz_]) - SUNV * (hh / -SUNV[1])              # the crown that shadows the deck point (sx_, sz_)
    W.add('dapple', P.leaf_clump(r, 13, squash=0.6), (float(cpos[0]), hh, float(cpos[2])))

# ------------------------------------------------------------------ clouds (soft, behind and above the peaks)
seed(381)
for (x, y, z, w, h) in [(70, 62, -330, 70, 20), (-20, 74, -340, 56, 16), (-96, 58, -320, 60, 16), (10, 104, -330, 50, 13), (118, 92, -318, 54, 14),
                        (-56, 112, -330, 46, 12), (40, 132, -320, 60, 15), (-130, 96, -300, 50, 13), (24, 50, -352, 64, 17),
                        (-70, 46, -348, 52, 14), (96, 44, -340, 46, 12), (150, 60, -300, 44, 12)]:
    W.add('clouds', P.cloud(w, h, h * 1.1, 5), (x, y, z))

for (dx_, dz_, yy_, h_) in ((5.0, -1.6, 5.0, 3.6), (8.5, 1.2, 5.3, 4.4), (11.5, -0.8, 4.9, 3.8), (14.0, 1.6, 3.4, 3.2), (7.0, 3.6, 2.6, 3.4),
                           (10.0, -3.8, 2.4, 3.8), (3.2, 4.4, 0.6, 3.0), (3.0, -4.6, 0.4, 3.4)):
    q = tl(PORTAL + dx_, RAIL_Y + yy_, TZ + dz_)
    pine(q[0], q[2], h_, y=q[1] - 0.25)

# ------------------------------------------------------------------ instances + glow
K.finish_instances()
if FLOWERS:
    W.add_multimesh('flowers', A.daisy_mesh(), [M for (M, c) in FLOWERS], [c for (M, c) in FLOWERS], material='wind', shadow=False)
W.add_multimesh('pines', A.pine_mesh(), [(p, ry, s) for (p, ry, s, c) in PINES], [c for (p, ry, s, c) in PINES], material='vcol', shadow=False)
quad = Mesh([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], np.tile([0, 0, 1], (4, 1)), [[0, 1, 2], [0, 2, 3]], uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
W.add_multimesh('glow', quad, [(p, 0.0, s) for (p, s, c) in HALOS], [c for (p, s, c) in HALOS], material='halo', shadow=False,
                custom=[[float(d), float(ph), 0.0, 0.0] for (d, ph) in HALO_SW])
W.add_multimesh('carriages', car_mesh, TRAIN_XF, None, material='vcol', shadow=False, parent='Scenery/Train',
                custom_aabb=[CAR_X[0] - CAR_HALF - 0.5, -0.5, TZ - 2.0, TRAIN_HIDE + CAR_HALF + 1.0 - (CAR_X[0] - CAR_HALF - 0.5), 4.6, 4.0])
# pools of warm light on the deck under the lanterns / lamps
for (lp, rad, st_) in LAMPS:
    q = np.array([[-1, 0, -1], [1, 0, -1], [1, 0, 1], [-1, 0, 1]], dtype=np.float64) * rad * 1.15
    m = Mesh(q, np.tile([0, 1, 0], (4, 1)), [[0, 1, 2], [0, 2, 3]], uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
    m.c[:] = np.append(col('#FFB45A')[:3], st_ * 0.55)
    W.add('glowpools', m.fix_winding().move(lp[0], 0.014, lp[2]))

# ------------------------------------------------------------------ baked vertex AO + warm lamp light on the near props
props_m = Mesh.merge(W.buckets['props'])
emis = props_m.uv2[:, 1] > 0.05
if os.environ.get('AO', '1') != '0':
    keep = props_m.c[emis].copy()
    bake_ao([props_m], occluders=[Mesh.merge(W.buckets['deck']), Mesh.merge(W.buckets['foliage'])],
            cell=0.075, radius=3, strength=0.3, edge=0.06, floor=0.72)
    props_m.c[emis] = keep                   # glowing surfaces (lantern glass, windows) stay unshaded
glow = np.zeros(len(props_m.v))
for (lp, rad, st_) in LAMPS:
    d = props_m.v - lp[None, :]
    dist = np.linalg.norm(d, axis=1)
    ndl = np.clip(-(props_m.n * d).sum(axis=1) / np.maximum(dist, 1e-6), 0, 1)
    glow += st_ * (0.25 + 0.75 * ndl) / (1.0 + (dist / (rad * 0.5)) ** 2)
glow[emis] = 0.0
props_m.uv2[:, 1] += np.clip(glow, 0, 1.2)
warm = np.clip(glow, 0, 1)[:, None]
props_m.c[:, :3] = np.clip(props_m.c[:, :3] * (1 + warm * np.array([0.3, 0.12, -0.12])), 0, 1)
W.buckets['props'] = [props_m]
for b in list(W.buckets.keys()):
    if W.buckets[b]:
        m = Mesh.merge(W.buckets[b]).fix_winding()
        W.buckets[b] = [m]


def lane_report():
    """same triangle test as tests/environment/test_alpine.gd, so layout mistakes show up before the Godot build"""
    bad = 0
    for b, lst in W.buckets.items():
        if not lst or W.meta[b].get('shadow_only') or W.meta[b].get('parent'):
            continue
        m = lst[0]
        t = m.v[m.f]
        lo = t.min(axis=1); hi = t.max(axis=1)
        above = hi[:, 1] > 0.02
        table = above & (hi[:, 0] > -1.6) & (lo[:, 0] < 1.6) & (hi[:, 2] > -2.2) & (lo[:, 2] < 2.2)
        cannon = above & ~table & (hi[:, 0] > -0.85) & (lo[:, 0] < 0.85) & (hi[:, 2] > 2.2) & (lo[:, 2] < 7.5)
        tall = above & ~table & ~cannon & (hi[:, 1] > 1.3) & (hi[:, 2] > 2.2) & (lo[:, 2] < 7.5) & (hi[:, 0] > -4.0) & (lo[:, 0] < 4.0)
        for name, mask in (('table lane', table), ('cannon lane', cannon), ('foreground y > 1.3', tall)):
            if mask.any():
                c = t[mask].mean(axis=1)
                print('  LANE VIOLATION %s: bucket %s, %d tris, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (
                    name, b, mask.sum(), c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max(), c[:, 2].min(), c[:, 2].max()))
                bad += int(mask.sum())
    for (p, sz, c) in HALOS:
        if (p[0] + sz > -1.6 and p[0] - sz < 1.6 and -2.2 < p[2] < 2.2) or (p[0] + sz > -0.85 and p[0] - sz < 0.85 and 2.2 < p[2] < 7.5):
            bad += 1
            print('  LANE VIOLATION glow sprite at %.2f %.2f %.2f size %.2f' % (p[0], p[1], p[2], sz))
    for (M, c) in FLOWERS:
        x, y, z = M[:, 3]
        if y > 0.02 and ((abs(x) < 1.65 and -2.25 < z < 2.25) or (abs(x) < 0.9 and 2.2 < z < 7.5) or (y > 1.25 and 2.2 < z < 7.5 and abs(x) < 4.0)):
            bad += 1
            print('  LANE VIOLATION flower at %.2f %.2f %.2f' % (x, y, z))
    print('  lane check: %s' % ('OK' if bad == 0 else '%d offending triangles' % bad))


lane_report()
if os.environ.get('SCREEN'):
    print('  %-34s %-22s %-14s %-14s' % ('prop', 'world', 'phone 9:16', 'tablet 3:4'))
    for name, p in REPORT:
        a = scr(p); b = scr(p, 0.75)
        print('  %-34s %6.1f %5.1f %6.1f   %4.0f%% %4.0f%%   %4.0f%% %4.0f%%' % (name, p[0], p[1], p[2], a[0] * 100, a[1] * 100, b[0] * 100, b[1] * 100))

W.extra = dict(
    env=dict(exposure=1.0, white=5.0, sky_contribution=0.3, ambient_energy=0.68, ambient_color='#F6E6D2',
             fog=True, fog_color='#C6DFF8', fog_density=0.5, fog_begin=60.0, fog_end=640.0, fog_curve=1.0,
             saturation=1.25, contrast=1.1, brightness=1.0, glow=False),
    sky=dict(zenith_color='#1156D6', mid_color='#3690F0', horizon_color='#BFE3FB', ground_color='#7FB7DA',
             sun_color='#FFF4D8', energy=1.0),
    sun=dict(dir=[float(v) for v in SUN], color='#FFF1D6', energy=2.3, shadow_distance=19.0, split=0.42),
    deck=dict(size=[60.0, 2.0, 60.0], center=[0, 0, 0], friction=0.8, bounce=0.05),   # no water here: solid ground / track bed all round, so the floor stays
    deck_gloss=dict(shader='deck_gloss', use_grain=True, specular_amount=0.3, sheen_color='#FFD29A', sheen_amount=0.34, sheen_power=2.4,
                    streak_scale=1.0, streak_amount=0.85),
    glow_decal=dict(shader='glow_decal', intensity=0.55),
    swing=dict(shader='env_swing'),
    cloud=dict(sun_dir=[float(-v) for v in SUN], lit_color=[1.45, 1.44, 1.42], shade_color=[0.9, 0.98, 1.12], haze_color='#C9E4F9'),
    preview=dict(table_a='#F5C63C', table_b='#D83A2E'),
    nodes=[dict(path='Scenery/Train', pos=list(TR), rot=[0, TRY, 0], script='res://scripts/world/train.gd',
                props=dict(travel=float(TRAIN_TRAVEL), hide_beyond=float(TRAIN_HIDE), dwell=14.0, depart=20.0, away=6.0, arrive=20.0))],
)
W.export(os.path.join(HERE, '_build', 'alpine'))
