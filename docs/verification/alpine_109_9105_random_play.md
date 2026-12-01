# Random play after moving one target on Alpine 109/9105

Moving one product increased late wins from **14 to 18 of 20**. Five fast wins moved to shots 7–12 and one late win became a loss. Total wins moved from 20 to 19. The relocated board met the three-star limit and still exceeded the total-win limit.

## Fixed comparison

Seed 109's ordinary and relocated 9105 layouts were the first remaining pair in the published 109–111 benchmark with two distinct calibrated boards that passed F1–F8. The earlier paired F9 experiment already covered seed 111. The selection used the existing benchmark results and was fixed before either new F9 sample. [Historical selection and benchmark](alpine_relocation_budget.md) · [Earlier seed-111 pair](alpine_111_9105_random_play.md) · [Seed-104 context](alpine_seed104_random_play.md)

The relocated fixture moves the counted cola glass `p07` from `(0, 3.008, 0.04)` to `(0.5, 1.11, 0.7)` metres. This is the only decoded fixture change. Both boards have 25 bodies, 13 counting targets, a quota of 12, 12 base shots and three- and two-star limits of six and nine shots. Fresh short and long stability checks and the F8 replays passed on both historical fixture hashes. [Calibrated hashes and earlier replays](alpine_relocation_budget.md#fixture-identity)

| Variant | Calibrated fixture SHA-256 | Bounded stock profile | Verified lite route |
|---|---|---|---|
| Ordinary | `4794323e93b7864e46380488112c2ab9d747d2249ed4d0effde98cc0d368233f` | 6, 9, 11, 13 | 6, 9, 12 |
| Relocated | `d88665a93a32bdfc0b1ff0454f8314b124b012707469d88f191fd0be51e55e24` | 3, 8, 11, 12, 13 | 3, 8, 11, 12 |

## Paired results

Each variant used the stock lite scene with the base cannon, fixed 60 FPS and seeds 1 through 20 in order. Each shot draws an eligible live body and one of five aim offsets. The primary comparison was the count of wins first reached on shots seven through twelve. Wins by shot six and losses account for the rest of the same 20 plays. With these star limits, a win by shot six earns three stars. [Optional F9 policy](../../tools/gameplay/gen/README.md#screen-for-easy-wins-under-random-play)

| Variant | Wins by shot 6 | Wins on shots 7–12 | Losses | Total wins |
|---|---:|---:|---:|---:|
| Ordinary | 6/20 | 14/20 | 0/20 | 20/20 |
| Relocated | 1/20 | 18/20 | 1/20 | 19/20 |

Seed 11 won by shot six in both variants. Seeds 2, 14, 16, 17 and 18 moved from early wins to late wins. Thirteen seeds won late on both boards. Seed 19 moved from a late win to a loss.

The move mainly delayed wins in this sample. The original F9 limits are at most nine wins overall and one three-star win. The ordinary board exceeded both. The relocated board went from six to one three-star wins and still recorded 19 total wins.

All 20 openings selected the same item and offset labels. Fourteen also matched the exact world-space aim. After the opening, the two runs both reached 124 corresponding shot positions. The item and offset labels matched at 19 of those positions because choices depend on each arm’s live roster.

The move changes height and horizontal position together. Any effects on visibility, physical contacts or the list of available targets are measured together here. The paired outcomes apply to this particular calibrated fixture pair and the adaptive aiming policy in lite simulation.

A follow-up evaluated a seven-shot schedule on the relocated fixture, including an independent seed block. [Seven-shot schedule results](alpine_109_9105_seven_shot.md)

## Verify the evidence

Both arms used Godot `4.6.stable.official.89cea1439` and the stock benchmark source at `a6cfd3d59a3749eea702c419d7437d1a8cc49f05`. Its runtime and harness match `a8caad4d5ba0b95f87209fa457a046448e44692e`, the revision identified during selection. The arms used separate private tmpfs projects. A launcher preflight stopped before the first native import. The corrected launcher imported the pinned source into those projects. The stock benchmark completed ordinary then relocated, and the optional F9 stage ran once per qualifying arm in the same order.

The archive contains both calibrated fixtures, F8 stability and replay evidence, F9 sidecars and raw logs. The offline checker reconstructs the terminal categories, paired transitions, and seeded aim choices using the recorded eligible rosters. [Evidence archive](alpine_109_9105_random_play/receipts.tar.gz) · [Offline comparison](alpine_109_9105_random_play/compare.py)

The archive SHA-256 is `1a833291d3c82841be00c700d47facbbd082f8af7e3fe38c2b636544b918e9ed`.

```sh
python3 -B docs/verification/alpine_109_9105_random_play/compare.py \
  docs/verification/alpine_109_9105_random_play/receipts.tar.gz
```
