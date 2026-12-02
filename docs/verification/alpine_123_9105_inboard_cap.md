# The inboard blue can survived F’s exact third shot

The same three stock-witness aims removed `[5, 8, 9]` on F and `[5, 8, 8]` on G. The two replays credited the same products on shots one and two. The projectile reported contact with both the crate p10 and the blue can p08 on shot three in both replays. F credited p08 without destroying it. G retained p08 and p10 outside the gone mask and credited neither on shot three.

G moves just the detached can p08 along Z, from +0.460 m to +0.360 m. The change increases its authored deck clearance from 7.18 mm to 52.73 mm and preserves the support links, counting roster, authored goal, ammo and stars. Exact G SHA-256 is `9c84c1cc6129f732bbe20193be315c2f37dd4a9a09522980dd9e9941e4f62439`. Both G strict settle windows passed at 210 and 1,200 ticks, each with a maximum displacement of 1.76 mm, tilt of 0.05°, zero removals or damage, and READY.

| Shot | Little-endian float32 XYZ words | First reported product, both replays | Counted credits F | Counted credits G |
| --- | --- | --- | --- | --- |
| 1 | `02ad1ebf11c7cc3fe67f2bbf` | p09 | p01, p04, p06, p07, p09 | p01, p04, p06, p07, p09 |
| 2 | `6d3d60bc9999893fa5a12fbf` | p21 | p02, p03, p05 | p02, p03, p05 |
| 3 | `b9bd1e3f0bfe7f3f7e3b2bbf` | p10 | p08 | None |

Both replays fired all three normal shots in fresh lite processes under the all-ten goal and six-shot budget, finishing READY with three shots remaining. The contact lists match across the two replays. The observer records first-contact identity, reported projectile contacts, and removal events. The result passes the fixed comparison against F's prior stock witness. A separate stock search measured the first quota crossing on G.

The trial used stock source `a91689550c82dc328067a5d3e74663abe9dabf15`, Godot `4.6.stable.official.89cea1439` and fixed 60 FPS. Import and all four stages exited zero. The two replay logs include the engine’s ObjectDB and resource diagnostics at exit. The launcher removed the exact fixture and observer overlays, reverified all 1,148 pinned source blobs, removed the private project and 16 transient stage directories, and preserved the native log and result hashes.

For offline verification, extract this evidence archive and run `sha256sum -c RECEIPT_SHA256SUMS` from its root. Extract `G-native-freeze.tar.gz` into a separate directory and run `sha256sum -c SHA256SUMS` there. Then run `python -B g_trial.py readback --repo "$REPO" --receipts "$EVIDENCE"` from the sealed directory with `EVIDENCE` set to the absolute path of this archive’s `evidence` directory and the pinned Git object available.

[Sealed strict stability and fixed replay receipts](alpine_123_9105_inboard_cap/receipts.tar.gz) · [Earlier independent F stock profile](alpine_123_9105_detached_cap_profile.md) · [G stock search](alpine_123_9105_inboard_cap_profile.md)
