#!/usr/bin/env bash
# Level-design loop: rebuild the level JSON from the recipes, sync the sandbox, then run the
# stability test and (JOBS processes in parallel) the removal profile and/or the 3-star solver.
# usage: tools/gameplay/check_levels.sh <profile|solve|both|stability|status|replay> [max_profile_shots=8] [ids...]
#   results: /tmp/ss_solve/profile_XX.txt, /tmp/ss_solve/solve_XX.txt, /tmp/ss_solve/solution_XX.json
#   ids     default for profile / both / stability: every level of data/levels/index.json.
#           default for solve: INCREMENTAL - only levels whose content hash differs from the one recorded with
#           their solution (tests/gameplay/solutions.json), or that have no solution. Stale levels are first
#           replayed; the ones whose recorded solution still wins 3 stars are just re-stamped, the rest are solved.
#           Give ids (or FORCE=1 for all levels) to solve regardless of the hashes.
#   status  print which levels are stale / unsolved (tools/gameplay/level_hashes.gd), nothing else
#   replay  replay the stale levels (FORCE=1: all) and stamp the new hash of every level that still wins 3 stars
#           into tests/gameplay/solutions.json
#   env: SS_BOX=<sandbox name> (default gameplay) - use another box for long runs so that later syncs of
#        the default box do not swap level files under a running search; SS_OUT=<result dir>; JOBS=<n>; FORCE=1
# After `solve`: python3 tools/gameplay/merge_solutions.py [$SS_OUT]  (merges only the levels just solved).
set -uo pipefail
cd "$(dirname "$0")/../.."
MODE="${1:-both}"; MAXS="${2:-8}"; shift 2 2>/dev/null || shift $#
IDS=("$@")
python3 tools/gameplay/layout_tool.py build | grep -E "!|WARN|wrote" || true
BOXNAME="${SS_BOX:-gameplay}"; JOBS="${JOBS:-4}"
tools/sandbox.sh "$BOXNAME" import | grep -v "^imported" || true
BOX=/tmp/ssbox/$BOXNAME; OUT="${SS_OUT:-/tmp/ss_solve}"; mkdir -p "$OUT"
G="godot --headless --path $BOX --fixed-fps 60"
ALL=($(python3 -c 'import json,sys; print(" ".join(str(l["id"]) for l in json.load(open("data/levels/index.json"))["levels"]))'))
pad() { printf %02d "$1"; }

# replay the stale levels ("changed") or all of them, stamp the hashes of those that still win; needs a fresh sync after
replay_and_stamp() {  # $1 = changed|all
  $G -s res://tests/gameplay/slow_solutions_replay.gd -- "$1" "out=$OUT/replay.json" 2>&1 | grep -E "^PASS|^FAIL|^NOTE|^solutions replay" | tee "$OUT/replay.txt" | grep -vE "^PASS" || true
  if [[ -f "$OUT/replay.json" ]]; then
    python3 tools/gameplay/merge_solutions.py --stamp "$OUT/replay.json"
    rsync -a tests/gameplay/solutions.json "$BOX/tests/gameplay/solutions.json"
  fi
}

if [[ "$MODE" == status ]]; then
  $G -s res://tools/gameplay/level_hashes.gd 2>&1 | grep -vE "resources still in use|^ +at: |^$|Godot Engine"
  exit 0
fi
if [[ "$MODE" == replay ]]; then
  rm -f "$OUT/replay.json"
  if [[ "${FORCE:-0}" == 1 ]]; then replay_and_stamp all; else replay_and_stamp changed; fi
  exit 0
fi

SOLVE_IDS=("${IDS[@]}")
if [[ ${#IDS[@]} -eq 0 ]]; then
  IDS=("${ALL[@]}")
  SOLVE_IDS=("${ALL[@]}")
  if [[ ( "$MODE" == solve || "$MODE" == both ) && "${FORCE:-0}" != 1 ]]; then
    rm -f "$OUT/replay.json"
    replay_and_stamp changed
    HASHES="$($G -s res://tools/gameplay/level_hashes.gd -- quiet 2>&1)"
    SOLVE_IDS=($(echo "$HASHES" | sed -n 's/^STALE //p') $(echo "$HASHES" | sed -n 's/^UNSOLVED //p'))
    echo "incremental solve: ${#SOLVE_IDS[@]} of ${#ALL[@]} level(s) need a new proof: ${SOLVE_IDS[*]:-none}"
    [[ "$MODE" == solve ]] && IDS=("${SOLVE_IDS[@]}")
  fi
fi
EXIST=(); for id in "${IDS[@]}"; do [[ -f "$BOX/data/levels/level_$(pad "$id").json" || -f "$BOX/tests/gameplay/levels/level_$(pad "$id").json" ]] && EXIST+=("$id"); done
SOLVE=(); for id in "${SOLVE_IDS[@]}"; do [[ " ${EXIST[*]} " == *" $id "* ]] && SOLVE+=("$id"); done
if [[ ${#EXIST[@]} -eq 0 ]]; then echo "nothing to do"; exit 0; fi
# stability: the whole campaign when nothing was selected, else the selected levels one by one
if [[ $# -eq 0 ]]; then
  $G -s res://tests/gameplay/test_stability.gd 2>&1 | grep -E "^PASS|^FAIL|^stability" | tee "$OUT/stability.txt" | grep -vE "^PASS" || true
else
  : > "$OUT/stability.txt"
  for id in "${EXIST[@]}"; do $G -s res://tests/gameplay/test_stability.gd -- "$id" 2>&1 | grep -E "^PASS|^FAIL" >> "$OUT/stability.txt"; done
  grep -vE "^PASS" "$OUT/stability.txt" || true
fi
if [[ "$MODE" == profile || "$MODE" == both ]]; then
  printf "%s\n" "${EXIST[@]}" | xargs -P "$JOBS" -I{} sh -c "$G -s res://tools/gameplay/removal_profile.gd -- {} {} $MAXS 2>&1 | grep -E 'PROFILE|after shot|ERROR' > $OUT/profile_\$(printf %02d {}).txt"
  for id in "${EXIST[@]}"; do grep PROFILE "$OUT/profile_$(pad "$id").txt"; done
fi
if [[ ( "$MODE" == solve || "$MODE" == both ) && ${#SOLVE[@]} -gt 0 ]]; then
  printf "%s\n" "${SOLVE[@]}" | xargs -P "$JOBS" -I{} sh -c "$G -s res://tests/gameplay/slow_solvability.gd -- {} {} $OUT 2>&1 | grep -E '^PASS|^FAIL|ERROR' > $OUT/solve_\$(printf %02d {}).txt"
  for id in "${SOLVE[@]}"; do cat "$OUT/solve_$(pad "$id").txt"; done
fi
