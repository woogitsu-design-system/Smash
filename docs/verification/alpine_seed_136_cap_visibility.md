# Seed 136 Spread visibility and rear-cap eligibility

The stock run tried 330 initial Spread proposals and one midpoint. Of the initial proposals, 160 reached and failed the stock F2 visibility floor of 30%. The midpoint passed. The trace reproduced the stock `generation.json`, chapter recipe and all 20 fixture JSONs byte for byte. It keeps these results separate from the 2,752 base draws. [Per-attempt and per-target trace](alpine_seed_136_cap_visibility/visibility-trace.tar.gz)

| Added pieces in the initial proposal | F2 failures | Attempts |
| --- | ---: | ---: |
| None | 13 | 16 |
| One at Z +0.55 m | 63 | 99 |
| One at the center point Z +0.76 m | 0 | 25 |
| Two at Z +0.55 m | 84 | 114 |
| One at each depth | 0 | 76 |

All 101 proposals using the center point at Z +0.76 m failed F1. The F2 failures contained 364 failing target instances across the 160 proposals. Newly counted rear caps accounted for 305 instances, pre-existing targets for 59, and added singles for zero. Newly counted rear caps were the only failures in 109 proposals. Omitting the main-tower blocker projections in the fixed-pose calculation moved 342 instances across the floor and cleared all of the failing targets in 138 proposals. This estimates the contribution of the projected stock collider boxes at their original positions.

## Paired countability comparison

Of the 109 proposals where only newly counted caps failed F2, 77 kept the stock Spread target minimum when those caps were marked non-counting. Of those, 20 also satisfied grounding. The paired comparison kept each proposal’s products, positions and supports, along with all pre-existing scorers, ammunition and star limits. It restored the exact stock chapter neighbors from each proposal’s original attempt. All 20 variants passed F1, F2, target supply and grounding. Seven also passed F3, and 13 failed novelty. Every variant lowered the authored quota. Seven lowered it by one credit, eleven by two and two by three. The proposals were each evaluated against the unchanged stock search, so the seven passes are independent static results. [All 20 outcomes](alpine_seed_136_cap_visibility/cap-countability-pairs.tar.gz)

Slot 9112, attempt 16, had the highest projected visibility among the seven F3 passes. It uses 23 bodies and reclassifies only the cookie box p23. The two fixtures keep the same physical placements and 14 Normal rounds. The stock proposal had 11 eligible targets and an authored quota of 10. The paired variant has 10 eligible and an authored quota of nine. Its projected visibility rises from 0.153707 to 0.816059. [Exact fixtures and paired protocol](alpine_seed_136_cap_visibility/9112-ordinal16-pair.tar.gz)

## Measured stock Lite profiles

Both attempt-16 fixtures passed the 210- and 1,200-tick strict checks at 0.71 mm maximum displacement and 0.02° tilt. Both worlds were READY with all 23 bodies undamaged and unremoved. The profiles used target depth six, horizon seven, beam width two and three offsets. The original stopped at F2, so its native profile is diagnostic. [Exact inputs and raw native evidence](alpine_seed_136_cap_visibility/9112-ordinal16-profiles.tar.gz)

| Fixture | Eligible supply | Authored / calibrated quota | Stock removal profile | Opening share | First crossing and F6 |
| --- | ---: | ---: | --- | ---: | --- |
| Original proposal | 11 | 10 / 10 | [5, 8, 10, 11] | 50.00% | Depth 3, early |
| Demotion-only shadow | 10 | 9 / 9 | [4, 7, 9, 10] | 44.44% | Depth 3, early |

Applied to each profile, F5 passes and F6 rejects the early crossing against the depth-five-to-seven window. Each search independently selected the same exact queued aims and fired the same number of shots at every retained depth. The reconciled absent IDs among the ten common eligible bodies matched. The p23 cookie box was absent from both survivor lists from depth one, which accounts for the one-credit profile difference. Both all-eligible searches ended at depth four. The results describe the stock searches and their selected witnesses.

## Quota-preserving support alternative

A separate static candidate makes p23 non-counting and promotes the existing p17 juice carton, the direct support under counted p21. It preserves all physical placements, 11 eligible targets and quota 10. Its minimum projected visibility is 0.816059 and it passes static F1–F3 against the same neighbors. Five nominal camera rays selected p17, and the modeled Normal sphere reached p17 before the padded guard. The static model estimates the approach to p17. Native direct contact remains unmeasured. [Static fixture and readback](alpine_seed_136_cap_visibility/9112-ordinal16-p17-static.tar.gz)

Both existing profiles still listed p17 at each recorded depth. Applying the new eligibility rules to those archived survivor snapshots gives [4, 7, 9, 10] for either arm, reaching quota 10 at depth four. This is snapshot arithmetic. A fresh p17 stock search may choose different routes.

The p17 fixture passed both strict checks at 0.71 mm displacement and 0.02° tilt. Its stock Lite profile measured [4, 8, 10, 11] in 242 simulations. The authored and calibrated quota of 10 first crossed at depth three. It passed F5 at 40% and failed F6 against the depth-five-to-seven window. The depth-one witness matched the previous searches. Independently selected rows from depths two through four used different aims and omitted p17 from their survivor lists, with their absence masks reconciling to the recorded counts. The new search crossed one depth earlier than the archived snapshot calculation. [Exact p17 native profile and readback](alpine_seed_136_cap_visibility/9112-ordinal16-p17-profile.tar.gz)

## Reproduction

Use a private `git archive` of `dee4cf80f5825d652eb1d823db8b8b6f0f8b03ed` with `tools/gameplay` and `data` extracted. From each evidence extraction, verify `sha256sum -c SHA256SUMS`, then run the bundled script as `python3 -B SCRIPT STOCK_ROOT NEW_OUTPUT`, using distinct output directories. `trace_seed136.py` reproduces `trace.json.gz` and the stock generation manifest. `shadow_seed136.py` reproduces `results.json` and `first_accepted.json`. `materialize.py` reproduces both exact 9112 fixtures. These commands exercise the offline Python generator.
