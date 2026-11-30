# Short and extended settling on five archived Alpine fixtures

All four archived F4 failures failed again at 210 samples and still failed after 1,200. The nearby stock pass passed at both durations. All five short remeasurements matched their archived verdict and maximum endpoint displacement to the printed 0.01 mm.

Two fixtures were later traced across all 1,200 signals to measure individual body motion between the stock endpoints. [Body trace on 9102 and 9116](alpine_late_settle_body_trace.md)

The frozen plan selected four distinct archived F4 failures and one nearby stock pass. The raw fixture for each row was identical between its historical v0 and spread arms. The two fixtures numbered 9118 came from different seeds and have different byte hashes. The 1,200-sample checks add a diagnostic after the historical early stop. The original filter results remain as recorded. [Seed 41 benchmark](generator_spread.md) · [Seed 104 benchmark](generator_seed104.md)

## Stock endpoint checks

The comparison pinned source `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` and ran at `721fe9f99e9c21c43aa066750d3fe2e7954ee27e`, with identical tracked files outside documentation. Both durations used the stock strict test in fresh, unshot lite Gameplay worlds with Godot `4.6.stable.official.89cea1439`, Jolt and fixed 60 fps on Linux. The frozen plan SHA-256 is `64fcc7e773c1f5bea219f05a9ba3e4113f5fd5f18f6e82c99f292fe9b72449c7`. [Frozen plan](alpine_late_settle/plan.json) · [Evidence ledger](alpine_late_settle/ledger.json)

The strict displacement limit is 10 mm from the authored position at the endpoint. The test also requires horizontal and vertical displacement no greater than 20 mm, tilt no greater than 2°, zero damage, zero missing or removed products, and READY state. Samples are SceneTree physics-frame signals counted after creating the fresh world. The short and extended checks used 210 and 1,200 signals, shown as 3.5 and 20.0 seconds in the logs.

| Seed / level | Archived 210 endpoint | Remeasured 210 endpoint | Additional 1,200 endpoint |
|---|---|---|---|
| 41 / 9102 | 10.09 mm · F4 | 10.09 mm · fail | 10.09 mm · fail |
| 41 / 9105 | 10.36 mm · F4 | 10.36 mm · fail | 10.36 mm · fail |
| 41 / 9116 | 9.00 mm · pass | 9.00 mm · pass | 9.00 mm · pass |
| 41 / 9118 | 11.93 mm · F4 | 11.93 mm · fail | 11.93 mm · fail |
| 104 / 9118 | 12.55 mm · F4 | 12.55 mm · fail | 12.55 mm · fail |

For each fixture the 210- and 1,200-sample endpoint values were identical at the printed precision. All ten runs ended in READY with zero damage and zero missing or removed products. The four rejected fixtures exceeded 10 mm at both endpoints. The 1,200-sample results describe the added stability check on these selected fixtures. Later benchmark gates were outside this diagnostic.

The endpoint is the largest 3D displacement across surviving bodies at the specified sample. Peak displacement is the largest distance seen across a series of samples. An earlier trajectory trace recorded 11.106 mm at sample 25 on seed 41, level 9116, and 8.999 mm at sample 210. This comparison measures two endpoints in independent runs. Late drift, contact-level causes, and behavior on physical Android hardware remain open. [Earlier trajectory measurement](settle_trajectory.md)

## Reproduce the endpoint checks

Run from the root of a checkout containing the archive. Use the pinned Linux Godot binary on `PATH`. The commands clear inherited `SOLVE_*` and `LAB_*` settings, create an isolated sandbox, preserve each case’s duration order and retain exit 1 for an ordinary stability rejection. [Archived fixture checksums](alpine_late_settle/SHA256SUMS)

```bash
set -euo pipefail
for flag in "${!SOLVE_@}" "${!LAB_@}"; do unset "$flag"; done
archive="$PWD/docs/verification/alpine_late_settle"
study=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
(cd "$archive" && sha256sum -c SHA256SUMS)
git worktree add --detach "$study/source" 0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42
cd "$study/source"
name="late-settle-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
mkdir "$study/fixtures"
while read -r seed level first second expected_mm expected_verdict; do
  target="$box/tests/gameplay/levels/level_$level.json"
  campaign="$box/data/levels/level_$level.json"
  test ! -e "$campaign"
  test ! -L "$campaign"
  test ! -e "$target"
  test ! -L "$target"
  cp "$archive/seed_${seed}_level_${level}.json" "$target"
  for ticks in "$first" "$second"; do
    long=0
    seconds=3.5
    if [ "$ticks" -eq 1200 ]; then long=1; seconds=20.0; fi
    log="$study/$seed-$level-$ticks.log"
    status=0
    LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE="$long" timeout 120 godot \
      --headless --path "$box" --fixed-fps 60 -s res://tests/gameplay/test_stability.gd \
      -- "$level" > "$log" 2>&1 || status=$?
    printf '%s\n' "$status" > "$study/$seed-$level-$ticks.exit"
    if grep -Eq 'SCRIPT ERROR:|Parse Error' "$log"; then exit 1; fi
    case "$status" in
      0) verdict=PASS ;;
      1) verdict=FAIL ;;
      *) exit "$status" ;;
    esac
    test "$verdict" = "$expected_verdict"
    grep -Fx "LAB level $level max displacement $expected_mm mm" "$log"
    grep -F "$verdict level $level stability:" "$log" | grep -F "objects, $seconds s,"
    grep -Fx "stability: 1 level(s), $status failure(s)" "$log"
  done
  mv "$target" "$study/fixtures/seed_${seed}_level_${level}.json"
done <<'CASES'
41 9102 210 1200 10.09 FAIL
41 9105 1200 210 10.36 FAIL
41 9116 210 1200 9.00 PASS
41 9118 1200 210 11.93 FAIL
104 9118 210 1200 12.55 FAIL
CASES
```
