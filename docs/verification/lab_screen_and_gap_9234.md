# Screen and Gap 9234 · fixed rear aim

The unindexed Alpine fixture has three grounded eligible products and a two-credit goal. The front bottle p01 screens the rear jar p02. The side can p03 remains available as a spare. Static validation passed. The fixed rear word `bf1615553f81605cbeb0ea9e` and the live muzzle and velocity words matched in both fresh Full worlds.

| Arm and shot | First reported contact | New credit | Boundary |
| --- | --- | --- | --- |
| Fresh board, rear aim | p01 at +9 ticks | p01 destroyed | READY 1/2 with three rounds |
| Separate world, dedicated screen aim | p01 at +10 ticks | p01 destroyed | READY 1/2 with three rounds |
| Same reveal world, original rear aim | p02 at +14 ticks | p02 destroyed | VICTORY 2/2, 3★, two rounds left |

The rear shot on the fresh board displaced p02 by 306.535 mm and left it live, undamaged and uncredited. The dedicated screen shot separately cleared p01's active collider. P02 and p03 remained live, undamaged and uncredited, with zero observed position and angle drift through READY. All five fixed stock camera rays switched from p01 to p02. The center p02 hit lay 4.645 mm from the frozen aim. The final shot credited only p02 and left p03 intact.

This headless Godot 4.6 stable run measured the same literal rear input on either side of the screen state. The blocked control deliberately used the already frozen world aim, while its live stock camera rays still selected p01. Physical-device touch and rendered readability remain unmeasured. [Exact inputs, live rays, raw callbacks and offline readback](lab_screen_and_gap_9234/full-receipts.tar.gz)

## The same two arms in Lite

All three fixed launch words and vectors, first contact IDs, sole destroyed credit IDs and relative contact and credit ticks matched across modes. The blocked control again called p01 first. It left p02 live and uncredited with 306.538 mm of displacement, compared with 306.535 mm in Full.

In both modes the reveal shot cleared p01's active collider while the other products stayed untouched. Five fixed rays then selected p02. The same rear word reported p02 first and won 2/2 with three stars and two rounds left, preserving p03. The final boundary arrived 62 ticks after the last launch in Lite and 149 in Full. The preceding two measured boundary intervals matched. [Exact Lite shots, live rays and comparative receipts](lab_screen_and_gap_9234/lite-transfer-receipts.tar.gz)

## The reveal in two Mobile portraits on Linux

The original uncropped 540×960 Forward Mobile frames show the opening at 0/2 with four rounds and the reveal at 1/2 with three. At opening, the dark bottle covers part of the rear jar. After one stock Normal shot, the jar's lid and front are exposed, with bottle fragments still visible nearby. The side can remained in place. The HUD passed the checked clipping and overlap bounds in both frames.

The screen shot matched the measured p01 first contact and sole destruction credit. The jar and can stayed at their opening poses. All five fixed stock rays switched from p01 to p02, with the center hit 0.005 mm from the frozen rear word. In the collider projection, subtracting the nearer bottle leaves 27.78% of the jar hull before the shot and the complete hull afterward. The run ended at reveal READY before the rear shot. The captures used Linux Xvfb with software Vulkan. Handset touch and performance remain unmeasured. [Two uncropped frames, fixed rays and raw renderer receipts](lab_screen_and_gap_9234/mobile-portraits-receipts.tar.gz)
