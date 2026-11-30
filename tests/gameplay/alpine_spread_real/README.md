# Alpine spread lab full-scene replays

These exact aim points belong to seed 41 of the `spread` generator. Each route
uses the base cannon, zero jitter and the level's normal three-star shot limit.
The measurements use Godot 4.6 stable with Jolt, 60 fixed frames per second,
the full gameplay scene and no HUD. The lab's lite benchmark uses its own
recorded aim points. Levels 9100, 9101, 9104 and 9110 have byte-identical
calibrated fixtures in the seed-41 v0 and spread benchmarks.

## Reproduce a route

Run from the repository root. Set `bench` to an existing seed-41 spread
benchmark output. With the spread grammar from PR #26, generate the first 13 candidates to include all six IDs:

```sh
bench=/tmp/alpine-spread-41
python3 tools/gameplay/gen/alpine_lab.py --grammar spread --seed 41 \
  --benchmark --limit 13 --out "$bench"
```

Import a disposable sandbox once, then copy each calibrated fixture from its
numbered benchmark subdirectory. The top-level level files contain the goals
from before calibration. Run Godot directly against the prepared sandbox:

```sh
box_name="alpine-spread-replay-$$"
tools/sandbox.sh "$box_name" import
box="/tmp/ssbox/$box_name"
for id in 9100 9101 9104 9107 9110 9112; do
  cp "$bench/$id/level_$id.json" "$box/tests/gameplay/levels/"
  SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/gen/replay_progress.gd -- "$id" \
    "$box/tests/gameplay/alpine_spread_real/solution_$id.json"
done
```

The `REPLAY` record lists cumulative removals after each shot. A value of
`"won": true` confirms every input fired and the final shot earned three stars.
Each prefix starts from a fresh level instance.

| Lab ID | Goal | Full-scene progress | Shots used / three-star limit | Solver beam / offsets |
| --- | ---: | --- | ---: | ---: |
| 9100 | 7 pieces | 2, 7 | 2 / 4 | First two shots of the lite route |
| 9101 | 12 pieces (92%) | 3, 8, 10, 11, 13 | 5 / 5 | 1 / 1 |
| 9104 | 18 pieces | 10, 14, 17, 18 | 4 / 5 | 1 / 1 |
| 9107 | 9 tagged | 2, 2, 4, 6, 7, 8, 9 | 7 / 7 | 1 / 1 |
| 9110 | 7 ice | 3, 4, 6, 8 | 4 / 5 | 1 / 1 |
| 9112 | 11 pieces | 5, 8, 9, 10, 11 | 5 / 7 | 3 / 5 |

The exact byte hashes for the calibrated benchmark inputs can be checked before
replay with:

```sh
(cd "$bench" && sha256sum -c <<'SUMS'
4912ebd39b08752b5a81b99c3808ef8100f0960c6aa61b8e05def0e3ab9e91cc  9100/level_9100.json
b885728e8a82b3f5a8437393144619a4e28e1ab088f5c207478aae44e1729695  9101/level_9101.json
34925cccd67301b497c5ab68a492b8540784ba0c54e5a33b7fe1e282d927c199  9104/level_9104.json
fed70e28619d3248e3f2ba4414f075d15eb575968b2dbdf33833d69587559cad  9107/level_9107.json
9557b6c751951b5bdf58179c6acf2530aab525f1792d4a9d64dd96e5c901ab66  9110/level_9110.json
beb5f9a048072f14171096b80f7d734b601915cf065a76cd115e2db3f03a23db  9112/level_9112.json
SUMS
)
```
