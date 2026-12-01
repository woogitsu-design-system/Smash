# Random play on the five accepted Alpine seed-104 boards

All five layouts that passed the seed-104 Alpine F1–F8 benchmark failed the optional F9 screen. Random play won between **15 and 19 of 20** on each board. Two boards met the three-star limit, and all five exceeded the total-win limit.

## Which boards were measured

Both generator grammars accepted the same five IDs out of 20. The accepted layouts and verified lite aims matched across grammars, so each distinct board contributes one sample. F9 reused the earlier measurements for 9100 and 9102 and completed the same historical acceptance cohort with fresh runs on 9104, 9113 and 9116. All five calibrated fixture hashes match the published full-scene benchmark. [Original chapter benchmark](generator_seed104.md) · [Calibrated fixture hashes and full-scene routes](generator_seed104_full.md) · [Earlier F9 pilot](https://github.com/woogitsugames/Snack-smash/pull/131)

## Results

The optional F9 screen used the stock lite scene, the base cannon and its authored ammunition. Each board started a fresh world for each of seeds 1 through 20, in order. For each shot, the policy draws a live eligible body in authored order and one of five aim offsets. A board passes with at most nine wins and at most one three-star win. Both counts use the same 20 plays as their denominator. [Optional screen instructions](../../tools/gameplay/gen/README.md#screen-for-easy-wins-under-random-play)

| Lab ID | Goal | Exact lite 3★ replay | Wins | 3★ wins | F9 limit exceeded |
|---:|---|---|---:|---:|---|
| 9100 | Remove 4 products | 2, 4 | 15/20 | 2/20 | Both limits |
| 9102 | Remove 3 ice pieces | 1, 3 | 19/20 | 6/20 | Both limits |
| 9104 | Remove 7 products | 2, 6, 8 | 19/20 | 3/20 | Both limits |
| 9113 | Remove 16 of 17 products | 7, 11, 14, 16 | 16/20 | 1/20 | Win limit |
| 9116 | Remove 12 products | 6, 11, 11, 12 | 19/20 | 1/20 | Win limit |

The solved route gives cumulative target removals after each shot. Boards 9113 and 9116 each produced just one random three-star win, yet random play still completed their quotas in 16 and 19 attempts respectively. The three-star limit captures the fast finishes, while the total-win limit captures how readily this policy can finish with the remaining ammunition.

The earlier full-scene benchmark verified a three-star route on all five layouts. It found four of these routes in a fresh search and used the transferred lite aims on 9104. Those measurements test specific aimed routes. F9 reports what happened under the fixed live-roster policy in lite simulation. [Full-scene route evidence](generator_seed104_full.md)

## Verify the evidence

All runs used Godot `4.6.stable.official.89cea1439` at fixed 60 FPS. The two early pilots used PR #131's checkout, whose tree matches the measured `main` commit `a8caad4d5ba0b95f87209fa457a046448e44692e`. The three fresh measurements used that exact commit and one private tmpfs project per board. Their launcher changed the project location and import path to fit the machine's disk budget. The stock benchmark and random-play stages ran directly from the pinned source. Matching resumes for the three new cases reused their completed results, leaving one native F9 attempt per case.

The archive contains exact calibrated fixtures, stock records, stability logs, profiles, solve proofs, replay logs, F9 sidecars and raw F9 logs. From the repository root, offline verification uses the pinned catalog and scripts from Git. It checks all 100 ordered plays and independently reconstructs 833 seeded aim selections using the recorded eligible rosters. [Evidence archive](alpine_seed104_random_play/receipts.tar.gz) · [Offline verifier](alpine_seed104_random_play/verify.py)

The archive SHA-256 is `497959217955e263e3747d89a445370a4ba7c2b21aad3cb8cd5fb8a7b2268e2c`.

```sh
python3 -B docs/verification/alpine_seed104_random_play/verify.py \
  docs/verification/alpine_seed104_random_play/receipts.tar.gz
```
