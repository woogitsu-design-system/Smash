# Full-scene Alpine solver matrix

On four calibrated Alpine boards, a beam of one with one center aim per product found independently verified three-star routes on **4/4** fixtures in **278 simulations**. The standard beam-three, five-aim configuration also won on **4/4**, using **2,427 simulations** and yielding a shorter route on three of the four. Both prespecified staged policies won at their first stage and saved **2,149 simulations (88.5%)** relative to starting every fixture at 3/5.

The cohort was frozen before the searches. Each board had passed its original lite benchmark and completed a fixed full-scene replay of its archived lite aims below the goal. The four boards are the paired units in this comparison. The resulting counts describe these cases. [Seed 105 study](alpine_relocation_105.md) · [Seeds 109–111 study](alpine_relocation_budget.md)

A separate exploratory run on seed 117 informed the choice of settings. All reported denominators use the four preregistered fixtures.

## Fixtures and run order

| Fixture | Calibrated goal | Historical lite aims in full scene | Calibrated fixture SHA-256 |
|---|---:|---|---|
| [105 / 9103 relocated](../../tests/gameplay/alpine_full_solver_matrix/seed_105_level_9103_relocated/level_9103.json) | 10 | 3, 8 | `54371fe23c38fea087a5bbaaa44d4f173d26b4e8d00bf29b238b9acd160c2689` |
| [109 / 9105 relocated](../../tests/gameplay/alpine_full_solver_matrix/seed_109_level_9105_relocated/level_9105.json) | 12 | 4, 7, 9, 10 | `d88665a93a32bdfc0b1ff0454f8314b124b012707469d88f191fd0be51e55e24` |
| [110 / 9111 relocated](../../tests/gameplay/alpine_full_solver_matrix/seed_110_level_9111_relocated/level_9111.json) | 9 | 2, 3, 4, 8 | `0976eeea767d0844b409f4c3bc88d63618966ac63342331a5142a77ec50d8fb4` |
| [111 / 9105 ordinary](../../tests/gameplay/alpine_full_solver_matrix/seed_111_level_9105_ordinary/level_9105.json) | 10 | 4, 4, 6, 8 | `7c248c79e33dd695b8e4cafcbd729373efa14db74a0cb348db68cdf06c378365` |

Every board allowed six shots for three stars. A setting lists beam width and aim samples per product. One sample uses the product center. Five sample the center, left, right, low and high. The beam width is the number of partial routes the solver can retain at each step.

| Fixture | Prespecified order |
|---|---|
| 105 / 9103 relocated | 1/1 → 3/1 → 1/5 → 3/5 |
| 109 / 9105 relocated | 3/1 → 1/5 → 3/5 → 1/1 |
| 110 / 9111 relocated | 1/5 → 3/5 → 1/1 → 3/1 |
| 111 / 9105 ordinary | 3/5 → 1/1 → 3/1 → 1/5 |

The frozen plan digest was `3275af47cd6bc77d11dce754f52e94497e92967d4a8677ce0c9d3bd5c9d8c93a`. The source was `07f768f898fd7141450f8b748eec76aa020209db` and the engine was Godot `4.6.stable.official.89cea1439` on Linux with Jolt at fixed 60 fps. Tests used the base cannon in the full scene with the HUD disabled, zero aim jitter, solver seed 1 and zero extra shots. Each fixture ran its settings serially in an imported private sandbox. An independent Godot process verified each reported winner with the unrounded aims on the same calibrated bytes.

## Complete matrix

A win is an independent three-star replay in which every recorded aim fired. The removal counts come from fresh replays of successive shot prefixes. Simulations include the solver's candidate tests and its internal exact replays. Prefix replays measure the independent verification workload. The recorded search and verification wall times depend on host load.

| Fixture | Beam/aims | Status | Winning shots | Full-scene prefix removals | Simulations | Search s | Replay s |
|---|---:|---|---:|---|---:|---:|---:|
| 105 / 9103 relocated | [1/1](../../tests/gameplay/alpine_full_solver_matrix/seed_105_level_9103_relocated/beam1_offset1_full.json) | Win | 3 | 4, 7, 10 | 71 | 28.240 | 2.872 |
| 105 / 9103 relocated | 3/1 | Win | 3 | 4, 7, 10 | 152 | 46.872 | 3.089 |
| 105 / 9103 relocated | 1/5 | Win | 3 | 3, 7, 10 | 329 | 126.239 | 2.455 |
| 105 / 9103 relocated | [3/5](../../tests/gameplay/alpine_full_solver_matrix/seed_105_level_9103_relocated/beam3_offset5_full.json) | Win | 3 | 6, 8, 10 | 683 | 245.670 | 3.028 |
| 109 / 9105 relocated | [1/1](../../tests/gameplay/alpine_full_solver_matrix/seed_109_level_9105_relocated/beam1_offset1_full.json) | Win | 4 | 5, 7, 9, 12 | 65 | 19.189 | 3.044 |
| 109 / 9105 relocated | 3/1 | Win | 3 | 7, 9, 12 | 89 | 31.272 | 2.636 |
| 109 / 9105 relocated | 1/5 | Win | 4 | 5, 7, 10, 12 | 290 | 102.500 | 3.990 |
| 109 / 9105 relocated | [3/5](../../tests/gameplay/alpine_full_solver_matrix/seed_109_level_9105_relocated/beam3_offset5_full.json) | Win | 3 | 5, 9, 12 | 518 | 183.008 | 2.594 |
| 110 / 9111 relocated | [1/1](../../tests/gameplay/alpine_full_solver_matrix/seed_110_level_9111_relocated/beam1_offset1_full.json) | Win | 4 | 4, 6, 7, 10 | 77 | 24.063 | 2.432 |
| 110 / 9111 relocated | 3/1 | Win | 4 | 4, 6, 7, 10 | 178 | 47.671 | 3.104 |
| 110 / 9111 relocated | 1/5 | Win | 4 | 4, 7, 8, 9 | 400 | 160.622 | 4.751 |
| 110 / 9111 relocated | [3/5](../../tests/gameplay/alpine_full_solver_matrix/seed_110_level_9111_relocated/beam3_offset5_full.json) | Win | 3 | 4, 8, 9 | 703 | 260.668 | 2.861 |
| 111 / 9105 ordinary | [1/1](../../tests/gameplay/alpine_full_solver_matrix/seed_111_level_9105_ordinary/beam1_offset1_full.json) | Win | 4 | 3, 7, 9, 10 | 65 | 20.552 | 4.124 |
| 111 / 9105 ordinary | 3/1 | Win | 4 | 4, 8, 9, 10 | 132 | 50.444 | 3.555 |
| 111 / 9105 ordinary | 1/5 | Win | 3 | 3, 7, 11 | 294 | 92.240 | 3.005 |
| 111 / 9105 ordinary | [3/5](../../tests/gameplay/alpine_full_solver_matrix/seed_111_level_9105_ordinary/beam3_offset5_full.json) | Win | 3 | 3, 7, 10 | 523 | 133.964 | 2.481 |

All 16 searches and all 16 independent replays completed successfully.

| Beam/aims | Verified wins | Total simulations | Independent prefix replays |
|---|---:|---:|---:|
| 1/1 | 4/4 | 278 | 15 |
| 3/1 | 4/4 | 551 | 14 |
| 1/5 | 4/4 | 1,313 | 14 |
| 3/5 | 4/4 | 2,427 | 12 |

## Paired changes

Each row compares the same four fixtures at a fixed value of the other setting. Shorter and longer routes refer to the recorded verified aims.

| Change | Beam/aims | Verified wins | Shorter route on seeds | Longer route on seeds | Change in total simulations |
|---|---|---:|---|---|---:|
| Wider beam with one aim | 1/1 → 3/1 | 4/4 → 4/4 | 109 | — | +273 |
| Wider beam with five aims | 1/5 → 3/5 | 4/4 → 4/4 | 109, 110 | — | +1,114 |
| More aims with beam one | 1/1 → 1/5 | 4/4 → 4/4 | 111 | — | +1,035 |
| More aims with beam three | 3/1 → 3/5 | 4/4 → 4/4 | 110, 111 | — | +1,876 |

## Prespecified staged policies

Both policies start at 1/1. Offsets first continues to 1/5 and then 3/5. Beam first continues to 3/1 and then 3/5. Each advances after a completed miss or unverified route and stops at the first verified win. The computation charges every reached search, including misses. Every first stage won in this cohort, so each sequence used four searches. Costs come from the complete matrix. Comparing fallback order requires fixtures that reach a later stage.

| Fixture | Offsets first simulations | Beam first simulations | Single 3/5 simulations |
|---|---:|---:|---:|
| 105 / 9103 relocated | 71 | 71 | 683 |
| 109 / 9105 relocated | 65 | 65 | 518 |
| 110 / 9111 relocated | 77 | 77 | 703 |
| 111 / 9105 ordinary | 65 | 65 | 523 |

| Policy | Verified wins | Searches | Simulations | Search s | Independent prefix replays | Independent replay s |
|---|---:|---:|---:|---:|---:|---:|
| Offsets first | 4/4 | 4 | 278 | 92.044 | 15 | 12.472 |
| Beam first | 4/4 | 4 | 278 | 92.044 | 15 | 12.472 |
| Single 3/5 search | 4/4 | 4 | 2,427 | 823.310 | 12 | 10.964 |

## Reproduce the searches and exact replays

The archive contains each calibrated board and both the 1/1 and 3/5 proofs. The two aim sequences differ on every board. Each proof preserves the solver's original JSON bytes, including the full-precision aim floats. Verify the [fixture and proof checksums](../../tests/gameplay/alpine_full_solver_matrix/SHA256SUMS) before replaying.

Run from the root of the checkout containing this report. The first block creates a disposable pinned checkout and an imported sandbox, then replays all eight archived aim lists. Compare each `REPLAY` record with its matrix row. Use the Godot version listed above and a shell with inherited `SOLVE_*` and `LAB_*` settings cleared.

```sh
set -eu
proofs="$PWD/tests/gameplay/alpine_full_solver_matrix"
scratch=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
git worktree add --detach "$scratch/source" 07f768f898fd7141450f8b748eec76aa020209db
cd "$scratch/source"
name="alpine-full-matrix-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
(cd "$proofs" && sha256sum -c SHA256SUMS)
for case_dir in "$proofs"/seed_*; do
  for fixture in "$case_dir"/level_*.json; do
    id=${fixture##*/level_}
    id=${id%.json}
    cp "$fixture" "$box/tests/gameplay/levels/"
    for proof in "$case_dir"/*_full.json; do
      SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
        -s res://tools/gameplay/gen/replay_progress.gd -- "$id" "$proof"
    done
  done
done
```

To reproduce a search, set `case_dir` to one archived fixture directory and set `beam` and `offsets` to the next setting in its order above. Use a fresh output directory for each run. Verify a successful search by replaying its exact proof in a separate Godot process.

```sh
for fixture in "$case_dir"/level_*.json; do
  id=${fixture##*/level_}
  id=${id%.json}
  cp "$fixture" "$box/tests/gameplay/levels/"
done
attempt=$(mktemp -d)
SOLVE_REAL=1 SOLVE_BEAM="$beam" SOLVE_OFFSETS="$offsets" SOLVE_EXTRA=0 \
  SOLVE_JITTER=0 SOLVE_SEED=1 SOLVE_VERBOSE=0 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tests/gameplay/slow_solvability.gd -- "$id" "$id" "$attempt"
SOLVE_REAL=1 timeout 3600 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- "$id" "$attempt/solution_$id.json"
```
