"""Rooftop Fair world layout (levels 81-100, no concept image: designed in the style of the three concept paintings).
python3 tools/environment/gen_rooftop_fair.py
Writes tools/environment/_build/rooftop_fair/{*.bin,manifest.json}; build_world.gd turns that into
scenes/world/rooftop_fair/RooftopFair.tscn (+ RooftopFairPreview.tscn).

A cheerful toy fair on a city roof terrace at golden hour: slate-blue pavers, a low rendered parapet all round, and
beyond it a skyline of warm toy buildings with lit windows, water tanks, chimneys and parasol terraces under a peach
and blue evening sky. On the roof: a little carousel that turns (left), a tin-can game stall with a striped awning
(right), the classic rooftop water tank, a stair hut, chimneys, planters, bunches of balloons, and strings of warm
bulbs that fan out from a tall mast behind the table. A small Ferris wheel turns on a neighbouring roof and loose
balloons drift up between the buildings. No sea anywhere: the arena floor is one flat roof (large collider).

Cameras: contract (0, 2.25, 6.6) -> (0, 1.85, 0), FOV 46; the gameplay rig sits at (0, 2.7, 7.1), looks down ~9 deg,
FOV ~48. On 9:16 the visible half-width at distance d is ~0.25 * d and the table / tower hide |ndc_x| < 0.61, so each
side has a strip ~20 % of the screen wide: the layout stacks things VERTICALLY in those strips:
  left strip  = string lights, Ferris wheel on the next roof, carousel canopy, horses, balloons, floor
  right strip = string lights, skyline, water tank, game stall with awning, balloons, floor
Play lane v2 (CONTRACTS section 8): |x| < 1.6 for z in [-2.2, 2.2], |x| < 0.85 for z in [2.2, 7.5]; props beside the
cannon lane stay below y = 1.3. On top of that this world keeps the whole box |x| < 2.3, z in [-2.5, 5.5] empty above
the floor except for the low foreground props beside the cannon lane (nothing animated comes near it).
`SCREEN=1 python3 gen_rooftop_fair.py` prints where the key props land on a phone / tablet."""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import *
import props as P
import props_candy as C
import props_rooftop as R

HERE = os.path.dirname(os.path.abspath(__file__))
seed(505)
K = P.Kit('rooftop_fair')
W = K.W
W.meta['deck']['material'] = 'deck_gloss'
W.bucket('props_ns', 'vcol', shadow=False)
W.bucket('far', 'vcol', shadow=False)                               # skyline: never a shadow caster
W.bucket('clouds', 'cloud', shadow=False, cull_margin=40.0)
W.bucket('swing', 'swing', shadow=True, cull_margin=0.6)            # string-light wires + balloon bunches (env_swing)
W.bucket('turn', 'turn', shadow=True, cull_margin=0.4)              # the carousel (env_turn: about its own vertical axis)
W.bucket('cloth', 'wind', shadow=False, cull_margin=0.5)             # bunting + pennants
W.bucket('rise', 'rise', shadow=False, cull_margin=40.0)             # loose balloons drifting up between the far roofs (env_convey)
W.bucket('wheel', 'vcol', shadow=False, parent='Scenery/FerrisWheel/Wheel')
W.bucket('wheel_support', 'vcol', shadow=False, parent='Scenery/FerrisWheel')
K.map['s_noshadow'] = 'props_ns'
SUN = np.array([0.46, -0.40, -0.79])      # direction the light travels: low sun behind the camera, a little from the left
SUN = SUN / np.linalg.norm(SUN)
BULB_SW = []                              # per bulb: (drop, phase) for env_sway (0, 0 = rigid)
REPORT = []


def put(prop, pos=(0, 0, 0), ry=0.0, s=1.0, mapping=None):
    """Kit.put + keeps BULB_SW in step with the bulbs, drops non-geometry keys"""
    prop = dict(prop)
    prop.pop('dims', None)
    for _ in prop.get('bulbs', []):
        BULB_SW.append((0.0, 0.0))
    K.put(prop, pos, ry, s, mapping)


def hang_lights(p0, p1, sag, n, tempo, colors=('#FFC04A',), scale=0.135):
    """string of lights that sways square to its own line; the bulbs and their glow sprites ride along"""
    sl = P.string_lights(p0, p1, sag=sag, n=n, bulb_scale=scale, colors=colors)
    ph = P.sway_dir_across(p0, p1) + tempo
    wire, drop = P.hang_string(sl.pop('s_noshadow'), p0, p1, sag, ph)
    W.add('swing', wire)
    for (p, sc, c) in sl['bulbs']:
        BULB_SW.append((float(drop(p)[0]), ph))
    K.put(sl)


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


def mark(name, p):
    REPORT.append((name, tuple(float(x) for x in p)))


# ------------------------------------------------------------------ roof: pavers + parapet
RX = 9.6                   # half width of the roof
BZ = -11.2                 # back edge
FZ = 9.0                   # front edge of the modelled floor (behind the camera)
seed(511)
W.add('deck', R.paver_floor(-RX, RX, BZ, FZ, colors=('#4E86A4', '#447895', '#5A93AF', '#4A7F9C')))
W.add('deck', P.under_plane(-RX, RX, BZ, FZ, y=-0.012, c='#2F556C'))
# painted fairground ring round the table and a cream border stripe along the lane edge (flat paint: part of the floor)
for (r0, r1, cc) in ((2.45, 2.62, '#FFE3A8'), (2.72, 2.8, '#F39832')):
    ring = lathe([(r0, 0.004), (r1, 0.004)], 64, c=col(cc, 0.5))
    ring.n[:] = [0, 1, 0]
    W.add('deck', ring.fix_winding())
PH = 0.92
W.add('props', R.parapet(2 * RX + 0.4, PH), (0, 0, BZ))
for sx in (-1, 1):
    W.add('props_ns', R.parapet(FZ - BZ, PH).ry(90), (sx * RX, 0, (BZ + FZ) / 2))
K.decal(0, BZ + 0.45, 2 * RX, 0.9, 0, 0.5)
mark('parapet top (centre)', (0, PH, BZ)); mark('parapet foot', (0, 0, BZ + 0.2))

# ------------------------------------------------------------------ carousel (left): turns about its own axis
seed(521)
CP = (-3.0, 0.0, -7.3)
CAR_SPEED = 0.34           # rad/s: one turn in ~18 s
car = R.carousel(R=1.32, H=2.3)
CD = car['dims']
W.add('props', car['s'], CP)
K.decal(CP[0], CP[2], CD['rim'] * 2.9, CD['rim'] * 2.9, 0, 0.7)
tn = car['turn']
for (p, sc, c) in car['bulbs']:
    tn = tn + sphere(sc, 8, 5, c=col(c, 0.25)).emit(1.5).move(*p)
W.add('turn', R.turn(tn.placed(CP), (CP[0], CP[2])))
for (h, ph) in car['horses']:
    W.add('turn', R.turn(h.placed(CP), (CP[0], CP[2]), ph))
mark('carousel star', (CP[0], CD['top'], CP[2])); mark('carousel rim right', (CP[0] + CD['rim'], CD['canopy'], CP[2]))
mark('carousel rim left', (CP[0] - CD['rim'], CD['canopy'], CP[2])); mark('carousel deck front', (CP[0], 0.27, CP[2] + CD['rim']))

# ------------------------------------------------------------------ game stall (right)
seed(531)
ST = (2.85, 0.0, -6.0); SY = -24.0
gs = R.game_stall()
put(gs, ST, SY)


def on_stall(local):
    return tuple(P._xf_pt(local, ST, SY, 1.0))


mark('stall star', on_stall((0, 2.8, 0.85))); mark('stall awning left tip', on_stall((-1.43, 2.0, 1.8))); mark('stall counter left', on_stall((-1.3, 0.95, 0.75)))
# a second stall for tablets, far left
put(R.game_stall(W=2.3, c_a=R.GOLD, c_b=R.WHITE, body=R.TEAL), (-6.9, 0, -8.6), 30)

# ------------------------------------------------------------------ roof furniture: water tank, stair hut, chimneys, planters, trees
seed(541)
TK = (3.25, 0.0, -9.9)
wt = R.water_tank(legs=2.2, r=0.8, h=1.45)
put(wt, TK, 15)
mark('water tank top', (TK[0], wt['dims']['top'], TK[2])); mark('water tank barrel', (TK[0], 3.0, TK[2]))
put(R.stair_hut(), (1.0, 0, -9.85), 0)
mark('stair hut roof', (1.0, 2.8, -9.0))
put(R.chimney(2.0, 0.66, 0.52, 2), (-0.95, 0, -10.35), 0)
put(R.chimney(1.45, 0.5, 0.46, 1), (-1.65, 0, -10.4), 0)
put(R.chimney(1.9, 0.6, 0.5, 2), (6.6, 0, -10.3), 0)
mark('chimney pots', (-0.95, 2.4, -10.35))
put(P.flower_planter(1.1, 0.5, 0.5, 'hydrangea', colors=('#FF8A5C', '#FFB36B', '#FF6F61', '#FFD27A'), c=R.BLUE_D), (-5.3, 0, -10.45), 0)
put(P.flower_planter(1.1, 0.5, 0.5, 'hydrangea', colors=('#FFE08A', '#FFF1B8', '#FFC94F', '#FFFFFF'), c=R.ORANGE_D), (5.0, 0, -10.45), 0)
put(P.flower_planter(0.9, 0.46, 0.46, 'star', c=R.BLUE_D), (8.6, 0, -6.0), 90)
put(P.round_tree(2.3, 0.85), (-8.6, 0, -9.9), 0)
put(P.round_tree(2.0, 0.75), (8.5, 0, -9.6), 40)
W.add('props', cyl(0.34, 0.4, 12, 0.03, c=col(R.ORANGE_D, 0.55)), (-8.6, 0, -9.9))
W.add('props', cyl(0.32, 0.38, 12, 0.03, c=col(R.BLUE_D, 0.55)), (8.5, 0, -9.6))

# ------------------------------------------------------------------ mid props + balloons (tied bunches lean to and fro)
seed(551)


def balloons(anchor, n, h, phase, r=0.19, spread=0.36, weight=None):
    anchor = tuple(float(v) for v in anchor)
    if weight:
        put(R.weight_drum(c_a=weight), (anchor[0], 0, anchor[2]))
    b = R.balloon_bunch(n, h, spread, r).placed(anchor, rnd(0, 360))
    W.add('swing', R.tether(b, anchor[1], phase))
    mark('balloons x=%.1f top' % anchor[0], (anchor[0], anchor[1] + h + 0.4, anchor[2]))


balloons((-2.5, 0.34, -4.9), 5, 1.75, 0.3, weight=R.RED)
balloons(on_stall((-1.75, 0.34, 1.0)) , 4, 1.6, 4.55, r=0.17, spread=0.3, weight=R.GOLD)
balloons((-5.6, PH + 0.3, BZ), 5, 1.7, 2.7)
balloons((7.2, PH + 0.3, BZ), 4, 1.6, 6.4)
balloons((-8.9, 0.34, -5.2), 5, 1.8, 9.15, weight=R.BLUE)
put(R.ball_crate(), (2.2, 0, -3.5), 14)
put(C.gift_box(0.44, 0.34, 0.44, R.GOLD, R.RED), (2.78, 0, -3.95), -10)
put(R.weight_drum(0.3, 0.42, R.BLUE, R.WHITE), (-3.3, 0, -3.9))
put(C.gift_box(0.36, 0.28, 0.36, R.TEAL, R.WHITE), (-3.3, 0.42, -3.9), 20)
put(P.crate(0.5, 0.42, 0.5), (-4.4, 0, -4.3), 15)
put(P.flower_pot(0.2, 0.3, 'hydrangea', colors=('#FF8A5C', '#FFB36B', '#FF6F61', '#FFD27A')), (-4.4, 0.42, -4.3), 0)

# ------------------------------------------------------------------ foreground, beside the cannon lane (all below y = 1.3)
seed(561)
put(R.ball_crate(), (-1.5, 0, 2.95), 18)
put(R.weight_drum(0.26, 0.36, R.GOLD, R.WHITE), (-2.1, 0, 3.5))
put(R.weight_drum(0.3, 0.44, R.RED, R.WHITE), (1.55, 0, 2.9))
W.add('props', R.star(0.17, depth=0.06).rx(-78).move(1.55, 0.475, 2.9))
put(P.flower_pot(0.22, 0.34, 'hydrangea', colors=('#FFE08A', '#FFF1B8', '#FFC94F', '#FFFFFF'), pot=R.BLUE_D), (2.15, 0, 3.45), 0)

# ------------------------------------------------------------------ overhead: mast, strings of bulbs, bunting
seed(571)
MAST = (0.0, 6.7, -8.8)
put(R.flag_pole(MAST[1], flag=R.RED), (MAST[0], 0, MAST[2]), mapping={'w': 'cloth'})
POLES = [(-3.6, 5.0, -5.4), (3.6, 5.0, -5.4), (-7.9, 4.5, -10.2), (7.9, 4.5, -10.2)]
for i, pp in enumerate(POLES):
    put(R.flag_pole(pp[1], flag=(R.BLUE, R.GOLD, R.ORANGE, R.TEAL)[i]), (pp[0], 0, pp[2]), mapping={'w': 'cloth'})
top = (MAST[0], MAST[1] - 0.12, MAST[2])
hang_lights(top, (POLES[0][0], POLES[0][1] - 0.1, POLES[0][2]), 0.75, 10, 0.2)
hang_lights(top, (POLES[1][0], POLES[1][1] - 0.1, POLES[1][2]), 0.75, 10, 0.55)
hang_lights(top, (POLES[2][0], POLES[2][1] - 0.1, POLES[2][2]), 0.9, 11, 0.8)
hang_lights(top, (POLES[3][0], POLES[3][1] - 0.1, POLES[3][2]), 0.9, 11, 0.35)
mark('mast top', MAST); mark('light pole L top', POLES[0]); mark('light pole R top', POLES[1])
mark('string L midpoint', ((top[0] + POLES[0][0]) / 2, (top[1] + POLES[0][1]) / 2 - 0.75, (top[2] + POLES[0][2]) / 2))
for (a, b) in (((MAST[0], 4.9, MAST[2]), (-9.3, 2.3, BZ)), ((MAST[0], 4.9, MAST[2]), (9.3, 2.3, BZ))):
    put(P.bunting(a, b, sag=0.6, n=12, colors=R.FAIR, size=(0.44, 0.54), string_r=0.014), mapping={'s': 'props_ns', 'w': 'cloth'})

# ------------------------------------------------------------------ skyline: three rows of toy buildings beyond the parapet
seed(581)
WALLS = ['#FBE6C2', '#EC9173', '#F7D79A', '#9CC7DA', '#FFF1DC', '#F2A683', '#84B7CC', '#FBD9B0', '#E08C6C', '#BFE0E8']
ROOFS = [R.ORANGE_D, '#C8553C', R.BLUE_D, '#B0563C', R.TEAL, '#2F6FA8']
TOPS = ['flat', 'gable', 'flat', 'step', 'hip', 'flat']
k = 0


def block(x, z, w, h, d, ry=0.0, rows=4, cols=3, top=None, extras=True, lit=0.6, win_h=0.95):
    global k
    tp = top or TOPS[k % len(TOPS)]
    rc = ROOFS[(k * 5 + 1) % len(ROOFS)]
    if tp in ('gable', 'hip') and rc in (R.TEAL, R.BLUE_D, '#2F6FA8'):
        rc = '#C8553C'                 # big pitched roofs stay tile-coloured; the blues are for flat roofs and trims
    b = R.toy_building(w, h, d, WALLS[k % len(WALLS)], rc, rows, cols, min(0.85, lit + 0.15), top=tp, sides=abs(x) > 3, win_h=win_h)
    if extras and tp == 'flat':
        e = k % 4
        if e == 0:
            b = b + R.mini_tank(0.75, 1.3, 1.1).move(-w * 0.22, h + 0.3, 0.2)
        elif e == 1:
            b = b + R.mini_chimney(1.5).move(w * 0.25, h + 0.3, 0) + R.mini_chimney(1.1, 0.5).move(-w * 0.2, h + 0.3, -0.5)
        elif e == 2:
            b = b + R.umbrella(1.0, 2.0, R.ORANGE, R.WHITE).move(-w * 0.2, h + 0.3, d * 0.2) + R.umbrella(0.9, 1.9, R.BLUE, R.WHITE).move(w * 0.22, h + 0.3, d * 0.15)
        else:
            b = b + R.umbrella(1.0, 2.0, R.RED, R.WHITE).move(w * 0.1, h + 0.3, d * 0.2) + R.mini_chimney(1.2, 0.5).move(-w * 0.3, h + 0.3, -d * 0.2)
    W.add('far', b.placed((x, 0, z), ry))
    k += 1


# The fair's roof is one of the higher ones: the near roofs only peek over the parapet (tanks, chimneys, parasols),
# the rows behind step up, a few far towers stand above the horizon. Plenty of sky stays free.
# row A: just across the street
for (x, z, w, h, d) in [(-19.5, -17.5, 5.6, 1.9, 5.0), (-13.2, -16.6, 5.2, 0.7, 5.0), (-7.2, -17.8, 5.4, 1.5, 5.0), (-1.4, -16.4, 5.0, 0.9, 4.6),
                        (4.2, -17.6, 5.2, 2.1, 5.0), (10.0, -16.5, 5.2, 1.0, 4.8), (15.8, -17.6, 5.0, 1.7, 5.0), (21.5, -16.8, 5.4, 2.2, 5.0)]:
    block(x, z, w, h, d, rnd(-4, 4), rows=2, cols=3, top=('flat' if k % 3 else 'gable'), win_h=0.7)
# row B: further, a storey or two higher
for (x, z, w, h, d) in [(-27, -29, 7.0, 3.6, 6), (-18.5, -31, 6.5, 4.8, 6), (-10.5, -29, 6.0, 2.6, 6), (-3.4, -32, 6.4, 4.4, 6), (3.6, -29.5, 6.0, 3.0, 6),
                        (10.8, -31.5, 6.6, 5.4, 6), (18.6, -29, 6.4, 3.4, 6), (26.5, -31, 7.0, 4.6, 6)]:
    block(x, z, w, h, d, rnd(-5, 5), rows=3, cols=3, extras=True)
# row C: the tall hazy ones
for (x, z, w, h, d) in [(-44, -52, 9, 6.0, 8), (-33, -58, 9, 9.5, 8), (-22, -50, 8, 5.5, 8), (-12, -60, 8, 11.0, 8), (-2, -52, 8, 7.0, 8), (8, -58, 9, 9.0, 8),
                        (18, -50, 8, 6.0, 8), (28, -60, 8, 12.0, 8), (39, -52, 9, 8.0, 8), (50, -58, 9, 6.5, 8)]:
    block(x, z, w, h, d, rnd(-6, 6), rows=5, cols=4, extras=False, top=('step' if k % 3 == 0 else None), lit=0.5)
W.add('far', C._quad((-260, -16, BZ - 2), (260, -16, BZ - 2), (260, -16, -330), (-260, -16, -330), (0, 1, 0), col('#D99A72', 0.95)))
W.add('far', P.hills_ring(R=320.0, a0=195, a1=345, h=26.0, c_top='#E7A98A', c_bot='#F4C39C', y0=-16.0))
mark('row A roof (x=4)', (4.2, 3.3, -15.1)); mark('row B roof (x=11)', (10.8, 9.4, -28.5)); mark('row C roof (x=-12)', (-12, 20, -56))

# ------------------------------------------------------------------ small Ferris wheel on a neighbouring roof (turns: ferris_wheel.gd)
WR = 3.4
NG = 8
wheel, support, gond = P.ferris_wheel(WR, NG, c_rim=R.TEAL, c_spoke='#FFF6E4', c_hub=R.RED)
W.add('wheel', wheel)
W.add('wheel_support', support)
GC = [R.RED, R.GOLD, R.BLUE, '#FFF4E2', R.RED, R.GOLD, R.BLUE, R.TEAL]
W.add_multimesh('gondolas', gond, [((WR * math.cos(i * math.tau / NG), WR * math.sin(i * math.tau / NG), 0.0), 0.0, 1.0) for i in range(NG)],
                GC, material='vcol', shadow=False, parent='Scenery/FerrisWheel',
                custom_aabb=[-WR - 1, -WR - 2, -1.2, 2 * WR + 2, 2 * WR + 3, 2.4])
WHEEL_ROOF = 2.6
WHEEL_POS = [-8.3, WHEEL_ROOF + WR + 2.0, -40.0]
W.add('far', R.toy_building(9.5, WHEEL_ROOF, 6.0, '#FBE6C2', R.BLUE_D, 2, 4, 0.7).placed((WHEEL_POS[0], 0, WHEEL_POS[2]), 10))
mark('ferris hub', WHEEL_POS); mark('ferris top', (WHEEL_POS[0], WHEEL_POS[1] + WR, WHEEL_POS[2])); mark('ferris bottom', (WHEEL_POS[0], WHEEL_POS[1] - WR, WHEEL_POS[2]))

# ------------------------------------------------------------------ loose balloons drifting up between the far roofs (wrap out of sight)
seed(591)
RISE_Y0 = -9.0             # hidden below the roofs of row A
RISE = 36.0                # ... to far above any camera's view
RISE_V = 0.42              # m/s
for i, (x, z) in enumerate([(-10.5, -22.5), (7.5, -24.5), (-4.6, -24.0), (14.0, -23.0), (1.5, -25.5), (-16.0, -25.0), (10.5, -40.0), (-13.0, -42.0)]):
    b = R.balloon(0.42, R.BALLOONS[i % 5]) + tube(np.array([[0, 0, 0], [0.05, -0.45, 0.0], [-0.03, -0.9, 0.0]]), 0.012, 3, c=col('#FFF4E2', 0.7), caps=False)
    W.add('rise', C.convey(b.move(x, RISE_Y0, z), (i * 0.37 + 0.11) % 1.0))

# ------------------------------------------------------------------ clouds (real meshes, far away; lit pink-gold by the low sun)
seed(601)
for (x, y, z, w, h) in [(-95, 34, -250, 64, 13), (-20, 26, -270, 50, 10), (70, 40, -260, 70, 15), (150, 30, -250, 50, 11), (-160, 52, -280, 76, 15),
                        (20, 74, -300, 64, 13), (105, 88, -290, 56, 12), (-60, 100, -280, 70, 14)]:
    W.add('clouds', P.cloud(w, h, h * 1.1, 6), (x, y, z))

# ------------------------------------------------------------------ instances
K.finish_instances(bulb_sway=BULB_SW)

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
    """same triangle test as tests/environment/test_rooftop_fair.gd, so layout mistakes show up before the Godot build"""
    bad = 0
    for b, lst in W.buckets.items():
        if not lst or W.meta[b].get('shadow_only') or W.meta[b].get('parent', '').startswith('Scenery/FerrisWheel'):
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
    for (p, sz, c) in K.bulbs:
        if abs(p[0]) - 0.5 < 2.3 and -2.5 < p[2] < 5.5:
            bad += 1
            print('  LANE VIOLATION bulb at %.2f %.2f %.2f' % (p[0], p[1], p[2]))
    print('  lane check: %s' % ('OK' if bad == 0 else '%d offending triangles' % bad))


# the loose balloons wrap where no camera sees them: start below the near roofs, end far above the frame
_rv = W.buckets['rise'][0].v
assert _rv[:, 1].max() < -6.0 and _rv[:, 1].min() + RISE > 24.0, 'rising balloons wrap in view'
lane_report()
if os.environ.get('SCREEN'):
    print('  %-34s %-22s %-14s %-14s' % ('prop', 'world', 'phone 9:16', 'tablet 3:4'))
    for name, p in REPORT:
        a = scr(p); b = scr(p, 0.75)
        print('  %-34s %6.1f %5.1f %6.1f   %4.0f%% %4.0f%%   %4.0f%% %4.0f%%' % (name, p[0], p[1], p[2], a[0] * 100, a[1] * 100, b[0] * 100, b[1] * 100))
for b in W.buckets:
    if W.buckets[b]:
        print('  %-14s %6d tris' % (b, len(W.buckets[b][0].f)))

W.extra = dict(
    env=dict(exposure=1.0, white=5.0, sky_contribution=0.35, ambient_energy=0.8, ambient_color='#DDE2F4',
             fog=True, fog_color='#FFDCC0', fog_density=0.34, fog_begin=16.0, fog_end=130.0, fog_curve=1.0,
             saturation=1.2, contrast=1.07, brightness=1.0, glow=False),
    sky=dict(zenith_color='#2F6FD0', mid_color='#DDBFC0', horizon_color='#FFC37A', ground_color='#E9A77E',
             sun_color='#FFE2B0', energy=1.0),
    sun=dict(dir=[float(v) for v in SUN], color='#FFD7A4', energy=2.1, shadow_distance=19.0, split=0.42),
    # a roof terrace, no water: flat floor all round -> large floor collider, no `water_y` / `deck_rect` metadata
    deck=dict(size=[60.0, 2.0, 60.0], center=[0, 0, 0], friction=0.8, bounce=0.05),
    deck_gloss=dict(shader='deck_gloss', use_grain=True, specular_amount=0.4, sheen_color='#FFD9A0', sheen_amount=0.22, sheen_power=2.6,
                    streak_scale=1.0, streak_amount=0.7),
    swing=dict(shader='env_swing'),
    turn=dict(shader='env_turn', speed=CAR_SPEED, bob_height=0.07, bob_speed=1.5),
    rise=dict(shader='env_convey', travel=[0.0, RISE, 0.0], rate=float(RISE_V / RISE), specular_amount=0.6),
    cloud=dict(sun_dir=[float(-v) for v in SUN], lit_color='#FFDFA8', shade_color='#F08C7C', haze_color='#FFCB96'),
    nodes=[dict(path='Scenery/FerrisWheel', pos=WHEEL_POS, rot=[0, 12, 0], script='res://scripts/world/ferris_wheel.gd',
                props=dict(speed_deg=6.0, ring_radius=WR, gondola_count=NG)),
           dict(path='Scenery/FerrisWheel/Wheel')],
    preview=dict(table_a='#FFF1D8', table_b='#F39832'),
)
W.export(os.path.join(HERE, '_build', 'rooftop_fair'))
