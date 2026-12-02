# Second Shift levels 126–130

These five layouts continue the existing Candy Works chapter. The chapter range is 121–130. Its previous finale at 125 now leads to 126, and a save capped at the old endpoint resumes there.

## Goals and replay results

All five layouts passed the strict 210- and 1,200-tick windows. The listed fixed sequences replayed independently at three stars in both modes with the stock base cannon. The full scenes used the existing Candy Works environment.

| Level | Layout and goal | Strict displacement | Lite credits | Full-scene credits |
|---|---|---:|---|---|
| 126 Packing Rail | Diagonal candy-cane rail and two offset sweets, clear 8 of 9 | 0.17 mm | 6, 8 | 5, 8 |
| 127 Gummy Courtyard | Low perimeter and a raised center, clear 2 of 3 gummy tubs | 0.10 mm | 2 | 1, 2 |
| 128 Jar Rack | Vertical left rack and separate lower targets, clear 3 of 4 fragile jars | 0.03 mm | 2, 4 | 2, 3 |
| 129 Counter Carom | Low angled guide, clear all 4 sweets, Bounce on shot two | 0.00 mm | 3, 4 | 2, 3, 4 |
| 130 Dispatch Hall | High packing stack and lower side bays, clear 15 of 17 | 1.36 mm | 8, 12, 15 | 6, 11, 14, 15 |

## Quota calibration

The initial full replays of all five candidates finished in two shots. At quota 3, the 129 lite route took one shot and never reached the scheduled Bounce. At quota 11, the 130 full replay reached its goal at [6,11], short of the desired longer milestone route. The calibration changed only the required counts to 4 and 15, respectively. Both full routes repeated the exact first two aim values and credited the same counts. Counter Carom required one additional shot and Dispatch Hall needed two. The 129 replay reaches the scheduled projectile. These counts leave its contact sequence and the contribution of Bounce unmeasured. [Initial batch](candy_second_shift_126_130/initial-receipts.tar.gz) · [Exact quota comparison](candy_second_shift_126_130/quota-receipts.tar.gz)

Both batches used stock Godot 4.6 stable in private Linux projects and verified the 1,159 scoped files before and after. All 31 initial and all 13 calibration stage processes exited zero. Jolt job-capacity warnings appear in the initial lite searches of 126, 128, 129 and 130 and in the revised search logs for 129 and 130. Separate replays reproduced the results. [Recorded lite solutions](../../tests/gameplay/solutions.json) · [Full-scene aims](../../tests/gameplay/candy_second_shift_real)

## Campaign integration

The stock unit and menu suites verified the extended chapter and saved progression. All 130 stored lite routes replayed at three stars with zero stale hashes or failures, and all five new full-scene routes reproduced their exact prefixes. The stock Play button routed an isolated completed-125 save to level 126 at READY with zero shots, 475 coins and 127 still locked. The router driver checked the private save and settings bytes before reporting success. The host readback corrected the expected success-marker spelling against the same native log. [Integration and Router receipts](candy_second_shift_126_130/integration.tar.gz)
