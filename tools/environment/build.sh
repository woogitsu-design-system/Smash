#!/usr/bin/env bash
# Full environment pipeline: python generators -> sandbox Godot builder -> copy baked results back to the repo.
# usage: tools/environment/build.sh boardwalk [harbor alpine]      (SKIP_GEN=1 to reuse _build)
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO"
WORLDS=("$@"); [[ ${#WORLDS[@]} -eq 0 ]] && WORLDS=(boardwalk)
if [[ "${SKIP_GEN:-0}" != 1 ]]; then
  python3 tools/environment/gen_textures.py
  for w in "${WORLDS[@]}"; do python3 "tools/environment/gen_$w.py"; done
fi
# "render" (not headless "run"): the headless dummy RenderingServer drops MultiMesh instance buffers
tools/sandbox.sh environment render -s res://tools/environment/build_world.gd -- "${WORLDS[@]}"
BOX=/tmp/ssbox/environment
mkdir -p assets/environment scenes/world
rsync -a "$BOX/assets/environment/" assets/environment/
for w in "${WORLDS[@]}"; do rsync -a --include '*.tscn' --exclude '*' "$BOX/scenes/world/$w/" "scenes/world/$w/"; done
echo "build done: ${WORLDS[*]}"
