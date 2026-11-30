# One extra ground target in Alpine lab levels

Adding one independently supported target changed the eight-gate lite result from **0/4 to 2/4** on four selected seed–level pairs. Seeds 17 and 42 passed. Seed 99 still reached its calibrated removal goal too early. On seed 2026 the first shot still removed too much. Both passing layouts have a three-shot lite route within a six-shot three-star limit.

Three additional prospectively selected pairs measure how this rule behaves on new seeds. [Follow-up comparison](generator_ground_target_prospective.md)

## Selection and placement

The first three pairs came from an earlier spread experiment. They were the first amended slots in seeds 17, 42 and 99, and their previous depth failures were known when this rule was chosen. Seed 2026 was a prospective check. Its first spread-amended slot was selected before its physics results were inspected. The retrospective result was **0/3 to 2/3** and the prospective result was **0/1 to 0/1**. Each seed contributed just one slot. Chapter-wide yield and human difficulty remain unmeasured. [Earlier spread experiment](generator_spread.md)

The placement rule was fixed against commit `4187407`. Copy the foremost existing counting product (largest z, then smallest item ID). Enumerate the 365 points on a 10 cm grid within the deck disk, from −1 to +1 m on each horizontal axis. Try the point farthest from its nearest counting product first. Equal distances favor larger z, then smaller absolute x, then smaller x. Keep the first placement where the new item stands directly on the deck, counts for the existing goal, and passes layout, visibility and novelty checks against the campaign and other chapter slots. Exhausting the grid retains the original spread layout. Existing product poses, goal type, target depth and shot budgets stay fixed. The benchmark calibrates each arm's required count separately.

| Seed / level | Counting items | Extra product at (x, z) m | Base draws | Spread attempts | Ground placements tried | Control / amended total proposals |
|---|---:|---|---:|---:|---:|---:|
| 17 / 9103 | 8 → 9 | `jam_red` (0.2, 0.9) | 13 | 2 | 90 | 15 / 105 |
| 42 / 9103 | 7 → 8 | `jam_red` (0.9, −0.1) | 155 | 61 | 7 | 216 / 223 |
| 99 / 9106 | 9 → 10 | `ice_cube` (0.8, 0.3) | 263 | 6 | 16 | 269 / 285 |
| 2026 / 9106 | 8 → 9 | `ice_pillar` (−0.9, 0.2) | 723 | 2 | 15 | 725 / 740 |

All four selected slots accepted an extra target. Of 128 ground placements tried, 124 were rejected by static checks or the ground-support requirement. Counting the 1,154 initial draws and 71 earlier spread attempts gives 1,225 total proposals for the controls and 1,353 for the amended slots. These totals describe generation work on the selected slots. Native gameplay was measured on four controls and four amended layouts.

## Where the runs stopped

Godot 4.6 stable build `89cea1439` used Jolt at 60 fixed ticks per second on Linux. All eight layouts passed the 3.5-second and 20-second no-shot tests. Each subsequent gate ran only after the preceding gate passed. The profile lists cumulative removals. Gate 5 allows the first shot to remove at most 65% of the calibrated requirement. Gate 6 accepts first reaching that requirement on shot 4, 5 or 6 for a target depth of 5.

| Seed / level | Spread profile · required | Ground-target profile · required | First qualifying shot, spread → amended | First failure or verified lite result |
|---|---|---|---|---|
| 17 / 9103 | 3, 6, 8 · 7 | 2, 5, 7, 9 · 8 | 3 → 4 | Spread failed gate 6. Amended won 3★, replay 4, 6, 8. |
| 42 / 9103 | 3, 5, 7 · 6 | 3, 5, 6, 8 · 7 | 3 → 4 | Spread failed gate 6. Amended won 3★, replay 3, 5, 7. |
| 99 / 9106 | 5, 7, 8, 9 · 8 | 5, 8, 9, 9, 10 · 9 | 3 → 3 | Both failed gate 6. |
| 2026 / 9106 | 7, 8 · 7 | 7, 9 · 8 | 1 → 2 in the profiles | Both stopped at gate 5. The first shot removed 100% and 87.5% of the respective requirements. |

| Gate passed | Spread | With ground target |
|---|---:|---:|
| 4 · Native stability | 4/4 | 4/4 |
| 5 · First-shot triviality | 3/4 | 3/4 |
| 6 · Profile depth | 0/3 | 2/3 |
| 7 · Three-star solve and exact replay | 0 tested | 2/2 |
| 8 · No consecutive zero-progress shots | 0 tested | 2/2 |

For the two winning layouts, the calibration profile first reached the requirement on shot four. The independent lite solver found a different three-shot route for each. Profile depth measures one search trajectory. The replay establishes the shot count on a specific winning line.

## Full Alpine scene

Only the two accepted layouts advanced to this check. Both have a verified three-star route in the full Alpine gameplay scene with the base cannon, no HUD and zero aim jitter. The exact lite line won on one of the two layouts when replayed in the full scene.

| Seed / level | Lite aim points in the full scene | Verified full-scene line | Shots used / three-star limit |
|---|---|---|---:|
| 17 / 9103 | 1, 3, 6 of 8 required | A fresh full-scene search (beam 1, offsets 1, 93 simulations) found 2, 5, 7, 8. | 4 / 6 |
| 42 / 9103 | 3, 6, 7 of 7 required | The same three aim points won again on an independent replay. | 3 / 6 |

The routes below use the calibrated fixtures from the numbered benchmark directories. Each seed has its own fixture and proof even though both use level ID 9103. [Seed 17 full-scene aim points](../../tests/gameplay/alpine_ground_target_real/seed_17_9103.json) · [Seed 42 full-scene aim points](../../tests/gameplay/alpine_ground_target_real/seed_42_9103.json)

## Reproduce a pair

Use the repository root, Python 3.10+, Godot 4.6 stable and two empty output directories. This example measures the control and the single amendment for seed 17. Substitute the seed and level from the table for the other pairs.

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 17 --grammar spread \
  --benchmark --level 9103 --sandbox ground17-control --out /tmp/ground17-control
python3 tools/gameplay/gen/alpine_lab.py --seed 17 --grammar spread --ground-target 9103 \
  --benchmark --level 9103 --sandbox ground17-trial --out /tmp/ground17-trial
```

Read `benchmark.json` for the terminal verdict. The numbered candidate directory holds stage logs and, for winning candidates, the calibrated fixture, recipe and exact solver route. [Generator and gate definitions](../../tools/gameplay/gen/README.md)

For a full-scene replay of the seed-17 example, check the calibrated file's SHA-256 and copy it into the imported sandbox. Repeat with seed 42 and its own proof. The expected calibrated SHA-256 for seed 42 is `82b717a09c275562ad17934224734e0b59b5c6ec5b3a892768d22bec723c8638`.

```sh
bench=/tmp/ground17-trial
box_name="ground17-full-$$"
(cd "$bench" && echo '8fd86752f98aa34247ad68fa6cd09c1f1cf106bfed0e11dca777b4526768f379  9103/level_9103.json' | sha256sum -c -)
tools/sandbox.sh "$box_name" import
box="/tmp/ssbox/$box_name"
cp "$bench/9103/level_9103.json" "$box/tests/gameplay/levels/"
SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- 9103 \
  "$box/tests/gameplay/alpine_ground_target_real/seed_17_9103.json"
```

## Sensitivity of the two full-scene routes

Both exact lines earned three stars. In the 16 runs with perturbed aim, only seed 42's first perturbation won. All other runs exhausted the prescribed line with the game ready for another shot. This measures a fixed route's tolerance to aim errors in the Linux simulation.

| Layout seed / lab ID | Exact targets / shots | Targets removed for perturbation seeds 1–8 | Three-star wins |
| --- | --- | --- | ---: |
| 17 / 9103 | 8 / 4 | 6, 7, 6, 7, 7, 6, 5, 4 | 0/8 |
| 42 / 9103 | 7 / 3 | 7, 6, 3, 4, 4, 5, 5, 4 | 1/8 |

With the matching calibrated fixture in the sandbox from the command above, run one exact control and eight deterministic variations of the same line. Each variation adds a fresh uniform offset of up to 3 cm on world X and then Y at each shot. The game receives no further inputs after the route ends. Use the matching seed-42 fixture and proof to reproduce the second row. [Fixed-route probe protocol](rooftop_fixed_aim.md)

```sh
godot --headless --path "$box" --fixed-fps 60 -s res://tests/gameplay/probe_rooftop_aim.gd \
  -- 9103 res://tests/gameplay/alpine_ground_target_real/seed_17_9103.json
```
