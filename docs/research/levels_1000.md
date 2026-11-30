# Snack Smash — research and plan for 1000 levels

Date: 2026-11-29. Research only: no game code, data or scene was changed for this document.
Status of the inputs: the gameplay agent is re-solving levels 1–60 after the breakable-crate change, so the
level tables in `docs/agents/gameplay.md` are being superseded. Numbers quoted here are dated where that matters.

Words used below:
- **lite** — the solver's physics-only mode (`options.lite = true`: no scenery, VFX, debris or HUD).
- **real scene** — the same search with the real world scene, VFX and debris (`SOLVE_REAL=1`).
- **solver shots (S)** — how many shots the automated beam search needs to win a level.
- **process-hour** — one hour of one Godot solver process. Three run in parallel on the 4-CPU box, so
  3 process-hours ≈ 1 wall-clock hour.
- **agent session** — one agent working until its usage budget for the 5-hour window is spent (roughly 1–2 h of work).

## Summary of recommendations

1. **Do not start with levels. Start with a foundations step (M0)**: freeze the physics, make validation
   incremental, prove that recorded solutions replay on the CI machine, and move the "lab" level ids out of the way.
   Today one physics change invalidates every solution; at 1000 levels a full re-proof costs about 21 wall-clock
   hours on this box.
2. **Build a grammar-based generator on top of the existing recipe language**, not random placement. The measured
   findings in `gameplay.md` show which structures cost shots (bench, sleepers, racks, back walls, separate masts);
   random ice towers fall in 1–3 shots.
3. **Keep the shot count flat and vary the mechanics.** The difficulty ceiling stays near the current alpine finale
   (about 11 solver shots, 20 shots, 40 objects). The catalogue has 30 entries: about 14 headline mechanics, each
   featured for a chapter (a new one every 2–4 chapters), and about 16 small twists used in single levels.
4. **Order the mechanics by cost.** Six need only data and recipes (protected items are already coded but no level uses
   them). The next group needs small gameplay-lane code. Moving tables, multiple tables and joints come last.
5. **First moving-table mechanic: a turntable that turns between shots**, not continuously. It needs no timing
   dimension in the solver and stays deterministic.
6. **Structure: 50 chapters of 20 levels.** Reuse the three worlds with time-of-day and season variants for
   61–100, then add the two worlds the GDD already names (Candy Works, Rooftop Fair) and three more by level 1000.
7. **Cost: about 8–11 process-minutes per accepted level**, so about 150–170 process-hours for levels 61–1000.
   That is 50–57 wall-clock hours on this box, or a few hours per milestone on a GitHub Actions matrix. The figures
   rest on today's solver logs and a guessed generator pass rate, which M0 measures.
8. **Ship in batches**: 60 → 100 → 200 → 500 → 1000, each batch a PR with green CI.

---

## 1. Current system

### 1.1 What a level is

One JSON file per level, `data/levels/level_XX.json` (schema v2), plus a summary list in `data/level_plan.json`.

| Field | What it holds | Notes |
|---|---|---|
| `id`, `world`, `title`, `design` | number, world id, English title, one-line design note | The title is not shown in the game UI today |
| `platform` | `radius` 1.08, `top_y` 0.80 | Only the fallback table honours these; the real `Platform.tscn` is fixed at 1.08 (cannon lane) |
| `goal` | `type` + `required` (+ `product_ids`, `tags`, `percent`) | Four types: `remove_count`, `remove_tagged`, `break_ice`, `remove_percent` |
| `base_shots`, `stars` | shot limit, 3★ and 2★ thresholds | |
| `products[]` | `id`, `product_id`, `position`, `rotation_degrees`, `counts_for_goal`, optional `cracked`, `protected`, `break_impulse_scale` | Explicit resting poses; the game never recomputes a layout |

Current set (measured 2026-11-29): 60 levels, 1644 objects in total, at most 39 per level. Goal mix: 34 count,
13 tagged, 7 ice, 6 percent. 26 products in `data/products.json`, each tagged with colour, category, material and
the worlds it belongs to.

**Already supported in code but never used by a level:**
- `protected` items. The loader reads the flag, `GoalTracker` sets `protect_failed` when a protected item leaves
  the table or is destroyed, `Gameplay._verdict()` turns that into a defeat, the snapshot stores it, the layout tool
  has the `^` flag, and the solver drops losing branches. No level file contains `"protected": true`.
- `break_impulse_scale` per item (the loader reads it; the layout tool has no token for it).
- A special ball per shot: `Gameplay.fire_at(target, booster)` takes a variant, and `heavy`, `burst`, `bounce` exist
  in `data/projectile.json` with visuals and sounds. At fire time the variant is used only if the player owns that
  booster (`_booster_count(...) > 0`), so a level-granted ball needs a small change there.
- A high ballistic arc: `Ballistics.solve(..., high_arc)` exists. I did not check whether the aim controller uses it.
- A radial impulse: `Gameplay._apply_burst()` (used by the burst ball) can be reused for an explosive product.

### 1.2 Recipe and layout tools

- `tools/gameplay/level_recipes.py` (879 lines): one hand-written `level(...)` per level. A recipe is a list of
  layers from the table up; each token is `product[:orient][@x[,z]][/yaw][flags]`. About 30 reusable blocks
  (`PLINTH_2X2`, `LEGS3` + `LINTELS`, `BENCH`, `SLEEPERS`, `ROLLERS_*`, `masts()`, `rows()`, …).
- `tools/gameplay/layout_tool.py`: drops each piece straight down onto what is below, computes the exact resting
  height, checks support (centre of mass over supports, uneven supports, footprint on the table, top ≤ 4.10 m) and
  writes the JSON and `level_plan.json`. `--recipes <file> --out <dir>` builds scratch levels.
- `check_levels.sh`, `removal_profile.gd`, `merge_solutions.py`, `render_level.sh`, `contact_sheet.sh`.

**Limits of the tools:**
- Axis-aligned boxes only: pieces stand upright or lie along X or Z, with a yaw. No tilted or leaning poses, so no
  real slopes.
- One circular table at the origin. No static props, shelves, second table, joints or moving parts.
- Rows must be built from products of the same height class, or the "uneven supports" check fires.
- The table radius and top height are constants in the tool.
- Recipes are written by hand; nothing is parametric or seeded.

### 1.3 The solver

`tests/gameplay/support/solver.gd` is a beam search (beam 3). Candidates are aim points on the products still on
the table (centre plus 4 offsets, at most 150 per state). Candidates are simulated in parallel in one process, each
in its own physics space, from a snapshot of the settled state. The best children are re-simulated from a fresh
level, so a reported solution is an exact replay **in lite mode on the machine that found it**.

What the solver assumes, and therefore what new mechanics must respect:

| Assumption | Where | Consequence |
|---|---|---|
| Aim points lie on products | `_candidates()` | No bank shots off bumpers, no lob behind a wall, no "shoot the rope" |
| Fire as soon as the game is ready | `level_sim.gd::run_all` | No timing dimension; anything that moves on its own breaks reproducibility |
| The world comes to rest | `Gameplay._tower_moving()`, `GameFlow.tick_resolving()` | A moving table or swinging item never "settles" |
| A snapshot is poses + damage + counters | `get_snapshot()` / `apply_snapshot()` | Any new state (table phase, live joints, ammo index) must be added or the beam diverges from the exact replay |
| Progress = removed count, then a distance-to-edge score | `_score()` | Goals that are not "remove things" need their own score |
| One ball type | `fire_at(target)` | A per-shot variant is a small change: the parameter exists, but the fire code only honours owned boosters and sims run without a profile |
| Greedy search | — | The result is an upper bound with about ±2 shots of noise (`gameplay.md`, gaps 1 and 11) |

Hard-coded ranges that stop at 60: `slow_solvability.gd` (default `last = 60`), `test_stability.gd` (`last = 60`),
`check_levels.sh` (`seq 1 60`). Lab levels use ids ≥ 100, which will collide with real levels 100+.

### 1.4 Lite versus real scene

The two are different simulations. Extra bodies in the real scene (debris pool, deck collider) reorder Jolt's
contacts, and chaotic collapses come out differently: for level 60, the first two recorded shots remove 26 objects
in lite and 4 in the real scene. Current policy: **3★ threshold = lite solver shots + 1, and ≥ real-scene solver
shots**. Recorded solutions are valid only in lite. Whether they replay on another machine (CI runner, a phone's
ARM CPU) has never been tested: the `slow_*` tests have not run on CI.

### 1.5 Stability test

`test_stability.gd`: every level, no shot, 3.5 s; no piece may move more than 2 cm or tilt more than 2°, and nothing
may be damaged or removed. It compares world poses, so it cannot pass a level with a moving table as written.

### 1.6 Time cost — measured

Source: the gameplay agent's logs of today's pass in `/tmp/gp` (`lite1`–`lite3`, `real3`, `real4`), run with 3
parallel jobs on the 4-CPU box while other work was running. Seconds are per solver process.

| Step | Measured | Per level |
|---|---|---|
| Stability, 60 levels, `--fixed-fps 60` | 3 s | 0.05 s |
| Stability, 60 levels, as CI runs it (no `--fixed-fps`) | 18 s | 0.3 s |
| Lite solve, 56 levels (`lite3`) | 2768 s, 39,716 sims | mean 49 s, median 43 s, range 8–136 s; 0.070 s per sim |
| Lite solve by solver shots | — | 2 shots: 11 s · 4: 49 s · 6: 49 s · 8: 67 s · 11: 106 s |
| Real-scene solve, 50 levels (`real3`) | 5546 s, 38,048 sims | mean 111 s, median 94 s, max 390 s; 0.146 s per sim |
| Removal profile at solver settings | — | 35–120 s (`gameplay.md`); two samples today: 68 s and 107 s |
| Replay of recorded solutions, 60 levels | ≈ 40 s | 0.7 s |
| Contact-sheet render (lavapipe) | — | ≈ 1 min |

Rules of thumb: about 8–10 s per solver shot in lite, about 20 s in the real scene. All 60 levels: about 17 minutes
of wall-clock time in lite at 3 jobs, about 35 minutes in the real scene.

### 1.7 Cost of validating one new level — estimate

A new level is not just solved once. The alpine pass compared 22 lab layouts and rebuilt several first drafts for
its 20 levels, and the crate pass rebuilt 8 of 60. So the cost per **accepted** level includes the candidates that fail.

Assumed pipeline for a level of alpine difficulty (6–9 solver shots), per candidate that reaches each step:

| Step | Process-seconds | Basis |
|---|---:|---|
| Static checks, novelty pre-filter (Python) | < 1 | no physics |
| Stability | 0.1 | measured |
| Quick profile (beam 2, 3 aim points) | ≈ 25 | estimate: about a third of a full profile |
| Full removal profile, to pick `required` | ≈ 70 | measured range 35–120 |
| Lite solve, writes the solution | ≈ 65 | measured mean for 6–9 shots |
| Real-scene solve | ≈ 165 | measured: 112, 188, 200, 157 s for 6, 7, 8, 9 shots |
| Robustness: lite solve with aim jitter, 2 seeds | ≈ 130 | 2 × lite solve |
| **A candidate that passes everything** | **≈ 455 (7.6 min)** | |

With the staged filter in section 4 (60 candidates generated per chapter, 45 quick-profiled, 30 fully profiled and
solved, 24 real-solved, 22 jitter-checked, 20 kept), one chapter costs about 200 process-minutes, which is
**about 10 process-minutes per accepted level**. I use a range of 8–11.

| Scope | Process-hours | Wall-clock on this box (3 jobs) | Wall-clock on 8 CI shards |
|---|---:|---:|---:|
| One chapter (20 levels) | ≈ 3.3 | ≈ 1.1 h | ≈ 10 min |
| 61–100 | ≈ 6.7 | ≈ 2.2 h | — |
| 101–200 | ≈ 17 | ≈ 5.5 h | ≈ 45 min |
| 201–500 | ≈ 55 | ≈ 18 h | ≈ 2.5 h |
| 501–1000 | ≈ 92 | ≈ 31 h | ≈ 4 h |
| **61–1000** | **≈ 150–170** | **≈ 50–57 h** | **≈ 7–8 h** |
| Re-proof of 1000 after a physics change (lite + real) | ≈ 64 | ≈ 21 h | ≈ 2.7 h |
| Replay of 1000 recorded solutions | 0.2 | 11 min | — |

Caveats:
- These are estimates built from measured parts. The generator's pass rate is a guess until M0 measures it.
- Levels with moving parts need longer simulated time per shot; I assume 1.3–2× for those chapters (already inside
  the 201–1000 rows as 11 minutes per level).
- The CI column assumes 4-CPU runners. GitHub gives 4 CPUs to public repositories and 2 to private ones, and
  private repositories have a monthly minutes quota. I did not check which this repository is (owner question 8).
- Machine-hours are not agent-hours. Batches must run unattended (background job in the container, or a
  `workflow_dispatch` matrix), with an agent only starting them and reading the result.

### 1.8 What else stops at 60 (by lane)

| Limit | Where | Lane |
|---|---|---|
| Level existence is tested with `file_exists("level_%02d.json")` in three places | `map_page.gd`, `router.gd`, `bootstrap.gd` | ui |
| Map: 20-node pages, one page per world, swipe between pages | `map_page.gd`, `main_menu.gd` | ui — 50 pages need a world/chapter picker |
| Built-in default worlds are the three current ones | `progression_service.gd` | ui |
| Base reward stops growing at level 101 (cap 200); the last star-unlocked skin needs 75 stars | `data/economy.json` | ui |
| Export filter includes only `data/*.json, data/levels/*.json` | `export_presets.cfg` | lead — matters if levels move into packs or subfolders |
| CI runs every `test_*.gd` without `--fixed-fps`, 900 s per test | `tools/ci/run_tests.sh` | lead — stability of 1000 levels takes ≈ 5 min this way, ≈ 1 min with `--fixed-fps 60` |
| At most 60–80 active rigid bodies | CONTRACTS §6 | all — caps multi-table and wave levels |
| Environment scenes may have no colliders except the deck | CONTRACTS §2 | bumpers, shelves, gantries belong to gameplay / cannon / products lanes |
| "No invisible constraints unless the level clearly shows tape or a clamp" | GDD §3, line 68 | ropes, glue and hinges must be visible objects |
| Boosters must never be required | GDD §4, CONTRACTS §5 | special balls inside a level must be granted free by the level |

---

## 2. Variety catalogue

Effort is in agent sessions: **S** ≤ half a session, **M** about one, **L** two or more.
"Solver" says what must change in `solver.gd` / `level_sim.gd`.

### 2.1 Cheap: data and recipes only (group A)

| # | Mechanic | What it is | Lanes | Effort | Solver | Risk |
|---|---|---|---|---|---|---|
| A1 | **Protected items** ("keep the cake on the table") | Items flagged `^`; losing one is a defeat | recipes; one HUD cue (ui, S); a marker on the item (gameplay, S); a `test_flow` case | S + S | Works: losing branches are pruned. Worth adding: do not aim at protected items | Medium. Chaos makes this frustrating, and the lite/real gap makes "it survives" proofs fragile. Needs the jitter check and a real-scene solve |
| A2 | **Target-only by colour, category, material** | `remove_tagged` with tags `red`, `blue`, `drink`, `snack`, `metal`…; decoys with `!` | recipes | S | none | Low. Tagged goals on fragile goods are easy (finding in `gameplay.md`): targets must be sheltered and separate |
| A3 | **Dominoes and chain lines** | Upright boxes in a row along X or Z so one hit topples the line into something | recipes | S | none | Low. Spacing needs a lab batch |
| A4 | **End-on and diagonal towers** | A whole recipe rotated 90° or 45° about the table centre; deep towers seen from the narrow side | layout tool gets a "rotate recipe" operator | S | none | Low. Back pieces are hidden from the camera: needs the visibility filter (4.3) |
| A5 | **Shot-budget twists** | "Three balls only" precision levels; generous limit with a tight 3★ | data | S | none | Low |
| A6 | **Fragile and reinforced pieces** | `cracked` and `break_impulse_scale` per item (weak ice legs, tough jar) | layout tool token for the scale | S | none | Low |

### 2.2 New products, little or no code (group B)

All are products-lane work (visual + debris + `products.json` entry, original and brand-free), then recipes.

| # | Mechanic | What it is | Lanes | Effort | Solver | Risk |
|---|---|---|---|---|---|---|
| B1 | **Unbreakable weight** | A heavy product with `break_impulse: null` (toy iron weight, stone block). Restores the "immovable base" that breakable crates removed | products | S | none | Low. High value for difficulty tuning |
| B2 | **Bouncy block** | `material: rubber`, high bounce (jelly cube). The ball and falling goods rebound | products | S | none | Low–medium: more chaos, larger lite/real gap |
| B3 | **Grippy block** | Friction ≈ 1.0 (toffee slab). The opposite of ice: decks that do not slide | products | S | none | Low |
| B4 | **Explosive snack** | A product that gives a radial push when it breaks (popcorn bucket, shaken soda crate). Chain reactions | products M; gameplay S (call `_apply_burst` on destroy, a `burst` block in the product entry); VFX and sound already exist (`spawn_burst`, "burst") | M | none needed; optional score bonus for an armed explosive near targets | Medium. One-shot wins (the triviality filter catches them); chaos |
| B5 | **Golden item** | One special product per level as the tagged target ("free the golden can") | products S | S | none | Low |

### 2.3 Small gameplay code, no new physics objects (group C)

| # | Mechanic | What it is | Lanes | Effort | Solver | Risk |
|---|---|---|---|---|---|---|
| C1 | **Level-granted special balls** | `ammo: ["normal","heavy","normal","burst"]` in the level; the level hands out the ball for each shot, free | gameplay S (read the list, let the fire code accept a granted ball without an owned booster); ui S (ammo pill shows the next ball) | M | Pass the variant by shot index; store the index in the snapshot. No extra branching | Low technically. Design question: it gives away what the shop sells (owner question 3) |
| C2 | **Table surface** | `platform.surface: ice / rubber / normal` changes the table's friction; frosted or rubber-mat skin | gameplay S (physics material at runtime); cannon S–M (skin) | M | none | Low. Ice table makes levels easier; pair with B1 |
| C3 | **Wind on the ball** | A constant side or head wind acts on the ball only. The aim guide shows the curved path | gameplay M (`ballistics.gd`: gravity + wind as one acceleration vector, guide from the same math); environment S (wind sock or flags, no collider); ui S (arrow) | M | none: the game solves the aim | Low if constant and ball-only. Gusts or wind on products would add timing and break "settled" — avoid |
| C4 | **Height goal** ("bring the tower below the line") | New goal type `lower_height`: win when nothing on the table reaches above y | gameplay M (tracker, a line marker in the scene); ui S (goal text) | M | Score = negative tower height instead of removed count | Low–medium. A genuinely different goal: removal is not needed |
| C5 | **Two-part goals** | "Remove 12 **and** all red jars", "clear the ice **and** keep the cake" | gameplay M (goal list in tracker and loader); ui M (two counters) | M–L | Score = sum of progress fractions | Medium (HUD space) |
| C6 | **Combo goal** | "Knock off 8 with one ball" at least once | gameplay S–M (combo tracker exists) | M | Win check comes from the game; add a score for best single-shot count | Medium: greedy search may miss set-up shots |
| C7 | **Cannon position** | Cannon shifted left or right, so the tower is attacked at an angle | gameplay M (camera framing, aim limits); environment check of the play lane (§8 allows props at \|x\| > 0.85 beside the cannon) | M | none | Medium: framing on tall phones |

### 2.4 New static objects in the arena (group D)

| # | Mechanic | What it is | Lanes | Effort | Solver | Risk |
|---|---|---|---|---|---|---|
| D1 | **Table sizes** | Small (0.8), wide or oval table. Today only the fallback honours `platform.radius` | cannon M (parametric `Platform.tscn`); layout tool S | M | none | Low |
| D2 | **Bumpers and shields** | Static pegs, a board between cannon and tower, a hoop to shoot through | gameplay M (`props[]` in the level, builder); cannon or products lane M (meshes) | L | Add aim points on props and a coarse grid, and try the high arc. Without this the solver cannot plan a bank or lob shot | Medium: banked aiming is hard to read on a phone |
| D3 | **Shelves / two-storey stand** | A static shelf above the table carrying a second group | gameplay M (tracker: "off any support" instead of "off the circle"); layout tool M (static supports in the drop); cannon M (shelf prop) | L | none after the tracker change | Medium |
| D4 | **Several tables** | Two or three small tables, near/far or left/right | as D3 + D1; camera framing | L | none after the tracker change | Medium: horizontal view is only ≈ 27° on 9:16; body cap |
| D5 | **Ramps** | A wedge; cans held by a chock roll away when it is hit | layout tool L (no tilted resting poses today); cannon M | L | none | Medium–high (stability on slopes) |

### 2.5 Moving parts and joints (group E)

| # | Mechanic | What it is | Lanes | Effort | Solver | Risk |
|---|---|---|---|---|---|---|
| E1 | **Stepped turntable** (recommended first) | After each shot resolves, the table turns 90° (or 45°) and stops. Static while aiming and in flight. Hidden items come round | gameplay M–L (kinematic table, turn phase in the flow, snapshot stores the step); cannon S (visible ring and arrow) | L | Snapshot gets the step index. No timing dimension | Medium: the turn itself may topple loose pieces (a feature if deterministic in the sim) |
| E2 | **Stepped conveyor / waves** | After shot k a belt brings the next group onto the table. Long levels within the body cap | gameplay L; cannon or products M (belt) | L | Snapshot gets the wave index; candidates see only what is on the table | Medium–high |
| E3 | **Hanging goods** | A product on a visible rope or rod from a gantry; swings when hit, falls when the link is broken | gameplay M–L (`joints[]`, builder, strong damping so it settles, snapshot stores link state); cannon/products M (gantry, rope) | L | Works if the swing settles within the resolve timeout | Medium: joint jitter in Jolt, larger lite/real gap |
| E4 | **Seesaw / lever** | A plank on a hinge; hit one end to launch what stands on the other | as E3 | L | none beyond E3 | Medium |
| E5 | **Taped bundles** | Two or three products held together by visible tape that breaks at an impulse | gameplay M (Godot joints have no break force, so the game must watch the load and free the joint); products S (tape mesh) | M–L | Snapshot stores which links are alive | Medium |
| E6 | **Continuously moving table** | Table rotates or slides while the player aims (the GDD's "moving bases") | gameplay L (settle detection and stability test in the table's frame) | L | Adds a fire-time dimension: 3–4× cost; solutions are not replayable by a player, so only robustness can be proven | High |
| E7 | **Timer levels** | A real-time limit | gameplay S; ui S | S | The solver has no clock; could only check "S × typical shot time fits" | High for feel: the wait for physics to settle (0.35–4 s per shot) is outside the player's control. Not recommended (owner question 4) |

### 2.6 Suggested order

1. A1–A6, B1, C1 (levels 61–100).
2. B2–B5, C2, C3, C4 (101–200).
3. D1, E1, C5, D3/D4, D2, E5 (201–500).
4. E2, E3, E4, C6, C7, D5, and E6 only if the owner wants real-time skill (501–1000).

Solver work needed along the way, in one place (`tests/gameplay/support/`, gameplay lane):
parametric level ranges; per-shot ball variant; a `mech_state` entry in the snapshot; a pluggable progress score;
"do not aim at protected items"; aim points on props and a grid; a quick mode (beam 2, 3 points) for screening.

---

## 3. Worlds and chapters

### 3.1 Genre patterns used

Described as patterns only; nothing is copied from any specific game.
- **Sawtooth difficulty**: each set of levels climbs to its hardest level, and the next set starts easier.
- **One new mechanic at a time**, introduced in a low-density level built to teach it, then practised, then mixed
  with older mechanics.
- **Long games do not rely on new mechanics alone**: after the first few hundred levels most variety comes from
  new combinations and from an interest curve inside each set (breathers, spikes, a finale).
- **Softening spikes improves pacing**: hard levels are placed deliberately and kept rare.

Sources are listed at the end.

### 3.2 Chapter template (20 levels)

| Slot | Role | Target solver shots relative to the chapter base |
|---|---|---|
| 1 | Opener. If the chapter brings a new mechanic: a teaching level with few objects | −3 |
| 2–4 | Practice | −2, −2, −1 |
| 5 | Special: a different goal type or a twist (protect, three balls, height goal) | −1 |
| 6–9 | Climb | 0, 0, +1, 0 |
| 10 | Mid-chapter milestone (matches the coin milestone every 10 levels) | +2 |
| 11 | Breather | −2 |
| 12–14 | Climb | −1, 0, 0 |
| 15 | Special | +1 |
| 16–19 | Climb with mixed mechanics | +1, 0, +2, +2 |
| 20 | Chapter finale | +3 |

Rules per chapter: no goal type three times in a row; at least four goal types; at most one **headline** mechanic
is new in a chapter and it appears in 8–10 of the 20 levels; small twists (group A, the product blocks of group B)
go into the special slots 5 and 15 and need no chapter of their own; at most two earlier mechanics per level; wood
under 20 % of pieces (the "brown harbor" lesson).

Cadence: 47 new chapters, about 14 headline mechanics, so a new headline every 2–4 chapters (denser early, sparser
late); the chapters in between recombine what exists.

### 3.3 World structure for 1000 levels

50 chapters. Levels 1–60 stay as they are. A **world** is a 3D scene; a **variant** is the same scene with a
different sky, sun, fog and a few switched props (lanterns lit, snow falling, festival bunting).

| Levels | Chapters | Worlds and variants | New mechanics introduced |
|---|---|---|---|
| 1–60 | 1–3 | Boardwalk, Harbor, Alpine (existing) | existing four goal types |
| 61–100 | 4–5 | Boardwalk at sunset; Harbor lantern night | protected items, dominoes, end-on towers, unbreakable weight, level-granted balls |
| 101–200 | 6–10 | Alpine in snowfall; **Candy Works** (new, 2 chapters); Boardwalk festival; Harbor fog morning | explosive snack, table surface, wind, height goal, bouncy and grippy blocks |
| 201–300 | 11–15 | **Rooftop Fair** (new, 2 chapters); Candy Works night shift; Alpine dawn; Boardwalk storm-clearing | stepped turntable, table sizes, two-part goals |
| 301–500 | 16–25 | **World 6** (new, 2 chapters); 8 chapters across the five older worlds in new variants | shelves or several tables, bumpers, taped bundles |
| 501–740 | 26–37 | **World 7** (new, 3 chapters); 9 chapters across older worlds | stepped conveyor, hanging goods |
| 741–1000 | 38–50 | **World 8** (new, 3 chapters); 10 chapters across older worlds, ending with a tour of all eight | seesaw, combo goal, cannon position; ramps and continuous motion only if chosen |

Looks: 8 base worlds + about 16 variants = about 24 distinct looks for 50 chapters. Of the 47 new chapters, 12 are
the first visit to a new world and 35 are revisits, so each variant serves about two chapters. Rule: no look in
two consecutive chapters and none in more than three chapters overall.

Candy Works (light packaging, conveyors) and Rooftop Fair (moving bases) are the two extra worlds the GDD §4
already names for levels 61–100. This plan keeps them but moves them later, because variants are much cheaper and
the first new mechanics are data-only (owner question 1). Worlds 6–8 are open; suggestions that fit the toy-diorama
style and a mechanic: a garden picnic (wind, seesaws), a winter market (ice table, hanging goods), a night
funfair (bumpers, turntables).

### 3.4 Asset cost

Based on what exists: each world is generated by Python (`tools/environment/gen_<world>.py` 170–480 lines plus a
props file of 900–1060 lines) and baked by `build_world.gd`; the scenes are 15–19 draw calls.

| Item | Lanes | Effort | Notes |
|---|---|---|---|
| World variant | environment S–M; ui S (palette entry in `worlds.json`, map backdrop tint) | ≈ half a session | Sky/sun/fog parameters, emissive lanterns, a few toggled props. Still one shadow light. Reuses music or one new track |
| New world | environment 2–3 sessions; cannon S (table skin); ui S–M (map page backdrop, palette, strings); audio (one ElevenLabs track) | ≈ 3–4 sessions | No concept image exists for worlds 4–8 (owner question 11). The visual bar is `design/01_CONCEPT_ART` |
| World-specific products | products M per 4–6 products | ≈ 1 session per world | Reuse the shared atlas and shader; no logos or pseudo-text |
| Mechanic props (turntable ring, shelf, gantry, belt, bumper) | cannon or products | S–M each | Must be real geometry |
| Chapter names | ui | S | 50 names × 2 languages; level titles are not shown in the UI today |

Totals to 1000: 5 new worlds (≈ 15–20 sessions), about 16 variants (≈ 8 sessions), about 10 new products and 6
mechanic props (≈ 6 sessions). APK size: worlds are generated meshes with shared materials, so the growth is
mainly music (one OGG loop per world).

---

## 4. Generator pipeline

### 4.1 From hand recipes to a seeded generator

Keep the recipe token language and `layout_tool.py` as the single path to level JSON. The generator's output is a
**recipe file per chapter** (`tools/gameplay/gen/chapter_NN.py`, committed), so every generated level can be read,
hand-edited and rebuilt exactly like levels 1–60. The seed and parameters are recorded in the recipe's `design` text.

A level is drawn from a grammar, not from random positions:

```
level   := base  body  extras  goal  modifiers
base    := plinth_2x2 | plinth_3x2 | columns | rack(legs, lintels) | bench | sleepers | none
body    := single_tower(storeys) | twin_towers(bridge) | masts(n) | pyramid | grandstand(rows)
           | gate | vault(back_wall) | roller_deck
extras  := flank_singles | niche_goods | loose_ice | dominoes | luggage_corners
goal    := count(k) | tagged(tags) | ice | percent(p) | height(y) | protect(+goal)
modifiers := mirror | rotate(0/45/90) | cracked_legs | ammo(list) | surface | wind | turntable | ...
```

- Every archetype is one of the structures already measured in `gameplay.md` (what costs shots and what does not).
- A tier is a row template filled by **height class**, so supports stay even:
  0.20 m (ice beam, ice slab, cookie pack) · 0.34–0.36 (jam jars, peanut tin, small crate) · 0.40–0.42 (ice cube,
  crate, boxes) · 0.47 (cans) · 0.50–0.55 (cartons, cereal, tube, orange jar) · 0.60–0.62 (bottles, ice pillar,
  juice carton).
- Products are picked from the world's palette (`products.json` tags `boardwalk` / `harbor` / `alpine`, extended
  for new worlds), with a wood cap.
- Hand-authored levels stay possible: slots 1, 10 and 20 of a chapter (opener, milestone, finale) can be written
  by hand in the same file (owner question 2).

**Calibration loop** (what the gameplay agent did by hand, automated):
1. Run the removal profile and use its count at `S_target` to calibrate the requirement. The measured
   harbor and alpine campaign routes followed the authoring profile. The Alpine lab uses a bounded
   profile and a separate solver. On seed 105, the calibrated profile reached the goal on shot four
   and the verified lite route reached it on shot two. Compare both depths before interpreting the
   generator’s difficulty window. [Seed-105 result](../verification/alpine_relocation_105.md) ·
   [Archive diagnostic](../../tools/gameplay/gen/README.md#compare-a-verified-lite-route-with-its-target-window)
2. If the profile cannot reach the target: apply a hardening operator (add a bench, corner singles, a back wall,
   an unbreakable weight; raise `required`) or a loosening one (one piece of slack, remove a shelter), and retry
   at most 3 times.
3. Leave one piece of slack on count goals: full clears are where lite and real differed most.

### 4.2 Difficulty model

Solver shots are the difficulty unit. The target for chapter `c` (1-based), slot `p`:

```
S_base(c)   = min(8, 6.5 + 0.15 * (c - 4))        # chapters 4+: 6.5 in chapter 4, 8 from chapter 14 on
S_target    = clamp(round(S_base(c) + offset[p]), 2, 11)   # offsets from the table in 3.2
              (chapter that introduces a headline mechanic: S_base - 1)
3-star      = max(lite S + 1, real-scene S)
2-star      = 3-star + 3   (S <= 7)   or + 4   (S >= 8)
base_shots  = round(1.35 * S + 5.4)
```

The last three lines reproduce the current hand-set values (S 5 → 6 / 9 / 12, S 6 → 7 / 10 / 14,
S 9 → 10 / 14 / 18, S 11 → 12 / 16 / 20). The ceiling stays at about 11 solver shots, 20 shots and 40 objects:
the GDD wants 30–150 s per level, and the body cap is 60–80. The existing chapters average about 4 (boardwalk), 6 (harbor) and 7 (alpine) solver
shots, so chapter 4 continues just below the alpine average instead of dipping. After chapter 14 the curve is flat
on purpose and
the sawtooth inside each chapter plus the mechanic mix carries the pacing (owner question 6).

### 4.3 Automatic filters

In order of cost. A candidate is dropped at the first failure.

| # | Filter | Check | Cost |
|---|---|---|---|
| 1 | Static | layout-tool warnings = 0; ≤ 40 products; top ≤ 4.10 m; wood ≤ 20 %; goal items ≥ required + slack | free |
| 2 | Visibility | every goal item shows ≥ 30 % of its projected box from the gameplay camera at the start (known gap 10: benches hide things) | free (Python) |
| 3 | Novelty, structural | distance to recent levels (4.4) | free |
| 4 | Stability | existing test, plus stricter settle ≤ 10 mm (the test allows 20); 5 % sample re-run for 20 s | 0.1 s |
| 5 | Not trivial (a) | the first solver shot removes ≤ 65 % of `required` (early drafts lost 60–80 % to one ball) | from the profile |
| 6 | Curve fit | the profile reaches `S_target` ± 1 after calibration | ≈ 25–70 s |
| 7 | 3★ solvable | lite solve within the threshold; solution written | ≈ 65 s |
| 8 | No grind | at most one zero-progress shot in a row in the solution ("shove shots", known gap 2) | free |
| 9 | Not trivial (b) | 20 random playthroughs (random product, random offset): win rate within `base_shots` < 50 %, 3★ rate < 10 % | ≈ 15–25 s |
| 10 | Real scene | real-scene solver ≤ 3★ threshold, with one shot of margin wanted | ≈ 165 s |
| 11 | Robust | lite solve with `SOLVE_JITTER=0.03` and two seeds still wins within 3★ + 1 | ≈ 130 s |
| 12 | Novelty, functional | profile-shape distance to recent levels (4.4) | free |
| 13 | Contact sheet | an agent looks at the rendered start poses of the chapter (framing, colour, readability) | ≈ 1 min render per level |

Filters 10 and 11 exist because a recorded solution is only a proof on one machine in one mode. A phone will not
reproduce it tick for tick; what protects the player is that many nearby shots also work.

### 4.4 Novelty and diversity

Each level gets a signature with a structural and a functional part.

- **Structural**
  - front silhouette: 12 × 16 grid over x ∈ [−1.1, 1.1], y ∈ [0.8, 4.1], each cell the dominant material (or empty);
  - top footprint: 8 × 8 occupancy grid;
  - product histogram by height band (4) × material (6);
  - the grammar tokens (base, body, extras, modifiers) as a set.
- **Functional**
  - removal-profile shape: fraction of objects removed after shots 1…6;
  - first aim point of the solution (x, y);
  - goal type, solver shots, mechanic tags.

Distance = weighted sum (Hamming on the grids, L1 on histograms and profile, Jaccard on token sets).

Rules:
- distance to each of the previous 5 levels ≥ τ₁, and to every level in the same chapter ≥ τ₂;
- no near-duplicate anywhere in the game (nearest neighbour ≥ τ₀);
- the same base archetype at most twice in any 5 consecutive levels; the same goal type at most twice in a row.

Calibrate the thresholds on the 60 hand-made levels: set τ₁ near the 20th percentile of distances between
consecutive hand-made levels, so the generator is held to the variety a human already produced. Report the
distance matrix per chapter in the PR.

### 4.5 Batching on 4 CPUs and CI

- **Per chapter**: generate 60 candidates → filters 1–3 → stability → quick profile on 45 → full profile and lite
  solve on the best 30 → real solve on 24 → jitter on 22 → choose 20 by curve fit and novelty.
- **On the box**: 3 jobs while agents work, 4 when unattended; a dedicated sandbox (`SS_BOX=gen_NN`) per run so a
  later sync cannot swap files under a search; results and logs under a run directory; resumable per level.
  One chapter ≈ 1.1 h; start it in the background and read the summary.
- **On CI**: a `workflow_dispatch` workflow with a matrix over chapters or shards, each running the same script and
  uploading solutions as artifacts; an agent downloads and merges them. Only worth it once M0 has shown that a
  solution found on a runner replays in the container and the other way round.
- **PR gate** (must stay under CI's limits): data validation of all levels; stability of all levels with
  `--fixed-fps 60` (≈ 1 min for 1000); replay of the solutions of **changed chapters only** (by content hash).
- **Scheduled**: a weekly full replay of all solutions in shards of 200 (≈ 2–3 min each).

**Incremental validation.** Store with each solution a hash of the level's content and a `physics_hash` (of
`products.json`, `projectile.json`, the physics section of `project.godot`, cannon pivot, platform collider). A
level is re-proved only when one of its hashes changes. Adding a product then touches nothing; changing a mass
re-proves only levels that use that product if the hash is taken per used product.

### 4.6 Storing 1000 levels

Today: 2.8–8 KB per level with `indent=1` (60 levels ≈ 300 KB), `level_plan.json` 25 KB, `solutions.json` 37 KB.
Scaled as-is: ≈ 5–6 MB of level JSON, 430 KB plan, 620 KB solutions (tests are excluded from the export).

Recommended:
- **Explicit poses stay the shipped truth.** Do not regenerate layouts on the device from seeds: a generator change
  would silently change levels.
- **One pack per chapter**: `data/levels/chapter_NN.json`, 20 levels, compact JSON, items as arrays
  `[product_index, x_mm, y_mm, z_mm, rot_x, rot_y, rot_z, flags]` with a product-id table per pack.
  ≈ 1–1.5 KB per level → ≈ 1.2–1.5 MB for 1000, a few hundred KB inside the APK's zip. 50 files instead of 1000,
  and a one-level change is a one-line diff.
- **A slim index** replaces `level_plan.json` for the game: id, chapter, world, goal type, shots, stars
  (≈ 60 KB). The map reads the index instead of probing 1000 files.
- **Loader**: `LevelLoader` (gameplay) reads packs and keeps the old per-file path for 1–60 until they are
  migrated; `level_exists()` answers from the index; ui code switches from `file_exists` to it (request to ui);
  the export filter gains the new path (request to lead).
- **Solutions**: one file per chapter under `tests/gameplay/solutions/`, with hashes.
- **Lab ids** move to ≥ 9000.

---

## 5. Roadmap

Owner's constraints applied throughout: at most 2 agents at once; every part goes PR → green CI → merge; graphics
must match `design/01_CONCEPT_ART`; no logos or brand text; stop starting agents above ~75 % usage and wrap up at
~87 %. Pairing rule: one gameplay-lane agent (generator, mechanics, validation) plus one art-or-ui-lane agent
(environment, products, cannon, ui), so file ownership never overlaps.

Validation hours are machine time from section 1.7.

### M0 — Foundations (still 60 levels)

Starts after the current re-solve of 1–60 is merged.

Build:
- **Physics freeze**: a dated note in `docs/DECISIONS.md` after the next phone test; later tuning happens through
  new products, not by editing existing ones.
- Hashes in the solutions file; incremental `check_levels.sh` (ranges from the index, not `seq 1 60`).
- **Determinism experiment**: run `slow_solutions_replay.gd` on a GitHub runner via `workflow_dispatch`. If the 60
  solutions do not replay there, the PR gate becomes "re-solve changed levels" instead of "replay".
- **Lite/real parity experiment**: give lite mode the same physics bodies as the real scene (deck collider, debris
  pool without visuals) and measure whether lite solutions then replay in the real scene. If they do, the
  real-scene solve (the most expensive step, ≈ 165 s) can be dropped.
- Generator v0 and filters 1–8; reproduce 20 levels in the style of 41–60 as lab levels and **measure the pass
  rate** to replace the guess in 1.7.
- Novelty thresholds calibrated on the 60 hand-made levels.
- Decision on packs (4.6) and requests to ui and lead.

Validation: ≈ 2 wall-clock hours. Agents: 2 gameplay sessions.
Merge checks: existing CI suite green; 60 solutions replay; no change to shipped levels.

### M1 — 60 → 100 (chapters 4–5)

Build:
- Mechanics A1–A6, B1, C1. One `test_flow` case each for protected items and granted balls.
- Two world variants (Boardwalk sunset, Harbor lantern night) and their `worlds.json` entries.
- 40 levels: generator candidates, curated by an agent on contact sheets; openers, milestones and finales by hand.
- Map check with five world pages.

Validation: ≈ 6.7 process-hours ≈ 2.2 wall-clock hours, plus ≈ 40 min of renders.
Agents: ≈ 3 gameplay, 1 environment, 1 products (weight block), 1 ui.
Merge checks: stability 100/100; lite solutions replay; real-scene solver ≤ threshold on all 40; jitter check;
contact sheet in `docs/screenshots/gameplay/`; novelty report; screenshots of both variants beside the concept art.
Then: owner plays levels 61, 70, 80, 81, 90, 100 on a phone before M2 tunes the curve.

### M2 — 100 → 200 (chapters 6–10)

Build:
- Generator v1 with all filters; chapter packs and the index; ui world/chapter picker.
- Mechanics B2–B5, C2, C3, C4.
- World 4 (Candy Works) and three variants; 4–6 Candy Works products.
- CI: PR gate by changed chapter; weekly full replay.

Validation: ≈ 17 process-hours ≈ 5.5 wall-clock hours, in five unattended chapter runs.
Agents: ≈ 6–7 sessions in total across lanes.
Merge checks: as M1, per chapter PR (one PR per chapter or pair of chapters, so a failure blocks 20–40 levels,
not 100); draw calls and body counts within CONTRACTS §6; APK size noted.

### M3 — 200 → 500 (chapters 11–25)

Build:
- Mechanics E1 (stepped turntable), D1, C5, D3 or D4, D2, E5, with the solver extensions they need.
- Worlds 5 (Rooftop Fair) and 6; about 5 variants.
- Generation on a CI matrix if M0 showed it is sound.
- Economy review for long play (rewards, star sinks) with the ui lane.

Validation: ≈ 55 process-hours ≈ 18 wall-clock hours on the box, or ≈ 2.5 h on 8 shards.
Agents: ≈ 10–12 sessions.
Merge checks: as M2, plus for each new mechanic a dedicated test, a rendered before/impact/after triple, and a
real-scene run of its teaching level. Owner play-test sample: opener, milestone and finale of every chapter.

### M4 — 500 → 1000 (chapters 26–50)

Build:
- Mechanics E2, E3, E4, C6, C7 (D5 ramps and E6 continuous motion only if chosen).
- Worlds 7 and 8; about 6 variants.
- Mostly generator output with mechanic combinations; a final "tour" chapter set.
- A full re-proof of all 1000 before the release build.

Validation: ≈ 92 process-hours ≈ 31 wall-clock hours on the box, or ≈ 4 h on 8 shards; final re-proof ≈ 21 h on
the box.
Agents: ≈ 10–12 sessions.
Merge checks: as M3.

### Risks to watch

| Risk | Effect | Mitigation |
|---|---|---|
| Physics changes after levels exist | Every solution is invalid (today's crate pass, at 60 levels) | Freeze, hashes, tuning through new products |
| Lite ≠ real ≠ phone | A "proven" 3★ may not exist for the player | Real-scene solve, jitter check, one shot of margin, phone play-test samples |
| Greedy solver noise (±2 shots) | Thresholds too tight or too loose | Thresholds are upper bounds; play-test; later a threshold patch needs no new levels |
| Generator sameness | "Monotonous" despite 1000 levels | Novelty filter, chapter rules, contact-sheet review, hand-made anchor levels |
| Usage limits | Agents cut off mid-batch | Unattended resumable runs; small PRs per chapter; handoff doc kept current |
| Body count and performance on phones | FPS drops in multi-table or wave levels | 40-product cap per level; test on a mid-range phone at M1 |

---

## 6. Open questions for the owner

1. **Worlds for levels 61–100**
   - A. Variants of the three existing worlds (sunset, lantern night) — fastest. *Recommended.*
   - B. As the GDD lists: Candy Works 61–80, Rooftop Fair 81–100 — two new worlds first.
   - C. Mixed: one variant chapter, then Candy Works.
2. **Hand-made versus generated**
   - A. All generated, an agent curates on contact sheets.
   - B. Opener, milestone and finale of each chapter by hand; the rest generated and curated. *Recommended.*
   - C. All hand-authored (about 20 levels per agent session; 1000 is not realistic).
3. **Special balls handed out by a level (heavy, burst, bounce)**
   - A. Yes, a fixed free sequence in some levels. *Recommended.*
   - B. No, they stay shop boosters only.
   - C. Yes, and the player chooses the order.
4. **Timer levels**
   - A. None. *Recommended.*
   - B. Only in optional bonus chapters.
   - C. Regular levels.
5. **Moving table**
   - A. Turns between shots only. *Recommended first.*
   - B. Moves continuously (timing skill).
   - C. A first, B later in Rooftop Fair.
   - D. None.
6. **Difficulty ceiling**
   - A. Stay near the current finale (about 11 solver shots, 20 shots) and vary mechanics. *Recommended.*
   - B. Keep growing: longer, larger levels.
   - C. Easier overall than today.
7. **Protected items when one falls**
   - A. Immediate defeat (as coded today).
   - B. The level can still be won but with one star fewer.
   - C. No protect levels.
8. **Where the long validation runs**
   - A. GitHub Actions matrix (needs to know: is the repository public or private, and is paying for minutes acceptable?).
   - B. Only in the agent container, in the background. *Works today.*
   - C. On the owner's own machine overnight.
9. **Release rhythm**
   - A. Ship each batch when ready (100, 200, 500, 1000). *Recommended.*
   - B. Hold everything until 1000.
10. **Level names**
    - A. Chapter names only; levels are numbers. *Recommended (titles are not shown in the UI today).*
    - B. Generated titles for every level in PL and EN.
    - C. Hand-written titles.
11. **Concept for new worlds (4–8)**
    - A. Agents design in the style of the three concept images; the owner approves real screenshots. *Recommended.*
    - B. The owner supplies a concept image per world first.
12. **Economy over 1000 levels** (base reward stops growing at level 101; the last star-unlocked skin needs 75 stars)
    - A. Leave as is for now.
    - B. Add long-term goals per world (skins, table looks) in M3. *Recommended.*
    - C. Redesign before M1.
13. **Physics freeze**
    - A. Freeze after the next phone test; later changes only through new products. *Recommended.*
    - B. Keep tuning freely and accept a ≈ 21-hour re-proof each time.

---

## Sources

Genre pacing and generation research (patterns only):
- [The Player's Progress: designing levels for mobile puzzle games — Game Developer](https://gamedeveloper.com/design/the-player-s-progress-designing-levels-for-mobile-puzzle-games)
- [Reflections on difficulty pacing in a puzzle game — Game Developer](https://www.gamedeveloper.com/game-platforms/reflections-on-difficulty-pacing-in-i-puzzledorf-i-)
- [Bashing your head against the difficulty wall (sawtooth curve) — Revert to Saved](https://reverttosaved.com/2012/08/02/bashing-your-head-against-the-difficulty-wall/)
- [How to work with difficulty in hybrid puzzles — SayGames blog](https://blog.say.games/posts/how-to-work-with-difficulty-in-hybrid-puzzles-so-players-dont-leave--but-stay-and-pay)
- [Level progression and pacing in puzzle games — devlog](https://ghostdoor.itch.io/igeo-dx/devlog/170968/level-progression-and-pacing-in-puzzle-games)
- [Generating varied, stable and solvable levels for physics games — Stephenson and Renz](https://researchportalplus.anu.edu.au/en/publications/generating-varied-stable-and-solvable-levels-for-angry-birds-styl/)
- [Procedural generation of levels for physics games — AIIDE 2016](https://ojs.aaai.org/index.php/AIIDE/article/view/12871)
- [Deceptive level generation for a physics game — arXiv 2106.01639](https://arxiv.org/pdf/2106.01639)
- [Procedural content generation with novelty search — arXiv 2204.06934](https://arxiv.org/pdf/2204.06934)

Project files read: `CONTRACTS.md`, `docs/HANDOVER.md`, `docs/DECISIONS.md`, `docs/agents/gameplay.md`,
`docs/agents/gameplay_solutions.md`, `design/02_DESIGN/GDD_PL.md`, `data/*.json`, `data/levels/*`,
`tools/gameplay/*`, `tests/gameplay/*`, `scripts/gameplay/*` (loader, tracker, verdict, snapshot), and the timing
logs of today's solver runs in `/tmp/gp`.
