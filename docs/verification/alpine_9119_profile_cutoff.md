# A matched early cutoff on Alpine 104/v0/9119

The fresh stock profile recorded `[2, 4, 5]` in 390 charged simulations. The early-rejection observer stopped after depth two with `[2, 4]`, preserving both ordered lists of products remaining at those depths. It charged 245 simulations, 145 fewer than the fresh stock run.

## Fixture and comparison

The case was selected for its known early rejection. The earlier archival selection contained 15 eligible fixtures, ordered by the earliest qualifying depth, seed, level and fixture hash. After excluding 104/9101, which was used for the fixed-cap feasibility probe, the next entry was 104/v0/9119. The original seed 104 benchmark supplied the F4 evidence. It passed at 2.24 mm at both 210 and 1,200 ticks. [Earlier fixed-cap probe](alpine_9101_early_profile.md) · [Seed 104 benchmark](generator_seed104.md) · [Archived short F4](alpine_9119_profile_cutoff/historical/settle.log) · [Archived long F4](alpine_9119_profile_cutoff/historical/settle20.log)

The exact fixture has 28 products. Eight are flagged to count in the raw JSON. The `remove_tagged` product selector leaves five effective targets, `p01`, `p02`, `p03`, `p06` and `p07`. Both profile arms used an effective goal of five, nine shots of profile ammo and a depth cap of nine. The full stock run reproduced all three archived counts, ordered remaining-product rosters and the 390 charged simulations before the observer ran in a separate process.

## Why the cutoff triggers

Stock calibration has at least one target of slack, so every legal positive goal is at most four. Four removals at depth two are enough to reach any such goal before the F6 window of seven to nine shots. A zero goal fails F5. The observer records the joint rejection and stops before the third depth that the stock run completed. The full profile independently computes a goal of four. It passes F5 with two opening removals and fails F6 because its first crossing is at depth two. The truncated profile establishes only that F5 and F6 cannot both pass under a continuation of its prefix.

The pair used Linux/Jolt and Godot `4.6.stable.official.89cea1439` at fixed 60 FPS on source revision `b7f079b514be674bc3f6023fe0a546a1bfa561d9`. Both native profiles exited zero and logged a Jolt job-limit warning and shutdown diagnostics. Charged simulation counts compare the two fresh arms on this one selected positive case. They support no estimate of runtime, prevalence, or savings across fixtures.

## Verify the archived results

Run these commands from the repository root to verify the archived files and recompute the comparison. The checker verifies the historical selection, source and fixture hashes, matching counts and ordered rosters, and the stock solver recovered from the observer patch.

```sh
(cd docs/verification/alpine_9119_profile_cutoff && sha256sum -c SHA256SUMS)
python3 -B docs/verification/alpine_9119_profile_cutoff/check.py
```

[Frozen protocol](alpine_9119_profile_cutoff/plan.json) · [Pair receipt](alpine_9119_profile_cutoff/terminal.json) · [Historical profile](alpine_9119_profile_cutoff/historical/profile.log) · [Fresh stock profile](alpine_9119_profile_cutoff/stock_full/profile.log) · [Observer profile](alpine_9119_profile_cutoff/certificate_observer/profile.log) · [Prospective no-cutoff case](alpine_9101_prospective_profile.md)
