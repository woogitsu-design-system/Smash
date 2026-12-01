# Picket Bypass continuation reached 4/5 and stopped at the right-pair gate

The full-scene replay reproduced Picket Bypass's measured three-credit opening exactly. The fixed follow-up removed `p02` and left the finishing can `p06` undamaged at the same pose. The protected jar and guarded spare both moved beyond their declared tolerances, so the runner stopped with four of five credits and no third shot. [Measured receipts](alpine_9111_picket_bypass_continuation/receipts.tar.gz)

This was a new continuation of the observed READY checkpoint. In the original trial the same first aim reported `p02` where its planned gate required `p03`. This continuation bound the actual first report and contact point, the complete frame-23 start and frame-90 settled states, and the credited events at frames 82, 83 and 85. The replay reproduced each record with only the process-specific projectile ID omitted from the contact comparison. The original result remains a separate experiment. [Original Picket Bypass opening results](alpine_9111_picket_bypass.md)

| Step | Frozen binary32 world XYZ, big endian | Native result |
| --- | --- | --- |
| Original left opener | `bf0f5c29 3f846a7f 3eb851ec` | Launch f24, first report `p02` at f34, `p04,p05,p03` credited in that order, READY at f90 with 3/5 |
| `p02` right-front face | `3b893928 3f846a29 3f407ada` | Launch f91, first report `p02` at f100, `p02` credited at f142, READY at f185 with 4/5 |
| `p06` checkpoint center | `b3c70bc6 3f846a7e bf3ae145` | Gate blocked the shot |

All four credits carried `destroyed=false`. From the matched f90 checkpoint, the protected jar `p01` moved 312.78 mm and rotated 11.18°. The guarded spare `p07` moved 203.31 mm and rotated 48.96°. Both were live, undamaged and uncredited at f185. There was no protected-loss signal or latch, and the trial remained READY. Both bodies exceeded the frozen 10 mm and 2° limits. The measured first contact and credited events leave the intervening collision sequence unobserved. [Trace and gate readback](alpine_9111_picket_bypass_continuation/receipts.tar.gz)

The one fresh stock full-scene process used normal balls, HUD off, Godot 4.6 at fixed 60 FPS and source `ec56f6908f27e8db91ddd49a9ce0fc4738c66b66`. The import and observer exited zero. The observer log includes the usual resource notices at shutdown. The wrapper removed the fixture, reverified 1,148 scoped source blobs and released the project and transient state. Archive SHA-256 `ce1f682d336fe7b4628c9419e14198dd71837767da33b671bdc9c17712d40b21`. [Portable archive and offline readback](alpine_9111_picket_bypass_continuation/receipts.tar.gz)

A separate stock-goal replay reproduced both READY checkpoints, fired the frozen p06 aim, and earned three stars with the right pair alive and uncredited. [Completed stock route](alpine_9111_picket_bypass_finish.md)
