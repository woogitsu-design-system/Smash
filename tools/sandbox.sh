#!/usr/bin/env bash
# Run Godot against a private copy of the repo so parallel agents never share a .godot cache.
# usage:
#   tools/sandbox.sh <name> import                      # sync + import only
#   tools/sandbox.sh <name> run  [godot args...]        # sync + import + run headless (no rendering)
#   tools/sandbox.sh <name> render [godot args...]      # sync + import + run with Vulkan(lavapipe) under Xvfb
#   tools/sandbox.sh <name> shot <scene.tscn> <out.png> [frames=90] [WxH=540x960]
# The copy lives in /tmp/ssbox/<name>; res:// paths are identical to the repo.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
NAME="$1"; shift; MODE="${1:-import}"; shift || true
BOX="/tmp/ssbox/$NAME"
mkdir -p "$BOX"
rsync -a --delete --exclude '.git' --exclude '.godot' --exclude '*.import' "$REPO/" "$BOX/" >/dev/null
# keep per-box import files (they are regenerated); remove stale ones for deleted assets is handled by godot
timeout 600 godot --headless --path "$BOX" --import >/tmp/ssbox/$NAME.import.log 2>&1 || { echo "IMPORT FAILED (see /tmp/ssbox/$NAME.import.log)"; tail -30 /tmp/ssbox/$NAME.import.log; exit 1; }
grep -E "ERROR|SCRIPT ERROR|Parse Error" /tmp/ssbox/$NAME.import.log | grep -v "ALSA" | head -20 || true
filter() { grep -vE "^ALSA lib|audio_driver_alsa|All audio drivers failed|servers/audio/audio_server|init_output_device" || true; }
case "$MODE" in
  import) echo "imported into $BOX";;
  run) timeout 900 godot --headless --path "$BOX" "$@" 2>&1 | filter;;
  render) timeout 900 xvfb-run -a -s "-screen 0 1280x2000x24" godot --path "$BOX" --rendering-driver vulkan --rendering-method "${RENDER_METHOD:-mobile}" "$@" 2>&1 | filter;;
  shot)
    SCENE="$1"; OUT="$(realpath -m "$2")"; FRAMES="${3:-90}"; RES="${4:-540x960}"
    timeout 600 xvfb-run -a -s "-screen 0 1280x2000x24" godot --path "$BOX" --rendering-driver vulkan --rendering-method "${RENDER_METHOD:-mobile}" --resolution "$RES" -s res://tools/shot.gd -- "$SCENE" "$OUT" "$FRAMES" 2>&1 | filter
    echo "saved $OUT";;
  *) echo "unknown mode $MODE"; exit 2;;
esac
