"""Harbor world layout (concept 02: design/01_CONCEPT_ART/02_harbor_impact.png).  python3 tools/environment/gen_harbor.py
Writes tools/environment/_build/harbor/{*.bin,manifest.json}; build_world.gd turns that into scenes/world/harbor/Harbor.tscn.

Cameras: contract (0, 2.25, 6.6) -> (0, 1.85, 0), FOV 46; gameplay's own rig sits at (0, 2.76, 7.1), looks down ~9 deg,
FOV ~48.5 (scripts/gameplay/camera_rig.gd). On 9:16 the visible half-width at distance d is only ~0.25 * d and the toy
table hides |ndc_x| < 0.61, so each side has a strip ~20 % of the screen wide: the left strip carries the fish stall
(neon sign, awning, lanterns, ice display, flower barrel), the right strip the sea view (lighthouse, fishing boat, rope
fence, vegetable crates, blue awning corner). 3:4 tablets see ~30 % more on each side.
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
seed(102)
K = P.Kit('harbor')
W = K.W
W.bucket('props_ns', 'vcol', shadow=False)
W.bucket('far', 'vcol', shadow=False)
W.bucket('ocean', 'ocean', shadow=False)
W.bucket('clouds', 'cloud', shadow=False, cull_margin=40.0)
W.bucket('boat', 'vcol', shadow=False, parent='Scenery/FishingBoat')
W.bucket('gull_a', 'flap', shadow=False, parent='Scenery/GullA', cull_margin=0.6)
W.bucket('gull_b', 'flap', shadow=False, parent='Scenery/GullB', cull_margin=0.6)
W.bucket('swing', 'swing', shadow=True, cull_margin=0.3)       # hanging lanterns (vertex-shader pendulum)
W.bucket('floaters', 'float', shadow=False, cull_margin=8.0)   # sailboats + buoys: bob / roll / drift in the vertex shader
K.map['s_noshadow'] = 'props_ns'
HALOS = []
HALO_SW = []        # per glow sprite: (drop below the hook, phase) for env_sway, (0, 0) = static


def put(prop, pos=(0, 0, 0), ry=0.0, s=1.0, mapping=None):
    """Kit.put + collects 'halos' (additive glow sprites), hangs 'hung' lanterns into the swing bucket, drops non-geometry keys"""
    prop = dict(prop)
    for (p, sc, c) in prop.pop('halos', []):
        HALOS.append((P._xf_pt(p, pos, ry, s), sc * s, c))
        HALO_SW.append((0.0, 0.0))
    for i, (m, hook, halos) in enumerate(prop.pop('hung', [])):
        hy = P._xf_pt(hook, pos, ry, s)[1]
        ph = (0, 8)[i % 2] + (0.13, 0.57, 0.31, 0.82, 0.44)[i % 5]      # along the awning (world X) only: no motion towards the lane; own tempo each
        W.add('swing', P.hang(m.placed(pos, ry, s), hy, ph))
        for (q, sc, c) in halos:
            q = P._xf_pt(q, pos, ry, s)
            HALOS.append((q, sc * s, c))
            HALO_SW.append((max(hy - q[1], 0.0), ph))
    prop.pop('dims', None)
    K.put(prop, pos, ry, s, mapping)


def at(local, pos, ry, s=1.0):
    return tuple(P._xf_pt(local, pos, ry, s))


# ------------------------------------------------------------------ deck (weathered, slightly glossy harbour planks)
DX0, DX1, DZ0, DZ1 = -8.5, 8.5, -6.95, 8.6
DECK_COLS = ['#9E5524', '#AA602A', '#904B1F', '#B46A30', '#975122', '#A55B27', '#8B471E', '#AF652D']
W.add('deck', P.plank_deck(DX0, DX1, DZ0, DZ1, plank_w=0.34, seg_len=1.3, colors=DECK_COLS, rough=0.4, len_range=(1.6, 3.4)))
W.add('deck', P.under_plane(DX0, DX1, DZ0, DZ1))
W.add('deck', rbox(DX1 - DX0, 0.5, 0.1, 0.02).paint(col(H.WOOD_D, 0.7)).move((DX0 + DX1) / 2, -0.5, DZ0 - 0.03))

# ------------------------------------------------------------------ rope fence along the back edge (+ life ring, gull)
FZ = -6.62
FENCE_X = [-8.25 + 1.833 * i for i in range(10)]          # posts at ... -2.75, -0.92, 0.92, 2.75, 4.58 ...
put(H.rope_fence((FENCE_X[0], 0, FZ), (FENCE_X[-1], 0, FZ), h=0.98, spacing=1.833, r=0.12, sag=0.17, rope_r=0.034))
W.add('props', P.life_ring(0.27, 0.08).rx(-10), (2.75, 0.47, FZ + 0.22))
W.add('props', P.rope_coil(0.22, 4), (-2.3, 0, -6.1))
W.add('props', H.seagull(0.62, flying=False).move(0, 0.105, 0), (2.75, 0.98, FZ), 200)
# mooring pilings + buoys in the water behind the fence
for (x, z, h) in ((4.9, -10.2, 2.3), (6.9, -9.2, 2.2), (-6.4, -9.6, 2.2)):
    W.add('props_ns', H.piling(h, 0.15), (x, SEA_Y - 0.1, z))
W.add('floaters', P.afloat(H.buoy(0.42).placed((1.8, SEA_Y + 0.1, -27.0)), 0.2, 0.25, 30, bob=0.07))
W.add('floaters', P.afloat(H.buoy(0.46, '#F4862A').placed((-1.7, SEA_Y + 0.1, -36.0)), 0.65, 0.3, 120, bob=0.08))

# ------------------------------------------------------------------ fish-market stall (left)
seed(111)
FS = (-3.33, 0, -4.55); FRY = 8.0
fs = H.fish_stall(W=3.6, D=1.9, aw_depth=1.15, aw_drop=0.72)
FD = fs['dims']
put(fs, FS, FRY)
# ivy over the roof, hanging in front of the gable (short strands above the sign, long ones to its left)
hw = FD['W'] / 2; ry_ = FD['roof_y']; zr = FD['D'] / 2 + 0.72
paths = [[(-hw - 0.3, ry_ + 0.0, zr), (hw + 0.2, ry_ - 0.0, zr)],
         [(-hw - 0.3, ry_ + 0.12, zr - 0.5), (hw + 0.1, ry_ + 0.14, zr - 0.45)]]
sx0 = FD['sign_x'] - FD['sign_w'] / 2 - 0.15
for i in range(11):
    x = -hw - 0.2 + i * (FD['W'] + 0.3) / 10 + rnd(-0.08, 0.08)
    L = rnd(0.25, 0.5) if x > sx0 else rnd(0.7, 1.5)
    if x > hw - 0.25:
        L = rnd(0.9, 1.3)              # a longer strand down the right corner post
    zz = zr - 0.02
    paths.append([(x, ry_ - 0.05, zz), (x + rnd(-0.05, 0.05), ry_ - 0.25 - L * 0.3, zz - 0.42), (x + rnd(-0.08, 0.08), ry_ - 0.3 - L, zz - 0.62)])
ivy = H.ivy(paths, per_m=10.0, size=(0.2, 0.32), spread=0.11)
mound = [blob(rnd(0.28, 0.45), 7, 5, 0.25, c=col(mixc('#2F8F3A', '#63BE48', rnd(0, 1)), 0.7), squash=0.7).move(-hw + i * 0.62 + rnd(-0.1, 0.1), ry_ + 0.16, zr - rnd(0.2, 0.9)) for i in range(7)]
mm_ = Mesh.merge(mound); mm_.sway(0.01)
put({'w': ivy + mm_}, FS, FRY)
# pink flowers in a half barrel, in front of the counter's right end
seed(112)
put(H.flower_barrel(0.4, 0.52), (-1.93, 0, -2.78), 20)
put(H.flower_barrel(0.34, 0.46, n=20), (-2.75, 0, -2.5), 110)

# ------------------------------------------------------------------ vegetable stall (right) + low crates + net + life ring
seed(121)
VS = (4.85, 0, -4.45); VRY = -25.0
vs = H.veg_stall(W=3.0, D=1.6, over=0.7)
VD = vs['dims']
put(vs, VS, VRY)
# hanging ivy on the stall's front-left corner
vp = [[(-VD['aw_w'] / 2 + 0.1, VD['yb'] + 0.05, 0.7), (-VD['W'] / 2, VD['yb'] + 0.1, 0.2), (0.2, VD['yb'] + 0.12, -0.2)],
      [(-VD['W'] / 2 - 0.1, VD['eave'] + 0.1, VD['D'] / 2 + 0.1), (-VD['W'] / 2 - 0.12, VD['eave'] - 0.9, VD['D'] / 2 + 0.12)]]
put({'w': H.ivy(vp, per_m=9.0, size=(0.18, 0.28), spread=0.1, out=(-0.4, 0, 1))}, VS, VRY)
# low produce crates on the floor in the gap between the table and the stall (9:16 right strip)
seed(122)
put(H._tilt(H.produce_crate(0.62, 0.3, 0.48, 'tomato'), 14, (0, 0.3, 0)), (1.95, 0, -2.75), -18)
put({'s': H.light_crate(0.66, 0.3, 0.52)}, (1.95, 0, -2.75), -18)
put(H._tilt(H.produce_crate(0.62, 0.3, 0.48, 'lemon'), 10, (0, 0.02, 0)), (1.7, 0, -2.62), 12)
put(H._tilt(H.produce_crate(0.62, 0.3, 0.48, ('pepper', 'pepper_r', 'pepper')), 10, (0, 0.02, 0)), (2.5, 0, -2.6), -30)
K.decal(1.95, -2.65, 1.9, 1.3, 0, 0.6)

# foreground right, beside the cannon lane (all below y = 1.3): crates, net, big life ring
seed(123)
put(P.crate(0.66, 0.56, 0.66, H.WOOD_L), (2.09, 0, 3.0), 12)
put(P.crate(0.5, 0.4, 0.5, H.WOOD_L), (1.28, 0, 3.75), -8)


def _net_h(x, z):
    # draped over the big crate (local to the net centre), sliding to the deck towards -x / +z
    top = 0.58
    fx = np.clip((x + 0.62) / 0.3, 0, 1); fz = np.clip((0.42 - z) / 0.3, 0, 1)
    k = fx * fz
    k = k * k * (3 - 2 * k)
    return 0.02 + top * k + 0.025 * np.sin(x * 11 + z * 5) * (1 - k)


W.add('props', H.net_drape(1.5, 1.3, _net_h, cell=0.11), (1.86, 0, 3.1), 12)
W.add('props', P.life_ring(0.4, 0.115).rx(-16), (1.52, 0.5, 2.62), -14)
K.decal(1.4, 2.75, 1.3, 0.8, 0, 0.5)
# foreground left: flower barrel + rope coil
put(H.flower_barrel(0.38, 0.5, n=22), (-1.48, 0, 2.75), 60)
W.add('props', P.rope_coil(0.24, 4), (-1.3, 0, 3.6))

# ------------------------------------------------------------------ bunting (red / white / navy) across the top
seed(131)
BCOL = [H.RED, H.WHITE, H.NAVY]
B0 = at((hw + 0.2, FD['roof_y'] + 0.55, FD['D'] / 2 + 0.55), FS, FRY)
W.add('props', cyl(0.035, 0.75, 6, 0.005, c=col('#F4EFE4', 0.5)), at((hw + 0.2, FD['roof_y'] - 0.15, FD['D'] / 2 + 0.55), FS, FRY))
B1 = at((-VD['aw_w'] / 2 + 0.3, VD['yb'] + 1.75, 0.5), VS, VRY)
W.add('props', cyl(0.035, 1.85, 6, 0.005, c=col('#F4EFE4', 0.5)), at((-VD['aw_w'] / 2 + 0.3, VD['yb'] - 0.05, 0.5), VS, VRY))
put(P.bunting(B0, B1, sag=0.8, n=13, colors=BCOL, size=(0.3, 0.38), string_r=0.01))
B2 = (8.0, 5.3, -5.6)
put(P.bunting(B1, B2, sag=0.45, n=9, colors=BCOL[1:] + BCOL[:1], size=(0.3, 0.38), string_r=0.01))
B3 = (-8.2, 5.6, -3.2)
put(P.bunting(B0, B3, sag=0.5, n=11, colors=BCOL[2:] + BCOL[:2], size=(0.3, 0.38), string_r=0.01))

# ------------------------------------------------------------------ far: headland + lighthouse, boats, hills
seed(141)
HL = (40.0, SEA_Y, -116.0)
LH = (-15.5, 0.0, 6.5)
hl, ground = H.headland(rx=31.0, rz=21.0, h=17.5, avoid=(LH[0], LH[2], 3.2))
W.add('far', hl, HL)
W.add('far', H.lighthouse(11.0, 1.45), (HL[0] + LH[0], SEA_Y + ground(LH[0], LH[2]) - 0.4, HL[2] + LH[2]), 200)
W.add('far', P.hills_ring(R=330.0, a0=195, a1=345, h=13.0, y0=SEA_Y - 1, c_top='#7FB7D6', c_bot='#A4D0E8'))
# sailboats: (boat, position, yaw, phase, drift in metres to and fro along the heading)
for (sb, pos_, ry_, ph_, dr_) in ((P.sailboat(4.2), (13.0, SEA_Y, -74.0), -70, 0.1, 7.0), (P.sailboat(3.6, stripe='#2F6FD2'), (3.5, SEA_Y, -58.0), 40, 0.45, 5.0),
                                  (P.sailboat(4.6), (-9.0, SEA_Y, -96.0), 70, 0.7, 8.0), (P.sailboat(3.4, stripe='#F2A33A'), (20.5, SEA_Y, -52.0), -110, 0.9, 4.0)):
    W.add('floaters', P.afloat(sb.placed(pos_, ry_), ph_, dr_, ry_, bob=0.09))
BOAT = [6.9, SEA_Y + 0.02, -27.5]
W.add('boat', H.fishing_boat(6.2))
W.add('gull_a', P.flap(H.seagull(1.8), 1.8, 0.0))
W.add('gull_b', P.flap(H.seagull(1.5), 1.5, 0.37))

# ------------------------------------------------------------------ ocean
c1 = [0, 2, 4, 6, 8, 10, 12, 15, 18, 22, 26, 31, 37, 45, 55, 70, 90, 120, 160, 220, 300, 420, 600, 850]
xs = np.array([-v for v in c1[:0:-1]] + c1, dtype=np.float64)
zs = np.array([-v for v in c1[:0:-1]] + c1[:12], dtype=np.float64)
Pg = np.zeros((len(xs), len(zs), 3))
Pg[:, :, 0] = xs[:, None]; Pg[:, :, 2] = zs[None, :]; Pg[:, :, 1] = SEA_Y
W.add('ocean', surface(Pg, hint=(0, 1, 0)))

# ------------------------------------------------------------------ clouds (fluffy, mostly right of centre like the concept)
seed(151)
for (x, y, z, w, h) in [(54, 34, -265, 56, 19), (24, 27, -280, 34, 10), (-10, 21, -285, 38, 10), (74, 14, -270, 40, 9),
                        (-48, 40, -270, 46, 13), (2, 60, -290, 46, 13), (-78, 15, -260, 40, 9), (20, 11, -300, 30, 7),
                        (38, 92, -300, 60, 16), (-30, 84, -290, 44, 12)]:
    W.add('clouds', P.cloud(w, h, h * 1.1, 7), (x, y, z))

K.finish_instances()
# additive glow sprites: lanterns + neon sign
quad = Mesh([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], np.tile([0, 0, 1], (4, 1)), [[0, 1, 2], [0, 2, 3]], uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
W.add_multimesh('glow', quad, [(p, 0.0, s) for (p, s, c) in HALOS], [c for (p, s, c) in HALOS], material='halo', shadow=False,
                custom=[[float(d), float(ph), 0.0, 0.0] for (d, ph) in HALO_SW])

# baked vertex AO on the near props (contact darkening, worn edges); AO=0 skips it for quick layout iterations
if os.environ.get('AO', '1') != '0':
    props_m = Mesh.merge(W.buckets['props'])
    emis = props_m.uv2[:, 1] > 0.05
    keep = props_m.c[emis].copy()
    bake_ao([props_m], occluders=[Mesh.merge(W.buckets['deck']), Mesh.merge(W.buckets['foliage'])],
            cell=0.07, radius=3, strength=0.3, edge=0.06, floor=0.72)
    props_m.c[emis] = keep                   # glowing surfaces (neon, lantern glass, interior) stay unshaded
    W.buckets['props'] = [props_m]
for b in list(W.buckets.keys()):
    if W.buckets[b]:
        m = Mesh.merge(W.buckets[b]).fix_winding()
        W.buckets[b] = [m]



def lane_report():
    """same triangle test as tests/environment/test_harbor.gd, so layout mistakes show up before the Godot build"""
    bad = 0
    for b, lst in W.buckets.items():
        if not lst or W.meta[b].get('shadow_only') or W.meta[b].get('parent'):      # parented buckets are in local space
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
    print('  lane check: %s' % ('OK' if bad == 0 else '%d offending triangles' % bad))


lane_report()
W.extra = dict(
    env=dict(exposure=1.0, white=5.0, sky_contribution=0.4, ambient_energy=0.86, ambient_color='#F7E6D4',
             fog=True, fog_color='#BFE0FA', fog_density=0.7, fog_begin=40.0, fog_end=560.0, fog_curve=1.0,
             saturation=1.22, contrast=1.06, brightness=1.0, glow=False),
    sky=dict(zenith_color='#1560DE', mid_color='#3A93F2', horizon_color='#B9E2FB', ground_color='#4C9AD6',
             sun_color='#FFF0C8', energy=1.0),
    sun=dict(dir=[0.52, -0.58, -0.62], color='#FFEFD0', energy=2.05, shadow_distance=18.0, split=0.42),
    # collider = the visible deck rectangle only; beyond it is open sea (gameplay reads the root metadata
    # `water_y` / `deck_rect` and makes things splash, float or sink there)
    deck=dict(size=[DX1 - DX0, 2.0, DZ1 - DZ0], center=[(DX0 + DX1) / 2, 0, (DZ0 + DZ1) / 2], friction=0.8, bounce=0.05,
              water_y=SEA_Y),
    ocean=dict(near_color='#25A0E8', mid_color='#187CE0', far_color='#1062CE', horizon_color='#9FD3F5', foam_amount=0.16,
               sparkle_amount=1.35, sparkle_scale=3.0, sparkle_threshold=0.55, patch_contrast=0.2, swell_height=0.035,
               sun_xz=[-0.75, 0.35],
               shore_a=[HL[0], HL[2], 27.0, 0.7]),
    cloud=dict(sun_dir=[-0.52, 0.58, 0.62]),
    swing=dict(shader='env_swing'), flap=dict(shader='env_flap'), float=dict(shader='env_float', water_y=SEA_Y),
    preview=dict(table_a='#F2B63A', table_b='#D8342B'),
    nodes=[dict(path='Scenery/FishingBoat', pos=BOAT, rot=[0, -66, 0], script='res://scripts/world/bob.gd',
                props=dict(bob_height=0.05, bob_speed=0.8, rock_deg=[1.2, 0.0, 2.2])),
           dict(path='Scenery/GullA', pos=[6.5, 10.6, -33.0], script='res://scripts/world/orbit.gd',
                props=dict(radius=2.6, speed_deg=14.0, height_wobble=0.35, phase_deg=200.0)),
           dict(path='Scenery/GullB', pos=[-4.0, 14.5, -52.0], script='res://scripts/world/orbit.gd',
                props=dict(radius=5.0, speed_deg=-10.0, height_wobble=0.5, phase_deg=40.0))],
)
W.export(os.path.join(HERE, '_build', 'harbor'))
