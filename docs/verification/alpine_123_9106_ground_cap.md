# Seed 123 / 9106 with the ice cap on the deck

Moving scored ice cube p25 to the front-left deck changed the two-shot credit prefix from `[1, 6]` to `[1, 3]` on the same recorded aims. A new stock search on the changed fixture found a different two-shot witness that reached six credits and crossed quota five. The generator still rejected the changed fixture at F6. [Original stock profile](alpine_123_9106_ice_lintel_profile.md) · [Original fixed observation](alpine_123_9106_ice_lintel_observation.md)

## Fixed two-aim comparison

B changes only p25's position from `(0.615, 3.557, 0.04)` to `(−0.39, 1.00, 0.66)` m. Six ice targets, the authored quota of five and all other body records are unchanged. Both B strict windows, at 210 and 1,200 ticks, passed at **4.12 mm** maximum endpoint displacement and **0.13°** maximum tilt. Both ended READY with zero removals and zero damage. A's previous endpoints were 5.90 mm and 0.21°.

| Fixed observation | A · elevated cap | B · grounded cap |
| --- | --- | --- |
| First reported bodies, shots one and two | p26, then p03 | p26, then p03 |
| Counted credit after shot one | p01 | p01 |
| Cumulative credits | `[1, 6]` | `[1, 3]` |
| Lintel p05 threshold after shot-two launch | +56 frames, tilt | Unreached through +206 frames |
| Cap p25 threshold after shot-two launch | +63 frames, drop | Unreached through +206 frames |

B shot two credited p04 and p03. The scene finished READY below quota five and p25 remained present and uncredited. Later callbacks on the first shot reported p25 at frames 42 and 45, after the first report of p26. Its recorded position moved about 212 mm between launch and the first READY sample. The timing compares each fixture against its own shot-one READY pose. The lintel threshold was 30 mm of motion or 3° of tilt. The cap threshold was 50 mm downward travel. Disappearance also met either threshold. These are sampled pose thresholds and first reported bodies on two fixed aims. They leave the complete contact sequence and loss of load-bearing contact unmeasured. [Fixed comparison receipts](alpine_123_9106_ground_cap/fixed-receipts.tar.gz)

## Fresh stock profile on B

A separate search on exact B, with beam two and three offsets over a six-shot horizon, recorded per-depth maxima **`[3, 6]`** in **286** simulations. The authored quota and computed stock quota were both five. Both first crossed at depth two. F5 passed because three is within the 3.25 opening limit. F6 rejected the shot-two crossing before its allowed window of shots four through six.

The depth-one witness credited three, with p01, p04 and p25 absent from the survivor roster. Its opening differs bit for bit from the depth-two winner's opening. The rows below preserve the two witnesses separately. The table uses big-endian float32 XYZ words.

| Stock witness depth | Full aim sequence |
| --- | --- |
| 1 | `be4cca1d3f846a60bee66844` |
| 2 | `be8a3d703f7fffff3f28f5c3` → `be34c2d23f7ff875bdf4b3af` |

The ground cap stayed on the board through the fixed A route on B. The fresh one-shot maximum on B removed it. A route-specific change therefore coexists with the same stock F6 rejection. A separate exact replay of the two-shot witness measured `[2, 6]`. The first shot credited p25 and p01, and the second first reported p02. [Stock profile receipts](alpine_123_9106_ground_cap/stock-profile-receipts.tar.gz) · [Renewed route and timing](alpine_123_9106_ground_cap_renewed_witness.md)

## Offline verification

Both B runs used source `fa4aa09d4d235b2117c5f95274aa715723d46b7e` and Godot `4.6.stable.official.89cea1439` at fixed 60 FPS. Both verified all 1,179 scoped stock paths before and after, and released private overlays and projects. All six native processes exited zero. The replay and profile logs retain stock shutdown resource diagnostics.

| Archive | SHA-256 |
| --- | --- |
| Fixed comparison | `1ed68513eb38c7862c4beec7e982f7a8a263f4db549f4d0fbcc19c152acc0006` |
| Stock profile | `0f6bbbc63b4ebf58776cd07ff0a97e6dc068ea962ca46a53f14ff140323c8b68` |

Extract each archive into its own writable temporary directory. From each extracted package root, run `sha256sum -c CONTENTS.sha256` and the readback command in its `README.md`. The pinned Git object supplies source provenance for the CPU-only readback. The output records exact aim words, stage logs and custody checks.
