# Full-scene follow-up on Alpine seeds 115–117

The [24-attempt cap study](alpine_relocation_cap24.md) found five distinct fixtures with verified three-star routes in lite. Replaying those exact lite aims in the full Alpine scene won on **1/5** fixtures, the relocated seed-115 board. This exploratory follow-up searched for full-scene routes on the four fixtures whose fixed transfers missed. It used the same calibrated boards, base cannon and six-shot three-star budgets. The follow-up found and independently replayed three-star routes on all four misses. Together with the one strict transfer, **5/5** accepted fixtures have verified full-scene wins.

## Full-scene results

Each count is from an independent replay of that shot prefix. The final column counts simulations in each successful search. The original fixed transfer results come from the cap study.

| Seed / level and exact winning aims | Required | Original lite aims in full scene | Winning route in full scene | Shots / three-star limit | Search beam / offsets | Winning search simulations |
|---|---:|---|---|---:|---:|---:|
| [115 / 9103 ordinary](../../tests/gameplay/alpine_relocation_cap24_full/seed_115_level_9103_ordinary_full.json) | 7 | 4, 5, 6 | 2, 6, 7 | 3 / 6 | 1 / 1 | 56 |
| [115 / 9103 exhaustive](../../tests/gameplay/alpine_relocation_cap24/seed_115_level_9103_exhaustive_lite.json) | 7 | 3, 5, 7 | 3, 5, 7 | 3 / 6 | — | — |
| [116 / 9105 ordinary](../../tests/gameplay/alpine_relocation_cap24_full/seed_116_level_9105_ordinary_full.json) | 11 | 4, 5, 7, 8 | 7, 8, 10, 10, 11 | 5 / 6 | 1 / 1 | 60 |
| [116 / 9105 exhaustive](../../tests/gameplay/alpine_relocation_cap24_full/seed_116_level_9105_exhaustive_full.json) | 11 | 4, 5, 8, 10 | 7, 9, 10, 10, 11 | 5 / 6 | 1 / 1 | 62 |
| [117 / 9108 ordinary](../../tests/gameplay/alpine_relocation_cap24_full/seed_117_level_9108_ordinary_full.json) | 12 | 5, 8, 10, 10 | 4, 9, 11, 12 | 4 / 6 | 3 / 5 | 831 |

The first search on each original miss used beam width 1 and one center aim per product. Three fixtures won at that setting. On seed 117 the initial search used 94 simulations and finished with a best count of 11 of 12 after the six-shot budget. The second search used beam width 3 and five candidate offsets per product and found a four-shot winner in 831 simulations. Across the four fixtures, the five searches used 1,103 simulations.

The searches used no extra shots and zero aim jitter. Each archived winner was replayed in a separate Godot process. A verified three-star replay fired every recorded aim and reached the calibrated requirement. This follow-up evaluates only fixtures that had already passed the lite gates. The strict transfer outcome in the cap study remains **1/5**.

A later trace isolated the first archived lite aim on 115 / 9103 ordinary and recorded counted IDs in both modes. [First-prefix trace](alpine_115_9103_first_prefix.md)

## Reproduce the full-scene checks

Use the pinned revision `26984ab9a4a0255c7db2e80ab6e21c56e8824b47` on Linux with Godot `4.6.stable.official.89cea1439` and fixed 60 fps. Use the calibrated outputs from the [cap study commands](alpine_relocation_cap24.md#reproduce-the-measurements). The first command block there sets `study` to the directory that holds the seed and arm outputs and moves to the pinned checkout. Set `report_checkout` to the path of the checkout containing this report and its aim files.

| Seed / fixture | Calibrated SHA-256 |
|---|---|
| 115 ordinary | `86600482f3e9013c84130ec6278c7fdc5caf36bf9d934acb9490887c9e0597e5` |
| 115 exhaustive | `590a29367e2fd84ae0a9ffd9070d08d42ab4fc21d17539d50633862547e905a6` |
| 116 ordinary | `b0612be2c8226ef8615bf943a000bdcc5ea3efca0bffe5a57d223f0661d43efd` |
| 116 exhaustive | `351fdd06a6882af4b5a7e914baf2b89d7b703774db368f786a92368bca66d6aa` |
| 117 ordinary | `390689547a9c6d63af85cb1d0f9e88e2cdd9c5d3964f762bb7ed9d4e248b250f` |

Run from the pinned checkout. For another route, change `seed`, `id` and `arm` to match the results table and verify the printed calibrated hash before replay.

```sh
set -eu
test "$(git rev-parse HEAD)" = 26984ab9a4a0255c7db2e80ab6e21c56e8824b47
test "$(godot --version)" = 4.6.stable.official.89cea1439
seed=116
id=9105
arm=exhaustive
name="cap24-followup-$seed-$id-$arm-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
fixture="$study/$seed-$arm/$id/level_$id.json"
sha256sum "$fixture"
cp "$fixture" "$box/tests/gameplay/levels/"
proof="$report_checkout/tests/gameplay/alpine_relocation_cap24_full/seed_${seed}_level_${id}_${arm}_full.json"
if [ "$seed" = 115 ] && [ "$arm" = exhaustive ]; then
  proof="$report_checkout/tests/gameplay/alpine_relocation_cap24/seed_115_level_9103_exhaustive_lite.json"
fi
SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- "$id" "$proof"
```

To repeat the initial search on an original miss, run the following against the same calibrated copy. For the second seed-117 search, rerun the block with `beam=3` and `offsets=5`. The initial seed-117 search exits with status 1.

```sh
beam=1
offsets=1
search_dir=$(mktemp -d)
search_status=0
SOLVE_REAL=1 SOLVE_BEAM="$beam" SOLVE_OFFSETS="$offsets" SOLVE_EXTRA=0 \
  SOLVE_JITTER=0 SOLVE_SEED=1 SOLVE_VERBOSE=0 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tests/gameplay/slow_solvability.gd -- "$id" "$id" "$search_dir" || search_status=$?
printf 'Search exit status: %s\n' "$search_status"
```
