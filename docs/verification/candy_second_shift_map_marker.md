# Second Shift map selection ball

The corrected map displayed the full selection ball beside level 139 throughout the sampled bob. The stock stats pill covered part of the ball in all 64 samples and covered 844 of 959 opaque texture samples at the recorded crest. Level 140 served as the same-row control. [Stock Mobile frames and traces](candy_second_shift_map_marker/stock-mobile.tar.gz) · [Corrected Mobile frames and traces](candy_second_shift_map_marker/corrected-mobile.tar.gz)

| Observation | 139 stock | 139 corrected | 140 stock and corrected |
| --- | ---: | ---: | ---: |
| Draws with opaque pill coverage | 64 of 64 | 0 of 64 | 0 of 64 |
| Covered opaque crest samples | 844 of 959 | 0 of 959 | 0 of 959 |
| Tap displacement from stock, logical pixels | 0 | 0 | 0 |

When the ball's bob would cross the stats pill, the map places it beside the selected medallion and below the pill. In the corrected 139 run, the smallest clearance was 8.001 logical pixels. The ball center stayed at least 23.015 logical pixels closer to 139 than to any other medallion. Both synthetic taps selected their levels, with Replay Level 139 and Play Level 140 visible in the uncropped renders.

All 157 headless menu checks passed, including the portrait canvas, the 139 tap and the full marker envelope on 137–140. The rendering comparison used Godot 4.6 stable on Linux, with Forward Mobile at 540 × 960 and a 1080 × 1920 logical canvas. Stock runtime was `cda6aee926a670b0e9ef343f2d9a0935334559ec`. The corrected run used `1f21533e23b4d6406e0bed816b038a772997ae23`. All three corrected processes exited zero, 1,189 paths were checked, and the isolated profile and settings matched their seed bytes. The archive retains the menu shutdown diagnostics and Xvfb warning.

The first render attempt stopped at the 12-second startup guard, before either selection. Subsequent instrumented runs reached MainMenu after 62.541 seconds on stock and 68.354 seconds on the correction. The pointer and render measurements come from the simulated Linux viewport. [Earlier startup stop](candy_second_shift_map_marker/bootstrap-stop.tar.gz)

| Archive | SHA-256 |
| --- | --- |
| `stock-mobile.tar.gz` | `eb2573d9b46daeaafcfab34c5b467965012bb5dfb00cad52634f3b892f1aef9c` |
| `corrected-mobile.tar.gz` | `33869a8024b9321caca1cdb743f35d1db66c037583ebe668b03e7b06c282103d` |
| `bootstrap-stop.tar.gz` | `8415ffc5c0bbef56a81cc6537f988c79f435ebc06f935c5993d37940bfa9a9b3` |

From a fresh extraction of each archive, run `sha256sum -c SHA256SUMS` and `python3 -B verify_receipts.py` for offline readback.
