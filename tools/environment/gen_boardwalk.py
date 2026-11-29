"""Boardwalk world layout (concept 01).  python3 tools/environment/gen_boardwalk.py
Writes tools/environment/_build/boardwalk/{*.bin,manifest.json}; build_world.gd turns that into Boardwalk.tscn.
Camera contract: (0, 2.25, 6.6) -> (0, 1.85, 0), FOV 46.  Visible half-width at depth d is 0.239*d on 9:16.
Play lane v2 (CONTRACTS section 8): |x| < 1.6 for z in [-2.2, 2.2], |x| < 0.85 for z in [2.2, 7.5]; props beside the
cannon lane stay below y = 1.3."""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import *
import props as P
import props_harbor as H

HERE = os.path.dirname(os.path.abspath(__file__))
SEA_Y = -1.1
seed(11)
K = P.Kit('boardwalk')
W = K.W
W.bucket('props_ns', 'vcol', shadow=False)
W.bucket('far', 'vcol', shadow=False)
W.bucket('ocean', 'ocean', shadow=False)
W.bucket('clouds', 'cloud', shadow=False, cull_margin=40.0)
W.bucket('wheel', 'vcol', shadow=False, parent='Scenery/FerrisWheel/Wheel')
W.bucket('wheel_support', 'vcol', shadow=False, parent='Scenery/FerrisWheel')
K.map['s_noshadow'] = 'props_ns'
W.bucket('swing', 'swing', shadow=False, cull_margin=0.3)      # string-light wires (vertex-shader sway, bulbs + glow follow)
W.bucket('floaters', 'float', shadow=False, cull_margin=6.0)   # sailboat: bob / roll / drift in the vertex shader
W.bucket('gull_a', 'flap', shadow=False, parent='Scenery/GullA', cull_margin=0.6)
W.bucket('gull_b', 'flap', shadow=False, parent='Scenery/GullB', cull_margin=0.6)
BULB_SW = []        # per bulb: (drop, phase) for env_sway


def hang_lights(p0, p1, sag, n, tempo):
    """string of lights that sways square to its own line; the bulbs and their glow sprites ride along"""
    sl = P.string_lights(p0, p1, sag=sag, n=n, bulb_scale=0.14, colors=('#FFC04A',))
    ph = P.sway_dir_across(p0, p1) + tempo
    wire, drop = P.hang_string(sl.pop('s_noshadow'), p0, p1, sag, ph)
    W.add('swing', wire)
    for (p, sc, c) in sl['bulbs']:
        BULB_SW.append((float(drop(p)[0]), ph))
    K.put(sl)

# ------------------------------------------------------------------ deck
DX0, DX1, DZ0, DZ1 = -9.0, 2.75, -7.1, 8.6
DECK_COLS = ['#B9723A', '#C47D40', '#AE6832', '#CB8748', '#B56E36', '#BF783E']
W.add('deck', P.plank_deck(DX0, DX1, DZ0, DZ1, plank_w=0.3, seg_len=1.2, colors=DECK_COLS))
W.add('deck', P.under_plane(DX0, DX1, DZ0, DZ1))
# edge fascia boards (visible when the camera shifts)
W.add('deck', rbox(0.1, 0.5, DZ1 - DZ0, 0.02).paint(col(P.WOOD_DARK, 0.7)).move(DX1 + 0.03, -0.5, (DZ0 + DZ1) / 2))
W.add('deck', rbox(DX1 - DX0, 0.5, 0.1, 0.02).paint(col(P.WOOD_DARK, 0.7)).move((DX0 + DX1) / 2, -0.5, DZ0 - 0.03))

# ------------------------------------------------------------------ railings + life ring
RX, RZ = 2.6, -6.95
K.put(P.railing((DX0 + 0.2, 0, RZ), (RX, 0, RZ), h=0.94, spacing=1.45))
K.put(P.railing((RX, 0, RZ), (RX, 0, DZ1 - 0.2), h=0.94, spacing=1.5, end_posts=(False, True)))
W.add('props', P.life_ring(), (1.95, 0.52, RZ + 0.13))
W.add('props', P.rope_wrap(), (RX, 0, RZ))
W.add('props', P.rope_coil(), (2.2, 0, -6.2))

# ------------------------------------------------------------------ ice-cream stall (left)
ST = (-2.45, 0, -4.3); SY = 24.0
K.put(P.stall(c_base='#F27FA8', c_panel='#F9A9C4'), ST, SY)
def on_stall(local):
    return tuple(P._xf_pt(local, ST, SY, 1.0))
W.add('props', P.soft_serve(1.75, c_a='#FF7FB0', c_b='#FFF3E6'), on_stall((0.42, 2.66, 0.05)), SY)
K.put(P.candy_jar(), on_stall((0.42, 1.05, 0.62)), SY)
K.put(P.candy_jar(candies=('#F45F7A', '#7FD67A', '#FFD34F')), on_stall((0.74, 1.05, 0.6)), SY + 30)
K.put(P.chalkboard(), on_stall((-0.12, 1.05, 0.58)), SY)
bt = P.bunting(on_stall((-1.25, 0.92, 0.84)), on_stall((1.25, 0.92, 0.84)), sag=0.16, n=8, size=(0.24, 0.3))
K.put(bt)
seed(21)
K.put(P.flower_planter(1.0, 0.5, 0.5, 'hydrangea'), (-2.0, 0, -2.9), 10)
K.put(P.crate(0.5, 0.42, 0.5), (-2.95, 0, -2.75), 20)
K.put(P.flower_pot(0.2, 0.3, 'hydrangea'), (-2.95, 0.42, -2.75), 0)

# ------------------------------------------------------------------ right side props (crates + flowers, all below y = 1.3)
seed(22)
K.put(P.crate(0.62, 0.5, 0.62), (2.1, 0, -2.8), -14)
K.put(P.crate(0.42, 0.3, 0.42), (2.05, 0.5, -2.82), 22)
K.put(P.fruit_crate(kinds=('orange', 'lemon')), (2.15, 0, -3.7), 8)
K.put(P.flower_planter(0.9, 0.5, 0.5, 'star'), (2.05, 0, -4.75), -6)
K.put(P.barrel(), (2.15, 0, -5.75), 0)
# foreground corners beside the cannon lane
K.put(P.flower_pot(0.22, 0.34, 'star'), (1.42, 0, 2.8), 0)
K.put(P.crate(0.5, 0.4, 0.5), (1.75, 0, 3.4), 12)
K.put(P.crate(0.5, 0.4, 0.5), (-1.5, 0, 2.8), 18)
K.put(P.flower_pot(0.2, 0.3, 'hydrangea'), (-1.52, 0.4, 2.82), 0)

seed(31)
# ------------------------------------------------------------------ palms + string lights (top-left)
K.put(P.palm(h=6.2, lean=0.9, fronds=12, frond_len=2.3), (-3.6, 0, -6.2), 20)
K.put(P.palm(h=5.2, lean=0.6, fronds=11, frond_len=2.0), (-6.2, 0, -3.8), 200)
K.put(P.broad_leaf_plant(), (-3.9, 0, -3.4), 40)
# shadow-only crown that dapples the foreground deck on the right (the concept's leaf shadows)
W.bucket('shadow_leaves', 'wind', shadow=True, shadow_only=True, cull_margin=2.0)
cr = P.palm(h=4.6, lean=0.2, fronds=9, frond_len=1.7, crown_only=True)
W.add('shadow_leaves', cr['w'], (-2.1, 0.0, 4.5), 0)
# pole + lights from top-left towards the stall roof and off to the right
POLE = (-4.4, 0, -2.2)
W.add('props', cyl(0.05, 5.4, 8, 0.01, c=col('#F4EFE4', 0.5)), POLE)
hang_lights((POLE[0], 5.3, POLE[2]), (RX, 4.25, RZ), 1.0, 11, 0.2)
hang_lights((POLE[0], 5.3, POLE[2]), (-7.5, 4.9, -5.5), 0.6, 6, 0.6)
W.add('props', cyl(0.045, 3.2, 8, 0.01, c=col('#F4EFE4', 0.5)), (RX, 1.1, RZ))
W.add('props', sphere(0.08, 10, 6, c=col(P.GOLD, 0.35)), (RX, 4.33, RZ))

seed(41)
# ------------------------------------------------------------------ far: island + ferris wheel + sailboat + hills
ISL = (10.6, SEA_Y, -44.0)
W.add('far', P.island(7.5, 2.8, grass=('#2F7D3A', '#4FA24A')), ISL)
WR = 5.0
wheel, support, gond = P.ferris_wheel(WR, 10)
W.add('wheel', wheel)
W.add('wheel_support', support)
GC = ['#F2C230', '#E5463E', '#3F8FE0', '#F2C230', '#E5463E', '#3F8FE0', '#F58FB3', '#F2C230', '#E5463E', '#3F8FE0']
W.add_multimesh('gondolas', gond, [((WR * math.cos(i * math.tau / 10), WR * math.sin(i * math.tau / 10), 0.0), 0.0, 1.0) for i in range(10)],
                GC, material='vcol', shadow=False, parent='Scenery/FerrisWheel',
                custom_aabb=[-WR - 1, -WR - 2, -1.2, 2 * WR + 2, 2 * WR + 3, 2.4])
WHEEL_POS = [9.5, SEA_Y + 2.6 + WR + 1.9, -44.0]
W.add('floaters', P.afloat(P.sailboat(3.4).placed((4.3, SEA_Y, -27.0), -60), 0.3, 2.2, -60, bob=0.1))
# two gulls circling over the water on the right (flap bursts: env_flap)
W.add('gull_a', P.flap(H.seagull(1.7), 1.7, 0.15))
W.add('gull_b', P.flap(H.seagull(1.4), 1.4, 0.6))
W.add('far', P.hills_ring(R=310.0, a0=200, a1=340, h=20.0, y0=SEA_Y - 1))

# ------------------------------------------------------------------ ocean
c1 = [0, 2, 4, 6, 8, 10, 12, 15, 18, 22, 26, 31, 37, 45, 55, 70, 90, 120, 160, 220, 300, 420, 600, 850]
xs = np.array([-v for v in c1[:0:-1]] + c1, dtype=np.float64)
zs = np.array([-v for v in c1[:0:-1]] + c1[:12], dtype=np.float64)
Pg = np.zeros((len(xs), len(zs), 3))
Pg[:, :, 0] = xs[:, None]; Pg[:, :, 2] = zs[None, :]; Pg[:, :, 1] = SEA_Y
W.add('ocean', surface(Pg, hint=(0, 1, 0)))

seed(51)
# ------------------------------------------------------------------ clouds (real meshes, far away)
for (x, y, z, w, h) in [(-70, 34, -240, 60, 15), (60, 58, -260, 70, 17), (130, 26, -250, 50, 12), (-150, 62, -280, 80, 18),
                        (10, 96, -300, 60, 14), (95, 110, -280, 55, 13), (-40, 150, -260, 70, 16), (40, 20, -290, 36, 8)]:
    W.add('clouds', P.cloud(w, h, h * 1.1, 7), (x, y, z))

K.finish_instances(bulb_sway=BULB_SW)
# baked vertex AO on the near props (contact darkening, worn edges); AO=0 skips it for quick layout iterations
if os.environ.get('AO', '1') != '0':
    props_m = Mesh.merge(W.buckets['props'])
    bake_ao([props_m], occluders=[Mesh.merge(W.buckets['deck']), Mesh.merge(W.buckets['foliage'])],
            cell=0.06, radius=3, strength=0.28, edge=0.06, floor=0.74)
    W.buckets['props'] = [props_m]
for b in list(W.buckets.keys()):
    if W.buckets[b]:
        m = Mesh.merge(W.buckets[b]).fix_winding()
        W.buckets[b] = [m]

W.extra = dict(
    env=dict(exposure=1.0, white=5.0, sky_contribution=0.4, ambient_energy=1.0, ambient_color='#F6E7DA',
             fog=True, fog_color='#BFE3FA', fog_density=0.75, fog_begin=30.0, fog_end=520.0, fog_curve=1.0,
             saturation=1.2, contrast=1.05, brightness=1.0, glow=False),
    sky=dict(zenith_color='#1668E0', mid_color='#3D9BF5', horizon_color='#BFE6FB', ground_color='#5AA6D8',
             sun_color='#FFF2CC', energy=1.0),
    sun=dict(dir=[0.55, -0.70, -0.42], color='#FFF1D6', energy=1.85, shadow_distance=17.0, split=0.42),
    # collider = the visible deck rectangle only; beyond it is open sea (gameplay reads the root metadata
    # `water_y` / `deck_rect` and makes things splash, float or sink there)
    deck=dict(size=[DX1 - DX0, 2.0, DZ1 - DZ0], center=[(DX0 + DX1) / 2, 0, (DZ0 + DZ1) / 2], friction=0.8, bounce=0.05,
              water_y=SEA_Y),
    ocean=dict(near_color='#18B2E2', mid_color='#0F7FDC', far_color='#0B62CC', horizon_color='#9FD6F5'),
    cloud=dict(sun_dir=[-0.55, 0.70, 0.42]),
    swing=dict(shader='env_swing'), flap=dict(shader='env_flap'), float=dict(shader='env_float', water_y=SEA_Y),
    nodes=[dict(path='Scenery/FerrisWheel', pos=WHEEL_POS, rot=[0, 28, 0], script='res://scripts/world/ferris_wheel.gd',
                props=dict(speed_deg=5.0, ring_radius=WR, gondola_count=10)),
           dict(path='Scenery/FerrisWheel/Wheel'),
           dict(path='Scenery/GullA', pos=[5.6, 9.4, -30.0], script='res://scripts/world/orbit.gd',
                props=dict(radius=2.8, speed_deg=13.0, height_wobble=0.35, phase_deg=150.0)),
           dict(path='Scenery/GullB', pos=[-3.0, 13.5, -50.0], script='res://scripts/world/orbit.gd',
                props=dict(radius=5.0, speed_deg=-10.0, height_wobble=0.5, phase_deg=40.0))],
)
W.export(os.path.join(HERE, '_build', 'boardwalk'))
