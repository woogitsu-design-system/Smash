# The seed 123 / 9105 inboard cap reached stock quota on shot 3

Exact G measured stock maxima of `[5, 8, 9, 9, 10]` across 220 simulations. The stock calculation gave quota 9, first reached on shot 3. The opening removed 5. F5 passed and F6 failed.

The preceding F stock profile measured `[5, 8, 9, 10]` and first reached quota nine on shot three, failing F6. The separate comparison on the three fixed F aims measured `[5, 8, 9]` on F and `[5, 8, 8]` on G. The G profile used a fresh stock search. [F stock profile](alpine_123_9105_detached_cap_profile.md) · [Fixed F/G comparison](alpine_123_9105_inboard_cap.md)

The following aims are the exact in-process G witness at the first quota crossing, as little-endian float32 XYZ words.

| Shot | Exact words |
| --- | --- |
| 1 | `02ad1ebf11c7cc3fe67f2bbf` |
| 2 | `6d3d60bc9999893fa5a12fbf` |
| 3 | `d0cc4c3f7e6a843fe751b83e` |

The stock G witness uses the same first two exact aims as F. Its third aim is near G's authored blue-can center. The depth-two and depth-three survivor lists show that p08 is the sole newly credited target at the crossing. The fixed comparison's third aim was different. The reported credit comes from the in-process witness and survivor lists.

The run used exact G SHA-256 `9c84c1cc6129f732bbe20193be315c2f37dd4a9a09522980dd9e9941e4f62439`, source `a91689550c82dc328067a5d3e74663abe9dabf15` and Godot `4.6.stable.official.89cea1439` at fixed 60 FPS. Stock profile settings were beam two, three offsets, six shots and witness capture. Both strict stability windows had already passed on exact G. This phase ran one isolated import and one profile. Both exited zero. The native log records an ObjectDB warning and resource diagnostics at exit. The launcher removed the private fixture, project and transient state, verified all 1,148 pinned source blobs, and preserved the native log and terminal hashes.

To verify offline, extract the evidence archive and run `sha256sum -c RECEIPT_SHA256SUMS` from its root. Extract `G-profile-freeze.tar.gz` into a separate directory and run `sha256sum -c SHA256SUMS` there. From that directory run `python -B profile_only.py readback --repo "$REPO" --receipts "$EVIDENCE"` with the pinned Git object available and `EVIDENCE` set to the absolute path of this archive’s `evidence` directory.

[Sealed stock profile and prior fixed-replay receipts](alpine_123_9105_inboard_cap_profile/receipts.tar.gz)

A fresh controlled G reference reproduced the new third aim and recorded p08 as the first reported contact and the sole new credit. The paired H run matched the first two credit groups and stopped at its center guard. [G and H controlled checkpoint](alpine_123_9105_H_cap_shift.md)
