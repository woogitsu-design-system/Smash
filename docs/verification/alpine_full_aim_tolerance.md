# Full-scene Alpine routes under 3 cm directional shifts

On four calibrated Alpine fixtures, the archived beam-1, one-aim routes kept their three-star wins on **7/32** shifted replays. The archived beam-3, five-aim routes kept them on **2/32**. All eight unshifted controls reproduced their exact three-star results. The paired comparison covers these particular aim sequences on the same four boards. [Original solver matrix and exact archives](alpine_full_solver_matrix.md)

## Unshifted controls

The two settings use one center aim or five aim samples per product, and retain one or three partial routes during search. The original search produced a fixed route for each board and setting. This follow-up replayed those routes without adding search, extra shots or adjustments in response to what happened on the board.

| Fixture | Required | 1/1 control removals | 3/5 control removals | Prescribed aims, 1/1 and 3/5 |
|---|---:|---|---|---|
| 105 / 9103 relocated | 10 | 4, 7, 10 | 6, 8, 10 | 3 and 3 |
| 109 / 9105 relocated | 12 | 5, 7, 9, 12 | 5, 9, 12 | 4 and 3 |
| 110 / 9111 relocated | 9 | 4, 6, 7, 10 | 4, 8, 9 | 4 and 3 |
| 111 / 9105 ordinary | 10 | 3, 7, 9, 10 | 3, 7, 10 | 4 and 3 |

## Eight directional shifts per route

Each direction adds the same 0.03 m world-space vector to every aim. Positive and negative directions use world X and Y. Z stays fixed. Axial directions have one component of ±0.03 m. For diagonals, both components have magnitude `0.03 / sqrt(2)` m, giving the same vector length. This measures a consistent directional bias on a fixed route. Earlier fixed-route work sampled a fresh X and Y offset for each aim. [Earlier fixed-route probe](rooftop_fixed_aim.md)

Each lane ran in a fresh Godot process with the full scene, the base cannon and the HUD disabled. The replay harness starts a fresh simulation for each successive prefix. A strict win requires both a three-star victory and every prescribed aim to fire. Every board allowed six shots for three stars. The prescribed routes used three or four, so a miss could leave ammunition available.

The table reports the final removal count for each complete input. **Bold** marks a strict three-star win. A dagger marks an early terminal state and gives the last completed prefix count.

| Fixture | Beam/aims | +X | −X | +Y | −Y | +X +Y | +X −Y | −X +Y | −X −Y | Strict wins |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 105 / 9103 relocated | 1/1 | 8 | 9 | **10** | 8 | 8 | 8 | 9 | **10** | 2/8 |
| 105 / 9103 relocated | 3/5 | 5 | 8 | 7 | 5 | 4 | 6 | 6 | 8 | 0/8 |
| 109 / 9105 relocated | 1/1 | **12** | 10 | 11 | 10 | 9 | **12** | 9 | 9 | 2/8 |
| 109 / 9105 relocated | 3/5 | 9 | 8 | 9 | 10 | 10 | 9 | **12** | 8 | 1/8 |
| 110 / 9111 relocated | 1/1 | 6 | 6 | **10** | 7 | 7 | 8 | 7 | 9† | 1/8 |
| 110 / 9111 relocated | 3/5 | 7 | 7 | 6 | 5 | **9** | 5 | 4 | 5 | 1/8 |
| 111 / 9105 ordinary | 1/1 | 8 | 6 | 5 | 7 | **10** | **10** | 7 | 5 | 2/8 |
| 111 / 9105 ordinary | 3/5 | 8 | 8 | 7 | 4 | 4 | 5 | 7 | 6 | 0/8 |

The 64 shifted lanes form **32 board-and-direction pairs**. Seven paired directions won strictly only with the 1/1 route and two only with the 3/5 route. Zero pairs won on both routes. Neither route won strictly in the other 23 pairs, including the early terminal. The 1/1 minus 3/5 strict-win differences were +2, +1, 0 and +2 on seeds 105, 109, 110 and 111, respectively. All 72 primary replays completed with usable records.

### Early terminal on seed 110

For 110's 1/1 route with the −X −Y shift, the primary replay reported prefix counts of 3, 6 and 9, with `unfired_prefix:4`. It remains outside the strict win count for the four-aim list. After the primary table closed, a new Godot process replayed only the first three shifted aims on the same calibrated board. All three fired, removing 3, 6 and 9 and earning three stars. This was the only early terminal lane eligible for a separate prefix check.

## What the comparison measures

On seed 105, both routes prescribed three aims. The 1/1 route won on two shifted directions and the 3/5 route won on none. On the other three fixtures the 1/1 route prescribed four aims and the 3/5 route prescribed three. The fourth aim changes how many shots receive the perturbation and how many prescribed shots remain to reach the goal. The tested settings also changed both beam width and aim sampling. These measurements cannot isolate the effect of either setting or of route length. The solver's staged rules use exact replay success to choose when to stop. This sensitivity follow-up adds no aim-tolerance criterion to those rules.

## Reproduce the primary comparison

The fixture and unshifted proof files are in the [matrix archive](../../tests/gameplay/alpine_full_solver_matrix/). The premeasurement manifest for this comparison had SHA-256 `7c588f943be65574930ecfd875a8aa858a4a3a7d5cd6ebae47f35ab8dee92f6a`. The source was `0573c20e84484c296fa13c3d30b42604faeba7b9` and the engine was Godot `4.6.stable.official.89cea1439` on Linux with Jolt at fixed 60 fps. Run from the root of the checkout containing this report and the matrix archive. Clear any inherited `SOLVE_*` and `LAB_*` settings.

```sh
set -eu
proofs="$PWD/tests/gameplay/alpine_full_solver_matrix"
scratch=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
(cd "$proofs" && sha256sum -c SHA256SUMS)
git worktree add --detach "$scratch/source" 0573c20e84484c296fa13c3d30b42604faeba7b9
cd "$scratch/source"

python3 - "$proofs" "$scratch/lanes" <<'PY'
import json
import sys
from decimal import Decimal, localcontext
from pathlib import Path

proofs, output = map(Path, sys.argv[1:])
radius = Decimal("0.03")
zero = Decimal(0)
with localcontext() as context:
    context.prec = 60
    d = radius / Decimal(2).sqrt()
with localcontext() as context:
    context.prec = 100
    moves = {
        "exact": (zero, zero),
        "x-pos": (radius, zero), "x-neg": (-radius, zero),
        "y-pos": (zero, radius), "y-neg": (zero, -radius),
        "x-pos-y-pos": (d, d), "x-pos-y-neg": (d, -d),
        "x-neg-y-pos": (-d, d), "x-neg-y-neg": (-d, -d),
    }
    for board in sorted(proofs.glob("seed_*")):
        for route in ("beam1_offset1_full", "beam3_offset5_full"):
            with (board / f"{route}.json").open() as source:
                raw = json.load(source, parse_float=Decimal)["shots"]
            shots = [[Decimal(value) for value in point] for point in raw]
            dest = output / board.name / route
            dest.mkdir(parents=True)
            for name, (dx, dy) in moves.items():
                points = [(x + dx, y + dy, z) for x, y, z in shots]
                lines = [
                    "    [" + ", ".join(format(value, "f") for value in point) + "]"
                    for point in points
                ]
                (dest / f"{name}.json").write_text(
                    '{\n  "shots": [\n' + ",\n".join(lines) + "\n  ]\n}\n"
                )
PY

for case_dir in "$proofs"/seed_*; do
  case_name=${case_dir##*/}
  seed=${case_name#seed_}
  seed=${seed%%_*}
  fixture=$(find "$case_dir" -maxdepth 1 -name 'level_*.json')
  id=${fixture##*/level_}
  id=${id%.json}
  name="alpine-aim-tolerance-$seed-$$"
  tools/sandbox.sh "$name" import
  box="/tmp/ssbox/$name"
  cp "$fixture" "$box/tests/gameplay/levels/"
  for route in beam1_offset1_full beam3_offset5_full; do
    for lane in exact x-pos x-neg y-pos y-neg x-pos-y-pos x-pos-y-neg x-neg-y-pos x-neg-y-neg; do
      aim="$scratch/lanes/$case_name/$route/$lane"
      status=0
      SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
        -s res://tools/gameplay/gen/replay_progress.gd -- "$id" "$aim.json" > "$aim.log" 2>&1 || status=$?
      printf '%s\n' "$status" > "$aim.exit"
    done
  done
done
```

A valid primary result has exit zero and one `REPLAY` line. For a strict win, `won` must be true, the removal array must have one count per aim and `unfired_prefix` must be absent. Keep early terminal and incomplete results separate when tallying the directions.

To reproduce the separate prefix check, keep the first three points from `lanes/seed_110_level_9111_relocated/beam1_offset1_full/x-neg-y-neg.json` under the scratch directory. Preserve their coordinates and order in a new shots JSON. Load the same calibrated level 9111 in its seed-110 sandbox and replay the shortened JSON in a fresh process.
