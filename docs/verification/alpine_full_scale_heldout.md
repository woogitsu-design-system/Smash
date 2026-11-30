# Restoring engine time scale on two held-out Alpine boards

Restoring global time scale suppressed later reduced physics callback deltas in both pairs on each held-out board. On each board, the observe and restore searches returned the same exact three-aim route and the same simulation count. All generated routes and fixed controls won their independent replays.

The fixed-batch diagnostic on seed 117 motivated this follow-up. The two fixtures and their pair order were frozen before formal search. Each board supplied two paired comparisons at batch size 40. The same observer either left the stock slow-motion scale in place or restored it after a qualifying goal. [Seed 117 diagnostic](alpine_full_slow_motion.md)

## Frozen inputs and intervention

The calibrated boards were relocated seed 105, level 9103, and ordinary seed 111, level 9105. Both require 10 removals and allow six shots for three stars. The readiness and replay control for each board used its archived full-scene beam-1, one-offset route. The formal searches used beam width 1 and five offsets per product, a candidate limit of 150, the base cannon, the full scene with HUD disabled, zero extra shots and jitter, and jitter seed 1. [Calibrated boards and archived controls](alpine_full_solver_matrix.md)

Runtime used Linux, Jolt, and Godot `4.6.stable.official.89cea1439` at fixed 60 fps. The runner verified 885 installed runtime files against the pinned source, including the stock replay harness. It checked the case fixture and unchanged campaign index before and after each formal process. The host used an Intel Xeon Platinum 8573C, Linux kernel 6.18.57, CPU affinity 0–4, a four-CPU cgroup quota and 16 GiB of memory.

| Input | Identity |
|---|---|
| Pinned gameplay source | `0573c20e84484c296fa13c3d30b42604faeba7b9` |
| Fixture archive revision | `226562d70626aaa9c44a778910ca20ff90ec5173` |
| Godot executable SHA-256 | `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898` |
| 105 calibrated fixture SHA-256 | `54371fe23c38fea087a5bbaaa44d4f173d26b4e8d00bf29b238b9acd160c2689` |
| 105 fixed control SHA-256 | `02bab0885d15265ea5519fb71aa3177a67ed52db612bc27fcaec2ac2dd964a0f` |
| 111 calibrated fixture SHA-256 | `7c248c79e33dd695b8e4cafcbd729373efa14db74a0cb348db68cdf06c378365` |
| 111 fixed control SHA-256 | `94c780f9d6adbeee5325eb1f42e6338f6eb7e1722eacae22b6f876a5c220f10d` |
| Protocol SHA-256 | `f57b533bc6579c5fb5da1efd234a46e890fc144554ab46b5f7788cfa4a44311c` |
| Readiness manifest SHA-256 | `07bc5e31a974808ecc0550e28d9c96bba18b6ea7c0c434d304cedc51d27c5f64` |
| Formal freeze SHA-256 | `cfbff938487641c2ea832a862f024f1e69159fba06244a9a314ac83619c83005` |
| Launcher SHA-256 | `4fd1740a965e21178e6cd7b2ea24549fd3a865123b89bac7b2ee89c1ebeafbe2` |
| Formal results SHA-256 | `10c06e80d7031c18187c706e03c805ff905ab9ecc9449019dfb5d3b7343d59ff` |

Gameplay's stock goal handler ran first. The observer qualified its goal signal when play was in flight or resolving, the local slow-motion flag was set, and the process-global scale was below 1.0. **Observe** left the global scale alone. **Restore** set `Engine.time_scale` to 1.0 synchronously within that goal callback. Both conditions used the same observer and stock local flags, timers, solver scheduling and viewport lifecycle.

The observer recorded the actual Node physics callback delta and checked it against that process's ordinary reference before the first qualifying goal. A goal callback can arrive after a passive callback within the same physics tick. The validator therefore counts samples on qualifying trigger ticks separately, with at most one sample per tick even when several worlds reach goal. Later opportunities require a local slow-motion owner and a distinct live world whose own flag is clear. The active subset requires that distinct world to be in flight or resolving. A restore trace needs zero later reduced deltas and a positive later opportunity at an ordinary delta and scale to establish the contrast. An incomplete trace or an arm without the required observation leaves its pair unresolved for timing.

## Fixed-aim readiness

Each of the four readiness probes ran in its own process with a distinct live idle sibling that fired no shots. Every probe fired all aims for its board, reached 10 removals and three stars, and left zero live worlds at scale 1.0 on teardown. The trigger tick received the ordinary callback delta, about 16.667 ms, in all four probes. Observe later sampled about 5.833 ms, 35% of the ordinary delta. These fixed probes precede the formal runs and stay outside their denominators.

| Board | Condition | Control aims | Goal tick | Scale before → after observer | Physics samples | Later reduced with idle sibling | Later ordinary with idle sibling |
|---|---|---:|---:|---|---:|---:|---:|
| 105/9103 | observe | 3 | 907 | 0.35 → 0.35 | 1,100 | 191 | 0 |
| 105/9103 | restore | 3 | 907 | 0.35 → 1.0 | 978 | 0 | 69 |
| 111/9105 | observe | 4 | 530 | 0.35 → 0.35 | 568 | 36 | 0 |
| 111/9105 | restore | 4 | 530 | 0.35 → 1.0 | 545 | 0 | 13 |

## Paired searches and stock replays

Each board ran observe then restore, followed by restore then observe. All four slots for 105 preceded the four slots for 111. Each search, usable generated-route replay and fixed-control replay ran separately with a 3,600-second timeout. The stock prefix harness reconstructed successive prefixes independently. A strict verified win reaches three stars with every listed aim fired. The aim digest hashes the ordered `shots` array as compact UTF-8 JSON with Python `json.dumps(shots, separators=(",", ":"), allow_nan=False)`.

### Relocated 105/9103

| Slot | Pair | Condition | Timing check | Qualifying goals | Trigger-tick reduced | Later reduced | Later reduced / sibling opportunities | Later reduced / active opportunities | Later ordinary sibling |
|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | 1 | observe | Reduced delta observed | 5 | 1 | 347 | 156 / 162 | 156 / 162 | 6 |
| 2 | 1 | restore | Restore verified | 5 | 0 | 0 | 0 / 101 | 0 / 101 | 101 |
| 3 | 2 | restore | Restore verified | 5 | 0 | 0 | 0 / 106 | 0 / 106 | 106 |
| 4 | 2 | observe | Reduced delta observed | 5 | 1 | 281 | 90 / 96 | 90 / 96 | 6 |

| Slot | Condition | Search | Removed | Fired / listed | Simulations | Aim digest prefix | Generated replay | Fixed replay | Search s | Route s | Fixed s |
|---:|---|---|---:|---:|---:|---|---|---|---:|---:|---:|
| 1 | observe | reported 3★ win | 10 | 3 / 3 | 329 | `dffcf66947d5` | verified win (3, 7, 10) | verified win (4, 7, 10) | 95.263 | 2.077 | 2.287 |
| 2 | restore | reported 3★ win | 10 | 3 / 3 | 329 | `dffcf66947d5` | verified win (3, 7, 10) | verified win (4, 7, 10) | 91.504 | 2.983 | 2.399 |
| 3 | restore | reported 3★ win | 10 | 3 / 3 | 329 | `dffcf66947d5` | verified win (3, 7, 10) | verified win (4, 7, 10) | 103.965 | 4.920 | 2.156 |
| 4 | observe | reported 3★ win | 10 | 3 / 3 | 329 | `dffcf66947d5` | verified win (3, 7, 10) | verified win (4, 7, 10) | 105.915 | 2.686 | 2.429 |

Both pairs verified the timing contrast. Observe sampled reduced delta at 246 of 258 later active-sibling opportunities. Restore sampled the ordinary delta and scale at all 207 later active-sibling opportunities. All later sibling opportunities on this board had an active sibling.

All four searches returned the same three aims in 329 simulations. The exact array matches the earlier beam-1, five-offset matrix search. Generated routes won 4/4 stock replays with prefix removals of 3, 7, 10. The fixed control also won 4/4, with prefix removals of 4, 7, 10. The archive publishes the first formal proof for these exact generated aims. [Exact generated proof](../../tests/gameplay/alpine_full_scale_heldout/slot_01_105-9103-relocated_observe.json) · [Earlier matrix outcomes](alpine_full_solver_matrix.md)

### Ordinary 111/9105

| Slot | Pair | Condition | Timing check | Qualifying goals | Trigger-tick reduced | Later reduced | Later reduced / sibling opportunities | Later reduced / active opportunities | Later ordinary sibling |
|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
| 5 | 1 | observe | Reduced delta observed | 9 | 2 | 256 | 176 / 199 | 176 / 199 | 23 |
| 6 | 1 | restore | Restore verified | 9 | 0 | 0 | 0 / 193 | 0 / 193 | 193 |
| 7 | 2 | restore | Restore verified | 9 | 0 | 0 | 0 / 198 | 0 / 198 | 198 |
| 8 | 2 | observe | Reduced delta observed | 9 | 2 | 273 | 193 / 207 | 193 / 207 | 14 |

| Slot | Condition | Search | Removed | Fired / listed | Simulations | Aim digest prefix | Generated replay | Fixed replay | Search s | Route s | Fixed s |
|---:|---|---|---:|---:|---:|---|---|---|---:|---:|---:|
| 5 | observe | reported 3★ win | 11 | 3 / 3 | 294 | `34e4f911c60f` | verified win (3, 7, 11) | verified win (3, 7, 9, 10) | 91.964 | 2.073 | 3.799 |
| 6 | restore | reported 3★ win | 11 | 3 / 3 | 294 | `34e4f911c60f` | verified win (3, 7, 11) | verified win (3, 7, 9, 10) | 76.910 | 1.625 | 1.722 |
| 7 | restore | reported 3★ win | 11 | 3 / 3 | 294 | `34e4f911c60f` | verified win (3, 7, 11) | verified win (3, 7, 9, 10) | 69.744 | 1.920 | 2.329 |
| 8 | observe | reported 3★ win | 11 | 3 / 3 | 294 | `34e4f911c60f` | verified win (3, 7, 11) | verified win (3, 7, 9, 10) | 81.204 | 1.926 | 2.125 |

Both pairs verified the timing contrast. Observe sampled reduced delta at 369 of 406 later active-sibling opportunities. Restore sampled the ordinary delta and scale at all 391 later active-sibling opportunities. All later sibling opportunities on this board had an active sibling.

All four searches returned the same three aims in 294 simulations. The exact array matches the earlier beam-1, five-offset matrix search. Generated routes won 4/4 stock replays with prefix removals of 3, 7, 11. The fixed control also won 4/4, with prefix removals of 3, 7, 9, 10. The archive publishes the first formal proof for these exact generated aims. [Exact generated proof](../../tests/gameplay/alpine_full_scale_heldout/slot_05_111-9105-ordinary_observe.json) · [Earlier matrix outcomes](alpine_full_solver_matrix.md)

The engine logged a Jolt job-limit warning in four searches on 105 and three on 111. Some Godot processes emitted resource diagnostics at exit. All formal search and replay processes exited successfully, and every timing trace passed validation. [Process records](../../tests/gameplay/alpine_full_scale_heldout/ledger.json)

## Scope

Timing samples describe repeated callbacks within each search. The available opportunities depend on each search's events and live worlds. The intervention changes the scale experienced by the triggering scene and its siblings together. The fixed-batch seed-117 comparison produced different exact routes under the two conditions. These two boards retained their respective routes across both conditions despite the timing contrast. The comparisons cover specific calibrated boards on the pinned Linux runtime. They leave the source of historical route variation, Jolt’s internal step size and play on physical Android hardware open.

## Reproduce the diagnostic

Use a checkout containing the report, the [archived case drivers and validator](alpine_full_batch_drivers/), and the [evidence ledger](../../tests/gameplay/alpine_full_scale_heldout/ledger.json). Clear inherited `SOLVE_*` and `LAB_*` settings. The portable commands use the frozen drivers and verify the calibrated inputs against the [archive checksums](../../tests/gameplay/alpine_full_scale_heldout/SHA256SUMS). The launcher digest identifies the host-bound coordinator used for the recorded series.

```sh
set -eu
drivers="$PWD/docs/verification/alpine_full_batch_drivers"
archive="$PWD/tests/gameplay/alpine_full_solver_matrix"
scratch=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
printf '%s  %s\n' \
  1df69f8c3ee8db0de3d96b533ac2b0bd8102f6ef23abe01245803cc9ab1af8ea "$drivers/heldout_105_9103.gd" \
  0d05fe5e05dca9b2b3015fed83b04797e18622f52a7061a846959ea24fa4267d "$drivers/heldout_111_9105.gd" \
  fd96744e62b315d23cd14a0504b5a6943a4f1c61b580363b47301a5154c0cf20 "$drivers/check_heldout_observer.py" | sha256sum -c -
(cd tests/gameplay/alpine_full_scale_heldout && sha256sum -c SHA256SUMS)
git worktree add --detach "$scratch/source" 0573c20e84484c296fa13c3d30b42604faeba7b9
cd "$scratch/source"
name="alpine-heldout-scale-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
printf '%s  %s\n' \
  67abbc08da0c414b91268c120ec89ed3761c23dfaeb8ee391b4ff3a8fcf3fefe "$box/data/levels/index.json" \
  782a2a42a06efca929bf21c72ea1bb459a53c8f68ff116b9e7cbbef39fadfdbf "$box/tools/gameplay/gen/replay_progress.gd" | sha256sum -c -

configure_case() {
  case "$1" in
    105) level=9103; arm=relocated; aim_count=3 ;;
    111) level=9105; arm=ordinary; aim_count=4 ;;
    *) return 2 ;;
  esac
  files="$archive/seed_${1}_level_${level}_${arm}"
  fixed="$files/beam1_offset1_full.json"
  driver="$drivers/heldout_${1}_${level}.gd"
  installed="$box/tests/gameplay/levels/level_$level.json"
  cp "$files/level_$level.json" "$installed"
  test ! -e "$box/data/levels/level_$level.json"
  cmp "$files/level_$level.json" "$installed"
}

run_native() {
  SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 "$@"
}

for seed in 105 111; do
  configure_case "$seed"
  for condition in observe restore; do
    receipt="$scratch/ready-$seed-$condition.json"
    trace="$scratch/ready-$seed-$condition-trace.json"
    run_native -s "$driver" -- "$condition" "$receipt" "$trace" "$fixed"
    python3 "$drivers/check_heldout_observer.py" "$trace" \
      --fixed-receipt "$receipt" --fixed-required 10 --fixed-aim-count "$aim_count"
  done
done

slot=0
for seed in 105 111; do
  configure_case "$seed"
  for condition in observe restore restore observe; do
    slot=$((slot + 1))
    out="$scratch/slot-$slot"
    mkdir "$out"
    proof="$out/solution.json"
    trace="$out/observer.json"
    search_status=0
    run_native -s "$driver" -- "$condition" "$proof" "$trace" \
      > "$out/solve.log" 2>&1 || search_status=$?
    printf '%s\n' "$search_status" > "$out/solve.exit"
    timing_status=0
    python3 "$drivers/check_heldout_observer.py" "$trace" \
      > "$out/timing.json" 2> "$out/timing.log" || timing_status=$?
    printf '%s\n' "$timing_status" > "$out/timing.exit"
    if [ -s "$proof" ] && python3 -c \
      'import json, sys; sys.exit(not json.load(open(sys.argv[1])).get("shots"))' "$proof"; then
      route_status=0
      run_native -s res://tools/gameplay/gen/replay_progress.gd -- "$level" "$proof" \
        > "$out/route.log" 2>&1 || route_status=$?
      printf '%s\n' "$route_status" > "$out/route.exit"
    fi
    fixed_status=0
    run_native -s res://tools/gameplay/gen/replay_progress.gd -- "$level" "$fixed" \
      > "$out/fixed.log" 2>&1 || fixed_status=$?
    printf '%s\n' "$fixed_status" > "$out/fixed.exit"
  done
done
```

Read the timing validation separately from the search and both replays. A fixed-control replay remains informative even when a search result or timing trace is incomplete.
