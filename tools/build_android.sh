#!/usr/bin/env bash
# Build a signed debug APK (arm64-v8a) into build/android/SnackSmash.apk.
# Requires: Godot 4.6 + export templates, Android SDK (build-tools 35), JDK 17,
# editor settings pointing at them (see docs/BUILD_MOBILE.md). Release: --release (needs release keystore env vars).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
MODE="--export-debug"; [[ "${1:-}" == "--release" ]] && MODE="--export-release"
BOX=/tmp/ssbox/export
mkdir -p "$BOX"
rsync -a --delete --exclude '.git' --exclude '.godot' --exclude '*.import' --exclude 'build' "$REPO/" "$BOX/" >/dev/null
timeout 900 godot --headless --path "$BOX" --import >/tmp/ssbox/export.import.log 2>&1 || true
mkdir -p "$BOX/build/android" "$REPO/build/android"
timeout 900 godot --headless --path "$BOX" $MODE "Android" build/android/SnackSmash.apk 2>&1 | grep -E "ERROR|WARNING|DONE|Signed" | grep -v ALSA || true
cp "$BOX/build/android/SnackSmash.apk" "$REPO/build/android/SnackSmash.apk"
ls -la "$REPO/build/android/SnackSmash.apk"
