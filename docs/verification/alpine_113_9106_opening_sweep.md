# Finite opening sweep on Alpine 113/9106

The fresh lite sweep retained the historical F5 threshold separation. Across 102 generated aims per fixture, the ordinary maximum was five removals and the exhaustive relocation maximum was three. At the historical requirement of six, the opening limit is three. [Ordinary probe](alpine_113_9106_opening_sweep/run/ordinary/probe.log) · [Exhaustive probe](alpine_113_9106_opening_sweep/run/exhaustive/probe.log) · [Terminal receipt](alpine_113_9106_opening_sweep/run/terminal.json)

## Historical stock context

The two archived layouts each contain 34 bodies and seven counted ice targets. Only ice cube `p32` changes authored position, from `[0.2,2.98,−0.45]` m to `[−0.9,1.0,0.1]` m. Both passed the archived 3.5 s and 20 s stability checks at 4.18 mm maximum endpoint displacement, with zero removals or damage. Both stock profiles give a requirement of six by `min(7−1, R(5))`. The 65% opening bound is 3.9, so F5 allows at most three counted removals. The ordinary stock profile failed F5. The relocated profile passed it and failed F6 because its first qualifying count came at shot three, before the four-to-six-shot depth window. [Stock benchmark](alpine_relocation_cap24.md) · [Frozen fixture and log hashes](alpine_113_9106_opening_sweep/plan.json)

## Fresh one-shot sweep

The frozen plan ran the ordinary fixture first and admitted the relocated fixture once the ordinary maximum exceeded three. The stock probe built its candidate list from a fresh no-shot lite snapshot. Its output leaves READY and the root removal count unverified. It used the stock center and two horizontal offset aims with eligibility filtering and deduplication. Candidates ran in fresh isolated lite worlds, sharing one process in batches of up to 40. At batch end, it checked that each aim fired one shot and reached READY or a terminal state, then read the counts. Earlier-finishing worlds could keep ticking until then. The probe used the historical six-shot profile budget and a goal override that resolves to all seven counted ice targets. The comparison applies the historical F5 threshold of three to the resulting counts. [Frozen method](alpine_113_9106_opening_sweep/method.md)

| Fixture | Historical stock profile | Stock terminal gate | Fresh aims | Fresh maximum | Aims at maximum |
| --- | --- | --- | ---: | ---: | ---: |
| [Ordinary](alpine_113_9106_opening_sweep/inputs/ordinary/level_9106.json) | `[4,5,6,6,7]` | F5 | 102 | 5 | 1 |
| [Exhaustive relocation](alpine_113_9106_opening_sweep/inputs/exhaustive/level_9106.json) | `[3,5,6,6,7]` | F6 | 102 | 3 | 12 |

The ordinary sweep exceeded its historical opening by one, and the relocated maximum matched its historical opening. Each probe records the exact first maximizing aim in stock list order. Both native processes exited zero and reported a Jolt job-limit warning. The fixture hashes matched before and after each arm, and both arms restored the private project and removed their isolated user data. The result covers the two finite generated lists on this matched pair. Continuous aim coverage, timing, depth and later generator gates remain outside the sweep. [Terminal receipt](alpine_113_9106_opening_sweep/run/terminal.json)

A later ordinary-only sweep read each candidate's removal count at scheduler completion and at batch return. All 102 counts matched between the two reads. The unique maximum at both reads was five at the same exact aim as the earlier ordinary sweep. [Paired readout](alpine_113_9106_opening_dwell.md)

## Reproduction

The measured revision was `f2dcdbbe78d27f37d02a8764a4d258c64473bc83` with headless Linux/Jolt and Godot 4.6 stable (`89cea1439`) at fixed 60 FPS. The archive documents offline verification and fresh private-sandbox reproduction under the same gate. [Reproduction and checks](alpine_113_9106_opening_sweep/README.md)

```sh
python3 -B docs/verification/alpine_113_9106_opening_sweep/verify.py --repo "$PWD"
```
