# Alpine generator v0 — seed 41 benchmark

**4/20 candidates passed all eight M0 gates** (20% of structural survivors). The generator made 2,282 seeded draws, so the end-to-end yield was **4/2,282 (0.18%)**. Every candidate had a terminal result. The denominator of 20 includes every structural survivor, including unstable layouts.

## Run

The benchmark used Godot 4.6 stable, build `89cea1439`, at 60 fixed physics ticks per second on the four-core Linux host. It ran serially at nice 15. Generator and stability-test sources matched PR #16 commit `5347901` byte for byte. The checkout for this experiment used the campaign and physics from `8f650f9` (levels 1–80). Structural thresholds were calibrated on levels 1–60, and the global reference was levels 1–80.

```sh
nice -n 15 /workspace/work/toolchain/python/bin/python tools/gameplay/gen/alpine_lab.py --seed 41 --out /tmp/genm0-full --benchmark --stage-timeout 21600
```

For another machine, substitute its Python 3 interpreter and an empty output directory. Each candidate has stage logs, and calibrated candidates have rebuildable recipes. The benchmark records the exported engine and content fingerprint in `run.json`. This run used `c494a211c4813cee3784ca1b4f697865ba6eacff8c3b9e2a5dad80c177f26fe6`. [Generator usage and gate definitions](../../tools/gameplay/gen/README.md)

## Filter results

| First gate failed | Rejected |
|---|---:|
| 1 · Static layout | 1,752 |
| 2 · Starting visibility | 320 |
| 3 · Structural novelty | 190 |
| 4 · No-shot stability | 3 |
| 5 · First-shot triviality | 6 |
| 6 · Solver-shot curve | 7 |
| 7 · Three-star solve/replay | 0 |
| 8 · Consecutive zero-progress shots | 0 |

Most rejected draws failed the cheap static checks. The seed-41 sample contained 22–34 objects per survivor. Output was byte-identical under two Python hash seeds, and rebuilding the committed chapter recipe reproduced all 20 input JSON files byte for byte.

| Lab ID | Shot target | Removal profile (pieces after successive shots) | First failure or verified result |
|---:|---:|---|---|
| 9100 | 3 | 2, 6, 7, 8 | Pass · 3★ in 3/4 shots, replay 2→6→8 |
| 9101 | 4 | 7, 7, 10, 13 | Pass · 3★ in 3/5 shots, replay 5→9→12 |
| 9102 | 4 | — | 4 · settle 10.09 mm, tilt 0.25° |
| 9103 | 5 | 5, 7, 8 | 5 · first shot exceeded 65% of calibrated goal |
| 9104 | 4 | 9, 12, 16, 18, 19 | Pass · 3★ in 4/5 shots, replay 9→11→16→19 |
| 9105 | 5 | — | 4 · settle 10.36 mm, tilt 0.32° |
| 9106 | 5 | 2, 3, 5, 6 | 6 · earliest qualifying shot outside target ±1 |
| 9107 | 6 | 2, 3, 4, 5 | 6 · earliest qualifying shot outside target ±1 |
| 9108 | 5 | 9, 12, 13, 14 | 5 · first shot exceeded 65% of calibrated goal |
| 9109 | 7 | 4, 7, 8 | 6 · earliest qualifying shot outside target ±1 |
| 9110 | 4 | 3, 5, 6, 8 | Pass · 3★ in 3/5 shots, replay 4→6→7 |
| 9111 | 5 | 3, 5 | 5 · first shot exceeded 65% of calibrated goal |
| 9112 | 6 | 4, 5, 5, 7, 7, 8 | 6 · earliest qualifying shot outside target ±1 |
| 9113 | 5 | 8, 13, 16 | 6 · earliest qualifying shot outside target ±1 |
| 9114 | 6 | 5 | 5 · first shot exceeded 65% of calibrated goal |
| 9115 | 6 | 3, 5, 6 | 6 · earliest qualifying shot outside target ±1 |
| 9116 | 5 | 12, 13, 14 | 5 · first shot exceeded 65% of calibrated goal |
| 9117 | 7 | 2, 5, 7, 8 | 6 · earliest qualifying shot outside target ±1 |
| 9118 | 6 | — | 4 · settle 11.93 mm, tilt 0.32° |
| 9119 | 8 | 2, 3 | 5 · first shot exceeded 65% of calibrated goal |

The profile and independent lite solver can choose different lines. The final gate uses exact removal counts from replays of every prefix of the recorded winning line. A single seed measures this specific Alpine grammar. Other seeds, later worlds, real-scene physics and phone play require separate measurements.

<details><summary>Exact shot coordinates for passing lab candidates</summary>

Each record pairs the calibrated goal with its content hash and exact-float aim points in firing order. Use the generated per-candidate recipe for that goal. The normal benchmark writes the corresponding `solution_ID.json` and verifies each line in the lite scene.

```json
[
  {"id":9100,"goal":{"type":"remove_count","required":7},"hash":"9a4040432f118c7f","shots":[[0.2900316119194031,1.4344110488891602,-0.6700469851493835],[0.5997510552406311,1.1098260879516602,-0.6701614260673523],[-0.7099827527999878,0.9697134494781494,-0.6718404293060303]]},
  {"id":9101,"goal":{"type":"remove_percent","required":12,"percent":92},"hash":"4944cf57ebc30e57","shots":[[0.10906259715557098,2.592233657836914,-0.5597968697547913],[-0.13692158460617065,1.6449261903762817,-0.5035987496376038],[-0.1855798214673996,1.0329666137695312,-0.6386253833770752]]},
  {"id":9104,"goal":{"type":"remove_count","required":18},"hash":"3264bdda36da51ce","shots":[[0.19987669587135315,0.9199097752571106,-0.5600860714912415],[-0.14558565616607666,1.6238065958023071,-0.10936909914016724],[-0.15613986551761627,1.279999852180481,-0.5855889916419983],[0.6313187479972839,1.0099998712539673,-0.24357877671718597]]},
  {"id":9110,"goal":{"type":"break_ice","required":7},"hash":"c097e15a26a744d5","shots":[[-1.1237503713346086e-05,1.3599095344543457,-0.0999404639005661],[-0.617806077003479,0.9997621178627014,-0.03425057977437973],[-0.0921921581029892,1.9296035766601562,-0.5620933771133423]]}
]
```

</details>

Some Godot processes reported resource-cleanup warnings at exit. All counted proofs reached a recorded three-star win and completed the independent replay.

## Repeat on the 100-level main branch

A clean checkout at `1406b7f` reproduced all 20 terminal outcomes, all 17 removal profiles, and the exact coordinates and replay counts of all four wins. The Godot 4.6 run fingerprint was `650791ee9df9f005cdf3e47ad2806b1f5ed917dd46efce57cb37e274014b6de2`. With the newer gameplay code, the calibrated proof hashes were `3968e0aa9cba97e8` (9100), `62f87c4c15ef264a` (9101), `cf6f7f34ac66201f` (9104) and `bb39b20d0bee35c7` (9110).

## Replay of the four accepted routes in the full scene

Only 9100 reached its goal using the original lite aim points in the full Alpine scene. The other three runs returned to READY with shots still available. The four lite controls reproduced the published removal counts exactly.

| Lab ID | Goal | Lite control · successive target counts | Full scene · successive target counts | Full-scene result |
|---:|---:|---|---|---|
| 9100 | 7 | 2 → 6 → 8 | 2 → 7 | 3★ on shot 2 |
| 9101 | 12 | 5 → 9 → 12 | 5 → 7 → 9 | Ready after shot 3 |
| 9104 | 18 | 9 → 11 → 16 → 19 | 8 → 10 → 14 → 15 | Ready after shot 4 |
| 9110 | 7 | 4 → 6 → 7 | 4 → 6 → 6 | Ready after shot 3 |

The cross-check used Godot 4.6 stable on Linux at fixed 60 FPS, with gameplay from `1406b7f`. The four seed-41 recipes were rebuilt with the calibrated goals recorded above. Each prefix of the published route ran from a fresh LevelSim world with default cannon energy, no bonus shots and HUD disabled. Both modes used identical aim points. In full-scene mode (`lite=false`), 9100 ended before its third aim point could fire. No alternative aims were searched. For a candidate intended for campaign use, a separate full-scene solve can establish whether a different route meets its three-star threshold.

## Checking recipe size before layout assessment

The base proposal loop now checks the existing 22–40 piece limit before building the geometry. In the seed-41 `v0` baseline, layout assessment saw 869 recipes outside the limit. A first-reason profile reported 468 size failures because it checked layout validation earlier and assigned some of the same recipes to other filter-1 reasons. The new check still charges each of the 869 proposals to filter 1.

The generator was run with and without the check on `3a122b3`, with an empty output directory per run. All five cases produced identical proposal streams, rejection counts, and amendment assessment counts. All 110 output file pairs matched byte for byte, including the 20 layouts, chapter source, and `generation.json` in each case.

| Seed | Options after `--seed` and `--out` | Full base assessments before | After | Amendment assessments in each run |
|---:|---|---:|---:|---:|
| 41 | Default `v0` | 2,282 | 1,413 | 0 |
| 41 | `--grammar spread` | 2,282 | 1,413 | 284 |
| 17 | `--grammar spread --ground-target 9103` | 3,112 | 1,924 | 273 |
| 105 | `--grammar spread --relocate-target 9103` | 1,896 | 1,168 | 336 |
| 113 | `--grammar spread --relocate-target 9106 --relocation-budget 24` | 3,004 | 1,831 | 385 |

These Linux Python runs counted calls to `assess_layout` during generation with no solver stages.

## Skipping placement after a warning

An initial recipe with a placement warning already fails filter 1. For those recipes, the generator can stop calculating positions after the first warning. It still reads every token and runs the goal, material and recipe checks. Geometry outside the shortcut's numeric bounds triggers a complete placement. Authored layout checks and amendment attempts use the complete builder.

Five paired generation runs compared the implementation with baseline `0fb90c1`. The ordered proposal streams, filter counts and amendment assessment counts matched. All 110 output file pairs matched byte for byte. The two seed-41 modes share their initial proposal stream.

| Seed | Generator options | Initial placement checks before → after | Initial overlap calls before → after |
|---:|---|---:|---:|
| 41 | Default `v0` | 39,189 → 24,536 | 537,488 → 269,395 |
| 41 | `--grammar spread` | 39,189 → 24,536 | 537,488 → 269,395 |
| 17 | `--grammar spread --ground-target 9103` | 52,973 → 35,275 | 721,317 → 395,207 |
| 105 | `--grammar spread --relocate-target 9103` | 32,484 → 20,728 | 447,033 → 229,060 |
| 113 | `--grammar spread --relocate-target 9106 --relocation-budget 24` | 50,331 → 32,883 | 682,721 → 363,241 |

The counters record calls to `_check_support` and `_footprint_overlap` while the generator assesses an initial proposal. The runs used Python on Linux and skipped solver stages. Focused cases also checked that malformed tokens and catalog entries after an early warning still raised the same errors, including a collider radius that failed during an overlap check.
