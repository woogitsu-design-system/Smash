# Second Shift 121–140 · chapter variety

Published main `194b344b56aaae80799776e70176f5fcc3452679` preserves the chapter's closest structural run at 136–138. The three compact boards have different focal objects, scoring obligations and follow-up aims. This review follows the campaign variety decision by combining the existing structural comparison, recorded lite and full routes, and published Forward Mobile opening views. [Campaign variety decision](../DECISIONS.md) · [Original 121–125 openings](candy_second_shift.md#opening-portraits) · [Original 136–140 gallery](candy_second_shift_136_140_openings.md)

## Drop Shutter and its neighbors

The published Drop Shutter revision moves rear jar p03 40 mm left. The two matched Mobile frames expose more of the jar edge behind the purple shutter. The jar center moves 5.880 px and all 1,125 changed pixels lie inside the jar-and-shutter region. Both strict windows passed at 0.04 mm. The old lite aims now stop at `[2,3]` and the new three-shot proof reaches `[2,3,4]`. The same full-scene aims still give `[1,3,4]`. [Updated 137 pair and replay evidence](candy_137_jar_readability.md)

| Level | Opening and scoring choice | Lite / full credits |
| --- | --- | --- |
| 135 Parcel Press | Five deck pieces, with four required. At least two of three crates must go. Heavy arrives on shot two. | `[1,4]` / `[1,3,4]` |
| 136 Sample Counter | Raised rear-right macaron and two spare targets. Both routes use the same one aim at the rear-right tin. | `[3]` / `[3]` |
| 137 Drop Shutter | Tall left shutter and lower right tray. All four counted products must go, including the partly screened jar. The full route uses the left lane, then two right aims. | `[2,3,4]` / `[1,3,4]` |
| 138 Quality Hold | Two low chocolate shelves and a shield over the right-side gold sample. Clear three of four counted goods and keep the sample. The full route uses center, then high and low on the left. | `[2,3]` / `[1,2,3]` |

The 136→137 structural distance increases from 0.170573 to 0.172656, while 137→138 stays at 0.191183. The adjacent 137 and 138 boards retain two separate support pairs and three-shot full routes. Their published lite lengths, required targets, protection rule and follow-up directions differ. The aim descriptions refer to recorded input positions.

## Other chapter similarities

The rail, courtyard and rack on 126–128 share a two-shot full cadence. The recorded routes switch rail ends, move from center to the courtyard edge, or use two heights at one rack. Levels 127/128 and 132/133 repeat tagged goal cards with different products and load paths. Levels 129 and 134 reuse angled iron with different stock conditions, as the former grants Bounce on a fixed table and the latter turns 45°. The 17-object closing layouts at 130 and 140 use one tall packing stack or seven lower pairs, with four versus five full shots.

Sixteen of 20 lite routes finish in one or two shots. The full routes take one shot on 3 levels, two on 6, three on 8, four on 2 and five on 1. The table and opening images describe the verified solver routes and their authored layouts.

## Offline reproducibility

The readback reconstructs all 190 chapter distances, effective counting sets, and all 40 published aim sequences against canonical archived proofs at float32 precision. It checks the 137 pixel mask directly against the two committed raw Mobile frames. Legacy levels 1–60 percentiles serve as descriptive references for this authored chapter. Twelve adjacent pairs fall below the old adjacent 20th percentile and three fall below the old global 1st percentile. [Audit script and exact metrics](candy_second_shift_variety/readback.tar.gz)

The small archive contains the script, metrics and checksums. The script reads the published source and receipts from a local Git checkout with the pinned objects, using Python and Pillow. Its readback requires no native run. Archive SHA-256 `3bf5aa11f2ff2f247d9402cd757b0927fc715c346a8b33a2b57aadaa70232b90`.
