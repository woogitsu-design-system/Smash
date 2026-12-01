# Picket Bypass 9111 stopped at the opening identity gate

The fixed left aim cleared three cans while leaving the protected jar and guarded spare still. The gate required `p03` as the first contact. The projectile first reported front can `p02`, which stopped the safe sequence. The independent guard-side aim first reported the protected jar and cleared the spare. The jar moved over half a meter and remained alive. [Measured receipts](alpine_9111_picket_bypass/receipts.tar.gz)

The grounded crescent has five safe-side blue cans and a sixth beside the protected red jar. The authored quota is five. The exact fixture is `3f058bdf0a69034e0777c096f84b808a5a0e92cdd572e975dfa0509897531383`. It is a separate lab fixture from the earlier pedestal study. Both stock strict settles reported 0.00 mm displacement, 0.00° tilt, zero removal and zero damage. Both independent full-scene arms had the same READY state at frame 23 and fired one normal ball at frame 24. [Earlier Picket Release trial](alpine_9111_picket_release.md) · [Frozen fixture and aim proof](alpine_9111_picket_bypass/receipts.tar.gz)

| Frozen shot | Binary32 world XYZ, big endian | First reported product | Credits in event order | Settled result |
| --- | --- | --- | --- | --- |
| Left crescent, toward p03 | `bf0f5c29 3f846a7f 3eb851ec` | `p02` at +10 frames | `p04,p05,p03` | READY at frame 90, 3/5 |
| Right spare lid | `3f51d1c0 3fa26e98 bd709312` | Protected jar `p01` at +11 frames | `p07` | READY at frame 89, 1/5 |

All four credits carried `destroyed=false`. After the left shot `p01` and `p07` had identical poses to their starting poses and stayed undamaged. The uncredited `p02` remained live and moved 166.24 mm with a 36.17° rotation. The frozen gate required `p03` as the first report, both `p03,p04` credited, and allowed `p05` as the only extra. Its contact condition failed. After the right shot the jar moved 515.21 mm and rotated 52.14°. It stayed live and undamaged. No protected-loss signal or latch fired. The guarded can `p07` was gone and credited according to the tracker. [Native traces and gate readback](alpine_9111_picket_bypass/receipts.tar.gz)

The right shot was a fixed scripted world point derived from a projected 540 × 960 pixel. Both arms used stock full Gameplay with HUD off. The credited rosters and reported first contacts describe the two actual shots. A left-side finish with the guarded spare still live, phone input, and the intervening collision sequences remain unmeasured.

Source `ec56f6908f27e8db91ddd49a9ce0fc4738c66b66`, official Godot 4.6 and fixed 60 FPS were used throughout. Import, both stability windows and both gameplay processes exited zero. The gameplay logs retain standard object/resource shutdown diagnostics. The runner removed the fixture, rechecked all 1,148 scoped source blobs, and released the private project and transient state. Archive SHA-256 `fc2a26c13e696c7931d1563f9d847d5d64dfb0de0812d01a78fc10c919ff1600`. [Offline readback and exact transport](alpine_9111_picket_bypass/receipts.tar.gz)

A fresh continuation reproduced the recorded first READY state and cleared the fourth left can. The right pair moved beyond the tolerance for the next shot. [Measured continuation](alpine_9111_picket_bypass_continuation.md)
