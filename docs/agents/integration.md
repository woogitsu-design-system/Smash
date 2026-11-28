# integration agent — status (kept up to date after every step)

## Done
- Step 1: `scenes/boot/Bootstrap.tscn` + `scripts/ui/bootstrap.gd` (splash with UIKit/Baloo2, then
  `Router.go_to_map()` if MainMenu exists, else `Router.play_level(highest unlocked, clamped to authored levels)`). Imports clean.
- Step 2 (rendered OK with real HUD/Cannon/Platform/Ball, VFX+audio stubs): `FallbackWorld` sunny sky / warm ambient / wooden plank deck / sea + railing;
  `ProductBody.make_primitive_visual()` tinted primitives with accents; launch geometry now read from the real cannon
  (`Gameplay._check_cannon_geometry`, also in lite mode) and `data/projectile.json` launch = pivot (0, 0.985, 3.6), muzzle 0.62.

- Step 3: real renders (Mobile renderer, lavapipe, 540x960, --fixed-fps 60) in `docs/screenshots/integration/`:
  `level01_1_before.png`, `level01_2_impact.png` (0.3 s after `debug_fire`), `level01_3_after.png` (3 s after, 8/8).
  Camera kept higher for short towers (`camera_rig.gd` compute_framing: pos.y -0.06·s instead of -0.32·s) so the
  cannon no longer hides the table rim. HUD does not cover the tower.
  Render cmd: `SHOT_CALL=debug_fire SHOT_EXTRA=18,/abs/out2.png tools/sandbox.sh integration render --fixed-fps 60 --resolution 540x960 -s res://tools/shot.gd -- res://scenes/gameplay/Gameplay.tscn /abs/out1.png 60`

- Step 4 stability FIXED (bodies stay awake/dynamic, test untouched):
  `project.godot` `[physics] jolt_physics_3d/simulation/velocity_steps=24, position_steps=4`;
  `tools/gameplay/layout_tool.py` SINK_ON_TABLE / SINK_PER_LAYER = 0 (spawn in exact contact) and levels 1–3 rebuilt.
  Result: L1 h=5.9 mm, L2 h=1.8 mm, L3 h=3.7 mm (limit 20 mm), tilt <= 0.19 deg.

- Step 5: CI runner green (see output below), `--import` log has 0 `ERROR` / `SCRIPT ERROR` / `Parse Error` lines.
  New `tests/integration/test_playable.gd` (headless, real HUD/cannon/platform, pointer input: pause tap does not
  shoot, cancel keeps ammo, one release = one shot, ball spawns at the real muzzle, shot resolves).
- `RUN_SLOW=1` solvability re-run after the geometry/solver/level changes: levels 1–3 still 3★ in 1 shot.
- Boot verified by a real run of the main scene: `boot_1_splash.png` → `boot_2_level.png` (Gameplay, level 1).

## In progress
- nothing.

## Real test output (last run)
```
==== test summary ====
PASS  tests/unit/run_all.gd
PASS  tests/cannon/test_cannon.gd
PASS  tests/gameplay/test_stability.gd
PASS  tests/integration/test_playable.gd

PASS level 01 stability: 12 objects, 3.5 s, max move h=5.9 mm v=1.7 mm, max tilt 0.19 deg, removed=0 damaged=0 state=READY
PASS level 02 stability: 14 objects, 3.5 s, max move h=1.8 mm v=2.3 mm, max tilt 0.08 deg, removed=0 damaged=0 state=READY
PASS level 03 stability: 16 objects, 3.5 s, max move h=3.7 mm v=2.4 mm, max tilt 0.18 deg, removed=0 damaged=0 state=READY
PASS level 01 3★ in 1 shot(s) (limit 2, 8/8 removed, 62 sims, 6.1s): (-0.42, 0.91, -0.00)
PASS level 02 3★ in 1 shot(s) (limit 3, 12/11 removed, 72 sims, 8.9s): (-0.32, 1.01, 0.00)
PASS level 03 3★ in 1 shot(s) (limit 3, 14/12 removed, 82 sims, 12.2s): (0.50, 1.57, -0.00)
```

## Remaining issues / next
- Only levels 1–3 exist; all are won in ONE shot (too easy) — level design needed (gameplay TODO 4).
- No MainMenu/map: after a win, "Next" works up to level 3, "Map" only shows the Router toast.
- Environment, product art, VFX and audio are still fallbacks/stubs (silent game, no particles).
- Cannon is large in frame and covers the table pedestal (cannon TODO 2); the ammo pill overlaps its left wheel.
- Framing only checked at 540x960 (not 540x1170 / 768x1024). Headless test window is 1920x1920, not portrait.
- Victory/defeat cards with the real HUD inside Gameplay were not rendered (state VICTORY is reached in the test).
- `-s` test scripts must not reference `GameHUD` statically (hud.gd uses the `Settings` autoload identifier, which
  does not exist yet when a `-s` script compiles).
- Import prints "Missing .uid file" warnings for every script (no `.uid` files in the repo) — harmless.
- `project.godot` (lead-owned) was edited: two Jolt solver lines under `[physics]`.

### Step 4 diagnosis notes
- Not "creep on ice": per-tick log shows the whole stack SINKING 9–17 mm in the first 10 ticks (light 0.25 kg cartons
  under ~4.4 kg, mass ratio ~17:1) and shearing sideways layer by layer while it settles, then sleeping at ~t=100.
  = Jolt velocity solver not converging at the default 10 velocity / 2 position steps.
- Sandbox experiment (`[physics] jolt_physics_3d/simulation/velocity_steps=20, position_steps=4`): L1 h=13.1 mm,
  L2 h=9.4 mm, L3 h=3.7 mm → all PASS. Smaller penetration_slop alone makes it worse; position_steps 8 / baumgarte 0.1 change nothing.
- The remaining shear came from the authored 1.1–2.2 mm pre-penetration per contact (tuned to the old, unconverged
  solver). Exact contact + 24 steps: L1 5.9 / L2 1.8 / L3 3.7 mm; 32 steps: 3.2 / 1.2 / 4.0 mm (not needed).
- Friction combine (min → 0.12 on ice), sleep thresholds, product sizes and resting y were checked and are NOT the cause.
