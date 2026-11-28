#!/usr/bin/env python3
"""Writes 512 px copies of selected UI icons into assets/ui/icons/big/ (same vector art, larger
intrinsic size) so hero art (chest popup, locked world, app splash) stays crisp. Godot imports an
SVG at its width/height, and per-file import settings are not shared between sandboxes, so the
size lives in the file itself.   usage: python3 tools/ui/make_big_icons.py"""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "assets/ui/icons"
DST = SRC / "big"
NAMES = ["chest", "chest_open", "gift", "coin", "star", "lock", "ball", "bolt", "ammo",
         "booster_heavy", "booster_burst", "booster_bounce"]
DST.mkdir(parents=True, exist_ok=True)
for name in NAMES:
    svg = (SRC / f"{name}.svg").read_text()
    svg = re.sub(r'width="128" height="128"', 'width="512" height="512"', svg, count=1)
    (DST / f"{name}.svg").write_text(svg)
    print("wrote", DST / f"{name}.svg")
