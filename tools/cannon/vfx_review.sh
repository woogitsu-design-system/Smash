#!/usr/bin/env bash
# Contact sheet of one break / splash effect in the real Gameplay scene (cannon lane dev tool).
# usage: tools/cannon/vfx_review.sh <level> <what> <out.png> [frames=2,6,12,20,30,45,62] [crop=150]
#   <what> see tools/cannon/vfx_review.gd (break:glass, crack, crackbreak, splash:0.4, fx:glass:#c81e2e ...)
#   RENDER=gl  -> OpenGL Compatibility (--rendering-method gl_compatibility); default = Vulkan Mobile
#   SYNC=0     -> reuse /tmp/ssbox/vfx as is (no rsync + import)
# Output: <out.png> = row of crops (2x) around the effect, one per frame; <out>_full.png = the whole 540x960
# frame at FULL=<frame> (default: the 2nd listed frame). Raw frames stay in $RAW (default /tmp/ssbox/vfx_raw).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
LEVEL="$1"; WHAT="$2"; OUT="$(realpath -m "$3")"; FRAMES="${4:-2,6,12,20,30,45,62}"; CROP="${5:-150}"
BOX=/tmp/ssbox/vfx; RAW="${RAW:-/tmp/ssbox/vfx_raw}"; mkdir -p "$RAW" "$(dirname "$OUT")"
[[ "${SYNC:-1}" == 1 ]] && "$REPO/tools/sandbox.sh" vfx import >/dev/null
PFX="$RAW/$(basename "${OUT%.png}")"
if [[ "${RENDER:-mobile}" == gl ]]; then DRV=(--rendering-driver opengl3 --rendering-method gl_compatibility); else DRV=(--rendering-driver vulkan --rendering-method mobile); fi
LOG="$PFX.log"
SS_LEVEL="$LEVEL" timeout 600 xvfb-run -a -s "-screen 0 1280x2000x24" godot --path "$BOX" "${DRV[@]}" --fixed-fps 60 \
  --resolution 540x960 -s res://tools/cannon/vfx_review.gd -- "$PFX" "$FRAMES" "$WHAT" >"$LOG" 2>&1 || { tail -20 "$LOG"; exit 1; }
grep -E "^(OpenGL|Vulkan)|VFXBODY|SCRIPT ERROR|ERROR: " "$LOG" | grep -v ALSA | head -8 || true
POS=$(grep -m1 "^VFXPOS" "$LOG" | cut -d' ' -f2,3)
python3 "$REPO/tools/cannon/vfx_sheet.py" "$PFX" "$FRAMES" "$POS" "$CROP" "$OUT" "${FULL:-}" "${LABEL:-$WHAT L$LEVEL ${RENDER:-mobile}}"
