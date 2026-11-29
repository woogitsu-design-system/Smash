#!/usr/bin/env bash
# Level-design loop: rebuild the level JSON from the recipes, sync the sandbox, then run the
# stability test and (4 processes in parallel) the removal profile and/or the 3-star solver.
# usage: tools/gameplay/check_levels.sh <profile|solve|both|stability> [max_profile_shots=8] [ids...]
#   results: /tmp/ss_solve/profile_XX.txt, /tmp/ss_solve/solve_XX.txt, /tmp/ss_solve/solution_XX.json
#   env: SS_BOX=<sandbox name> (default gameplay) - use another box for long runs so that later syncs of
#        the default box do not swap level files under a running search; SS_OUT=<result dir>; JOBS=<n>
set -uo pipefail
cd "$(dirname "$0")/../.."
MODE="${1:-both}"; MAXS="${2:-8}"; shift 2 2>/dev/null || shift $# 
IDS=("$@"); [[ ${#IDS[@]} -eq 0 ]] && IDS=($(seq 1 60))
python3 tools/gameplay/layout_tool.py build | grep -E "!|WARN|wrote" || true
BOXNAME="${SS_BOX:-gameplay}"; JOBS="${JOBS:-4}"
tools/sandbox.sh "$BOXNAME" import | grep -v "^imported" || true
BOX=/tmp/ssbox/$BOXNAME; OUT="${SS_OUT:-/tmp/ss_solve}"; mkdir -p $OUT
EXIST=(); for id in "${IDS[@]}"; do [[ -f "data/levels/level_$(printf %02d "$id").json" ]] && EXIST+=("$id"); done
G="godot --headless --path $BOX --fixed-fps 60"
$G -s res://tests/gameplay/test_stability.gd 2>&1 | grep -E "^PASS|^FAIL|^stability" | tee $OUT/stability.txt | grep -vE "^PASS" || true
if [[ "$MODE" == profile || "$MODE" == both ]]; then
  printf "%s\n" "${EXIST[@]}" | xargs -P "$JOBS" -I{} sh -c "$G -s res://tools/gameplay/removal_profile.gd -- {} {} $MAXS 2>&1 | grep -E 'PROFILE|after shot|ERROR' > $OUT/profile_\$(printf %02d {}).txt"
  for id in "${EXIST[@]}"; do grep PROFILE $OUT/profile_$(printf %02d "$id").txt; done
fi
if [[ "$MODE" == solve || "$MODE" == both ]]; then
  printf "%s\n" "${EXIST[@]}" | xargs -P "$JOBS" -I{} sh -c "$G -s res://tests/gameplay/slow_solvability.gd -- {} {} $OUT 2>&1 | grep -E '^PASS|^FAIL|ERROR' > $OUT/solve_\$(printf %02d {}).txt"
  for id in "${EXIST[@]}"; do cat $OUT/solve_$(printf %02d "$id").txt; done
fi
