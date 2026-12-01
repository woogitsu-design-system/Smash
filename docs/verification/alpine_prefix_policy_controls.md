# Prefix policy on two in-window Alpine controls

Both ON and OFF qualified on both prespecified control boards. Within each pair, the searches returned the same four exact aims, the same removal counts and the same search cost. All four fresh full-scene replays won three stars. ON preserved the two qualifying OFF outcomes in this run. [Run ledger](alpine_prefix_policy_controls/ledger.json)

## Fixed controls

The prior ablation selected two of four archived Alpine boards because their historical stock 3×1 full-scene routes won before the original target window. This follow-up selected both remaining boards before the new runs because their archived routes already won within the window. Their historical routes set the cohort. The fresh OFF runs provide the paired controls. Each cohort keeps its own denominator. [Earlier ablation](alpine_prefix_policy_ablation.md) · [Frozen control plan](alpine_prefix_policy_controls/inputs/plan.json)

| Historical fixture | Required / supply | Stock 3×1 exact replay | Search simulations | Fixed arm order |
| --- | ---: | --- | ---: | --- |
| 110 / 9111 relocated | 9/10 | `[4,6,7,10]` | 178 | ON → OFF |
| 111 / 9105 ordinary | 10/11 | `[4,8,9,10]` | 132 | OFF → ON |

## Same-driver comparison

Each board uses the same archived calibrated fixture in both modes. The plan calls for one search per arm, in order 110 ON, 110 OFF, 111 OFF, 111 ON. All four use the common ablation driver from the earlier study, with a zero-shot exact READY start, full scenery, HUD off, fixed 60 FPS, beam width three and center aims for eligible bodies. Both modes use batches of up to 40, up to 150 candidates per parent, at most five fresh exact rechecks per depth over at most three retained states, ordinary ammunition and zero jitter. [Frozen method](alpine_prefix_policy_controls/inputs/method.md) · [Common driver evidence](alpine_prefix_policy_ablation/launch/ablation_prefix_solver.gd)

The shared checks cover valid native state, actual aim firing, loss, three stars and the search bounds. ON also screens snapshot predictions and exact rechecks for decreasing counts, an opening above 65% of the requirement, two consecutive stalls from zero or a win below depth four. OFF bypasses those four checks and can return an earlier structurally valid win. Both use the same ranking keys on eligible children. Screening can change which parents survive and which aims appear later in the search. [Frozen method](alpine_prefix_policy_controls/inputs/method.md)

A separate stock full-scene process replays each provisional win's exact ordered aims. Both modes use the same qualification check. Every stored aim must fire, the final replay must win within the four-to-six-shot three-star window and the final total must be the first recorded prefix to reach the goal. The opening bound and nondecreasing counts also apply, with no two consecutive zero increments from count zero. Preservation means ON qualifies where its paired fresh OFF route also qualifies. [Frozen method](alpine_prefix_policy_controls/inputs/method.md)

## Native results

Each independent replay fired all four stored aims and reproduced its provisional counts. Both routes first met their respective goals at their final recorded prefix. On 110, the final count of ten reached the full supply and exceeded the requirement of nine. [Independent readback](alpine_prefix_policy_controls/audit.stdout.json)

| Fixture / policy | Independent full replay totals | Qualification | Search simulations | Snapshot + exact + root | Independent replay prefixes |
| --- | --- | --- | ---: | --- | ---: |
| [110 ON](alpine_prefix_policy_controls/run/110-9111-on/search/solution_9111.json) | `[4,6,7,10]` | Qualified | 178 | 167 + 10 + 1 | 4 |
| [110 OFF](alpine_prefix_policy_controls/run/110-9111-off/search/solution_9111.json) | `[4,6,7,10]` | Qualified | 178 | 167 + 10 + 1 | 4 |
| [111 OFF](alpine_prefix_policy_controls/run/111-9105-off/search/solution_9105.json) | `[4,8,9,10]` | Qualified | 129 | 118 + 10 + 1 | 4 |
| [111 ON](alpine_prefix_policy_controls/run/111-9105-on/search/solution_9105.json) | `[4,8,9,10]` | Qualified | 129 | 118 + 10 + 1 | 4 |

Each mode charged 307 search simulations and eight independent replay prefixes across its two qualifying slots. Within each board, the recorded depth rows were identical and every predicted and exact rejection count was zero. Both pairs also reproduced their own historical stock route's ordered binary32 aims and replay counts. Historical stock search charges were 178 on 110 and 132 on 111. Both new modes charged 129 on 111, a difference from the historical stock run. [Independent readback](alpine_prefix_policy_controls/audit.stdout.json) · [Frozen cohort](alpine_prefix_policy_controls/inputs/plan.json)

All eight native processes exited zero. The ON searches on both boards logged a Jolt job-limit warning. All four searches and three replays emitted ObjectDB and resource diagnostics at shutdown. Within each pair the replay logs differed only in shutdown diagnostics. Every arm restored the private project and removed its isolated user data. [Run ledger](alpine_prefix_policy_controls/ledger.json) · [110 ON replay](alpine_prefix_policy_controls/run/110-9111-on/replay/replay.log) · [110 OFF replay](alpine_prefix_policy_controls/run/110-9111-off/replay/replay.log) · [111 ON replay](alpine_prefix_policy_controls/run/111-9105-on/replay/replay.log) · [111 OFF replay](alpine_prefix_policy_controls/run/111-9105-off/replay/replay.log)

This comparison covers one ordered pair on each of two selected in-window controls. Repeated-run variability, other fixtures, individual predicate effects and generator acceptance remain outside this comparison.

## Reproduction

The measured revision was `c3d9146c291d50b47469e59a3337dbc3e67922e2`. The archive binds both fixture hashes, reused search driver bytes, native command receipts and the Linux Godot 4.6 stable executable (`89cea1439`). The portable launcher recreates the serial four-arm comparison in a private imported project. [Evidence archive](alpine_prefix_policy_controls/README.md) · [Portable reproduction](alpine_prefix_policy_controls/REPRODUCE.md)

Run the portable checker from the repository root to verify the archived evidence offline.

```sh
python3 -B docs/verification/alpine_prefix_policy_controls/reproduce.py --repo "$PWD" --verify-only
```
