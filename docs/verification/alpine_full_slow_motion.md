# Restoring engine time scale during full-scene Alpine search

At a fixed batch size of 40, restoring the process-global time scale inside the goal callback suppressed later reduced physics deltas in all four paired searches. Observe returned two exact routes across four searches. Restore returned the same four-shot route all four times. Every generated route and every fixed control won its independent replay. The earlier Alpine diagnostic measured shared slow motion while changing candidate grouping. [Earlier shared-state and batch diagnostic](alpine_full_batch_timing.md)

## Runtime and intervention

The calibrated board was ordinary seed 117, level 9108. It requires 12 removals and allows six shots for three stars. All searches used the full scene with the HUD disabled, the base cannon, beam width 1, five aim points per product, batch size 40, candidate limit 150, zero jitter and extra shots, and jitter seed 1. The source was `0573c20e84484c296fa13c3d30b42604faeba7b9`. Runtime used Linux, Jolt, Godot `4.6.stable.official.89cea1439` and fixed 60 fps. The freeze verified 885 installed runtime files. The recorded host was an Intel Xeon Platinum 8573C with Linux kernel 6.18.57, CPU affinity 0–4, a cgroup quota equivalent to four CPUs, and a 16 GiB memory limit.

| Input | SHA-256 |
|---|---|
| Calibrated fixture | `390689547a9c6d63af85cb1d0f9e88e2cdd9c5d3964f762bb7ed9d4e248b250f` |
| Fixed five-aim JSON | `b6c8475dfc410b38175758fba9c5e4672f51ecd376a8881f3366b5a221294fc8` |
| Godot executable | `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898` |
| Protocol | `258a0dd4ac4910b81124dad93c24cf86a64346a1680d0ac5009a3f939f9599e4` |
| Eight-slot freeze | `10db880507226073b1fcfef89d3ab8f7b83058b5266a5ddc042896148b4b7a81` |
| Timing observer | `432dec8c0914157ed46ecb0d32e9654719a56a6e5d5d90e1d19505a7d9dddfda` |
| Timing validator | `f793ee0ba98c8b1c8cbbf18cef616616ba3799175b1a003b94d11749c6f928b2` |
| Launcher | `54dc6201d043b78070cca093673d742cc8e24ab33ecdfd4ae89511c9882fab7e` |
| Formal results | `32fec1d7bee04d36d9b59530ce89de7fbb07fa466b100a3a25b102ed08e9161d` |

Both conditions used the same goal observer and sampling code. The driver connected its synchronous observer after Gameplay’s own goal handler, so Gameplay handled the goal first. The observer qualified the signal when play was in flight or resolving, the local slow-motion flag was set, and the global scale was below 1.0. **Observe** left the scale value alone. **Restore** set `Engine.time_scale` to 1.0 immediately inside the same signal callback. The intervention wrote the scale once per qualifying event. Gameplay still managed the local slow-motion flag, deadline, camera and sound effects, and the solver kept its stock scheduling and viewport teardown.

The passive physics callback read its actual `delta`. The ordinary reference was an owner-free, normal-scale interval before the first qualifying goal in that process. The validator checked a continuous one-to-one mapping between physics signals and finite positive callback deltas, goal order, each qualifying pre/post transition, and teardown at scale 1.0. A qualifying callback can arrive after the passive callback on the same physics tick. The validator separates trigger-tick deltas from later deltas and counts a shared trigger tick only once.

## Fixed-aim readiness with an idle sibling

One fresh process per condition replayed the same five archived aims with another physics world in-tree. The sibling received no shots. Both runs fired all five planned aims, removed 12 and ended with three stars. The callbacks observed distinct physics worlds and normal scale with zero worlds left after teardown. [Calibrated board and exact fixed aims](alpine_search_repeatability.md)

| Condition | Physics samples | Goal tick | Scale at goal, before → after observer | Callback delta on goal tick | Later reduced delta with idle sibling | Later ordinary delta with idle sibling |
|---|---:|---:|---|---:|---:|---:|
| Observe | 1,070 | 877 | 0.35 → 0.35 | 16.667 ms | 191 | 0 |
| Restore | 947 | 877 | 0.35 → 1.0 | 16.667 ms | 0 | 68 |

The measured reduced callback delta in observe was about 5.833 ms, or 35% of its ordinary reference. Those shortened steps followed the trigger tick. In restore, 68 later steps had an idle sibling and the local flag still set at ordinary scale and delta. The formal validator recomputed the two readiness traces and agreed with the original receipts. It also counted the later opportunities shown here. The readiness pair stays outside the eight formal search slots.

## Formal search series

The frozen order was observe then restore, restore then observe, observe then restore, and restore then observe. Each search, generated-route replay and fixed-control replay ran in its own process with a 3,600-second timeout. The launcher preserved search outcomes, observer integrity, and both replays as separate fields. The superseded `run-1` freeze contains no formal search. The results below use `run-2`.

| Slot | Condition | Timing check | Qualifying goals | Trigger-tick reduced | Later reduced | Later reduced / sibling opportunities | Later reduced / active opportunities | Later ordinary sibling |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | observe | Reduced delta observed | 45 | 9 | 662 | 471 / 570 | 455 / 554 | 99 |
| 2 | restore | Restore verified | 26 | 0 | 0 | 0 / 259 | 0 / 252 | 259 |
| 3 | restore | Restore verified | 26 | 0 | 0 | 0 / 298 | 0 / 291 | 298 |
| 4 | observe | Reduced delta observed | 27 | 9 | 640 | 449 / 546 | 448 / 514 | 97 |
| 5 | observe | Reduced delta observed | 26 | 7 | 675 | 484 / 568 | 483 / 567 | 84 |
| 6 | restore | Restore verified | 26 | 0 | 0 | 0 / 295 | 0 / 288 | 295 |
| 7 | restore | Restore verified | 26 | 0 | 0 | 0 / 292 | 0 / 285 | 292 |
| 8 | observe | Reduced delta observed | 28 | 8 | 702 | 511 / 622 | 509 / 620 | 111 |

The later-sibling denominator counts non-trigger samples after the first qualifying goal where the owner and a distinct world without its own slow-motion flag were both live. The active subset requires that distinct world to be in flight or resolving. Timing evidence for restore requires zero later reduced deltas and a positive ordinary sibling opportunity in that search. The ordinary-sibling column counts later samples at scale 1.0 with an ordinary delta and the same live-world criteria. A missing opportunity or an incomplete observer leaves that timing comparison unresolved.

All eight timing traces passed validation. Observe recorded 33 reduced trigger-tick samples and 2,679 later reduced samples across its four searches. The later reduced delta occurred at 1,915 of 2,306 sibling opportunities and 1,895 of 2,255 active-sibling opportunities. Restore reset the scale at all 104 qualifying goal events, with zero reduced trigger-tick or later samples. Its 1,144 later sibling opportunities all had the ordinary delta and scale, including 1,116 with an active sibling. The intended timing contrast was present in all four pairs. These totals count repeated callbacks within the eight searches.

For search outcomes, a strict verified win requires the independent prefix replay to earn three stars and fire every listed aim. The fixed control used the same five aims in all slots. The generated route is a separate search output. Removal sequences come from independent replays of successive prefixes. The aim digest is SHA-256 of the UTF-8 compact JSON encoding of the ordered `shots` array, using `json.dumps(shots, separators=(",", ":"), allow_nan=False)`.

| Slot | Condition | Search | Removed | Fired / listed | Simulations | Aim digest prefix | Generated route replay | Fixed replay | Search s | Route replay s | Fixed replay s |
|---:|---|---|---:|---:|---:|---|---|---|---:|---:|---:|
| 1 | observe | reported 3★ win | 12 | 5 / 5 | 406 | `f6bf6c802a2c` | verified win (4, 9, 11, 11, 12) | verified win | 101.001 | 6.422 | 4.950 |
| 2 | restore | reported 3★ win | 12 | 4 / 4 | 375 | `97a23cf48aa9` | verified win (4, 9, 11, 12) | verified win | 113.637 | 2.851 | 3.378 |
| 3 | restore | reported 3★ win | 12 | 4 / 4 | 375 | `97a23cf48aa9` | verified win (4, 9, 11, 12) | verified win | 122.781 | 2.995 | 4.359 |
| 4 | observe | reported 3★ win | 12 | 4 / 4 | 375 | `0cc37a0ba1bd` | verified win (4, 9, 11, 12) | verified win | 128.447 | 5.288 | 5.988 |
| 5 | observe | reported 3★ win | 12 | 4 / 4 | 375 | `0cc37a0ba1bd` | verified win (4, 9, 11, 12) | verified win | 120.872 | 2.678 | 4.320 |
| 6 | restore | reported 3★ win | 12 | 4 / 4 | 375 | `97a23cf48aa9` | verified win (4, 9, 11, 12) | verified win | 89.644 | 2.676 | 3.480 |
| 7 | restore | reported 3★ win | 12 | 4 / 4 | 375 | `97a23cf48aa9` | verified win (4, 9, 11, 12) | verified win | 87.711 | 2.680 | 3.184 |
| 8 | observe | reported 3★ win | 12 | 4 / 4 | 375 | `0cc37a0ba1bd` | verified win (4, 9, 11, 12) | verified win | 82.788 | 2.889 | 3.494 |

Observe returned the five-shot route in one search at 406 simulations and the same four-shot route in three searches at 375 simulations. Restore returned a different exact four-shot route in all four searches at 375 simulations. The two four-shot routes shared the first three aims and had different fourth aims. All three ordered aim arrays exactly matched existing archives. [Observe five shots](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_historical_five_shots.json) · [Observe four shots](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_slot05_four_shots.json) · [Restore four shots](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_historical_four_shots.json)

Independent replays verified all eight generated routes and all eight fixed controls. Each control fired all five aims with prefix removals of 4, 9, 11, 11 and 12. Seven search logs each contained one Jolt job-limit warning. No other local Godot processes appeared in the 48 before/after process snapshots. The sampled one-minute load average ranged from 0.38 to 2.03.

## Scope

The intervention changes the global scale for the scene that triggered it and for other live worlds. Search outcomes combine those responses. The findings cover one calibrated board on the pinned Linux runtime. The cause of the earlier route variation and the behavior on physical Android hardware remain open.

## Reproduce the diagnostic

The archived driver and validator write native outputs outside the checkout. The ledger records the eight slots and their exact proof identities, and its checksums cover the ledger and referenced inputs. The launcher digest identifies the coordinator used for the recorded series. The commands below invoke the same driver and validator directly. [Driver and validator](alpine_full_batch_drivers/) · [Calibrated fixture and fixed five aims](../../tests/gameplay/alpine_search_repeatability/) · [Evidence ledger](../../tests/gameplay/alpine_full_scale_intervention/ledger.json) · [Archive checksums](../../tests/gameplay/alpine_full_scale_intervention/SHA256SUMS)

Run from the root of the checkout containing the archives, with the specified Godot build. Clear inherited `SOLVE_*` and `LAB_*` settings. The two readiness processes validate the unchanged fixed route and the intervention before the eight search slots.

```sh
set -eu
drivers="$PWD/docs/verification/alpine_full_batch_drivers"
fixtures="$PWD/tests/gameplay/alpine_search_repeatability"
fixed="$fixtures/beam1_offset5_historical_five_shots.json"
scratch=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
printf '%s  %s\n' \
  432dec8c0914157ed46ecb0d32e9654719a56a6e5d5d90e1d19505a7d9dddfda "$drivers/experiment_c.gd" \
  f793ee0ba98c8b1c8cbbf18cef616616ba3799175b1a003b94d11749c6f928b2 "$drivers/check_observer.py" | sha256sum -c -
(cd "$fixtures" && sha256sum -c SHA256SUMS)
(cd tests/gameplay/alpine_full_scale_intervention && sha256sum -c SHA256SUMS)
git worktree add --detach "$scratch/source" 0573c20e84484c296fa13c3d30b42604faeba7b9
cd "$scratch/source"
name="alpine-scale-diagnostic-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
cp "$fixtures/level_9108.json" "$box/tests/gameplay/levels/"

for condition in observe restore; do
  receipt="$scratch/ready-$condition.json"
  trace="$scratch/ready-$condition-trace.json"
  SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
    -s "$drivers/experiment_c.gd" -- "$condition" "$receipt" "$trace" "$fixed"
  python3 "$drivers/check_observer.py" "$trace" --fixed-receipt "$receipt"
done

slot=0
for condition in observe restore restore observe observe restore restore observe; do
  slot=$((slot + 1))
  out="$scratch/slot-$slot"
  mkdir "$out"
  proof="$out/solution_9108.json"
  trace="$out/observer.json"
  search_status=0
  SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
    -s "$drivers/experiment_c.gd" -- "$condition" "$proof" "$trace" \
    > "$out/search.log" 2>&1 || search_status=$?
  printf '%s\n' "$search_status" > "$out/search.exit"
  timing_status=0
  python3 "$drivers/check_observer.py" "$trace" \
    > "$out/timing.json" 2> "$out/timing.log" || timing_status=$?
  printf '%s\n' "$timing_status" > "$out/timing.exit"
  if [ -s "$proof" ] && python3 -c \
    'import json, sys; sys.exit(not json.load(open(sys.argv[1])).get("shots"))' "$proof"; then
    route_status=0
    SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
      -s res://tools/gameplay/gen/replay_progress.gd -- 9108 "$proof" \
      > "$out/route.log" 2>&1 || route_status=$?
    printf '%s\n' "$route_status" > "$out/route.exit"
  fi
  control_status=0
  SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/gen/replay_progress.gd -- 9108 "$fixed" \
    > "$out/control.log" 2>&1 || control_status=$?
  printf '%s\n' "$control_status" > "$out/control.exit"
done
```

Use the validator result and timing exit for the observer independently of the search and replay statuses. Keep a nonzero validation result visible even if the returned route wins its own exact replay.
