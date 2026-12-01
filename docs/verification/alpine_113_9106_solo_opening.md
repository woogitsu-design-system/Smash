# Solo replay of one Alpine 113/9106 opening

One fresh lite replay of the archived opening aim on the ordinary 113/9106 fixture reached READY with five of seven ice targets counted as removed. This matches the earlier fresh-batch count for the same exact aim. The stock first-depth shortlist had predicted four from a restored snapshot and filled its beam before it reached this aim for a fresh replay. [Native replay](alpine_113_9106_solo_opening/run/replay.log) · [Independent readback](alpine_113_9106_solo_opening/audit.stdout.json)

## The same aim in three contexts

| Measurement | Result for the exact aim |
| --- | --- |
| Fresh one-shot sweep and completion follow-up | Five, the unique maximum among 102 fresh aims. The follow-up read five at scheduler completion and again at batch return, 85 steps later. |
| Stock first-depth shortlist trace | Four predicted from a restored snapshot. The aim was ordinal 92 and sorted rank 9. Two fresh replays of other aims filled the beam before rank 3. |
| Current stock solo replay | Five after one actual shot, at the READY endpoint on tick 309. The tracker counted `p24`, `p30`, `p31`, `p32` and `p33`. |

[Opening sweep](alpine_113_9106_opening_sweep.md) · [Batch dwell follow-up](alpine_113_9106_opening_dwell.md) · [First-depth shortlist](alpine_113_9106_first_depth.md) · [Solo terminal receipt](alpine_113_9106_solo_opening/run/terminal.json)

The frozen board had 34 bodies and seven eligible ice targets. The observer called the stock exact replay once with a single aim and read the finished world. It ran headless at fixed 60 FPS in lite mode with HUD off, energy 1 and zero bonus shots. The stock profile override resolves to a goal of seven and six shots of ammo. One shot fired, leaving five, and the game was still in progress at READY. The aim was `[-0.32048702239990234, 2.6196181774139404, -0.44904518127441406]` with the exact big-endian XYZ binary32 encoding `bea416e04027a7d3bee5e940`. [Frozen method](alpine_113_9106_solo_opening/method.md) · [Exact aim](alpine_113_9106_solo_opening/inputs/one-aim.json)

The solo count also exceeds the historical F5 opening cap of three for the gate goal of six. The archived stock profile's first-depth result of four came from its bounded traversal, and that archive gives no exact first-depth aim or ranked list. The one-board, one-aim replay leaves that historical traversal unresolved. The fresh-batch agreement is descriptive. Causes of the snapshot prediction difference and downstream generator gates remain outside the scope of this measurement. [Stock benchmark](alpine_relocation_cap24.md) · [Archived profile log](alpine_113_9106_solo_opening/inputs/historical-stock-profile.log)

## Reproduction

The measured source revision was `642753f8c70b3b4055d24f38968fa7fe71d01105` with Linux Godot `4.6.stable.official.89cea1439` and Jolt. The replay exited zero. The raw log preserves ObjectDB and two-resource shutdown diagnostics, and the receipt verifies fixture, observer and isolated user-data cleanup. The archive documents an optional fresh one-aim run. [Reproduction and checks](alpine_113_9106_solo_opening/README.md)

From the repository root, recompute the recorded result without starting Godot.

```sh
python3 -B docs/verification/alpine_113_9106_solo_opening/verify.py --repo "$PWD"
```
