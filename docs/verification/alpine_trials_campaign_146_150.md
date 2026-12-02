# Alpine Trials 146–150

Alpine Trials now spans 141–150 on the eighth map page. The five added levels use the existing Alpine scene. Each has a three-star route with Normal ammunition. The earlier 145 level files are byte-identical to the previous campaign. Their plan, index and solution rows are exact matches.

| Level | Goal | Exact Lite 3★ shots | Final-ID Full prefixes |
| --- | --- | ---: | --- |
| 146 · Clear Corner | Remove two cartons and keep the marked jar | 2 | 1 → 2 |
| 147 · Side Lanes | Clear five of six targets across two lanes | 3 | 2 → 4 → 5 from either side |
| 148 · Bottle Before Box | Clear all four grounded targets | 2 | 3 → 4 |
| 149 · Quarter-turn Shield | Clear three targets across the quarter turn and protect the jar | 2 | 2 → 3 |
| 150 · Bottle Terraces | Clear all five bottles from the terraces | 3 | 2 → 4 → 5 |

All five passed both the 210- and 1,200-tick strict windows. The Full routes above ran the stock HUD-disabled replay and provide counts and three-star verdicts at the final level IDs. The separate Full HUD experiments measured the named contacts and item states. On 147 they found a shared four-credit prefix and two different final masks. On 148 they measured a 1/4 bottle opening and a 2/4 box opening that credited other items. On 149 they measured a successful retarget and a repeat of the old aim that lost the protected jar. [Exact measured branch inputs and receipts](alpine_146_150_branches.md)

No authored layout had the same product and placement signature, including reflection along X, as another level in the campaign. The closest new-to-recent comparison was 149 and 141 at 0.090 on the stock shape metric. Level 141 opens an approach on a fixed table. Level 149 rotates between shots and changes which item the old aim reaches. The pairwise distances within the new five were 0.198–0.403. [Fixture hashes and diversity audit](alpine_146_150_branches/variety-receipts.tar.gz)

The 147 level design text now describes the two sides of the measured four-credit opening and the choice of final target. The 149 text and layout status describe the verified campaign version. Their runtime layout, rules and ammunition match the corresponding measured lab fixtures.

## Integrated Godot checks

The private release import used Godot 4.6 stable `89cea1439` and 1,199 scoped project paths. The replay of the five new routes produced these native Lite content hashes.

| Level | Lite content hash |
| --- | --- |
| 146 | `c22d265770a3028d` |
| 147 | `e1507ce1e3874e00` |
| 148 | `5d06345093ba2060` |
| 149 | `7bac570822885368` |
| 150 | `0c141eaf17c1fc28` |

After those stamps, the complete stock Lite replay earned 150 three-star wins in 736 Normal shots. The stock replay summary reports zero skipped levels, stale hashes or failures. Native physics was `a143328fb2b1068f`. The two strict checks and six exact Full routes are in the same private integration receipt.


The stock suite passed all 16 groups, including 75 unit tests with 753 assertions and 197 menu checks. The old 140 save still opened level 141 on Alpine Trials. A separate save capped at 145 selected playable 146 on the same page. Its first five nodes showed DONE, 146 was current and 147–150 were locked. The progression tests also confirmed the saved results and economy state survive replaying 145, and that 150 has no next level.

The 98 gameplay Python tests and five Android package checker tests passed locally. The stock layout tool produced the same existing diagnostics on levels 1–145 and reported `ok` for all five additions. [Native test logs, stamp output and exact Full proof files](alpine_trials_campaign_146_150/integrated-receipts.tar.gz)

The integrated archive SHA-256 is `b4c4b85656c9c1fc6acf26d4aeab582f1bf40222e1aacad231942010dde67edf`, and its terminal SHA-256 is `35d33b3b0ee4624296124c67f13a526bed56967f7a540cfaff04ad6735c34d7d`. The stamped solution file is `442067bf25f10454322399507aef94b9394df9692ccf6bc5e7fba142f99d0487`. After extraction, `sha256sum -c PACKAGE-SHA256SUMS` verifies every archived input, process record and raw log. The measurements ran in Godot on Linux.
