# Repeating full-scene search on Alpine seed 117

Across eight scheduled searches, both settings found independently verified three-star routes on **4/4** runs. The 1/5 setting produced **three exact aim lists** in four searches. The 3/1 setting returned the same five-shot route all four times. Two earlier searches on this calibrated board used beam width 1 and five aim samples per product, yet returned different exact routes and simulation counts. The standalone historical run found a [five-shot winner](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_historical_five_shots.json) in 406 simulations, with replay counts of 4, 9, 11, 11 and 12. The second stage of an offsets-first run found a [four-shot winner](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_historical_four_shots.json) in 375 simulations, with replay counts of 4, 9, 11 and 12. Those earlier searches motivated the fixed series and remain outside its eight scheduled outcomes. [Original full-scene follow-up](alpine_relocation_cap24_full.md) · [Four-fixture solver matrix](alpine_full_solver_matrix.md)

## Frozen inputs and execution

The ordinary seed-117 board, level 9108, requires 12 removals and allows six shots for three stars. The calibrated fixture is archived with SHA-256 `390689547a9c6d63af85cb1d0f9e88e2cdd9c5d3964f762bb7ed9d4e248b250f`. The earlier searches used those same fixture bytes and byte-identical tracked project, game runtime and native harness files across their source revisions.

| Frozen input | Identity |
|---|---|
| Clean source checkout | `0573c20e84484c296fa13c3d30b42604faeba7b9` |
| Godot engine | `4.6.stable.official.89cea1439` |
| Godot binary SHA-256 | `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898` |
| Protocol SHA-256 | `af3159d6820beeff607cdd4b4cb19f79a3b05df62f9103a69fe7c1d66634159a` |
| Execution freeze SHA-256 | `46d2ec5a7606864ad0fb707e4ad04b1a95a19b00ba70bfdedf219b6634ccc9fb` |
| Runner SHA-256 | `709898cc8a2193b64790a08a11e48618e6676151e5a0a44632d5e941eee65d8a` |

The runner verified 885 installed runtime files and kept the same fixture bytes and import cache in one private sandbox. Searches used Linux, Jolt, 60 fixed fps, the full scene with the HUD disabled, base cannon, zero extra shots and aim jitter, and solver seed 1. Each search used a fresh Godot process with a new output directory. A separate process replayed its exact solution JSON. Both finished before the next slot began. Each process had a 3,600-second timeout.

The scheduled pairs were 1/5 then 3/1, 3/1 then 1/5, 1/5 then 3/1, and 3/1 then 1/5. Each setting ran first and second within two pairs. Runs used an Intel Xeon Platinum 8573C host with Linux kernel 6.18.57, CPUs 0–4 available to the process, a cgroup quota equivalent to four CPUs, and a 16 GiB memory limit. Each of the 32 samples taken before or after a search or replay recorded zero other local Godot processes. The sampled one-minute load average ranged from 0.25 to 2.40.

## Searches and independent replays

A strict verified win requires a separate successful three-star replay, one removal count per recorded aim and every listed aim fired. The removal sequence samples independent replays of successive shot prefixes. The simulation counter covers search and its internal checks. The search and independent replay wall times are measured separately.

| Slot | Beam/aims | Exact aim list | Solver removals | Shots fired / listed | Simulations | Independent replay removals | Search s | Replay s |
|---:|---:|---|---:|---:|---:|---|---:|---:|
| 1 | 1/5 | A | 12 | 4 / 4 | 375 | 4, 9, 11, 12 | 99.628 | 3.167 |
| 2 | 3/1 | B | 13 | 5 / 5 | 174 | 4, 6, 8, 11, 13 | 38.366 | 4.044 |
| 3 | 3/1 | B | 13 | 5 / 5 | 174 | 4, 6, 8, 11, 13 | 40.592 | 5.970 |
| 4 | 1/5 | C | 12 | 5 / 5 | 406 | 4, 9, 11, 11, 12 | 110.227 | 3.632 |
| 5 | 1/5 | E | 12 | 4 / 4 | 375 | 4, 9, 11, 12 | 101.803 | 4.070 |
| 6 | 3/1 | B | 13 | 5 / 5 | 174 | 4, 6, 8, 11, 13 | 62.935 | 3.477 |
| 7 | 3/1 | B | 13 | 5 / 5 | 174 | 4, 6, 8, 11, 13 | 38.567 | 3.958 |
| 8 | 1/5 | C | 12 | 5 / 5 | 406 | 4, 9, 11, 11, 12 | 102.169 | 4.217 |

| Aim list | Ordered aim SHA-256 | Use |
|---|---|---|
| [A](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_four_shots.json) | `18fd7232a8c195c645c3c01f859f72396fd399dc88ae426ecd05461ad9c96b43` | Four-shot 1/5 route |
| [B](../../tests/gameplay/alpine_search_repeatability/beam3_offset1_five_shots.json) | `e9906d43108e842170ec5817d211755894457f853356d34c48711cf093c85a2d` | Five-shot 3/1 route |
| [C](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_historical_five_shots.json) | `f6bf6c802a2c5ce12f5e00d3cf3e6c0d1f3c88b3c6cd830da702f2b42a41693d` | Five-shot route from the earlier standalone search |
| [D](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_historical_four_shots.json) | `97a23cf48aa9157c90090d017d7e18f593e164aa087ce14755772758b25b9d01` | Four-shot route from the earlier offsets-first search |
| [E](../../tests/gameplay/alpine_search_repeatability/beam1_offset5_slot05_four_shots.json) | `0cc37a0ba1bd07807cdadf10c31b5962bc51a0d9697249e432348a1d719f4e66` | Four-shot 1/5 route from slot 5 |

The ordered hash is SHA-256 of the compact JSON encoding of the `shots` array, using Python `json.dumps(shots, separators=(",", ":"), allow_nan=False)` and UTF-8. It leaves out per-run fields such as elapsed time. The comparison also checked the exact coordinates and order.

The 1/5 setting returned A once, C twice and E once. Its four-shot outputs took 375 simulations and its five-shot outputs took 406. All four 3/1 searches returned B in 174 simulations, with the same five shots and replay counts. Wall-clock times varied within both settings. The earlier standalone invocation also returned C. Lists A, D and E had the same shot count, simulation count and replay removals. Their first three exact aims matched and their fourth aims differed. List E used C’s fifth aim as its fourth shot. The completed series measures agreement during one recorded period on one board. The observed host load and process counts are descriptive. The comparison does not identify what caused the earlier route difference.

## Reproduce a search or replay an archived route

Use the Godot build above and run from a checkout containing the report and its archive. The commands pin the gameplay source separately. The [fixture and proof checksums](../../tests/gameplay/alpine_search_repeatability/SHA256SUMS) verify the archived JSON bytes. Clear inherited `SOLVE_*` and `LAB_*` settings before running.

```sh
set -eu
archive="$PWD/tests/gameplay/alpine_search_repeatability"
scratch=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
(cd "$archive" && sha256sum -c SHA256SUMS)
git worktree add --detach "$scratch/source" 0573c20e84484c296fa13c3d30b42604faeba7b9
cd "$scratch/source"
name="alpine-search-repeatability-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
cp "$archive/level_9108.json" "$box/tests/gameplay/levels/"

slot=0
for setting in 1/5 3/1 3/1 1/5 1/5 3/1 3/1 1/5; do
  slot=$((slot + 1))
  beam=${setting%/*}
  offsets=${setting#*/}
  out="$scratch/slot-$slot"
  mkdir "$out"
  search_status=0
  SOLVE_REAL=1 SOLVE_BEAM="$beam" SOLVE_OFFSETS="$offsets" SOLVE_EXTRA=0 \
    SOLVE_JITTER=0 SOLVE_SEED=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tests/gameplay/slow_solvability.gd -- 9108 9108 "$out" \
    > "$out/solve.log" 2>&1 || search_status=$?
  printf '%s\n' "$search_status" > "$out/solve.exit"
  proof="$out/solution_9108.json"
  case "$search_status" in
    0|1)
      if [ -s "$proof" ] && python3 -c \
        'import json, sys; sys.exit(not json.load(open(sys.argv[1])).get("shots"))' "$proof"; then
        replay_status=0
        SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
          -s res://tools/gameplay/gen/replay_progress.gd -- 9108 "$proof" \
          > "$out/replay.log" 2>&1 || replay_status=$?
        printf '%s\n' "$replay_status" > "$out/replay.exit"
      fi
      ;;
  esac
done
```

For a standalone replay, use the same imported fixture and one of the archived JSON files.

```sh
SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- 9108 \
  "$archive/beam1_offset5_four_shots.json"
```
