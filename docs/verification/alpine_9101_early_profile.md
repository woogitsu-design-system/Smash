# A two-depth profile and joint F5/F6 rejection on Alpine 104/9101

One two-depth run on the archived seed 104 v0 fixture reproduced both early counts, `[3, 6]`, and both ordered lists of products remaining on the table. The run charged 176 simulations. The archived full profile, `[3, 6, 7]`, charged 207. With the early profile reproduced, depth two already rules out jointly passing F5 and F6 under any continuation of that prefix.

## Why depth two is sufficient

The fixture has seven counted targets. Stock calibration keeps one target of slack, so any positive calibrated goal is at most six. The observed count of six at depth two reaches every such goal by that depth. The target depth of four gives F6 a window of three to five shots. If F5 passes with a positive goal, depth two is already too early for F6. A zero goal fails F5. The calculation establishes joint rejection and leaves the first failing filter and final goal open. For context, the archived full benchmark rejected this fixture at F6.

## Measured prefix and scope

The historical scan contains 75 recorded rows. After restricting to archived F6 rejections and deduplicating by seed, level and exact fixture hash, it contains 24 fixtures. Fifteen had already reached the one-target-slack bound before the F6 window and had a later logged depth. The fixed ordering by earliest qualifying depth, seed, level and fixture hash put 104/9101 first. The new run tests that single selected case with a known archived prefix. [Historical cohort](generator_goal_limits.md)

The new adapter called the stock solver with a search cap of two while keeping five shots of profile ammo, as in the archived run. It used the stock lite settings with beam width two, three offsets per body and an effective profiling goal of seven. The run used Linux/Jolt at fixed 60 FPS, Godot `4.6.stable.official.89cea1439` and source revision `8a8b01238875830193f5bad7de220387d917d25c`. It exited zero with a Jolt job-limit warning and shutdown diagnostics.

The 31-simulation difference compares the stock charged counts on this one fixture after verifying exact count and roster parity at the two shared depths. The comparison uses an archived full run and a single new capped run. It supports feasibility for this case. Runtime, savings across fixtures and any production stopping rule remain outside the experiment.

A separate prospective comparison on 122/v0/9101 recorded the same complete profile in both runs, with no cutoff. [Prospective comparison](alpine_9101_prospective_profile.md)

On 104/v0/9119 the observer stopped after depth two and preserved the stock prefix, with 145 fewer charged simulations than the fresh stock run. [Matched cutoff comparison](alpine_9119_profile_cutoff.md)

## Verify the archived results

Run these commands from the repository root to verify the checksums and recompute the comparison from both logs.

```sh
(cd docs/verification/alpine_9101_early_profile && sha256sum -c SHA256SUMS)
python3 -B docs/verification/alpine_9101_early_profile/check.py
```

The verifier repeats the historical fixture selection and checks ordered rosters before comparing the simulation counts. [Capped run receipt](alpine_9101_early_profile/terminal.json) · [Archived full profile](alpine_9101_early_profile/historical/profile.log) · [Frozen protocol](alpine_9101_early_profile/plan.json)
