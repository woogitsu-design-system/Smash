# Alpine lab stability at the endpoint and during settling

For seed 41, both v0 and spread passed 17 of 20 layouts under the official 10 mm endpoint rule. Applying the same limit at every sampled physics frame would admit 16 of 20 in each chapter. The difference was level 9116, whose fixture is byte-identical in the two chapters.

| Strict displacement measurement | v0 | Spread |
|---|---:|---:|
| At frame 210, layouts within 10 mm | 17/20 | 17/20 |
| At all 210 sampled frames, layouts within 10 mm | 16/20 | 16/20 |
| Largest displacement on 9116 at frame 210 | 8.999 mm | 8.999 mm |
| Largest displacement on 9116 during settling | 11.106 mm at frame 25 | 11.106 mm at frame 25 |

Levels 9102, 9105 and 9118 exceeded 10 mm under both measurements. In all 40 runs the peak was larger than the endpoint. Every endpoint matched the corresponding official stability log at its printed precision of 0.01 mm. Level 9116 later failed the first-shot test in both chapters, so an additional peak-displacement requirement would leave their measured eight-gate yields at 4/20 and 6/20 respectively. [Paired benchmark results](generator_spread.md)

## What was measured

The inputs were all 20 raw generated Alpine fixtures (9100–9119) for each grammar, before profile calibration, from the project tree at `4187407`. Godot 4.6 stable (`89cea1439`) ran Jolt at 60 fixed ticks per second on Linux. Each level started in its own fresh lite Gameplay world, with no shot fired. At each of 210 successive SceneTree physics-frame signals, the probe measured the 3D distance from each body's authored position to its current global position. The largest distance among all bodies at signal 210 is the endpoint. The peak is the largest such value over all 210 samples, with the first sample attaining it recorded as the peak frame. A body's return towards its authored position reduces its displacement. The distance is measured from the same authored origin at every sample.

The official gate additionally checks tilt, damage, removals and game state. The alternative verdicts above keep those official checks and add the sampled peak to the displacement criterion. This comparison covers the 3.5-second test.

A later study repeated the stock endpoint check on five archived fixtures and added an independent 1,200-sample check for each. [Short and extended settling](alpine_late_settle.md)

## Sensitivity to the endpoint limit

An offline analysis applied an 11 mm limit to the archived 210-tick endpoints and kept the other F4 checks. In the 40 measured slots from seed 41, the number passing would rise from 17 to 19 out of 20 in each grammar. Counting each exact fixture once, the number would rise from 24 to 26 out of 27. The two changes are levels 9102 at 10.09 mm and 9105 at 10.36 mm. For each of these fixtures, the archived 1,200-tick check reported the same endpoint as the 210-tick check. The stock limit remains 10 mm. The original fixtures newly eligible at 11 mm lack measurements for F5–F8 under that limit. [Method and archived inputs](alpine_seed41_f4_margin/plan.md)

Run the archived comparison from the repository root.

```sh
python3 -B docs/verification/alpine_seed41_f4_margin/check.py
```

A separate stock experiment measured the effect of swapping two product entries on 9105 at the 10 mm limit. [Product order and short settling on 9105](alpine_9105_product_order.md)

## Reproduce

Run from the repository root with Godot 4.6 stable on the path. The output directory and the sandbox name below are private to this run.

```sh
out=$(mktemp -d)
box_name=settle-trajectory-$$
tools/sandbox.sh "$box_name" import
box=/tmp/ssbox/$box_name
for grammar in v0 spread; do
  python3 tools/gameplay/gen/alpine_lab.py --seed 41 --grammar "$grammar" --out "$out/$grammar"
  cp "$out/$grammar"/level_*.json "$box/tests/gameplay/levels/"
  godot --headless --path "$box" --fixed-fps 60 -s res://tools/gameplay/measure_settle_trajectory.gd \
    > "$out/$grammar.trace.log" 2>&1
  LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=0 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tests/gameplay/test_stability.gd -- 9100 9119 > "$out/$grammar.endpoint.log" 2>&1 || {
      test "$?" -eq 1 && grep -Fq 'stability: 20 level(s), 3 failure(s)' "$out/$grammar.endpoint.log" || exit 1
    }
done
printf 'Logs: %s\n' "$out"
```

The probe prints one `TRACE` row per level. The standard test prints a `LAB` endpoint and a pass/fail verdict for each fixture. Its nonzero exit is expected for these chapters because three levels fail the strict check.
