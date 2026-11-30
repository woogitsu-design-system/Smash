"""Candy Works world layout (levels 61-80, no concept image: designed in the style of the three concept paintings).
python3 tools/environment/gen_candy_works.py
Writes tools/environment/_build/candy_works/{*.bin,manifest.json}; build_world.gd turns that into
scenes/world/candy_works/CandyWorks.tscn (+ CandyWorksPreview.tscn).

A cheerful toy confectionery hall: glazed checker tiles, pale mint walls with a candy-striped dado and tall arched
windows (real openings: blue sky and clouds behind), a pastel sweet-making machine with a gumball globe and turning
gears on the left, a belt that carries sweets across the back through a cream "glazing tunnel" (it hides the motion
behind the tower) into a bucket lift on the right, giant swirl lollipops, candy-striped pipes, pendant lamps, bunting,
jars and gift boxes.

Cameras: contract (0, 2.25, 6.6) -> (0, 1.85, 0), FOV 46; the gameplay rig sits at (0, 2.7, 7.1), looks down ~9 deg,
FOV ~48. On 9:16 the visible half-width at distance d is ~0.25 * d and the table / tower hide |ndc_x| < 0.61, so each
side has a strip ~20 % of the screen wide (105 px of 540): the layout stacks things VERTICALLY in those strips:
  left strip  = window, pendant lamp, gumball globe + pipe, machine front with gears, pink lollipop, floor
  right strip = window, pendant lamp, lift (trays with sweets ride up), small lollipop, cart with jars, floor
Play lane v2 (CONTRACTS section 8): |x| < 1.6 for z in [-2.2, 2.2], |x| < 0.85 for z in [2.2, 7.5]; props beside the
cannon lane stay below y = 1.3. On top of that this world keeps the whole box |x| < 2.3, z in [-2.5, 5.5] empty above
the floor except for the low foreground props beside the cannon lane (nothing animated comes near it).
`SCREEN=1 python3 gen_candy_works.py` prints where the key props land on a phone / tablet."""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import *
import props as P
import props_candy as C

HERE = os.path.dirname(os.path.abspath(__file__))
seed(404)
K = P.Kit('candy_works')
W = K.W
W.meta['deck']['material'] = 'deck_gloss'
W.bucket('props_ns', 'vcol', shadow=False)
W.bucket('far', 'vcol', shadow=False)                               # walls + ceiling: never shadow casters (one sun, indoors)
W.bucket('clouds', 'cloud', shadow=False, cull_margin=40.0)
W.bucket('swing', 'swing', shadow=True, cull_margin=0.6)            # pendant lamps (vertex-shader pendulum)
W.bucket('spin', 'spin', shadow=True, cull_margin=0.2)              # gears + lollipop heads (turn about world Z)
W.bucket('cloth', 'wind', shadow=False, cull_margin=0.5)             # bunting: sways, casts no shadow (it would draw ghost flags on the back wall)
W.bucket('convey', 'convey', shadow=True, cull_margin=7.0)          # sweets + cleats riding the belt (+X)
W.bucket('convey_up', 'convey_up', shadow=False, cull_margin=5.0)    # lift trays (+Y)
K.map['s_noshadow'] = 'props_ns'
SUN = np.array([0.30, -0.66, -0.69])      # direction the sunlight travels: from behind the camera, a little from the left
HALOS = []
HALO_SW = []


def put(prop, pos=(0, 0, 0), ry=0.0, s=1.0, mapping=None):
    """Kit.put + collects 'halos' (glow sprites), handles 'swing' (pendulum phase), drops non-geometry keys"""
    prop = dict(prop)
    sw = prop.pop('swing', None)
    if sw is not None:
        W.add('swing', P.hang(prop.pop('s').placed(pos, ry, s), pos[1], sw))
    for (p, sc, c) in prop.pop('halos', []):
        q = P._xf_pt(p, pos, ry, s)
        HALOS.append((q, sc * s, c))
        HALO_SW.append((max(pos[1] - q[1], 0.0), sw) if sw is not None else (0.0, 0.0))
    prop.pop('dims', None)
    K.put(prop, pos, ry, s, mapping)


def scr(p, aspect=9 / 16, top_y=3.6):
    """screen position (fractions from the left / top) of a world point for the gameplay camera rig (no world tweak)"""
    pos = np.array([0.0, 2.25 + 0.45, 6.6 + 0.5])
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
    fwd = np.array([0, -math.sin(pitch), -math.cos(pitch)]); up = np.array([0, math.cos(pitch), -math.sin(pitch)])
    depth = float(d @ fwd)
    if depth <= 0.01:
        return (9.0, 9.0)
    return (0.5 + 0.5 * d[0] / depth / (t * aspect), 0.5 - 0.5 * float(d @ up) / depth / t)


REPORT = []


def mark(name, p):
    REPORT.append((name, tuple(float(x) for x in p)))


# ------------------------------------------------------------------ hall: floor, walls, windows
HX = 10.0                  # half width of the hall
WZ = -12.5                 # back wall
FZ = 9.0                   # front edge of the modelled floor (behind the camera)
WH = 10.5                  # wall height
seed(411)
W.add('deck', C.tile_floor(-HX, HX, WZ, FZ, tile=0.62, colors=('#DDB877', '#C27C3C'), rough=0.24))
W.add('deck', P.under_plane(-HX, HX, WZ, FZ, y=-0.012, c='#A8733F'))
WINS = [(-7.8, 2.4, 3.7, 5.7), (-3.9, 2.4, 3.7, 5.7), (0.0, 2.4, 3.7, 5.7), (3.9, 2.4, 3.7, 5.7), (7.8, 2.4, 3.7, 5.7)]
W.add('far', C.window_wall(-HX, HX, WH, WINS, c='#74D2C8'), (0, 0, WZ))
W.add('far', C.wainscot(-HX, HX, 1.55, 0.6), (0, 0, WZ))
for px_ in (-9.75, -5.85, -1.95, 1.95, 5.85, 9.75):     # cream pilasters between the windows + a picture rail under the sills
    W.add('far', rbox(0.5, WH - 1.6, 0.12, 0.04).paint(col('#FFF3DE', 0.7)).move(px_, 1.6, WZ + 0.06))
    W.add('far', rbox(0.66, 0.22, 0.18, 0.04).paint(col(C.PINK, 0.6)).move(px_, 3.18, WZ + 0.09))
W.add('far', rbox(2 * HX, 0.12, 0.1, 0.03).paint(col('#FFF3DE', 0.7)).move(0, 3.22, WZ + 0.05))
for sx in (-1, 1):                       # side walls (only the camera envelope / tablets ever see them) + ceiling
    sw_ = C.window_wall(WZ, FZ, WH, [], c='#6CCBC1')
    sw_ = Mesh.merge([sw_, C.wainscot(WZ, FZ, 1.55, 0.6)])
    W.add('far', sw_.ry(90 * sx).move(-sx * HX, 0, 0))
ceil = C._quad((-HX, WH, WZ), (HX, WH, WZ), (HX, WH, -2.6), (-HX, WH, -2.6), (0, -1, 0), col('#FFF4E2', 0.9))   # stops short of the lane column
W.add('far', ceil)
for (cx, w, sill, spring) in WINS:
    mark('window x=%.1f sill' % cx, (cx, sill, WZ)); mark('window x=%.1f arch top' % cx, (cx, spring + w / 2, WZ))

# ------------------------------------------------------------------ the line at the back: machine -> belt -> tunnel -> lift
seed(421)
BZ = -8.9                  # belt centre line (runs along world X)
BY = 0.9                   # top of the belt
MX = -3.0                  # machine centre
mc = C.candy_machine()
MD = mc['dims']
put(mc, (MX, 0, BZ))
mark('machine top (panel)', (MX, MD['h'], BZ + MD['zf'])); mark('gumball globe top', (MX - MD['w'] * 0.1, MD['dome_top'], BZ))
mark('machine right edge (floor)', (MX + MD['w'] / 2, 0, BZ + MD['zf']))
LX = 3.05                  # lift centre
LH = 4.5
lf = C.candy_lift(LH)
LD = lf['dims']
put(lf, (LX, 0, BZ))
mark('lift top', (LX, LH, BZ + 0.55)); mark('lift intake top', (LX, LD['hb'], BZ + 0.55)); mark('lift left edge (mid)', (LX - 0.5, 2.6, BZ + 0.55))
BX0 = MX + MD['w'] / 2 + 0.2          # belt from the machine's outlet hood ...
BX1 = LX - 0.5                        # ... to the lift's intake
put(C.conveyor(BX1 - BX0, 0.8, BY), (BX0, 0, BZ))
put(C.glaze_tunnel(2.6, 1.75, 1.5, c='#FFE7B8', belt_y=BY), (0.0, 0, BZ))
mark('tunnel top left', (-1.3, 1.75, BZ + 0.75)); mark('tunnel top right', (1.3, 1.75, BZ + 0.75))
# small striped awning over the lift's intake (front) and over the machine's outlet
W.add('props', P.awning(1.3, 0.55, 0.24, 0.0, n_stripes=7, c_a=C.PINK_D, c_b=C.WHITE, valance=0.15), (LX, LD['hb'] + 0.6, BZ + 0.55))

# sweets + cleats riding the belt: modelled at the start of the run (inside the machine), env_convey moves them
RUN0 = MX + MD['w'] / 2 - 0.45        # hidden inside the machine body
RUN1 = LX - 0.15                      # hidden inside the lift's intake housing
RUN = RUN1 - RUN0
BELT_V = 0.34                         # m/s
N_SW = 9
seed(431)
for i in range(N_SW):
    W.add('convey', C.convey(C.sweet(i).scale(1.35).ry(rnd(0, 360)).move(RUN0, BY, BZ + rnd(-0.06, 0.06)), i / N_SW))
N_CL = 22
for i in range(N_CL):
    W.add('convey', C.convey(C.cleat(0.8).move(RUN0, BY, BZ), (i + 0.5) / N_CL))
# lift trays (each carries a sweet): modelled at the bottom of the run (inside the intake housing)
LIFT_RUN = LD['tray_y1'] - LD['tray_y0']
N_TR = 6
for i in range(N_TR):
    W.add('convey_up', C.convey(C.lift_tray(i + 2).move(LX, LD['tray_y0'], BZ + LD['tray_z']), i / N_TR))
mark('belt at the tunnel exit', (1.3, BY, BZ)); mark('belt at the lift', (BX1, BY, BZ))

# gears: a meshing pair on the machine front (above the porthole), one on the lift's top housing
def gear_pair(cx, cy, z, Ra, Na, Rb, Nb, theta_deg, wa, ca, cb):
    th = math.radians(theta_deg)
    dist = (Ra + Rb) * 0.91
    pa = (th * Na / (2 * math.pi) - 0.28) % 1.0
    pb = ((th + math.pi) * Nb / (2 * math.pi) - 0.78) % 1.0
    W.add('spin', C.spin(C.gear(Ra, Na, 0.1, ca, phase=pa).move(cx, cy, z), (cx, cy), wa))
    bx, by = cx + dist * math.cos(th), cy + dist * math.sin(th)
    W.add('spin', C.spin(C.gear(Rb, Nb, 0.1, cb, phase=pb).move(bx, by, z), (bx, by), -wa * Na / Nb))
    return (bx, by)


GZ = BZ + MD['zf'] + 0.08
ga = (MX + MD['gear_a'][0], MD['gear_a'][1])
gb = gear_pair(ga[0], ga[1], GZ, 0.3, 15, 0.2, 10, 148.0, 0.8, C.GOLD, C.PINK_D)
mark('gear A', (ga[0], ga[1], GZ)); mark('gear B', (gb[0], gb[1], GZ))
gl = (LX, LH - 0.48)
W.add('spin', C.spin(C.gear(0.28, 12, 0.1, C.GOLD, hub=C.PINK_D).move(gl[0], gl[1], BZ + 0.55 + 0.07), gl, -0.7))
mark('lift gear', (gl[0], gl[1], BZ + 0.62))

# candy-striped pipes: machine -> up -> into the back wall; lift -> up -> into the back wall
px = MX + MD['pipe'][0]
W.add('props_ns', C.candy_pipe([(px, MD['top'], BZ - 0.2), (px, 6.9, BZ - 0.2), (px, 6.9, WZ + 0.05)], 0.13, C.PINK_D, C.WHITE, 0.34))
W.add('props_ns', C.candy_pipe([(LX, LH, BZ - 0.15), (LX, 7.3, BZ - 0.15), (LX, 7.3, WZ + 0.05)], 0.13, C.MINT_D, C.WHITE, 0.34))
mark('machine pipe (y = 5)', (px, 5.0, BZ - 0.2))

# ------------------------------------------------------------------ giant lollipops (heads spin slowly)
seed(441)


def lollipop(pos, h, R, c_a, c_b, speed, arms=4):
    W.add('props', C.lollipop_stick(h - R * 0.5), pos)
    cy = pos[1] + h - R
    W.add('spin', C.spin(C.lollipop_disc(R, c_a, c_b, arms).move(pos[0], cy, pos[2] + 0.02), (pos[0], cy), speed))
    K.decal(pos[0], pos[2], 0.7, 0.7, 0, 0.5)
    mark('lollipop x=%.1f head' % pos[0], (pos[0], cy, pos[2])); mark('lollipop x=%.1f foot' % pos[0], pos)


lollipop((-2.6, 0, -4.7), 1.78, 0.5, C.PINK_D, C.WHITE, 0.45)
lollipop((-3.75, 0, -5.7), 3.15, 0.68, C.MINT_D, C.WHITE, -0.33, arms=5)
lollipop((-5.6, 0, -7.2), 2.5, 0.55, '#FFC94F', C.WHITE, 0.4)
lollipop((5.5, 0, -7.0), 2.9, 0.62, C.PINK_D, C.WHITE, 0.36, arms=5)

# ------------------------------------------------------------------ right strip, in front of the lift: cart with jars + gift boxes
seed(451)
CT = (4.6, 0, -5.6)
ct = C.cart(1.15, 0.62, 0.72)
put(ct, CT, -12)
ctop = ct['dims']['top']
put(C.big_jar(0.25, 0.6, lid=C.PINK_D), (CT[0] - 0.26, ctop, CT[2] + 0.02), 0)
put(C.big_jar(0.2, 0.48, lid=C.MINT_D, candies=('#FFD34F', '#F9A8C4', '#FFFFFF', '#FF9F4F')), (CT[0] + 0.3, ctop, CT[2] - 0.05), 40)
put(C.gift_box(0.6, 0.48, 0.6, C.BUTTER, C.PINK_D), (2.1, 0, -3.6), 18)
put(C.gift_box(0.4, 0.3, 0.4, C.SKY, C.WHITE), (2.08, 0.48, -3.62), -10)
put(C.big_jar(0.22, 0.52, lid=C.PINK_D), (2.75, 0, -4.1), 0)
mark('right boxes top', (2.5, 0.9, -3.5))
# left: boxes + a jar at the foot of the lollipops
put(C.gift_box(0.56, 0.44, 0.56, C.LILAC, C.WHITE), (-2.05, 0, -3.4), -20)
put(C.gift_box(0.44, 0.34, 0.44, C.PINK, C.WHITE), (-3.3, 0, -4.2), 12)
put(C.big_jar(0.24, 0.56, lid=C.CORAL), (-4.1, 0, -4.6), 0)
# tablets: a second cart and boxes further out
ct2 = C.cart(1.2, 0.62, 0.72, c=C.PINK, trim=C.MINT_D)
put(ct2, (-5.3, 0, -5.4), 20)
put(C.big_jar(0.26, 0.62, lid=C.MINT_D), (-5.5, ct2['dims']['top'], -5.4), 0)
put(C.big_jar(0.2, 0.5, lid=C.GOLD), (-4.98, ct2['dims']['top'], -5.3), 0)
put(C.gift_box(0.7, 0.55, 0.7, C.PINK, C.WHITE), (5.2, 0, -5.0), -25)

# ------------------------------------------------------------------ foreground, beside the cannon lane (all below y = 1.3)
seed(461)
put(C.gift_box(0.52, 0.42, 0.52, C.PINK, C.WHITE), (-1.5, 0, 2.95), 18)
put(C.gift_box(0.36, 0.28, 0.36, C.BUTTER, C.CORAL), (-1.52, 0.42, 2.97), -14)
put(C.big_jar(0.2, 0.46, lid=C.MINT_D), (-2.1, 0, 3.5), 0)
put(C.gift_box(0.46, 0.36, 0.46, C.MINT, C.WHITE), (1.55, 0, 2.9), -12)
put(C.big_jar(0.22, 0.52, lid=C.PINK_D), (2.15, 0, 3.45), 0)
W.add('props', C.lollipop_stick(0.62, 0.03), (1.56, 0.36, 2.9))
W.add('props', C.lollipop_disc(0.2, C.CORAL, C.WHITE, 3, nu=6, nv=2), (1.56, 1.0, 2.92))

# ------------------------------------------------------------------ overhead: pendant lamps (sway) + bunting
seed(471)
for (x, z, ylamp, r, c, ph) in ((-2.75, -6.3, 5.1, 0.44, C.PINK, 0.3), (2.75, -6.3, 5.1, 0.44, C.MINT, 4.6), (0.0, -10.4, 6.1, 0.5, C.BUTTER, 8.2),
                                (-5.8, -8.0, 5.2, 0.46, C.SKY, 2.7), (5.8, -8.0, 5.2, 0.46, C.PINK, 6.4)):
    lp = C.pendant_lamp(WH - ylamp, r, c)
    lp['swing'] = ph
    put(lp, (x, WH, z))
    mark('lamp x=%.1f' % x, (x, ylamp - r * 0.4, z))
for (a, b) in (((-8.6, 6.3, -11.2), (-2.9, 5.9, -11.2)), ((-2.9, 5.9, -11.2), (2.9, 5.9, -11.2)), ((2.9, 5.9, -11.2), (8.6, 6.3, -11.2))):
    put(P.bunting(a, b, sag=0.7, n=9, colors=C.PASTEL, size=(0.46, 0.56), string_r=0.014), mapping={'s': 'props_ns', 'w': 'cloth'})
mark('bunting low point', (0, 5.2, -11.2))

# ------------------------------------------------------------------ clouds behind the windows (real meshes far outside)
seed(481)
for (x, y, z, w, h) in [(-70, 30, -190, 44, 11), (-28, 22, -170, 34, 9), (12, 34, -200, 46, 12), (48, 24, -175, 36, 9), (86, 36, -195, 44, 11),
                        (-50, 50, -210, 40, 10), (30, 54, -215, 40, 10)]:
    W.add('clouds', P.cloud(w, h, h * 1.1, 5), (x, y, z))

# ------------------------------------------------------------------ instances + glow
K.finish_instances()
quad = Mesh([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], np.tile([0, 0, 1], (4, 1)), [[0, 1, 2], [0, 2, 3]], uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
W.add_multimesh('glow', quad, [(p, 0.0, s) for (p, s, c) in HALOS], [c for (p, s, c) in HALOS], material='halo', shadow=False,
                custom=[[float(d), float(ph), 0.0, 0.0] for (d, ph) in HALO_SW])

# ------------------------------------------------------------------ baked vertex AO on the near props
props_m = Mesh.merge(W.buckets['props'])
if os.environ.get('AO', '1') != '0':
    emis = props_m.uv2[:, 1] > 0.05
    keep = props_m.c[emis].copy()
    bake_ao([props_m], occluders=[Mesh.merge(W.buckets['deck'])], cell=0.075, radius=3, strength=0.3, edge=0.06, floor=0.74)
    props_m.c[emis] = keep
W.buckets['props'] = [props_m]
for b in list(W.buckets.keys()):
    if W.buckets[b]:
        W.buckets[b] = [Mesh.merge(W.buckets[b]).fix_winding()]


def lane_report():
    """same triangle test as tests/environment/test_candy_works.gd, so layout mistakes show up before the Godot build"""
    bad = 0
    for b, lst in W.buckets.items():
        if not lst or W.meta[b].get('shadow_only'):
            continue
        m = lst[0]
        t = m.v[m.f]
        lo = t.min(axis=1); hi = t.max(axis=1)
        above = hi[:, 1] > 0.02
        table = above & (hi[:, 0] > -1.6) & (lo[:, 0] < 1.6) & (hi[:, 2] > -2.2) & (lo[:, 2] < 2.2)
        cannon = above & ~table & (hi[:, 0] > -0.85) & (lo[:, 0] < 0.85) & (hi[:, 2] > 2.2) & (lo[:, 2] < 7.5)
        tall = above & ~table & ~cannon & (hi[:, 1] > 1.3) & (hi[:, 2] > 2.2) & (lo[:, 2] < 7.5) & (hi[:, 0] > -4.0) & (lo[:, 0] < 4.0)
        # stricter box of this world: |x| < 2.3, z in [-2.5, 5.5] holds nothing above the floor except low foreground props
        box = above & ~table & ~cannon & (hi[:, 0] > -2.3) & (lo[:, 0] < 2.3) & (hi[:, 2] > -2.5) & (lo[:, 2] < 5.5) & (lo[:, 2] < 2.2)
        for name, mask in (('table lane', table), ('cannon lane', cannon), ('foreground y > 1.3', tall), ('play volume', box)):
            if mask.any():
                c = t[mask].mean(axis=1)
                print('  LANE VIOLATION %s: bucket %s, %d tris, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (
                    name, b, mask.sum(), c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max(), c[:, 2].min(), c[:, 2].max()))
                bad += int(mask.sum())
    for (p, sz, c) in HALOS:
        if abs(p[0]) - sz < 2.3 and -2.5 < p[2] < 5.5:
            bad += 1
            print('  LANE VIOLATION glow sprite at %.2f %.2f %.2f size %.2f' % (p[0], p[1], p[2], sz))
    print('  lane check: %s' % ('OK' if bad == 0 else '%d offending triangles' % bad))


# wrap points must be hidden: the belt run ends inside the lift intake, the lift run starts / ends inside its housings
_cv = W.buckets['convey'][0].v; _cu = W.buckets['convey_up'][0].v
assert _cv[:, 1].max() < LD['hb'] - 0.02 and _cv[:, 1].max() < MD['h'], 'a belt sweet is taller than the hoods it wraps in'
assert _cu[:, 1].max() < LD['hb'] - 0.02 and _cu[:, 1].max() + LIFT_RUN < LH - 0.02 and _cu[:, 1].min() + LIFT_RUN > LD['yt'], 'lift trays wrap in view'
assert _cv[:, 0].max() < MX + MD['w'] / 2 + 0.28 and _cv[:, 0].min() + RUN > LX - 0.5 and _cv[:, 0].max() + RUN < LX + 0.5, 'belt wrap points outside the hoods'
lane_report()
if os.environ.get('SCREEN'):
    print('  %-34s %-22s %-14s %-14s' % ('prop', 'world', 'phone 9:16', 'tablet 3:4'))
    for name, p in REPORT:
        a = scr(p); b = scr(p, 0.75)
        print('  %-34s %6.1f %5.1f %6.1f   %4.0f%% %4.0f%%   %4.0f%% %4.0f%%' % (name, p[0], p[1], p[2], a[0] * 100, a[1] * 100, b[0] * 100, b[1] * 100))

W.extra = dict(
    env=dict(exposure=1.0, white=5.0, sky_contribution=0.35, ambient_energy=0.72, ambient_color='#FFEFDC',
             fog=True, fog_color='#FFEBD6', fog_density=0.1, fog_begin=12.0, fog_end=80.0, fog_curve=1.0,
             saturation=1.22, contrast=1.08, brightness=1.0, glow=False),
    sky=dict(zenith_color='#1668E0', mid_color='#3D9BF5', horizon_color='#BFE6FB', ground_color='#E8D8C4',
             sun_color='#FFF2CC', energy=1.0),
    sun=dict(dir=[float(v) for v in SUN], color='#FFF0D8', energy=2.15, shadow_distance=19.0, split=0.42),
    # indoors: a flat tiled floor all round, no water -> large floor collider, no `water_y` / `deck_rect` metadata
    deck=dict(size=[60.0, 2.0, 60.0], center=[0, 0, 0], friction=0.8, bounce=0.05),
    deck_gloss=dict(shader='deck_gloss', use_grain=True, specular_amount=0.45, sheen_color='#FFF1DC', sheen_amount=0.22, sheen_power=2.6,
                    streak_scale=1.0, streak_amount=0.7),
    swing=dict(shader='env_swing'),
    spin=dict(shader='env_spin'),
    convey=dict(shader='env_convey', travel=[float(RUN), 0.0, 0.0], rate=float(BELT_V / RUN)),
    convey_up=dict(shader='env_convey', travel=[0.0, float(LIFT_RUN), 0.0], rate=float(BELT_V / LIFT_RUN)),
    cloud=dict(sun_dir=[float(-v) for v in SUN], haze_color='#CFE9FA'),
    preview=dict(table_a='#FFF1D8', table_b='#F7A1BE'),
)
W.export(os.path.join(HERE, '_build', 'candy_works'))
