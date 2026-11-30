# Staged full-scene search on the Alpine 118 ground fixture

Both policies found a full-scene three-star win in six shots at their second stage. Width-first used **493 search simulations**, 236 fewer than offsets-first’s **729** on this fixture. Each independently verified one exact route in six prefix simulations.

This is one paired comparison on calibrated seed 118, level 9107, with the ground amendment. The board requires 14 removals and allows seven shots for three stars. An earlier standalone full-scene 1×1 search reached 12 of 14 in 172 simulations. That bounded miss motivated the staged comparison. Its cost stays outside both policies below. [Earlier fixed replays and search](generator_ground_target_118_full.md)

## Frozen comparison

The plan froze the offsets-first policy followed by the width-first policy. The board, solver controls and stopping rule were shared. Each number pair is beam width × aim offsets per product.

| Policy | First stage | Second stage | Final stage |
|---|---:|---:|---:|
| Offsets-first | 1×1 | 1×5 | 3×5 |
| Width-first | 1×1 | 3×1 | 3×5 |

The source pin was `3150fd998c689088454c90b8d1c2d864e43997c6`. The measured invocation used `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42`, which differs from the pin only in documentation. It used Godot `4.6.stable.official.89cea1439` on Linux. The full Alpine scene used the base cannon, HUD off, fixed 60 fps, zero aim jitter and extra shots, jitter seed 1 and at most 150 candidates per expansion. Search and independent replay used separate fresh processes with 600-second deadlines. The policies use the same seven-shot cap in each stage. The calibrated fixture SHA-256 is `caa7fba127cd0abf70fee62f79753182fd90e09dceb13c6258f6559175c59453`. The frozen plan SHA-256 is `d86468b5d80e839efb868e6c932e159d985c23c06a5d6aa04491e73f79719f75`. [Calibrated fixture](generator_ground_target_118_119/seed_118_ground_level_9107.json) · [Portable plan](generator_ground_target_118_staged/plan.json) · [Evidence ledger](generator_ground_target_118_staged/ledger.json)

A policy stops at the first independently verified three-star route with every listed aim fired. A completed miss, early-terminal replay or unverified route advances to the next declared stage. Each has a separate status in the stage record. An error or incomplete accounting makes the run incomplete. Unreached stages contribute no recorded search simulations.

## Search and replay accounting

| Policy and exact verified aims | 1×1 search | Second search | Total search simulations | Independent replay processes / prefixes | Full-scene replay removals |
|---|---|---|---:|---:|---|
| [Offsets-first](generator_ground_target_118_staged/seed_118_ground_offsets-first_solution_9107.json) | Miss, 12/14 in 172 sims | 1×5 win in 557 sims | 729 | 1 / 6 | 1, 4, 6, 8, 12, 14 |
| [Width-first](generator_ground_target_118_staged/seed_118_ground_width-first_solution_9107.json) | Miss, 12/14 in 172 sims | 3×1 win in 321 sims | 493 | 1 / 6 | 4, 5, 9, 12, 13, 15 |

Both exact full-scene replays used all six aims, with seven shots allowed for three stars. Both policies stopped before 3×5. Each total includes the fresh 1×1 miss and the winning second search. The native search counter includes candidate checks and solver-internal replays. The stock verifier’s six independent prefix simulations per policy are reported separately.

These are two search policies on one calibrated board. The comparison measures reached-stage search simulations and verified full-scene outcomes for those runs. Wall-clock performance and outcomes on other fixtures remain outside scope.

## Reproduce the policies

Run from the root of a checkout containing both archives. Use the pinned Linux Godot binary on `PATH`. The worktree and output are temporary, and the fixture is installed only in the private sandbox. [Fixture checksums](generator_ground_target_118_119/SHA256SUMS) · [Staged evidence checksums](generator_ground_target_118_staged/SHA256SUMS)

```bash
set -euo pipefail
archive="$PWD/docs/verification/generator_ground_target_118_119"
evidence="$PWD/docs/verification/generator_ground_target_118_staged"
fixture="$archive/seed_118_ground_level_9107.json"
study=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
(cd "$archive" && sha256sum -c SHA256SUMS)
(cd "$evidence" && sha256sum -c SHA256SUMS)
git worktree add --detach "$study/source" 3150fd998c689088454c90b8d1c2d864e43997c6
cd "$study/source"
name="ground118-staged-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
test ! -e "$box/data/levels/level_9107.json"
cp "$fixture" "$box/tests/gameplay/levels/level_9107.json"
for strategy in offsets-first width-first; do
  status=0
  python3 -B tools/verification/staged_full_solver.py --fixture "$fixture" \
    --sandbox "$box" --out "$study/$strategy" --strategy "$strategy" --stage-timeout 600 || status=$?
  printf '%s\n' "$status" > "$study/$strategy.exit"
  cat "$study/$strategy/summary.json"
done
```

To replay the archived winners directly, reuse the same installed fixture and sandbox. Each invocation checks for the exact six prefix counts and `won:true`.

```bash
for strategy in offsets-first width-first; do
  case "$strategy" in
    offsets-first) expected='REPLAY {"removed":[1,4,6,8,12,14],"won":true}' ;;
    width-first) expected='REPLAY {"removed":[4,5,9,12,13,15],"won":true}' ;;
  esac
  log="$study/$strategy-archived-replay.log"
  SOLVE_REAL=1 timeout 600 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/gen/replay_progress.gd -- 9107 \
    "$evidence/seed_118_ground_${strategy}_solution_9107.json" > "$log" 2>&1
  if rg -q 'SCRIPT ERROR:|Parse Error' "$log"; then exit 1; fi
  test "$(rg '^REPLAY ' "$log")" = "$expected"
  printf '%s\n' "$expected"
done
```
