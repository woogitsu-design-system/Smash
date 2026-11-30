# Stepped turntable lab

Fixture 9200 runs on the Alpine table with a 90° positive world-Y step, two separated glass bottles, and two standard shots. Both bottles must leave the table. The fixture lives under `tests/gameplay/levels` and has no campaign index entry.

The fast regression fires at world position (−0.66, 1.11, 0.18), then (−0.22, 1.11, −0.61). Both the lite simulation and the full Alpine scene win 3★ on shot two with base energy 1.0, zero bonus shots and no booster. The second target is the rotated position of the surviving bottle. A fresh solver branch restored after shot one can replay the same win or miss its last shot and lose.

The 51 checks cover the optional schema, resolution before rotation, touch and scripted input lock, intermediate and final angles, the fixed platform anchor, and rotation of both the position and orientation of the survivor (3 mm position tolerance). Terminal shots produce no new angle updates. Two additional branches within those checks simulate a verdict while a product is airborne beyond the rim. It keeps falling during the turn and resolves directly to victory or protected-item defeat with a shot still available.

A Linux full-scene regression interrupts the normal 90° turn at 45° with an application-pause notification. The ring and surviving bottle held their pose for 60 physics ticks after the synthetic background notification and five more ticks after the synthetic foreground notification. Emitting the HUD Resume button’s pressed signal closed the pause panel and completed the turn. The survivor reached the same position as in the uninterrupted run (0.000 mm measured difference), and the original second shot removed the last bottle for three stars.

The same fixture with a 45° step wins in two shots in both scene modes. The first shot at (0.61, 1.11, −0.22) removes the right bottle. The left bottle moves to the 45° lane, where a shot at (−0.339416, 1.11, 0.593970) finishes the level. The full-scene ring matches the 45° rotation.

A full-scene branch uses one bonus shot to exercise consecutive turns. It restores the ring at 90° after the first hit. A second-shot miss leaves one shot available, carries the surviving bottle another 90°, and advances the reported angle monotonically to 180°. The ring ends at the same 180° orientation.

Both independent beam searches (lite and full scene) found the reverse order in 30 simulated candidates each. Shooting (0.61, 1.11, −0.22) then (0.18, 1.11, 0.66) removed 2/2 for 3★.

## Reproduction

Use Godot 4.6 stable with the project's 60 Hz Jolt settings. From the checkout:

```sh
bash tools/sandbox.sh turn-lab import
godot --headless --path /tmp/ssbox/turn-lab --fixed-fps 60 -s res://tests/gameplay/test_turntable.gd
godot --headless --path /tmp/ssbox/turn-lab --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 9200 9200
SOLVE_REAL=1 godot --headless --path /tmp/ssbox/turn-lab --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 9200 9200
```
