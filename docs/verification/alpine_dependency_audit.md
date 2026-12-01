# Alpine support dependency and opening removals

A static support dependency score could not be distinguished from mean target visibility in six matched ordinary–relocated pairs. Every dependency comparison tied because the score or opening count stayed the same. Mean visibility agreed with the direction of the opening change in two pairs, disagreed in one and tied in three. The frozen criterion for a prospective comparison was unmet. [Results](alpine_dependency_audit/results.json)

## Archive and comparison

The inventory contains 83 archived benchmark receipts. Of these, 66 reached the F6 depth gate and represent 54 distinct fixtures across 24 seeds after deduplication by seed, level and exact raw fixture. Of the 17 earlier exits, two were at the F4 stability gate and 15 at the F5 opening gate. The audit reused historical stock lite profiles and made no new physics measurements. [Goal-limit audit](generator_goal_limits.md) · [Held-out F6 pilot](alpine_heldout_f6_shadow.md) · [Frozen inventory and inputs](alpine_dependency_audit/freeze.json)

The design requires both F4 endpoints and a complete stock lite profile for each member of an opening comparison. The input inventory adds a restriction: both fixtures had to reach F6. Ordinary 107/9103 and 113/9106 have measured opening profiles but exited at F5, so their relocation pairs are outside this comparison. The exclusion limits what this screen can say about crossing the opening gate. [Design](alpine_dependency_audit/matched-evaluation.md) · [Seeds 106–108](alpine_relocation_heldout.md) · [Seeds 112–117](alpine_relocation_cap24.md)

A separate first-shot sweep measured both 113/9106 layouts across their finite generated aim lists. The ordinary and relocated maxima were five and three removals, preserving the historical separation at the F5 limit of three. [Fresh opening sweep](alpine_113_9106_opening_sweep.md)

The score uses the support graph rebuilt from each authored recipe. For each unprotected ground body, it assumes that body disappears and follows descendants that lose every authored support. Protected intermediate bodies can propagate support loss. The score is the largest count of affected goal targets across those hypothetical removals, divided by counting supply `N`. The removed root itself is excluded from that count. The outcome is `R(1)/N`, where `R(1)` is the stock lite profile's count after one shot. The other predictor is the mean of the stock per-target visibility fractions. [Design](alpine_dependency_audit/matched-evaluation.md) · [Screen code](alpine_dependency_audit/screen.py)

Pairs share a seed, level and target depth, with the mutated fixture linked to the exact ordinary baseline and a distinct geometry. Primary pairs have equal object counts, counting supply and numbers of targets at or above 0.30 visibility. Mean visibility may differ by at most 0.05 and the highest authored top by at most 0.10 m. These constraints were applied before joining the static scores to the archived outcomes. Six of seven relocation pairs qualified. The 109/9105 pair exceeded the height bound. [Frozen pairs](alpine_dependency_audit/matches.json) · [Seed 105](alpine_relocation_105.md) · [Seeds 109–111](alpine_relocation_budget.md)

## Matched relocation results

Each arrow runs from ordinary to relocated. Higher values of either predictor were expected to accompany a higher opening share. A comparison ties if either the predictor or the outcome stays the same.

| Seed / level | Counting supply | Maximum dependent targets | First-shot removals |
| --- | ---: | ---: | ---: |
| 105 / 9103 | 11 | 1 → 1 | 5 → 4 |
| 106 / 9105 | 13 | 1 → 1 | 5 → 4 |
| 110 / 9111 | 10 | 3 → 2 | 4 → 4 |
| 111 / 9105 | 11 | 1 → 1 | 3 → 3 |
| 115 / 9103 | 8 | 1 → 1 | 3 → 3 |
| 116 / 9105 | 12 | 3 → 3 | 6 → 7 |

110/9111 was the only primary pair where the dependency score changed. Both fixtures counted four on shot one. Minimum target visibility was `0.38562435327198286` in both fixtures, while mean target visibility fell from `0.9107591144015021` to `0.8973869388862659`. The profiles were `[4,7,9,10]` and `[4,7,8,10]` at target depth five and required count nine. At depth three the ordinary profile reached nine and the relocated profile reached eight. The relocated profile reached nine on shot four and passed F6, while the ordinary profile crossed early and failed F6. That depth comparison is descriptive and falls outside the opening criterion. [Matched results](alpine_dependency_audit/results.json) · [Stock receipts](alpine_relocation_budget.md)

## Ground additions and limits

In eight matched ground-addition pairs the counting supply rose by one, and the maximum dependent-target count stayed the same in all eight. Both normalized shares, dependency and opening removals, fell in all eight. The raw opening count held in six and fell in two. An increased denominator lowers the share even when its numerator stays fixed, so these pairs provide a separate description of supply changes. [Results](alpine_dependency_audit/results.json) · [Ground-target comparisons](generator_ground_target.md) · [Prospective ground-target study](generator_ground_target_prospective.md) · [Seeds 118–119](generator_ground_target_118_119.md)

The hypothetical deletion keeps the authored support graph fixed. Projectile access, impact, shifting support and the timing of removals fall outside it. The six-pair result covers this archive and gives no basis to change the stock gate rules. [Design](alpine_dependency_audit/matched-evaluation.md)

## Reproduction

The screen froze source revision `67170111d354c90a3dbeb881b713372169a5e18c`. The archive pins the protocol, inputs, match set and result by SHA-256. From the repository root, the Python checker verifies the package and reconstructs the exact matches and result in a temporary directory from the bundled bytes. [Checksums](alpine_dependency_audit/SHA256SUMS) · [Freeze](alpine_dependency_audit/freeze.json)

```sh
(cd docs/verification/alpine_dependency_audit && sha256sum -c SHA256SUMS)
python3 -B docs/verification/alpine_dependency_audit/check.py
```
