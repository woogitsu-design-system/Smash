# First-depth shortlist on ordinary Alpine 113/9106

The stock-derived first-depth trace returned four removals after checking two of 102 ranked aims. The exact aim that removed five in the earlier fresh sweep ranked ninth here, with a snapshot prediction of four. The two retained replays filled the beam before rank three, leaving the ninth-ranked aim untested in this run. [Native trace](alpine_113_9106_first_depth/run/profile.log) · [Independent readback](alpine_113_9106_first_depth/audit.stdout.json)

## Three measurements on the same fixture

- The archived stock benchmark reported `[4, 5, 6, 6, 7]` in 478 charged simulations across all reached depths. It rejected the board at F5 because the first count of four exceeded the opening cap of three for the gate goal of six. The archive gives that count and the first-depth remaining roster. Its rounded aims describe the reported multishot sequence, and the original first-depth ranking and exact-attempt order are unavailable. [Stock benchmark](alpine_relocation_cap24.md) · [Archived profile log](alpine_113_9106_first_depth/inputs/historical-stock-profile.log)
- The finite fresh opening sweep observed a unique maximum of five among 102 fresh one-shot aims on the ordinary board. Its follow-up measured counts both at each simulation's completion and at batch return. The same exact aim had five at both reads, and all 102 counts were unchanged between those reads in the follow-up. Both sweeps evaluated every generated aim in a fresh lite world. [Opening sweep](alpine_113_9106_opening_sweep.md) · [Batch dwell follow-up](alpine_113_9106_opening_dwell.md)
- The new trace recorded only the first depth of the stock profile traversal. It used the exact 34-body ordinary fixture, zero removals and zero shots at the READY root, and one headless Linux/Jolt process at fixed 60 FPS in lite mode with HUD off. The profile's goal override of 999 resolved to its seven eligible targets, with six shots of profile ammo. Its effective goal of seven applies to the simulation. The historical F5 assessment used the gate goal of six. [Frozen method](alpine_113_9106_first_depth/method.md) · [Terminal receipt](alpine_113_9106_first_depth/run/terminal.json)

## Current traversal

The observer predicted one-shot results from the restored root snapshot in batches of at most 40, using a center aim and two horizontal offsets per eligible body, with zero jitter. The stock comparator sorted predicted wins first, then descending removals, then descending score. The loop could try up to four fresh exact replays and stopped when it retained two. Both actual replays fired one shot, returned READY and were retained. No reached candidate was skipped for a predicted loss. [Native trace](alpine_113_9106_first_depth/run/profile.log)

| Sorted rank | Generated ordinal | Predicted removals | Fresh exact removals |
| ---: | ---: | ---: | ---: |
| 1 | 67 | 5 | 3 |
| 2 | 72 | 4 | 4 |
| 9 | 92 | 4 | Untried |

The one-depth count of four came from the second exact attempt, with 105 charged simulations in total (one root, 102 predictions and two fresh replays). The first-depth count and all 22 ordered entries in the profile's remaining roster match the historical stock output. Those matches leave the old rank and exact aim unresolved. [Native trace](alpine_113_9106_first_depth/run/profile.log) · [Archived profile log](alpine_113_9106_first_depth/inputs/historical-stock-profile.log)

The known fresh maximum was identified by its exact binary32 coordinates (`bea416e04027a7d3bee5e940` for XYZ in big-endian order). It was a different aim from rank one. A separate raw-log comparison matched all 102 generated aims in order, at binary32 precision, between the current trace and the dwell follow-up. On that aligned list, 73 snapshot predictions equaled the follow-up's fresh counts, 16 were one higher, six were two higher and seven were one lower. The fresh runs and snapshot predictions used different execution paths, so the comparisons are descriptive. The older sweep's complete ordered list and the old stock shortlist are unavailable. The known aim at rank nine has no fresh exact endpoint in this trace. [Current native trace](alpine_113_9106_first_depth/run/profile.log) · [Dwell follow-up log](alpine_113_9106_first_depth/inputs/109-ordinary-dwell.log) · [Exact comparison](alpine_113_9106_first_depth/comparison.json)

A separate solo replay of the exact rank-nine aim later removed five counted targets in one shot, matching the fresh batch count for that point. [Solo replay](alpine_113_9106_solo_opening.md)

## Reproduction

The measured source revision was `ecda0d640072ab95a45cdf6b59129015d32a3ea7` with Godot `4.6.stable.official.89cea1439`. The process exited zero. Its log contains ObjectDB and two-resource shutdown diagnostics, with no Jolt job-limit warning recorded. The archive includes the pinned fixture, observer source, reverse patch, raw trace and exact scope for the offline readback and optional fresh run. The measurement covers one board and one profile depth. It leaves downstream gates, full-scene behavior and device behavior unmeasured. [Reproduction and checks](alpine_113_9106_first_depth/README.md)

From a repository checkout containing the archive, the offline verifier recomputes the shortlist and the separate raw-log comparisons.

```sh
python3 -B docs/verification/alpine_113_9106_first_depth/verify.py --repo "$PWD"
```
