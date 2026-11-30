# First-shot cascades in Alpine lab level 9106

On seed 2026, moving two ice pillars from the rear rack to opposite sides of the deck reduced removals on two recorded opening shots. The native search reported four removals for its best opening and passed the 65% first-shot gate. Replaying an earlier aim on that same layout removed five of the seven required pieces (71.4%). The benchmark ultimately rejected the layout at gate 6 because the search reached seven removals on shot two, against a target of five.

## Three fixtures, one shot target

All three fixtures use the same `break_ice` goal type and base cannon. The ground-target option adds a ninth counting piece, `p30`, to the ordinary spread fixture. The two-cap experiment instead starts from ordinary spread and moves existing rear rack caps `p26` and `p28` onto the deck. It preserves the eight counting items and every other product pose. The caps move from (−0.2, 3.00, −0.67) and (0.6, 3.35, −0.67) to (−0.9, 1.11, 0.2) and (0.9, 1.11, 0.2) metres respectively. The moved pair was chosen after examining the original cascade. The first 63 placements failed static gate 1. The 64th passed the layout, ground-support, visibility and chapter/campaign novelty checks. [Ground-target experiment](generator_ground_target.md)

| Fixture | Counting / required | Search profile, cumulative removals | Gate 5, first shot / required | First failed gate |
|---|---:|---|---:|---|
| Ordinary spread | 8 / 7 | 7, 8 | 7/7 (100%) | 5 |
| Spread with added ground pillar | 9 / 8 | 7, 9 | 7/8 (87.5%) | 5 |
| Spread with two caps moved | 8 / 7 | 4, 7, 8 | 4/7 (57.1%) | 6 |

Godot 4.6 stable build `89cea1439` ran Jolt at 60 fixed physics ticks per second on Linux. Each fixture passed the 3.5-second and 20-second no-shot tests. The largest final displacement from an authored position was 3.37 mm in the first two and 1.27 mm in the third. The lite removal profile used beam width 2 and three aim offsets per body. It recorded 215, 224 and 324 simulations respectively. At target depth five the required counts calculated from the profiles equaled the original fixture requirements. All three runs stopped before the three-star search and route replay gates.

## Fixed opening shots

A and B are exact world-space aims retained from the original comparison. On all three layouts the projectile first contacted the foreground juice carton `p06`. Each table entry lists the counted removals in event order. The tracker marked every one as removed without destruction.

| Aim | Ordinary spread | With added ground pillar | With two caps moved |
|---|---|---|---|
| A | **6** · p23, p26, p27, p20, p24, p28 | **7** · p23, p26, p27, p20, p24, p28, p30 | **5** · p23, p27, p24, p25, p28 |
| B | **7** · p26, p25, p24, p23, p20, p27, p28 | **7** · p26, p25, p24, p23, p20, p27, p28 | **4** · p24, p25, p23, p27 |

Aim B toppled all seven counting pieces in the original rear rank. The added ground pillar survived B but fell during A, although its starting position was 0.92 m from the nearest existing counting piece. Moving two of the rear caps reduced B from seven removals to four. On A, the relocated `p28` still fell.

The solver ranks candidate shots and replays a shortlist from the starting state. On the two-cap fixture the two shortlisted openings removed two and four. The four-removal opening, C, hit `p06` first and removed p23, p24, p20 and p27. Both relocated pillars survived. The known aim A exceeds that bounded search result by one removal. Passing gate 5 describes the measured search on this fixture. [Solver implementation](../../tests/gameplay/support/solver.gd)

## Reproduce the fixtures and openings

From the repository root, create a temporary directory and run the ordinary single-level benchmark for each generated fixture.

```sh
study=$(mktemp -d)
python3 tools/gameplay/gen/alpine_lab.py --seed 2026 --grammar spread \
  --benchmark --level 9106 --sandbox firstshot-control --out "$study/spread"
python3 tools/gameplay/gen/alpine_lab.py --seed 2026 --grammar spread --ground-target 9106 \
  --benchmark --level 9106 --sandbox firstshot-ground --out "$study/ground"
```

Build the two-cap fixture from the same ordinary spread recipe. Keep the design string when comparing file hashes.

```sh
python3 - "$study" <<'PY'
import pprint, runpy, sys
from pathlib import Path
study = Path(sys.argv[1])
chapter = runpy.run_path(str(study / "spread/chapter_03.py"))["LEVELS"]
spec = next(level for level in chapter if level["id"] == 9106)
caps = spec["layers"][9].split()
caps[1] = "ice_pillar@-0.90,0.20"
caps[3] = "ice_pillar@0.90,0.20"
spec["layers"][9] = " ".join(caps)
spec["design"] += ", scratch=cluster-relocation"
(study / "two_caps.py").write_text("LEVELS = " + pprint.pformat([spec], sort_dicts=False) + "\n")
PY
python3 tools/gameplay/layout_tool.py build --recipes "$study/two_caps.py" --out "$study/two_caps"
(cd "$study" && sha256sum -c - <<'HASHES'
21f9292ba4874b3e5979f6e335df35b23d0673295e31b1533f823740e58208dc  spread/level_9106.json
ac0b60a6881f403e595424d50b83629f50ff5594b50447f5eed4c4dea9de3285  ground/level_9106.json
1ccdecc9fdf907f6b02c36e2e8d69eb1c7051c63604f98b40f4ff058de986c97  two_caps/level_9106.json
HASHES
)
```

The experimental run supplied the rebuilt chapter to the same targeted native benchmark evaluator. To repeat its profile and the independent one-shot checks directly, import a private sandbox. Preserve the full precision of each aim point. A and B run on all three fixtures, and C runs on the two-cap fixture.

```sh
echo '{"shots":[[0.08403284102678299,2.5289723873138428,0.039961617439985275]]}' > "$study/A.json"
echo '{"shots":[[-0.2931200861930847,2.9992873668670654,-0.6669756770133972]]}' > "$study/B.json"
echo '{"shots":[[0.29339271783828735,2.6676950454711914,-0.6696978211402893]]}' > "$study/C.json"
box_name="firstshot-replay-$$"
tools/sandbox.sh "$box_name" import
box="/tmp/ssbox/$box_name"
for variant in spread ground two_caps; do
  cp "$study/$variant/level_9106.json" "$box/tests/gameplay/levels/level_9106.json"
  for aim in A B; do
    godot --headless --path "$box" --fixed-fps 60 -s res://tools/gameplay/gen/replay_progress.gd \
      -- 9106 "$study/$aim.json"
  done
done
godot --headless --path "$box" --fixed-fps 60 -s res://tools/gameplay/gen/replay_progress.gd \
  -- 9106 "$study/C.json"
SOLVE_BEAM=2 SOLVE_OFFSETS=3 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/removal_profile.gd -- 9106 9106 6
```

The single-shot replay prints the removal count under the actual fixture goal. Only B on ordinary spread wins immediately. The item-event audit used a fresh lite simulation for each shot and recorded first contact and counted removal events with the goal temporarily set to 999.
