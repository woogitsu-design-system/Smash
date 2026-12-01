# Exact two-shot quota witness on Alpine 123/9105 D

A fresh lite replay reproduced the stock depth-two witness at [4,9]. The archived crate opener removed four counted pieces. Shot two removed five more across the left and center masts, leaving p10 as the sole counted survivor. This independently reproduces the crossing of the fixture’s computed quota nine on shot two, which caused the original F6 rejection. [Original profile](alpine_123_9105_flank_support.md) · [Exact receipts](alpine_123_9105_flank_depth_two/receipts.tar.gz)

The replay used exact fixture D, SHA-256 47c31cf9cc56cfd52ca1cc46a37a12447863b8d2412a3257526486d0bdb482ac, source ec56f6908f27e8db91ddd49a9ce0fc4738c66b66 and Godot 4.6.stable.official.89cea1439 with Jolt at fixed 60 FPS. The stock lite profile controls gave six rounds and an effective ten-removal goal. Both exact aims fired normal projectiles. The world finished READY with four rounds remaining.

| Shot | Exact little-endian XYZ | First reported product | Newly credited by authored support group | Total |
| --- | --- | --- | --- | ---: |
| 1 | 62d0c43d8094893f25932bbf | p10 | p01: p01; p03: p03; p06: p06, p09 | 4 |
| 2 | 8658a0bd8230733fae41013f | No product ID returned by the first-contact callback | p01: p04, p07; p02: p02, p05, p08 | 9 |

Shot one agrees with the separately archived one-shot observation on first reported product and all four credit IDs. Shot two agrees with the stock depth-two survivor readback. Its separate projectile contact list reports p07, p02, p10 and p17 during the shot. The observer provides no per-shot frame stamps. These lists and the settled credit groups leave the intervening collision sequence unobserved. All counted events reported removal without destruction.

The prior strict stability receipts and stock profile are bound by the frozen input archive. This follow-up ran one fresh two-aim process. The process exited zero and emitted the engine’s resource diagnostics at shutdown. The launcher verified the exact fixture and observer before and after the trial, rechecked all 1,147 source blobs and removed both the scoped project and its temporary stage state. The archive preserves the exact input freeze, native output, readback and cleanup.

For offline verification, extract receipts.tar.gz and run sha256sum -c RECEIPT_SHA256SUMS. Extract depth-two-freeze.tar.gz from the receipt bundle and check its SHA256SUMS. Run PYTHONDONTWRITEBYTECODE=1 python freeze_depth2.py --log "$RECEIPTS/depth-two.log" from the extracted freeze and compare its output to readback.json.

The same two exact aims gave `[1,4]` after shifting the center mast. The independent stock search on that fixture reached quota nine on shot two through different aims. [Center-spacing comparison](alpine_123_9105_center_spacing.md) · [Independent profile](alpine_123_9105_center_spacing_profile.md)
