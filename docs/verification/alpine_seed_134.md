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

## Fixed openings after shifting the front-right stack

Moving only p03 and its supported p06 by 240 mm outward in X passed the 210- and 1,200-tick strict checks on all 23 bodies. Maximum displacement and tilt were again 2.87 mm and 0.09°, with zero damage or removals. The goal and ammunition stayed at the stock authored values.

| Fixed Normal in a fresh Full world | First projectile report | Ordered new credits |
| --- | --- | --- |
| Raised | p20 at +18 ticks | p20 destroyed |
| Low right | p23 at +9 ticks | p23 destroyed |
| Exact shallow stock word | p23 at +10 ticks | p23 destroyed, p21 fell |

All three runs returned to READY with fourteen rounds. The baseline shallow shot credited p23, p04 and p21 in that order. On the shifted fixture p04 stayed uncredited and the same aim added no new scoring ID. Its five live camera rays selected p10, while the actual ball first reported p23. The raw comparison preserves those two observations separately and records the later body entries. [One-stack change, exact aims and raw comparison](alpine_seed_134/9117-shifted-openings-receipts.tar.gz)

## Independent stock profile after the shift

The shifted fixture returned 3, 5, 8, 10 and 11 credits across the five depth rows in 385 simulations. The original returned 3, 6, 8, 10 and 11 in 316 simulations. Both profiles passed F5 and reached the independently computed ten-credit quota at depth four. The shifted fixture again failed F6's six-to-eight window.

The selected shifted and original rows started with different exact words at every aligned depth. The shifted depth-one row also used a different first word from the shifted depth-four row. The depth-four rows left the same sole eligible survivor p07, with different earlier survivor masks. Each stock row describes its own selected witness. [Exact independent aims, masks and stock F6 rejection](alpine_seed_134/9117-shifted-stock-profile-receipts.tar.gz)

## The new depth-four opener on each layout in Lite

Two fresh worlds used the authored nine-credit goal and the same exact Normal word `bee8fef23fc665523d235325` from the shifted depth-four witness. Their launch vectors matched. Each first reported p04 at +12 ticks, credited its fall at +65 and destroyed p20 at +110. Both returned to READY at +142 ticks with 2/9 and fourteen rounds.

All seven recorded callbacks matched relative to launch. The other 21 bodies had identical opening and final pose records. P03 and p06 stayed live and uncredited, with their between-layout offset matching the authored 240 mm shift. The fixed comparison covers one shot from the newly selected route. [Exact launch, complete ordered callbacks and endpoint poses](alpine_seed_134/9117-shifted-stock-opener-receipts.tar.gz)

## Earlier observer stops

Both previous attempts passed the same strict windows. V2 stopped before creating an observer world because Godot could not infer a Boolean combining dictionary-derived values. V3 loaded both worlds, but a startup gate compared float viewport components to integer Array elements and closed before either shot. The original V4 opening observer uses the stock `Vector2` comparison and independently checks the emitted float components. The earlier attempts preserve their original logs, exits and cleanup. [V2 parser-stop receipt](alpine_seed_134/9117-v2-observer-type-receipts.tar.gz) · [V3 viewport-stop receipt and engine comparison excerpt](alpine_seed_134/9117-v3-viewport-receipts.tar.gz)

The original static build used stock source `736f2638547593f7453d525fcf69819168a678b0`. Its first native openings used `7e58af8401b252595b44ea5d303f4a5b2aa5caf8` and fixture SHA-256 `c4bdeb477fb5bff8b87c36fd74867d6e16c9928d445b233e96bfa5af62915d00`. The shifted measurements used source `6fa3ec7170aaf371bfa6fd2ed5e59f50876ab8be` and shifted fixture SHA-256 `b2bd7e3a9a2f4ff0c6690ff829f91faaca70dd93690761283b5562962edd6f78`. Each archive records its exact source, fixture and raw process evidence.

### Offline readback of the shifted studies

From a fresh outer extraction, use a checkout containing the pinned Git objects. This example reads the fixed-opener archive.

```sh
sha256sum -c SHA256SUMS
mkdir -p frozen
tar -xzf frozen-tape.tar.gz -C frozen --strip-components=1
ss_checkout=/path/to/checkout
ss_manifest=176515a72b527b82a1346afc5a3364fff805ec17ca638f4aed6e4ec64facec4c
ss_raw=evidence
python3 -B frozen/run.py readback --repo "$ss_checkout" \
  --manifest-sha256 "$ss_manifest" --receipts "$ss_raw" > reproduced.json
cmp READBACK.json reproduced.json
```

For the shifted Full openings, extract the embedded tape without `--strip-components=1`, set `ss_raw=receipts` and use digest `5f606f304b00957089cf898623016ee05d9bd00339af100d09114e0f09998e9d`. For the shifted stock profile, keep the extraction command shown, set `ss_raw=receipts` and use digest `148739c6ffcd9a90011151a282c824a00d2ea4b21fd1cb61ea0285b6145a7dfb`.
