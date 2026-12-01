# Pre-cracking the front crate on Alpine 41/9102

On this lab fixture, pre-cracking the front crate changed the outcome of two shots at the same exact aim. The treatment cleared the crate on shot one. Shot two first reported contact with `p02` and brought the ice count to three, earning three stars. The control cleared the crate on shot two and had no credited removals when it returned to READY.

## Fixed inputs and measured outcomes

The control is the selected crate fixture from the earlier 41/9102 check. The treatment adds `cracked: true` to `p14`, a small wooden crate. All other decoded fixture values match. Both boards have 22 products, a goal of three counted ice pieces, 11 ordinary rounds and a five-shot three-star limit. The two-shot proof repeats the exact binary32 point from the previous original-aim check. Both aims fired in each arm. [Prior one-shot check](alpine_9102_crate_original_aim_contact.md)

| Fixture | First reported contact, shots 1 and 2 | `p14` destroyed | Counted ice after shots 1 and 2 | End state |
| --- | --- | ---: | --- | --- |
| Control | `p14`, `p14` | 2 | `[0,0]` | READY, 9 rounds left |
| Pre-cracked | `p14`, `p02` | 1 | `[0,3]` | VICTORY, 3★, 9 rounds left |

Both first shots reported `p14` at the same position, nine physics frames after launch. The control dented it and kept it live at the first READY, matching the prior one-shot observation. In the treatment it was already gone at the first READY. Shot two credited `p02`, `p01` and `p10` in the treatment. These observations meet the predeclared exposure criterion. Contact here is the first reported projectile callback. The trace does not establish a complete collision chain.

All four strict F4 checks passed at **9.95 mm** maximum endpoint displacement, with READY and zero removals or damage reported by the stability runner. The treatment starts with its authored cracked state, which the replay observer records separately. The 210- and 1,200-tick checks preceded the two full-scene replays. The replays used the base cannon with the HUD disabled. Every native process exited zero. The two replay logs include shutdown resource diagnostics.

This is one fixed two-shot lane per arm on Linux. It leaves alternate aims, generator gates beyond F4, and physical-device behavior unmeasured.

## Verify and reproduce

The run used source `af669acb8e76e978913f8dbee1639d8034bb56c0`, whose Git tree `b52f39619b481781e50b2eceb436869e3d8df44d` matches merged revision `85c2ba85f87da098f4fa4f459ecc8130a3be0f3f`. The engine was Linux Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS, binary SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`.

The archive contains both fixtures, the original and duplicated aim files, the frozen `plan.md` and `freeze.sha256`, the observer, all native logs and exits, and `terminal.json`. The original `SHA256SUMS` has SHA-256 `5f02dcb234040c9d73cc5df9febd1cb9dc0bd208ab2aa513ebbf8fa38ce85bb9`. The terminal receipt has SHA-256 `188648a513edbbb3817a53bcb88a7bf574fe9b2ec90cbe2a2adb90a67f3edfbe`. [Evidence archive](alpine_9102_crate_precracked/receipts.tar.gz)

Check and unpack the archive from the repository root.

```bash
set -euo pipefail
bundle=docs/verification/alpine_9102_crate_precracked/receipts.tar.gz
printf '%s  %s\n' 6a68fdbd6e4fe1dd3af8920498ecaf64d79a238fda60be10e244f76b660e0ed1 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c freeze.sha256)
```

For a native repeat, use a fresh private imported project at either exact revision above without lab or campaign shadows for ID 9102, a clean environment with no solver or lab overrides, and a fresh XDG tree per invocation. Resolve `godot`, `box` and a fresh `out` to absolute paths. Import the private project first with `"$godot" --headless --path "$box" --import`. Then run the stages in the same order and retain the output and exit from each process.

```bash
set -euo pipefail
fixture="$box/tests/gameplay/levels/level_9102.json"
for path in "$fixture" "$box/data/levels/level_9102.json" "$box/data/level_9102.json"; do
  test ! -e "$path" && test ! -L "$path" || exit 1
done
trap 'if test -f "$fixture"; then mv "$fixture" "$out/last-installed.json"; fi' EXIT
native() (
  label=$1
  shift
  xdg=$(mktemp -d "$out/$label-xdg.XXXXXXXX")
  export XDG_DATA_HOME="$xdg/data" XDG_CONFIG_HOME="$xdg/config" XDG_CACHE_HOME="$xdg/cache"
  status=0
  "$godot" --headless --path "$box" --fixed-fps 60 "$@" >"$out/$label.log" 2>&1 || status=$?
  printf '%s\n' "$status" >"$out/$label.exit"
  exit "$status"
)
for arm in control cracked; do
  cp "$archive/$arm.json" "$fixture"
  LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=0 native "$arm-short" -s res://tests/gameplay/test_stability.gd -- 9102
  LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 native "$arm-long" -s res://tests/gameplay/test_stability.gd -- 9102
done
for arm in control cracked; do
  cp "$archive/$arm.json" "$fixture"
  native "$arm-replay" -s "$archive/trace.gd" -- "$arm" "$archive/two-aims.json"
done
```

Compare each stock stability verdict and `SCREEN_TRACE` record with the archived results, including the actual launches, first reported product IDs, crate state at READY, credited IDs and terminal stars. The driver validates the installed lab fixture and proof hashes before and after each replay.
