#!/usr/bin/env bash
# Runs every headless test script: tests/**/test_*.gd and tests/unit/run_all.gd.
# A test passes when godot exits 0 and prints no "SCRIPT ERROR"/"Parse Error"/"FAIL".
# Slow tests (tests/**/slow_*.gd) run only with RUN_SLOW=1.
# usage: tools/ci/run_tests.sh <project_dir>
set -uo pipefail
P="${1:-.}"
GODOT="${GODOT:-godot}"
mapfile -t TESTS < <(cd "$P" && { ls tests/unit/run_all.gd 2>/dev/null; find tests -name 'test_*.gd' -not -path 'tests/unit/*' | sort; [[ "${RUN_SLOW:-0}" == 1 ]] && find tests -name 'slow_*.gd' | sort; } )
fail=0; summary=""
for t in "${TESTS[@]}"; do
  echo "::group::$t"
  out=$(timeout "${TEST_TIMEOUT:-900}" "$GODOT" --headless --path "$P" -s "res://$t" 2>&1); code=$?
  echo "$out" | grep -vE "^ALSA lib|audio_driver_alsa|All audio drivers failed|audio_server.cpp|init_output_device"
  echo "::endgroup::"
  if [[ $code -ne 0 ]] || echo "$out" | grep -qE "SCRIPT ERROR|Parse Error|^FAIL|\bFAILED\b"; then
    summary+="FAIL  $t (exit $code)\n"; fail=1
  else
    summary+="PASS  $t\n"
  fi
done
echo -e "\n==== test summary ====\n$summary"
exit $fail
