# Prospective ground-target comparison on seeds 101–103

The ground target improved one pair, left one pair rejected and preserved one pair that already passed. Across the three prospectively selected levels, spread passed all eight gates on **1/3** and the ground-target variant on **2/3**.

For each of three new seeds, the selected lab level was the lowest numbered slot with an accepted ordinary spread amendment. Seed 101 selected 9112, seed 102 selected 9103 and seed 103 selected 9108. The seeds, selection rule and ground-placement code were fixed before native physics testing. The generator and benchmark source match commit `ad1d211`. Each selected spread layout was compared with a copy carrying one extra counting product directly on the deck. The benchmark calibrated the required removal count separately for each layout.

## How much generation work each slot took

| Seed / level | Counting items | Added product and position (x, z), m | Initial draws | Spread attempts | Extra placements tried | Total proposals, spread / ground |
|---|---:|---|---:|---:|---:|---:|
| 101 / 9112 | 12 → 13 | Red jam jar at (0.0, 0.9) | 1,106 | 4 | 52 | 1,110 / 1,162 |
| 102 / 9103 | 14 → 15 | Red jam jar at (0.8, 0.4) | 3 | 2 | 7 | 5 / 12 |
| 103 / 9108 | 11 → 12 | Apple can at (0.9, 0.2) | 293 | 16 | 48 | 309 / 357 |
| **Selected slots combined** | | | **1,402** | **22** | **107** | **1,424 / 1,531** |

The placement search accepted one of its attempted positions on each seed. Of the other 104 attempts, 84 failed the static layout check, six failed visibility and 14 failed novelty. Proposal counts measure generation work on the selected slots. Native pass rates below use three levels per variant.

## Calibration and native replay

All six layouts passed the short and extended no-shot tests (210 and 1,200 physics ticks respectively). Godot 4.6 stable (`89cea1439`) ran Jolt at 60 fixed ticks per second on Linux. Each calibration profile records cumulative removals after successive shots. Gate 6 requires first reaching the calibrated removal count within one shot of the intended depth.

| Seed / level | Intended depth | Spread profile · required | Ground-target profile · required | First qualifying shot, spread / ground |
|---|---:|---|---|---:|
| 101 / 9112 | 6 | 4, 7, 9, 12 · 11 | 4, 6, 9, 11, 12, 13 · 12 | 4 / 5 |
| 102 / 9103 | 5 | 8, 10, 14 · 13 | 8, 11, 14, 15 · 14 | 3 / 3 |
| 103 / 9108 | 5 | 3, 5, 9, 10, 11 · 10 | 3, 6, 8, 10, 11, 12 · 11 | 4 / 5 |

Seed 101 was the improvement. Its spread control stopped at gate 6, while the amended fixture won three stars within its seven-shot limit. The amended lite replay removed 4, 7, 11 and 12 pieces. On seed 102, both profiles reached the goal on shot three, ahead of the allowed range of four to six shots. Both stopped at gate 6. On seed 103, both fixtures passed all eight gates. The spread lite replay removed 2, 8 and 10 pieces in three shots. The amended replay removed 2, 5, 9 and 11 in four. Both routes stayed within their six-shot three-star limit.

The earlier four-pair study included three fixtures selected with prior knowledge of their failures and one prospective pair on seed 2026. Both versions on seed 2026 failed gate 5. Pooling that pair with seeds 101–103 gives **1/4 spread and 2/4 ground-target passes across the four prospective pairs**. The sample contains one slot per seed. A chapter-wide acceptance rate or a player win rate would require different measurements. [Earlier four-pair study and placement rule](generator_ground_target.md)

A later frozen comparison applied the same selection rule to seeds 118 and 119. Each arm passed on one of the two selected slots. [Results and exact lite replays for seeds 118–119](generator_ground_target_118_119.md)

## Full Alpine scene

All three passing lite lines were replayed with the same aim points and calibrated goals in full Alpine Gameplay. Seed 101's amended route removed 3, 4, 6 and 7 of the required 12 targets. Seed 103's spread route removed 4, 6 and 8 of 10. Its amended route removed 2, 2, 5 and 6 of 11. None of the three lines reached its goal in that scene.

Fresh full-scene searches used the base cannon, no boosters, the HUD disabled and zero aim jitter. A search with beam width 1 and one offset per target found a three-star route for each amended layout. For seed 101 it used 99 simulations and won in six of the seven permitted shots. The exact replay removed 2, 4, 6, 8, 11 and 12 targets. For seed 103 it used 95 simulations and won in five of six shots, removing 2, 4, 5, 7 and 11 targets. The same narrow search on the seed-103 spread control reached 9 of 10 targets in six shots over 98 simulations. [Seed 101 amended route](../../tests/gameplay/alpine_ground_target_real/seed_101_9112_ground.json) · [Seed 103 amended route](../../tests/gameplay/alpine_ground_target_real/seed_103_9108_ground.json)

Widening the control search to beam width 2 and three offsets found a five-shot route in 391 simulations. The independent full-scene replay removed 3, 6, 8, 9 and 10 targets. All three lite-accepted fixtures therefore also have verified full-scene three-star routes, each using different aim points from the lite solution. [Seed 103 spread route](../../tests/gameplay/alpine_ground_target_real/seed_103_9108_spread.json)

## Fixed-route aim sensitivity

For each full-scene route, aim seed 0 repeats its exact points. Aim seeds 1–8 independently perturb world X and Y on every shot by up to ±0.03 m, leaving Z unchanged. The probe uses the prescribed shots with no recovery or replanning. These are measurements of specific routes in Linux simulation. [Probe instructions and earlier seed-17/42 results](generator_ground_target.md)

| Layout and route | Exact control | Targets removed for aim seeds 1–8 | Perturbed wins |
|---|---|---|---:|
| 101 / 9112 ground | 12/12, 3★ in 6 shots | 9, 11, 10, 8, 10, 11, 10, 9 | 0/8 |
| 103 / 9108 spread | 10/10, 3★ in 5 shots | 5, 8, 10, 5, 7, 8, 7, 10 | 2/8 |
| 103 / 9108 ground | 11/11, 3★ in 5 shots | 7, 8, 9, 9, 8, 9, 9, 8 | 0/8 |

All three exact controls won. Aim seeds 3 and 8 won on the seed-103 spread route. The other 22 perturbed runs reached the end of the given shots in READY state with ammunition remaining.

## Off-deck placement precheck

The generator now applies the existing footprint rule before rebuilding a proposal that is guaranteed to fail the first static gate. It evaluates the appended item at the same coordinates used in its recipe token. Earlier placements stay in the check so a product resting on another item still receives a full assessment.

The table counts full-board assessments within the ground-target amendment. Each run still charged every ranked placement it visited. The candidate and baseline emitted the same 22 files byte for byte per case, including all 20 levels, the chapter recipe and generation metadata. Seed 17 was a separate existing regression case.

| Seed / level | Charged proposals | Baseline full assessments | Full assessments with precheck |
|---|---:|---:|---:|
| 101 / 9112 | 52 | 52 | 14 |
| 102 / 9103 | 7 | 7 | 1 |
| 103 / 9108 | 48 | 48 | 15 |
| 17 / 9103 | 90 | 90 | 75 |

## Reproduce

Use the selected seed, level and arm from the tables above. Start the spread control and amended benchmark in separate empty output directories. For example, to generate and verify the seed-101 amended fixture and then replay its packaged full-scene route:

```sh
out=$(mktemp -d)
box_name=prospective101-$$
python3 tools/gameplay/gen/alpine_lab.py --seed 101 --grammar spread --ground-target 9112 \
  --benchmark --level 9112 --sandbox "$box_name" --out "$out"
box="/tmp/ssbox/alpine-generator-v0-$(id -u)-$box_name"
cp "$out/9112/level_9112.json" "$box/tests/gameplay/levels/"
SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 -s res://tools/gameplay/gen/replay_progress.gd \
  -- 9112 "$box/tests/gameplay/alpine_ground_target_real/seed_101_9112_ground.json"
```

Omit `--ground-target` for a spread control. Each passing candidate's numbered directory holds its calibrated fixture. Use the proof matching both the seed and the arm when replaying it.
