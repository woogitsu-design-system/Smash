# Snack Smash — team contracts (read fully before writing code)

Five agents build the game **in parallel in the same working tree** (`/home/user/Snack-smash`).
Design truth lives in `design/` (Polish): `design/02_DESIGN/GDD_PL.md`, `ART_DIRECTION.md`, `UI_SPEC.md`,
`design/00_README/START_HERE.md`, data in `design/03_DATA/`. The visual target is
`design/01_CONCEPT_ART/01_boardwalk_gameplay.png` (open it with your image-reading tool and study it).
The other two concept images are alternative worlds (harbor, alpine) — useful for material/lighting reference only.
The original untested starter is kept in `design/04_GODOT_STARTER_REFERENCE/` (read-only reference).

Engine: **Godot 4.6 stable** (`godot` on PATH), GDScript, **Mobile renderer**, **Jolt Physics**, 60 physics ticks,
portrait 1080×1920 reference (stretch `canvas_items`, aspect `expand`).

## 0. Golden rules
1. **Stay in your lane.** Only create/modify files inside the paths you own (table below). If you need a change in
   someone else's file, do NOT edit it — write the request into `docs/requests/<your-agent>-to-<owner>.md`, and code
   defensively against the current API meanwhile. `project.godot` and `scripts/core/arena.gd` are owned by the lead
   (ask via `docs/requests/`).
2. **Never `git commit`, `git push`, `git checkout`, `git stash` or `git reset`.** The lead commits.
3. **Never run Godot directly in the repo** (it would race on `.godot/`). Use the sandbox:
   - `tools/sandbox.sh <your-agent> import` — sync a private copy to `/tmp/ssbox/<agent>` and import.
   - `tools/sandbox.sh <your-agent> run -s res://tests/xyz.gd` — headless script (no rendering).
   - `tools/sandbox.sh <your-agent> shot res://scenes/x/Y.tscn /abs/out.png 90 540x960` — real rendered screenshot
     (Vulkan via lavapipe, CPU — slow but real; use 540x960 or smaller while iterating).
   - `tools/sandbox.sh <your-agent> render <godot args>` — anything else that needs a GPU context.
   Agent names: `products`, `environment`, `cannon`, `gameplay`, `ui`.
4. Files of other agents may be half-written at any moment. Test your own scenes in isolation (own test scenes under
   your folders). Do not "fix" parse errors in other people's files; report them in `docs/requests/`.
5. **No brands.** No logos, no real-brand label layouts, no pseudo-text on packaging, no text baked into textures.
   Products are original, inspired only by the product *category* (see ART_DIRECTION.md "Autorska identyfikacja").
6. No AI-generated images in the game, no flat image backgrounds faking 3D. Everything in the 3D scene is real geometry
   (procedural is fine — make it beautiful: bevels, rounded silhouettes, correct normals, UVs, varied roughness).
7. Everything you make must be original or properly licensed (OFL/CC0 only). Record every external asset in
   `docs/ASSET_LICENSES.md` (append a section under your agent name; create the file if missing).
8. Report honestly. Don't claim tests you didn't run. Save your final screenshots to `docs/screenshots/<agent>/`.
9. Write a short `docs/agents/<agent>.md` at the end: what you built, how to use it, known gaps.
10. Keep GDScript statically typed where reasonable; no warnings-as-errors surprises; no `@tool` scripts unless needed.

## 1. Ownership
| Agent | Owns (create/modify only these) |
|---|---|
| **products** | `assets/products/**`, `scenes/products/**`, `scripts/products/products_visual*.gd` (only visual helpers), `data/products.json`, `tools/products/**`, `tests/products/**` |
| **environment** | `assets/environment/**`, `scenes/world/**`, `scripts/world/**`, `shaders/world/**`, `tools/environment/**`, `tests/environment/**` |
| **cannon** | `assets/cannon/**`, `assets/audio/**`, `assets/vfx/**`, `scenes/cannon/**`, `scenes/platform/**`, `scenes/projectile/**`, `scenes/vfx/**`, `scripts/cannon/**`, `scripts/vfx/**`, `scripts/autoload/audio_service.gd`, `shaders/vfx/**`, `tools/cannon/**`, `tools/audio/**`, `tests/cannon/**` |
| **gameplay** | `scenes/gameplay/**`, `scripts/gameplay/**`, `data/levels/**`, `data/level_plan.json`, `data/projectile.json`, `tools/gameplay/**`, `tests/gameplay/**` |
| **ui** | `scenes/boot/**`, `scenes/menu/**`, `scenes/ui/**`, `scripts/ui/**`, `scripts/meta/**`, `scripts/autoload/settings.gd`, `scripts/autoload/profile.gd`, `scripts/autoload/router.gd`, `assets/ui/**`, `assets/fonts/**`, `i18n/**`, `data/economy.json`, `data/worlds.json`, `tools/ui/**`, `tests/unit/**` |
| lead | `project.godot`, `scripts/core/**`, `CONTRACTS.md`, `tools/sandbox.sh`, `tools/shot.gd`, `README.md`, `design/**` |

## 2. World-space contract (`scripts/core/arena.gd`, class `Arena`)
- Metres, kg, +Y up. The gameplay camera looks down **-Z**. Deck top at `y = 0`.
- Toy table (platform) centred at origin, playable top radius **1.08**, top surface **y = 0.80**.
- Cannon turntable centre at **(0, 0, 3.6)** on the deck; pitch pivot at **(0, 0.735, 3.6)**, muzzle 0.62 m ahead of it, pointing -Z (lowered 2026-11-29 so the barrel does not hide the table).
- Default camera: position **(0, 2.25, 6.6)**, looking at **(0, 1.85, 0)**, vertical FOV **46°**. Gameplay may tune
  slightly; environment must look good from any camera within ±0.5 m of this and ±3° FOV.
- Tower: up to ~3.2 m tall above the table (top up to y ≈ 4.0), footprint within the table radius.
- Environment keeps the volume **|x| < 2.3, z ∈ [-2.5, 5.5]** free of props above the deck (the play lane), and must not
  put colliders anywhere except the deck floor (environment gets **one** `StaticBody3D` deck collider whose
  top is at y = 0, collision layer 1). Worlds with sea (boardwalk, harbor) size it to the visible deck only and put
  `water_y` (float) and `deck_rect` (Rect2 in x/z) metadata on the world root; gameplay's `WaterService` makes products
  past the edge splash and float (cardboard/plastic/wood/ice/ball) or sink (glass/metal). Alpine keeps a large floor. Decorations have no physics.
- Physics layers: 1 = static world (deck, platform), 2 = products, 3 = projectile, 4 = debris/fragments.
- Bodies falling below `Arena.KILL_Y` (-3) are removed by gameplay. Products may fly off the deck edge — fine.

## 3. Scene & API contracts

### products agent → `data/products.json` (schema v2) + visual scenes
```jsonc
{ "schema_version": 2, "units": "meters; pivot = collider centre",
  "products": [ {
    "id": "cola_glass",
    "visual_scene": "res://scenes/products/visual/cola_glass.tscn",
    "dimensions": [0.29, 0.62, 0.29],      // full AABB of the collider (x, y, z)
    "collider": "cylinder",                // "box" | "cylinder" | "capsule" | "sphere"
    "collider_radius": 0.145, "collider_height": 0.62,   // for cylinder/capsule; box uses dimensions
    "material": "glass",                   // cardboard|plastic|glass|metal|ice|wood|rubber|special
    "mass": 0.65, "friction": 0.45, "bounce": 0.12,
    "break_impulse": 3.0,                  // contact impulse (N·s) that breaks/damages it; null = unbreakable
    "damage_mode": "shatter",              // "shatter" (removed + fragments) | "dent" (swap to damaged look) | "crumble" | "none"
    "debris_scene": "res://scenes/products/debris/cola_glass_debris.tscn",  // optional, may be null
    "tint": "#7a2a12",                     // dominant colour for VFX (sparks, dust, splash)
    "tags": ["red", "bottle"]              // used by goals e.g. "red jars"
  } ] }
```
- Keep ids from the DevKit (`cola_glass, orange_bottle, soda_blue, soda_lime, jam_red, jam_orange, chips_tube,
  cookie_pack, cereal_box, milk_carton, cracker_box, shipping_box, ice_beam, wood_crate`) with roughly the same
  dimensions (gameplay authors levels against them **now**). You may add new ones (e.g. `jam_blue`, `ice_cube`,
  `ice_pillar`, `juice_carton`, `peanut_tin`) — target 16–18 products total.
- **Visual scene** `scenes/products/visual/<id>.tscn`: root `Node3D` (no physics, no script required) whose origin is
  the collider centre; the mesh fits the declared dimensions exactly (±1 cm). Child nodes:
  `Intact` (Node3D, visible) and optionally `Damaged` (Node3D, hidden) — gameplay toggles visibility on "dent".
- **Debris scene** `scenes/products/debris/<id>_debris.tscn`: root `Node3D` with 3–8 child `MeshInstance3D` pieces
  (shards, crumbs, cookies, chips…), each positioned in the product's local space. Gameplay turns each child into a
  light pooled RigidBody3D (convex/box approximation from the mesh AABB) when the product breaks. Keep each piece
  ≤ 300 triangles.
- Share materials (`.tres`) and texture atlases; products 500–2000 tris.

### environment agent → `scenes/world/boardwalk/Boardwalk.tscn`
- Root `Node3D`. Contains: `WorldEnvironment` (sky, ambient, tonemap, fog/haze), one shadow-casting
  `DirectionalLight3D` (the sun), the deck with its single collider, all scenery, animated ocean shader, ferris wheel
  (slow rotation), etc. **No camera** (gameplay owns the camera). No platform, no cannon (cannon agent owns those).
- Must be self-contained so gameplay just instances it. Provide `scenes/world/boardwalk/BoardwalkPreview.tscn` with
  the default camera + a dummy tower for your own screenshots.

### cannon agent
- `scenes/platform/Platform.tscn` — root `StaticBody3D` (layer 1), toy table cream/coral with visible side rims and
  mechanical details, top surface exactly at y = 0.80, radius 1.08 (collider: cylinder top slab + pedestal). Instanced
  at origin.
- `scenes/cannon/Cannon.tscn` — root `Node3D` with script `scripts/cannon/toy_cannon.gd` (`class_name ToyCannon`).
  Node hierarchy `Base / Yaw / Pitch / Barrel / Muzzle` (Marker3D). Instanced at `Arena.CANNON_BASE`. API:
  ```gdscript
  func aim_at_direction(world_dir: Vector3, instant: bool = false) -> void  # smooth yaw/pitch toward direction
  func get_muzzle_position() -> Vector3                                      # global position of Muzzle
  func get_muzzle_forward() -> Vector3                                       # global -Z of Muzzle
  func fire() -> void            # recoil + barrel anim + muzzle VFX + AudioService "cannon_fire" (NO projectile spawn)
  func set_skin(id: String) -> void   # "default","sunset","mint","ocean","festival","midnight" — materials only
  signal fired
  ```
  Colours: body #14A4AF, coral #E76A51, cream #F3D5A1, navy #203A51 accents. Toy silhouette, wide barrel, round
  mechanical base — original design (not the concept-art cannon 1:1).
- `scenes/projectile/Ball.tscn` — visual-only `Node3D` of the ball (radius `Arena.BALL_RADIUS` = 0.12), original
  striped toy-ball look (coral/cream). Gameplay wraps it in a RigidBody3D.
- `scenes/vfx/VFXPool.tscn` — root `Node3D`, script `scripts/vfx/vfx_pool.gd` (`class_name VFXPool`), pooled, no
  per-frame allocation. API:
  ```gdscript
  func spawn_impact(pos: Vector3, normal: Vector3, strength: float) -> void  # small contact flash + puffs (strength 0..1)
  func spawn_break(material: String, pos: Vector3, tint: Color) -> void       # shards/dust/ice chips/juice drops by material
  func spawn_muzzle(xform: Transform3D) -> void                              # muzzle puff/ring
  func spawn_dust(pos: Vector3) -> void                                      # object hits the deck
  func spawn_trail_attach(target: Node3D) -> void                            # subtle trail on the ball (auto-detaches when freed)
  func spawn_splash(pos: Vector3, size: float) -> void                        # water splash: droplets, rings, foam for big objects
  ```
- `scripts/autoload/audio_service.gd` (autoload `AudioService`) — replace the stub, keep the API (see stub file). Added 2026-11-29: `play_splash(size: float, pos: Vector3)` (splash / splash_big) and `play_crack(material, impulse, pos)` (crack_wood on a wood product's first damage stage).
  Sounds are original, synthesized by your own scripts (`tools/audio/`), stored in `assets/audio/`. Respect
  `Settings.music_enabled` / `Settings.sfx_enabled` (listen to `Settings.changed`). Voice-limit impacts.
  Include a short cheerful looping boardwalk music track and a menu track, victory/defeat jingles.

### gameplay agent → `scenes/gameplay/Gameplay.tscn`
- Builds the level: instances `Boardwalk.tscn`, `Platform.tscn`, `Cannon.tscn`, `VFXPool.tscn`, the HUD
  (`scenes/ui/HUD.tscn`), the camera, products from `data/products.json` + `data/levels/level_XX.json`.
- Must degrade gracefully while other scenes are missing (fallback: simple meshes) — check `ResourceLoader.exists()`.
- Reads `Router.current_level_id`, `Profile.get_energy_multiplier()`, `Profile.get_bonus_shots()`,
  `Profile.get_equipped_skin()`; commits wins with `Profile.commit_level_result(attempt_id, level, stars, shots_used)`.
- Owns: state machine `Loading→Ready→Aiming→ShotInFlight→Resolving→Ready|Victory|Defeat`, pause, aim (raycast from
  camera → target point → ballistic solve with fixed speed), trajectory guide (dotted, short, same math), projectile,
  `ProductBody` (RigidBody3D, contact-impulse damage in `_integrate_forces`), destruction → debris + VFX + audio,
  goal tracking (unique ids, off-platform-and-below-top for ≥0.25 s or destroyed), stars, combo events, levels 1–10
  (hand-authored, stability-tested headless for ≥3 s, and proven beatable — incl. 3★ — with the base cannon by an
  automated shot-search test).
- Input: use `_unhandled_input` so any GUI control that stops the event blocks shooting. Cancel (drag back to the
  cannon area / second finger / leaving the window) does not consume ammo.

### ui agent → autoloads `Settings`, `Profile`, `Router` + all screens
- Replace stubs keeping their API (see `scripts/autoload/*.gd`). `Profile` = SaveRepository (versioned JSON,
  atomic write tmp+rename, backup, migration, corrupt-file recovery) + Economy + Progression + Inventory, using
  `data/economy.json`. Unit tests in `tests/unit/` (headless) covering the cases in `design/06_QA/TEST_PLAN.md`.
- `scenes/boot/Bootstrap.tscn` (main scene) → `scenes/menu/MainMenu.tscn` (map of 10 levels on the boardwalk +
  coins + settings + workshop entry; workshop shows the real 3D `Cannon.tscn` on a workbench with orbit, power/ammo
  rows). `Router` does fade transitions.
- `scenes/ui/HUD.tscn` — root `Control` (full rect, `mouse_filter = IGNORE`), script `scripts/ui/hud.gd`
  (`class_name GameHUD`). API used by gameplay:
  ```gdscript
  signal pause_pressed
  signal retry_pressed
  signal next_pressed
  signal map_pressed
  signal resume_pressed
  func setup(level_id: int, goal_type: String, goal_required: int, shots: int) -> void
  func set_goal_progress(current: int, required: int) -> void
  func set_shots(remaining: int) -> void
  func set_aiming(active: bool) -> void
  func show_combo(count: int, screen_pos: Vector2) -> void       # small "Combo ×3" text, fades in ~0.8 s
  func show_pause(visible: bool) -> void
  func show_victory(result: Dictionary) -> void   # result = Profile.commit_level_result(...) return value
  func show_defeat(level_id: int, goal_current: int, goal_required: int) -> void
  ```
  Optional HUD methods (gameplay calls them `has_method`-guarded, so a fallback / fake HUD may omit them):
  ```gdscript
  func set_goal_hint(tags: Array, product_ids: Array) -> void     # what a remove_tagged goal counts
  func set_next_ball(variant: String, granted: bool) -> void      # level-granted special ball
  func set_protected_items(items: Array, camera: Camera3D) -> void  # right after setup; [] = none
  func show_protected_lost(item_id: String) -> void               # on GoalTracker.protected_lost
  ```
  **Protected items** (`"protected": true` on a product of a level file; first used by level 71): losing one is a
  defeat at the next verdict. `Gameplay._configure` passes `Gameplay.protected_bodies()` (the `ProductBody` nodes with
  `is_protected`) and the gameplay camera to `set_protected_items`; the HUD then shows a shield chip in the goal
  pill, a "keep it on the table" hint until the first shot (`HUD_PROTECT_HINT`) and one `ProtectedMarker`
  (`scripts/ui/protected_marker.gd`) per item - a 2D shield badge (`scripts/ui/shield_icon.gd`, drawn in code) that
  follows the body's interpolated position through `Camera3D.unproject_position`. The marker is a child of the HUD,
  never of the body, and only reads `item_id`, `half_extent_y`, `bounding_radius` and the transform: it cannot
  change a simulation (no HUD exists in lite mode). `Gameplay` forwards `GoalTracker.protected_lost(item_id)` to
  `show_protected_lost` (marker cracks and pops, chip turns coral, `MSG_PROTECTED_LOST`); the HUD remembers it until
  the next `setup`, so `show_defeat` (signature unchanged) shows `DEFEAT_PROTECTED_TITLE` / `DEFEAT_PROTECTED_HINT`
  instead of "Out of shots". None of the hashed physics scripts (`tests/gameplay/support/level_hash.gd`) is involved.
  Look: per concept — navy (#203A51/#24374D) rounded pills with white bold text and soft drop shadow, coral/orange
  round pause button, cream ammo pill bottom-left with a hand-drawn striped ball icon. No coins, no stars preview,
  no shop on the gameplay screen (UI_SPEC). Respect safe area, 48dp touch targets, `Settings.left_handed` mirrors HUD.
- Font: an OFL font with full Polish glyphs (e.g. Fredoka, Baloo 2, Nunito) in `assets/fonts/` + license file.
  Icons: hand-made SVG (no stock icon packs). Localization via `i18n/strings.csv` (keys, `en`, `pl`).

## 4. Style guide (all visual agents)
- Toy-diorama, bright sunny seaside, crisp readable silhouettes, rounded bevels, soft shadows, varied roughness
  (cardboard 0.65–0.8, stylized glass 0.15–0.3, metal 0.2–0.4, wood 0.55–0.8, ice glossy-ish but opaque/fake).
- Palette: structure blue #28A8DF / #40B6D9, cream #F5E8D3 / #F3D5A1, green #6EAD46, orange #F39832, red #E54E42,
  navy UI #24374D, gold accent #F7C34F, coral #E76A51, teal #14A4AF.
- The background is rich but calmer/less saturated than the tower. No bloom-everything, no purple gradients.
- Mobile budget: one shadow-casting light, shared materials, ≤ ~150 draw calls for the environment, no SSR, no
  volumetrics. Animated water via a cheap shader.

## 5. SCOPE v2 (user request: "stunning, colourful, EXACTLY like the concept art, expanded, many levels, engaging")
The user overrides the GDD's "MVP = 10 levels" limit. New target:
- **3 worlds × 20 levels = 60 levels**: `boardwalk` 1–20 (concept 01), `harbor` 21–40 (concept 02: harbour market,
  fish stall with neon fish sign, striped awnings, lanterns, lighthouse, fishing boats, bunting, fruit crates,
  heavier wooden crates/cardboard boxes, gold/navy toy table look), `alpine` 41–60 (concept 03: alpine wooden
  railway station, red train, snowy peaks, viaduct, pine forest, street lamps, flower boxes, ice + wood).
  Each world must match its concept image as closely as possible in composition, palette, lighting and props
  (still no brand marks/pseudo-text). Every level is still hand-authored, stability-tested and auto-solved (incl. 3★).
- **Visual priority #1**: the game must look like the concept art — lush, saturated-but-tasteful, warm sunlight, rich
  backgrounds, chunky glossy toy products. Iterate on real screenshots side-by-side with the concept until it does.
- **Engaging features** (all optional, never pay-to-win, levels always beatable with base cannon):
  boosters (heavy / burst / bounce ball; 1 per shot, bought with coins, consumed only on a successful fire),
  cannon skins (cosmetic, coins + some unlocked by stars), star chests on the map (every 10 total stars → coin chest),
  daily reward (consecutive-day coins), slow-motion + camera nudge on the final collapsing hit, juicy combo feedback
  ("Combo ×3", "Mega smash!"), per-level best-star display, world unlock after finishing the previous world.

### v2 API additions
- `data/worlds.json` (ui owns) — each world: `id, name_key, levels:[first,last], environment_scene, music, platform_skin,
  cannon_default_skin`. Scenes: `res://scenes/world/boardwalk/Boardwalk.tscn`, `res://scenes/world/harbor/Harbor.tscn`,
  `res://scenes/world/alpine/Alpine.tscn` (environment agent; same contract as Boardwalk: sun + WorldEnvironment +
  deck collider at y=0, play lane free, no camera). Gameplay picks the environment from the level's `world`.
- Platform: `Platform.tscn` gets `func set_skin(world_id: String)` (cannon agent): boardwalk cream/coral, harbor
  red/gold/navy, alpine yellow/red/blue (per concepts), candy_works cream/pink-stripe/mint, rooftop_fair cream/orange/sky-blue.
  Cannon skins add world looks too.
- Ball: `scenes/projectile/Ball.tscn` root gets `func set_variant(id: String)` — "normal" | "heavy" | "burst" | "bounce"
  (distinct looks). VFXPool adds `func spawn_burst(pos: Vector3, radius: float)` and `func spawn_celebration(pos: Vector3)`
  (small, tasteful). AudioService adds ids "booster_select", "burst", "boing", "chest_open", "daily_reward",
  "slowmo", "mega_smash" and music "harbor", "alpine".
- `Profile` adds: `get_booster_count(id) -> int`, `buy_booster(id) -> Dictionary`, `consume_booster(id) -> bool`
  (gameplay calls at successful fire), `get_owned_skins() -> Array`, `buy_skin(id) -> Dictionary`,
  `equip_skin(id) -> bool`, `get_total_stars() -> int`, `get_world_progress(world_id) -> Dictionary`,
  `is_world_unlocked(world_id) -> bool`, `get_claimable_chests() -> int`, `claim_star_chest() -> Dictionary`,
  `get_daily_reward_state() -> Dictionary`, `claim_daily_reward() -> Dictionary`. Booster physics live in
  `data/projectile.json` (gameplay owns): heavy = mass ×3, burst = radial impulse on first contact, bounce = high restitution.
- `GameHUD` adds: `signal booster_selected(id: String)` (id "" = none), `func set_boosters(counts: Dictionary, selected: String)`
  (one compact booster button bottom-right that opens a small 3-slot picker; hidden when the player owns none),
  `func show_message(key: String)` (e.g. "MEGA_SMASH", "LAST_SHOT").
- Campaign levels and their worlds are indexed in `data/levels/index.json`. The design summary is `data/level_plan.json`.
- A level can set `platform.turn_step_degrees` to 45 or 90. Omitting it keeps the table fixed. A step starts after a nonterminal shot resolves and finishes before the next aim; terminal shots skip it. The level recipe accepts the optional keyword `turn_step_degrees`. Settled solver snapshots include the completed step count and surviving product poses.

## 6. PLATFORM: phones first — Android, then iOS (user requirement)
The game ships on phones. Android first (APK/AAB), iOS afterwards. The lead owns `export_presets.cfg`
(Android arm64-v8a + iOS) and `tools/build_android.sh`; a signed debug APK already exports in this container.
Everyone must design for touch phones:
- **Touch first.** Gameplay handles `InputEventScreenTouch`/`InputEventScreenDrag` (mouse emulation from touch is on;
  mouse only for desktop testing). One-handed portrait play, thumb-reachable controls in the lower half, ≥48dp targets.
- **Screens:** 9:16, 19.5:9/20:9 tall phones (notch/punch-hole/rounded corners → `DisplayServer.get_display_safe_area()`),
  tablets 3:4. Test screenshots at 540x960, 540x1170 and 768x1024.
- **Android back button:** `quit_on_go_back=false`; handle `NOTIFICATION_WM_GO_BACK_REQUEST` — gameplay: open pause;
  pause: resume; map: confirm-quit dialog; workshop/settings: back to map (ui agent owns the global handling in Router,
  gameplay forwards via HUD).
- **App lifecycle:** on `NOTIFICATION_APPLICATION_PAUSED` / focus out → gameplay auto-pauses, Profile flushes the save.
  Audio stops while paused.
- **Performance (mid-range Android ~2022, Vulkan Mobile renderer):** 60 FPS target, 30 FPS option; one shadow light,
  shadow distance tight; ≤ ~200 draw calls in gameplay total; textures ≤1024 (atlas 2048), imported with VRAM
  compression (ETC2/ASTC enabled); no SSR/SSAO/SSIL/volumetric fog/SDFGI (not on Mobile anyway); modest glow at most;
  particle counts small; ≤ 60–80 active rigid bodies; pooled debris. Keep the APK small (audio as OGG, no huge
  textures). Everything must also work on the **Compatibility** renderer as a fallback (avoid features it lacks, or
  guard them).
- **Haptics:** `Settings.vibrate(ms)` on shot, big hits, victory (respect setting).
- iOS later: no "quit" button anywhere (iOS forbids it), same safe-area rules.

## 7. CI (GitHub Actions) — tests must be CI-friendly
`.github/workflows/ci.yml` imports the project, runs `tools/ci/run_tests.sh` and builds a debug APK artifact on every
push/PR. The runner executes `tests/unit/run_all.gd` and every `tests/**/test_*.gd` as `godot --headless -s`.
A test script must: extend `SceneTree`, print `PASS ...`/`FAIL ...` lines, and **`quit(1)` on any failure, `quit(0)` on
success**; finish in < 5 min with no rendering. Long-running tests (e.g. 60-level solvability search) must be named
`slow_*.gd` (only run with `RUN_SLOW=1`). No test may depend on another agent's unfinished scene — guard with
`ResourceLoader.exists()` and print `SKIP ...`.

## 8. Play lane v2 (supersedes the |x| < 2.3 rule in §2)
The v1 lane covered the whole visible foreground (9:16 horizontal FOV is only ~27°), which made the concept's
foreground crates/flower boxes impossible. New rule (`Arena.LANE_*`): keep free **|x| < 1.6 for z ∈ [-2.2, 2.2]**
(table + fall zone) and **|x| < 0.85 for z ∈ [2.2, 7.5]** (cannon + shot line). Beside the cannon lane (z > 2.2)
props are welcome — like the concept's crates, flower boxes, planters at the screen edges — but must stay below
y = 1.3 so they never hide the tower. Decorations still have no colliders (falling products may visually clip
through them — acceptable, keep props near the table low).
