# Full-scene routes for the five seed 104 winners

The [whole-chapter benchmark](generator_seed104.md) accepted the same five of 20 boards in each grammar. Their calibrated fixture bytes and lite shot arrays matched across arms. Replaying the exact lite aims in the full Alpine scene won on **1/5 distinct boards** in each arm, level 9104. A follow-up search found full-scene three-star routes for **all four original misses**. Together the two methods supply a winning route for **5/5 accepted boards**. The other 15 boards were outside this follow-up.

## Replay results

Each sequence gives cumulative counting targets removed after successive shots. The shot limit is the three-star threshold. Search simulations count the fresh full-scene solver runs only. Each level ID links to the archived world-space aim points.

| Level | Required | Exact lite route in full scene | Archived route in full scene | Shots / limit | Search simulations |
|---|---:|---|---|---:|---:|
| [9100](../../tests/gameplay/alpine_seed104_full/level_9100.json) | 4 | 2, 2 | 2, 3, 4 | 3 / 4 | 64 |
| [9102](../../tests/gameplay/alpine_seed104_full/level_9102.json) | 3 | 0, 1 | 0, 1, 2, 3 | 4 / 5 | 84 |
| [9104](../../tests/gameplay/alpine_seed104_full/level_9104.json) | 7 | 3, 6, 7 | 3, 6, 7 | 3 / 5 | 0 (transferred) |
| [9113](../../tests/gameplay/alpine_seed104_full/level_9113.json) | 16 | 6, 9, 10, 14 | 5, 8, 9, 13, 16 | 5 / 6 | 91 |
| [9116](../../tests/gameplay/alpine_seed104_full/level_9116.json) | 12 | 5, 9, 10, 10 | 5, 9, 11, 12 | 4 / 6 | 54 |

The four searches used the full scene, base cannon, beam width 1, one candidate offset, zero extra shots and zero jitter. Each won at the first search width. Total search cost was 293 simulations. Independent replays of the five archived shot arrays reproduced every prefix in the table and fired every listed shot. The level 9104 route also reproduced from both arms’ calibrated fixtures. These checks used Godot 4.6 stable on Linux at 60 fixed frames per second.

| Level | Calibrated fixture SHA-256, shared by v0 and spread |
|---|---|
| 9100 | `a2c3c6d63c36bf5696585bc8f18962f22a9d205d08526fafbeeba6214ee06ed1` |
| 9102 | `5e7c411003ffe096a247e7cfcb45279dda6157ec5b26871d8d202fbc55783bc6` |
| 9104 | `be2baa457ecd808f4dc82dee5e9180cbd319374651db678b9aa718d3be956e50` |
| 9113 | `aef59876f51bd3a8c632606bd11c2887ec3e286ea03d90bd02da160e8977dc5b` |
| 9116 | `e151145199d0517e7e3ddd604adae69db7e13562d9ea7344c1939653b6617135` |

## Reproduce a route

Run from the repository root. Set `id` to any table entry. The benchmark writes the calibrated fixture in the ID subdirectory. Check its SHA-256 against the table before loading it in the replay sandbox.

```sh
id=9102
study=$(mktemp -d)
python3 tools/gameplay/gen/alpine_lab.py --seed 104 --grammar spread --benchmark \
  --level "$id" --stage-timeout 3600 --sandbox "s104-cal-$$" --out "$study"
name="s104-full-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
sha256sum "$study/$id/level_$id.json"
cp "$study/$id/level_$id.json" "$box/tests/gameplay/levels/"
SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- "$id" \
  "$PWD/tests/gameplay/alpine_seed104_full/level_$id.json"
```

To repeat the fresh search on one of the four original misses, use the same calibrated fixture and sandbox.

```sh
mkdir -p "$study/full"
SOLVE_REAL=1 SOLVE_BEAM=1 SOLVE_OFFSETS=1 SOLVE_EXTRA=0 SOLVE_JITTER=0 \
  godot --headless --path "$box" --fixed-fps 60 \
  -s res://tests/gameplay/slow_solvability.gd -- "$id" "$id" "$study/full"
```
