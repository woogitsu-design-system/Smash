# Matched full-scene prefix search on Alpine 120/9109

Both searches returned independently verified three-star wins on the same Alpine 120/9109 fixture. The prefix-constrained route met all qualification checks and won in six shots. The stock route won in four shots, below the six-to-eight-shot window. Both arms completed the single prespecified pair. [Run ledger](alpine_120_9109_matched_prefix_transfer/ledger.json)

The original held-out F6 continuation fixed two Alpine boards. The 121/9107 experiment used one to develop the prefix-constrained method, leaving 120/9109 as the single held-out board for this comparison. On 120/9109 the stock lite profile `[4,6,8,11]` crossed the computed goal at shot four and failed F6. A separate historical full 1×1 search won at depth four with `[3,5,8,10]` and 68 search simulations. That run supplies context. Both comparison arms here use full 3×1 on the same calibrated bytes. [Held-out F6 continuation](alpine_heldout_f6_shadow.md) · [121/9107 experiment](alpine_121_9107_prefix_search.md)

## Fixed comparison

The plan specified one stock search followed by one prefix-constrained search, with no repeats or wider stages. Both used the archived calibrated remove-percent fixture, which resolves to ten required removals out of 11 counting targets. The board contains 27 bodies and gives 15 base shots with an eight-shot three-star cap. Both arms used headless Linux/Jolt at fixed 60 FPS, full scenery with HUD off, beam width three, one center aim per body, batches of up to 40 and no jitter or extra shots. Both used the stock 150-candidate cap per parent and up to five exact rechecks per depth over at most three retained states. [Frozen method](alpine_120_9109_matched_prefix_transfer/inputs/method.md) · [Commands](alpine_120_9109_matched_prefix_transfer/inputs/commands.json)

The stock driver stops at its first exact win within the three-star cap. The prefix driver screens candidate extensions before ranking them by the stock ordering. It rechecks selected survivors from a fresh scene within the search process and advances only eligible exact states. The screen can change which parents and candidate aims later depths see. Each predicted rejection records the first failed check. Exact rejection counts describe only the surviving ranks actually rechecked. Each arm's returned winning aim list triggers one independent stock full-scene replay. Qualification requires a three-star win after all stored aims fire, first goal crossing on the final aim, depth six to eight, an opening of at most six removals and no two consecutive stalls starting from count zero. Replay totals must stay nondecreasing. An exhausted arm generates no replay. [Plan](alpine_120_9109_matched_prefix_transfer/inputs/plan.json)

Stock reports aggregate search simulations across its root, candidate batch and exact rechecks. Prefix reports those components separately. Independent replay prefixes are a separate charge in both arms. The stock driver also creates a lite campaign scene to prepare its hash metadata before search. That setup falls outside its reported simulation count. Stock also reports no per-world outcome for its internal tick cutoff. The comparison covers reported search charges, with no end-to-end timing claim.

## Native results

Both final replays fired every stored aim, and the final total was the first recorded prefix at or above ten for each route. Both openings and progress sequences met their bounds. The prefix route stalled once at shot five and finished with 11 counted removals against a requirement of ten. Its independent replay matched the in-search prefix counts exactly. The routes differed at the first float32 aim. The prefix arm recorded zero rejections at depth one. [Independent readback](alpine_120_9109_matched_prefix_transfer/audit.stdout.json)

| Arm | Independent full replay totals | Opening | Depth | Qualification | Search simulations | Independent replay prefixes |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| [Stock 3×1](alpine_120_9109_matched_prefix_transfer/run/stock/search/solution_9109.json) | `[3,7,9,10]` | 3/10 | 4 | Outside depth window | 153 | 4 |
| [Prefix 3×1](alpine_120_9109_matched_prefix_transfer/run/prefix/search/solution_9109.json) | `[2,6,8,9,9,11]` | 2/10 | 6 | Qualified | 213 | 6 |

The 213 prefix search simulations comprise 195 snapshot candidates, 17 fresh in-search rechecks and one root simulation. At depth three, an exact recheck found an early win for a candidate that passed snapshot screening. The snapshot screen rejected 14 early wins and five consecutive stalls across depths four to six. These counts describe the reached shortlist and snapshot batches. [Prefix search report](alpine_120_9109_matched_prefix_transfer/run/prefix/search/report.json)

| Depth | Snapshot candidates | Predicted rejections | Fresh in-search rechecks | Exact rejections |
| ---: | ---: | --- | ---: | --- |
| 1 | 27 | 0 | 3 | 0 |
| 2 | 61 | 0 | 3 | 0 |
| 3 | 39 | 0 | 4 | 1 early win |
| 4 | 26 | 4 early wins, 2 stalls | 3 | 0 |
| 5 | 23 | 10 early wins, 1 stall | 3 | 0 |
| 6 | 19 | 2 stalls | 1 | 0 |

All four native processes exited zero. Both searches logged a Jolt job-limit warning, and both searches and replays emitted ObjectDB and resource diagnostics at shutdown. Both arms restored the private project and removed their isolated user data. [Run ledger](alpine_120_9109_matched_prefix_transfer/ledger.json) · [Stock replay](alpine_120_9109_matched_prefix_transfer/run/stock/replay/replay.log) · [Prefix replay](alpine_120_9109_matched_prefix_transfer/run/prefix/replay/replay.log)

Only the prefix route qualified in this bounded, ordered comparison. The stock arm stopped at its first win. Its ability to find a different route with additional search remains unresolved. The pair describes the returned routes and charged search costs on one board. A population success rate, a causal account of individual pruning decisions, minimum winning depth, generator acceptance and device behavior remain outside its scope.

A later comparison used one common driver with the prefix policy enabled and disabled on two boards selected from the historical solver matrix. [Common-driver comparison](alpine_prefix_policy_ablation.md)

## Reproduction

The measured checkout was `9234ddc919f3f8c0320a18cb496abcb2401d75b9`. The protected engine and search paths match the runtime anchor `c9b6a33ae7e914bc146d5567c4a278d21b0441a1`. The private launcher isolates each native process, verifies the fixture SHA-256 and restores the original private sandbox after each arm. The archived plan binds the exact Linux Godot 4.6 stable executable (`89cea1439`). [Evidence archive](alpine_120_9109_matched_prefix_transfer/README.md) · [Portable reproduction](alpine_120_9109_matched_prefix_transfer/REPRODUCE.md)

Run the portable checker from the repository root to verify the archived inputs and results offline.

```sh
python3 -B docs/verification/alpine_120_9109_matched_prefix_transfer/reproduce.py --repo "$PWD" --verify-only
```
