# Random play on ordinary Alpine 111/9105

The calibrated lab board was too easy under the tested random aim policy. All **20 of 20** plays won and **8 of 20** earned three stars. The roadmap's F9 filter requires fewer than 10 wins and fewer than two three-star wins in 20 plays, so both thresholds failed. [Roadmap §4.3](../research/levels_1000.md#43-automatic-filters) · [Validated results](alpine_111_9105_random_play/validation.json)

## Exact board and method

Spread seed 111, lab ID 9105, has 23 bodies and 11 counted products. The calibrated 90% goal requires removing 10 products, with 12 base shots and six- and nine-shot limits for three and two stars. The earlier bounded profile removed 3, 7, 8, 9, 10 and 11 targets over six shots. Its first shot qualified under F5 and the layout passed the eight then-measured filters. The saved four-shot lite route earned three stars. An independently searched full-scene route also earned three stars in three shots. [Fixture](../../tests/gameplay/alpine_full_solver_matrix/seed_111_level_9105_ordinary/level_9105.json) · [Earlier generator profile](alpine_relocation_budget.md#native-benchmark) · [Full-scene route](../../tests/gameplay/alpine_full_solver_matrix/seed_111_level_9105_ordinary/beam3_offset5_full.json)

One headless Godot 4.6 run used the stock lite scene at fixed 60 FPS. A fresh private world started each seed in order from 1 through 20, with ordinary energy, the base cannon and no boosters or bonus shots. Before every shot it drew uniformly from the live eligible bodies in authored order, including eligible noncounting props. It independently drew one of five positions on the selected body using stock aim geometry. The draw used the current roster on each shot. The validator checked every actual launch, aim geometry, ammo count, final state and star award. A separate offline reconstruction matched all 137 aim selections, with two RNG calls per shot, using the logged roster lengths. [Driver](alpine_111_9105_random_play/trace_v2.gd) · [Reproduction and checks](alpine_111_9105_random_play/REPRODUCE.md)

## How the runs won

| Shots used | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|
| Plays | 1 | 2 | 5 | 7 | 1 | 4 |

Fourteen plays removed at most one target on the opening shot. All fourteen still won, and three earned three stars. Seed 14 removed zero on the opener and reached 10 in six shots. The largest opening removed four of 10 required. That opening count appeared in one five-shot and one seven-shot win. Across all 137 shots, 112 removed at most two products and none removed more than four. F5 accepted the earlier three-removal opening. In the new run, repeated small gains from the live roster reached the quota in every play. [Full per-seed readback](alpine_111_9105_random_play/validation.json)

The 20 plays describe this fixed lite policy on one calibrated lab board. The adaptive roster and centered offsets give the policy information about body positions. The measured rates therefore apply to the simulation policy. Player touch behavior, full-scene random play, and other generated boards need separate measurements.

## Run record

The temporary copy used commit `bdaf20bbe3b4b22994d1a67bda8059b60c8ae199` and Godot `4.6.stable.official.89cea1439`. The single formal invocation exited zero and emitted all 20 completed plays. The log retained a Jolt wait warning and shutdown resource notices. Both fixture hashes match and the launcher verified the source inventory after removing the temporary fixture. [Raw receipt](alpine_111_9105_random_play/receipt.tar.gz) · [Archive checksums](alpine_111_9105_random_play/SHA256SUMS)
