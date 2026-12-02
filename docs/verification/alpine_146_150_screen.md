# Alpine 146–150 · first stock screen

Five private layouts used the existing Alpine scene and Normal ammunition. The stock test checked both 210 and 1,200 ticks without a shot in Lite. It then searched independently in Lite and in the full scene with the HUD disabled, with beam 3, five offsets per candidate, zero jitter and the configured three-star caps. [Exact fixtures, process receipts and solutions](alpine_146_150_screen/cohort-stock-receipts.tar.gz)

| Draft | Private ID | Layout and goal | Max displacement in either strict window | Lite | Full scene |
| --- | --- | --- | ---: | --- | --- |
| 146 | 9246 | Two targets with a protected jar and wider safe access | 0.00 mm | 2 shots, 2/2 | 2 shots, 2/2 |
| 147 | 9261 | Split left stack and staggered right targets, four of six | 0.03 mm | 2 shots, 4/4 | 2 shots, 4/4 |
| 148 | 9262 | Grounded bottle and box with two opening lines, all four targets | 0.00 mm | 2 shots, 4/4 | 2 shots, 4/4 |
| 149 | 9263 | A 90° turn changes the line past a protected jar, all three targets | 0.00 mm | 2 shots, 3/3 | 2 shots, 3/3 |
| 150 | 9264 | Three of four bottles on uneven terraces, one precracked support | 0.04 mm | 2 shots, 4/3 | 2 shots, 4/3 |

All ten solutions earned three stars. Both strict windows passed for all five. The best exact result sampled by the screen was two shots on every layout. The authoring goal is a spread of lengths and decisions across the batch. The screened alternatives, branch-specific contact and protection, and HUD behavior have separate gates before promotion.

The stock source was `057f1654d92828440f7850ad1c7c8ae7a3dba17e`, with 1,194 scoped paths checked before and after the private overlays. The 148 draft changed its numeric ID to 9262 for the lab load. Import, both strict windows and both solution searches exited zero and the private scope was removed. Lite solutions carry the exact lab content hashes. The Full search uses an empty content stamp and remains a separate cross-check. The archive has SHA-256 `0e9f64eedbadd0fa75dd7e7af334d23f812277e5fca190a0d8c4d35f68bb8600`. After extraction, `sha256sum -c PACKAGE-SHA256SUMS` verifies every fixture, script, raw log and solution record.

## Independent prefix replay

A fresh import of `8f7c9f81ae5d3a171b51a9f2c53340e347097d99` pinned the same 1,194 runtime paths. The stock replay took each saved solution from the original screen and verified each exact prefix in a separate fresh trial. Every route again reached three stars with two fired shots, and both modes had the same counts for each corresponding layout. The paired first and final counts were 1 → 2, 2 → 4, 3 → 4, 2 → 3 and 2 → 4 in table order. These counters do not record contact identity or credited product IDs. [Raw prefix results and exact proof hashes](alpine_146_150_screen/cohort-prefix-receipts.tar.gz)

The prefix archive has SHA-256 `4ab196ea6aaffea58d26445d5615d3e4002ed2f2ba80b0aa38d390ef4d8a93d6`. Extract it and run `sha256sum -c PREFIX-SHA256SUMS`. For each trial, the terminal records the SHA-256 of the original solver JSON from the first archive.
