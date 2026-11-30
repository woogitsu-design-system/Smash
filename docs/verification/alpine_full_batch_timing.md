# Shared slow motion during full-scene Alpine search

Two separate full-scene physics worlds in one Godot process observed the same reduced engine time scale while only one world had requested slow motion. A second experiment compared full-scene search batches of one and up to 40 candidates on the same calibrated board. The grouped search exposed an active sibling in 4/4 trials. The one-candidate setup recorded no such exposure at frame boundaries in 4/4 trials. All eight returned routes won on independent replay.

The board was ordinary Alpine seed 117, level 9108, with a goal of 12 removals and a six-shot three-star limit. Earlier repeated searches on this board had found different aim lists under the same solver setting. That result motivated this diagnostic. [Earlier repeatability study and calibrated fixture](alpine_search_repeatability.md)

## Pinned inputs

Both experiments used source `0573c20e84484c296fa13c3d30b42604faeba7b9`, Godot `4.6.stable.official.89cea1439`, Linux, Jolt, and fixed 60 fps. The runtime verification covered 885 installed files. Play used the full scene and base cannon with the HUD disabled and zero extra shots, bonuses, boosters and aim jitter. Each formal trial started in a fresh Godot process. The observers sampled physics frames, process frames and selected lifecycle events.

| Input | SHA-256 |
|---|---|
| Calibrated 117 / 9108 fixture | `390689547a9c6d63af85cb1d0f9e88e2cdd9c5d3964f762bb7ed9d4e248b250f` |
| Godot binary | `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898` |
| Fixed five-aim input | `b6c8475dfc410b38175758fba9c5e4672f51ecd376a8881f3366b5a221294fc8` |
| A freeze | `cd19f4e0c96c1b31aa4c4416608f5cf0f83a4ba5add0ab50ad95d7fb48df31e2` |
| A results | `e8f8ba46a209c429cc30ed39ad491f346360e900f94e18c6df83755e51a4c330` |
| B freeze | `8fe9664f06759a3b54331254146edf4ba411199f5ce9c2f6f461373b0a935192` |
| B results | `4c54aee7697517f92e41965fd02e24e7a15507a5e76e4ca306ee082ba4515aef` |

The fixed input used the exact bytes of the previously archived aim sequence. [Five-aim sequence](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_historical_five_shots.json)

## A. Observe an idle sibling world

The first game replayed the same five aims in all four trials. An idle game on the same board provided a distinct physics world. In overlap trials it was present before the first physics sample and remained in-tree until after the first game exited. In isolated-lifetime trials it entered after the first game's teardown and two process frames.

An exposure sample required the first game to have its local slow-motion flag set, a global `Engine.time_scale` below 1.0, and the idle world to be live with its own flag clear and no goal event of its own.

| Trial | Condition | Exposed physics samples | Exposed process samples | Scale at idle world creation | Scale after first game teardown |
|---:|---|---:|---:|---:|---:|
| 1 | Overlap | 191 / 1,072 | 191 / 1,072 | 1.0 | 1.0 |
| 2 | Isolated lifetime | 0 / 1,072 | 0 / 1,072 | 1.0 | 1.0 |
| 3 | Isolated lifetime | 0 / 1,072 | 0 / 1,072 | 1.0 | 1.0 |
| 4 | Overlap | 191 / 1,072 | 191 / 1,072 | 1.0 | 1.0 |

Each first game fired all five aims and won three stars with 12 removals. In both overlap trials the idle sibling was ready to shoot, with no fired shots or goal signal. It was live when the first game's goal event at physics frame 878 set the global scale to 0.35. The sampled scale was 0.35 at terminal return and when deletion was queued. It was 1.0 when the first game left the tree. The isolated sibling started at scale 1.0 after teardown. The first attempted driver stopped during scene setup before a formal measurement. These four trials used the corrected driver, which waited for scene initialization.

## B. Observe siblings during candidate search

Both arms used beam width 1, five aim samples per product, solver seed 1 and the stock candidate limit of 150. B40 used the stock batch size of 40. B1 advanced one candidate per batch. Both kept the solver's original waits and deferred node deletion. The order was B40 then B1, B1 then B40, B40 then B1, and B1 then B40.

The search observer counted samples with more than one live physics world, and samples with a local slow-motion owner at scale below 1.0 and a distinct sibling whose local flag was clear. The active-sibling subset requires that sibling to be in flight or resolving. These counts use each search's own sampled frames as the denominator. Peak live-world counts also include lifecycle observations between frame samples.

| Trial | Batch | Physics overlap | Physics exposed | Physics active exposed | Process overlap | Process exposed | Process active exposed | Peak worlds |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 3,619 / 6,229 | 413 / 6,229 | 412 / 6,229 | 3,612 / 6,230 | 421 / 6,230 | 420 / 6,230 | 41 |
| 2 | 1 | 0 / 64,387 | 0 / 64,387 | 0 / 64,387 | 0 / 64,388 | 0 / 64,388 | 0 / 64,388 | 2 |
| 3 | 1 | 0 / 64,387 | 0 / 64,387 | 0 / 64,387 | 0 / 64,388 | 0 / 64,388 | 0 / 64,388 | 2 |
| 4 | 40 | 3,985 / 7,623 | 692 / 7,623 | 674 / 7,623 | 3,978 / 7,624 | 703 / 7,624 | 685 / 7,624 | 41 |
| 5 | 40 | 3,730 / 6,340 | 582 / 6,340 | 581 / 6,340 | 3,723 / 6,341 | 591 / 6,341 | 590 / 6,341 | 41 |
| 6 | 1 | 0 / 64,387 | 0 / 64,387 | 0 / 64,387 | 0 / 64,388 | 0 / 64,388 | 0 / 64,388 | 2 |
| 7 | 1 | 0 / 64,387 | 0 / 64,387 | 0 / 64,387 | 0 / 64,388 | 0 / 64,388 | 0 / 64,388 | 2 |
| 8 | 40 | 3,993 / 7,631 | 622 / 7,631 | 605 / 7,631 | 3,986 / 7,632 | 629 / 7,632 | 612 / 7,632 | 41 |

Across B40 searches, 2,309 of 27,823 physics samples and 2,344 of 27,827 process samples met the exposure condition. The active-sibling subset accounted for 2,272 physics and 2,307 process samples. Across B1 searches the observer recorded zero exposures in 257,548 physics and 257,552 process samples. It briefly counted two live worlds on B1 at lifecycle events. The B1 frame counters recorded zero overlaps. Each B40 run showed active exposure in its paired comparison. These frame counts describe repeated samples within the searches.

B40 logged 32 observed returns to normal global scale with a local slow-motion flag still set. B1 logged zero. No new game entered the tree below normal scale in either condition, and no trace records were dropped.

Each search output was independently replayed with its exact aim list. Each slot also ran a separate replay of the same fixed five-aim control. These replays used the stock prefix harness in their own fresh processes.

| Trial | Batch | Ordered aim digest prefix | Search simulations | Verified route shots | Verified route removals | Search s | Route replay s | Control replay s |
|---:|---:|---|---:|---:|---|---:|---:|---:|
| 1 | 40 | `0cc37a0ba1bd` | 375 | 4 | 4, 9, 11, 12 | 98.594 | 3.030 | 4.637 |
| 2 | 1 | `97a23cf48aa9` | 375 | 4 | 4, 9, 11, 12 | 88.819 | 2.426 | 3.479 |
| 3 | 1 | `97a23cf48aa9` | 375 | 4 | 4, 9, 11, 12 | 79.654 | 2.955 | 3.428 |
| 4 | 40 | `f6bf6c802a2c` | 406 | 5 | 4, 9, 11, 11, 12 | 116.674 | 4.318 | 4.534 |
| 5 | 40 | `0cc37a0ba1bd` | 375 | 4 | 4, 9, 11, 12 | 106.409 | 2.725 | 3.696 |
| 6 | 1 | `97a23cf48aa9` | 375 | 4 | 4, 9, 11, 12 | 98.152 | 3.001 | 5.002 |
| 7 | 1 | `97a23cf48aa9` | 375 | 4 | 4, 9, 11, 12 | 93.219 | 2.875 | 3.789 |
| 8 | 40 | `f6bf6c802a2c` | 406 | 5 | 4, 9, 11, 11, 12 | 108.606 | 3.894 | 4.993 |

Both settings yielded 4/4 independently verified three-star routes. B1 returned the same four aims each time in 375 simulations. B40 returned one four-shot route twice in 375 simulations and one five-shot route twice in 406 simulations. The B40 four-shot route and B1 route had identical replay counts and different exact aim lists. The fixed five-aim control reproduced 4, 9, 11, 11 and 12 on all eight replays.

The Jolt job-capacity warning appeared in four B40 searches, three B1 searches and one B1 generated-route replay. All three stages completed on every slot. The 48 before-and-after process snapshots recorded zero other local Godot processes, with sampled one-minute load between 0.12 and 2.59. Wall-clock times describe this execution.

## Scope

The fixed-aim trials show a shared process-global value with an idle sibling. The search trials observe exposure while other candidates are active. The experiment compares the operational effect of changing batch size, which also changes when the solver waits and processes deferred scene deletion. The observer reads more live worlds at larger batch size, so measured duration includes instrumentation work that can vary with grouping.

The evidence covers repeated Linux simulations on one calibrated fixture. The cause of the earlier search variation and the effects on other boards remain open.

## Reproduce the observations

Run from the root of a checkout containing both archives. The runtime inputs for the diagnostic were pinned to `0573c20`. The tracked gameplay, project and native harness inputs are byte-identical in `d5991d7`. Start in a quiet window with the engine build above and clear any inherited `SOLVE_*` and `LAB_*` settings. The pinned input check covers gameplay and scene data, the stock solver and replay tool, the exact calibrated fixture and the archived observer drivers. [Observer drivers](alpine_full_batch_drivers/) · [Evidence ledger and checksums](../../tests/gameplay/alpine_full_batch_timing/) · [Calibrated fixture and fixed aim list](../../tests/gameplay/alpine_search_repeatability/)

```sh
set -eu
archive="$PWD/tests/gameplay/alpine_full_batch_timing"
drivers="$PWD/docs/verification/alpine_full_batch_drivers"
fixtures="$PWD/tests/gameplay/alpine_search_repeatability"
aims="$fixtures/beam1_offset5_historical_five_shots.json"
scratch=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
(cd "$fixtures" && sha256sum -c SHA256SUMS)
(cd "$archive" && sha256sum -c SHA256SUMS)
git worktree add --detach "$scratch/source" 0573c20e84484c296fa13c3d30b42604faeba7b9
cd "$scratch/source"
name="alpine-batch-timing-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
cp "$fixtures/level_9108.json" "$box/tests/gameplay/levels/"

slot=0
for condition in overlap isolated isolated overlap; do
  slot=$((slot + 1))
  timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
    -s "$drivers/experiment_a.gd" -- "$condition" "$aims" "$scratch/a-$slot.json"
done

slot=0
for batch in 40 1 1 40 40 1 1 40; do
  slot=$((slot + 1))
  out="$scratch/b-$slot"
  mkdir "$out"
  status=0
  SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
    -s "$drivers/experiment_b.gd" -- "$batch" "$out/solution_9108.json" "$out/observer.json" \
    > "$out/search.log" 2>&1 || status=$?
  printf '%s\n' "$status" > "$out/search.exit"
  proof="$out/solution_9108.json"
  case "$status" in
    0|1)
      if [ -s "$proof" ] && python3 -c \
        'import json, sys; sys.exit(not json.load(open(sys.argv[1])).get("shots"))' "$proof"; then
        route_status=0
        SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
          -s res://tools/gameplay/gen/replay_progress.gd -- 9108 "$proof" \
          > "$out/route.log" 2>&1 || route_status=$?
        printf '%s\n' "$route_status" > "$out/route.exit"
      fi
      ;;
  esac
  control_status=0
  SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/gen/replay_progress.gd -- 9108 "$aims" \
    > "$out/control.log" 2>&1 || control_status=$?
  printf '%s\n' "$control_status" > "$out/control.exit"
done
```

For A, compare frame counts and check the lifecycle samples around the goal and node removal. For B, use the observer JSON for phase counts and the independent `REPLAY` records for strict route wins. A strict win records one count per aim, `won:true`, and no `unfired_prefix`.
