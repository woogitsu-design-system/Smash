# cannon agent (props + VFX + audio) — hand-over

## Water pass (splash VFX + audio) — newest
- `VFXPool.spawn_splash(pos: Vector3, size: float)` — `pos` is a point on the water surface, `size` 0..1 (0.15 crumb,
  0.4 can, 1 crate). Two new pooled kinds (5 emitters each, pool is now 41 one-shots + 2 trails): `SPLASH` = 18 white/cyan
  "dot" droplets thrown up in a 38 deg crown, `RIPPLE` = two "ring" quads lying flat on the water (PlaneMesh +
  non-billboard, double-sided variant of the shared ring material) that spread and fade in 0.9 s; plus a foam `PUFF`
  for size > 0.3. Same style / constraints as the rest (unshaded, vertex colour, nothing allocated after `_ready()`).
- `AudioService.play_splash(size, position)` — `splash.ogg` (light) or `splash_big.ogg` (size >= 0.6), volume -14..-1 dB
  and pitch 1.25..0.94 by size, 90 ms cooldown, uses the impact voices. `AudioService.play_crack(material, impulse,
  position)` — `crack_<material>.ogg` when it exists (`crack_wood`), else a firm `play_impact`. The three recordings were
  made by the lead with ElevenLabs (not `tools/audio/synth.py`) and are loaded by id like every other sound
  (`ResourceLoader.exists`, missing = silent).
- Callers: `scripts/gameplay/water_service.gd` (splash), `destruction_service.gd` (crack on the first damage stage).

## Session 2 progress log (VFX/audio pass — newest state wins over the older text below)
- DONE + tested: `scripts/vfx/vfx_pool.gd` — 31 pre-built one-shot CPUParticles3D (8 kinds: flash, puff, dust, chip,
  splinter, drop, ring, sparkle) + 2 continuous trail emitters; billboard quads, 6 procedural 32px textures, unshaded
  vertex-colour materials (Mobile + Compatibility safe); zero allocation after `_ready()`. Extra helpers:
  `get_active_count()`, `get_pool_size()`, `is_trail_active()`.
- DONE: `tools/audio/synth.py` (numpy + ffmpeg libvorbis) -> `assets/audio/*.ogg` (46 files, ~790 KB): cannon_fire,
  cannon_aim_tick, impact_<material>_a/b (cardboard, plastic, glass, metal, ice, wood, rubber, deck),
  break_<glass|ice|cardboard|wood|plastic|metal>, UI (click, back, pause, buy, error, star, coin, whoosh,
  booster_select, chest_open, daily_reward), burst, boing, slowmo, mega_smash, combo, victory, defeat,
  music_<boardwalk|menu|harbor|alpine> (seamless loops). Regenerate: `python3 tools/audio/synth.py [sfx|music]`.
- DONE + tested: `scripts/autoload/audio_service.gd` — same API as the stub plus `has_sound(id)`, `is_music_playing()`,
  `get_music_id()`, `get_active_impact_voices()`. 8 round-robin sfx voices, 6 impact/break voices (hard cap), 70 ms
  per-material + 20 ms global impact cooldown, volume (-16..0 dB) and pitch (1.12..0.9) by impulse/6, material aliases
  (platform->deck, special->plastic), music loop flag set at runtime (the .import files are not versioned), follows
  `Settings.changed` (`sfx_enabled`, `music_enabled`; the track is remembered and resumes), stops sfx + pauses music on
  `NOTIFICATION_APPLICATION_PAUSED` / `FOCUS_OUT`, resumes on `RESUMED` / `FOCUS_IN`. Missing files = silent no-op.
- DONE: `tests/cannon/test_cannon.gd` extended (pool size constant after 400 spawns, emitters really emitting, trail
  auto-detach, effects return to the pool; all 46 sounds load, voice cap, settings + lifecycle). Full suite
  `tools/sandbox.sh cannon import && tools/ci/run_tests.sh /tmp/ssbox/cannon` = 8/8 PASS (session 2).
- The VFX/audio "Not done" bullets further down are OBSOLETE; the prop/art problems and TODOs there still stand.

### Gaps left by session 2 (in priority order)
1. **Seen once, never heard.** One render exists: `docs/screenshots/cannon/vfx_all_f2.png` (showcase `SHOWCASE_VIEW=vfx
   SHOWCASE_FX=all SHOT_CALL=shot_fx SHOT_EXTRA=2,<png>`, Mobile renderer) — puffs, chips, splinters and drops render.
   NOTE lavapipe frames are ~100+ ms, so capture <= 2-3 frames after spawning or the one-shots are already gone.
   From that frame: puffs read a bit large/washed-out and splinters/chips too pale (try lower puff `size` 0.24->0.18,
   alpha 0.8->0.6, darker `COL_WOOD`/`COL_CARDBOARD`). Flash/ring/sparkle/trail and the real in-game look (Gameplay.tscn
   impact frame) were NOT reviewed. The sounds were synthesized blind: listen on a device, then tune `finish(..., peak)`
   in `synth.py` and `MUSIC_DB` in the service.
2. `play_sfx_3d` ignores the position (plain non-positional player); fine for the fixed portrait camera.
3. The music is a generated pentatonic mallet loop per world (seeded) — pleasant-by-construction, not composed.
4. (done) `docs/ASSET_LICENSES.md` has the VFX/audio lines.
5. VFX textures/materials are per-VFXPool instance (not static, to avoid leak warnings at exit) — one pool per scene.
6. Headless runs print "N resources still in use at exit" (cached audio streams held by the autoload) — harmless.

Status: **stopped early by the lead** (team limited to 2 concurrent agents). Props are modelled, scripted and
tested; VFX and audio are API-complete **stubs**. Nothing is committed.

## Done
| What | Where | Notes |
|---|---|---|
| Mesh toolkit | `tools/cannon/meshkit.py` | numpy only: filleted lathes, rounded boxes, bevelled extrusions (ear-clipped caps), gears, auto-smooth normals with crease angle, OBJ writer with palette UVs |
| Prop builder | `tools/cannon/build_props.py` | single source of truth for geometry, skins and scenes. Regenerates everything listed below |
| Meshes | `assets/cannon/meshes/*.obj` (+ `.mtl`) | platform, cannon_base, cannon_yaw, cannon_barrel, ball, emblem_studs / emblem_compass / emblem_zigzag |
| Materials | `assets/cannon/materials/toy_{cannon,platform,ball}.tres` | ONE StandardMaterial3D per prop; default palette embedded (visible in the editor without scripts) |
| Palette table | `scripts/cannon/toy_palettes.gd` (`ToyPalettes`, **generated**) | 8 cannon skins, 3 platform skins, 4 ball variants |
| Palette runtime | `scripts/cannon/toy_palette.gd` (`ToyPalette`) | builds + caches the shared material per skin |
| Platform | `scenes/platform/Platform.tscn`, `scripts/cannon/toy_platform.gd` (`ToyPlatform`) | StaticBody3D layer 1 (mask 2,3,4), friction 1.0 / bounce 0, top collider cylinder r 1.13 with top at y = 0.80, pedestal + base cylinders. `set_skin("boardwalk"|"harbor"|"alpine")` |
| Cannon | `scenes/cannon/Cannon.tscn`, `scripts/cannon/toy_cannon.gd` (`ToyCannon`) | `Base/Yaw/Pitch/Barrel/Muzzle`; full contract API + `aim_rest`, `get_muzzle_transform`, `is_aim_settled`, `get_skin`. Skins: default, sunset, mint, ocean, festival, midnight, harbor, alpine |
| Ball | `scenes/projectile/Ball.tscn`, `scripts/cannon/toy_ball.gd` (`ToyBall`) | radius 0.12, `set_variant("normal"|"heavy"|"burst"|"bounce")` |
| VFX pool (stub) | `scenes/vfx/VFXPool.tscn`, `scripts/vfx/vfx_pool.gd` (`VFXPool`) | all 7 contract methods exist and are no-ops; joins group `vfx_pool` |
| Showcase | `scenes/cannon/CannonShowcase.tscn` + `cannon_showcase.gd` | screenshot stage, see below |
| Test | `tests/cannon/test_cannon.gd` | CI-friendly (PASS/FAIL, exit code), 41 checks pass, 2 SKIPs for the stubs |

### How the props work
- Every prop mesh has **one surface**. Each triangle's UV points at one texel of a 16×1 palette, so a skin is just
  three tiny textures (albedo, roughness/metallic, emission) built at runtime by `ToyPalette.get_material(kind, id)`
  and cached/shared between instances. Geometry and colliders never change. Draw calls: platform 1, ball 1,
  cannon 4 (base, yaw, barrel, one visible emblem).
- The medallion emblem on the breech is one of three small meshes (`EmblemStuds`, `EmblemCompass`, `EmblemZigzag`);
  `set_skin` toggles which is visible (harbor = compass rose, alpine = zig-zag spark — both original shapes).
- `ToyCannon`: the cannon stands on a tall turntable pedestal because the contract camera cuts the frame at
  y ≈ 0.75 at the cannon's depth; pivot at y = 0.985, muzzle 0.62 m in front of it (y ≈ 1.11 at the 12° rest pitch).
  Aim is exponentially smoothed in `_process` (`aim_rate`), limits yaw ±60°, pitch −6°…78°. `fire()` snaps to the
  requested aim, runs an analytic recoil (no tweens/allocations), calls `spawn_muzzle` on the first node in group
  `vfx_pool`, plays `cannon_fire` through `/root/AudioService` and emits `fired`. `get_muzzle_position/forward` are
  computed from the aim angles, so they do not move with the recoil. A soft `cannon_aim_tick` plays every 6° of travel.

### Regenerating
```
python3 tools/cannon/build_props.py      # meshes, materials, toy_palettes.gd, Platform/Cannon/Ball .tscn
tools/sandbox.sh cannon import
tools/sandbox.sh cannon run -s res://tests/cannon/test_cannon.gd
tools/sandbox.sh cannon shot res://scenes/cannon/CannonShowcase.tscn /home/user/Snack-smash/docs/screenshots/cannon/showcase.png 20 540x960
```
`Platform.tscn`, `Cannon.tscn`, `Ball.tscn` and `toy_palettes.gd` are **overwritten** by the builder — change the
builder, not the outputs. Skin colours live in `CANNON_SKINS` / `PLATFORM_SKINS` / `BALL_VARIANTS` at the top of
`build_props.py`.

Showcase env vars: `SHOWCASE_VIEW` = game | closeup | side | front | table | ball | vfx | skins | platforms | balls,
`SHOWCASE_SKIN`, `SHOWCASE_WORLD`, `SHOWCASE_AIM="yaw,pitch"`, `SHOWCASE_ENV=1` (use the real world scene if present),
`SHOWCASE_FX`; `SHOT_CALL=shot_fire` / `shot_fx` + `SHOT_EXTRA=<frames>,<png>` of `tools/shot.gd`.

## Not done
- **Audio: nothing.** `scripts/autoload/audio_service.gd` is still the lead's original stub (old id list, no v2 ids,
  no buses, no lifecycle handling). `tools/audio/` and `assets/audio/` do not exist. There is no audio regeneration
  step yet.
- **VFX: stub only** (no particles, no pooling, no `shaders/vfx`, no `assets/vfx`).
- **Art iteration:** only ONE render was looked at (`docs/screenshots/cannon/wip_game.png`, contract camera,
  default skin). Close-ups, the other 7 cannon skins, harbor/alpine platforms, the 3 non-default balls and the
  recoil animation have never been rendered or reviewed.
- `docs/ASSET_LICENSES.md` has a cannon section (all original, no external assets so far).

## Known problems in what exists
1. **Triangle budget exceeded.** Cannon = 13 086 tris (base 3 180, yaw 6 680, barrel 3 032, emblem 194) against the
   4–10k budget; platform 7 372. The yaw mesh (two wheels + turntable) is the main offender.
2. **Composition in the game view** (`wip_game.png`): the muzzle overlaps the front of the table rim/pedestal, the
   wheels read too large and thin, and the turntable is barely visible. Colours look washed out next to the concept
   (partly the showcase's own tonemap/sky, which is a placeholder).
3. The sandbox render log printed `Vulkan ... Forward+` although `project.godot` asks for the Mobile renderer —
   not investigated; screenshots may not be representative of the Mobile renderer.
4. `clearcoat` is enabled on the palette material; not checked on the Compatibility renderer.
5. OBJ import prints a harmless `Ambient light for material 'toy' is ignored` warning per mesh (drop the `Ka` line
   in `Model.write_obj`).

## TODO (in order)
1. **Tri budget:** in `build_props.py` lower `fillet_n` 3→2, wheel `seg` 28→20, turntable `seg` 48→36, base 32→24,
   platform slab 60→40 segments (keep `blocks*2`), drop the hidden underside faces. Target cannon ≤ 9k, platform ≤ 4k.
2. **Art pass on the cannon, side by side with concept 01** (`SHOWCASE_VIEW=game`, `closeup`, `side`, `front`):
   chunkier/thicker wheels with smaller radius, lower/shorter barrel so the muzzle top stays under the table rim
   (about 25 % of screen height), make the cream/coral turntable read at the bottom corners, check the medallion
   and knob from behind. Then render `SHOWCASE_VIEW=skins` and tune the 8 palettes; `platforms` and `balls` likewise
   against concepts 02/03.
3. **Check on the Mobile and Compatibility renderers** (see problem 3/4) and fix the showcase lighting so it is a
   fair comparison, or use `SHOWCASE_ENV=1` once the environment scenes exist.
4. **VFXPool** (`scripts/vfx/vfx_pool.gd`): planned design — pre-instanced `CPUParticles3D` groups per effect,
   round-robin reuse, `one_shot` + `restart()`, no `amount` changes at runtime (scale/speed carry `strength`),
   billboard sprites (soft puff, 4-point glint, ring, droplet) generated procedurally into `assets/vfx/` or a small
   `shaders/vfx` shader, small 3D chunk meshes for shards/chips/splinters built once. Effects: impact flash +
   sparkles, break per material (cardboard dust + paper bits, glass shards + glints + tinted drops, ice chips +
   mist, plastic/metal drops, wood splinters), muzzle puff ring, deck dust ring, ball trail that follows the target
   from `_process` and releases itself when `is_instance_valid(target)` fails, `spawn_burst` shockwave ring,
   `spawn_celebration` small sparkle. Then extend the test (spawns reuse nodes, child count stays constant).
5. **Audio synthesis** in `tools/audio/` (numpy; no scipy in the container, use FFT filtering / modal synthesis;
   `ffmpeg` is available for OGG): ids `click back buy error star coin pause cannon_fire cannon_aim_tick victory
   defeat combo whoosh booster_select burst boing chest_open daily_reward slowmo mega_smash`, impact variants and
   break sounds for `cardboard plastic glass metal ice wood rubber deck platform`, music loops `boardwalk menu
   harbor alpine` (OGG, seamless — render with wrap-around tails). Short SFX as WAV, longer ones and music as OGG;
   keep the total small. Looping must be set in code (`.import` files are not synced into the sandboxes).
6. **AudioService** (`scripts/autoload/audio_service.gd`): keep the stub's API, add buses in code (Music, SFX),
   player pools, impact voice limit (~6) with per-material cooldown and impulse → volume/pitch, variant
   randomisation, `Settings.sfx_enabled` / `music_enabled` + `Settings.changed` (access defensively), music
   pause/duck on `NOTIFICATION_APPLICATION_PAUSED`, fallback to non-positional playback when there is no Camera3D.
7. Final screenshots at 1080×1920 into `docs/screenshots/cannon/` (game view, close-ups, all skins, VFX frames),
   update `docs/ASSET_LICENSES.md` and this file.

## Session 3 log (2026-11-29: tri budget + table overlap) — newest state wins
- Step 1 DONE — triangle budget. Before: 13 086 (base 3 180 + yaw 6 680 + barrel 3 032 + studs emblem 194; 13 220 with
  all three emblems). After: **9 594** (base 2 100 + yaw 4 996 + barrel 2 304 + studs 194; **9 728** with all three
  emblems, counted in-engine). Generator only (`tools/cannon/build_props.py`: `BARREL_SEG` 32->28, `BASE_SEG` 32->24,
  `DECK_SEG` 48->40, `WHEEL_SEG` 28->22, `CANNON_FILLET` 3->2, rim studs 8->6 sides, trunnion drums 20->16).
  Bounds, `PIVOT_Y`, `MUZZLE_Z`, `Cannon.tscn`, platform (7 372, not asked) and ball are unchanged; no logos/text.
  `tests/cannon/test_cannon.gd` asserts the budget in-engine and the launch geometry (pivot y 0.985, muzzle 0.62).
  Renders: `docs/screenshots/cannon/after_tris_closeup.png`, `after_tris_side.png` (showcase lighting is a placeholder).
- Step 2 — placement check, real Gameplay scene, levels 1 / 21 / 41. Physically nothing overlaps: the base stands on
  the deck (y = 0) in all three worlds and no scenery touches the turntable
  (`after_placement_topdown_1_21_41_side21.png`). The real problem is on screen: the barrel is between the camera and
  the table. `tools/cannon/overlap_sweep.py` (mirrors `GameCameraRig.compute_framing`) gives, 9:16: table base bottom
  78.4 % of the screen height, rim bottom 72.0 %, table top 68.4 %; barrel top 70.7 % at the old 12 deg idle (over the
  rim), 73.4 % at 0 deg, 67.7 % at 30 deg.
- Step 3 DONE (in lane, shots unaffected) — `scripts/cannon/toy_cannon.gd`: `rest_pitch_deg` 12 -> 0 (level idle
  barrel) and `return_to_rest_delay` = 0.75 s: after `fire()` the barrel sinks back to idle at `rest_return_rate`
  (5/s, no ratchet ticks); `aim_at_direction()` / `aim_rest()` cancel it; <= 0 keeps the last aim. Tested.
  Result: idle frames show the whole rim, table top and tower in all three worlds
  (`before_level_{01,21,41}.png` vs `after_level_{01,21,41}.png`).
- **NOT solved, needs another lane:** the idle barrel still covers the front of the table's pedestal/base (~5 % of the
  screen height), and while the player aims the barrel is over the rim from ~7 deg and over the first product row
  from ~25 deg (`*_aim.png`, `after_level_01_pitch30.png`). Clearing it means lowering the pitch pivot (or moving the
  cannon / camera), which shifts every trajectory behind the level proofs -> `docs/requests/cannon-to-gameplay.md`
  (options A/B/C with mock renders `mock_pivot-*.png`; recommended A: pivot 0.985 -> 0.735 (-0.25; -0.20 has no
  margin), then re-solve). If A is accepted: change `PIVOT_Y` in `build_props.py` and shorten the pedestal profile in
  `build_cannon_base()` / the deck heights in `build_cannon_yaw()` by the same amount, update the launch-geometry assert in the test.
- Seen in the real scene: `after_level_01_fire.png` (shot) and `after_level_01_after_shot.png` (130 frames later: barrel
  level again, table uncovered). The auto-return is NEW behaviour nobody asked for: `return_to_rest_delay = 0` turns it
  off. The level idle barrel also shows in the workshop (`scripts/ui/workshop_stage.gd` uses `Cannon.tscn`); not rendered.
- For the lead: HANDOVER.md "Next steps" item 4 and the CONTRACTS.md line "muzzle roughly at y = 1.0-1.2" are out of
  date (idle muzzle is now at y = 0.985).
- Tools: `tools/cannon/inspect_shot.gd` (free or game camera render of the real Gameplay scene, `SS_CANNON_OFFSET`
  mock), `tools/cannon/overlap_sweep.py [camera_dy] [pivot_dy] [cannon_dz]`.
- Tests: `tools/sandbox.sh cannon import && tools/ci/run_tests.sh /tmp/ssbox/cannon` = 12/12 PASS (before the last
  doc-only edits; cannon test re-run after every code change).
- "Known problems" 1 and 2 in the older text below are superseded by this log.

## Session 5 log (2026-11-29: break / splash VFX review in the real scene) — newest state wins
- Tool: `tools/cannon/vfx_review.sh <level> <what> <out.png> [frames] [crop]` (+ `vfx_review.gd`, `vfx_sheet.py`): loads
  the real `Gameplay.tscn`, calls `DestructionService.shatter()` / `dent()` on the topmost product of a material (real
  debris + VFX + audio path) or `VFXPool.spawn_splash`, renders at 540x960 `--fixed-fps 60` and builds a contact sheet of
  2x crops (default frames 2,6,12,20,30,45,62). `RENDER=gl` = OpenGL Compatibility, `SS_CAM=close` = close water camera,
  `SYNC=0` = reuse `/tmp/ssbox/vfx`. `<what>`: `break:<material>[:<product_id>]`, `crack`, `crackbreak`, `splash:<size>[:<x>]`,
  `fx:<material>:<#tint>`. One sheet takes ~1 min on lavapipe.
- Sheets: `docs/screenshots/vfx/before_*.png`, `after_*.png` (+ `after_*_full.jpg` = whole phone frame at 0.1 s),
  `gl_*.png` (Compatibility renderer, taken just before the last two small tweaks: chip shade 0.74 -> 0.8, splash height).
- Seen before: nothing was too big / long / noisy - the opposite. The debris meshes (products lane) carry the break; the
  particles were close to invisible: pale glass / ice chips on sky and ice, additive glass flash invisible on a bright
  background, metal break = nothing readable, plastic bottle = a few chips + two grey blobs, milk carton = brown smoke.
  All effects are gone by 0.75 s (splash rings 0.9 s).
- Changed in `scripts/vfx/vfx_pool.gd` (public API unchanged, `Kind` order unchanged):
  - chip / splinter textures are two-tone (lit facet 1.0, shaded 0.8 / 0.72 in the texture RGB) - toy shards that read on
    any background; chip base size 0.085 -> 0.1.
  - glass: additive flash -> small crisp white STAR (0.34), chips near-white (`COL_FROST` + 25 % tint), drops x1.15.
  - ice: small STAR (0.3) + frosty white chips + white mist (was ice-blue on blue).
  - metal (cans, tins): warm flash + small STAR (0.32) + paint flakes with more tint.
  - plastic bottle: chips + 12 drops of the drink (tint) instead of the puff.
  - cardboard: light paper-dust puff (`COL_PAPER`) instead of brown.
  - `spawn_impact`: two calls within 6 physics frames (0.1 s) and 0.6 m share one flash + star (ball first contact + crack/dent reported
    the same hit twice).
  - NEW `spawn_crack(material, pos, tint)`: small splinters / chips + a little dust, no flash. NOT called by the game yet
    (`docs/requests/cannon-to-gameplay.md`, bottom); the crack currently shows the impact star + the crate's `Damaged` look.
  - splash: droplets 0.085 -> 0.095, speed 4.4 -> 5.0 with a flatter size curve (0.65 + 0.6 s), lifetime 0.75 -> 0.9.
    Close up it reads well. From the game camera a splash right behind the deck was NOT visible in any frame (hidden by
    deck / fence / scenery) - `after_splash_10.png`; not fixable in the VFX.
  - STAR pool 3 -> 5 (breaks use it now). Pool = **46 one-shots + 2 trails** (`get_pool_size()` 48; was 44 + 2 - the older "41" / "36" figures in this file are stale), worst case all
    emitters live = **347 particles** (was 345); the test asserts <= 360.
- Particles per effect: glass 23 (1 star + 10 chips + 12 drops), ice 16, cardboard 15, plastic 22 (was 15), metal 12
  (was 11), wood 14, crack 14 (wood), impact <= 7, splash 20 (25 with foam puff for size > 0.3). No new textures (7
  procedural, 32 px, star 64 px), no shaders, unshaded vertex colour.
- Compatibility renderer: verified from the log line `OpenGL API 4.5 ... - Compatibility`; star (`no_depth_test`),
  additive flash, flat ripple rings, chips and drops all render like on Mobile (`gl_*.png`). llvmpipe only, no real GLES3 phone.
- Not VFX, for other lanes: products above a shattered *sleeping* support hang in the air in the review tool (request
  file, item 2); the cola bottle label has a round badge with a digit-like glyph (`after_glass_cola.png`) - products lane
  should check it against the "no logos or text" rule.
- Real shots after the change (`tools/polish/shot_seq.gd`, `debug_fire`): `after_real_shot_level08_crate.png` (ball at
  a crate: ONE star, crate cracks) and `after_real_shot_level19.png` (glass-heavy level: one bottle breaks, star + drops,
  no pile-up). A multi-break collapse was not captured.
- Tests: `tools/sandbox.sh vfx import && tools/ci/run_tests.sh /tmp/ssbox/vfx` = 12/12 PASS (`test_cannon.gd` now also
  checks `spawn_splash` / `spawn_crack`, the particle budget and the merged star).

## Session 4 log (2026-11-29: pivot lowered to 0.735, option A) — newest state wins
- Lead picked option A of `docs/requests/cannon-to-gameplay.md`: **pitch pivot y 0.985 -> 0.735** (z 3.6 and the
  0.62 m muzzle unchanged). Gameplay set `data/projectile.json` launch.pivot to [0, 0.735, 3.6] and re-solves the
  levels in parallel.
- `tools/cannon/build_props.py`: `PIVOT_Y = 0.735`; new `WHEEL_R`, `DECK_Y = PIVOT_Y - WHEEL_R` (turntable top 0.485)
  and `BASE_TOP = DECK_Y - 0.095` (0.39). Everything on the turntable (deck, studs, sled, bumper, cheeks, drums, wheels)
  is now derived from `DECK_Y` / `PIVOT_Y`, so it moved down 0.25 as one piece. The pedestal (`build_cannon_base`) is a
  re-proportioned short version, not a squashed one: same foot and bolt ring, one collar, a shallow waist
  (0.178..0.296) and the flare + gear under the turntable; height 0.64 -> 0.39, sole still at y = 0 on the deck.
  Barrel, emblems, platform, ball, materials and palettes are byte-identical.
- Regenerated: `assets/cannon/meshes/cannon_base.obj`, `cannon_yaw.obj`, `scenes/cannon/Cannon.tscn` (Pitch y 0.735).
  Triangles: base 2196 + yaw 4996 + barrel 2304 + emblems 194/90/44 = **9 824** (test counts all three emblems; <= 10 000).
- `scripts/cannon/toy_cannon.gd` `_pitch_rest` default 0.735; `tests/cannon/test_cannon.gd` asserts pivot y 0.735,
  muzzle 0.62.
- `tools/cannon/overlap_sweep.py`: baseline pivot is now 0.735 and the header prints the absolute pivot, so
  **`overlap_sweep.py` with no arguments = the old `0 -0.25 0`** (identical output, checked). Result: idle barrel top
  at 79.7-80.1 % (9:16) / 73.8-74.2 % (9:20) vs. table base bottom 78.4 % / 72.7 % = clear by 1.1-1.7 % of the screen;
  touches the base bottom from 6 deg (boardwalk) / 12 deg (harbor, alpine); at 30 deg 74.4-75.0 % (9:16) = only the
  base/pedestal front, never the rim (72.0 %) at any pitch up to 50 deg (73.2 %).
- Renders (real Gameplay scene, game camera, 540x960): `docs/screenshots/cannon/pivot735_level_{01,21,41}_idle.png`,
  `pivot735_level_{01,21,41}_aim30.png`; pedestal look: `pivot735_side.png`, `pivot735_closeup.png` (free camera).
  Idle: whole table incl. its base visible in all three worlds. 30 deg: the muzzle overlaps the lower front of the
  table's base only. On 9:16 the turntable is mostly below the frame (barrel, wheels and the disc's far edge remain).
- For the lead (not cannon lane): CONTRACTS.md line 51 "muzzle roughly at y = 1.0-1.2" is stale (idle muzzle y 0.735);
  the workshop (`scripts/ui/workshop_stage.gd`) shows `Cannon.tscn`, now 0.25 m shorter - not re-rendered.
- Tests: `tools/sandbox.sh cannon import && tools/ci/run_tests.sh /tmp/ssbox/cannon` = 12/12 PASS (slow solution-replay tests not run: RUN_SLOW unset; they need the re-solved levels).

## 2026-11-29 — platform skins for worlds 4-5, music ids
- `tools/cannon/build_props.py` `PLATFORM_SKINS`: **`candy_works`** (cream top, pink/white candy-stripe rim via
  `rim_a`/`rim_b`, mint hoop + drum, pastel pink pedestal) and **`rooftop_fair`** (cream #FFF1D8 top, orange #F39832 /
  cream rim, sky-blue #28A8DF hoop + drum, orange pedestal, gold rivets). Regenerated: only
  `scripts/cannon/toy_palettes.gd` changed (`platform.obj`, `Platform.tscn`, `.tres` byte-identical → colliders and
  level hashes untouched). `toy_platform.gd`: `SKINS` + header list the two ids; unknown ids still fall back to boardwalk.
- Audio: nothing to map. `play_music(id)` loads `assets/audio/music_<id>.ogg` (or `.wav`), and `data/worlds.json`
  already uses `candy_works` / `rooftop_fair`, so the lead only drops `music_candy_works.ogg` / `music_rooftop_fair.ogg`
  into `assets/audio/`; until then the boardwalk track plays. Doc comment of `play_music` updated. When the files
  arrive, add both ids to the required list in `tests/cannon/test_cannon.gd` (`ids`).
- `tests/cannon/test_cannon.gd`: each of the 5 platform skins is applied and read back, a collider fingerprint
  (shape class/size/transform) must be identical before and after; `play_music` for the two new ids + an unknown id
  is remembered and audible (own file or fallback).
- New dev tool `tools/cannon/world_skin_shot.gd` (real Gameplay scene of level N moved into another world: scene +
  table skin + camera world). Renders: `docs/screenshots/cannon/skin_candy_works_level_01.png`,
  `skin_rooftop_fair_level_01.png`. Camera: the boardwalk fallback framing is fine in both (whole table + base
  visible, tower centred) → no `WORLD_TWEAKS` entry added.
- Tests: `tools/sandbox.sh skin import && tools/ci/run_tests.sh /tmp/ssbox/skin` = 15/15 PASS incl.
  `tests/gameplay/test_level_hashes.gd` (slow tests not run).
- For the lead: CONTRACTS.md §"Platform" skin list (line ~211) does not mention the two new skins.
