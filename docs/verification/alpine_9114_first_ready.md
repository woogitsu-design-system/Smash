# Quarter-turn Customs at first settled READY

The fixed arm is left and the 90° arm is right. Both frames used the same frozen opening aim and stock Alpine camera. Only the exposed jar `p01` was removed in either arm. The long crate shows its broad face on the left. After the turn it shows its narrow end and the rear orange jar `p03` sits in the open foreground. The turquoise rim and white chevrons identify the turned arm. [Native reveal comparison](alpine_9114_quarter_turn_customs.md)

![Fixed and 90-degree Quarter-turn Customs after one shared opening aim](../screenshots/gameplay/alpine_9114_first_ready.png)

| Arm | READY / pre-draw / post-draw physics tick | Logical `p03` XYZ in metres, rounded | Projected `p03` center in the full-size frame |
| --- | --- | --- | --- |
| Fixed | 135 / 135 / 135 | (−0.70, 0.97, −0.43) | (168.2, 559.7) px |
| 90° | 166 / 166 / 166 | (−0.43, 0.97, +0.70) | (196.9, 604.0) px |

Each draw began and ended on its arm’s first settled READY physics tick. Both frames match the native receipts for tick, removal roster, turn events and the binary32 position of `p03`. The two rendered camera positions, orientations and fields of view match. The images stop after one shot. In the separate native reveal, the same second aim first reported the long crate in the fixed arm and the newly exposed jar in the turned arm. [Native reveal comparison](alpine_9114_quarter_turn_customs.md)

## Capture scope

Godot Forward Mobile drew both 540 × 960 frames at fixed 60 FPS using a private full-scene LevelSim SubViewport. The sheet uses two uncropped 270 × 480 tiles. This SubViewport draws the HUD larger than the stock root viewport used for the earlier opening sheets. Both images still show `1/5` and seven rounds. The upper HUD is clipped at the right edge, which hides the pause button. [Earlier opening views](alpine_opening_visual_review.md) · [Authored opening views](alpine_authored_opening_visual_review.md) · [Earlier turntable views](alpine_turntable_9100.md)

The fixed render exited zero. The first verifier compared JSON decimals at different print precision and stopped before the turned launch. Comparing their binary32 words confirmed the same position. The corrected verifier accepted the existing fixed frame and ran the unstarted turned arm once with the frozen observer. Both arm processes exited zero. The launcher removed the private fixture and rechecked all 1,146 scoped Git blobs. [Capture receipt](alpine_9114_first_ready/capture-receipt.json)
