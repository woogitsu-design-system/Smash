# Fixed full-scene replays on Alpine 118/9107

All four fixed replays fired all four archived lite aims and fell short in the full Alpine scene. On the ground fixture, the spread-origin aims removed three more targets than on spread. The ground-origin aims removed nine on either fixture. The one conditional search per fixture produced a verified six-shot win on spread and a bounded miss on ground.

A later comparison used the same calibrated ground fixture to test two staged search orders. [Staged search results](generator_ground_target_118_staged.md)

Both calibrated fixtures had passed the lite benchmark and won their own four-shot lite replays. The spread fixture requires 13 removals from 14 counting items. Its ground counterpart adds one counting orange jam jar and requires 14 from 15. Both allow seven shots for three stars. The comparison kept each list’s world-space aim coordinates and firing order fixed across both fixtures. [Original pair and exact lite proofs](generator_ground_target_118_119.md)

The frozen plan used source `3150fd998c689088454c90b8d1c2d864e43997c6` and Godot `4.6.stable.official.89cea1439` on Linux, Jolt and fixed 60 fps. The plan SHA-256 was `1f5cb2566c924b6a83af02de627720d9f03b6c0cf2ba01a76505abe5442f3065`. Each fixed cell used a fresh process, full Alpine Gameplay with HUD disabled and stock prefix replay. Each cumulative count comes from an independent scene replayed with that shot prefix. A strict win requires three stars and every listed aim fired. [Frozen plan](generator_ground_target_118_full/plan.json) · [Evidence ledger](generator_ground_target_118_full/ledger.json)

## Fixed 2×2 comparison

| Archived four-aim list | Full spread fixture, goal 13 | Full ground fixture, goal 14 | Ground − spread at shot four | Shortfall, spread → ground |
|---|---|---|---:|---:|
| Spread lite | 5, 6, 6, 7 | 4, 5, 6, 10 | +3 | 6 → 4 |
| Ground lite | 3, 6, 8, 9 | 3, 6, 8, 9 | 0 | 4 → 5 |

The spread-origin line finished at 7/13 on spread and 10/14 on ground. The ground-origin line finished at 9/13 and 9/14. Each row tests the same aims against both fixtures, which differ by one counting item and one required removal. These results cover two existing routes on one calibrated pair.

## Conditional full-scene searches

The frozen plan allowed one search per fixture only if both fixed replays finished and missed. Both fixtures met that trigger. The search used beam width 1, one center aim per product, at most 150 candidates per expansion, the seven-shot three-star limit, zero jitter and extra shots, and jitter seed 1. The plan calls for a separate full-scene replay of a returned three-star route.

| Fixture | Bounded search outcome | Solver simulations | Shots / three-star limit | Independent full replay |
|---|---|---:|---:|---|
| Spread | Three-star winner, 13/13 | 121 | 6 / 7 | 4, 7, 8, 8, 12, 13 · 3★ |
| Ground | Bounded miss, best 12/14 | 172 | 7 / 7 | — |

The spread receipt includes a separate replay of all six exact aims. The ground row reports the best result of its single search with this setting and shot limit. The frozen plan reserved independent replay for a returned three-star route. [Spread replay proof](generator_ground_target_118_full/seed_118_spread_full_solution_9107.json) · [Ground bounded-search receipt](generator_ground_target_118_full/seed_118_ground_full_search_9107.json)

Godot logged Jolt job-limit warnings during the searches and resource cleanup notices at exit. Both searches produced completed receipts.

## Reproduce the comparison

Run from the root of a checkout containing both archives. Clear inherited `SOLVE_*` and `LAB_*` settings. The commands pin the measurement source and engine, preserve the calibrated goals, and write logs outside the source checkout. Both fixtures use one private imported sandbox in sequence, with a fresh process for each replay. [Lite inputs](generator_ground_target_118_119/SHA256SUMS) · [Full-scene archive](generator_ground_target_118_full/SHA256SUMS)

```bash
set -euo pipefail
archive="$PWD/docs/verification/generator_ground_target_118_119"
full_archive="$PWD/docs/verification/generator_ground_target_118_full"
study=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
(cd "$archive" && sha256sum -c SHA256SUMS)
(cd "$full_archive" && sha256sum -c SHA256SUMS)
git worktree add --detach "$study/source" 3150fd998c689088454c90b8d1c2d864e43997c6
cd "$study/source"
name="ground118-full-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
test ! -e "$box/data/levels/level_9107.json"

for fixture in spread ground; do
  for origin in spread ground; do
    input="$archive/seed_118_${fixture}_level_9107.json"
    cp "$input" "$box/tests/gameplay/levels/level_9107.json"
    proof="$archive/seed_118_${origin}_solution_9107.json"
    SOLVE_REAL=1 timeout 120 godot --headless --path "$box" --fixed-fps 60 \
      -s res://tools/gameplay/gen/replay_progress.gd -- 9107 "$proof" \
      > "$study/$fixture-$origin.log" 2>&1
    if rg -q 'SCRIPT ERROR:|Parse Error' "$study/$fixture-$origin.log"; then exit 1; fi
    cmp "$input" "$box/tests/gameplay/levels/level_9107.json"
    rg '^REPLAY ' "$study/$fixture-$origin.log"
  done
done
```

With the same worktree and sandbox, run this block to reproduce the conditional searches. It runs one search per fixture with two completed fixed misses. A fresh process checks any new solver win.

```bash
for fixture in spread ground; do
  decision=$(python3 - "$study/$fixture-spread.log" "$study/$fixture-ground.log" <<'PY_CHECK'
import json
import sys
from pathlib import Path

search = True
for name in sys.argv[1:]:
    records = [json.loads(line[7:]) for line in Path(name).read_text().splitlines()
               if line.startswith("REPLAY ")]
    assert len(records) == 1
    result = records[0]
    if result["won"] or "unfired_prefix" in result or len(result["removed"]) != 4:
        search = False
print("search" if search else "skip")
PY_CHECK
  )
  test "$decision" = search || continue
  cp "$archive/seed_118_${fixture}_level_9107.json" "$box/tests/gameplay/levels/level_9107.json"
  out="$study/search-$fixture"
  mkdir "$out"
  status=0
  SOLVE_REAL=1 SOLVE_BEAM=1 SOLVE_OFFSETS=1 SOLVE_JITTER=0 SOLVE_SEED=1 SOLVE_EXTRA=0 \
    timeout 300 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tests/gameplay/slow_solvability.gd -- 9107 9107 "$out" \
    > "$out/search.log" 2>&1 || status=$?
  printf '%s\n' "$status" > "$out/search.exit"
  if rg -q 'SCRIPT ERROR:|Parse Error' "$out/search.log"; then exit 1; fi
  python3 - "$out/solution_9107.json" "$status" <<'PY_PROOF'
import json
import sys
from pathlib import Path

proof = json.loads(Path(sys.argv[1]).read_text())
assert proof["level"] == 9107
if sys.argv[2] == "0":
    assert proof["solved"] is True and proof["stars"] == 3
    assert 1 <= proof["shots_used"] == len(proof["shots"]) <= 7
else:
    assert sys.argv[2] == "1" and proof["solved"] is False
PY_PROOF
  case "$status" in
    0)
      SOLVE_REAL=1 timeout 120 godot --headless --path "$box" --fixed-fps 60 \
        -s res://tools/gameplay/gen/replay_progress.gd -- 9107 "$out/solution_9107.json" \
        > "$out/replay.log" 2>&1
      if rg -q 'SCRIPT ERROR:|Parse Error' "$out/replay.log"; then exit 1; fi
      python3 - "$out" <<'PY_REPLAY'
import json
import sys
from pathlib import Path

out = Path(sys.argv[1])
proof = json.loads((out / "solution_9107.json").read_text())
records = [json.loads(line[7:]) for line in (out / "replay.log").read_text().splitlines()
           if line.startswith("REPLAY ")]
assert len(records) == 1
result = records[0]
assert result["won"] is True and "unfired_prefix" not in result
assert len(result["removed"]) == len(proof["shots"]) and result["removed"][-1] >= proof["required"]
print(result)
PY_REPLAY
      ;;
    1) rg '^FAIL level 9107 no solution within 7 shots' "$out/search.log" ;;
    *) exit "$status" ;;
  esac
done
```

To replay the archived full-scene winner in that sandbox, use the spread fixture and the recorded six-aim proof.

```bash
cp "$archive/seed_118_spread_level_9107.json" "$box/tests/gameplay/levels/level_9107.json"
SOLVE_REAL=1 timeout 120 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- 9107 "$full_archive/seed_118_spread_full_solution_9107.json" \
  > "$study/archived-spread-full.log" 2>&1
expected='REPLAY {"removed":[4,7,8,8,12,13],"won":true}'
test "$(rg '^REPLAY ' "$study/archived-spread-full.log")" = "$expected"
printf '%s\n' "$expected"
```
