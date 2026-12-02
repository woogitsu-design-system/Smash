# Goal limits in archived Alpine removal profiles

The benchmark computed its one-spare ceiling for all 35 distinct fixtures rejected at filter 5 or 6. Raising that threshold alone could preserve one spare on **0 of 35** fixtures. This analysis uses earlier measurements on selected boards and seeds.

## Archive coverage

The audit inspected 75 archive rows across six cohorts. Of those, 45 were terminal F5 or F6 rejection receipts. The audit matched each rejection to its native removal profile and raw fixture, recalculated its filter result, and deduplicated by generator seed, level ID and the raw fixture’s SHA-256. The 35 distinct fixtures comprised **11 F5** and **24 F6** rejections. Repeated rows for the same fixture agreed on the profile, counting supply, target and filter.

| Cohort | Archive rows | F5/F6 receipts |
|---|---:|---:|
| [Seed 104 whole-chapter v0 and spread](generator_seed104.md) | 40 | 28 |
| [Relocation cap 24, seeds 112–117](alpine_relocation_cap24.md) | 9 | 4 |
| [Relocation budgets, seeds 109–111](alpine_relocation_budget.md) | 6 | 1 |
| [Held-out relocation, seeds 106–108](alpine_relocation_heldout.md) | 6 | 3 |
| [Prospective ground targets, seeds 101–103](generator_ground_target_prospective.md) | 6 | 3 |
| [Earlier ground targets, seeds 17, 42, 99 and 2026](generator_ground_target.md) | 8 | 6 |

## Benchmark rules

Let `N` be the original number of products that count, `T` the target shot, and `R(s)` the best removal count recorded for the solver candidates at depth `s`. Entries can come from different routes, so their counts can decrease between depths. The benchmark requests `T + 1` profile entries. With a nonempty profile of length `L`, it sets the goal to the smaller of `N − 1` and `R(min(T, L))`. An empty profile yields a zero goal. F5 rejects a goal below one and any first shot above 65% of the goal. F6 rejects a first goal crossing outside `T − 1` through `T + 1`, inclusive. The quota is at most `R(min(T, L))`, so a positive quota has a recorded crossing by `min(T, L)`. With this calibration, the first crossing can pass F6 at `T − 1` or `T`. The wider window also applies when reporting an independently replayed route.

Every distinct profile was short of `T + 1` entries and had reached all `N` counting products by its last entry, at or before `T`. This saturation resolves the removal-count question despite the shorter profile. For every fixture the benchmark computed `N − 1` as the calibration threshold before applying F5 and F6. The rejected fixture retains its original goal. A short profile that leaves a possible crossing unseen would be incomplete for that comparison.

## Arithmetic bound if counting supply increases

The calculation holds the original cumulative removals and original counting supply fixed. Added counting items can first leave on `T − 1` or later. It allows just enough of them to leave by `T` to reach the new goal, and retains stock calibration against the target-shot count and the one-spare ceiling. These are assumptions for a lower bound.

In this archive the smallest candidate goal `q` must be at least `N`, strictly exceed the fixed removals through `T − 2`, and satisfy `R(1) ≤ 0.65 × q`. The minimum arithmetic addition is then `q − N + 1`. Of those new items, at least `q − N` must count as removed by the target shot in the constructed profile.

| Minimum extra counting items | Originally F5 | Originally F6 | Distinct fixtures |
|---:|---:|---:|---:|
| 1 | 1 | 11 | 12 |
| 2 | 8 | 13 | 21 |
| 3 | 1 | 0 | 1 |
| 4 | 1 | 0 | 1 |

Only the 12 one-item cases have an arithmetic solution when all added items remain through the target shot. The calculation covers the two thresholds for the recorded profiles and the constructed removal counts. Layout feasibility, behavior in native physics and solver acceptance depend on the added pieces’ actual positions and trajectories.

A separate comparison used this archive and later studies to assess a static support-dependency score on fixtures that reached F6. [Matched support comparison](alpine_dependency_audit.md)

A two-depth probe on one archived fixture used this cohort to select a case for testing joint F5/F6 rejection. [Two-depth profile on 104/9101](alpine_9101_early_profile.md)

## Recheck the extracted records

The audit pins the benchmark source at revision `528681d0d79f9ac3f12062bc6504d870b55554db`, file SHA-256 `e715f9765bc00785a69561745c8008bd27e2b9ce9a077d52d6381f900b9eea96`. The extracted archive records the original scan digest, the fixture and profile-log digests, and the fields needed to recalculate the result. The raw benchmark logs remain in their original study archives. [Benchmark source](https://github.com/woogitsugames/Snack-smash/blob/528681d0d79f9ac3f12062bc6504d870b55554db/tools/gameplay/gen/benchmark.py) · [Extracted records](generator_goal_limits/profiles.json)

Run from the repository root.

```sh
(cd docs/verification/generator_goal_limits && sha256sum -c SHA256SUMS)
python3 docs/verification/generator_goal_limits/check.py
```
