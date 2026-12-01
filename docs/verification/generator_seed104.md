# Whole-chapter comparison of v0 and spread on seed 104

Both grammars accepted the same five Alpine lab boards out of 20 on this prospectively selected seed. Spread made 327 additional proposals and changed four boards. All four still failed a native gate. The earlier seed-41 comparison found two additional accepted boards with spread. Together the two chapters show that the gain depends on the seed. [Seed-41 results and original spread rule](generator_spread.md)

The base generator made 3,663 draws. Of these, 2,813 failed static layout checks, 510 failed visibility, 320 failed novelty and 20 reached native validation. Spread tried amendments on ten slots. Four of those trials produced revised boards, with 323 rejected proposals across the search. There were no benchmark execution errors. The sixteen unmodified inputs produced identical fixture bytes and terminal gate records across independent native runs.

| Native results | v0 | Spread |
|---|---:|---:|
| First rejected at gate 4 (stability) | 1 | 1 |
| First rejected at gate 5 (first-shot fraction) | 6 | 5 |
| First rejected at gate 6 (profile depth) | 8 | 9 |
| First rejected at gate 7 (three-star solve or replay) | 0 | 0 |
| First rejected at gate 8 (consecutive shots without progress) | 0 | 0 |
| Passed all eight gates | 5/20 (25%) | 5/20 (25%) |
| Accepted per proposal | 5/3,663 (0.137%) | 5/3,990 (0.125%) |

The optional random-play screen later evaluated the five accepted layouts. [Seed-104 F9 results and raw evidence](alpine_seed104_random_play.md)

## All 20 paired outcomes

| Lab ID | Target depth | Initial draws | Spread attempts | Changed layout | v0 | Spread |
|---:|---:|---:|---:|:---:|---|---|
| 9100 | 3 | 3 | 0 | — | 3★ in 2 shots | 3★ in 2 shots |
| 9101 | 4 | 13 | 0 | — | Gate 6 | Gate 6 |
| 9102 | 4 | 77 | 0 | — | 3★ in 2 shots | 3★ in 2 shots |
| 9103 | 5 | 193 | 7 | Yes | Gate 5 | Gate 6 |
| 9104 | 4 | 9 | 0 | — | 3★ in 3 shots | 3★ in 3 shots |
| 9105 | 5 | 378 | 0 | — | Gate 6 | Gate 6 |
| 9106 | 5 | 12 | 32 | — | Gate 6 | Gate 6 |
| 9107 | 6 | 24 | 1 | Yes | Gate 5 | Gate 6 |
| 9108 | 5 | 23 | 0 | — | Gate 6 | Gate 6 |
| 9109 | 7 | 32 | 16 | Yes | Gate 6 | Gate 5 |
| 9110 | 4 | 3 | 0 | — | Gate 5 | Gate 5 |
| 9111 | 5 | 130 | 64 | — | Gate 5 | Gate 5 |
| 9112 | 6 | 247 | 16 | — | Gate 6 | Gate 6 |
| 9113 | 5 | 19 | 0 | — | 3★ in 4 shots | 3★ in 4 shots |
| 9114 | 6 | 280 | 32 | — | Gate 5 | Gate 5 |
| 9115 | 6 | 151 | 64 | — | Gate 5 | Gate 5 |
| 9116 | 5 | 135 | 0 | — | 3★ in 4 shots | 3★ in 4 shots |
| 9117 | 7 | 179 | 0 | — | Gate 6 | Gate 6 |
| 9118 | 6 | 896 | 32 | — | Gate 4 | Gate 4 |
| 9119 | 8 | 859 | 63 | Yes | Gate 6 | Gate 6 |

## Four revised layouts

| Lab ID | Counting products, v0 → spread | v0 removal profile | Spread removal profile |
|---:|---:|---|---|
| 9103 | 3 → 8 | 2, 3 | 3, 5, 7, 8 |
| 9107 | 4 → 9 | 2, 4 | 3, 7, 9 |
| 9109 | 7 → 10 | 3, 5, 6, 7 | 6, 8, 10 |
| 9119 | 5 → 9 | 2, 4, 5 | 2, 6, 8, 9 |

The calibration changes the required count as well as the layout. On 9103 and 9107 the first-shot fraction fell from 2/2 to 3/7 and from 2/3 to 3/8, respectively. Both amended layouts advanced to the depth test and both reached their requirement too early. On 9109 the fraction rose from 3/6 to 6/9 and the amended board stopped one gate earlier. On 9119 the first qualifying shot moved from the second to the third, still below the allowed range of seven to nine. All eight v0 and nine spread depth rejections were early. Calibration caps the requirement at a count already reached by the target shot in the same bounded profile.

Both versions of 9118 failed the short no-shot test at 12.55 mm displacement from the authored position. They stopped before the long test. Every other layout passed both stability checks, giving 38 completed long checks in 40 native runs.

A later static check inspected 24 possible placements for one dependent target on 9103. Four met the stock layout checks. All four exceeded the prespecified visibility difference for a paired physics measurement. [Static feasibility](alpine_104_9103_support_feasibility/README.md)

A separate trial kept the authored supports and shifted a single counting item by 10 mm in either X direction. All three profiles reached the requirement on shot three. [Symmetric offset trial](alpine_104_9103_contact_alignment.md)

## Exact routes in the full Alpine scene

The ten winning lite lines came from five distinct calibrated layouts. Both arms of every pair had the same fixture and exact aim sequence, and each arm was independently replayed in the full scene. On 9104 the three recorded shots achieved three stars in both arms. The other four distinct lines finished below the requirement. This check measured direct route transfer. A separate follow-up found and replayed three-star routes on the four boards whose original aims fell short. [All five full-scene routes and exact aim files](generator_seed104_full.md)

| Lab ID | Required | Exact lite replay | Same aim points in full Alpine scene |
|---:|---:|---|---|
| 9100 | 4 | 2, 4 | 2, 2 |
| 9102 | 3 | 1, 3 | 0, 1 |
| 9104 | 7 | 2, 6, 8 | 3, 6, 7 |
| 9113 | 16 | 7, 11, 14, 16 | 6, 9, 10, 14 |
| 9116 | 12 | 6, 11, 11, 12 | 5, 9, 10, 10 |

## Method

Seed 104 and all 20 chapter positions were selected before native simulation. Both grammars started from the same v0 draw sequence. Only levels 9103, 9107, 9109 and 9119 changed their emitted layout in the spread arm. The comparisons pair each slot with itself. All 40 candidates ran independently in Godot 4.6 stable (`89cea1439`) on Linux at 60 fixed physics ticks per second. Each slot used the targeted benchmark. Surviving the 3.5-second no-shot check triggered a 20-second check before the removal profile. Later gates ran only after all preceding gates had passed.

The benchmark calibrated the required count separately for each candidate, capped by one spare counting item. Gate 5 evaluates the first-shot removal count found by the bounded profile. Gate 6 checks the first profile shot reaching the calibrated goal against the slot target, with one shot of tolerance. Passing all eight gates requires a three-star base-cannon solve and an exact prefix replay with no consecutive zero-progress shots. The resulting pass rate measures this chapter under the lite simulation. [Generator and gate definitions](../../tools/gameplay/gen/README.md) · [Opening-sampling limits](generator_first_shot_sweep.md)

Before any full-scene replay, a secondary check was specified for every accepted arm. It fires the recorded lite aim points in the full Alpine scene with the HUD disabled, zero jitter and no additional inputs. Each prefix starts on a fresh level. These replays measure route transfer independently of the eight native gates.

## Reproduce

Start from the repository root at revision `8a8b012` with Godot 4.6 stable on the path. These commands collect one complete report per grammar with the same long-stability coverage as the distributed run. Individual slot outputs contain native logs, calibrated fixtures and recorded solutions when the candidate reaches those stages.

```sh
study=$(mktemp -d)
for grammar in v0 spread; do
  box="chapter104-$grammar-$$"
  python3 tools/gameplay/gen/alpine_lab.py --seed 104 --grammar "$grammar" \
    --benchmark --stage-timeout 3600 --level 9100 --sandbox "$box" --out "$study/$grammar"
  for id in $(seq 9101 9119); do
    python3 tools/gameplay/gen/alpine_lab.py --seed 104 --grammar "$grammar" \
      --benchmark --stage-timeout 3600 --resume --level "$id" --sandbox "$box" --out "$study/$grammar"
  done
done
```

To repeat the full-scene transfer for a winning arm, copy its calibrated file into a separate sandbox and use the corresponding lite solution. Replace the ID to check the other winning lines.

```sh
id=9104
bench="$study/spread"
box_name="chapter104-full-$$"
tools/sandbox.sh "$box_name" import
box="/tmp/ssbox/$box_name"
cp "$bench/$id/level_$id.json" "$box/tests/gameplay/levels/"
SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- "$id" "$bench/$id/solution_$id.json"
```

A [shot-by-shot follow-up on rejected slot 9119](alpine_9119_depth_trace.md) replays the exact early goal-reaching lines in both lite and full scenery.
