# Picket Bypass 9111 stock finish

The exact three-shot full-scene replay earned three stars with cumulative credits [3,4,5]. The protected jar p01 and the unused guarded can p07 were live, uncredited and undamaged at victory. Both had exactly the same final poses as at the measured f185 checkpoint. [Receipts](alpine_9111_picket_bypass_finish/receipts.tar.gz)

The earlier trial stopped at f185 after p01 moved 312.78 mm and p07 moved 203.31 mm, exceeding its right-pair pose limits. This separately frozen proof began from a fresh scene and used the authored stock objective. It had to reproduce the complete f23 start, then the f90 and f185 READY states before the next respective launches. Both checkpoints matched, including body positions, rotations, damage, full counted and gone masks, first reports, and ordered credits. The comparison omitted only process-specific projectile IDs. [Earlier pose-gate trial](alpine_9111_picket_bypass_continuation.md)

| Shot | Frozen binary32 world XYZ, big endian | First report | New credits and result |
| --- | --- | --- | --- |
| Original left opening | `bf0f5c29 3f846a7f 3eb851ec` | p02 at f34 | p04,p05,p03 in recorded order, READY 3/5 at f90 |
| p02 right-front face | `3b893928 3f846a29 3f407ada` | p02 at f100 | p02, READY 4/5 at f185 |
| p06 center | `b3c70bc6 3f846a7e bf3ae145` | p06 at f200 | p06 at f237, VICTORY 5/5 with 3★ at f323 |

Every credit carried `destroyed=false`. The third launch was f186, immediately after the matched second READY. The jar's protection latch stayed clear and the observer recorded no protected-loss signal. This fixed proof shows one route through the left crescent that leaves the guarded can live. The earlier separate guard-side shot first reported the jar and moved it while earning the right-side credit. [Opening and guard-side results](alpine_9111_picket_bypass.md)

The single stock full-scene observer used normal balls, HUD off, Godot 4.6 at fixed 60 FPS and source `ec56f6908f27e8db91ddd49a9ce0fc4738c66b66`. Import and playback exited zero. The observer log retains standard resource notices at shutdown. The runner removed the fixture and private project after verifying all 1,148 scoped source blobs again. Archive SHA-256 `83df01e66f2db9893d313debfd7f6c17f6edf573f467a2a8e0ca46940174fac8`. Extract and run `sha256sum -c RECEIPT-SHA256SUMS` and `python3 -B readback.py | cmp - readback.json` for the standalone result. [Portable archive](alpine_9111_picket_bypass_finish/receipts.tar.gz)

An independent stock fixed-aim replay reproduced `[3,4,5]` and the three-star win. [Guide and replay receipts](alpine_lab_play/receipts.tar.gz)

## Stock opening portrait

At READY tick 70 the root gameplay frame showed all five blue cans on the left, the marked red jar and the right-side spare. The shield covers part of the spare’s lid, with a silver edge and a blue strip visible to its right. The full 540 × 960 Forward Mobile frame showed the 0/5 goal, nine normal rounds and 26 visible 3D draw calls on Linux. [Capture and guide receipts](alpine_lab_play/receipts.tar.gz)

![Picket Bypass READY opening with the marked jar and the partially obscured spare](../screenshots/gameplay/alpine_9111_picket_bypass_opening.png)
