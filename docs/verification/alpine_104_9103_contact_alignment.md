# Alpine 104/9103 support-preserving offset

Moving one counting can by 10 mm in either X direction preserved the archived early crossing on Alpine 104/9103. All three fixtures counted `[3,5,7,8]` in the bounded lite profile. Each reached the calibrated requirement of seven on shot three, one shot before the earliest allowed depth. [Run ledger](alpine_104_9103_contact_alignment/ledger.json)

## Fixed comparison

On the archived seed 104 spread fixture, the two treatments move only the authored X of counting `apple_can` `p32` over `milk_carton` `p28`. The three X coordinates are −0.600 m (neutral), −0.610 m and −0.590 m. The 10 mm offset is the difference between the support's nominal X half-width and the can's radius. Y, Z, orientation and all other decoded fixture fields are identical. Static checks retained the entire authored support graph and all eight counting targets. Both signs passed the canonical layout, visibility and novelty checks. Minimum target visibility was `0.9660761343705601` in all three fixtures, a difference of zero against the 0.05 limit. [Static plan](alpine_104_9103_contact_alignment/plan.json) · [Static checks](alpine_104_9103_contact_alignment/static-result.json) · [Earlier tabletop search](alpine_104_9103_support_feasibility/README.md)

The frozen order was neutral, minus, plus. Each arm ran the stock strict no-shot stability check at 210 and 1,200 ticks in separate processes. The plan required both checks to pass before running a stock lite removal profile capped at six shots. Neutral also had to reproduce its archived F4 metrics and profile before either offset ran. The fixture held 36 bodies, eight counting targets, a raw requirement of seven and 12 ordinary shots. The run used headless Linux Godot 4.6 stable (`89cea1439`) with Jolt and `--fixed-fps 60`. The native run used `90aeeb07aaea9530e1874bfa894377e49e2575ac`. Its relevant Godot runtime files matched the experiment baseline `8b105eda65fe14caa600a20d8ee83aead87ed385` and the historical neutral revision `8a8b01238875830193f5bad7de220387d917d25c`. [Native plan](alpine_104_9103_contact_alignment/native-plan.json) · [Seed 104 benchmark](generator_seed104.md)

## Native results

The fixed comparison uses `R(3)−7`, where `R(3)` is the profile's count at depth three. A treatment met the prespecified crossing criterion if it counted at most six at depth three, retained a stock calibrated requirement of seven, passed F5 and first reached seven at depth four to six. For nonempty profiles the stock calibration uses `q = min(N−1, R(min(T, profile length)))` for counting supply `N=8` and target depth `T=5`. F5 rejects an opening count above `0.65q`. After F5, F6 rejects a first crossing outside depths four to six. The stock gate labels below are recomputed from the stock profile and benchmark formulas. [Frozen proposal](alpine_104_9103_contact_alignment/proposal.md) · [Native plan](alpine_104_9103_contact_alignment/native-plan.json)

| Arm | F4 at 210 / 1,200 ticks | Lite removal profile | Profile simulations | Stock q | R(3)−7 | First q crossing | F5 / F6 |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| Neutral | Pass 2.15 / 2.15 mm | `[3,5,7,8]` | 437 | 7 | 0 | 3 | Pass / reject |
| −10 mm | Pass 2.15 / 2.15 mm | `[3,5,7,8]` | 500 | 7 | 0 | 3 | Pass / reject |
| +10 mm | Pass 2.15 / 2.15 mm | `[3,5,7,8]` | 441 | 7 | 0 | 3 | Pass / reject |

Neutral reproduced the archived stability metrics and removal counts. All six F4 endpoints ended READY with zero removals or damage. The maximum endpoint displacement printed as 2.15 mm throughout. Maximum printed tilt was 0.07° for neutral and minus and 0.08° for plus at both endpoints. The ordered treatment comparison was `(0, 0)`, equal to the neutral margin of zero for both signs. The opening count of three passed F5 in all arms. Both offsets missed the prespecified crossing criterion. [Run ledger](alpine_104_9103_contact_alignment/ledger.json)

All nine native stages exited zero. All three profiles logged a Jolt job-limit warning. The two offset profiles also logged ObjectDB and resource diagnostics at shutdown. The run recorded clean fixture and private user-data teardown after each arm. [Neutral profile log](alpine_104_9103_contact_alignment/neutral/profile.log) · [Minus profile log](alpine_104_9103_contact_alignment/minus/profile.log) · [Plus profile log](alpine_104_9103_contact_alignment/plus/profile.log)

The stability check samples displacement from authored positions at the endpoint, so it uses the changed authored reference for `p32`. It leaves motion between samples unresolved. The bounded profiler searched separately on each fixture and printed different rounded aim sequences. The matching counts describe one fixture and a fixed local perturbation. Minimum winning depth, contact dynamics, solver results, full-scene play and device behavior fall outside this comparison.

## Reproduction

Run the archive checker from the repository root to verify the fixture and log bytes, recompute the stock gates and check the measured and historical source trees. The archive's native instructions create a detached checkout and a private Godot sandbox. They pin the engine binary, run the three arms serially with fresh per-process user data and compare the endpoint records and profile counts with the archive. [Native reproduction](alpine_104_9103_contact_alignment/README.md#reproduce-the-native-endpoints) · [Archive checksums](alpine_104_9103_contact_alignment/SHA256SUMS)

```sh
archive=docs/verification/alpine_104_9103_contact_alignment
(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/check.py" --repo "$PWD"
```
