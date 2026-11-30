# Single ground-target comparisons on Alpine seeds 118–119

Adding one counting product raised the computed goal by one on both boards. Each arm passed the lite benchmark on one of the two selected slots. Both seed-118 layouts passed all eight gates, and both seed-119 layouts stopped at the intended-depth gate.

Before native simulation, each seed selected the lowest level ID with an accepted ordinary spread amendment. The ground arm added one independently supported counting item directly on the deck. Both selected slots accepted an addition, and the other 19 levels per seed emitted identical bytes between arms. The historical goal audit motivated the test. The four new raw layouts had different platform and product records from every available fixture in the audit’s 75 benchmark rows. [Earlier prospective comparison](generator_ground_target_prospective.md) · [Archived goal limits](generator_goal_limits.md)

The generation and benchmark inputs match revision `81b3f981232e8953fc6069794c5b0763a9503a8b`. The selection ledger SHA-256 is `68fafda55ead1b8c70bf5d44b7c159707b3f16ff77297454861695af8750317c`. Godot `4.6.stable.official.89cea1439` ran Jolt at fixed 60 fps on Linux. [Selection ledger](generator_ground_target_118_119/selection.json) · [Evidence ledger](generator_ground_target_118_119/ledger.json)

| Seed / level | Target shot | Counting supply, spread → ground | Added item at (x, z), m | Initial draws | Spread attempts | Ground attempts | Total proposals, spread / ground |
|---|---:|---:|---|---:|---:|---:|---:|
| 118 / 9107 | 6 | 14 → 15 | Orange jam jar at (0.4, 0.8) | 91 | 1 | 9 | 92 / 101 |
| 119 / 9105 | 5 | 12 → 13 | Red jam jar at (0.0, 0.0) | 184 | 1 | 5 | 185 / 190 |

## Lite benchmark results

The benchmark applies short and extended no-shot settling, produces a cumulative removal profile, then checks the first-shot share and intended depth. Arms passing those checks enter the three-star lite solver and exact replay. The profile’s first qualifying shot and the solver’s replay length measure different shot sequences.

| Seed / level and arm | No-shot settling, 210 / 1,200 ticks | Cumulative profile | Computed goal | First qualifying profile shot | First failed gate | Exact lite replay |
|---|---|---|---:|---:|---|---|
| 118 / 9107 spread | Pass / pass | 5, 6, 11, 12, 13, 14 | 13 | 5 | All eight passed | 5, 9, 11, 13 · 3★ in 4 of 7 shots |
| 118 / 9107 ground | Pass / pass | 4, 7, 9, 11, 12, 14, 14 | 14 | 6 | All eight passed | 4, 8, 12, 14 · 3★ in 4 of 7 shots |
| 119 / 9105 spread | Pass / pass | 5, 9, 11, 12 | 11 | 3 | F6 | — |
| 119 / 9105 ground | Pass / pass | 5, 9, 12, 13 | 12 | 3 | F6 | — |

On 118, the addition raised the goal by one and moved the qualifying profile shot from five to six, its intended depth. Both arms passed the benchmark and exact replay in four shots. The initial spread benchmark attempt stopped before native stages because the results directory could not be created on a full disk. It resumed on the same frozen inputs and then produced the recorded terminal result.

On 119, both first shots passed the first-shot share check. Both profiles reached the computed goal on shot three, earlier than the allowed range of shots four through six. The benchmark stopped at F6 before it wrote a calibrated fixture or entered the solver and replay.

A later paired measurement selected seed 119’s level 9115 for its smaller counting supply. [Low-supply comparison](generator_ground_target_119_low_supply.md)

The replay column records exact lite routes on Linux. Acceptance counts apply to one selected slot per seed.

The seed-118 fixtures and exact lite aim lists were also tested in a separate full-scene comparison. [Full-scene replays and search results](generator_ground_target_118_full.md)

## Reproduce the selected arms

Run from the repository root with the pinned Linux Godot build on `PATH`. The commands regenerate both arms, verify the frozen raw fixtures, then print the single-level benchmark receipts. Passing arms store their calibrated fixture and exact lite proof in the numbered output directory.

```bash
set -euo pipefail
archive="$PWD/docs/verification/generator_ground_target_118_119"
study=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
(cd "$archive" && sha256sum -c SHA256SUMS)
git worktree add --detach "$study/source" 81b3f981232e8953fc6069794c5b0763a9503a8b
cd "$study/source"
box_name="ground-next-$$"
for case in '118 9107' '119 9105'; do
  read -r seed level <<< "$case"
  for arm in spread ground; do
    amendment=()
    if [ "$arm" = ground ]; then
      amendment=(--ground-target "$level")
    fi
    out="$study/$seed-$arm"
    python3 -B tools/gameplay/gen/alpine_lab.py --seed "$seed" --grammar spread \
      "${amendment[@]}" --benchmark --level "$level" --sandbox "$box_name" --out "$out"
    cmp "$archive/seed_${seed}_${arm}_level_${level}.json" "$out/level_$level.json"
    cat "$out/$level/result.json"
  done
done
```

Each archived seed-118 fixture matches its calibrated file byte for byte. To run the saved lite routes in the same private sandbox, use the matching fixture and proof for each arm.

```bash
box="/tmp/ssbox/alpine-generator-v0-$(id -u)-$box_name"
for arm in spread ground; do
  cp "$archive/seed_118_${arm}_level_9107.json" "$box/tests/gameplay/levels/level_9107.json"
  SOLVE_REAL=0 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/gen/replay_progress.gd -- 9107 "$archive/seed_118_${arm}_solution_9107.json" \
    > "$study/replay-$arm.log" 2>&1
  if [ "$arm" = spread ]; then
    expected='REPLAY {"removed":[5,9,11,13],"won":true}'
  else
    expected='REPLAY {"removed":[4,8,12,14],"won":true}'
  fi
  test "$(grep '^REPLAY ' "$study/replay-$arm.log")" = "$expected"
  printf '%s\n' "$expected"
done
```
