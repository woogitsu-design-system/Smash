# Same-driver prefix policy ablation on Alpine

All four searches returned independently verified three-star wins. On 105/9103, only policy ON qualified, with a four-shot route. On 109/9105, both policies returned the same exact four-shot route and qualified. The comparison covers two prespecified boards and one run per arm. [Run ledger](alpine_prefix_policy_ablation/ledger.json)

## Fixed selection

The plan screened all four historical 3×1 full-scene solver matrix cases for an all-fired three-star win below the original target window. All four had target depth five and an authored three-star cap of six. Seeds 105 and 109 qualified for the comparison because the historical stock route won in three shots. Seeds 110 and 111 won at the lower bound of four and stayed in the selection record. The historical stock searches serve as selection evidence only. [Full-scene solver matrix](alpine_full_solver_matrix.md) · [Frozen cohort](alpine_prefix_policy_ablation/inputs/plan.json)

| Historical fixture | Required / supply | Stock 3×1 exact replay | Search simulations | Selection |
| --- | ---: | --- | ---: | --- |
| 105 / 9103 relocated | 10/11 | `[4,7,10]` | 152 | Selected |
| 109 / 9105 relocated | 12/13 | `[7,9,12]` | 89 | Selected |
| 110 / 9111 relocated | 9/10 | `[4,6,7,10]` | 178 | Outside selection |
| 111 / 9105 ordinary | 10/11 | `[4,8,9,10]` | 132 | Outside selection |

## Same-driver comparison

Each selected fixture supplied one byte-identical board to both modes. The fixed order was 105 OFF, 105 ON, 109 ON, 109 OFF. All four searches used fresh headless Linux/Jolt processes, Godot 4.6 stable (`89cea1439`) at fixed 60 FPS, full scene with HUD off, beam width three and center aims for eligible bodies. Both modes shared batches of 40, up to 150 candidates per parent, at most five fresh exact rechecks per depth over at most three retained states, a six-shot cap, no jitter and ordinary ammunition. [Frozen method](alpine_prefix_policy_ablation/inputs/method.md)

The common driver starts from an exact zero-shot READY state and checks native validity, fired aims, loss and three-star wins. ON screens predicted and exact extensions for decreasing counts, an opening above 65% of the requirement, two consecutive stalls from zero or a win below depth four. OFF bypasses those four checks and can return an earlier structurally valid win. Both use the same ranking keys on eligible children. Screening can change which parents and candidate aims later depths see. [Common search driver](alpine_prefix_policy_ablation/launch/ablation_prefix_solver.gd)

Each provisional winning route gets a separate stock full-scene replay of the exact ordered aims. Both modes use the same qualification check. Every aim must fire, the final replay must win with three stars in four to six shots, and the final total must be the first recorded prefix to reach the goal. The opening, nondecreasing counts and one-stall limits also apply. The plan keeps provisional and independent counts separate and replays no proof when a search exhausts. [Frozen method](alpine_prefix_policy_ablation/inputs/method.md)

## Native results

Each independent replay fired every stored aim and reproduced its provisional counts. The OFF route on 105 passed the opening and progress checks and fell below the depth window. The other three routes passed every qualification check. [Independent readback](alpine_prefix_policy_ablation/audit.stdout.json)

| Fixture / policy | Independent full replay totals | Qualification | Search simulations | Snapshot + exact + root | Independent replay prefixes |
| --- | --- | --- | ---: | --- | ---: |
| [105 OFF](alpine_prefix_policy_ablation/run/105-9103-off/search/solution_9103.json) | `[4,7,10]` | Outside depth window | 152 | 144 + 7 + 1 | 3 |
| [105 ON](alpine_prefix_policy_ablation/run/105-9103-on/search/solution_9103.json) | `[4,7,9,10]` | Qualified | 185 | 174 + 10 + 1 | 4 |
| [109 ON](alpine_prefix_policy_ablation/run/109-9105-on/search/solution_9105.json) | `[4,9,11,12]` | Qualified | 135 | 123 + 11 + 1 | 4 |
| [109 OFF](alpine_prefix_policy_ablation/run/109-9105-off/search/solution_9105.json) | `[4,9,11,12]` | Qualified | 135 | 123 + 11 + 1 | 4 |

On 105, the OFF search reproduced the historical route's exact ordered aims, replay totals and search charge. ON returned different exact aims beginning at shot one, while removal totals first diverged at shot three. The ON snapshot screen recorded one predicted early win at depth three. Its rejection tally leaves the candidate's identity unresolved. ON charged 33 more search simulations on this board. [105 ON search report](alpine_prefix_policy_ablation/run/105-9103-on/search/report.json)

On 109, ON and OFF returned identical ordered binary32 aims, replay totals, depth rows and search charges. Their independent replay logs were byte-identical. The historical stock route on that board was `[7,9,12]` in 89 search simulations. The current OFF route had four shots and 135 simulations. The experiment leaves the source of that historical difference unresolved. The single predicted early win on 105 ON was the only nonzero rejection tally across the four runs. [109 ON search report](alpine_prefix_policy_ablation/run/109-9105-on/search/report.json) · [109 OFF search report](alpine_prefix_policy_ablation/run/109-9105-off/search/report.json)

All eight native processes exited zero. All four searches logged a Jolt job-limit warning. Three searches and three replays emitted ObjectDB and resource diagnostics at shutdown. The run verified fixture and overlay restoration and removal of private user data after every arm. [Run ledger](alpine_prefix_policy_ablation/ledger.json)

These are two bounded comparisons of the four checks as a single switch. The two boards were selected for historical early wins. Individual predicate effects, repeated-run variability, a population success rate and generator acceptance remain outside this comparison.

A complementary comparison applied the same switch to the two matrix boards with historical wins inside the target window. [In-window controls](alpine_prefix_policy_controls.md)

## Reproduction

The measured checkout was `3fd80e9d41bb2cf69320cc648f12d00147f43248`. The archive binds both fixture hashes, the search and replay driver bytes and all reached native files. The portable launcher recreates the ordered four-arm comparison in a private imported project. [Evidence archive](alpine_prefix_policy_ablation/README.md) · [Portable reproduction](alpine_prefix_policy_ablation/REPRODUCE.md)

Run the portable checker from the repository root to verify the archived evidence offline.

```sh
python3 -B docs/verification/alpine_prefix_policy_ablation/reproduce.py --repo "$PWD" --verify-only
```
