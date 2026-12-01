# Stock benchmark for four Alpine boards from seeds 123 and 124

One of the four boards in the fixed shortlist passed F1–F8. Its exact lite replay earned three stars in four shots. It then won 16 of 20 optional random plays, exceeding the F9 total-win limit. None of the four selected boards passed through F9.

## Fixed selection and layout differences

The plan froze the first two generator seeds after the last documented fresh seed 122. On each, it selected 9105 and 9106, in that order. Both slots target five shots and have 12 base rounds and six- and nine-shot limits for three and two stars. The two IDs test percentage removal and ice, respectively. All four use `spread`, with no targeted ground or relocation amendment. The other 36 generated slots were outside the native sample, and no selected slot was replaced.

| Seed / ID | Base archetype | Objects / effective targets | Targets on deck | Minimum target visibility | Stock spread change |
| --- | --- | ---: | ---: | ---: | --- |
| 123 / 9105 | Masts | 22 / 10 | 4 | 0.765 | No proposal |
| 123 / 9106 | Gate | 34 / 6 | 4 | 0.306 | No accepted amendment in 32 tries |
| 124 / 9105 | Masts | 24 / 12 | 6 | 0.408 | 9 → 12 effective targets in 16 tries |
| 124 / 9106 | Deck | 30 / 10 | 3 | 0.465 | 5 → 10 effective targets in one try |

The 123 gate has one multiply supported piece and a 25-piece connected support group. Rebuilt authored support divides the 124 percentage layout into nine components, each with at most five pieces. The percentage layout on 123 has only front or mid-depth targets (Z from 0.04 m to 0.55 m), whereas targets span −0.67 m to 0.55 m on 124. These are geometry and effective target membership differences recorded before native execution. The measured gates do not attribute results to any single feature.

## Stock F4–F8 readout

| Seed / ID | F4, 210 / 1,200 ticks | Bounded lite profile | Computed quota | First profile crossing | Stock result |
| --- | ---: | --- | ---: | ---: | --- |
| 123 / 9105 | 1.76 / 1.76 mm | `[6,8,9,10]` | 9 | 3 (descriptive) | F5 reject, 6 > 5.85 |
| 123 / 9106 | 5.90 / 5.90 mm | `[1,6]` | 5 | 2 | F6 reject |
| 124 / 9105 | 2.23 / 2.23 mm | `[4,7,10,11,12]` | 11 | 4 | F1–F8 pass |
| 124 / 9106 | 1.08 / 1.08 mm | `[5,7,9,10]` | 9 | 3 | F6 reject |

The stock calibration caps the profile count at one below effective supply and uses the final available count when the profile ends before shot five. F5 allows up to 65% of the computed quota on shot one. F6 allows the first qualifying profile count on shots 4–6. On 123/9105 the descriptive crossing at shot three supplies no F6 verdict because the stock benchmark stopped at F5. The passing case, 124/9105, emitted calibrated fixture SHA-256 `76ab1b042a696d16494cce4d4a12ad58baffe544e2990cdd2070344671528f47`. Exact lite replay fired the four-aim proof and recorded `[3,7,10,12]` for the quota of 11. The proof SHA-256 is `9d188e7d03e8fa40a23615caada85133a7b286919ceb5baf202dd54099b6550c`.

## Optional F9

Only 124/9105 was eligible. The screen used the same calibrated quota of 11 from 12 targets and finished all 20 lite plays for seeds 1–20. One play won by shot six and earned three stars. Fifteen first won on shots 7–12 and four ran out of ammunition. The **16/20 wins** exceeded the limit of nine. The **1/20 three-star wins** met its limit. The primary failure left seeds 21–40 unscheduled. The F9 denominator is one eligible board, with 20 plays for that board. [Optional screen instructions](../../tools/gameplay/gen/README.md#screen-for-easy-wins-under-random-play)

The first attempt could not create Godot user data on a full `/tmp` and stopped before `F9_START`. It contributed no plays. The matching resume pointed `TMPDIR` to available tmpfs space and completed the same planned sample with unchanged stock and calibrated inputs. The recovered native process exited zero. Offline readback matched all 197 aim selections using the logged rosters. The completed log SHA-256 is `b392e2194aa3e4800ddfbe7896c43ba34786d765e9b205bf99cb001e6589462d`.

## Fixed-route check with nine rounds on 124/9105

A separate check compared the calibrated 12-round fixture (A) with a nine-round variant (B). The only fixture edit was `base_shots: 12 → 9`. Both arms retained quota 11, star limits 6/9 and the same four archived aims, in the same order. Both passed the strict 210- and 1,200-tick stability checks at 2.23 mm maximum endpoint displacement.

| Fixture | Exact lite prefixes | Same four aims in full scene, HUD off |
| --- | --- | --- |
| A · 12 rounds | `[3,7,10,12]`, 3★ | `[4,5,6,7]`, below quota |
| B · 9 rounds | `[3,7,10,12]`, 3★ | `[4,5,6,7]`, below quota |

All four aims fired in each replay. Both schedules missed the goal in the full scene on this one fixed route. The fixed-route gate therefore stopped before any search or nine-round F9 sample. The first launcher attempt omitted the strict stability environment and stopped without qualifying data. The corrected wrapper passed the frozen environment to the stock runner. The archive retains that first attempt under `v1-pre-strict/`. [Nine-round comparison archive](alpine_123_124_fixed_shortlist/nine-shot-receipts.tar.gz)

## Exploratory full-scene route and random play with nine rounds

A separate exploratory run searched the exact nine-round fixture (B) once in the full scene with the HUD disabled, beam width one and one aim point per body. The stock solver found a four-shot proof in 54 simulations. An independently launched stock replay fired all four exact aims, counted `[4,8,9,11]` and earned three stars. This route was found separately from the four lite aims whose fixed full-scene transfer missed above. The search did not test the 12-round fixture.

The verified full route, the earlier qualified four-shot lite route and the two strict stability passes made the exact B fixture eligible for a separately planned random-play diagnostic. It invoked the stock native driver directly in lite mode, with both samples using quota 11, nine rounds and star limits 6/9. The holdout ran after the primary passed. The archive separates the full search, replay and proof under `full-search/` from the random-play logs and readback under `random-play/`. [Exploratory search and F9 archive](alpine_123_124_fixed_shortlist/nine-shot-exploratory.tar.gz)

| Sample | Wins | 3★ wins | F9 threshold result |
| --- | ---: | ---: | --- |
| Seeds 1–20 | 9/20 | 1/20 | Pass |
| Seeds 21–40 | 8/20 | 1/20 | Pass |

All 171 observed primary shots matched the archived 12-round run truncated at nine shots, including eligible rosters, selections, exact aim words and cumulative counts. The same nine seeds won at the same depths. Reaching shot nine below quota ended in defeat under the shorter schedule. The independent holdout readback matched all 173 seeded aim selections using the logged rosters. Both samples describe this fixture and the lite aiming policy. The direct driver supplies no generator F8 acceptance for B, and these results do not establish device behavior or campaign readiness.

## Evidence and repeat

The premeasurement plan SHA-256 is `211e88e2b23c2374e2bc4a32840cfacf2d8e7e2ec0ac4ef5681b49c5f4eba15f`; the static receipt SHA-256 is `56729bd69477f08eeb657b2ecc6cb850ceeace1f93dd4294b2b1089da8fa2ac4`. The plan named `af669acb8e76e978913f8dbee1639d8034bb56c0`; the stock native source was `85c2ba85f87da098f4fa4f459ecc8130a3be0f3f` with the same tree `b52f39619b481781e50b2eceb436869e3d8df44d`. The stock native stages used pinned Godot `4.6.stable.official.89cea1439`, binary SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`.

The private tmpfs wrapper checked source bytes and executable modes against Git. It redirected the import cache and import transport path while calling the stock generator and benchmark modules. The stock import helper SHA-256 was `28106863119ffef39923cc8f1bc7c92a538a5e32beae33438b9d0dfce13c99f9` and its redirected transport SHA-256 was `959cefe0a6e4937b04fe7d2d52162a132b40ea626c23a449603e4e0b64d84984`. The wrapper SHA-256 was `470b523939110c80acb0afa1e5194035e6255b471e9668c345818cf8a77880e1`.

The archive contains the selection plan, stock and calibrated evidence, the transport wrapper, and the incomplete startup and completed F9 receipts. The latter are under `seed-124/9105/f9-startup` and `seed-124/9105/f9-complete`. Run the check below from the repository root with `TMPDIR` set to a writable directory with free space if needed. [Evidence archive](alpine_123_124_fixed_shortlist/receipts.tar.gz)

```bash
set -euo pipefail
dir=docs/verification/alpine_123_124_fixed_shortlist
check_bundle() (
  printf '%s  %s\n' "$1" "$2" | sha256sum -c -
  archive=$(mktemp -d)
  tar -xzf "$2" -C "$archive"
  cd "$archive"
  if test -d full-search; then
    (cd full-search && sha256sum -c SHA256SUMS)
    (cd random-play && sha256sum -c SHA256SUMS)
  else
    sha256sum -c SHA256SUMS
    if test -d v1-pre-strict; then
      sha256sum -c freeze.sha256
      (cd v1-pre-strict && sha256sum -c SHA256SUMS && sha256sum -c freeze.sha256)
    fi
  fi
)
check_bundle 596dcffead9785f95a4a821a83d7f4bfefbf4489854e0840ce47a06236824152 "$dir/receipts.tar.gz"
check_bundle b6a96284a77a6495de500c899730e1e2627eacaa5f8df39bc91e0c8f64cfdc45 "$dir/nine-shot-receipts.tar.gz"
check_bundle a5e7a3858b2fe61b9e9418f4576b0f99b029245033d0ca60613f407aec854537 "$dir/nine-shot-exploratory.tar.gz"
```

To repeat the stock cases with the normal sandbox location, use the pinned checkout and Godot. Use a distinct private sandbox and fresh output per seed. Run `python3 -B tools/gameplay/gen/alpine_lab.py --seed "$seed" --grammar spread --benchmark --level 9105 --sandbox "$sandbox" --out "$out"`, then repeat with `--level 9106 --resume` in the same output. Verify the raw fixture and generation hashes against the static receipt before using native results. Verify calibrated output and exact replay separately when the solve stage is reached. The shortlist covers four selected lab boards in lite. The full-scene follow-ups cover one fixed sequence on each ammo schedule and one bounded search on B. Overall chapter yield was outside the measured selection.
