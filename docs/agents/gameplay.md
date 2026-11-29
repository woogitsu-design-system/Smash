# Gameplay agent — status

**Honest summary:** the gameplay core (see "Architecture") runs end-to-end with the real Boardwalk / Platform / Cannon / HUD /
products. **Levels 1–20 (Sunny Boardwalk) are authored**, all pass the no-shot stability test, and the automated solver
(base cannon, energy 1.0, no bonus shots, no boosters) wins every one of them with 3★ inside the thresholds — in
`threshold − 1` shots everywhere (level 1: exactly the threshold). Camera framing was re-tuned to the concept and
checked on real renders at 540x960, 540x1170 and 768x1024. Levels 21–60 (harbor, alpine) are **not** authored.
Real output of the last runs is at the bottom and in `docs/agents/gameplay_solutions.md`.

## IN PROGRESS — harbor pass (levels 21–40), interim notes
- `tools/gameplay/level_recipes.py`: recipes for 21–40 ("Harbor Festival") are in; every one builds without layout
  warnings and passes `test_stability.gd`. `required` / thresholds are still being calibrated with the solver.
- New: `tests/gameplay/test_flow.gd` (CI) — cancel, pause/resume, last shot wins/loses, reward once, retry, world
  selection (environment + fallback, platform skin, music). Passing.
- New: `tools/gameplay/contact_sheet.sh`; `check_levels.sh` takes `SS_BOX` / `SS_OUT` / `JOBS`.
- Findings so far (harbor): ice decks = whole tower in one shot; `wood_crate_long` decks (friction 0.65, 3.6 kg) and
  crate racks with niches give gradual removal curves; the b2/o3 profile over-estimates the real solver by 1–2 shots —
  calibrate with `SOLVE_BEAM=3 SOLVE_OFFSETS=5` profiles.

## What changed in this pass (levels agent)
1. **Debris warning** (`products-to-gameplay.md` #1): `destruction_service.gd::_spawn_debris` clears `mi.owner` before
   re-parenting a piece → no more "will make owner … inconsistent" lines.
2. **Framing** (`camera_rig.gd::compute_framing`): camera at `Arena.CAMERA_POS + (0, 0.45, 0.5)` (inside the ±0.5 m
   envelope), looking down ≈ 9°, vertical FOV 48.5° on 9:16 (+2.5°). On 9:16 the table is ≈ 60 % of the screen width,
   the cannon carriage ≈ 45 % (clear of the ammo pill), the cannon top sits at ≈ 70–74 % of the height and the tallest
   allowed tower (top y = 4.10) ends under the HUD pills. Tall phones widen the lens (`pow(k, 0.7)`, 19.5:9 → ≈ 55°)
   and push the tower top down to 15 % (notch + HUD); tablets come in 4 %. Short towers get a 5 % tighter lens.
   The old "move closer for short towers" logic is gone (it made the cannon fill 65 % of the width).
3. **Levels 1–3 reworked, 4–20 authored** (`tools/gameplay/level_recipes.py` → `data/levels/level_01..20.json`,
   `data/level_plan.json`).
4. **Tooling**: removal profile, parallel check script, lab options for the layout tool, exact solution log + replay.

## Level set (boardwalk 1–20)
`objects / goal / shots / 3★ / 2★ / solver shots` — full table with aim points: `docs/agents/gameplay_solutions.md`.

| L | Title | Mechanic | Obj | Goal | Shots | 3★/2★ | Solver |
|---:|---|---|---:|---|---:|---:|---:|
| 1 | First Stack | squat 3-box base, easy support | 12 | remove 9 | 6 | 2/4 | 2 |
| 2 | Double Trouble | two legs + bridged tiers | 14 | remove 12 | 7 | 3/5 | 2 |
| 3 | Rolling Cans | ice beams riding on lying cans (rollers) | 16 | remove 12 | 7 | 3/5 | 2 |
| 4 | Heavy Heart | heavy crate column in the centre | 18 | remove 15 | 8 | 4/6 | 3 |
| 5 | Cardboard Bridge | cookie-pack bridges between crate pillars | 20 | remove 16 | 8 | 4/6 | 3 |
| 6 | Thin Ice | upper storeys on two cracked ice pillars | 20 | remove 16 | 9 | 4/6 | 3 |
| 7 | Tipping Point | weight shift: tower balanced on one ice cube | 23 | remove 18 | 9 | 5/7 | 4 |
| 8 | Linked Up | two crate towers linked by beams | 24 | remove 20 | 10 | 5/8 | 4 |
| 9 | Red Jar Hunt | `remove_tagged` jam_red, jars in crate niches | 25 | 5 of 6 red jars | 10 | 5/8 | 4 |
| 10 | The Big One | milestone: tall tower, two-storey crate base | 28 | remove 24 | 12 | 6/9 | 5 |
| 11 | Ice Works | `break_ice` — tower ice + loose ice blocks | 25 | clear 9 ice | 9 | 4/6 | 3 |
| 12 | Frozen Bridge | `break_ice` — ice bridge, pillars, loose ice | 32 | clear 18 ice | 10 | 4/7 | 3 |
| 13 | Triple Stack | three separate columns, one top beam | 24 | remove 21 | 11 | 5/8 | 4 |
| 14 | Roller Deck | two roller decks over a plinth | 24 | remove 20 | 11 | 5/8 | 4 |
| 15 | Crate Fortress | 3×2 plinth, loose crate row, two-deep cans | 30 | remove 24 | 12 | 5/8 | 4 |
| 16 | Blue Hunt | `remove_tagged` soda_blue + jam_blue | 27 | all 10 blue | 12 | 6/9 | 5 |
| 17 | Balancing Act | `remove_percent` 80 %, balanced two-deep tower | 31 | remove 25 | 12 | 6/9 | 5 |
| 18 | Twin Peaks | two wide towers joined at the top | 33 | remove 29 | 13 | 6/9 | 5 |
| 19 | Glass House | `remove_tagged` tag `glass` | 35 | all 14 glass | 13 | 6/9 | 5 |
| 20 | Boardwalk Finale | three crate storeys + two-deep tower | 36 | remove 30 | 14 | 7/10 | 6 |

**Deviations from the GDD §4 table (after physical validation, as the GDD asks):** object counts, shot limits and star
thresholds of 1–10 are the GDD's, except level 7 (23 objects instead of 22). `required` was raised where the GDD value
was a one- or two-shot win for the solver: L1 8→9, L2 11→12, L4 14→15, L10 23→24. Level 9 asks for 5 of 6 red jars.
Level 3's "sloped base" is realised as cans lying on their side (rollers) — see gaps.

## Level design findings (measured with `removal_profile.gd`; keep in mind when authoring 21–60)
- One ball (0.45 kg, 15 m/s) sweeps **every light product above the hit point** off a single-row ice-beam tower —
  ice (friction 0.12) lets whole tiers slide. A 28-object single-row tower loses 23 objects to one shot. Two-deep
  tiers and "three columns under one heavy top" do not help (27–29 objects in one shot).
- Difficulty therefore comes from what stays on the table:
  - **H — two-deep crate plinth on the table** (`PLINTH_2X2`, `PLINTH_3X2`, `COLUMNS`): practically immovable
    (≈ 3 shots per crate). It is the scenery the tower stands on; never require these.
  - **M — single crates** on the table edge (`FLANK_CRATES`), on top of a plinth, or a crate wedged between two
    columns: one good shot each (wedged: two). `required = lights + k·M` sets the tail of the level.
  - **Singles on the table** (ice blocks, jars, bottles standing around / in niches between crate columns): one shot
    each, and they survive the collapse — the lever for `break_ice` / `remove_tagged` goals.
  - **Separate columns** (level 13) are the only way to make the *lights* need more than 1–2 shots.
- `remove_tagged` on fragile glass: a direct hit shatters a jar (counts); jars up in the tower fall with it.
- Ice-goal levels are quick (ice slides off the table), hence the lower thresholds of 11–12.
- The profile tool uses 3 aim points per product and is weaker than the real solver (5 points): always confirm with
  `slow_solvability.gd` before fixing `required`.
- Tower top limit is y = 4.10 (`MAX_TOWER_TOP_Y`, matches `GameCameraRig.FRAME_TOP_Y`).

## Architecture (`scripts/gameplay/`, all statically typed, no `@tool`)
| File | Role |
|---|---|
| `gameplay.gd` (`Gameplay`, root of `scenes/gameplay/Gameplay.tscn`) | Assembles everything at runtime with `ResourceLoader.exists()` + fallbacks; wires modules; fire pipeline; verdict; reward commit (once); pause; boosters; slow-mo/juice; HUD calls (all `has_method`-guarded); test API (`fire_at`, `get_snapshot`, `apply_snapshot`, `debug_fire`, `debug_aim`). `options` dict (`level_id`, `lite`, `energy_multiplier`, `bonus_shots`, `profile`, `hud`, tooling only: `goal_required`, `base_shots_override`) is set before `add_child`. Debug builds: env `SS_LEVEL` picks the level, `SS_TARGET=x,y,z` the `debug_fire` target (renders). |
| `game_flow.gd` (`GameFlow`) | `LOADING→READY→AIMING→SHOT_IN_FLIGHT→RESOLVING→READY\|VICTORY\|DEFEAT`, pause as an overlay flag, `tick_resolving()` = 0.35 s settle / 4 s timeout / +2 s extension / 1.1 s linger after the goal is reached. |
| `level_definition.gd`, `level_loader.gd`, `tower_builder.gd` | Validated JSON → `LevelDefinition` → `ProductBody` nodes. Goal types `remove_count`, `remove_tagged` (`product_ids`/`tags`), `break_ice`, `remove_percent`; per-item `counts_for_goal`, `protected`, `cracked`, `break_impulse_scale`. |
| `product_catalog.gd` | Loads `data/products.json` v2. |
| `product_body.gd` (`ProductBody`) | RigidBody3D per product, contact-impulse damage in `_integrate_forces`: `shatter`, `dent`, `crumble` (ice: crack first, break on the next solid hit or at ≥ 1.6× threshold). |
| `destruction_service.gd` | Shatter/dent handling, 40 pooled debris bodies (never affect the puzzle), VFX + audio hooks. |
| `goal_tracker.gd` | Unique ids; removed = destroyed, or centre of mass ≥ 0.15 below the top and (outside the radius or under the slab) for ≥ 0.25 s, or below `KILL_Y`; protected items → `protect_failed`. |
| `star_evaluator.gd`, `combo_tracker.gd` | Stars from shots used; removal chains → `HUD.show_combo`, ≥ 5 → `MEGA_SMASH`. |
| `ballistics.gd`, `aim_controller.gd`, `trajectory_guide.gd` | Fixed-speed ballistic solve, reach clamp, camera raycast, touch-first `_unhandled_input`, cancel rules, dotted guide from the same math. |
| `projectile.gd`, `projectile_factory.gd` | Ball RigidBody3D (0.45 kg, CCD, 15 m/s), variants `heavy`/`burst`/`bounce` from `data/projectile.json`. |
| `camera_rig.gd` | Concept framing per aspect and tower height (pure `compute_framing()` / `project_point()`), recoil, shake, win nudge. |
| `fallback_world.gd`, `fallback_cannon.gd`, `fallback_hud.gd` | Primitive stand-ins with the same APIs. |

## Tools (`tools/gameplay/`)
- `level_recipes.py` — the hand-written recipes (one `level(...)` per level, reusable base/tier blocks at the top).
- `layout_tool.py build|preview|check [ids]` — recipes → exact resting poses → `data/levels/*.json` + `level_plan.json`.
  Token flags: `!` not counting, `~` cracked, `^` protected, `+` stacked in the same layer, `=` deliberately rests on
  only some of the pieces below. `--recipes <file.py> --out <dir>` builds scratch ("lab") levels without touching the
  repo data (ids ≥ 100 written straight into `/tmp/ssbox/gameplay/data/levels` work with every test script).
- `check_levels.sh <profile|solve|both|stability> [max_profile_shots] [ids…]` — rebuild, sync the sandbox, stability,
  then 4 parallel processes of the removal profile and/or the real solver; results in `/tmp/ss_solve/`.
- `removal_profile.gd` — "how many products can N shots remove?" (solver with the goal overridden to *everything*);
  prints the best removed count after each shot and what is left on the table. Use it to pick `required`.
- `merge_solutions.py` — `/tmp/ss_solve` → `tests/gameplay/solutions.json` + `docs/agents/gameplay_solutions.md`.
- `render_level.sh <level> <out.png> [WxH] [idle|aim|fire] [frames,out2.png]` — real render of one level
  (`SS_TARGET="x,y,z"` for the shot, `SS_BOX=<name>` to use another sandbox while tests run in `gameplay`).
- `print_aabb.gd` — merged visual AABB of any scene (used to measure the cannon: carriage 1.56 m, barrel 0.44 m wide).

## Tests (`tests/gameplay/`)
- `test_stability.gd` (CI): every level, no shot, 3.5 s; ≤ 2 cm / ≤ 2°; nothing damaged or removed.
- `slow_solvability.gd` (`RUN_SLOW=1`): beam search (beam 3, 5 aim points per product) for a 3★ win within the level's
  threshold; writes `solution_XX.json` with the exact float aim points.
- `slow_solutions_replay.gd` (`RUN_SLOW=1`, ≈ 20 s): replays `tests/gameplay/solutions.json` and expects VICTORY + 3★ on
  every level. Kept out of the CI set on purpose: it needs bit-identical physics (same Godot build / CPU family).
- `support/level_sim.gd`, `support/solver.gd` (now with `extra_options`, `profile`, `profile_left`).
- Run: `tools/sandbox.sh gameplay import` then
  `godot --headless --path /tmp/ssbox/gameplay --fixed-fps 60 -s res://tests/gameplay/test_stability.gd`.

## Screenshots (`docs/screenshots/gameplay/`, real Mobile-renderer frames)
- `level05_1_before.png` / `_2_impact.png` / `_3_after.png`, same for `level10_*` and `level15_*` (scripted first
  solver shot, 0.4 s and ≈ 3.8 s after firing).
- `framing_540x960.png`, `framing_540x1170.png`, `framing_768x1024.png` (level 10), `levels_01-10.png`,
  `levels_11-20.png` (contact sheets of all 20 start poses).

## Known gaps / next steps
1. Levels 21–40 (harbor) and 41–60 (alpine) are not authored. The recipe blocks and the findings above carry over;
   budget ≈ 10 min of solver time per batch of 20 on 4 cores.
2. No real slope: level 3 uses cans lying on their side as rollers. A tilted beam needs layout-tool support for
   tilted resting poses, and ice (friction 0.12) only holds below ≈ 6°.
3. No `protect`-style level: the solver has no notion of "avoid", so it was left out rather than shipped unproven.
4. Every level leans on wooden crates for difficulty (see findings). Visually the base of 10/15/20 is quite brown;
   a products/cannon-side alternative (heavier decorated base product, or ice friction ≥ 0.25) would allow more
   colourful sturdy structures.
5. Back rows of the two-deep tiers are mostly hidden behind the front row from the gameplay camera.
6. `tests/gameplay/test_flow.gd` (cancel keeps ammo, reward committed once, …) is still not written; the integration
   test `tests/integration/test_playable.gd` covers pointer input → shot → resolve with the real scenes.
7. HUD shows the generic box icon for `break_ice` goals (levels 11–12) — ui agent (`GameHUD.setup` gets the goal type).
8. Solver shots are an upper bound (greedy beam search); a clever player may beat them. Thresholds were not
   play-tested by a human.
9. Legacy `data/level_01.json` (repo root of `data/`) is unused (loader prefers `data/levels/`); not in my lane.

## Real test output (last run, pasted verbatim)
`tools/sandbox.sh gameplay import && tools/ci/run_tests.sh /tmp/ssbox/gameplay` (22 s wall clock in total, exit 0,
no "owner … inconsistent" lines left in the log):
```
==== test summary ====
PASS  tests/unit/run_all.gd
PASS  tests/cannon/test_cannon.gd
PASS  tests/environment/test_boardwalk.gd
PASS  tests/gameplay/test_stability.gd
PASS  tests/integration/test_playable.gd
PASS  tests/products/test_catalog.gd
PASS  tests/ui/test_hud.gd
PASS  tests/ui/test_menus.gd
```
`tests/gameplay/test_stability.gd`:
```
PASS level 01 stability: 12 objects, 3.5 s, max move h=0.5 mm v=0.5 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 02 stability: 14 objects, 3.5 s, max move h=4.4 mm v=1.6 mm, max tilt 0.14 deg, removed=0 damaged=0 state=READY
PASS level 03 stability: 16 objects, 3.5 s, max move h=5.0 mm v=3.0 mm, max tilt 1.16 deg, removed=0 damaged=0 state=READY
PASS level 04 stability: 18 objects, 3.5 s, max move h=6.5 mm v=4.3 mm, max tilt 0.18 deg, removed=0 damaged=0 state=READY
PASS level 05 stability: 20 objects, 3.5 s, max move h=0.2 mm v=0.3 mm, max tilt 0.01 deg, removed=0 damaged=0 state=READY
PASS level 06 stability: 20 objects, 3.5 s, max move h=0.6 mm v=3.0 mm, max tilt 0.07 deg, removed=0 damaged=0 state=READY
PASS level 07 stability: 23 objects, 3.5 s, max move h=3.7 mm v=2.6 mm, max tilt 0.10 deg, removed=0 damaged=0 state=READY
PASS level 08 stability: 24 objects, 3.5 s, max move h=0.7 mm v=1.5 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 09 stability: 25 objects, 3.5 s, max move h=0.9 mm v=0.7 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 10 stability: 28 objects, 3.5 s, max move h=1.0 mm v=1.7 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 11 stability: 25 objects, 3.5 s, max move h=0.9 mm v=2.1 mm, max tilt 0.06 deg, removed=0 damaged=0 state=READY
PASS level 12 stability: 32 objects, 3.5 s, max move h=0.4 mm v=1.0 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 13 stability: 24 objects, 3.5 s, max move h=1.1 mm v=2.4 mm, max tilt 0.06 deg, removed=0 damaged=0 state=READY
PASS level 14 stability: 24 objects, 3.5 s, max move h=5.1 mm v=3.9 mm, max tilt 0.99 deg, removed=0 damaged=0 state=READY
PASS level 15 stability: 30 objects, 3.5 s, max move h=0.7 mm v=2.5 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 16 stability: 27 objects, 3.5 s, max move h=2.4 mm v=3.6 mm, max tilt 0.11 deg, removed=0 damaged=0 state=READY
PASS level 17 stability: 31 objects, 3.5 s, max move h=2.9 mm v=2.1 mm, max tilt 0.11 deg, removed=0 damaged=0 state=READY
PASS level 18 stability: 33 objects, 3.5 s, max move h=1.6 mm v=1.0 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 19 stability: 35 objects, 3.5 s, max move h=3.2 mm v=2.5 mm, max tilt 0.14 deg, removed=0 damaged=0 state=READY
PASS level 20 stability: 36 objects, 3.5 s, max move h=0.7 mm v=1.0 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
stability: 20 level(s), 0 failure(s)
```
`tests/gameplay/slow_solvability.gd` (4 processes, ≈ 7 min; a second full run reproduced every line exactly):
```
PASS level 01 3★ in 2 shot(s) (limit 2, 9/9 removed, 130 sims, 10.9s): (0.54, 1.14, 0.00) -> (-0.71, 1.01, -0.01)
PASS level 02 3★ in 2 shot(s) (limit 3, 12/12 removed, 125 sims, 14.0s): (0.50, 1.33, 0.00) -> (0.34, 1.01, -0.05)
PASS level 03 3★ in 2 shot(s) (limit 3, 12/12 removed, 195 sims, 22.1s): (-0.25, 1.99, 0.00) -> (-0.15, 1.42, -0.02)
PASS level 04 3★ in 3 shot(s) (limit 4, 15/15 removed, 273 sims, 23.0s): (-0.50, 1.97, 0.00) -> (-0.52, 1.09, -0.78) -> (0.69, 1.05, 0.71)
PASS level 05 3★ in 3 shot(s) (limit 4, 16/16 removed, 343 sims, 32.2s): (-0.43, 1.49, -0.21) -> (-0.08, 1.27, 0.15) -> (0.55, 1.65, -0.29)
PASS level 06 3★ in 3 shot(s) (limit 4, 16/16 removed, 303 sims, 26.2s): (-0.43, 2.56, -0.00) -> (0.07, 1.12, -0.73) -> (0.57, 1.13, -0.01)
PASS level 07 3★ in 4 shot(s) (limit 5, 18/18 removed, 531 sims, 61.7s): (0.00, 1.91, -0.00) -> (-0.23, 1.42, 0.02) -> (0.81, 1.14, 0.00) -> (-0.97, 1.01, 0.00)
PASS level 08 3★ in 4 shot(s) (limit 5, 20/20 removed, 436 sims, 39.7s): (0.55, 2.62, 0.00) -> (0.11, 0.98, 0.00) -> (0.55, 1.56, -0.00) -> (-0.71, 1.43, 0.00)
PASS level 09 3★ in 4 shot(s) (limit 5, 5/5 removed, 696 sims, 87.9s): (-0.30, 1.45, 0.00) -> (0.36, 0.87, 0.19) -> (-0.35, 0.97, 0.19) -> (0.45, 1.28, -0.17)
PASS level 10 3★ in 5 shot(s) (limit 6, 24/24 removed, 694 sims, 78.0s): (-0.43, 1.74, 0.00) -> (0.11, 1.43, -0.00) -> (-0.45, 1.43, -0.03) -> (0.97, 1.01, -0.00) -> (-0.81, 1.01, -0.00)
PASS level 11 3★ in 3 shot(s) (limit 4, 9/9 removed, 493 sims, 71.9s): (-0.50, 1.97, -0.00) -> (0.11, 1.01, 0.21) -> (-0.71, 1.30, 0.05)
PASS level 12 3★ in 3 shot(s) (limit 4, 18/18 removed, 465 sims, 83.0s): (0.00, 1.26, -0.21) -> (0.00, 1.00, -0.36) -> (-0.13, 1.21, -0.01)
PASS level 13 3★ in 4 shot(s) (limit 5, 21/21 removed, 566 sims, 69.5s): (0.10, 3.01, 0.00) -> (-0.56, 1.01, 0.00) -> (0.56, 1.01, -0.00) -> (0.95, 1.20, 0.17)
PASS level 14 3★ in 4 shot(s) (limit 5, 20/20 removed, 421 sims, 52.5s): (0.25, 1.66, 0.00) -> (-0.27, 1.39, 0.06) -> (-0.97, 1.01, -0.00) -> (0.81, 1.14, 0.00)
PASS level 15 3★ in 4 shot(s) (limit 5, 24/24 removed, 591 sims, 91.9s): (0.00, 2.35, -0.00) -> (0.70, 1.43, -0.00) -> (0.16, 1.43, -0.01) -> (-0.56, 1.56, -0.01)
PASS level 16 3★ in 5 shot(s) (limit 6, 10/10 removed, 605 sims, 86.5s): (-0.50, 2.17, -0.00) -> (-0.00, 1.07, 0.73) -> (0.11, 0.97, -0.41) -> (0.95, 0.87, -0.02) -> (-0.97, 1.07, 0.00)
PASS level 17 3★ in 5 shot(s) (limit 6, 25/25 removed, 689 sims, 78.2s): (-0.60, 1.87, 0.00) -> (-0.81, 1.14, -0.00) -> (-0.00, 1.51, -0.00) -> (0.81, 1.14, -0.00) -> (-0.96, 1.00, -0.56)
PASS level 18 3★ in 5 shot(s) (limit 6, 29/29 removed, 674 sims, 98.0s): (0.55, 1.80, -0.00) -> (-0.11, 0.98, 0.00) -> (-0.55, 1.01, -0.21) -> (-0.57, 1.56, -0.02) -> (0.64, 1.56, -0.02)
PASS level 19 3★ in 5 shot(s) (limit 6, 14/14 removed, 644 sims, 81.7s): (-0.43, 1.32, 0.21) -> (-0.00, 1.07, -0.20) -> (0.00, 1.07, 0.21) -> (-0.20, 0.97, 0.71) -> (0.58, 1.07, 0.59)
PASS level 20 3★ in 6 shot(s) (limit 7, 30/30 removed, 1027 sims, 135.6s): (-0.11, 2.43, -0.15) -> (0.09, 1.82, -0.00) -> (-0.39, 1.82, -0.07) -> (0.70, 1.43, 0.00) -> (0.16, 1.43, -0.01) -> (-0.56, 1.56, -0.01)
```
`tests/gameplay/slow_solutions_replay.gd`: `solutions replay: 20 level(s), 0 failure(s)` (10 s).

Not run / not done: any device build, a human play-test of the thresholds, `test_flow.gd` (not written),
renders of levels other than the start poses + the three scripted shots, Compatibility-renderer check of the framing.
