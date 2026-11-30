#!/usr/bin/env bash
# Build a signed APK (arm64-v8a) into build/android/SnackSmash.apk.
# Requires Godot 4.6 and export templates, Android SDK, JDK 17, Python 3,
# and Godot editor settings for Android. Release mode needs release signing credentials.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
MODE="--export-debug"
[[ "${1:-}" == "--release" ]] && MODE="--export-release"

BOX="$(mktemp -d "${TMPDIR:-/tmp}/snack-smash-export.XXXXXX")"
staged=""
cleanup() {
    if [[ -n "$staged" ]]; then
        rm -f -- "$staged"
    fi
    rm -rf -- "$BOX"
}
trap cleanup EXIT

rsync -a --exclude '.git' --exclude '.godot' --exclude '*.import' --exclude 'build' "$REPO/" "$BOX/"
if ! timeout 900 godot --headless --path "$BOX" --import >"$BOX/import.log" 2>&1; then
    tail -30 "$BOX/import.log" >&2
    exit 1
fi
if grep -E "SCRIPT ERROR|Parse Error" "$BOX/import.log" >&2; then
    exit 1
fi

output="build/android/SnackSmash.apk"
mkdir -p "$BOX/build/android"
if ! timeout 900 godot --headless --path "$BOX" "$MODE" "Android" "$output" >"$BOX/export.log" 2>&1; then
    tail -30 "$BOX/export.log" >&2
    exit 1
fi
tail -15 "$BOX/export.log"
python3 "$BOX/tools/ci/check_android_apk.py" "$BOX/$output" --repo "$REPO"

mkdir -p "$REPO/build/android"
staged="$(mktemp "$REPO/build/android/.SnackSmash.XXXXXX")"
cp "$BOX/$output" "$staged"
python3 - "$staged" "$REPO/$output" <<'PY'
import os
import sys

os.replace(sys.argv[1], sys.argv[2])
PY
staged=""
ls -lh "$REPO/$output"
