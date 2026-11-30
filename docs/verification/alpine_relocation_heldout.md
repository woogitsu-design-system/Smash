# One-target relocation on held-out Alpine seeds 106–108

The preregistration selected the lowest ID replaced by ordinary spread in each of seeds 106, 107 and 108. All six raw fixtures and their hashes were frozen before native measurement at revision `b7adcd576512cfefa9972ea5d31bac23e815ffe4`. Each generation screened 20 boards. Each benchmark measured just its selected board. If all relocation proposals failed, the original board still went through an independent treatment run. The earlier seed-105 pair was a separate experiment. [Rule and seed-105 results](alpine_relocation_105.md)

Ordinary spread passed the eight native gates on **1/3** selected boards. The relocation arm passed on **2/3**. Seed 106 changed from rejection to acceptance, 107 remained rejected and 108 passed in both arms with byte-identical boards. The controls consumed 157 selected-slot proposals in total and the relocation arms consumed 645, including 488 relocation attempts. Six measured runs covered five distinct raw fixtures. Three runs passed, representing two distinct calibrated boards. Three selected pairs provide a limited comparison. They do not estimate the acceptance rate across all generated slots or seeds.

## Selection and proposals

| Seed | Eligible spread IDs (selected in bold) | Selected draws + spread attempts | Relocation attempts / eligible points | Selected total, control → treatment | Whole-chapter draws + ordinary spread attempts |
|---|---|---:|---:|---:|---:|
| 106 | **9105**, 9117, 9118 | 24 + 1 | 2 / 365 | 25 → 27 | 2,067 + 432 |
| 107 | **9103**, 9105, 9113, 9114, 9115, 9117 | 56 + 5 | 121 / 365 | 61 → 182 | 8,050 + 254 |
| 108 | **9103**, 9109, 9114, 9118 | 10 + 61 | 365 / 365 | 71 → 436 | 2,855 + 354 |

On 106 the second proposal moved p05 after one layout rejection. Its minimum horizontal distance to another counting product increased from 0 to 0.747 m. On 107 the 121st proposal moved p11, increasing its clearance from 0 to 0.368 m. The preceding proposals failed layout (104), visibility (4), support (4) or novelty (8). On 108 every proposal for p05 failed: layout (240), visibility (21), support (40) or novelty (64). Its treatment therefore retained the complete original fixture. Each seed kept its counting supply, raw goal and six-shot three-star budget.

## Native benchmark

All six boards passed the 3.5 s and 20 s unshot checks with zero damage and zero removals. The maximum horizontal/vertical displacement on both checks was 1.9/0.4 mm for 106, 3.9/0.7 mm for 107 and 0.8/0.7 mm for 108. The intended profile depth for all three slots was five shots, with an inclusive gate-6 window of four through six. The calibration rule yielded the same required count on the two arms of each seed. The published profile depths below count the first shot reaching that requirement, even when the first-shot gate ended evaluation earlier.

| Seed / arm | Counting supply | Raw → calibrated goal | Bounded cumulative profile | Profile simulations | Profile depth | Terminal gate |
|---|---:|---:|---|---:|---:|---|
| 106 control | 13 | 10 → 12 | 5, 10, 12, 13 | 167 | 3 | F6 |
| 106 treatment | 13 | 10 → 12 | 4, 7, 11, 12, 13 | 274 | 4 | Pass |
| 107 control | 8 | 7 → 7 | 5, 7, 8 | 270 | 2 | F5 (5/7 on shot one) |
| 107 treatment | 8 | 7 → 7 | 4, 6, 8 | 276 | 3 | F6 |
| 108 control | 8 | 7 → 7 | 3, 4, 4, 7, 8 | 340 | 4 | Pass |
| 108 fallback | 8 | 7 → 7 | 3, 4, 4, 7, 8 | 340 | 4 | Pass |

## Winning solver routes and full-scene transfer

Each winning normal solver route independently replayed in four of six shots, inside the four-to-six profile window. The three rejected arms stopped before the normal solver and have no measured winning route. The same archived world-space aims were replayed against the calibrated boards in the full Alpine scene, without a new search.

| Seed / arm | Normal solver simulations | Verified lite removal counts | Full-scene removal counts | Full outcome |
|---|---:|---|---|---|
| [106 treatment](../../tests/gameplay/alpine_relocation_heldout/seed_106_level_9105_lite.json) | 601 | 4, 7, 11, 12 | 4, 5, 6, 7 | Below 12 after all four shots |
| [108 control and fallback](../../tests/gameplay/alpine_relocation_heldout/seed_108_level_9103_lite.json) | 731 each | 3, 5, 6, 7 in each run | 3, 5, 6, 7 in each run | Both won on shot 4 |

The two independent 108 runs produced identical aim coordinates and calibrated fixtures, so they share one archived proof. Of the two distinct accepted fixtures, one exact lite route transferred to a full-scene win. A missed transfer reports only the outcome of those fixed aims.

## Fixture identity

The hashes are SHA-256 of the emitted JSON bytes. The benchmark writes a calibrated fixture only after F6 passes. The two 108 arms had matching bytes before and after calibration.

| Seed / arm | Raw SHA-256 | Calibrated SHA-256 |
|---|---|---|
| 106 control | `90999f88e518e83532200703d107367fa7ab1e2598ac94b346e697481d5efef0` | F6 not passed |
| 106 relocated | `763e078faf2d6f3afbac8510ba12b1cdb803a9fbf51b27ca541fb1f441bbbfbc` | `58bbae9614632cbe4bcb6ce726e2887c26b6fd54bd72e68609ada131e6a0a472` |
| 107 control | `89f9658b5dcea96e998c9f85a3831fca31b9dc79b867b0ee6e19002c1ae32c4a` | F6 not passed |
| 107 relocated | `cbe47ec9ea7b6717b649cfeaf04ea728e7898ca447a4f6d3afa06d1051103e10` | F6 not passed |
| 108 control | `163d434c4ba83f991474cd208bcf910ca391cec70dd1fa3ab980b2012aa84776` | `163d434c4ba83f991474cd208bcf910ca391cec70dd1fa3ab980b2012aa84776` |
| 108 relocated | `163d434c4ba83f991474cd208bcf910ca391cec70dd1fa3ab980b2012aa84776` | `163d434c4ba83f991474cd208bcf910ca391cec70dd1fa3ab980b2012aa84776` |

## Reproduce the measurements

Run from the repository root with Godot 4.6 stable on the path. The two invocations for each seed use different benchmark sandboxes. Each output contains the whole static chapter and native logs for the selected ID.

```sh
study=$(mktemp -d)
lab=tools/gameplay/gen/alpine_lab.py
for seed in 106 107 108; do
  case "$seed" in 106) id=9105 ;; *) id=9103 ;; esac
  for arm in control relocated; do
    set --
    if [ "$arm" = relocated ]; then set -- --relocate-target "$id"; fi
    python3 "$lab" --seed "$seed" --grammar spread "$@" --benchmark --level "$id" \
      --stage-timeout 3600 --sandbox "held-$seed-$arm-$$" --out "$study/$seed-$arm"
  done
done
```

To repeat the full-scene transfers, reuse the calibrated outputs above and the archived aim files from this checkout. The separate replay sandbox loads each calibrated board before its own route.

```sh
name="held-full-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
for pair in 106-relocated 108-control 108-relocated; do
  seed=${pair%-*}
  case "$seed" in 106) id=9105 ;; *) id=9103 ;; esac
  cp "$study/$pair/$id/level_$id.json" "$box/tests/gameplay/levels/"
  SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/gen/replay_progress.gd -- "$id" \
    "$PWD/tests/gameplay/alpine_relocation_heldout/seed_${seed}_level_${id}_lite.json"
done
```

## Separate full-scene search on 106/9105

After the fixed transfers were evaluated, a full-scene search on the relocated 106 fixture found a different four-shot, three-star route. The search used beam width 1 and one center aim per product. It took 68 simulations. Exact prefix replays in the full scene removed 3, 5, 10 and 13 products, reaching the requirement of 12 on the fourth shot. The fixed lite transfer above still records 7 of 12. [Exact full-scene aims](../../tests/gameplay/alpine_relocation_heldout/seed_106_level_9105_full.json)

```sh
cp "$study/106-relocated/9105/level_9105.json" "$box/tests/gameplay/levels/"
SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- 9105 \
  "$PWD/tests/gameplay/alpine_relocation_heldout/seed_106_level_9105_full.json"
```
