# A 24-attempt relocation cap on Alpine seeds 112–117

This study compares ordinary spread, a 24-attempt relocation cap and the full grid search on six preselected Alpine slots. It uses Godot 4.6 stable (`89cea1439`) and source revision `26984ab9a4a0255c7db2e80ab6e21c56e8824b47`. The selection rule, policies, raw fixtures and ordered traces were recorded before the native runs. The premeasurement manifest has SHA-256 `3b18d27e4b3288466cd83edcd873254b5cbb4b3a61f79af674df61f81af1b4b2`. [Earlier comparison on seeds 109–111](alpine_relocation_budget.md)

## Fixture selection and static cost

For each seed, ordinary spread generates 20 slots. Select the lowest ID for which its mutation ledger records a replacement. The two relocation policies try the same donor and ranked locations with the ordinary chapter neighbors held fixed. They stop at the first legal move. Cap 24 retains the ordinary bytes if the first move is later than rank 24 or no move is found. A position rejected by the footprint precheck still counts as an attempt. A rebuild runs the full layout check for that position.

| Seed / selected ID | First legal rank | Cap attempts / rebuilds | Exhaustive attempts / rebuilds | Cap fixture |
|---|---:|---:|---:|---|
| 112 / 9103 | No legal move | 24 / 0 | 365 / 277 | Ordinary bytes, same as exhaustive |
| 113 / 9106 | 28 | 24 / 21 | 28 / 25 | Ordinary bytes, earlier cutoff than exhaustive |
| 114 / 9103 | No legal move | 24 / 14 | 104 / 53 | Ordinary bytes, same as exhaustive |
| 115 / 9103 | 2 | 2 / 1 | 2 / 1 | Relocated, same as exhaustive |
| 116 / 9105 | 5 | 5 / 1 | 5 / 1 | Relocated, same as exhaustive |
| 117 / 9108 | No legal move | 24 / 10 | 365 / 281 | Ordinary bytes, same as exhaustive |
| Total | | **103 / 47** | **869 / 638** | **5/6 exhaustive fixtures matched** |

Cap 24 captured two of the three legal moves. Across the six selected slots, it saved 766 charged attempts and 591 full rebuilds versus exhaustive search. The base draws plus ordinary spread attempts total 1,679. Including relocation, the total selected-slot proposal counts are 1,679 for ordinary, 1,782 for cap 24 and 2,548 for exhaustive. The three policies map to nine distinct raw fixtures. Each fixture receives one native benchmark and results are reused only for the matching seed, selected level ID and raw SHA-256.

## Native physics and exact replay

Each selected fixture used the standard targeted eight-gate benchmark with the unshot checks at 3.5 s and 20 s. The target was five shots and the gate-6 window was four through six. The bounded removal profile supplies the goal used by gates 5 and 6. Its earliest qualifying shot can differ from the normal solver's verified winning depth.

The native jobs used separate synchronized import caches and output folders for the distinct inputs. An initial ordinary run for seed 115 was launched from a working revision containing the new cap option. Its source fingerprint exposed the mismatch before the run finished. That archive was removed from the evidence. The ordinary measurement was restarted from the preregistered source in a separate cache with the same frozen raw bytes. Both official seed-115 archives require that pinned fingerprint.

For each verified lite winner, the full-scene check uses the same calibrated bytes and exact stored aim sequence. Its strict outcome requires every recorded aim to fire and a final three-star victory. An earlier terminal state that leaves a later aim unfired is part of the strict result.

| Seed / fixture | Policy uses | Objects / counting | Raw goal → computed threshold | Profile removals | Simulations | Effective shot | Terminal gate |
|---|---|---:|---:|---|---:|---:|---|
| 112 ordinary | Ordinary, cap 24, exhaustive | 25 / 11 | 10 → 10 | 6, 9, 10, 11 | 302 | 3 | F6 |
| 113 ordinary | Ordinary, cap 24 | 34 / 7 | 6 → 6 | 4, 5, 6, 6, 7 | 478 | 3 | F5 |
| 113 exhaustive | exhaustive | 34 / 7 | 6 → 6 | 3, 5, 6, 6, 7 | 445 | 3 | F6 |
| 114 ordinary | Ordinary, cap 24, exhaustive | 33 / 9 | 8 → 8 | 4, 6, 9 | 315 | 3 | F6 |
| 115 ordinary | Ordinary | 23 / 8 | 7 → 7 | 3, 5, 6, 8 | 338 | 4 | Pass |
| 115 exhaustive | cap 24, exhaustive | 23 / 8 | 7 → 7 | 3, 4, 5, 6, 7, 8 | 465 | 5 | Pass |
| 116 ordinary | Ordinary | 24 / 12 | 9 → 11 | 6, 8, 9, 11, 12 | 277 | 4 | Pass |
| 116 exhaustive | cap 24, exhaustive | 24 / 12 | 9 → 11 | 7, 9, 10, 12 | 227 | 4 | Pass |
| 117 ordinary | Ordinary, cap 24, exhaustive | 29 / 13 | 12 → 12 | 5, 7, 10, 12, 13 | 424 | 4 | Pass |

All nine fixtures passed both stability checks with zero removals and zero damage. Each policy passed all eight gates on the same **3/6** slots. The five accepted native executions represent five distinct raw fixtures. On seed 113, exhaustive relocation reduced the profile opener from 4/6 to 3/6 and cleared gate 5. The goal still fell on the third shot, so exhaustive failed gate 6.

## Exact aim sequences

| Exact lite proof | Solve simulations | Lite removals | Lite shots | Full-scene removals | Strict transfer |
|---|---:|---|---|---|---|
| [115 ordinary](../../tests/gameplay/alpine_relocation_cap24/seed_115_level_9103_ordinary_lite.json) | 553 | 3, 6, 7 | 3 / 6 | 4, 5, 6 | Miss (6/7) |
| [115 exhaustive](../../tests/gameplay/alpine_relocation_cap24/seed_115_level_9103_exhaustive_lite.json) | 568 | 2, 5, 7 | 3 / 6 | 3, 5, 7 | 3★ |
| [116 ordinary](../../tests/gameplay/alpine_relocation_cap24/seed_116_level_9105_ordinary_lite.json) | 461 | 7, 8, 10, 11 | 4 / 6 | 4, 5, 7, 8 | Miss (8/11) |
| [116 exhaustive](../../tests/gameplay/alpine_relocation_cap24/seed_116_level_9105_exhaustive_lite.json) | 546 | 7, 8, 10, 12 | 4 / 6 | 4, 5, 8, 10 | Miss (10/11) |
| [117 ordinary](../../tests/gameplay/alpine_relocation_cap24/seed_117_level_9108_ordinary_lite.json) | 772 | 5, 9, 11, 12 | 4 / 6 | 5, 8, 10, 10 | Miss (10/12) |

One of the five distinct lite routes won in the full Alpine scene using exactly the same aims. The relocated seed-115 fixture did so in three shots. Its ordinary fixture ended one product short. Both lite winners on that seed reached the goal in three shots, below the bounded profile window. All five full replays fired every recorded aim.

## Frozen fixture hashes

Each row identifies the raw JSON and, where the benchmark reached it, the calibrated JSON used by the normal solver. Both hashes are SHA-256 of the emitted bytes.

| Seed / fixture | Raw SHA-256 | Calibrated SHA-256 |
|---|---|---|
| 112 ordinary | `8473b41e61b5312e9d3eee6053ce0042a98bb1a7440ec12610abe9cde90d1cf2` | F6 rejection |
| 113 ordinary | `6e781a69097e5b650d36c01b4ee55220d496d218ab32be0d80f78894e9e8f2c1` | F5 rejection |
| 113 exhaustive | `cfc1a74ce316574e6a8f98e5f1b255154d3144b26b3ed92ea1456b39929766f2` | F6 rejection |
| 114 ordinary | `aba5dbd08f0b1f3d3225f80fa26bbc5f4bd3590f600dd82aece5edd65cf73278` | F6 rejection |
| 115 ordinary | `86600482f3e9013c84130ec6278c7fdc5caf36bf9d934acb9490887c9e0597e5` | `86600482f3e9013c84130ec6278c7fdc5caf36bf9d934acb9490887c9e0597e5` |
| 115 exhaustive | `590a29367e2fd84ae0a9ffd9070d08d42ab4fc21d17539d50633862547e905a6` | `590a29367e2fd84ae0a9ffd9070d08d42ab4fc21d17539d50633862547e905a6` |
| 116 ordinary | `2d2ddf9cd83ca968c5891bc172766421f94c5e80a07f731bf286763c0de243ed` | `b0612be2c8226ef8615bf943a000bdcc5ea3efca0bffe5a57d223f0661d43efd` |
| 116 exhaustive | `ceedce57bd829e823a5f83d933f4029f993695fb204e6eefdae36e495de875c7` | `351fdd06a6882af4b5a7e914baf2b89d7b703774db368f786a92368bca66d6aa` |
| 117 ordinary | `390689547a9c6d63af85cb1d0f9e88e2cdd9c5d3964f762bb7ed9d4e248b250f` | `390689547a9c6d63af85cb1d0f9e88e2cdd9c5d3964f762bb7ed9d4e248b250f` |

## Reproduce the measurements

Start in a checkout containing this report with the pinned Godot build available on PATH. Save the proof path before switching to the separate worktree. Run one ordinary fixture per seed and a second fixture wherever the exhaustive move changed the bytes. The sandbox names below keep those nine inputs separate.

```sh
set -eu
proofs="$PWD/tests/gameplay/alpine_relocation_cap24"
study=$(mktemp -d)
git worktree add --detach "$study/source" 26984ab9a4a0255c7db2e80ab6e21c56e8824b47
cd "$study/source"
for seed in 112 113 114 115 116 117; do
  case "$seed" in
    113) id=9106 ;;
    116) id=9105 ;;
    117) id=9108 ;;
    *) id=9103 ;;
  esac
  python3 tools/gameplay/gen/alpine_lab.py --seed "$seed" --grammar spread \
    --benchmark --level "$id" --stage-timeout 3600 \
    --sandbox "cap24-study-$seed-ordinary-$$" --out "$study/$seed-ordinary"
  case "$seed" in
    113|115|116)
      python3 tools/gameplay/gen/alpine_lab.py --seed "$seed" --grammar spread \
        --relocate-target "$id" --benchmark --level "$id" --stage-timeout 3600 \
        --sandbox "cap24-study-$seed-exhaustive-$$" --out "$study/$seed-exhaustive"
      ;;
  esac
done
```

For static costs when exhaustive finds no move, run the same relocation command for the selected ID without `--benchmark`, `--level`, or `--sandbox` and choose a fresh output directory. The pinned generator reports the total attempts and the first legal rank. A cap-24 policy takes the first legal move only at rank 24 or earlier. Otherwise it uses the ordinary bytes. The rebuild counts come from observing which charged candidates call the ordinary layout checker after the footprint precheck.

Each archived lite proof below names its calibrated fixture by seed, level ID and arm. Reuse those boards in a separate synchronized sandbox for full-scene replay.

```sh
name="cap24-study-full-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
for proof in "$proofs"/seed_*_lite.json; do
  line=${proof##*/seed_}
  seed=${line%%_*}
  line=${line#*_level_}
  id=${line%%_*}
  arm=${line#*_}
  arm=${arm%_lite.json}
  cp "$study/$seed-$arm/$id/level_$id.json" "$box/tests/gameplay/levels/"
  SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/gen/replay_progress.gd -- "$id" "$proof"
done
```
