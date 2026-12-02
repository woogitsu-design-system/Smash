# Paired Alpine generator experiment

The optional `spread` grammar changes lab layouts with few counting targets relative to the intended shot count. It starts from a completed v0 chapter, exposes counting products on the back rack and tries adding independently supported targets in the foreground. A proposed layout must pass the original layout, visibility and novelty checks against the other 19 slots, including later neighbors. A slot keeps its v0 recipe when no proposal qualifies. The campaign contains the same 100 levels.

## Seed 41

The experiment used Godot 4.6 stable (89cea1439) with Jolt at 60 fixed ticks per second on Linux. Both versions started from the same 2,282 draws. Seven of the 20 resulting fixtures changed. The other 13 kept byte-identical level JSON, recipes and shot targets. The paired run made 284 additional layout proposals, for 2,566 in total.

| Measurement | v0 | Spread |
|---|---:|---:|
| Structural survivors | 20 | 20 |
| Passed the native stability gate | 17 | 17 |
| First failed at first-shot triviality | 6 | 4 |
| First failed at profile depth | 7 | 7 |
| Won three stars and passed the replay checks | 4/20 (20%) | 6/20 (30%) |
| Accepted per initial draw plus subsequent proposals | 4/2,282 (0.175%) | 6/2,566 (0.234%) |

The four original accepted routes were 9100, 9101, 9104 and 9110. Two additional lab fixtures passed. The profile and three-star solver search different aim points. Their shot counts show how much a different route can change the measured difficulty.

| Lab | Required | Cumulative removals in the calibration profile | Target depth | First profile shot reaching requirement | Three-star replay, removals after each shot |
|---:|---:|---|---:|---:|---|
| 9107 | 9 | 3, 5, 7, 8, 9, 10 | 6 | 5 | 3, 7, 9 |
| 9112 | 11 | 5, 6, 7, 8, 10, 11, 12 | 6 | 6 | 5, 7, 9, 11 |

A separate full-scene replay used those same aim points and the same calibrated goals. Level 9107 removed 3, 6 and 8 of the required 9. Level 9112 removed 5, 6, 8 and 9 of the required 11. Both simulations returned to READY with ammunition remaining. Separate full-scene routes then won three stars on both fixtures, using seven shots on 9107 and five on 9112. All six accepted fixtures have recorded full-scene wins. The eight-gate yield above uses the lite simulator. [Full-scene aim points, checksums and replays](../../tests/gameplay/alpine_spread_real/README.md)

Levels 9109, 9111, 9114, 9115 and 9117 still reached their calibrated goals too early in the profile. The three stability failures were the unchanged layouts 9102, 9105 and 9118. The extra successes establish an improvement for this seed. These measurements were taken on Linux. The owner skipped the planned Android playtest.

## Held-out seeds

For each seed below, the first amended ID was selected before its physics results were known. Both versions passed the short and long stability checks. The benchmark calibrated the required count separately for each layout. Each target depth was five shots, with an allowed range of four to six.

| Seed / ID | Base draws for slot | Amendment attempts | v0 cumulative removals (requirement) | Spread cumulative removals (requirement) | First qualifying shot, v0 → spread |
|---|---:|---:|---|---|---|
| 17 / 9103 | 13 | 2 | 2, 4, 5 (4) | 3, 6, 8 (7) | 2 → 3 |
| 42 / 9103 | 155 | 61 | 1, 3, 4 (3) | 3, 5, 7 (6) | 2 → 3 |
| 99 / 9106 | 263 | 6 | 2, 4, 5 (4) | 5, 7, 8, 9 (8) | 2 → 3 |

All three pairs reached the calibrated goal one shot later after the amendment. All six layouts still failed the depth gate. This sample covers one selected slot per seed. A later whole-chapter comparison on seed 104 accepted the same five layouts with both grammars. [Seed-104 native results and full-scene replays](generator_seed104.md)

## Reproduce

Run these commands from the repository root, using empty output directories. The separate sandbox names allow the two runs to proceed independently. Each output contains `generation.json`, `run.json`, `benchmark.json`, stage logs and the calibrated recipes and aim points for passing candidates.

Newly measured removal profiles include a `profile_calibration` record in both the per-level result and the summary. It gives the counting supply, target depth, computed quota and first crossing, including for F5 and F6 rejections. A computed quota below one has a null first crossing. The top-level `required` still records the quota applied to a fixture after those filters pass.

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 41 --grammar v0 --benchmark --sandbox control --out /tmp/alpine-control
python3 tools/gameplay/gen/alpine_lab.py --seed 41 --grammar spread --benchmark --sandbox spread --out /tmp/alpine-spread
```

For the measured comparison, the native gates ran in private sandboxes. Identical controls used the same native result in both columns. Changed candidates had their own stability, profile and subsequent gate logs. When the final foreground placement changed only level 9107, that fixture ran again from stability through exact replay. The headline denominator includes every original draw and attempted amendment, including unsuccessful placement attempts. The benchmark reports prefix-only rates when a run is limited to part of the chapter.

[Original seed-41 evidence and full-scene transfer](generator_v0.md) · [Generator usage and gate definitions](../../tools/gameplay/gen/README.md)
