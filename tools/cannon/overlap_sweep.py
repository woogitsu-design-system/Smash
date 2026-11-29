#!/usr/bin/env python3
"""Screen-space check: how far does the cannon barrel reach over the toy table in the gameplay camera?

    python3 tools/cannon/overlap_sweep.py [camera_dy=0] [pivot_dy=0] [cannon_dz=0]

Mirrors GameCameraRig.compute_framing (scripts/gameplay/camera_rig.gd) and the barrel profile of
build_props.py. Prints, per barrel pitch, the screen height (0 = top, 1 = bottom) of the highest barrel
point and which part of the table it covers. Optional arguments mock a higher camera, a lower pitch
pivot or a cannon moved towards the camera, to size a cross-lane request (nothing is written).
pivot_dy is relative to the CURRENT pivot y 0.735 (it was 0.985 until 2026-11-29: the old "0 -0.25 0" is now "0 0 0").
"""
import math
import sys

CAM_DY = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
PIVOT_DY = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
CANNON_DZ = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
PIVOT = (0.735 + PIVOT_DY, 3.6 + CANNON_DZ)            # y, z (0.735 = PIVOT_Y of build_props.py since 2026-11-29)
# barrel silhouette (radius, distance along the axis; + = towards the muzzle), from build_cannon_barrel()
BARREL = [(0.149, -0.300), (0.205, -0.12), (0.219, 0.06), (0.219, 0.175), (0.193, 0.18), (0.168, 0.455),
          (0.210, 0.48), (0.210, 0.612), (0.166, 0.62)]
KNOB = (0.262, -0.165)                                   # fuse knob top: height above the axis, axis position
TABLE = {"base bottom": (0.0, 0.585), "base top": (0.118, 0.565), "rim bottom": (0.598, 1.143), "table top": (0.80, 1.152)}


def framing(aspect: float, top_y: float, world: str):
    pos = (2.25 + 0.45 + {"boardwalk": 0.0, "harbor": 0.03, "alpine": 0.05}[world] + CAM_DY, 7.1)
    t, tf, ref = 0.45, 0.11, 9 / 16
    if aspect < ref:
        k = ref / max(aspect, 0.3)
        t *= k ** 0.7
        tf = 0.11 + 0.04 * min(max((k - 1) / 0.22, 0.0), 1.0)
    s = min(max((4.0 - top_y) / 1.5, 0.0), 1.0)
    t *= 1 - 0.05 * s
    pitch = math.atan2(pos[0] - (4.10 - 0.2 * s), pos[1]) + math.atan((1 - 2 * tf) * t)
    return pos, pitch, t


def screen_y(f, y: float, z: float) -> float:
    (cy, cz), pitch, t = f
    dy, dz = y - cy, cz - z
    ly = dy * math.cos(pitch) + dz * math.sin(pitch)
    lz = dz * math.cos(pitch) - dy * math.sin(pitch)
    return 0.5 - 0.5 * (ly / lz) / t


def barrel_top(f, pitch_deg: float) -> float:
    p = math.radians(pitch_deg)
    best = 2.0
    pts = [(r, a) for r, a in BARREL] + [KNOB]
    for r, a in pts:
        y = PIVOT[0] + a * math.sin(p) + r * math.cos(p)
        z = PIVOT[1] - (a * math.cos(p) - r * math.sin(p))
        best = min(best, screen_y(f, y, z))
    return best


def main():
    print(f"camera dy {CAM_DY:+.2f}  pivot dy {PIVOT_DY:+.2f}  cannon dz {CANNON_DZ:+.2f}   (pivot y {PIVOT[0]:.3f}, z {PIVOT[1]:.2f})")
    for aspect, name in ((9 / 16, "9:16"), (9 / 20, "9:20")):
        for world in ("boardwalk", "harbor", "alpine"):
            f = framing(aspect, 3.2, world)
            rows = {k: screen_y(f, *v) for k, v in TABLE.items()}
            bottom_y = f[0][0] - math.tan(f[1] + math.atan(f[2])) * (f[0][1] - PIVOT[1])
            print(f"{name} {world:9s} table: " + "  ".join(f"{k} {v:.3f}" for k, v in rows.items())
                  + f"   frame bottom at the cannon: y = {bottom_y:.2f} m")
            line = []
            for pitch in (-6, 0, 6, 12, 20, 30, 40, 50):
                top = barrel_top(f, pitch)
                covers = "clear"
                for k in ("base bottom", "base top", "rim bottom", "table top"):
                    if top < rows[k]:
                        covers = k
                line.append(f"{pitch:3d}deg {top:.3f} [{covers}]")
            print("      barrel top: " + "  ".join(line))


if __name__ == "__main__":
    main()
