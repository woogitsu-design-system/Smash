#!/usr/bin/env bash
# Run with Godot 4.6, Pillow, numpy, rsync, Xvfb and a Vulkan ICD.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
box="$(mktemp -d)"
trap 'rm -rf "$box"' EXIT
rsync -a --exclude .git --exclude .godot --exclude tools/products/build "$repo/" "$box/"
image="$(realpath -m "${1:-$box/overflow.png}")"
cd "$box"
python3 tests/products/atlas_boundary.py
python3 tests/products/atlas_fixture.py --only overflow_fixture
touch tools/products/build/.gdignore
godot --headless --path . --import > "$box/import.log" 2>&1
godot --headless --path . -s res://tools/products/build_products.gd
godot --headless --path . -s res://tests/products/test_catalog.gd
timeout 180 xvfb-run -a godot --path . --rendering-method mobile --audio-driver Dummy --resolution 320x320 \
  -s res://tests/products/render_atlas_fixture.gd -- "$image"
wc -c assets/products/products_{albedo,mask}_2.res
