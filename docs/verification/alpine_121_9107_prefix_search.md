# Prefix-constrained full-scene search on Alpine 121/9107

The prefix-constrained 3×1 search found a five-shot three-star route on Alpine 121/9107. A separate stock full-scene replay verified all five exact aims and the same removal counts, `[2,5,7,7,8]`. The route opened at 2/8, had one stall at shot four and won inside the five-to-seven-shot window. The single frozen attempt met its qualification criterion. [Run ledger](alpine_121_9107_prefix_search/ledger.json)

The earlier stock 3×1 full search on these exact fixture bytes returned a verified three-star route with replay counts `[2,5,7,8]` after 240 search simulations. It won in four shots, below the intended five-to-seven-shot window. The staged launcher checked eligibility after the search returned that route. This experiment applied the constraints during expansion of the beam. The earlier stage is a comparison on the same board and beam setting from a separate run. [Earlier staged search](alpine_121_9107_target_depth.md) · [Stock 3×1 receipt](alpine_121_9107_target_depth/beam3-offset1/result.json)

## Fixed method

The frozen plan specified one headless Linux/Jolt search using Godot 4.6 stable (`89cea1439`) at fixed 60 FPS. The exact 121/9107 fixture requires eight of nine counting targets and has a seven-shot three-star cap. The search used the full scene with HUD off, a beam of three, one center aim per body, batches of up to 40 and no jitter or extra shots. Its target depth was six. [Frozen plan](alpine_121_9107_prefix_search/inputs/plan.json)

The search starts with a fresh zero-shot READY state. Snapshot simulations screen each next aim and rank the eligible candidates using the stock ordering. At most five candidates per depth then receive a fresh, in-process replay of their full aim prefix. Only eligible exact states feed the next beam, which retains at most three states. A prediction rejected by the screen typically receives no exact replay. The checks reject an opening above five removals, consecutive stalls from a zero start, and wins before shot five or without three stars. They also reject lost or unfired paths and decreases in the prefix count. An invalid simulation stops the attempt as incomplete. The report keeps predicted and exact rejections separate, counting the first reason for each rejected candidate. Counts from the two stages describe different sets of candidates. [Search driver](alpine_121_9107_prefix_search/launch/prefix_search.gd)

An in-window exact win found during search is provisional. The plan allows a separate full-scene process to replay the same ordered float32 aims once. That replay must fire every aim, win with three stars in the target window and satisfy the same opening and progress checks. The search assembles its prefix counts from endpoints of its in-process replays. The independent stock replay supplies the qualification evidence, and any difference between the two count sequences is recorded. An exhausted or incomplete search triggers no replay. [Frozen commands](alpine_121_9107_prefix_search/inputs/commands.json)

## Native results

| Depth | Snapshot candidates | Predicted rejections | Fresh in-search replays | Exact rejections | States retained for next depth |
| ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 37 | 0 | 3 | 0 | 3 |
| 2 | 84 | 0 | 3 | 0 | 3 |
| 3 | 60 | 0 | 3 | 0 | 3 |
| 4 | 48 | 15 early wins | 3 | 0 | 3 |
| 5 | 35 | 18 consecutive stalls | 1 | 0 | 0 |

The search stopped at its first provisional win, at depth five. The 278 search simulations comprise 264 snapshot candidates, 13 in-process exact replays and one root simulation. The independent stock verification evaluated five more prefixes. Both processes exited zero and emitted ObjectDB and resource diagnostics at shutdown. The run verified fixture and script restoration and removal of private user data. [Search report](alpine_121_9107_prefix_search/run/search/report.json) · [Exact proof](alpine_121_9107_prefix_search/run/search/solution_9107.json) · [Stock replay](alpine_121_9107_prefix_search/run/replay/replay.log) · [Independent readback](alpine_121_9107_prefix_search/audit.stdout.json)

The archived stock 3×1 comparison used 240 search simulations and won in four shots. Its first aim was byte-equal as a float32 triple to the new route's first aim. The later exact aims differed, including shots two and three despite matching count totals at those depths. The 15 predicted early wins and 18 predicted stalls describe snapshot screening. None of those screened paths entered the selected exact replay set. The result describes two observed searches on one fixture. General search cost, minimum winning depth, generator acceptance and device behavior remain outside the experiment. [Stock 3×1 proof](alpine_121_9107_target_depth/beam3-offset1/solution_9107.json) · [Exact proof](alpine_121_9107_prefix_search/run/search/solution_9107.json)

A paired transfer test used stock and prefix-constrained 3×1 searches on the same calibrated Alpine 120/9109 fixture. The prefix route met the six-to-eight-shot window in independent replay. [Matched transfer](alpine_120_9109_matched_prefix_transfer.md)

A later shortlist trace captured a distinct four-shot prediction on this board. A fresh stock replay fired the four exact aims and confirmed the predicted counts `[2,5,7,8]`. [Independent witness replay](alpine_121_9107_early_witness.md)

## Reproduction

The measured source is `c9b6a33ae7e914bc146d5567c4a278d21b0441a1`. The private launcher installs the exact fixture and two experimental scripts over an otherwise clean imported sandbox. The experiment archives its report, exact proof and independent replay only as reached and then restores the overlays. [Evidence archive](alpine_121_9107_prefix_search/README.md) · [Portable reproduction](alpine_121_9107_prefix_search/REPRODUCE.md)

With the pinned Godot binary on `PATH`, verify the archived evidence and source pins offline from the repository root.

```sh
python3 -B docs/verification/alpine_121_9107_prefix_search/reproduce.py --repo "$PWD" --verify-only
```
