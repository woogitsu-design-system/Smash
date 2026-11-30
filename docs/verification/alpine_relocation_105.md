# Moving one counting product on Alpine seed 105

Seed 104 had nine spread rejections for reaching the calibrated goal too early. For this follow-up, we selected the lowest-ID ordinary spread replacement on seed 105 before running physics. Five of 20 slots qualified (9103, 9107, 9112, 9117 and 9118), so the only comparison was 9103. The control was the ordinary spread board. [Seed 104 results](generator_seed104.md)

## Frozen pair

Among counting products supporting no other item, the rule takes the one nearest another counting product horizontally, breaking ties by item ID. It tests more isolated deck positions on a 10 cm grid, farthest from the remaining counting products first. It accepts the first position passing the layout, visibility, support, counting-supply and novelty checks. A failed search retains the original board. Products, goal and shot budgets stay fixed.

The rule moved p04 from (−0.506, 1.5035, 0.04) to (−0.1, 1.0345, 0.9). Its nearest horizontal distance to a counting neighbor increased from zero to 0.6604 m. The emitted boards each contain 28 products, including the same 11 counting products, with an authored requirement of 10. The three-star budget is six shots.

| Proposal accounting | Count |
|---|---:|
| Whole chapter, base draws | 1,896 (1,476 layout, 238 visibility and 162 novelty rejections, 20 accepted) |
| Whole chapter, spread attempts | 333 (5 first-pass replacements, 2 accepted spacing refinements on 9112 and 9118, 326 unsuccessful proposals) |
| Selected slot, original generation | 49 draws + 7 spread attempts = 56 |
| Selected slot, relocation | 365 eligible destinations, 6 tested (3 layout and 2 visibility rejections, 1 accepted) |
| Selected slot, total including relocation | 62 proposals |

| Raw fixture | SHA-256 frozen before native evaluation |
|---|---|
| Ordinary spread | `a728293bac4ce97a214a27c4ca2d0091a2be5e6b1ac9cd83bb95d68d2380bc2b` |
| Relocated | `54371fe23c38fea087a5bbaaa44d4f173d26b4e8d00bf29b238b9acd160c2689` |

## Native results

Both arms passed the 3.5 s and 20 s unshot checks in Godot 4.6 stable on Linux at 60 fixed frames per second, with zero damage or removals. The benchmark calibrated each arm separately to 10 required removals. Gate 6 allowed the profile to reach 10 on shots 4–6 around the slot target of 5.

| Bounded profile | Control | Relocation |
|---|---|---|
| Cumulative removals | 5, 9, 11 | 4, 6, 9, 10, 11 |
| First shot / calibrated goal | 5/10 | 4/10 |
| First shot reaching goal | 3 (gate 6 rejection) | 4 (gate 6 pass) |
| Profile simulations | 255 | 379 |

The control stopped at gate 6. The relocated board passed all eight gates. The three-star solver used 457 simulations and found a two-shot win within the six-shot budget. Its exact lite replay removed 5 then 10 counting products. The profile and solver used different aim sequences, so the successful solver route reached the goal two shots earlier than the bounded profile. On the sole selected pair this gives 0/1 accepted control and 1/1 accepted treatment. The experiment did not measure acceptance on the other 19 slots.

A separate replay of those same two world-space aims in the full Alpine scene removed 3 then 8 of the required 10. Both shots fired and the route ended below the goal. No alternate full-scene route was sought. The calibrated treatment fixture had the same SHA-256 as its frozen raw layout. [Exact lite aim points](../../tests/gameplay/alpine_relocation_105/level_9103_lite.json)

## Reproduce the pair

Run from a checkout containing the relocation option with Godot 4.6 stable on the path. These commands regenerate the chapter and evaluate only the selected slot in independent sandboxes. The top-level JSON files contain the raw layouts. The benchmark writes its calibrated fixture under the ID when a board reaches the solver.

```sh
study=$(mktemp -d)
lab=tools/gameplay/gen/alpine_lab.py
python3 "$lab" --seed 105 --grammar spread --benchmark --level 9103 \
  --stage-timeout 3600 --sandbox "s105-control-$$" --out "$study/control"
python3 "$lab" --seed 105 --grammar spread --relocate-target 9103 --benchmark --level 9103 \
  --stage-timeout 3600 --sandbox "s105-reloc-$$" --out "$study/treatment"
sha256sum "$study/control/level_9103.json" "$study/treatment/level_9103.json"
```

To reproduce the full-scene transfer, load the calibrated fixture in a separate sandbox and replay the archived two-shot proof.

```sh
name="s105-full-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
cp "$study/treatment/9103/level_9103.json" "$box/tests/gameplay/levels/"
SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- 9103 \
  "$PWD/tests/gameplay/alpine_relocation_105/level_9103_lite.json"
```
