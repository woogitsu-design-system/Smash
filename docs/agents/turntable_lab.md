# Stepped turntable lab

Fixture 9200 runs on the Alpine table with a 90° positive world-Y step, two separated glass bottles, and two standard shots. Both bottles must leave the table. The fixture lives under `tests/gameplay/levels` and has no campaign index entry.

The fast regression fires at world position (−0.66, 1.11, 0.18), then (−0.22, 1.11, −0.61). Both the lite simulation and the full Alpine scene win 3★ on shot two with base energy 1.0, zero bonus shots and no booster. The second target is the rotated position of the surviving bottle. A fresh solver branch restored after shot one can replay the same win or miss its last shot and lose.

The regression suite covers the optional schema, resolution before rotation, touch and scripted input lock, intermediate and final angles, the fixed platform anchor, and rotation of both the position and orientation of the survivor (3 mm position tolerance). Terminal shots produce no new angle updates. Two additional branches within those checks simulate a verdict while a product is airborne beyond the rim. It keeps falling during the turn and resolves directly to victory or protected-item defeat with a shot still available.

The full-scene regression pauses both the 90° and 45° turns halfway, at 45° and 22.5° respectively. It checks the ring and surviving bottle on every sampled tick after synthetic application notifications, for 60 physics ticks in the background and five after returning to the foreground. Aiming and firing stay locked with the pause panel open. The test emits the HUD Resume button’s pressed signal and sends synthetic touch events through the gameplay viewport. Touch aiming stays locked until the turn finishes. In the 45° case, a touch starts during the resumed turn and stays held until READY. Its normal release sends no fire request, creates no projectile and leaves one shot available. At READY, a press starts aiming and a canceled release returns to READY with the second shot still available and no projectile. The resumed pose approximately matches the uninterrupted route. The resumed 90° scene uses the same scripted second shot.

After the 45° turn, a touch at the projected position of the surviving bottle enters AIMING. A synthetic application pause cancels that aim once. The test checks the ring, bottle, ammo and removal count over five physics ticks after the pause and five after the foreground notification. After Resume, releasing the original touch through the viewport leaves the game READY with one shot available and no fire request or projectile. A new touch fires the remaining shot. Both scenes remove the last bottle and win three stars after one turn.

In the earlier Linux full-scene measurements, the 90° run returned to the uninterrupted survivor position with a measured difference of 0.000 mm. The separate 45° probe paused at 22.500002° and recorded component-for-component equality of the ring and survivor transforms at all 60 background and five foreground samples. Both transforms also matched the independent uninterrupted control at READY. Both 45° routes fired two shots, removed both bottles and won three stars after one turn.

The shot-two grant regression sets `ball_sequence` to `{"2":"heavy"}` on a private copy of level 9200. The same two aim points above remove one bottle per shot and win 3★ in lite and full scenes, both with and without the grant. After the first turn the live HUD shows 1 shot, 1/2 bottles and the heavy-ball icon. A restored READY branch fires a heavy projectile of mass 1.35 (ordinary control 0.45), even with an owned bounce booster selected. The selection and inventory survive firing the free ball.

The full-scene regression restores the READY snapshot into a fresh scene with its HUD enabled. The ammo label reads 1, the goal label reads 1/2 and the next-ball icon shows the grant. Before the counter refresh, the same test observed 2 shots and 0/2 despite the correct restored game state. Gameplay snapshots currently support solver and lab branches. Application pause and resume follow the separate notification flow described above.

The same fixture with a 45° step wins in two shots in both scene modes. The first shot at (0.61, 1.11, −0.22) removes the right bottle. The left bottle moves to the 45° lane, where a shot at (−0.339416, 1.11, 0.593970) finishes the level. The full-scene ring matches the 45° rotation.

A fresh full scene restores the 45° READY snapshot with the ring and surviving bottle in their post-turn poses, one shot available and one counted removal. The same second shot wins 3★ without another turn.

A full-scene branch uses one bonus shot to exercise consecutive turns. It restores the ring at 90° after the first hit. A second-shot miss leaves one shot available, carries the surviving bottle another 90°, and advances the reported angle monotonically to 180°. The ring ends at the same 180° orientation.

A second full-scene branch restores a 45° READY snapshot with two shots available, using the same bonus shot. A deliberate miss at (1.9, 4.4, 0.0) preserves one counted removal and carries the ring and surviving bottle to 90°. The third shot at (0.18, 1.11, 0.66) wins 1★ without another turn.

Both independent beam searches (lite and full scene) found the reverse order in 30 simulated candidates each. Shooting (0.61, 1.11, −0.22) then (0.18, 1.11, 0.66) removed 2/2 for 3★.

## Second touch on the HUD

In the full 9200 scene, the stock control kept aiming when a second finger landed on the Pause button. The button consumed that touch before the aim controller saw it. The fixed controller tracks pressed touch indices before GUI dispatch. Aim start, drag and release stay in the unhandled input path.

The same synthetic touch sequence failed three checks on stock and passed all 115 checks on the fixed controller. Both release orders returned to READY with the starting ammo. A touch already held on the HUD blocked a second finger from aiming. Emulated mouse Pause and Back still worked. A fresh one-finger gesture fired exactly one Normal shot.

The shared solution fingerprint covers the whole aim controller script. With the original solution file in place, all 140 recorded lite routes replayed to three stars and consumed exactly their 709 stored aims. The replay reported the previously observed Jolt job-capacity warning and two shutdown diagnostics. After verifying the replays, the hash update changed only each level hash and the shared code fingerprint. The Linux tests used the full HUD for touch checks and the lite scene for campaign replays.

Verify archive SHA-256 `6e188085791e6968bc15c3d7749797f2905b8475848f2b10e6e5a3559942670c`, then run `sha256sum -c SHA256SUMS` and `python3 -B verify_receipts.py` from a fresh extraction. [Focused test and campaign replay receipts](../verification/hud_second_touch/receipts.tar.gz)

## Live protection marker

A private 9200 branch marks the right bottle as protected and sets a removal quota of one. One ordinary miss starts an unpaused 90° turn. The stock HUD marker follows the surviving bottle through 29 intermediate samples and returns to READY with one shot left. Horizontal projection error was zero logical pixels at every sample. [Native HUD tracking and exact receipts](../verification/alpine_9200_rotating_protection_hud.md)

## A 28-product Alpine layout

A separate study fitted the static, calibrated Alpine lab level 9100 with 45° and 90° steps. The same opening left 24 bodies on the table. Fresh lite and full-scene searches won each rotating variant in three shots, within the four-shot limit for three stars. The board grants nine shots in total. All four exact lines fell short when transferred to the other angle in the same mode. [Full results, fixture checksums and exact aim points](../verification/alpine_turntable_9100.md)

## Reproduction

Use Godot 4.6 stable with the project's 60 Hz Jolt settings. From the checkout:

```sh
bash tools/sandbox.sh turn-lab import
godot --headless --path /tmp/ssbox/turn-lab --fixed-fps 60 -s res://tests/gameplay/test_turntable.gd
godot --headless --path /tmp/ssbox/turn-lab --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 9200 9200
SOLVE_REAL=1 godot --headless --path /tmp/ssbox/turn-lab --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 9200 9200
```
