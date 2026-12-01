# Paired support relocation on Alpine 123/9105

Moving two targets off the right mast prevented the previously witnessed three-shot route from reaching nine. A fresh stock lite profile still reached nine on shot three and failed F6. Both moved targets fell on the first shot of the fixed replay, contradicting the preregistered survival prediction. [Original shifted-crate experiment](alpine_123_127_f5_perturbations.md) · [Exact control route](alpine_123_9105_f6_route.md)

A further trial moved the same pair farther left. Both fixed openings cleared it, and the fresh stock profile crossed quota on shot two. [Left-flank comparison](alpine_123_9105_flank_support.md)

## Authored change

The control is shifted-crate fixture B, SHA-256 `bb02c55763ad93b46bd319b4998bebf439e0b707ba03308e65ace974f11c2741`. The candidate moves the juice carton `p06` and the ice cube `p09` from X/Z `(0.633, 0.04)` to `(−0.250, 0.77)`. The carton moves down 0.34 m onto the deck and the cube follows it, still supported by the carton. The candidate SHA-256 is `77628fe2b11aafc039dd8aa3a86fbb99671eb828231767cee118f7cb1a9ae38f`. Both fixtures count `p01`–`p10` and have the shifted foreground crate `p10` at X 0.33 m.

The candidate passed static placement and support checks. Projected minimum target visibility was 0.738. The nearest recent, chapter and campaign distances were 0.376, 0.355 and 0.365, above their respective stock thresholds of 0.365, 0.278 and 0.233. Both strict stability windows passed at 1.76 mm maximum displacement and 0.05° maximum tilt, with zero damaged or removed and READY. These checks ran on the committed runtime at `8d3bfc003ef07a0cbe3924cb8247521c7d3b4a35` with Godot `4.6.stable.official.89cea1439`, Jolt and fixed 60 FPS.

| Fixture | Strict settle at 210 / 1,200 ticks | Fixed-aim replay | Fresh stock profile | Computed quota / first crossing |
| --- | --- | --- | --- | --- |
| Shifted-crate control | 1.76 / 1.76 mm, archived | `[4,8,10]`, prior exact replay | `[4,8,10]`, archived | 9 / shot 3 |
| Paired relocation | 1.76 / 1.76 mm | `[5,7,7]` | `[5,7,9,10]`, 275 simulations | 9 / shot 3 |

## Fixed aims and fresh profile

The planned prediction required both moved targets to survive three shots and the fixed route to count at most eight. Both moved pieces left the platform on shot one. The observer reported projectile contact with `p06` among the two moved pieces. The final aim reported contact with `p10` and made no removal. The three remaining targets at depth three were `p02`, `p04` and `p10`. The count prediction held and the predicted survival mechanism failed.

The fresh stock profile used beam width two, three aim points per eligible body and a six-shot horizon. It reached nine on shot three through its own aim search. The opening increased from four to five and stayed below the 65% F5 limit at quota nine. The first crossing remained outside the F6 window of shots four through six. The benchmark stopped at F6 before calibration and solver replay.

## Evidence

The first launcher imported the pinned private project, then failed before F4 because its transport omitted the stock subprocess `STDOUT` constant. The corrected transport exposed that constant, reimported a fresh private project and completed the frozen trial. The native stock profile logged a Jolt job-limit warning and exited zero. The terminal receipt records fixture removal and a second verification of all 1,146 scoped Git blobs. The archive retains the exact recipes and fixtures, native logs, the failed transport and the corrected run. [Receipt archive](alpine_123_9105_paired_support/receipts.tar.gz)

Verify and unpack from the repository root with a writable temporary directory.

```bash
set -euo pipefail
bundle=docs/verification/alpine_123_9105_paired_support/receipts.tar.gz
printf '%s  %s\n' cb88bf2c781e804e807d76aba7a514918f066703977171e233b36d16c0002806 "$bundle" | sha256sum -c -
out=$(mktemp -d)
tar -xzf "$bundle" -C "$out"
(cd "$out" && sha256sum -c RECEIPT_SHA256SUMS)
```

For a native repeat, use a fresh private import of the pinned runtime and install `replay-inputs/C.json` as `tests/gameplay/levels/level_9105.json`. Run strict `test_stability.gd` at 210 and 1,200 ticks. Run the archived `replay-inputs/replay.gd` once for each literal prefix in `replay-inputs/freeze.json`, passing each aim word as its own argument after `--`. Run the stock `removal_profile.gd -- 9105 9105 6` with `SOLVE_BEAM=2` and `SOLVE_OFFSETS=3`. Use the pinned Godot build at fixed 60 FPS and a fresh XDG state for each call. The archived host launchers record the original scratch paths.
