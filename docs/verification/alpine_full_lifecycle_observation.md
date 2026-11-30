# Viewport lifecycle during one B40 Alpine search

One instrumented B40 search briefly counted 41 live viewports at four creation events. Each event had 40 candidates and one earlier replay viewport queued for deletion. That viewport exited before the physics and process counters advanced. Both frame-sampling streams peaked at 40. [Archived observation ledger](../../tests/gameplay/alpine_viewport_lifecycle/ledger.json)

## Setup and attribution

The calibrated ordinary seed-117 fixture, level 9108, requires 12 removals and allows six shots for three stars. This full-scene search used batch size 40, beam width 1, five offsets per product, a candidate limit of 150, the base cannon, HUD off, zero jitter and extra shots, and jitter seed 1. It used Jolt on Linux with fixed 60 fps. A separate import and parser preflight verified 885 installed runtime files before the search. [Calibrated fixture](../../tests/gameplay/alpine_search_repeatability/level_9108.json)

| Input | Identity |
|---|---|
| Pinned gameplay source | `0573c20e84484c296fa13c3d30b42604faeba7b9` |
| Godot engine | `4.6.stable.official.89cea1439` |
| Godot executable SHA-256 | `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898` |
| Calibrated fixture SHA-256 | `390689547a9c6d63af85cb1d0f9e88e2cdd9c5d3964f762bb7ed9d4e248b250f` |
| Protocol SHA-256 | `2da64239dd1cbc1df02f1d474a66f946500bd8fd070b91b300422bb9f77f34a0` |
| Run freeze SHA-256 | `118c369ea9d227e799896b998e47a0df4beab02b7f5c4c3e543bf07804fe6252` |
| Launcher SHA-256 | `8b21ee630debb3290c3de68341749a5b9cb7191e391f3caf8d5c2cabba3b7a16` |
| Result SHA-256 | `113a1770dd61177513fd29dedab9e0212f17e29c1e5a005dd4725acaf33ec7fd` |
| Raw observer SHA-256 | `b80dd957265b1d9a22adbb47caa0feb2e0e813642b788b1ef540a73ec45f2217` |

The derived solver added a read-only callback immediately after each of the stock solver’s two viewport factory calls. The replay factory labels the empty initial replay as **root replay** and a nonempty internal replay as **exact recheck**. The candidate factory records the search depth, batch start and candidate index. The archived patch omits context lines and reproduces the exact measured solver bytes. Reversing it recovers the exact stock solver bytes. Factory calls, waits and queued cleanup use stock logic.

The observer associates each label with its viewport and private physics space. It records the viewport’s actual `tree_exited` event separately from its queued-deletion flag. At each above-batch creation it snapshots the live origins and the flags, then matches them to later exits. The ledger reconciled all 406 simulations with 406 creations and 406 exits, comprising one root replay, 400 candidates and five exact rechecks. The run ended with zero tracked live worlds and scale 1.0.

## Event peaks and frame samples

| Search depth (zero-based) | Physics counter | Process counter | Live candidates | Queued replay viewport | Exit counters |
|---:|---:|---:|---:|---|---|
| 0 | 30 | 29 | 40 | Root replay | 30 / 29 |
| 1 | 1,766 | 1,765 | 40 | Exact recheck | 1,766 / 1,765 |
| 2 | 3,161 | 3,160 | 40 | Exact recheck | 3,161 / 3,160 |
| 3 | 4,523 | 4,522 | 40 | Exact recheck | 4,523 / 4,522 |

Each peak came when candidate index 39 entered the first batch at that depth. The queued viewport’s exit was the very next recorded lifecycle event, taking the live count from 41 to 40. Global scale was 1.0 at all four peaks. The observer found zero samples above 40 in 7,529 physics-frame samples and 7,530 process-frame samples. These values count frame-signal samples and event rosters. They place the four overlaps between samples and provide no measurement of solver trajectory changes or overlap duration in seconds.

## Exact independent replay

The search reported three stars after firing all five listed aims, with 12 removals in 406 simulations. Its ordered aim array exactly matched the existing historical five-shot archive, digest `f6bf6c802a2c5ce12f5e00d3cf3e6c0d1f3c88b3c6cd830da702f2b42a41693d`. A fresh process ran the unmodified full-scene prefix replay and verified the win. The removals across successive independent prefixes were **4, 9, 11, 11, 12**. Search and replay took 111.582 and 4.401 seconds respectively, each exiting 0. The search recorded one Jolt job-limit warning. Both processes emitted resource diagnostics at exit. [Exact archived aims](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_historical_five_shots.json)

The single search attributes the extra live viewport to a root replay or an internal exact recheck awaiting deferred deletion. This observation leaves the effects of those overlaps on physics, search repeatability and Android play open.

## Reproduce and check

Run from a checkout containing the observer, patch and evidence archive. The commands pin the gameplay source, derive the instrumented solver in a private sandbox, and write results outside the checkout. Clear inherited `SOLVE_*` and `LAB_*` settings. [Observer and patch](alpine_full_batch_drivers/) · [Evidence checksums](../../tests/gameplay/alpine_viewport_lifecycle/SHA256SUMS)

```sh
set -eu
drivers="$PWD/docs/verification/alpine_full_batch_drivers"
archive="$PWD/tests/gameplay/alpine_viewport_lifecycle"
fixture="$PWD/tests/gameplay/alpine_search_repeatability/level_9108.json"
scratch=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' \
  9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 "$(command -v godot)" \
  390689547a9c6d63af85cb1d0f9e88e2cdd9c5d3964f762bb7ed9d4e248b250f "$fixture" | sha256sum -c -
(cd "$archive" && sha256sum -c SHA256SUMS)
git worktree add --detach "$scratch/source" 0573c20e84484c296fa13c3d30b42604faeba7b9
cd "$scratch/source"
name="alpine-lifecycle-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
stock="$PWD/tests/gameplay/support/solver.gd"
probe="$box/lifecycle_probe"
mkdir "$probe"
cp "$drivers/lifecycle_observer.gd" "$probe/experiment.gd"
patch -s --fuzz=0 -o "$probe/solver_observed.gd" "$stock" < "$drivers/lifecycle_solver.patch"
printf '0381ae6278f02a6ad22d0e9dcd069abee1c9d27e42286feb6d66563a388fcabb  %s\n' "$probe/solver_observed.gd" | sha256sum -c -
patch -Rs --fuzz=0 -o "$scratch/recovered.gd" "$probe/solver_observed.gd" < "$drivers/lifecycle_solver.patch"
cmp "$stock" "$scratch/recovered.gd"
test ! -e "$box/data/levels/level_9108.json"
cp "$fixture" "$box/tests/gameplay/levels/level_9108.json"

timeout 30 godot --headless --path "$box" --check-only \
  -s res://lifecycle_probe/experiment.gd
proof="$scratch/solution_9108.json"
trace="$scratch/observer.json"
search_status=0
SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
  -s res://lifecycle_probe/experiment.gd -- "$proof" "$trace" \
  > "$scratch/search.log" 2>&1 || search_status=$?
printf '%s\n' "$search_status" > "$scratch/search.exit"

observer_status=0
python3 "$drivers/check_lifecycle.py" "$trace" > "$scratch/attribution.json" \
  2> "$scratch/observer.log" || observer_status=$?
printf '%s\n' "$observer_status" > "$scratch/observer.exit"
if [ -s "$proof" ] && python3 -c \
  'import json, sys; sys.exit(not json.load(open(sys.argv[1])).get("shots"))' "$proof"; then
  replay_status=0
  SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/gen/replay_progress.gd -- 9108 "$proof" \
    > "$scratch/replay.log" 2>&1 || replay_status=$?
  printf '%s\n' "$replay_status" > "$scratch/replay.exit"
fi
```

Read the solver proof, attribution and stock replay separately. The stock replay log’s `REPLAY` record gives the exact route verdict and prefix removals.
