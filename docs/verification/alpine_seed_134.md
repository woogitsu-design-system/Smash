# Alpine seed 134 · contact and scoring on different supports

Stock Spread produced 20 static layouts from 4,988 base draws plus 313 Spread proposals. The first rejection counts were F1 layout 3,690/4,988, F2 visibility 835/1,298 and F3 novelty 443/463. Spread attempted ten slots, changed five and kept five base layouts. Ten slots were unattempted. The native comparison below measures only the unchanged 134/9117 fixture.

## Two fixed Normal openings on 9117

The layout has 23 bodies and 11 eligible products across eight authored support components. Its 75% goal requires nine credits. The 210- and 1,200-tick strict windows passed at 2.87 mm maximum displacement and 0.09° maximum tilt, with zero removals or damage. The two fresh Full HUD worlds started with identical captured poses, `0/9` and 15 rounds. All five camera rays for each fixed word selected its named product. Both live overlap guards named p20 first at 283 ms in the raised arm and p23 first at 149 ms in the low arm, with zero padded world overlaps through each predicted entry.

| Full arm | Exact big-endian float32 XYZ | Observed sequence | Settled result |
| --- | --- | --- | --- |
| Raised p20 | `bf0000004049999abf2b851f` | Launch f24. At f42 the callbacks reported p20 entry, tracker credit with `destroyed:true`, p20 destruction, and the projectile first contact with p20. | READY f78 at 1/9, with 14 rounds. |
| Low-right p23 | `3f28f5c33f7851ec3f0ccccd` | Launch f102. At f111 the same callback sequence named p23. A static non-product entry followed at f115 and a p03 entry at f126. | READY f157 at 1/9, with 14 rounds. |

Only p20 scored in the raised arm. In the low-right arm p03 moved 79.969 mm and its supported p06 moved 15.366 mm. Both remained undamaged and uncredited. The low shot physically reached another support component but earned only p23's credit. The unimpeded model exposed the later p03 lane. The native callbacks established when p03 was reached and showed that contact did not transfer scoring. The study ends at the first READY in each world and leaves target depth seven and the stock computed quota unmeasured. [Exact inputs, poses, native events and receipts](alpine_seed_134/9117-openings-receipts.tar.gz)

## Stock removal profile on the same fixture

The stock profile searched with an all-11 runtime objective and returned 3, 6, 8, 10 and 11 credits across the five depth rows. It stopped on the all-11 win after 316 simulations. Each independently selected longer row shared the entire previous row's queued aim prefix. All five survivor masks reconciled with the tracker totals.

Calibration sampled the last available row and computed a quota of ten. The opening's three credits passed F5. The first ten-credit row was depth four, below the window of six to eight around target seven, so the fixture failed F6. The first profile row at or above the separately authored quota of nine was also depth four. Those rows use the stock profile objective. A separate fixed replay uses the authored goal below. [Exact words, survivor masks and raw profile receipts](alpine_seed_134/9117-stock-profile-receipts.tar.gz)

## The same four words with the authored goal

Two fresh headless worlds used the original 75% objective, nine of eleven eligible products and 15 rounds. All four exact Normal launch origins and velocity words matched between modes. Each route won three stars after four shots with eleven rounds left.

| Mode | Cumulative credits | First reported products | Eligible products left uncredited |
| --- | --- | --- | --- |
| Lite | 3, 6, 8, 10 | p23, p15, p07, p07 | p07 |
| Full | 3, 5, 7, 9 | p23, p15, p07, p05 | p07, p22 |

P22 was the sole difference between the cumulative credit masks from shot two onward. Lite matched the stock profile's four recorded credit counts. Full reached the separate authored quota with one fewer credit. The run preserves the starting pose differences, contact and tracker streams, and each actual shot-to-boundary interval. [Exact inputs, per-mode masks and raw verdicts](alpine_seed_134/9117-authored-transfer-receipts.tar.gz)

## Earlier observer stops

Both previous attempts passed the same strict windows. V2 stopped before creating an observer world because Godot could not infer a Boolean combining dictionary-derived values. V3 loaded both worlds, but a startup gate compared float viewport components to integer Array elements and closed before either shot. The V4 result above uses the stock `Vector2` comparison and independently checks the emitted float components. The earlier attempts preserve their original logs, exits and cleanup. [V2 parser-stop receipt](alpine_seed_134/9117-v2-observer-type-receipts.tar.gz) · [V3 viewport-stop receipt and engine comparison excerpt](alpine_seed_134/9117-v3-viewport-receipts.tar.gz)

Static stock source `736f2638547593f7453d525fcf69819168a678b0`. Native stock source `7e58af8401b252595b44ea5d303f4a5b2aa5caf8`. Fixture SHA-256 `c4bdeb477fb5bff8b87c36fd74867d6e16c9928d445b233e96bfa5af62915d00`. V4 checked 1,189 scoped stock paths before and after the private overlay and released both worlds and the private runtime. The archives contain their exact runnable tapes, raw process receipts and offline readback commands.
