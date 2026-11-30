# A ±2 mm column-offset comparison on Alpine 41/9102

Moving the left stack −2 mm along world Z passed both stock endpoint checks at 9.95 mm. The neutral fixture failed both at 10.09 mm, and the +2 mm fixture failed both at 10.24 mm. This comparison covers one generated lab fixture.

A follow-up ran the stock benchmark on the exact −2 mm fixture after its stability passes. [Downstream benchmark](alpine_9102_offset_downstream.md)

## Matched fixtures

The predeclared pair translated `p04`, `p06`, `p08`, `p10` and `p12` by −2 mm or +2 mm along Z. Their authored Z coordinate moved from −0.100 m to −0.102 m or −0.098 m. The ice beam `p03` and every other product kept their authored positions. Within the moved stack, the authored relative positions and orientations stayed the same. Static regeneration verified the full authored support map, including `p03` supporting `p04`, and exactly five changed Z values per variant. Static checks G1 and G2 passed for all three fixtures with the same four counting targets and initial visibility of 0.703000. The platform, draft goal and shot limits stayed the same. The static support map describes authored geometry. [Frozen plan](alpine_9102_column_offset/plan.json)

The frozen source was `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42`. The measured invocation used `c16f44d10fadfb104326906126ec7c5cb2f34319`, with identical tracked files outside documentation. Godot `4.6.stable.official.89cea1439` ran Jolt at fixed 60 fps on Linux. The measurements used neutral, −2 mm, then +2 mm. Their duration orders were short then extended, extended then short, and short then extended. The original frozen plan SHA-256 was `f03aad3b53212ecf67d7a481ff20e7f868f02772fc7788f74fb97fcb1a567559`. [Evidence ledger](alpine_9102_column_offset/ledger.json)

## Stock endpoint checks

Each of the six processes created a fresh unshot lite world. The stock strict test measured the largest 3D distance from each fixture’s own authored positions at 210 or 1,200 SceneTree physics-frame samples. It uses a 10 mm 3D displacement limit alongside the existing component, tilt, damage, removal and READY checks.

| Fixture | 210 samples | 1,200 samples | Change from fresh neutral at each endpoint |
|---|---|---|---:|
| [Neutral](alpine_late_settle/seed_41_level_9102.json) | 10.09 mm · fail | 10.09 mm · fail | — |
| [−2 mm Z](alpine_9102_column_offset/seed_41_level_9102_minus.json) | 9.95 mm · pass | 9.95 mm · pass | −0.14 mm |
| [+2 mm Z](alpine_9102_column_offset/seed_41_level_9102_plus.json) | 10.24 mm · fail | 10.24 mm · fail | +0.15 mm |

Neutral reproduced the prior verdicts and displacements at the printed precision. All six processes ended in READY with zero damage and zero missing or removed products. The neutral and +2 mm failure logs list `p12` as the largest-component witness. The −2 mm passing logs report aggregate metrics. [Prior endpoint comparison](alpine_late_settle.md)

The earlier neutral-only trace found `p12` at the true 3D maximum and recorded exact equality of sampled world positions from 210 through 1,200. The shifted fixtures were measured only at endpoints. The shifts also change the authored reference for the moved bodies, so the 0.14 mm decrease is a change in the stock endpoint score. Actual ending poses and the body at the 3D maximum for either shifted variant remain unresolved. The comparison covers stock stability only. Contact causes, other layouts, later benchmark gates and Android behavior remain outside scope. [Neutral body trace](alpine_late_settle_body_trace.md)

## Reproduce the static and native checks

Run from the root of a checkout containing both archives. The offline checker regenerates the packaged layouts and verifies their relationship. The native block pins the engine and source, checks for fixture shadowing, and validates each printed endpoint and verdict. Every measurement uses the stock stability command in a fresh process. [Archive checksums](alpine_9102_column_offset/SHA256SUMS)

```bash
set -euo pipefail
for flag in "${!SOLVE_@}" "${!LAB_@}"; do unset "$flag"; done
archive="$PWD/docs/verification/alpine_9102_column_offset"
neutral="$PWD/docs/verification/alpine_late_settle/seed_41_level_9102.json"
(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/check.py" --repo "$PWD"
study=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
git worktree add --detach "$study/source" 0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42
cd "$study/source"
name="settle-9102-offset-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
target="$box/tests/gameplay/levels/level_9102.json"
campaign="$box/data/levels/level_9102.json"
test ! -e "$campaign"
test ! -L "$campaign"
mkdir "$study/fixtures"
while read -r arm first second mm verdict; do
  test ! -e "$target"
  test ! -L "$target"
  if [ "$arm" = neutral ]; then
    cp "$neutral" "$target"
  else
    cp "$archive/seed_41_level_9102_$arm.json" "$target"
  fi
  for ticks in "$first" "$second"; do
    long=0
    seconds=3.5
    if [ "$ticks" -eq 1200 ]; then long=1; seconds=20.0; fi
    log="$study/$arm-$ticks.log"
    status=0
    LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE="$long" timeout 120 godot \
      --headless --path "$box" --fixed-fps 60 -s res://tests/gameplay/test_stability.gd \
      -- 9102 > "$log" 2>&1 || status=$?
    printf '%s\n' "$status" > "$study/$arm-$ticks.exit"
    case "$verdict" in
      PASS) test "$status" -eq 0 ;;
      FAIL) test "$status" -eq 1 ;;
    esac
    if grep -Eq 'SCRIPT ERROR:|Parse Error' "$log"; then exit 1; fi
    grep -Fx "LAB level 9102 max displacement $mm mm" "$log"
    grep -F "$verdict level 9102 stability:" "$log" | grep -F "objects, $seconds s,"
    grep -Fx "stability: 1 level(s), $status failure(s)" "$log"
  done
  mv "$target" "$study/fixtures/$arm.json"
done <<'CASES'
neutral 210 1200 10.09 FAIL
minus 1200 210 9.95 PASS
plus 210 1200 10.24 FAIL
CASES
```
