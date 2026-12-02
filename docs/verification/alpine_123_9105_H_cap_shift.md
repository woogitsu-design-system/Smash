# The H tape stopped before the third shot

H credited eight targets in two shots, matching the exact first-two G credit memberships. Both p08, the blue can, and p10, the crate, were live, asleep and undamaged at the first READY callback for shot three. The can’s actual center was 22.203 mm from its authored position, 2.203 mm beyond the sealed 20 mm limit. The observer withheld shot three and classified the outcome `stopped_H_cap_shifted`. The controlled center aim remained unfired. A separate stock search found a third aim of its own.

| H pre-third checkpoint | Value |
| --- | --- |
| Physics frame | 497 |
| Authored p08 center, meters | (−0.350000, 1.034500, +0.360000) |
| Actual p08 center, meters | (−0.368591, 1.034479, +0.372139) |
| Displacement X/Y/Z, millimeters | (−18.591, −0.021, +12.139) |
| p10 displacement, millimeters | 0.029 |
| Counted credit after shots one and two | 5, 8 |

Both arms fired the same first two exact aims. Shot one credited p01, p04, p06, p07 and p09. Shot two credited p02, p03 and p05. Neither H shot reported p08 as a projectile contact. The callbacks record reported contacts and the two-shot endpoint.

The fresh G reference reproduced `[5,8,9]`. Its settled p08 center at frame 501 matched the little-endian Float32 third aim `d0cc4c3f7e6a843fe751b83e` exactly. Shot three first reported p08 at frame 511 and listed it as the sole reported product contact. A p08 dent request was recorded at frame 511 with impulse 6.082129. The tracker credited p08 at frame 550 with `destroyed=false`. p10 was live at the endpoint.

H passed both independent strict windows, 210 and 1,200 ticks, each with 1.76 mm maximum displacement, 0.05° maximum tilt, zero removed, zero damaged and READY. These checks cover no-shot stability. The 22.203 mm displacement was measured after the two-shot course.

The experiment used pinned source `a91689550c82dc328067a5d3e74663abe9dabf15`, Godot `4.6.stable.official.89cea1439` and fixed 60 FPS. H’s fixture SHA-256 is `229ccb0fb46b494aa152893859d0e9c35342690177dbffe9f12d67d0311ae375`. The corrected freeze SHA-256 is `0a31c4b02c37ea1c16696829893495baa952d35cc1f1d0a156d521f34cd69ea9`. Import and all four stages exited zero. The two replay logs include engine shutdown resource diagnostics. Cleanup removed the fixture and observer overlays, verified all 1,148 scoped blobs, and released the private runtime and 16 stage directories. The wrapper verified the preserved raw hashes. The controlled tape ended at its predeclared center guard.

To verify offline, extract `receipts.tar.gz`, run `sha256sum -c RECEIPT_SHA256SUMS`, extract `H-native-freeze.tar.gz` into a separate directory and check its `SHA256SUMS`. From the extracted freeze, run `python3 -B h_trial.py readback --repo "$REPO" --receipts "$EVIDENCE"` with the pinned Git object available and `EVIDENCE` set to the absolute path of this archive’s `evidence` directory.

[Sealed strict and controlled replay receipts](alpine_123_9105_H_cap_shift/receipts.tar.gz) · [Earlier G stock profile](alpine_123_9105_inboard_cap_profile.md) · [Independent H stock profile](alpine_123_9105_H_stock_profile.md)
