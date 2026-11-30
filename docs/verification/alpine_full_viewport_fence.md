# Waiting for replay viewport exit during B40 search

Waiting for the completed replay viewport’s scene-tree exit removed the transient 41st live viewport in both paired B40 searches. The frame-sampled maxima were 40 in every slot. All generated routes and fixed controls won their independent stock replays.

The earlier viewport observation on calibrated Alpine seed 117 found 41 live viewports at four creation events and a maximum of 40 at frame samples. This follow-up compares stock return scheduling with a wait for each completed replay viewport to leave the scene tree. The earlier observation stays outside these pairs. [Earlier viewport observation](alpine_full_lifecycle_observation.md)

## Matched search and fence

The ordinary seed-117 fixture, level 9108, requires 12 removals and allows six shots for three stars. Both conditions used the same full-scene driver with batch size 40, beam width 1, five offsets per product, candidate limit 150, base cannon, HUD disabled, zero jitter and extra shots, and jitter seed 1. The frozen order was **stock, fence, fence, stock**, with one fresh Godot process per search. The Linux runtime used Jolt and fixed 60 fps. The launcher verified 885 installed runtime files and recorded zero other local Godot processes at the 24 before/after process checks.

| Input | Identity |
|---|---|
| Pinned gameplay source | `0573c20e84484c296fa13c3d30b42604faeba7b9` |
| Godot executable | `4.6.stable.official.89cea1439` |
| Godot executable SHA-256 | `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898` |
| Calibrated fixture SHA-256 | `390689547a9c6d63af85cb1d0f9e88e2cdd9c5d3964f762bb7ed9d4e248b250f` |
| Fixed five-aim input SHA-256 | `b6c8475dfc410b38175758fba9c5e4672f51ecd376a8881f3366b5a221294fc8` |
| Formal protocol SHA-256 | `317716a331d0b4559341198a3c62d0b294f3ac456134240130e653eaf7645ead` |
| Formal freeze SHA-256 | `b1779ab4670087a518b4da785eddb15b59889740a76971efe3f95aee89b85e03` |
| Readiness receipt SHA-256 | `8744f2646925f244a0294de1a71116717d4e44f297965ea384b52c8a13132d27` |
| Launcher SHA-256 | `98d4d887c25f9f26a9a45330ddf794cb4924cabac6f682b2ec2a2384a6468889` |
| Formal results SHA-256 | `268bfcb5eeab6db34e02627d3fbc801c1064d79535ab6e8abc74619d0846ef6b` |

The common factory observer labels empty root replays, nonempty exact rechecks and candidate batches. A serial replay captures its viewport ID, computes the result and queues deletion as before. **Stock** then returns. **Fence** waits for that viewport’s recorded `tree_exited`. The observer removes the ID from its live roster before deferring the release. The continuation may occur within the same physics and process counters. The wait applies to successful serial replays, including the final replay, and leaves candidate cleanup and the failed-load branch under stock scheduling. Both conditions read the global scale without writing it. The gate confirms scene-tree exit. It gives no clock for release of the underlying memory or physics resources.

The readiness archive contains a parser check and a separate four-candidate search under each condition. It verified the gate in a bounded diagnostic, with event maxima of five in stock and four with the fence. Both retained frame maxima of four. The fence recorded two waits, one with a successor. Neither bounded search solved the board. Readiness stays outside the formal totals.

## Formal lifecycle results

| Slot | Pair | Condition | Event maximum | Above 40 at creation | Physics max (above 40 / samples) | Process max (above 40 / samples) | Waits with successor / total |
|---:|---:|---|---:|---:|---|---|---:|
| 1 | 1 | stock | 41 | 4 | 40 (0 / 6,240) | 40 (0 / 6,241) | 0 / 0 |
| 2 | 1 | fence | 40 | 0 | 40 (0 / 6,404) | 40 (0 / 6,405) | 4 / 5 |
| 3 | 2 | fence | 40 | 0 | 40 (0 / 7,689) | 40 (0 / 7,690) | 5 / 6 |
| 4 | 2 | stock | 41 | 4 | 40 (0 / 6,363) | 40 (0 / 6,364) | 0 / 0 |

Both stock runs reproduced four peaks with 40 candidates and one queued serial viewport. In each stock run the extra viewport came from the root replay once and an exact recheck three times. The old viewport exited within the same physics and process counters, and the stock peaks all recorded scale 1.0. The fenced runs had zero above-40 events.

The fence recorded 11 actual waits, of which 9 had a successor. In each such handoff the matching exit and release preceded the successor’s first factory event. Each fenced run also waited for its final replay, which had no successor. No already-exited shortcut occurred. Every fenced wait used the same physics and process counters at queue and continuation.

## Search outcomes and independent replay

For each slot, the generated route and the fixed five-aim control went through separate fresh processes using the unmodified stock prefix replay. A verified win requires three stars and every listed aim fired. The displayed removals come from independent replays of successive prefixes. The aim digest is SHA-256 of the compact UTF-8 JSON encoding of the ordered `shots` array.

| Slot | Condition | Simulations | Fired / listed | Exact aim digest prefix | Generated replay removals | Fixed replay removals | Search s | Generated replay s | Fixed replay s |
|---:|---|---:|---:|---|---|---|---:|---:|---:|
| 1 | stock | 375 | 4 / 4 | `0cc37a0ba1bd` | 4, 9, 11, 12 | 4, 9, 11, 11, 12 | 110.390 | 3.094 | 4.318 |
| 2 | fence | 375 | 4 / 4 | `0cc37a0ba1bd` | 4, 9, 11, 12 | 4, 9, 11, 11, 12 | 108.615 | 3.143 | 4.305 |
| 3 | fence | 406 | 5 / 5 | `f6bf6c802a2c` | 4, 9, 11, 11, 12 | 4, 9, 11, 11, 12 | 108.699 | 6.360 | 3.644 |
| 4 | stock | 375 | 4 / 4 | `18fd7232a8c1` | 4, 9, 11, 12 | 4, 9, 11, 11, 12 | 124.127 | 3.202 | 6.022 |

Pair 1 returned the same exact route in both conditions. Pair 2 returned different exact routes. The four generated routes and four fixed controls all verified as three-star wins. Every fixed control used the same five stored aims. All formal processes exited successfully. Each search emitted one Jolt job-limit warning. The wall times are individual measurements. [Aim `0cc37a0ba1bd`](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_slot05_four_shots.json) · [Aim `f6bf6c802a2c`](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_historical_five_shots.json) · [Aim `18fd7232a8c1`](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_four_shots.json)

The fixture-specific comparison measures ordering and viewport occupancy within one experiment. Waiting changes when the solver can continue, and the wall times include this scheduling change and final replay cleanup. These few runs leave general throughput, historical route differences, physics integration and physical Android play open.

## Reproduce and check

Run from a checkout containing the archived drivers, patch and evidence ledger. Clear inherited `SOLVE_*` and `LAB_*` settings. The commands reproduce the four full searches from a separate checkout of the pinned source. The portable checker locates the pinned lifecycle validator beside itself. The fused patch reconstructs the measured solver from stock. The ledger records the original launcher and the patch used during the measured runs. [Archived drivers and patches](alpine_full_batch_drivers/) · [Evidence ledger](../../tests/gameplay/alpine_viewport_fence/ledger.json)

```sh
set -eu
drivers="$PWD/docs/verification/alpine_full_batch_drivers"
archive="$PWD/tests/gameplay/alpine_viewport_fence"
inputs="$PWD/tests/gameplay/alpine_search_repeatability"
fixed="$inputs/beam1_offset5_historical_five_shots.json"
scratch=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
(cd "$inputs" && sha256sum -c SHA256SUMS)
(cd "$archive" && sha256sum -c SHA256SUMS)
git worktree add --detach "$scratch/source" 0573c20e84484c296fa13c3d30b42604faeba7b9
cd "$scratch/source"
name="alpine-viewport-fence-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
probe="$box/lifecycle_fence"
mkdir "$probe"
stock="$PWD/tests/gameplay/support/solver.gd"
cp "$drivers/fence_observer.gd" "$probe/experiment.gd"
patch -s --fuzz=0 -o "$probe/solver_observed.gd" "$stock" < "$drivers/fence_solver.patch"
printf '%s  %s\n' \
  2eb0bccae4c92264fc3770aa186f0200a95ce14397f8e5d48e1b0b6f19a029d6 "$probe/solver_observed.gd" \
  52801f74a87ff3283a29e040cde38eb44c74030859ac9b202c7d3c1ced9a6990 "$probe/experiment.gd" | sha256sum -c -
patch -Rs --fuzz=0 -o "$scratch/recovered.gd" "$probe/solver_observed.gd" < "$drivers/fence_solver.patch"
cmp "$stock" "$scratch/recovered.gd"
test ! -e "$box/data/levels/level_9108.json"
cp "$inputs/level_9108.json" "$box/tests/gameplay/levels/level_9108.json"
timeout 30 godot --headless --path "$box" --check-only -s res://lifecycle_fence/experiment.gd

run_native() {
  SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 "$@"
}
slot=0
for arm in stock fence fence stock; do
  slot=$((slot + 1))
  out="$scratch/slot-$slot-$arm"
  mkdir "$out"
  proof="$out/solution_9108.json"
  trace="$out/observer.json"
  search=0
  run_native -s res://lifecycle_fence/experiment.gd -- "$proof" "$trace" "$arm" \
    > "$out/search.log" 2>&1 || search=$?
  printf '%s\n' "$search" > "$out/search.exit"
  observer=0
  python3 "$drivers/check_fence.py" "$trace" \
    > "$out/attribution.json" 2> "$out/observer.log" || observer=$?
  printf '%s\n' "$observer" > "$out/observer.exit"
  if [ -s "$proof" ] && python3 -c \
    'import json, sys; sys.exit(not json.load(open(sys.argv[1])).get("shots"))' "$proof"; then
    route=0
    run_native -s res://tools/gameplay/gen/replay_progress.gd -- 9108 "$proof" \
      > "$out/generated.log" 2>&1 || route=$?
    printf '%s\n' "$route" > "$out/generated.exit"
  fi
  control=0
  run_native -s res://tools/gameplay/gen/replay_progress.gd -- 9108 "$fixed" \
    > "$out/fixed.log" 2>&1 || control=$?
  printf '%s\n' "$control" > "$out/fixed.exit"
done
```

Inspect the lifecycle checker’s output, the search proof and each stock `REPLAY` record. Their exit and outcome records describe different parts of the experiment.
