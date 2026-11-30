# Fresh first-shot sweeps on Alpine lab fixtures

Across 11 previously accepted fixtures, the fresh sweep and the supplied winning-route openings found no shot above 65% of the calibrated goal. On the separate seed-2026 two-cap experiment, the stock profile reported 4/7 and the fresh sweep found 5/7 (71.4%). That fixture had already failed the subsequent depth gate.

## What the sweep measures

The stock Alpine removal profile scores opening candidates from a restored READY snapshot. It ranks the branches and replays a shortlist from a fresh start. Its first profile value is the largest removal count seen among those exact replays. Gate 5 compares that value with 65% of the calibrated removal requirement.

This diagnostic takes the stock opening list from the same settled board and fires **each listed aim as the first and only shot in a new lite Gameplay world**. It uses the base cannon, zero bonus shots, zero aim jitter, a beam setting of two and three points per eligible body (the center and two horizontal offsets). The stock generator deduplicates aim points and caps the list at 150. The goal is temporarily set to 999, as in the removal profiler, so reaching the fixture's ordinary goal does not end the measurement early. The supplied shot budget is the original profile target plus one. Godot 4.6 stable (`89cea1439`) ran Jolt at 60 fixed physics ticks per second on Linux.

A generated maximum means the best of that finite list of aim points. The tie count includes the first listed aim attaining the maximum. Separately supplied route openings provide additional observations and do not enlarge the generated list. These diagnostics leave the stock benchmark verdicts unchanged.

## Accepted fixtures

The sample contains the six accepted seed-41 spread fixtures, the two accepted ground-target layouts from the first comparison, and all three accepted fixtures from the later prospective comparison. Each row is one seed, layout variant and level ID. Reused lab IDs can describe different boards.

| Seed · layout · level | Goal | Profile shot budget | Stock opening | Generated aims | Fresh maximum | Tied for maximum | Supplied lite / full openings |
|---|---:|---:|---:|---:|---:|---:|---:|
| 41 · spread · 9100 | 7 | 4 | 2 | 84 | 4 | 1 | 2 / 2 |
| 41 · spread · 9101 | 12 | 5 | 7 | 99 | 7 | 1 | 5 / 3 |
| 41 · spread · 9104 | 18 | 5 | 9 | 93 | 9 | 1 | 9 / 8 |
| 41 · spread · 9107 | 9 | 7 | 3 | 81 | 3 | 1 | 3 / 2 |
| 41 · spread · 9110 | 7 | 5 | 3 | 96 | 3 | 11 | 4 / 3 |
| 41 · spread · 9112 | 11 | 7 | 5 | 72 | 5 | 4 | 5 / 5 |
| 17 · ground · 9103 | 8 | 6 | 2 | 96 | 3 | 6 | 4 / 3 |
| 42 · ground · 9103 | 7 | 6 | 3 | 81 | 3 | 2 | 3 / 3 |
| 101 · ground · 9112 | 12 | 7 | 4 | 87 | 4 | 1 | 4 / 2 |
| 103 · spread · 9108 | 10 | 6 | 3 | 69 | 3 | 7 | 2 / 3 |
| 103 · ground · 9108 | 11 | 6 | 3 | 72 | 3 | 6 | 2 / 4 |

All removal columns count goal items. The last column uses the first aim from each fixture’s verified lite and full-scene routes, both fired here in a fresh **lite** world. Two route slots may contain the same aim. Across 930 generated aim evaluations, two fixtures had maxima above the stock value. Seed 41 level 9100 rose from 2 to 4 of 7, and seed 17 level 9103 rose from 2 to 3 of 8.

Separately supplied route openings exceeded the generated maximum on three fixtures. The lite-route opening on seed 41 level 9110 removed 4 of 7 against a list maximum of 3. On seed 17 level 9103 it removed 4 of 8 against a maximum of 3. On seed 103’s ground layout, the full-route opening measured in lite removed 4 of 11 against a maximum of 3. The largest removal fraction observed across the accepted sample was 7/12 (58.3%), on seed 41 level 9101.

## Seed 2026, level 9106

These three layouts were selected to investigate the first-shot cascade. A and B are the two recorded aims used in the original comparison. All three runs used a profile budget of six shots.

| Layout | Goal | Stock opening | Generated aims | Fresh maximum | Tied for maximum | Fixed A / B |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary spread | 7 | 7 | 87 | 7 | 1 | 6 / 7 |
| Added ground pillar | 8 | 7 | 90 | 7 | 2 | 7 / 7 |
| Two rear caps moved | 7 | 4 | 87 | 5 | 1 | 5 / 4 |

On the two-cap layout, aim A was the sole generated aim to remove five pieces. An independent serial rerun of all 87 candidates reproduced the same maximum, tie count and aim. Its coordinates were (0.08403284102678299, 2.5289723873138428, 0.039961617439985275). The ordinary and added-pillar fixtures exceeded 65% in both protocols. Only the two-cap fixture crossed that boundary specifically in the fresh sweep. The original benchmark still records gate 6 as its first failure. [Seed-2026 fixture recipes and aims A/B](generator_first_shot.md)

## Reproduce an accepted fixture

Run this example from the repository root with Godot 4.6 stable. It generates and calibrates the seed-17 ground-target fixture, then measures the stock opening list and both archived route openings. The output JSON includes the fixture SHA-256, candidate count, maximum removals, number of ties, exact world-space coordinates of the first tied winner and the separate result for each supplied aim.

```sh
out=$(mktemp -d)
name=opening17-$$
python3 tools/gameplay/gen/alpine_lab.py --seed 17 --grammar spread --ground-target 9103 \
  --benchmark --level 9103 --sandbox "$name" --out "$out"
box="/tmp/ssbox/alpine-generator-v0-$(id -u)-$name"
cp "$out/9103/level_9103.json" "$box/tests/gameplay/levels/"
python3 - "$out" <<'PY'
import json, pathlib, sys
out = pathlib.Path(sys.argv[1])
lite = out / "9103/solution_9103.json"
full = pathlib.Path("tests/gameplay/alpine_ground_target_real/seed_17_9103.json")
aims = [json.loads(path.read_text())["shots"][0] for path in (lite, full)]
(out / "openings.json").write_text(json.dumps(aims))
PY
godot --headless --path "$box" --fixed-fps 60 -s res://tools/gameplay/probe_first_shot.gd \
  -- 9103 6 "$out/openings.json"
```

For other accepted layouts, substitute the seed, lab ID, arm, profile budget and corresponding proof paths. Omit `--ground-target` for ordinary spread. The numbered benchmark directory contains the calibrated fixture and lite route. The optional final argument takes world-space points at their original precision. A screenshot or coordinates rounded for a log are insufficient to reproduce the exact shot.

[Seed-41 spread fixtures and full routes](../../tests/gameplay/alpine_spread_real/README.md) · [Seed-17 and seed-42 ground-target routes](generator_ground_target.md)
