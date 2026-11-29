#!/usr/bin/env bash
# Render the real Gameplay scene for one level (Mobile renderer, lavapipe) through the sandbox.
# usage: tools/gameplay/render_level.sh <level> <out.png> [WxH=540x960] [mode=idle|aim|fire] [extra_frames,out2.png]
#   fire: SS_TARGET="x,y,z" picks the target (default: middle of the tower), "x,y,z;x,y,z" fires a sequence
#   (each next shot when the previous one has resolved); the first PNG is taken
#   right at the shot, the optional second one <extra_frames> later.
set -euo pipefail
cd "$(dirname "$0")/../.."
LEVEL="$1"; OUT="$(realpath -m "$2")"; RES="${3:-540x960}"; MODE="${4:-idle}"; EXTRA="${5:-}"
export SS_LEVEL="$LEVEL"
case "$MODE" in
  aim) export SHOT_CALL=debug_aim;;
  fire) export SHOT_CALL=debug_fire;;
esac
[[ -n "$EXTRA" ]] && export SHOT_EXTRA="$EXTRA"
tools/sandbox.sh "${SS_BOX:-gameplay}" render --fixed-fps 60 --resolution "$RES" -s res://tools/shot.gd -- res://scenes/gameplay/Gameplay.tscn "$OUT" "${FRAMES:-70}" 2>&1 | grep -vE "ETC2|^$|Godot Engine|Vulkan|status < 0|^ +at: |GDScript backtrace|^ +\[[0-9]+\] " || true
echo "saved $OUT"
