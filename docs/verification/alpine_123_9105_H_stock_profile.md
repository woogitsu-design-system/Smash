# The seed 123 / 9105 H fixture reached stock quota on shot 3

Exact H measured stock maxima of `[5, 8, 9, 10]` across 212 simulations. The stock calculation gave quota 9, first reached on shot 3. The opening removed 5. F5 passed and F6 failed.

G’s preceding independent stock profile measured `[5, 8, 9, 9, 10]` and first reached quota nine on shot three, failing F6. A separate controlled trial on H reached `[5, 8]` and stopped after two shots when p08’s 22.203 mm drift exceeded the 20 mm guard. H’s third controlled aim was never fired. This independent H profile uses the stock search. [G stock profile](alpine_123_9105_inboard_cap_profile.md) · [H controlled stop](alpine_123_9105_H_cap_shift.md)

The following aims are the exact in-process H witness at the first quota crossing, as little-endian float32 XYZ words.

| Shot | Exact words |
| --- | --- |
| 1 | `02ad1ebf11c7cc3fe67f2bbf` |
| 2 | `6d3d60bc9999893fa5a12fbf` |
| 3 | `9c258dbed269843ff488be3e` |

The stock witness reuses G’s first two exact aims. Its third is about 92.914 mm to the right of p08’s center as measured at the separate H controlled checkpoint, with identical Y and Z. That offset matches the stock positive-X candidate formula applied to the checkpoint pose. The depth-two and depth-three survivor lists identify p08 as the sole newly credited target at the crossing. The evidence for this witness comes from the in-process stock run.

The run used exact H SHA-256 `229ccb0fb46b494aa152893859d0e9c35342690177dbffe9f12d67d0311ae375`, source `a91689550c82dc328067a5d3e74663abe9dabf15` and Godot `4.6.stable.official.89cea1439` at fixed 60 FPS. Stock profile settings were beam two, three offsets, six shots and witness capture. Both strict stability windows had already passed on exact H. This phase ran one isolated import and one profile. Both exited zero. The native log records a Jolt job-limit warning, an ObjectDB warning and resource diagnostics at exit. The launcher removed the private fixture, project and transient state, verified all 1,148 pinned source blobs, and preserved the native log and terminal hashes.

To verify offline, extract the evidence archive and run `sha256sum -c RECEIPT_SHA256SUMS` from its root. Extract `H-profile-freeze.tar.gz` into a separate directory and run `sha256sum -c SHA256SUMS` there. From that directory run `python -B profile_only.py readback --repo "$REPO" --receipts "$EVIDENCE"` with the pinned Git object available and `EVIDENCE` set to the absolute path of this archive’s `evidence` directory.

[Sealed stock profile and prior fixed-replay receipts](alpine_123_9105_H_stock_profile/receipts.tar.gz)

Two subsequent static sweeps tested whether the surviving noncounting column could screen all three sampled cap aims while preserving the original supports. Both found zero qualifying placements. [Shielding sweep results](alpine_123_9105_shielding_sweeps.md)
