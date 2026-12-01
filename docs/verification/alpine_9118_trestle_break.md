# Stability and exact routes for Alpine Trestle Break

The hand-authored lab board 9118 passed both strict stability checks. Separate lite and full-scene searches each found a two-shot route, and both routes earned three stars in independent exact replays. Both opened toward the same foreground ice cube and counted six removals.

A new layout tested independent ice groups. The camera comparison shows the opening below the original span. [Ice Switchbacks](alpine_9115_ice_switchbacks.md) · [Forward Mobile opening capture](alpine_authored_opening_visual_review.md)

## Layout and measured routes

The board has 11 bodies, ten counted ice targets and an authored quota of nine. Two ice pillars support a transverse beam with two ice cubes and a noncounting cookie box above it. Five other counted ice pieces rest separately on the deck. The board grants 11 ordinary rounds and has star limits of five and eight shots. The strict 210- and 1,200-tick checks each ended READY at **0.13 mm** maximum displacement, with zero damage and zero removals. [Related lowered ice bench and span designs](../agents/gameplay.md#alpine-return-111115)

| Mode | Bounded search | Exact opening aim (XYZ, rounded for display) | Exact replay counts | Result |
| --- | --- | --- | --- | --- |
| Lite | Beam 3, five aim points per eligible body, 110 simulations | `(−0.42, 1.00, 0.64)` | `[6,10]` | Three stars |
| Full scene, HUD off | Beam 1, center aims, 18 simulations | `(−0.30, 1.00, 0.64)` | `[6,9]` | Three stars |

The full opening aim is at the authored center of front-left cube `p08` to display precision. The lite opening is 0.12 m left at the same height and depth. The repeated foreground choice concerns the two stored aim points. The stock driver records prefix counts, so the first contacted body and the collapse sequence remain unmeasured. The proposed pillar-first opening remains a separate hypothesis.

These are manual stability and solvability results with the authored quota. Six opening removals exceed 65% of that quota. Generator F5 and F6 use a separate bounded removal profile and calibration, which were outside this run. [Generator gate definitions](../research/levels_1000.md#43-automatic-filters)

## Evidence and repeat

The six measured stages used `4c4654980b149cb610eabd3a9b7200b6b0debf0e`, tree `8d7be0dcfc00d705b9373236026b755b0fba51e5`, and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. Each stage used a separate process and fresh XDG paths. The lite solve recorded a Jolt job-limit warning, and the solve and replay logs contain shutdown resource diagnostics. All six stages exited zero. The fixture and private imported project were removed.

The bundle includes the exact fixture, authored recipe, frozen method, six stage logs, and both exact aim proofs. Its `REPRODUCE.md` has portable import and run commands. Verify and unpack from the repository root into a writable temporary directory. [Evidence archive](alpine_9118_trestle_break/receipts.tar.gz)

```bash
set -euo pipefail
bundle=docs/verification/alpine_9118_trestle_break/receipts.tar.gz
printf '%s  %s\n' 6e6908469c05a34f2d9fc1601270d8e3ca8dccfcc59820a76b8bf640686e589d "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS && python3 -B verify.py)
```
