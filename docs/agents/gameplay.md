# Gameplay agent — status

**Honest summary:** the gameplay core (see "Architecture") runs end-to-end with the real Boardwalk / Harbor / Platform /
Cannon / HUD / products. **Levels 1–40 are authored** (Sunny Boardwalk 1–20, Harbor Festival 21–40), all pass the
no-shot stability test, and the automated solver (base cannon, energy 1.0, no bonus shots, no boosters) wins every one
of them with 3★ inside the thresholds — in exactly `threshold − 1` shots everywhere (level 1: exactly the threshold).
Gameplay picks the environment, platform skin and music from `data/worlds.json` (verified by `test_flow.gd` with the
real `Harbor.tscn`). Levels 41–60 (alpine) are **not** authored. Real output of the last runs is at the bottom and in
`docs/agents/gameplay_solutions.md`.

## Alpine pass (levels 41–60) — IN PROGRESS (working notes, replaced by the final section when done)
- Recipes for 41–60 exist in `tools/gameplay/level_recipes.py` (section "ALPINE 41-60"), all 20 pass the stability test.
- `required` / thresholds are still being calibrated with `removal_profile.gd` (solver settings); the numbers in the
  level files are placeholders until the solver run is recorded in `docs/agents/gameplay_solutions.md`.
- Measured so far: single crates riding on ice are cheap (they tumble off with the avalanche); a long crate across the
  front ("bench") shelters low goods; long crates lying lengthwise ("sleepers") cost 2–3 shots each; goods against a
  back wall must be shattered / crushed; masts on single crates give the smoothest one-per-shot tail.

## What changed in the harbor pass (levels 21–40)
1. **Levels 21–40** (`tools/gameplay/level_recipes.py` → `data/levels/level_21..40.json`, `data/level_plan.json` with
   40 levels / worlds `boardwalk`, `harbor`). New reusable blocks: `LEGS3` + `LINTELS` (wide crate rack with two
   niches), `SMALL3` (cage row), `ROLLERS_3/6` (tins lying on their side), `WIDE_JARS_BOXES`, `JARS_COOKIE`, …
2. **World selection** was already wired in `gameplay.gd` (`world_info` from `data/worlds.json` → `environment_scene`
   with fallback to `res://scenes/world/<world>/<World>.tscn`, then Boardwalk; `Platform.set_skin(platform_skin)`;
   `AudioService.play_music(music)`). Nothing had to change; it is now *tested* (`test_flow.gd`, levels 1 and 21,
   non-lite, real `Harbor.tscn`: environment path, deck collider, platform skin `harbor`, requested music `harbor`).
3. **`tests/gameplay/test_flow.gd`** (CI, ≈ 15 s): cancel keeps ammo; pause freezes ball, state clock and ammo, blocks
   shooting, resume continues the same flight; the last shot wins (victory is judged before "out of ammo"); the last
   shot loses without a commit; reward committed exactly once (also when the verdict code is re-run); retry calls the
   Router once, re-enables physics after a paused retry and the reloaded level starts from scratch; world selection.
4. **Tooling**: `check_levels.sh` takes `SS_BOX` / `SS_OUT` / `JOBS` (long searches run in their own sandbox, so a
   later sync cannot swap level files under a running search); `contact_sheet.sh`; `merge_solutions.py` drops Godot's
   "resources still in use at exit" line from the raw log.

## What changed in the boardwalk pass (levels 1–20)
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

## Level set (harbor 21–40, "Harbor Festival")
`objects / goal / shots / 3★ / 2★ / solver shots` — aim points: `docs/agents/gameplay_solutions.md`.

| L | Title | Mechanic | Obj | Goal | Shots | 3★/2★ | Solver |
|---:|---|---|---:|---|---:|---:|---:|
| 21 | Harbor Welcome | two heavy long-crate decks on big cardboard boxes, tin stowed under the first | 23 | remove 23 | 13 | 6/9 | 5 |
| 22 | Peanut Rollers | long crate riding on tins lying on their side, two side stacks, loose rolling tins | 27 | remove 27 | 13 | 6/9 | 5 |
| 23 | Split Cargo | split tower: two separate stacks with crate decks, goods in the gap | 25 | remove 23 | 13 | 6/9 | 5 |
| 24 | Tin Hunt | `remove_tagged` peanut_tin — rack niches, cage row, quay, top | 28 | 13 tagged | 13 | 6/9 | 5 |
| 25 | Heavy Lift | three long-crate storeys, side stacks on shipping boxes | 22 | remove 20 | 14 | 7/10 | 6 |
| 26 | Marmalade Run | `remove_tagged` orange_jar + jam_red — jars stacked inside a gate, between heavy decks | 25 | 14 tagged | 13 | 6/9 | 5 |
| 27 | Cold Storage | `break_ice` — cubes in rack niches, four cubes carrying the next heavy deck | 27 | clear 12 ice | 12 | 5/8 | 4 |
| 28 | The Gate | gate: three-crate legs, heavy lintel, stack hidden inside | 25 | remove 24 | 14 | 7/10 | 6 |
| 29 | Dockside Mix | `remove_percent` 95 % — tall slim stack beside a low crate pile | 23 | remove 22 (95 %) | 14 | 7/10 | 6 |
| 30 | Harbor Master | milestone: two-storey crate rack with stowed goods, two heavy decks, tower on top | 34 | remove 28 | 16 | 8/12 | 7 |
| 31 | Tin Parade | `remove_tagged` tag `metal` — tins in niches, cans lying in cages, tins rolling under ice | 31 | 19 tagged | 12 | 5/8 | 4 |
| 32 | Cookie Stowaways | `remove_tagged` tag `cookies` — boxes stowed two-deep in a tall rack | 26 | 14 tagged | 13 | 6/9 | 5 |
| 33 | Carnival Pyramid | `remove_tagged` peanut_tin + orange_jar — fairground pyramid on a crate counter | 31 | 25 tagged | 13 | 6/9 | 5 |
| 34 | Ice Dock | `break_ice` — two-level rack, an ice cube in every niche | 27 | clear 12 ice | 13 | 6/9 | 5 |
| 35 | Glass Cargo | `remove_tagged` tag `glass` — bottles in tall niches, jam caged between small crates | 29 | 13 tagged | 14 | 7/10 | 6 |
| 36 | Deep Hold | two-deep: 2×2 plinth, two double long-crate decks, two-deep tiers | 33 | remove 27 | 14 | 7/10 | 6 |
| 37 | Twin Cranes | `remove_percent` 90 % — twin towers on a shared rack, bridged by ice at the top | 28 | remove 26 (90 %) | 16 | 8/12 | 7 |
| 38 | Three Masts | three separate eight-storey masts | 28 | remove 27 | 17 | 9/13 | 8 |
| 39 | High Tide | `remove_percent` 95 % — two heavy crates riding on six rolling tins above a rack | 31 | remove 30 (95 %) | 17 | 9/13 | 8 |
| 40 | Harbor Finale | finale: two-storey rack, heavy decks on rolling tins, split ice deck | 37 | remove 34 | 18 | 10/14 | 9 |

3★ thresholds run 6,6,6,6,7,6,5,7,7,**8** | 5,6,6,6,7,7,8,9,9,**10** (level 20: 7): the world opens one notch below the
boardwalk finale, the two ice levels and the first level after the milestone are breathers, the finale is the hardest
level of the game so far. Shot limits 12–18 (level 20: 14). Goal types: 9 × `remove_count`, 6 × `remove_tagged`
(3 by product id, 3 by tag), 2 × `break_ice`, 3 × `remove_percent`.
Levels 21 and 22 ask for **everything** on the table (23/23, 27/27): with anything less the solver needs only 3–4 shots;
both are built so that every piece is light or loosely supported (profile: all removed after 5 shots).

## Level design findings — harbor (measured, keep in mind for 41–60)
- **Ice decks = one-shot towers** (as in the boardwalk): the first drafts of 21–40 with `ice_beam` / `ice_slab` decks
  lost 60–80 % of their objects to the first ball (e.g. draft 30: 25 of 35), then only crates were left.
- **`wood_crate_long` decks** (3.6 kg, friction 0.65) do not slide: a tower of long-crate storeys loses one deck's worth
  of goods per shot (level 25: 10 → 13 → 15 → 17 → 19 → 20). Ice is now only used above the wooden part.
- **Crate rack** (`LEGS3` + `LINTELS`): three crates turned 90° leave two 0.44 m niches under two long crates. Goods in
  a niche are sheltered from the collapse and need a shot into the niche. With **wooden** upper legs a two-storey rack
  stays up (level 30: 12 → 17 → 20 → 22 → 24 → 26 → 28); with `shipping_box` upper legs it is knocked apart 1–2 shots
  sooner (level 32 uses that on purpose, level 40 mixes both).
- **Rollers** (tins on their side under a long crate) always dump the deck with the first hit; `:sx` rolls away from
  the cannon, `:sz` sideways. They make a level *easier* — pair them with a light base (22) or sturdy racks (39, 40).
- **Jars stacked in a gate / caged between small crates** (26, 35) come out about one per shot
  (level 26: 8 → 10 → 12 → 13 → 14; level 35: 6 → 8 → 10 → 11 → 12 → 13).
- Light boxes under heavy loads (`shipping_box` / `cookie_pack` under long crates, tall single-item masts) sink a few
  millimetres and lean (Jolt tolerates ≈ 2 cm penetration): top pieces settle up to 9–14 mm in the first 0.5 s
  (levels 21, 23, 38: 9.0 / 8.1 / 13.8 mm; test limit 20 mm) and then stand still (checked for 20 s). A `cookie_pack` under two long crates gave 18 mm —
  avoid it (level 26 was rebuilt for that reason).
- **Calibrating `required`**: the quick profile (beam 2, 3 aim points) over-estimates the real solver by 1–2 shots.
  `SOLVE_BEAM=3 SOLVE_OFFSETS=5 tools/gameplay/check_levels.sh profile 10 <ids>` runs the profile with the solver's
  own settings; `required = profile[n]` then makes the solver need exactly `n` shots (held for all 20 levels).
  ≈ 1–4 min per level, 4 in parallel.
- Solver strength on tagged / ice goals: it clears 2–3 separated targets with one low shot more often than expected;
  such levels end up at 4–6 shots however many niches they have. Count / percent goals that include heavy crates
  reach 7–9.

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
  Env: `SS_BOX` (sandbox name, default `gameplay`; use another one for long runs), `SS_OUT` (result dir), `JOBS`,
  and the solver's `SOLVE_BEAM` / `SOLVE_OFFSETS` / `SOLVE_EXTRA`.
- `removal_profile.gd` — "how many products can N shots remove?" (solver with the goal overridden to *everything*);
  prints the best removed count after each shot and what is left on the table. Use it to pick `required`.
- `merge_solutions.py` — `/tmp/ss_solve` → `tests/gameplay/solutions.json` + `docs/agents/gameplay_solutions.md`.
- `render_level.sh <level> <out.png> [WxH] [idle|aim|fire] [frames,out2.png]` — real render of one level
  (`SS_TARGET="x,y,z"` for the shot, `SS_BOX=<name>` to use another sandbox while tests run in `gameplay`).
- `contact_sheet.sh <first> <last> <out.png> [cols] [WxH] [tile_width]` — renders every start pose and tiles them
  (≈ 1 min per level on lavapipe; `KEEP=<dir>` keeps the frames so single levels can be re-rendered and re-tiled).
- `print_aabb.gd` — merged visual AABB of any scene (used to measure the cannon: carriage 1.56 m, barrel 0.44 m wide).

## Tests (`tests/gameplay/`)
- `test_stability.gd` (CI, ≈ 3 s for 40 levels): every level, no shot, 3.5 s; ≤ 2 cm / ≤ 2°; nothing damaged or removed.
- `test_flow.gd` (CI, ≈ 15 s, 65 checks): cancel / pause / resume / last shot wins or loses / reward once / retry /
  world selection — see "What changed in the harbor pass".
- `slow_solvability.gd` (`RUN_SLOW=1`): beam search (beam 3, 5 aim points per product) for a 3★ win within the level's
  threshold; writes `solution_XX.json` with the exact float aim points.
- `slow_solutions_replay.gd` (`RUN_SLOW=1`, ≈ 25 s for 40 levels): replays `tests/gameplay/solutions.json` and expects VICTORY + 3★ on
  every level. Kept out of the CI set on purpose: it needs bit-identical physics (same Godot build / CPU family).
- `support/level_sim.gd`, `support/solver.gd` (now with `extra_options`, `profile`, `profile_left`).
- Run: `tools/sandbox.sh gameplay import` then
  `godot --headless --path /tmp/ssbox/gameplay --fixed-fps 60 -s res://tests/gameplay/test_stability.gd`.

## Screenshots (`docs/screenshots/gameplay/`, real Mobile-renderer frames)
- `level05_1_before.png` / `_2_impact.png` / `_3_after.png`, same for `level10_*` and `level15_*` (scripted first
  solver shot, 0.4 s and ≈ 3.8 s after firing).
- `framing_540x960.png`, `framing_540x1170.png`, `framing_768x1024.png` (level 10), `levels_01-10.png`,
  `levels_11-20.png` (contact sheets of all 20 start poses).
- Harbor: `levels_21-40.png` (contact sheet of the 20 start poses, real `Harbor.tscn`, harbor platform skin),
  `level25_*`, `level30_*`, `level40_*` (`_1_before`, `_2_impact` 0.4 s and `_3_after` ≈ 3.8 s after the first
  solver shot; level 40's first ball pushes the roller deck off the rack — 11 removed and counting in the last frame).

## Known gaps / next steps
1. Levels 41–60 (alpine) are not authored. Recipe blocks and both findings sections carry over; budget ≈ 10 min of
   solver time per batch of 20 on 4 cores, plus the exact profiles while calibrating.
2. Harbor towers are browner than concept 02: sturdiness comes from wooden crates and long crates (7–13 of ≈ 30
   pieces in the rack levels 24, 27, 30, 34, 35, 39, 40). A sturdy *colourful* structural product (products agent) or
   a higher ice friction would let the goods dominate more. The towers are also tidier than the concept's leaning pile.
3. Tagged / ice levels are quick for the solver (4–6 shots): levels 27 and 31 have a 3★ threshold of 5, below
   level 20's 7. The thresholds are honest (solver + 1) rather than padded.
4. Levels 21 and 22 require a full clear (see the level table). Not play-tested by a human; if a stray long crate
   lying flat proves annoying, lower `required` by one and the 3★ threshold to 5.
5. Initial settle of up to 13.8 mm (level 38) from light boxes under load — static after 0.5 s, inside the 20 mm test
   limit, but the margin is smaller than in the boardwalk (≤ 6.5 mm). Jolt's penetration slop lives in `project.godot`.
6. No real slope and no `protect`-style level (unchanged: the layout tool has no tilted resting poses, the solver has
   no notion of "avoid").
7. Back rows of two-deep tiers and niche goods behind front singles are partly hidden from the gameplay camera.
8. HUD shows the generic box icon for `break_ice` goals (11, 12, 27, 34) — ui agent (`GameHUD.setup` gets the goal type).
   Combo labels of a big collapse overlap each other (visible in `level40_3_after.png`) — ui agent.
9. Solver shots are an upper bound (greedy beam search); a clever player may beat them. No human play-test, no device
   build, no Compatibility-renderer check in this pass.
10. Godot prints `ERROR: 2 resources still in use at exit` when the headless solver / profile scripts quit (seen from
    the first run of this pass, before any gameplay script changed; it does not affect results or the CI verdict).
11. Legacy `data/level_01.json` (repo root of `data/`) is unused (loader prefers `data/levels/`); not in my lane.

## Real test output (last run, pasted verbatim)
`tools/sandbox.sh gameplay import && tools/ci/run_tests.sh /tmp/ssbox/gameplay` (43 s wall clock in total, exit 0):
```
==== test summary ====
PASS  tests/unit/run_all.gd
PASS  tests/cannon/test_cannon.gd
PASS  tests/environment/test_boardwalk.gd
PASS  tests/environment/test_harbor.gd
PASS  tests/gameplay/test_flow.gd
PASS  tests/gameplay/test_stability.gd
PASS  tests/integration/test_playable.gd
PASS  tests/products/test_catalog.gd
PASS  tests/ui/test_hud.gd
PASS  tests/ui/test_menus.gd
```
`tests/gameplay/test_stability.gd` (from that CI run):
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
PASS level 21 stability: 23 objects, 3.5 s, max move h=9.0 mm v=2.5 mm, max tilt 0.22 deg, removed=0 damaged=0 state=READY
PASS level 22 stability: 27 objects, 3.5 s, max move h=1.3 mm v=4.5 mm, max tilt 0.07 deg, removed=0 damaged=0 state=READY
PASS level 23 stability: 25 objects, 3.5 s, max move h=8.1 mm v=1.9 mm, max tilt 0.20 deg, removed=0 damaged=0 state=READY
PASS level 24 stability: 28 objects, 3.5 s, max move h=0.7 mm v=0.9 mm, max tilt 0.03 deg, removed=0 damaged=0 state=READY
PASS level 25 stability: 22 objects, 3.5 s, max move h=1.5 mm v=0.8 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 26 stability: 25 objects, 3.5 s, max move h=4.1 mm v=6.8 mm, max tilt 0.15 deg, removed=0 damaged=0 state=READY
PASS level 27 stability: 27 objects, 3.5 s, max move h=0.5 mm v=1.2 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 28 stability: 25 objects, 3.5 s, max move h=1.2 mm v=6.2 mm, max tilt 0.21 deg, removed=0 damaged=0 state=READY
PASS level 29 stability: 23 objects, 3.5 s, max move h=6.6 mm v=2.9 mm, max tilt 0.14 deg, removed=0 damaged=0 state=READY
PASS level 30 stability: 34 objects, 3.5 s, max move h=0.3 mm v=1.9 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 31 stability: 31 objects, 3.5 s, max move h=2.0 mm v=1.2 mm, max tilt 0.49 deg, removed=0 damaged=0 state=READY
PASS level 32 stability: 26 objects, 3.5 s, max move h=1.1 mm v=2.4 mm, max tilt 0.07 deg, removed=0 damaged=0 state=READY
PASS level 33 stability: 31 objects, 3.5 s, max move h=0.3 mm v=0.3 mm, max tilt 0.01 deg, removed=0 damaged=0 state=READY
PASS level 34 stability: 27 objects, 3.5 s, max move h=0.6 mm v=1.0 mm, max tilt 0.03 deg, removed=0 damaged=0 state=READY
PASS level 35 stability: 29 objects, 3.5 s, max move h=0.5 mm v=1.7 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 36 stability: 33 objects, 3.5 s, max move h=0.4 mm v=0.5 mm, max tilt 0.03 deg, removed=0 damaged=0 state=READY
PASS level 37 stability: 28 objects, 3.5 s, max move h=3.2 mm v=3.3 mm, max tilt 0.10 deg, removed=0 damaged=0 state=READY
PASS level 38 stability: 28 objects, 3.5 s, max move h=13.8 mm v=2.9 mm, max tilt 0.46 deg, removed=0 damaged=0 state=READY
PASS level 39 stability: 31 objects, 3.5 s, max move h=0.4 mm v=2.0 mm, max tilt 0.03 deg, removed=0 damaged=0 state=READY
PASS level 40 stability: 37 objects, 3.5 s, max move h=2.9 mm v=1.8 mm, max tilt 0.26 deg, removed=0 damaged=0 state=READY
stability: 40 level(s), 0 failure(s)
PASS  tests/gameplay/test_stability.gd
```
`tests/gameplay/test_flow.gd`: 65 PASS lines, 0 FAIL, 0 SKIP; the harbor part:
```
PASS level 21 belongs to world 'harbor'
PASS level 21 reads its world entry from worlds.json
PASS level 21 environment = res://scenes/world/harbor/Harbor.tscn
PASS level 21 has a deck collider
PASS level 21 platform skin = harbor
PASS level 21 requested music 'harbor'
PASS level 21 reaches READY with its world scenery
flow: 0 failure(s)
```
`tests/gameplay/slow_solvability.gd` (4 processes; 21–40 ≈ 11 min, 1–20 together with the re-run of 31/32 ≈ 9 min; levels 1–20
reproduce the aim points of the previous pass exactly):
```
PASS level 01 3★ in 2 shot(s) (limit 2, 9/9 removed, 130 sims, 8.0s): (0.54, 1.14, 0.00) -> (-0.71, 1.01, -0.01)
PASS level 02 3★ in 2 shot(s) (limit 3, 12/12 removed, 125 sims, 9.4s): (0.50, 1.33, 0.00) -> (0.34, 1.01, -0.05)
PASS level 03 3★ in 2 shot(s) (limit 3, 12/12 removed, 195 sims, 23.9s): (-0.25, 1.99, 0.00) -> (-0.15, 1.42, -0.02)
PASS level 04 3★ in 3 shot(s) (limit 4, 15/15 removed, 273 sims, 22.5s): (-0.50, 1.97, 0.00) -> (-0.52, 1.09, -0.78) -> (0.69, 1.05, 0.71)
PASS level 05 3★ in 3 shot(s) (limit 4, 16/16 removed, 343 sims, 30.9s): (-0.43, 1.49, -0.21) -> (-0.08, 1.27, 0.15) -> (0.55, 1.65, -0.29)
PASS level 06 3★ in 3 shot(s) (limit 4, 16/16 removed, 303 sims, 30.2s): (-0.43, 2.56, -0.00) -> (0.07, 1.12, -0.73) -> (0.57, 1.13, -0.01)
PASS level 07 3★ in 4 shot(s) (limit 5, 18/18 removed, 531 sims, 73.0s): (0.00, 1.91, -0.00) -> (-0.23, 1.42, 0.02) -> (0.81, 1.14, 0.00) -> (-0.97, 1.01, 0.00)
PASS level 08 3★ in 4 shot(s) (limit 5, 20/20 removed, 436 sims, 42.9s): (0.55, 2.62, 0.00) -> (0.11, 0.98, 0.00) -> (0.55, 1.56, -0.00) -> (-0.71, 1.43, 0.00)
PASS level 09 3★ in 4 shot(s) (limit 5, 5/5 removed, 696 sims, 89.8s): (-0.30, 1.45, 0.00) -> (0.36, 0.87, 0.19) -> (-0.35, 0.97, 0.19) -> (0.45, 1.28, -0.17)
PASS level 10 3★ in 5 shot(s) (limit 6, 24/24 removed, 694 sims, 91.7s): (-0.43, 1.74, 0.00) -> (0.11, 1.43, -0.00) -> (-0.45, 1.43, -0.03) -> (0.97, 1.01, -0.00) -> (-0.81, 1.01, -0.00)
PASS level 11 3★ in 3 shot(s) (limit 4, 9/9 removed, 493 sims, 78.1s): (-0.50, 1.97, -0.00) -> (0.11, 1.01, 0.21) -> (-0.71, 1.30, 0.05)
PASS level 12 3★ in 3 shot(s) (limit 4, 18/18 removed, 465 sims, 77.1s): (0.00, 1.26, -0.21) -> (0.00, 1.00, -0.36) -> (-0.13, 1.21, -0.01)
PASS level 13 3★ in 4 shot(s) (limit 5, 21/21 removed, 566 sims, 81.8s): (0.10, 3.01, 0.00) -> (-0.56, 1.01, 0.00) -> (0.56, 1.01, -0.00) -> (0.95, 1.20, 0.17)
PASS level 14 3★ in 4 shot(s) (limit 5, 20/20 removed, 421 sims, 52.8s): (0.25, 1.66, 0.00) -> (-0.27, 1.39, 0.06) -> (-0.97, 1.01, -0.00) -> (0.81, 1.14, 0.00)
PASS level 15 3★ in 4 shot(s) (limit 5, 24/24 removed, 591 sims, 98.5s): (0.00, 2.35, -0.00) -> (0.70, 1.43, -0.00) -> (0.16, 1.43, -0.01) -> (-0.56, 1.56, -0.01)
PASS level 16 3★ in 5 shot(s) (limit 6, 10/10 removed, 605 sims, 88.2s): (-0.50, 2.17, -0.00) -> (-0.00, 1.07, 0.73) -> (0.11, 0.97, -0.41) -> (0.95, 0.87, -0.02) -> (-0.97, 1.07, 0.00)
PASS level 17 3★ in 5 shot(s) (limit 6, 25/25 removed, 689 sims, 81.5s): (-0.60, 1.87, 0.00) -> (-0.81, 1.14, -0.00) -> (-0.00, 1.51, -0.00) -> (0.81, 1.14, -0.00) -> (-0.96, 1.00, -0.56)
PASS level 18 3★ in 5 shot(s) (limit 6, 29/29 removed, 674 sims, 89.4s): (0.55, 1.80, -0.00) -> (-0.11, 0.98, 0.00) -> (-0.55, 1.01, -0.21) -> (-0.57, 1.56, -0.02) -> (0.64, 1.56, -0.02)
PASS level 19 3★ in 5 shot(s) (limit 6, 14/14 removed, 644 sims, 76.6s): (-0.43, 1.32, 0.21) -> (-0.00, 1.07, -0.20) -> (0.00, 1.07, 0.21) -> (-0.20, 0.97, 0.71) -> (0.58, 1.07, 0.59)
PASS level 20 3★ in 6 shot(s) (limit 7, 30/30 removed, 1027 sims, 132.0s): (-0.11, 2.43, -0.15) -> (0.09, 1.82, -0.00) -> (-0.39, 1.82, -0.07) -> (0.70, 1.43, 0.00) -> (0.16, 1.43, -0.01) -> (-0.56, 1.56, -0.01)
PASS level 21 3★ in 5 shot(s) (limit 6, 23/23 removed, 484 sims, 61.6s): (-0.31, 2.43, 0.00) -> (0.00, 1.50, -0.00) -> (0.10, 0.98, -0.00) -> (-0.63, 1.20, 0.61) -> (0.68, 1.05, 0.56)
PASS level 22 3★ in 5 shot(s) (limit 6, 27/27 removed, 464 sims, 98.6s): (-0.29, 2.65, 0.00) -> (-0.31, 1.42, 0.00) -> (0.10, 0.98, 0.80) -> (0.92, 0.97, 0.34) -> (-0.85, 1.14, -0.03)
PASS level 23 3★ in 5 shot(s) (limit 6, 23/23 removed, 569 sims, 93.1s): (-0.37, 1.79, -0.00) -> (0.49, 1.90, 0.00) -> (-0.00, 1.20, -0.06) -> (0.52, 1.47, -0.01) -> (-0.55, 1.14, -0.01)
PASS level 24 3★ in 5 shot(s) (limit 6, 13/13 removed, 959 sims, 161.9s): (-0.52, 2.08, -0.00) -> (0.36, 1.82, 0.00) -> (-0.07, 0.97, 0.49) -> (0.61, 0.98, -0.09) -> (0.89, 2.60, 0.11)
PASS level 25 3★ in 6 shot(s) (limit 7, 20/20 removed, 692 sims, 84.2s): (-0.31, 2.35, 0.00) -> (0.15, 0.90, -0.51) -> (-0.72, 1.20, 0.32) -> (0.65, 1.01, 0.00) -> (0.26, 0.88, -0.12) -> (0.30, 1.43, -0.03)
PASS level 26 3★ in 5 shot(s) (limit 6, 14/14 removed, 574 sims, 67.6s): (0.46, 1.43, 0.00) -> (-0.06, 1.31, -0.02) -> (-0.18, 0.97, -0.00) -> (-0.18, 0.87, -0.00) -> (0.78, 1.01, -0.01)
PASS level 27 3★ in 4 shot(s) (limit 5, 12/12 removed, 786 sims, 127.6s): (-0.21, 2.25, -0.00) -> (0.28, 1.96, -0.00) -> (-0.12, 1.01, 0.00) -> (0.42, 1.12, -0.13)
PASS level 28 3★ in 6 shot(s) (limit 7, 24/24 removed, 607 sims, 75.4s): (-0.60, 1.55, 0.00) -> (0.60, 1.42, -0.01) -> (0.01, 0.89, -0.01) -> (0.11, 1.05, -0.70) -> (0.70, 1.14, -0.07) -> (-0.45, 1.20, 0.64)
PASS level 29 3★ in 6 shot(s) (limit 7, 22/22 removed, 602 sims, 75.3s): (-0.20, 0.97, 0.70) -> (0.30, 1.30, -0.00) -> (0.60, 0.97, -0.55) -> (0.29, 1.01, -0.17) -> (0.08, 1.01, -0.63) -> (1.39, 0.94, -0.46)
PASS level 30 3★ in 7 shot(s) (limit 8, 28/28 removed, 1500 sims, 226.2s): (-0.75, 2.24, -0.00) -> (0.75, 2.24, -0.00) -> (-0.52, 1.84, -0.00) -> (-0.42, 1.46, 0.01) -> (0.24, 2.13, 0.02) -> (0.00, 1.43, -0.01) -> (0.33, 1.09, 0.60)
PASS level 31 3★ in 4 shot(s) (limit 5, 19/19 removed, 816 sims, 128.8s): (-0.31, 0.97, -0.00) -> (-0.83, 2.21, -0.00) -> (-0.00, 1.93, -0.00) -> (0.17, 1.67, 0.01)
PASS level 32 3★ in 5 shot(s) (limit 6, 14/14 removed, 849 sims, 102.0s): (-0.72, 1.43, -0.00) -> (0.53, 1.40, 0.00) -> (-0.59, 1.39, -0.01) -> (-0.84, 0.88, -0.00) -> (0.85, 1.85, -0.01)
PASS level 33 3★ in 5 shot(s) (limit 6, 25/25 removed, 699 sims, 93.2s): (0.07, 1.82, 0.00) -> (-0.76, 2.10, -0.05) -> (0.83, 1.43, -0.00) -> (-0.32, 0.98, -0.00) -> (0.43, 0.87, -0.00)
PASS level 34 3★ in 5 shot(s) (limit 6, 12/12 removed, 1214 sims, 126.5s): (-0.00, 3.38, 0.00) -> (-0.42, 1.12, -0.00) -> (0.51, 1.12, 0.44) -> (0.30, 1.84, 0.00) -> (0.45, 1.00, -0.90)
PASS level 35 3★ in 6 shot(s) (limit 7, 13/13 removed, 1452 sims, 145.6s): (-0.80, 3.09, -0.00) -> (0.42, 1.11, 0.00) -> (-0.42, 1.11, -0.00) -> (-0.26, 2.23, -0.00) -> (0.76, 2.35, 0.00) -> (-0.00, 1.43, -0.01)
PASS level 36 3★ in 6 shot(s) (limit 7, 27/27 removed, 1287 sims, 177.0s): (0.26, 2.65, 0.16) -> (-0.27, 1.93, -0.20) -> (0.27, 1.93, -0.20) -> (0.26, 1.93, -0.21) -> (-0.27, 0.88, -0.21) -> (-0.01, 0.97, 0.55)
PASS level 37 3★ in 7 shot(s) (limit 8, 26/26 removed, 895 sims, 107.2s): (-0.74, 1.89, 0.00) -> (0.86, 2.63, 0.00) -> (-0.32, 0.98, -0.00) -> (0.53, 1.56, -0.01) -> (-0.53, 1.56, -0.01) -> (0.40, 1.20, 0.70) -> (-0.90, 1.01, -0.03)
PASS level 38 3★ in 8 shot(s) (limit 9, 28/27 removed, 908 sims, 117.3s): (-0.72, 1.56, -0.00) -> (0.16, 1.43, -0.00) -> (0.72, 1.14, -0.00) -> (0.72, 1.01, -0.00) -> (-0.88, 1.01, -0.00) -> (-0.38, 0.90, 0.66) -> (-0.00, 1.14, -0.02) -> (0.01, 0.96, 0.45)
PASS level 39 3★ in 8 shot(s) (limit 9, 30/30 removed, 738 sims, 94.6s): (0.79, 1.81, 0.00) -> (-0.42, 1.07, 0.00) -> (-0.31, 0.97, -0.00) -> (0.53, 0.97, -0.00) -> (-0.21, 1.43, -0.01) -> (0.55, 1.56, -0.02) -> (-0.74, 1.01, -0.01) -> (0.87, 1.14, -0.01)
PASS level 40 3★ in 9 shot(s) (limit 10, 34/34 removed, 1216 sims, 133.8s): (-0.32, 1.05, -0.00) -> (-0.12, 1.43, -0.00) -> (-0.21, 1.85, -0.00) -> (0.45, 1.41, -0.08) -> (-0.12, 1.01, 0.00) -> (0.00, 1.01, -0.46) -> (-0.65, 0.90, -0.38) -> (-0.96, 1.14, -0.12) -> (-0.96, 1.01, -0.22)
```
`tests/gameplay/slow_solutions_replay.gd`: `solutions replay: 40 level(s), 0 failure(s)`.

Not run / not done: any device build, a human play-test of the thresholds, a Compatibility-renderer check, renders of
harbor levels other than the 20 start poses and the three scripted shots (25, 30, 40).
