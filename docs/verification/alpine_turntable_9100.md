# Replaying an Alpine stack on a stepped turntable

Fresh searches found three-star wins in three shots on both stepped tables, in both lite and full Alpine scenery. Level 9100 was selected before the rotating layouts were tested. It was the lowest-numbered seed-41 spread fixture to pass all eight lite gates. Its calibrated goal requires seven removals from eight counting products, with nine base shots and a four-shot three-star limit. The stack contains 28 products. The static, 45° and 90° copies share every product ID and pose, the goal, ammunition and shot limits. The rotating copies add one property, `platform.turn_step_degrees`, to the calibrated fixture. All three were run as lab levels on Linux, using Godot 4.6 stable (`89cea1439`), Jolt at 60 fixed ticks per second and the base cannon. [Seed-41 calibration](generator_spread.md) · [Turntable mechanic](../agents/turntable_lab.md)

The Mobile renderer captured the same camera at the first `READY` state after the opening shot. All three HUDs show 2/7 removed and eight shots left. The static table reached this state at tick 363, and the stepped tables reached it at tick 394.

![Static, 45° and 90° Alpine layouts after the same opening shot](../screenshots/gameplay/alpine_turntable_9100.jpg)

## Carrying over the static routes

The static full-scene win uses the first two exact aim points of the three-shot static lite route. Each arm below keeps world-space aim coordinates fixed while the surviving products move between shots. Counts are cumulative removals after each prefix, replayed from a fresh scene. A three-star win requires seven. A short route that misses the goal can leave shots available.

| Table step | Static lite route in lite (3 shots) | Static full route in full Alpine scenery (2 shots) |
|---|---|---|
| Static | 2, 6, 8 · 3★ | 2, 7 · 3★ |
| 45° | 2, 2, 3 · short | 2, 3 · short |
| 90° | 2, 4, 4 · short | 2, 3 · short |

The static lite route has a third aim that the original two-shot full-scene proof never uses. On the 45° full table that extra shot won with 2, 3, 7 removals. On the 90° full table the same sequence removed 2, 3, 4. Another fixed strategy rotated each old aim around the platform center by the accumulated positive world-Y step for that shot, preserving its height. At both step sizes it removed 2, 3, 3 in lite and 2, 3 in full scenery.

## Fresh searches on the stepped layouts

Each search used beam width 1, one center aim per body, zero jitter and the four-shot three-star limit. Every resulting route won in three shots in its search mode. The table also shows what happened when the identical aim points were replayed in the other mode. Each linked JSON file contains the exact world-space aim points in firing order.

| Step | Search mode and exact route | Simulations | Lite replay | Full Alpine replay |
|---|---|---:|---|---|
| 45° | [Lite](../../tests/gameplay/alpine_turntable_routes/step45_lite.json) | 71 | 3, 6, 7 · 3★ | 2, 2, 2 · short |
| 45° | [Full](../../tests/gameplay/alpine_turntable_routes/step45_full.json) | 63 | 3, 4, 6 · short | 2, 6, 8 · 3★ |
| 90° | [Lite](../../tests/gameplay/alpine_turntable_routes/step90_lite.json) | 71 | 3, 6, 7 · 3★ | 2, 6, 7 · 3★ |
| 90° | [Full](../../tests/gameplay/alpine_turntable_routes/step90_full.json) | 73 | 3, 3, 6 · short | 2, 6, 8 · 3★ |

Using the other turn angle also changed the outcome. On the 90° table the 45° search routes removed 3, 3, 4 in lite and 2, 5, 6 in full scenery. On the 45° table the 90° routes removed 3, 3, 4 in lite and 2, 4, 6 in full scenery. All four replays stopped short of seven.

These are measured routes for one 28-product board. The searches did not establish a minimum shot count or measure touch difficulty on a phone.

## What moved after the first shot

All three layouts passed the strict 3.5-second and 20-second no-shot checks. The maximum measured displacement at either endpoint was 1.20 mm, with 0.05° tilt, zero damage and zero removals. In the full Alpine scene the common opening shot removed two counting products. Four bodies had left play when rotation began, leaving 24 on-table survivors, six of which counted toward the goal. The static table emitted no angle updates.

On each stepped table the audit recorded all 24 starting transforms at the transition into `TURNING`. At every emitted angle it compared each transform with the expected world-Y rotation about `Arena.PLATFORM_CENTER` and measured the separation of every pair. The platform anchor stayed fixed, and the visible ring tracked the reported angle throughout 31 updates. At the transition back to `READY` the maximum measured position difference was 0 mm and the orientation difference was below 0.000002°. One physics frame later the position difference from the final turn pose reached 0.285 mm as Jolt resumed normal motion. All survivors in this sample were inside the rim. The separate two-bottle lab covers pieces falling beyond it. [Turntable regression fixtures](../agents/turntable_lab.md)

## Pausing the 45° full scene

On 2026-11-30, a separate control/paused pair ran the calibrated 45° fixture with the full Alpine scene and HUD enabled. The run used Linux x86-64 on an Intel Xeon Platinum 8573C, Godot `4.6.stable.official.89cea1439`, Jolt at fixed 60 fps, and gameplay revision `528681d0d79f9ac3f12062bc6504d870b55554db`. Both processes fired the three exact static-lite aims previously transferred to the 45° full scene. The opening removed two counting products and left 24 bodies on the table. [Exact aims](alpine_turntable_pause/aims.json)

The paused run sent a synthetic application-pause notification at 22.500002° of the first turn. All 24 survivor world transforms and the ring held exactly for 60 physics samples in the background and five after the synthetic foreground notification. The probe confirmed that touch aiming and scripted firing were locked during the turn and with the pause panel open. Emitting the HUD Resume button’s pressed signal closed the panel and completed the turn. The control and paused receipts showed zero measured position and basis-vector differences for the ring and all 24 bodies at turn entry, halfway, and the synchronous first `READY` transition. The probe compares those phases using the 3 mm position and 0.003 basis-axis tolerances.

Both runs recorded **2, 3, 7** cumulative removals after shots one, two and three. Each completed two turns, won three stars on shot three and exited 0 with no failed checks. [Control receipt](alpine_turntable_pause/control.json) · [Paused receipt](alpine_turntable_pause/paused.json)

Godot emitted ObjectDB cleanup warnings and reported 20 resources still in use in control and 24 in paused. [Control log](alpine_turntable_pause/control.log) · [Paused log](alpine_turntable_pause/paused.log)

Run the commands below from the repository root with the archived Linux Godot build on `PATH`. They use the original gameplay revision, a private sandbox and fresh processes. Logs and receipts go in the temporary directory. To compare the stored receipts offline, run `python3 docs/verification/alpine_turntable_pause/readback.py`. [Archive checksums](alpine_turntable_pause/SHA256SUMS)

```sh
set -eu
archive="$PWD/docs/verification/alpine_turntable_pause"
study=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
(cd "$archive" && sha256sum -c SHA256SUMS)
git worktree add --detach "$study/source" 528681d0d79f9ac3f12062bc6504d870b55554db
cd "$study/source"
name="turn9100-pause-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
test ! -e "$box/data/levels/level_9100.json"
cp "$archive/level_9100.json" "$box/tests/gameplay/levels/level_9100.json"
for mode in control paused; do
  status=0
  timeout 150 godot --headless --path "$box" --fixed-fps 60 -s "$archive/check.gd" -- \
    "$mode" "$archive/aims.json" "$study/control.json" "$study/$mode.json" \
    > "$study/$mode.log" 2>&1 || status=$?
  printf '%s\n' "$status" > "$study/$mode.exit"
  test "$status" -eq 0
done
python3 "$archive/readback.py" "$study"
printf 'Receipts and logs in %s\n' "$study"
```

## Reproduce the three fixtures

Run the following commands from the repository root. The benchmark generates an editable seed-41 chapter and calibrates level 9100. Use the **numbered subdirectory** for the input to this experiment. It contains the calibrated goal.

```sh
study=$(mktemp -d)
python3 tools/gameplay/gen/alpine_lab.py --seed 41 --grammar spread \
  --benchmark --level 9100 --sandbox turn9100-control --out "$study/bench"
python3 - "$study" <<'PY'
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
source = (root / "bench" / "9100" / "level_9100.json").read_bytes()
hashes = {
    0: "4912ebd39b08752b5a81b99c3808ef8100f0960c6aa61b8e05def0e3ab9e91cc",
    45: "0fe53e62bd2d85627ea68ec8f6b3da968cccdd0084408cd58c85349fb56fdc1f",
    90: "3e2490938d00ceaabf1ef2802829fc59a28f99bc13fa2dd079022475ec2b1a20",
}
for step, expected in hashes.items():
    data = source
    if step:
        level = json.loads(source)
        level["platform"]["turn_step_degrees"] = step
        data = (json.dumps(level, indent=1, ensure_ascii=False) + "\n").encode()
    assert hashlib.sha256(data).hexdigest() == expected
    (root / f"table-{step}.json").write_bytes(data)
PY
box_name="turn9100-replay-$$"
tools/sandbox.sh "$box_name" import
box="/tmp/ssbox/$box_name"
```

To repeat the carry-over test, run each static route on each temporary fixture. `SOLVE_REAL=1` loads the full Alpine scene with the HUD disabled. Lite and full-scene results are recorded separately.

```sh
for step in 0 45 90; do
  cp "$study/table-$step.json" "$box/tests/gameplay/levels/level_9100.json"
  SOLVE_REAL=0 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/gen/replay_progress.gd -- 9100 \
    "$study/bench/9100/solution_9100.json"
  SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/gen/replay_progress.gd -- 9100 \
    "$box/tests/gameplay/alpine_spread_real/solution_9100.json"
done
```

To replay a fresh search route, install the matching fixture first. This example uses the full-scene route for the 90° table.

```sh
cp "$study/table-90.json" "$box/tests/gameplay/levels/level_9100.json"
SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- 9100 \
  "$box/tests/gameplay/alpine_turntable_routes/step90_full.json"
```

To repeat the search, use `tests/gameplay/slow_solvability.gd` with arguments `-- 9100 9100`, `SOLVE_BEAM=1`, `SOLVE_OFFSETS=1` and `SOLVE_REAL=0` or `1`. The strict no-shot check uses `tests/gameplay/test_stability.gd -- 9100` with `LAB_STRICT_SETTLE=1` and `LAB_LONG_SETTLE=0` or `1`. Use the same imported sandbox and 60 fixed frames per second for both.
