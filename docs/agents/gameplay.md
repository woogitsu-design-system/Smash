# Gameplay agent — status (work stopped early by the lead: usage limit)

**Honest summary:** the gameplay core is written, parses, and runs headless end-to-end (load → aim solve → shot →
resolve → verdict) through the real `Gameplay.tscn`. The layout tool, the stability test and the automated 3★ shot
search exist and work. **Only 3 of the 60 levels are authored** (1–3), one of them (level 2) currently fails the
stability test. No rendered screenshots were taken, the flow tests are not written, and nothing has been tried
against the real HUD/Cannon/VFX/Boardwalk scenes in a rendered run (they landed while I was working; the headless
solver did run against the real `Platform.tscn`). Nothing is committed.

## Architecture (`scripts/gameplay/`, all statically typed, no `@tool`)
| File | Role |
|---|---|
| `gameplay.gd` (`Gameplay`, root of `scenes/gameplay/Gameplay.tscn`) | Assembles everything at runtime with `ResourceLoader.exists()` + fallbacks; wires modules; fire pipeline; verdict; reward commit (once); pause; boosters; slow-mo/juice; HUD calls (all `has_method`-guarded); test API (`fire_at`, `get_snapshot`, `apply_snapshot`, `debug_fire`, `debug_aim`). `options` dict (`level_id`, `lite`, `energy_multiplier`, `bonus_shots`, `profile`, `hud`) is set before `add_child`. |
| `game_flow.gd` (`GameFlow`) | `LOADING→READY→AIMING→SHOT_IN_FLIGHT→RESOLVING→READY\|VICTORY\|DEFEAT`, transition table, pause as an overlay flag (state untouched → resumes to the previous state), `tick_resolving()` = 0.35 s settle / 4 s timeout / +2 s extension / 1.1 s linger after the goal is reached. Physics-time only. |
| `level_definition.gd`, `level_loader.gd`, `tower_builder.gd` | Validated JSON → immutable `LevelDefinition` → `ProductBody` nodes. Goal types `remove_count`, `remove_tagged` (`product_ids`/`tags`), `break_ice`, `remove_percent`; per-item `counts_for_goal`, `protected`, `cracked`, `break_impulse_scale`. |
| `product_catalog.gd` | Loads `data/products.json` v2 (tolerates v1). |
| `product_body.gd` (`ProductBody`) | RigidBody3D per product: collider by type, mass/friction/bounce, layers (1 world, 2 product, 4 projectile, 8 debris bit values), contact-impulse damage in `_integrate_forces` (impulses summed per collider, per-product `break_impulse`): `shatter` → break, `dent` → `Intact`/`Damaged` swap, `crumble` (ice) → crack first, break on the next solid hit or at ≥1.6× threshold. Emits deferred signals only. |
| `destruction_service.gd` | Shatter/dent handling, 40 pooled debris bodies (layer 4, collide with the static world only → never affect the puzzle), fade + recycle, `VFXPool.spawn_break`, `AudioService.play_break/impact`. |
| `goal_tracker.gd` | Unique ids; removed = destroyed, or centre of mass ≥0.15 below the top and (outside the radius or under the slab) for ≥0.25 s, or below `KILL_Y`; `final_update()` before a verdict; protected items → `protect_failed`. |
| `star_evaluator.gd`, `combo_tracker.gd` | Stars from shots used; removal chains (0.9 s window) → `HUD.show_combo`, ≥5 → `show_message("MEGA_SMASH")`. |
| `ballistics.gd`, `aim_controller.gd`, `trajectory_guide.gd` | Fixed-speed ballistic solve (speed = `base_speed × sqrt(energy)`), reach clamp, camera raycast → collider hit or vertical plane z=0, touch-first `_unhandled_input` (second finger / right click / cancelled touch / focus loss / release over the cannon zone = cancel, no ammo), dotted guide + reticle from the same math. Launch geometry is data-driven (`data/projectile.json` → `launch.pivot`, `barrel_length`) so proofs do not depend on the cannon mesh. |
| `projectile.gd`, `projectile_factory.gd` | Ball RigidBody3D (0.45 kg, CCD, 15 m/s), variants `heavy`/`burst`/`bounce` from `data/projectile.json`; `spawn()` returns null on failure → ammo is decremented only on a real spawn. |
| `camera_rig.gd` | Framing from `Arena` adapted to aspect (9:16, tall phones, tablets) and tower height; recoil, shake, win nudge (real-time, unaffected by slow-mo). `compute_framing()` / `project_point()` are pure and testable. |
| `fallback_world.gd`, `fallback_cannon.gd`, `fallback_hud.gd` | Primitive stand-ins with the same APIs. |

Pause uses `PhysicsServer3D.set_active(false)` (HUD keeps running) and is always re-enabled in `_exit_tree`/on navigation.
Slow-mo = `Engine.time_scale 0.35` for 0.8 s real time on the goal-completing hit (disabled in `lite`).

## Tools and tests
- `tools/gameplay/layout_tool.py` (`build` / `preview` / `check`) + `tools/gameplay/level_recipes.py`: hand-written layer
  recipes → exact resting positions (drop stacking, support checks, settle compensation) → `data/levels/level_XX.json`
  and `data/level_plan.json`. `preview` writes front/top PNGs to `/tmp/ss_layout`.
- `tests/gameplay/support/level_sim.gd`: runs lite `Gameplay` instances, each in a SubViewport with its own World3D
  (fresh Jolt space → verified bit-identical repeats, many sims in parallel).
- `tests/gameplay/test_stability.gd` (CI-fast) and `tests/gameplay/slow_solvability.gd` + `support/solver.gd`
  (beam search, every kept state and the answer are exact from-scratch replays).
- Run: `tools/sandbox.sh gameplay import` then
  `godot --headless --path /tmp/ssbox/gameplay --fixed-fps 60 -s res://tests/gameplay/test_stability.gd`
  (`--fixed-fps 60` makes it run faster than real time).

## Real test output (last run)
```
PASS level 01 stability: 12 objects, 3.5 s, max move h=19.0 mm v=5.6 mm, max tilt 0.71 deg
FAIL level 02 stability: 14 objects, 3.5 s, max move h=42.7 mm v=19.6 mm, max tilt 1.11 deg  worst=p14(cookie_pack)
PASS level 03 stability: 16 objects, 3.5 s, max move h=13.5 mm v=9.4 mm, max tilt 0.61 deg
PASS level 01 3★ in 1 shot(s) (limit 2, 9/8 removed, 62 sims): (-0.42, 1.07, -0.00)
PASS level 02 3★ in 1 shot(s) (limit 3, 11/11 removed, 72 sims): (0.47, 1.44, 0.01)
PASS level 03 3★ in 1 shot(s) (limit 3, 13/12 removed, 83 sims): (0.25, 1.44, 0.00)
```
Not run: flow tests, CI runner (`tools/ci/run_tests.sh`), any rendered screenshot, 19.5:9 / tablet framing checks.

## Findings worth knowing
- Jolt's reported contact impulse is a two-body estimate: resting stacks report ≤ ~0.4 N·s even under 10 kg, a solid
  ball hit ≈ 5 N·s, so the catalogue thresholds (glass 3–3.5, ice 4.5) work without load compensation.
- Stacks sink ≈ 2.2 mm per contact (1.1 mm on the table); the layout tool pre-compensates.
- Towers **creep sideways on ice** (friction 0.12): 13–19 mm in 3.5 s on passing levels, 43 mm on level 2. This is the
  main open physics problem (see TODO 1).
- Tall single-depth towers topple completely: the solver wins levels 1–3 in one shot, so difficulty must come from
  structure (heavy crates, squat/2-deep bases, split towers, high required fraction).

## Ordered TODO for the next agent
1. **Stability/creep**: find why stacks drift (start bodies asleep is allowed by the brief; or ask the lead for Jolt
   project settings; or ask products for ice friction ≥ 0.2). Fix level 2. Keep the 2 cm / 2° criterion.
2. Render `Gameplay.tscn` (`tools/sandbox.sh gameplay shot …`, `SHOT_CALL=debug_aim` / `debug_fire`) with the real
   HUD/Cannon/VFX/Boardwalk; fix integration and framing at 540x960, 540x1170, 768x1024. Save to
   `docs/screenshots/gameplay/` (before shot / impact / after collapse).
3. Write `tests/gameplay/test_flow.gd` (HUD click doesn't shoot, cancel keeps ammo, ammo only on spawn, last shot can
   win, pause/resume, retry resets, counted once, reward committed once — use `options.profile` as a counting stub).
4. Author levels 4–20 (boardwalk), then 21–40 (harbor), 41–60 (alpine) in `level_recipes.py`; `layout_tool.py build`;
   run stability + solver per batch (4 processes in parallel by id range). Policy used so far: 3★ limit ≈ solver best + 1.
5. Record solutions: merge `/tmp/ss_solve/solution_XX.json` into `docs/agents/gameplay_solutions.md` and add a fast
   `test_solutions_replay.gd` that replays them (the search itself stays `slow_*`).
6. Solver throughput: replace fixed batches with a rolling pool (finished sims currently idle until the batch ends).
7. Verify on a rendered run: boosters via `HUD.booster_selected`, slow-mo + nudge, `LAST_SHOT`, celebration, back
   button (check it does not double-handle with the ui agent's Router), `AudioService` pause.
8. Remove the legacy `data/level_01.json` reference path once the lead agrees (loader prefers `data/levels/`).

## Requests filed
`docs/requests/gameplay-to-cannon.md` (launch pivot/muzzle distance, no cannon colliders, flat platform collider).
