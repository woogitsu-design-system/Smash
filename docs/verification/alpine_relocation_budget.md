# Capping one-target relocation on Alpine seeds 109–111

Across three preselected ordinary-spread slots, a six-proposal cap saved **46 relocation attempts** versus exhaustive search and reproduced **0/3** exhaustive fixtures byte-for-byte. A 24-proposal cap saved **9 attempts** and reproduced **2/3** exhaustive fixtures. The caps and the selected level IDs were fixed before native measurement. Each seed generated a 20-slot chapter. The comparison covers one slot per seed and gives no chapter-wide yield estimate. [Earlier held-out comparison](alpine_relocation_heldout.md)

## Selection and proposal cost

For each seed, take the lowest ID that ordinary spread replaced. Use the existing single-target rule on that slot with all other chapter recipes fixed. The rule chooses the counting product with the closest horizontal counting neighbor among products that support no others, breaking ties by product ID. It tries strictly more isolated deck points on a 10 cm grid, farthest from the other counting products first, and stops at the first passing static check. The finite policies use prefixes of that same candidate order. If a cap ends before the first legal move, the result is the original fixture byte-for-byte. The exhaustive policy also stops at the first legal move. Every actual candidate rebuild counts once, even if a check rejects it. [Single-target relocation rule](alpine_relocation_105.md)

| Seed | Eligible spread IDs (selected in bold) | Selected draws + spread attempts | Whole-chapter draws + spread attempts | Donor | First legal rank / eligible points |
|---|---|---:|---:|---|---:|
| 109 | **9105**, 9108, 9109, 9112, 9113 | 15 + 1 | 3,976 + 328 | p07 | 9 / 365 |
| 110 | **9111**, 9114 | 154 + 10 | 3,427 + 272 | p06 | 22 / 365 |
| 111 | **9105**, 9109, 9111 | 13 + 3 | 3,567 + 342 | p04 | 33 / 364 |

The legal moves put p07 at (0.5, 0.7), p06 at (0.2, 0.9) and p04 at (−0.9, 0.1) in deck x/z meters. Minimum horizontal counting-neighbor clearance went from zero to 0.670, 0.883 and 0.438 m, respectively. The earlier proposals failed layout 8 times on 109, layout 20 times and support once on 110, and layout 32 times on 111. Each relocation preserved the items other than the donor, counting IDs, authored goal and shot budgets.

| Seed | Relocation attempts (ordinary / cap 6 / cap 24 / exhaustive) | Selected total proposals (same order) | Attempts saved by cap 6 / cap 24 vs. exhaustive | Policies yielding exhaustive fixture |
|---|---|---|---|---|
| 109 | 0 / 6 / 9 / 9 | 16 / 22 / 25 / 25 | 3 / 0 | Cap 24, exhaustive |
| 110 | 0 / 6 / 22 / 22 | 164 / 170 / 186 / 186 | 16 / 0 | Cap 24, exhaustive |
| 111 | 0 / 6 / 24 / 33 | 16 / 22 / 40 / 49 | 27 / 9 | Exhaustive |
| Total | 0 / 18 / 55 / 64 | 196 / 214 / 251 / 260 | 46 / 9 | — |

The six-proposal policy hit its budget on all three seeds and returned the ordinary bytes each time. The 24-proposal policy hit its budget only on 111. These costs apply to the selected slot per policy, even when the native result is shared by multiple policies. On the moved CLI arms, `benchmark.json` includes relocation attempts in both `mutation_attempts` and `total_proposals` and reports them separately as `relocation_attempts`.

## Native benchmark

Each distinct tuple of seed, selected ID and raw SHA-256 ran once in its own benchmark sandbox. The 12 policy assignments therefore share six native measurements. All six passed the 3.5 s and 20 s unshot stability checks with zero damage and zero removals. The largest horizontal/vertical displacement, identical for the two fixtures at both durations on each seed, was 1.2/0.3 mm on 109, 3.2/0.6 mm on 110 and 1.6/0.3 mm on 111.

The benchmark computed a calibrated requirement for each fixture from its bounded profile. It takes the smaller of the shot-five count (or final count if the profile ends sooner) and one less than the counting supply. Gate 5 caps the profile's first shot at 65% of this requirement. Gate 6 compares the first profile shot reaching the requirement to the four-to-six window around the target of five. The calibrated file is written only after gate 6 passes. Gate 7 requires a verified three-star solver replay within six shots, and gate 8 checks that its counts have no pair of consecutive empty shots. [Benchmark gates](../../tools/gameplay/gen/README.md)

| Seed / fixture | Policies using this measurement | Objects / counting | Authored → calibrated goal | Bounded removal profile | Profile simulations | Profile depth | Gate outcome |
|---|---|---:|---:|---|---:|---:|---|
| 109 ordinary | Ordinary, cap 6 | 25 / 13 | 10 → 12 | 6, 9, 11, 13 | 296 | 4 | Pass |
| 109 relocated | Cap 24, exhaustive | 25 / 13 | 10 → 12 | 3, 8, 11, 12, 13 | 424 | 4 | Pass |
| 110 ordinary | Ordinary, cap 6 | 28 / 10 | 9 → 9 | 4, 7, 9, 10 | 368 | 3 | F6 |
| 110 relocated | Cap 24, exhaustive | 28 / 10 | 9 → 9 | 4, 7, 8, 10 | 362 | 4 | Pass |
| 111 ordinary | Ordinary, cap 6, cap 24 | 23 / 11 | 9 → 10 | 3, 7, 8, 9, 10, 11 | 360 | 5 | Pass |
| 111 relocated | Exhaustive | 23 / 11 | 9 → 10 | 3, 7, 9, 10, 11 | 271 | 4 | Pass |

Ordinary spread and cap 6 each pass on **2/3** selected slots. Cap 24 and exhaustive each pass on **3/3**. Only seed 110 changes its native gate outcome: the legal move at rank 22 shifts profile depth from three to four shots, clearing gate 6. Cap 24 keeps the passing ordinary board on seed 111, while exhaustive uses a different passing board at rank 33. Five of the six distinct fixtures passed all eight gates. The 110 ordinary fixture stopped before the lite solver.

A later F9 check on the calibrated 111 ordinary fixture recorded 20 wins and eight three-star wins in 20 lite random plays. [Random-play measurements](alpine_111_9105_random_play.md)

The later matched F9 test on 109 measured both calibrated variants. Moving one product delayed five early wins into shots 7–12 and changed one late win into a loss. [Paired seed-109 random-play evidence](alpine_109_9105_random_play.md)

## Exact solver routes and full-scene transfer

The normal solver searches a different route from the bounded profile. An individual route can reach the goal before the gate-6 profile window and still pass gates 7 and 8. The table reports the observed three-star route depth. Every full-scene attempt loaded that same calibrated fixture and replayed the archived lite aim coordinates with the full Alpine scene and its HUD disabled. The stock replay harness instantiates the scene anew for each prefix. A strict transfer reports a three-star win only when every listed aim fires and the final run wins.

| Seed / fixture and fixed aims | Normal solver simulations | Exact lite counts | Winning lite depth | Exact full-scene prefix counts | Fixed transfer |
|---|---:|---|---|---|---|
| [109 ordinary](../../tests/gameplay/alpine_relocation_budget/seed_109_level_9105_ordinary_lite.json) | 438 | 6, 9, 12 | 3/6, below window | 6, 9, 12 | Win |
| [109 relocated](../../tests/gameplay/alpine_relocation_budget/seed_109_level_9105_relocated_lite.json) | 851 | 3, 8, 11, 12 | 4/6, inside window | 4, 7, 9, 10 | Miss (10/12) |
| [110 relocated](../../tests/gameplay/alpine_relocation_budget/seed_110_level_9111_relocated_lite.json) | 846 | 3, 7, 8, 10 | 4/6, inside window | 2, 3, 4, 8 | Miss (8/9) |
| [111 ordinary](../../tests/gameplay/alpine_relocation_budget/seed_111_level_9105_ordinary_lite.json) | 596 | 3, 7, 9, 10 | 4/6, inside window | 4, 4, 6, 8 | Miss (8/10) |
| [111 relocated](../../tests/gameplay/alpine_relocation_budget/seed_111_level_9105_relocated_lite.json) | 621 | 3, 7, 9, 10 | 4/6, inside window | 2, 8, 10, 9 | Miss (9/10) |

Four exact lite winners reached the requirement inside the four-to-six window. The ordinary 109 winner reached it in three shots. One of the five distinct lite winners met the strict fixed transfer criterion. Those replays measure the archived aim sequences on the calibrated boards.

### Separate three-aim replay on relocated 111

The stock four-aim replay recorded 9 after all four shots fired. Instrumenting an independent run showed that the winning three-aim prefix triggered victory slow motion, and the fourth prefix started at `Engine.time_scale = 0.35` before the previous scene finished tearing down. Letting the previous scene finish teardown before starting the next prefix gave victory after three fired shots and left the fourth aim unfired. A standalone four-aim simulation reproduced that outcome. Resetting time scale immediately without waiting left the stock outcome unchanged. The strict transfer metric requires every recorded aim to fire.

A separate stock replay retained exactly the first three aims and finished with three stars and prefix counts of 2, 8 and 10. Two independent invocations reproduced the win. This is a full-scene route on the same calibrated fixture with no new aim search. [Exact three aims](../../tests/gameplay/alpine_relocation_budget/seed_111_level_9105_exhaustive_full_prefix.json)

## Fixture identity

The raw and calibrated columns are SHA-256 of the emitted JSON bytes. The frozen registration digest was `f48ac62f0e96a528edcabfb6e8c1e0fbd513e82c6514dac4799d15abadac0618`, its fixture index digest was `7876c4d857b2c4b9a5af99356540660d3ef5a45d098f782f9504aad1719dd044`, and its rule digest was `07dadbe10186e119d3eb7ebfe1001f35b614bd6cc8ed7885bc21225d317441f1`.

| Seed / fixture | Raw SHA-256 | Calibrated SHA-256 |
|---|---|---|
| 109 ordinary | `ca74962541531cdba665f371015dd37d950c20b444c8c00fd87b5266267dd706` | `4794323e93b7864e46380488112c2ab9d747d2249ed4d0effde98cc0d368233f` |
| 109 relocated | `74913b94233b4d3f9e3e13f6c50544ca6df52de46f0b8e384ac79c912525e8ab` | `d88665a93a32bdfc0b1ff0454f8314b124b012707469d88f191fd0be51e55e24` |
| 110 ordinary | `b11403b8db0106eeb189ea60584ce2e39560e3be1193ecf10ec0d3b52b166b06` | F6 rejection |
| 110 relocated | `0976eeea767d0844b409f4c3bc88d63618966ac63342331a5142a77ec50d8fb4` | `0976eeea767d0844b409f4c3bc88d63618966ac63342331a5142a77ec50d8fb4` |
| 111 ordinary | `427dc39805f99419deab4533d24eda72b3331ee0a0603729f1f94df79f3bacc6` | `7c248c79e33dd695b8e4cafcbd729373efa14db74a0cb348db68cdf06c378365` |
| 111 relocated | `ea1645ab5f728c5913a0aaff5d23dfe9151f28bc63fa2c6745882d9425f5c344` | `25cddb5e246e36926a21ccf4f75a6f06f78d9830e97d02c75f715dab105f15b1` |

## Reproduce the comparison

Use the generator and harness at `8eea08c31ab1e0dcdd4ff7e704678489fb43cc28` with Godot `4.6.stable.official.89cea1439` on Linux. The native harness uses a fixed 60 fps. Run the following from a checkout containing this report to retain its aim files. The separate worktree pins the measurement code. Each output tests one level in its own sandbox. The top-level fixtures are raw, and the subdirectory named for the level ID contains the calibrated fixture and stage logs.

```sh
set -eu
proofs="$PWD/tests/gameplay/alpine_relocation_budget"
study=$(mktemp -d)
git worktree add --detach "$study/source" 8eea08c31ab1e0dcdd4ff7e704678489fb43cc28
cd "$study/source"
lab=tools/gameplay/gen/alpine_lab.py
for seed in 109 110 111; do
  case "$seed" in 110) id=9111 ;; *) id=9105 ;; esac
  for arm in ordinary relocated; do
    set --
    if [ "$arm" = relocated ]; then set -- --relocate-target "$id"; fi
    python3 "$lab" --seed "$seed" --grammar spread "$@" --benchmark --level "$id" \
      --stage-timeout 3600 --sandbox "budget-$seed-$arm-$$" --out "$study/$seed-$arm"
    sha256sum "$study/$seed-$arm/level_$id.json"
  done
done
```

For each cap, compare its budget with the successful `.relocate_target.attempts` in the relocated arm's `generation.json`. On these three seeds all exhaustive searches found a legal move. A cap at or above its rank uses the relocated bytes and spends the rank. A smaller cap uses the ordinary bytes and spends the cap. The cap outcomes share the native benchmark on the matching fixture. The pinned CLI exposes ordinary and exhaustive modes, so the two cap results come from accounting over the same candidate sequence.

To repeat the transfers, use the exact aim files from this checkout and the pinned sandbox. The filenames encode the seed, selected ID and fixture type.

```sh
sandbox="budget-full-$$"
tools/sandbox.sh "$sandbox" import
box="/tmp/ssbox/$sandbox"
for proof in "$proofs"/seed_*_lite.json; do
  name=${proof##*/}
  line=${name#seed_}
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

To repeat the separate three-aim replay on relocated 111, load the same calibrated board in the full-scene sandbox and pass the truncated aim file.

```sh
cp "$study/111-relocated/9105/level_9105.json" "$box/tests/gameplay/levels/"
SOLVE_REAL=1 godot --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/gen/replay_progress.gd -- 9105 \
  "$proofs/seed_111_level_9105_exhaustive_full_prefix.json"
```
