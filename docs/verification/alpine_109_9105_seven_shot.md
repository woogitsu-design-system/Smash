# Seven-shot schedule on relocated Alpine 109/9105

A seven-shot schedule preserved both four-shot three-star routes. It passed F9 on the original seed block with **4 wins and 1 three-star win** in 20. The held-out block produced **6 wins and 4 three-star wins** in 20, exceeding the three-star limit. That second block determines the final laboratory verdict for this schedule. [Earlier matched study](alpine_109_9105_random_play.md)

## Fixed fixture and playability gates

The variant starts from the relocated 109/9105 fixture. Its only two changes are base ammunition from 12 to 7 and the two-star limit from 9 to 7. The goal is 12 out of 13 counted products, and the three-star limit is six shots. The exact variant SHA-256 is `3831d3370f04c3394e272a1db7cad2c8f7540390dd70dc60016df85c12b577b9`.

Both strict stability windows measured 1.20 mm of maximum displacement with zero initial removals or damage. The archived lite and full routes each fired all four exact aims and reached the quota on the fourth shot. The full scene used the stock replay setting with the HUD disabled. The two verified wins leave three rounds in the seven-shot schedule. [Earlier exact lite proof](../../tests/gameplay/alpine_relocation_budget/seed_109_level_9105_relocated_lite.json) · [Earlier exact full proof](../../tests/gameplay/alpine_full_solver_matrix/seed_109_level_9105_relocated/beam1_offset1_full.json)

| Mode | Targets removed after each shot | Result |
|---|---|---|
| Lite | 3, 8, 11, 12 | 3★ in four shots |
| Full scene | 5, 7, 9, 12 | 3★ in four shots |

## Random play in two seed blocks

The archived 12-shot run on seeds 1–20 had 19 wins and one three-star win. Truncating those traces after seven shots predicted four wins and one three-star win for the same seeds. The fresh seven-shot run reproduced the prediction for each seed. All 139 common aim coordinates matched at binary32 precision, and the cumulative removal series matched through each terminal shot. This is a matched readback on the seeds used to choose the schedule.

The second block used seeds 21–40 with the same seven-shot fixture and live-roster aiming policy. It was conditional on the stability, replay and first-block checks. The F9 policy allows at most nine wins overall and one three-star win in each 20-play block. [F9 policy](../../tools/gameplay/gen/README.md#screen-for-easy-wins-under-random-play)

| Seven-shot sample | Wins | 3★ wins | F9 result |
|---|---:|---:|---|
| Seeds 1–20 | 4/20 | 1/20 | Pass |
| Held-out seeds 21–40 | 6/20 | 4/20 | Three-star limit exceeded |

The tested schedule reduced total wins on the matched seed block and left the verified aimed routes within the shot budget. The separate seed block confirms the total-win limit for that sample and gives a different result on the three-star limit. The rates describe the fixed live-roster policy in lite simulation on this one fixture.

## Verify the evidence

All native measurements used Godot `4.6.stable.official.89cea1439`, fixed 60 FPS and private lab projects imported from `e2707050c325930674d1c407c45904b75e37b493`. The initial block used the stock F9 driver. The held-out driver changes the seed range and its labels. The archive retains that driver, both raw logs, captured native exits, the exact fixture and proofs, and the stability and replay logs. The offline verifier checks all 40 terminal plays and 271 seeded aim selections. [Raw evidence archive](alpine_109_9105_seven_shot/receipts.tar.gz) · [Offline verifier](alpine_109_9105_seven_shot/verify.py)

The archive SHA-256 is `06e5b80fca406e2491ad19088ba2ad2ba40bcba0b5f60c596603829f84cdea7e`.

```sh
python3 -B docs/verification/alpine_109_9105_seven_shot/verify.py \
  docs/verification/alpine_109_9105_seven_shot/receipts.tar.gz
```
