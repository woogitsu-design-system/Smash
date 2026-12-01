# Independent replay of the first screened four-shot Alpine witness

Freeze one diagnostic on seed 121/level 9107. Take the first predicted `early_win` recorded in the depth-four row of the traced #105 smoke. That row recorded 12 predicted `early_win` rejections and zero exact `early_win` rejections. None of its exact shortlist attempts has this aim list. The report's four predicted prefix counts were `[2,5,7,8]`. Use these four aim triples as recorded, with no substitution, tuning, retries, additional screening or rerun of an existing comparator.

The calibrated fixture is the exact archived #97 and #98 layout, including the stock eight-removal goal from nine counted targets, base ammo 14 and seven-shot three-star cap. The intended target depth is six and the qualifying window is five to seven. The witness is distinct from #97's strict four-aim stock proof even though the count sequences look the same: only shot one shares all three binary32 words. The witness and #98's five-aim proof share their first three triples. The fourth witness aim is a different continuation of that exact opening. The traced #105 five-aim winner also shares those opening triples, and its fourth is the same stalled aim as #98. Preserve each comparator's original proof and independent replay as archived.

| Shot | Witness packed binary32 XYZ | #97 stock packed binary32 XYZ | #98 prefix packed binary32 XYZ |
| --- | --- | --- | --- |
| 1 | `be3851ec3f7fffff3f0ccccd` | `be3851ec3f7fffff3f0ccccd` | `be3851ec3f7fffff3f0ccccd` |
| 2 | `3f1995903fb99500bf2b8e62` | `3f198842401e118cbf2ba2b0` | `3f1995903fb99500bf2b8e62` |
| 3 | `3f1ea0363f78471bbf2d0d2e` | `3f198bfe3f78479cbf2b839b` | `3f1ea0363f78471bbf2d0d2e` |
| 4 | `bf2c04703f7851da3f0d5124` | `3e4b878b3f8963fbbf2bcd9e` | `3e5566e63f8980c3bf45946b` |

## Single allowed native action

Wait for the exact merged #105 main checkout and its push CI. Verify its complete tree matches the reviewed #105 tree and shares the pinned #104 base, even after a squash merge. Verify all protected paths and pinned source blobs, the official Godot 4.6 build `89cea1439`, and all frozen SHA entries. Work in a quiet locked private imported project matching the clean checkout. Require absence of a lab campaign shadow or campaign index alias, then install the exact calibrated bytes at `tests/gameplay/levels/level_9107.json`. Verify the installed fixture and proof digests and the ordered binary32 round-trip before invoking the unchanged stock `replay_progress.gd`, then verify both digests again afterward. Use fresh isolated XDG data, cache and config, clear inherited solver and lab settings, and set only `SOLVE_REAL=1`. Headless full scenery, HUD off and fixed 60 FPS. Use the one command vector and 600-second deadline in `plan.json`, with zero extra search or replay processes. Preserve the vector, environment, tool/fixture/proof/source identities, native exit and raw log, quiet checks and restored fixture/temporary data status. Do not retry an operational failure or incomplete result.

## Recorded classifications

A complete strict sub-window win has exactly one stock `REPLAY` record, no `unfired_prefix`, all four ordered aims reported fired, `won:true` (stock three-star condition), and first goal crossing at shot four. Record the cumulative counting-body totals and whether the complete vector exactly matches `[2,5,7,8]`. Keep any count divergence, prior crossing, complete nonwin and coherent early terminal distinct. Record a nonzero exit, timeout, malformed output, custody failure or failed restoration as incomplete. Record the first crossing of q8 separately from stock three-star status. The stock replay reports cumulative counted-body totals and does not expose per-body removal IDs, masks, support state, individual damage or contact timing. Do not attribute any outcome to an individual body from this log.

Any strict four-shot result remains below the five-to-seven-shot window. This test answers whether the specific snapshot-screened four-aim witness is borne out when replayed independently from fresh stock scenes. It leaves the other predicted screens, snapshot-versus-replay causality, population error rates and generator acceptance outside the result. The historical #97/#98 results remain separate observations.
