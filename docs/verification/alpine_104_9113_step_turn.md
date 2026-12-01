# Fixed and 45° stepped Alpine 104/9113

The archived five-shot full-scene route earned three stars on the fixed board. With a 45° turn between shots, the same aims fired but reached only 10 of the required 16 removals. A separate bounded search on the stepped board found a four-shot route, which earned three stars in an independent exact replay.

A follow-up tested two fixed swaps of the middle aims on the stepped four-shot route. [Shot-order comparison](alpine_104_9113_shot_order.md)

## Fixed comparison

A is the earlier calibrated 104/9113 lab fixture. B adds only `platform.turn_step_degrees: 45`. Both retain 32 bodies, 17 counted products, quota 16, 12 base rounds and six- and nine-shot limits for three and two stars. Both start with the same archived five aims. Their exact first point has binary32 XYZ words `3a5c3901402ffa3dbee56c50` in network byte order. [Earlier full-scene evidence and exact aims](generator_seed104_full.md)

| Full-scene arm, HUD off | Strict 210 / 1,200 ticks | Fired aims | Counted prefixes | Result |
| --- | ---: | ---: | --- | --- |
| A · fixed | 4.54 / 4.54 mm | 5 | `[5,8,9,13,16]` | 3★, archived parity |
| B · stepped 45° | 4.54 / 4.54 mm | 5 | `[5,9,9,10,10]` | Below quota |

All four no-shot checks passed with maximum tilt 0.14°, READY, zero removals and zero damage. For the fixed replays, the first removal count matched and the first difference appeared at the second prefix. The stock driver starts a fresh scene for each prefix. A stepped prefix can include a turn before READY, so these counts describe the complete prefix endpoint. They give no separate account of contacts or the instant before rotation.

## Conditional search on the stepped board

A's archived parity and B's completed miss opened the predeclared B-only search. One stock full-scene call used beam width one, a center aim per body, zero jitter and a six-shot three-star ceiling. It found a four-aim proof in **73 simulations**. A separate stock replay fired all four aims and counted `[7,10,15,16]` for three stars. Its first aim was different, with binary32 XYZ words `3effe20c400d6d0ebee6a842`. Its proof SHA-256 is `812b4f750b1f7d5cb27c434424819a87587b9329379dd0189637197046ed60c9`.

The new route establishes one exact win on the stepped fixture. Its length and opening count cannot be compared as rotation effects against the archived fixed route because the aims differ. The measurements cover one board and two full-scene platform settings, with no F9, device or campaign result. All eight native stages exited zero. The search and replay logs retain stock shutdown diagnostics.

## Evidence and repeat

Native source was migrated `main` at `4ae66929fbc59a869443dd970c95a0236c228bb8`, tree `1f36378bff1dd6a47469561a698f82e0ef8dcc87`. The runs used Linux Godot `4.6.stable.official.89cea1439`, binary SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`, fixed 60 FPS and separate XDG roots. The original freeze SHA-256 is `b2c5f7fb9cb4cd94c3b63532d944dadd33b2a6130af16229e69d1ed62fa88c00`. The terminal receipt has SHA-256 `e96f1284d5d7b2b5f3358528398d25b8ce6b50fff3242c87909a2ca66fcbffe7`. The archive contains the exact logs, fixtures and proofs. Its `provenance/` directory retains the original manifests and lists the paths normalized for publication. [Evidence archive](alpine_104_9113_step_turn/receipts.tar.gz)

Verify and unpack from the repository root.

```bash
set -euo pipefail
bundle=docs/verification/alpine_104_9113_step_turn/receipts.tar.gz
printf '%s  %s\n' 80672568fbe1c3892869a572ad2c15ff70cdac91e7c1b7cb8f91c152c59bb0e0 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c freeze.sha256)
```

For a native repeat, use the pinned checkout and engine in a fresh private imported project with no lab or campaign shadows for ID 9113. Install `A.json` or `B.json` as `tests/gameplay/levels/level_9113.json`. Run the stock checks with `LAB_STRICT_SETTLE=1` and `LAB_LONG_SETTLE=0` or `1`, `--headless --path "$box" --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 9113`. Clear inherited lab and solver overrides, then use a separate process and XDG tree per stage. After all four passes, set `SOLVE_REAL=1` for the fixed replay on each arm.

```sh
SOLVE_REAL=1 "$godot" --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- 9113 "$archive/fixed-proof.json"
```

In the B sandbox, substituting `"$archive/solution_9113.json"` repeats the independent check of the found proof. To reproduce the conditional search itself, use the same B fixture and stock `slow_solvability.gd -- 9113 9113 "$fresh_proof_dir"`. The frozen plan and launcher in the archive record the exact solver environment and gate order.
