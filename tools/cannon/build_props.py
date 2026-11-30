#!/usr/bin/env python3
"""Builds the Snack Smash toy props (platform, cannon, ball): OBJ meshes, palette materials,
the generated GDScript palette table and the .tscn scenes.

    python3 tools/cannon/build_props.py

Original procedural models. Every prop uses ONE material whose 16x1 palette textures
(albedo / roughness+metallic / emission) are swapped by skins - geometry never changes.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from meshkit import (Model, Part, circle_pts, dome, extrude, gear_poly, lathe, rot_x, rot_y, rot_z,  # noqa: E402
                     rounded_box, scale, sphere, torus, translate)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MESH_DIR = os.path.join(ROOT, "assets", "cannon", "meshes")
MAT_DIR = os.path.join(ROOT, "assets", "cannon", "materials")
PAL_W = 16

# ============================================================================ palettes
# slot -> (roughness, metallic) defaults
CANNON_SLOTS = ["body", "body2", "wheel", "wheel_face", "joint", "ring", "accent", "metal",
                "bore", "medal", "emblem", "deck_a", "deck_b", "deck_c", "base_a", "base_b"]
CANNON_RM = {"body": (0.26, 0.0), "body2": (0.34, 0.0), "wheel": (0.30, 0.0), "wheel_face": (0.42, 0.0),
             "joint": (0.28, 0.0), "ring": (0.38, 0.0), "accent": (0.36, 0.0), "metal": (0.28, 0.85),
             "bore": (0.9, 0.0), "medal": (0.36, 0.0), "emblem": (0.30, 0.0), "deck_a": (0.40, 0.0),
             "deck_b": (0.34, 0.0), "deck_c": (0.40, 0.0), "base_a": (0.32, 0.0), "base_b": (0.40, 0.0)}

PLATFORM_SLOTS = ["top_a", "top_b", "top_ring", "lip", "rim_a", "rim_b", "hoop", "skirt",
                  "mech", "ped_a", "ped_b", "collar", "base", "base_ring", "bolt", "sole"]
PLATFORM_RM = {"top_a": (0.55, 0.0), "top_b": (0.55, 0.0), "top_ring": (0.42, 0.0), "lip": (0.38, 0.0),
               "rim_a": (0.30, 0.0), "rim_b": (0.36, 0.0), "hoop": (0.30, 0.0), "skirt": (0.45, 0.0),
               "mech": (0.40, 0.0), "ped_a": (0.30, 0.0), "ped_b": (0.30, 0.0), "collar": (0.38, 0.0),
               "base": (0.30, 0.0), "base_ring": (0.38, 0.0), "bolt": (0.35, 0.0), "sole": (0.5, 0.0)}

BALL_SLOTS = ["gore_a", "gore_b", "cap", "band"]
BALL_RM = {"gore_a": (0.28, 0.0), "gore_b": (0.34, 0.0), "cap": (0.30, 0.0), "band": (0.34, 0.0)}

# A slot value is "RRGGBB" or ("RRGGBB", roughness, metallic) or ("RRGGBB", roughness, metallic, "emissionRRGGBB")
GOLD = ("F6BE3A", 0.30, 0.75)
CANNON_SKINS = {
    # concept 01: turquoise / coral / cream / navy
    "default": {"emblem_shape": "studs", "body": "14A4AF", "body2": "0E8E9C", "wheel": "18B2B6", "wheel_face": "F3D5A1",
                "joint": "E76A51", "ring": "F3D5A1", "accent": "203A51", "metal": "D8E0E6", "bore": "0B1820",
                "medal": "F8E3B8", "emblem": "E76A51", "deck_a": "F3D5A1", "deck_b": "E76A51", "deck_c": "F8E3B8",
                "base_a": "14A4AF", "base_b": "F3D5A1"},
    "sunset": {"emblem_shape": "compass", "body": "F58A2C", "body2": "E26F1E", "wheel": "D9437A", "wheel_face": "FFE3A6",
               "joint": "C7376C", "ring": "FFDF85", "accent": "5A2A52", "metal": ("FFD56B", 0.3, 0.8), "bore": "2A1024",
               "medal": "FFE9B5", "emblem": "D9437A", "deck_a": "FFDF85", "deck_b": "F58A2C", "deck_c": "D9437A",
               "base_a": "D9437A", "base_b": "FFDF85"},
    "mint": {"emblem_shape": "studs", "body": "7FDDB8", "body2": "62C9A2", "wheel": "F9A9BC", "wheel_face": "FFF6E8",
             "joint": "F4819E", "ring": "FFF6E8", "accent": "2B6B5A", "metal": "E8EEF0", "bore": "163A30",
             "medal": "FFF6E8", "emblem": "F4819E", "deck_a": "FFF6E8", "deck_b": "7FDDB8", "deck_c": "F9A9BC",
             "base_a": "62C9A2", "base_b": "FFF6E8"},
    "ocean": {"emblem_shape": "compass", "body": "1E6FD9", "body2": "175ABB", "wheel": "33C4EA", "wheel_face": "F2F8FC",
              "joint": "33C4EA", "ring": "F2F8FC", "accent": "0E2A54", "metal": ("E6EEF5", 0.2, 0.9), "bore": "081830",
              "medal": "F2F8FC", "emblem": "1E6FD9", "deck_a": "F2F8FC", "deck_b": "33C4EA", "deck_c": "1E6FD9",
              "base_a": "175ABB", "base_b": "F2F8FC"},
    "festival": {"emblem_shape": "zigzag", "body": "E6403A", "body2": "C92F2E", "wheel": "2A8FE0", "wheel_face": "FFF3D6",
                 "joint": "F7C34F", "ring": "FFF3D6", "accent": "1E3A6E", "metal": GOLD, "bore": "2A0E10",
                 "medal": "FFF3D6", "emblem": "E6403A", "deck_a": "F7C34F", "deck_b": "E6403A", "deck_c": "2A8FE0",
                 "base_a": "2A8FE0", "base_b": "F7C34F"},
    "midnight": {"emblem_shape": "compass", "body": "27355C", "body2": "1C2747", "wheel": "33426E",
                 "wheel_face": ("C9D4F0", 0.3, 0.6), "joint": ("F2B53C", 0.3, 0.7), "ring": ("C9D4F0", 0.28, 0.7),
                 "accent": "0F1626", "metal": GOLD, "bore": "05070E", "medal": "1C2747",
                 "emblem": ("7FEAF7", 0.3, 0.0, "3FD0E6"), "deck_a": ("C9D4F0", 0.3, 0.6), "deck_b": "27355C",
                 "deck_c": ("F2B53C", 0.3, 0.7), "base_a": "33426E", "base_b": ("F2B53C", 0.3, 0.7)},
    # concept 02 look: purple / yellow / navy, blue wheels, compass-rose medallion (original shape)
    "harbor": {"emblem_shape": "compass", "body": "7A3CC8", "body2": "6630B0", "wheel": "2D5FD3", "wheel_face": "FFD23F",
               "joint": "FFC928", "ring": "FFD23F", "accent": "1C2A60", "metal": GOLD, "bore": "140C2A",
               "medal": "6630B0", "emblem": "FFD23F", "deck_a": "2D5FD3", "deck_b": "FFD23F", "deck_c": "E0392F",
               "base_a": "1C2A60", "base_b": "FFC928"},
    # concept 03 look: violet / yellow, zig-zag spark medallion (original shape)
    "alpine": {"emblem_shape": "zigzag", "body": "9440C4", "body2": "7C33AB", "wheel": "3A66DA", "wheel_face": "FFD84A",
               "joint": "FFCB2E", "ring": "FFD84A", "accent": "2B2466", "metal": GOLD, "bore": "1B0C2E",
               "medal": "7C33AB", "emblem": "FFD84A", "deck_a": "3A66DA", "deck_b": "FFD84A", "deck_c": "E5482F",
               "base_a": "E5482F", "base_b": "FFCB2E"},
}

PLATFORM_SKINS = {
    # concept 01: cream / coral checker rim
    "boardwalk": {"top_a": "F6E2BA", "top_b": "F1D6A2", "top_ring": "E76A51", "lip": "F6DDAA", "rim_a": "E8604A",
                  "rim_b": "F6DDAA", "hoop": "E76A51", "skirt": "C9523F", "mech": "203A51", "ped_a": "E76A51",
                  "ped_b": "EE7A5E", "collar": "F3D5A1", "base": "E76A51", "base_ring": "F3D5A1",
                  "bolt": "F8E7C4", "sole": "203A51"},
    # concept 02: red rim with gold rivets, blue striped drum, gold hoops, warm wooden top
    "harbor": {"top_a": "EFA44E", "top_b": "E8963F", "top_ring": GOLD, "lip": GOLD, "rim_a": "DB362F",
               "rim_b": "DB362F", "hoop": GOLD, "skirt": "1F3F8F", "mech": "16264F", "ped_a": "2D6CCB",
               "ped_b": "5C9CE8", "collar": GOLD, "base": GOLD, "base_ring": "2D6CCB",
               "bolt": ("FFD75E", 0.25, 0.8), "sole": "16264F"},
    # concept 03: yellow top, red + blue rim, orange pedestal, red base
    "alpine": {"top_a": "F8D24A", "top_b": "F4C63A", "top_ring": "F39832", "lip": "F8D24A", "rim_a": "2F5FC4",
               "rim_b": "2F5FC4", "hoop": "DC382E", "skirt": "2449A0", "mech": "1D2F66", "ped_a": "EC6B36",
               "ped_b": "EC6B36", "collar": GOLD, "base": "DC382E", "base_ring": "2F5FC4",
               "bolt": ("FFD75E", 0.25, 0.8), "sole": "1D2F66"},
    # candy works: cream top, pink / white candy-stripe rim, mint hoop and drum, pastel pink pedestal
    "candy_works": {"top_a": "FFF4E6", "top_b": "FBE4D0", "top_ring": "F27FA6", "lip": "FFF4E6", "rim_a": "EE5C8E",
                    "rim_b": "FFF8F2", "hoop": "7FDDB8", "skirt": "56BFA0", "mech": "2B6B5A", "ped_a": "F9A9BC",
                    "ped_b": "FFF4E6", "collar": "7FDDB8", "base": "F27FA6", "base_ring": "FFF4E6",
                    "bolt": "FFF8F2", "sole": "2B6B5A"},
    # rooftop fair: cream top, orange / cream rim, sky-blue hoop and drum, orange pedestal, gold rivets
    "rooftop_fair": {"top_a": "FFF1D8", "top_b": "F8E2BC", "top_ring": "28A8DF", "lip": "FFF1D8", "rim_a": "F39832",
                     "rim_b": "FFF1D8", "hoop": "28A8DF", "skirt": "1E7FB8", "mech": "1B3A5C", "ped_a": "F39832",
                     "ped_b": "F7B45C", "collar": "FFF1D8", "base": "F39832", "base_ring": "28A8DF",
                     "bolt": ("FFD75E", 0.25, 0.8), "sole": "1B3A5C"},
}

BALL_VARIANTS = {
    "normal": {"gore_a": "E76A51", "gore_b": "F8E3B8", "cap": "14A4AF", "band": "F8E3B8"},
    "heavy": {"gore_a": ("3A4656", 0.32, 0.85), "gore_b": ("596677", 0.3, 0.85), "cap": GOLD, "band": GOLD},
    "burst": {"gore_a": ("E8362E", 0.3, 0.0, "5A0C06"), "gore_b": ("FFC531", 0.3, 0.0, "6A4400"),
              "cap": ("FF8A1E", 0.3, 0.0, "6A2A00"), "band": "FFF1C2"},
    "bounce": {"gore_a": ("7FD63F", 0.55, 0.0), "gore_b": ("FFFFFF", 0.55, 0.0), "cap": ("F45C9B", 0.5, 0.0),
               "band": ("FFFFFF", 0.55, 0.0)},
}


def slot_values(skin: dict, slots: list[str], rm: dict):
    alb, rough, metal, emis = [], [], [], []
    for s in slots:
        v = skin[s]
        if isinstance(v, str):
            v = (v,)
        alb.append(v[0])
        rough.append(v[1] if len(v) > 1 else rm[s][0])
        metal.append(v[2] if len(v) > 2 else rm[s][1])
        emis.append(v[3] if len(v) > 3 else "000000")
    pad = PAL_W - len(slots)
    return alb + ["FF00FF"] * pad, rough + [0.5] * pad, metal + [0.0] * pad, emis + ["000000"] * pad


def hex_rgb(h: str):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ============================================================================ geometry
PIVOT_Y = 0.735      # launch geometry (= data/projectile.json launch.pivot y): gameplay reads the Pitch / Muzzle
                     # nodes and the level proofs depend on them. Lowered from 0.985 (owner decision 2026-11-29) so
                     # the barrel no longer covers the toy table; the pedestal below is the short version.
WHEEL_R = 0.25
DECK_Y = PIVOT_Y - WHEEL_R   # turntable top: the wheels (radius WHEEL_R, axle on the pivot) stand on it
BASE_TOP = DECK_Y - 0.095    # where the pedestal's flare meets the turntable rim
MUZZLE_Z = -0.62
# Tessellation of the cannon (budget: <= 10 000 triangles with all three emblems, see docs/agents/cannon.md).
# Silhouettes stay round through smooth normals; the fillets are 2-step arcs.
BARREL_SEG = 28
BASE_SEG = 24        # pedestal: far below the camera, mostly hidden by the turntable
DECK_SEG = 40        # turntable (largest radius)
WHEEL_SEG = 22
CANNON_FILLET = 2


def ring_of(part_fn, count: int, start_deg: float = 0.0) -> Part:
    return Part.join([part_fn(k).xf(rot_y(-(start_deg + 360.0 * k / count))) for k in range(count)])


def build_platform() -> Model:
    m = Model("platform")
    blocks = 20
    seg = blocks * 3

    def slab_mat(mat, i, j):
        if mat == "rim":
            return "rim_a" if (j // 3) % 2 == 0 else "rim_b"
        return mat

    slab = lathe([
        "skirt", (0.40, 0.575), (1.00, 0.612, 0.03),
        "hoop", (1.08, 0.598, 0.01), (1.143, 0.598, 0.016), (1.143, 0.648, 0.014), (1.122, 0.652),
        "rim", (1.122, 0.758),
        "lip", (1.152, 0.760, 0.012), (1.152, 0.800, 0.022), (1.075, 0.800),
        "top_ring", (1.035, 0.800),
        "top_a", (0.365, 0.800),
        "top_ring", (0.345, 0.800),
        "top_b", (0.0, 0.800),
    ], seg=seg, mat_fn=slab_mat, fillet_n=3)
    m.add(slab, 38)

    def ped_mat(mat, i, j):
        if mat == "ped":
            return "ped_a" if (j // 3) % 2 == 0 else "ped_b"
        return mat

    ped = lathe([
        "sole", (0.0, 0.0), (0.585, 0.0, 0.012), (0.585, 0.030, 0.008), (0.565, 0.034),
        "base", (0.565, 0.105, 0.035), (0.50, 0.118),
        "base_ring", (0.50, 0.133, 0.006), (0.435, 0.133, 0.006), (0.435, 0.118),
        "base", (0.40, 0.118),
        "collar", (0.40, 0.125), (0.447, 0.140, 0.02), (0.447, 0.205, 0.03), (0.37, 0.225),
        "ped", (0.335, 0.235), (0.268, 0.40, 0.25), (0.33, 0.535, 0.06),
        "collar", (0.40, 0.548, 0.01), (0.40, 0.575),
    ], seg=36, mat_fn=ped_mat, fillet_n=3)
    m.add(ped, 38)

    gear = extrude(gear_poly(0.445, 0.50, 20, duty=0.5, slope=0.2), 0.04, mat="mech").xf(rot_x(-90), translate(0, 0.556, 0))
    m.add(gear, 30)

    rivets = ring_of(lambda k: dome(0.021, 0.012, seg=8, rings=2, mat="bolt").xf(rot_z(-90), translate(1.143, 0.624, 0)),
                     blocks, start_deg=9.0)
    m.add(rivets, 60)
    base_bolts = ring_of(lambda k: dome(0.019, 0.011, seg=8, rings=2, mat="bolt").xf(translate(0.4675, 0.133, 0)), 8, 22.5)
    m.add(base_bolts, 60)
    return m


def build_cannon_base() -> Model:
    m = Model("cannon_base")
    # short, stout pedestal: foot, one collar, a shallow waist and the flare under the turntable (0 .. BASE_TOP)
    t = BASE_TOP
    body = lathe([
        "accent", (0.0, 0.0), (0.50, 0.0, 0.012), (0.50, 0.030, 0.008), (0.485, 0.034),
        "joint", (0.485, 0.086, 0.028), (0.40, 0.098),
        "base_b", (0.40, 0.104), (0.432, 0.116, 0.014), (0.432, 0.156, 0.02), (0.36, 0.172),
        "base_a", (0.335, 0.178), (0.29, 0.236, 0.09), (0.325, t - 0.094, 0.035),
        "base_b", (0.372, t - 0.086, 0.008), (0.372, t - 0.066, 0.008),
        "accent", (0.40, t - 0.062), (0.63, t - 0.042), (0.66, t),
    ], seg=BASE_SEG, fillet_n=CANNON_FILLET)
    m.add(body, 38)
    gear = extrude(gear_poly(0.635, 0.69, 28, duty=0.5, slope=0.2), 0.034, mat="accent").xf(rot_x(-90), translate(0, t - 0.022, 0))
    m.add(gear, 30)
    bolts = ring_of(lambda k: dome(0.02, 0.012, seg=8, rings=2, mat="metal").xf(translate(0.445, 0.0915, 0)), 6, 30)
    m.add(bolts, 60)
    return m


def wheel_part() -> Part:
    tyre = lathe([
        "wheel", (0.12, -0.045), (0.20, -0.045), (0.215, -0.055, 0.008), (0.25, -0.055, 0.03),
        (0.25, 0.055, 0.03), (0.215, 0.055, 0.008),
        "wheel_face", (0.20, 0.042, 0.004), (0.115, 0.042),
        "joint", (0.115, 0.070, 0.012), (0.075, 0.094, 0.02),
        "metal", (0.042, 0.097), (0.042, 0.107, 0.004), (0.0, 0.109),
    ], seg=WHEEL_SEG, fillet_n=CANNON_FILLET)
    tyre.smooth(38)
    dots = ring_of(lambda k: dome(0.017, 0.009, seg=8, rings=2, mat="accent").xf(translate(0.158, 0.042, 0)), 5, 0)
    dots.smooth(60)
    return [tyre, dots]


def build_cannon_yaw() -> Model:
    m = Model("cannon_yaw")
    d = DECK_Y
    deck = lathe([
        "deck_a", (0.66, BASE_TOP), (0.70, BASE_TOP), (0.78, d - 0.075, 0.015), (0.78, d + 0.015, 0.03), (0.63, d + 0.015, 0.012),
        (0.62, d),
        "deck_b", (0.47, d),
        "deck_c", (0.425, d),
        "deck_b", (0.0, d),
    ], seg=DECK_SEG, fillet_n=CANNON_FILLET)
    m.add(deck, 38)
    studs = ring_of(lambda k: dome(0.016, 0.009, seg=6, rings=2, mat="accent").xf(rot_z(-90), translate(0.78, d - 0.033, 0)), 16, 11.25)
    m.add(studs, 60)

    sled = rounded_box(0.37, 0.09, 0.62, 0.035, k=2, mat="body2").xf(translate(0, d + 0.045, 0.02))
    m.add(sled, 50)
    bumper = rounded_box(0.22, 0.07, 0.075, 0.03, k=2, mat="joint").xf(translate(0, d + 0.065, 0.335))
    m.add(bumper, 50)
    for sx in (-1, 1):
        m.add(dome(0.016, 0.009, seg=8, rings=2, mat="metal").xf(rot_x(90), translate(sx * 0.065, d + 0.065, 0.3725)), 60)

    # cheeks (side brackets holding the trunnions)
    arc = [(0.105 * math.cos(math.radians(a)), PIVOT_Y + 0.105 * math.sin(math.radians(a))) for a in np.linspace(-25, 205, 15)]
    outline = [(0.20, d + 0.037, 0.03)] + arc + [(-0.21, d + 0.037, 0.03)]
    from meshkit import fillet
    pts, _ = fillet(outline, closed=True, n=3)
    poly = [(-z, y) for (z, y) in pts]
    for sx in (-1, 1):
        cheek = extrude(poly, 0.05, bevel=0.01, mat="body").xf(rot_y(90), translate(sx * 0.24, 0, 0))
        m.add(cheek, 50)
        drum = lathe([(0.06, -0.035), (0.122, -0.035, 0.012), (0.122, 0.035, 0.012), (0.06, 0.035)], seg=16, mat="joint",
                     fillet_n=2).xf(rot_z(-90), translate(sx * 0.24, PIVOT_Y, 0))
        m.add(drum, 38)
        for p in wheel_part():
            w = p.xf(rot_z(-90), translate(0.345, PIVOT_Y, 0))
            if sx < 0:
                w = w.xf(scale(-1, 1, 1))
            w.normals = None
            m.add(w, 38 if p.tri_count > 300 else 60)
    return m


def build_cannon_barrel() -> Model:
    m = Model("cannon_barrel")
    breech = [(0.205 * math.sin(math.radians(a)), -0.12 - 0.255 * math.cos(math.radians(a))) for a in (53, 61, 69, 77, 84)]
    prof = [
        "medal", (0.0, -0.335), (0.086, -0.335),
        "joint", (0.092, -0.348, 0.006), (0.138, -0.348, 0.018), (0.149, -0.300, 0.012),
        "body", *breech, (0.205, -0.12), (0.200, 0.055),
        "ring", (0.219, 0.060, 0.010), (0.219, 0.175, 0.010), (0.193, 0.180),
        "body", (0.168, 0.455),
        "joint", (0.172, 0.462), (0.210, 0.480, 0.022), (0.210, 0.612, 0.028), (0.166, 0.620, 0.010),
        "ring", (0.152, 0.618), (0.141, 0.612, 0.004),
        "bore", (0.141, 0.36), (0.0, 0.36),
    ]
    barrel = lathe(prof, seg=BARREL_SEG, fillet_n=CANNON_FILLET).xf(rot_x(-90))
    m.add(barrel, 38)
    # toy fuse knob on top of the breech
    knob = lathe(["ring", (0.0, -0.01), (0.046, -0.01), (0.046, 0.010, 0.006), (0.034, 0.014),
                  "joint", (0.034, 0.018), (0.038, 0.040, 0.014), (0.022, 0.060, 0.016), (0.0, 0.064)], seg=14, fillet_n=2)
    m.add(knob.xf(translate(0, 0.198, 0.165)), 45)
    # trunnion stubs
    for sx in (-1, 1):
        t = lathe([(0.07, -0.02), (0.07, 0.02)], seg=16, mat="metal").xf(rot_z(-90), translate(sx * 0.20, 0, 0))
        m.add(t, 38)
    return m


EMBLEM_Z = 0.3352


def build_emblems() -> dict[str, Model]:
    out = {}
    # default: toy rivet ring
    studs = Model("emblem_studs")
    studs.add(dome(0.02, 0.011, seg=10, rings=3, mat="emblem").xf(rot_x(90), translate(0, 0, EMBLEM_Z - 0.0005)), 60)
    for k in range(6):
        a = math.radians(90 + 60 * k)
        studs.add(dome(0.011, 0.007, seg=8, rings=2, mat="emblem").xf(
            rot_x(90), translate(0.052 * math.cos(a), 0.052 * math.sin(a), EMBLEM_Z - 0.0005)), 60)
    out["studs"] = studs
    # compass rose (harbor): 4 long + 4 short points, hub
    pts = []
    for k in range(16):
        a = math.radians(90 + 22.5 * k)
        r = 0.074 if k % 4 == 0 else (0.044 if k % 4 == 2 else 0.021)
        pts.append((r * math.cos(a), r * math.sin(a)))
    compass = Model("emblem_compass")
    compass.add(extrude(pts, 0.007, mat="emblem").xf(translate(0, 0, EMBLEM_Z + 0.003)), 30)
    compass.add(dome(0.014, 0.008, seg=10, rings=2, mat="medal").xf(rot_x(90), translate(0, 0, EMBLEM_Z + 0.006)), 60)
    out["compass"] = compass
    # zig-zag spark (alpine): point-symmetric zig plus two small diamonds
    zig = [(-0.014, 0.076), (0.040, 0.010), (0.010, 0.010), (0.014, -0.076), (-0.040, -0.010), (-0.010, -0.010)]
    spark = Model("emblem_zigzag")
    spark.add(extrude(zig, 0.007, mat="emblem").xf(translate(0, 0, EMBLEM_Z + 0.003)), 30)
    for sx, sy in ((0.046, 0.050), (-0.046, -0.050)):
        dia = [(sx, sy + 0.016), (sx - 0.011, sy), (sx, sy - 0.016), (sx + 0.011, sy)]
        spark.add(extrude(dia, 0.007, mat="emblem").xf(translate(0, 0, EMBLEM_Z + 0.003)), 30)
    out["zigzag"] = spark
    return out


def build_ball() -> Model:
    m = Model("ball")
    seg, rings, r = 24, 14, 0.12

    def mat_fn(mat, i, j):
        if i < 2 or i >= rings - 2:
            return "cap"
        if i == 2 or i == rings - 3:
            return "band"
        return "gore_a" if (j // 3) % 2 == 0 else "gore_b"

    m.add(sphere(r, seg=seg, rings=rings, mat_fn=mat_fn).xf(rot_z(28), rot_x(18)), 80)
    return m


# ============================================================================ writers
def write_palette_material(path: str, name: str, skin: dict, slots: list[str], rm: dict, clearcoat: float = 0.35):
    alb, rough, metal, emis = slot_values(skin, slots, rm)
    a_bytes, o_bytes, e_bytes = [], [], []
    has_emission = any(e != "000000" for e in emis)
    for i in range(PAL_W):
        a_bytes += list(hex_rgb(alb[i])) + [255]
        o_bytes += [255, int(round(rough[i] * 255)), int(round(metal[i] * 255)), 255]
        e_bytes += list(hex_rgb(emis[i])) + [255]

    def img(idn, data):
        return (f'[sub_resource type="Image" id="{idn}"]\n'
                'data = {\n'
                f'"data": PackedByteArray({", ".join(str(b) for b in data)}),\n'
                '"format": "RGBA8",\n"height": 1,\n"mipmaps": false,\n'
                f'"width": {PAL_W}\n' '}\n\n'
                f'[sub_resource type="ImageTexture" id="tex_{idn}"]\nimage = SubResource("{idn}")\n\n')

    txt = '[gd_resource type="StandardMaterial3D" format=3]\n\n'
    txt += img("albedo", a_bytes) + img("orm", o_bytes)
    if has_emission:
        txt += img("emission", e_bytes)
    txt += ('[resource]\n'
            f'resource_name = "{name}"\n'
            'albedo_texture = SubResource("tex_albedo")\n'
            'metallic = 1.0\n'
            'metallic_specular = 0.55\n'
            'metallic_texture = SubResource("tex_orm")\n'
            'metallic_texture_channel = 2\n'
            'roughness_texture = SubResource("tex_orm")\n'
            'roughness_texture_channel = 1\n')
    if has_emission:
        txt += ('emission_enabled = true\nemission = Color(0, 0, 0, 1)\nemission_energy_multiplier = 1.0\n'
                'emission_texture = SubResource("tex_emission")\n')
    if clearcoat > 0:
        txt += f'clearcoat_enabled = true\nclearcoat = {clearcoat}\nclearcoat_roughness = 0.25\n'
    txt += 'texture_filter = 0\n'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(txt)


def gd_table(name: str, skins: dict, slots: list[str], rm: dict) -> str:
    lines = [f"const {name}_SLOTS: PackedStringArray = [" + ", ".join(f'"{s}"' for s in slots) + "]", f"const {name} := {{"]
    for sid, skin in skins.items():
        alb, rough, metal, emis = slot_values(skin, slots, rm)
        n = len(slots)
        lines.append(f'\t"{sid}": {{')
        if "emblem_shape" in skin:
            lines.append(f'\t\t"emblem": "{skin["emblem_shape"]}",')
        lines.append('\t\t"albedo": [' + ", ".join(f'"{a}"' for a in alb[:n]) + "],")
        lines.append('\t\t"rough": [' + ", ".join(f"{r:.2f}" for r in rough[:n]) + "],")
        lines.append('\t\t"metal": [' + ", ".join(f"{r:.2f}" for r in metal[:n]) + "],")
        lines.append('\t\t"emission": [' + ", ".join(f'"{a}"' for a in emis[:n]) + "],")
        lines.append("\t},")
    lines.append("}")
    return "\n".join(lines)


def write_gd_palettes():
    txt = ("class_name ToyPalettes\n"
           "## GENERATED by tools/cannon/build_props.py - edit the tables there, not here.\n"
           "## Palette tables for the toy props. Each prop mesh has one surface whose UVs point into a\n"
           f"## {PAL_W}x1 palette texture; a skin is just another palette (materials only, same geometry).\n\n"
           f"const WIDTH := {PAL_W}\n\n")
    txt += gd_table("CANNON", CANNON_SKINS, CANNON_SLOTS, CANNON_RM) + "\n\n"
    txt += gd_table("PLATFORM", PLATFORM_SKINS, PLATFORM_SLOTS, PLATFORM_RM) + "\n\n"
    txt += gd_table("BALL", BALL_VARIANTS, BALL_SLOTS, BALL_RM) + "\n"
    with open(os.path.join(ROOT, "scripts", "cannon", "toy_palettes.gd"), "w") as fh:
        fh.write(txt)


def tscn(ext: list[tuple[str, str, str]], subs: str, nodes: str) -> str:
    out = f"[gd_scene load_steps={len(ext) + subs.count('[sub_resource') + 1} format=3]\n\n"
    for typ, path, idn in ext:
        out += f'[ext_resource type="{typ}" path="{path}" id="{idn}"]\n'
    out += "\n" + subs + nodes
    return out


def f3(v):
    return ", ".join(f"{x:.5g}" for x in v)


def write_scenes():
    os.makedirs(os.path.join(ROOT, "scenes", "platform"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "scenes", "cannon"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "scenes", "projectile"), exist_ok=True)
    # ---- Platform
    ext = [("Script", "res://scripts/cannon/toy_platform.gd", "1"),
           ("ArrayMesh", "res://assets/cannon/meshes/platform.obj", "2"),
           ("Material", "res://assets/cannon/materials/toy_platform.tres", "3")]
    subs = ('[sub_resource type="PhysicsMaterial" id="pm"]\nfriction = 1.0\nbounce = 0.0\n\n'
            '[sub_resource type="CylinderShape3D" id="top"]\nheight = 0.2\nradius = 1.13\n\n'
            '[sub_resource type="CylinderShape3D" id="ped"]\nheight = 0.5\nradius = 0.37\n\n'
            '[sub_resource type="CylinderShape3D" id="base"]\nheight = 0.11\nradius = 0.575\n\n')
    nodes = ('[node name="Platform" type="StaticBody3D"]\ncollision_layer = 1\ncollision_mask = 14\n'
             'physics_material_override = SubResource("pm")\nscript = ExtResource("1")\n\n'
             '[node name="Mesh" type="MeshInstance3D" parent="."]\nmesh = ExtResource("2")\n'
             'surface_material_override/0 = ExtResource("3")\n\n'
             '[node name="TopCollider" type="CollisionShape3D" parent="."]\n'
             'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.7, 0)\nshape = SubResource("top")\n\n'
             '[node name="PedestalCollider" type="CollisionShape3D" parent="."]\n'
             'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.355, 0)\nshape = SubResource("ped")\n\n'
             '[node name="BaseCollider" type="CollisionShape3D" parent="."]\n'
             'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.055, 0)\nshape = SubResource("base")\n')
    open(os.path.join(ROOT, "scenes", "platform", "Platform.tscn"), "w").write(tscn(ext, subs, nodes))

    # ---- Cannon
    ext = [("Script", "res://scripts/cannon/toy_cannon.gd", "1"),
           ("Material", "res://assets/cannon/materials/toy_cannon.tres", "2"),
           ("ArrayMesh", "res://assets/cannon/meshes/cannon_base.obj", "3"),
           ("ArrayMesh", "res://assets/cannon/meshes/cannon_yaw.obj", "4"),
           ("ArrayMesh", "res://assets/cannon/meshes/cannon_barrel.obj", "5"),
           ("ArrayMesh", "res://assets/cannon/meshes/emblem_studs.obj", "6"),
           ("ArrayMesh", "res://assets/cannon/meshes/emblem_compass.obj", "7"),
           ("ArrayMesh", "res://assets/cannon/meshes/emblem_zigzag.obj", "8")]

    def mesh_node(name, parent, mesh_id, extra=""):
        return (f'[node name="{name}" type="MeshInstance3D" parent="{parent}"]\nmesh = ExtResource("{mesh_id}")\n'
                f'surface_material_override/0 = ExtResource("2")\n{extra}\n')

    nodes = ('[node name="Cannon" type="Node3D"]\nscript = ExtResource("1")\n\n'
             '[node name="Base" type="Node3D" parent="."]\n\n'
             + mesh_node("BaseMesh", "Base", "3") +
             '[node name="Yaw" type="Node3D" parent="Base"]\n\n'
             + mesh_node("YawMesh", "Base/Yaw", "4") +
             '[node name="Pitch" type="Node3D" parent="Base/Yaw"]\n'
             f'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {PIVOT_Y}, 0)\n\n'
             '[node name="Barrel" type="Node3D" parent="Base/Yaw/Pitch"]\n\n'
             + mesh_node("BarrelMesh", "Base/Yaw/Pitch/Barrel", "5")
             + mesh_node("EmblemStuds", "Base/Yaw/Pitch/Barrel", "6")
             + mesh_node("EmblemCompass", "Base/Yaw/Pitch/Barrel", "7", "visible = false\n")
             + mesh_node("EmblemZigzag", "Base/Yaw/Pitch/Barrel", "8", "visible = false\n") +
             '[node name="Muzzle" type="Marker3D" parent="Base/Yaw/Pitch/Barrel"]\n'
             f'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, {MUZZLE_Z})\n')
    open(os.path.join(ROOT, "scenes", "cannon", "Cannon.tscn"), "w").write(tscn(ext, "", nodes))

    # ---- Ball
    ext = [("Script", "res://scripts/cannon/toy_ball.gd", "1"),
           ("ArrayMesh", "res://assets/cannon/meshes/ball.obj", "2"),
           ("Material", "res://assets/cannon/materials/toy_ball.tres", "3")]
    nodes = ('[node name="Ball" type="Node3D"]\nscript = ExtResource("1")\n\n'
             '[node name="Mesh" type="MeshInstance3D" parent="."]\nmesh = ExtResource("2")\n'
             'surface_material_override/0 = ExtResource("3")\n')
    open(os.path.join(ROOT, "scenes", "projectile", "Ball.tscn"), "w").write(tscn(ext, "", nodes))


def main():
    report = []
    models = [(build_platform(), PLATFORM_SLOTS), (build_cannon_base(), CANNON_SLOTS), (build_cannon_yaw(), CANNON_SLOTS),
              (build_cannon_barrel(), CANNON_SLOTS), (build_ball(), BALL_SLOTS)]
    for em in build_emblems().values():
        models.append((em, CANNON_SLOTS))
    for model, slots in models:
        tris = model.tri_count
        lo, hi = model.bounds()
        model.write_obj(os.path.join(MESH_DIR, model.name + ".obj"), palette=slots, palette_width=PAL_W,
                        colors={"toy": (0.8, 0.8, 0.8)})
        report.append(f"{model.name:16s} {tris:6d} tris  bounds {np.round(lo, 3)} .. {np.round(hi, 3)}")
    write_palette_material(os.path.join(MAT_DIR, "toy_cannon.tres"), "toy_cannon", CANNON_SKINS["default"], CANNON_SLOTS, CANNON_RM)
    write_palette_material(os.path.join(MAT_DIR, "toy_platform.tres"), "toy_platform", PLATFORM_SKINS["boardwalk"],
                           PLATFORM_SLOTS, PLATFORM_RM)
    write_palette_material(os.path.join(MAT_DIR, "toy_ball.tres"), "toy_ball", BALL_VARIANTS["normal"], BALL_SLOTS, BALL_RM)
    write_gd_palettes()
    write_scenes()
    print("\n".join(report))
    cannon = sum(int(r.split()[1]) for r in report if r.startswith("cannon") or r.startswith("emblem_studs"))
    print(f"cannon total (base+yaw+barrel+default emblem): {cannon} tris")


if __name__ == "__main__":
    main()
