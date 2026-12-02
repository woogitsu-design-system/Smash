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

## Fixed replay of H’s stock third shot

The fixed Lite replay used H’s own three exact stock aims, with six rounds and a 10-target runtime threshold. It reproduced every credited mask and full survivor set in the corresponding stock witness rows. H finished READY with `[5,8,9]` credited and three rounds left. The first products reported on shots one through three were p09, p21 and p08. Both earlier credit sets, the two first product callbacks, and the p08 checkpoint pose matched the earlier controlled H run.

At READY for shot three (frame 497), the blue can p08 was asleep, undamaged and 22.203 mm from its authored center. The earlier authored-center experiment stopped at this displacement. The fixed stock experiment fired its own literal positive-X aim, `9c258dbed269843ff488be3e` in little-endian float32 XYZ. The earlier authored-center aim remains a separate recorded stop.

| Shot-three frame | Measured event |
| ---: | --- |
| 497 | Third Normal shot launched from READY |
| 507 | Projectile body entry, dent request and first reported product were p08. The dent request recorded impulse 5.69525. |
| 513 | Projectile body entry for p10 |
| 532, 536 | Two projectile body entries for p13 |
| 547 | p08 was the sole new counted removal, with `destroyed=false` |
| 567, 681 | Projectile body entries for p16 and p22 respectively |
| 749 | READY. p10 remained on the table, undamaged. p08, p13 and p16 were marked gone. |

Tracker credit for p05 at frame 491 had already met the authored quota of eight on shot two. Tracker credit for p08 at frame 547 reached the calibrated quota of nine on shot three. The noncounting p13 and p16 did not contribute to either quota. At the final boundary, p08 had a damaged flag and remained a valid body while marked gone. The earlier G center observation also reported p08 first and credited it alone on its third shot. The H and G tapes used different aims and layouts. This observation establishes the reported contact and tracker sequence for H’s fixed stock route. F6 still rejected H in the independently measured stock profile.

The completed scope was one import and one fixed replay, reusing the archived strict 210/1,200-tick passes. Both stages exited zero. The raw replay includes shutdown ObjectDB and resource diagnostics. Cleanup verified all 1,148 pinned source paths before and after, removed the overlays and transient stage state, and released the private runtime and shared lock. V2 corrected a local Boolean type that prevented V1 from parsing before it created a scene. This archive also retains the original V1 operational receipt.

V2 terminal SHA-256 `04d012e6c70ad271d89b4659bf191f12284da954c16b89690c746b6e8b808176`. V2 replay log SHA-256 `565be0767335a72f67a0e17b41f8643bfbaf10ca6ce943d7b676100f04bbce10`. V1 raw operational archive SHA-256 `4bb2316af219e6c8794917e4cefb8f9b96141e445818b4ba4efa021a9b051e75`.

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 5420efd924a70a92498e7fd24b8231de31872f891280c95d585869a0633302dc
```

Archive SHA-256 `913225de979d7d5e17f0e2c7ef46fecf1a61ade231d2e9e7db9cb64dc322602a`. [Fixed three-shot replay and raw receipts](alpine_123_9105_H_stock_profile/fixed-three-receipts.tar.gz)

Two subsequent static sweeps tested whether the surviving noncounting column could screen all three sampled cap aims while preserving the original supports. Both found zero qualifying placements. [Shielding sweep results](alpine_123_9105_shielding_sweeps.md)
