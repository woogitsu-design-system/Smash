# ui agent — status & handover

Stopped early on the lead's request (team limited to 2 concurrent agents). Everything listed under **Done** is
parse-clean, imports without script errors (`tools/sandbox.sh ui import`) and is covered by the unit tests where it
is logic. Everything under **TODO** has NOT been started unless it says "in progress".

## Done

### Autoloads (public API of the stubs kept, v2 API from CONTRACTS §5 added)
- `scripts/autoload/profile.gd` — orchestrates the services in `scripts/meta/`; every mutation is ONE atomic file write.
  - v1 API: `get_coins, get_power_level, get_ammo_level, get_energy_multiplier, get_bonus_shots, get_best_stars,
    is_level_completed, is_level_unlocked, get_highest_unlocked_level, get_equipped_skin, commit_level_result,
    buy_upgrade` + signals `coins_changed, reward_committed, purchase_committed`.
  - v2 API: `get_booster_count, get_booster_counts, get_booster_cost, buy_booster, consume_booster, get_owned_skins,
    get_skin_ids, get_skin_info, buy_skin, equip_skin, get_total_stars, get_world_progress, is_world_unlocked,
    get_worlds, get_world_of_level, get_claimable_chests, get_chest_state, claim_star_chest,
    get_daily_reward_state, claim_daily_reward, get_current_level, get_max_level, get_best_shots,
    get_upgrade_info, flush` + signals `boosters_changed, skin_changed, chest_claimed, daily_claimed,
    profile_loaded, save_failed`.
  - `commit_level_result(attempt_id, level, stars, shots)` is idempotent per attempt id (ids + results are persisted,
    last 24), returns `{ok, attempt_id, level_id, stars, shots_used, previous_best, first_clear, new_stars,
    coins:{base,stars,milestone,total}, balance, unlocked_level, next_level (0 = none), highest_unlocked_level,
    total_stars, chests_claimable, world_completed, world_unlocked}`. `stars < 1` or an unknown level → `ok:false`,
    nothing paid.
  - Save path override for QA: env `SNACK_SAVE_PATH`. `Profile.debug_set_state({...})` changes the in-memory save
    without writing (for preview scenes/screenshots). Flushes on app pause / close / back.
- `scripts/autoload/settings.gd` — music/sfx/haptics/language/fps/left_handed, validated `set_value`, `toggle`,
  persisted atomically in `user://settings.json` (env `SNACK_SETTINGS_PATH`), default language from the OS locale,
  applies `TranslationServer.set_locale` and `Engine.max_fps`, registers translations, `import_legacy()` for the
  settings block of a v1 save. Debug env overrides (not persisted): `UI_LANG=pl|en`, `UI_LEFT=1`.
- `scripts/autoload/router.gd` — iris-wipe transition on its own CanvasLayer (threaded scene load, resets
  `paused`/`time_scale`), `play_level, go_to_map, go_to_workshop, reload_level, go_to, current_level_id,
  map_world_hint`, `toast(text)`, global back handling (`push_back_handler(owner, callable)`, `handle_back()`,
  Android `NOTIFICATION_WM_GO_BACK_REQUEST` + `ui_cancel`), `can_quit()/quit_game()` (never on iOS).
  Missing target scene or level file → toast "level still being built", no crash.

### Meta services (`scripts/meta/`, pure, no autoload dependencies)
`json_store.gd` (atomic tmp+verify+rename, `.bak`), `save_repository.gd` (schema v2, v1→v2 migration, sanitizer,
corrupt → backup → defaults, keeps `.corrupt` copy, refuses unknown future schema), `economy_service.gd` (GDD §5
maths, prices from `data/economy.json`), `progression_service.gd` (unlocks, stars, worlds from `data/worlds.json`),
`inventory_service.gd` (upgrades / boosters / skins), `bonus_service.gd` (star chests, 7-day daily reward with
missed-day reset and clock-rollback guard), `localization.gd`.

### Data
- `data/economy.json` schema v2: boosters heavy 100 / burst 150 / bounce 120; skins sunset 400, ocean 900,
  midnight 1800 (coins), mint (25★) and festival (75★) star rewards; star chest every 10★ paying
  `min(75 + 5·(n−1), 150)`; daily cycle 20/30/40/50/60/80/150.
- `data/worlds.json` schema v2: boardwalk 1–20, harbor 21–40, alpine 41–60 with the §5 fields + `unlock`, `palette`.
- `i18n/strings.csv`: 101 keys, EN + PL, for every planned screen (HUD, results, map, chest, daily, workshop,
  boosters, skins, settings, quit dialog).

### UI kit
- `assets/fonts/Baloo2.ttf` + `Baloo2-OFL.txt` (OFL; Polish glyphs verified — Fredoka was rejected, it lacks ą/ę/ś…).
- `scripts/ui/chunky_style.gd` (`ChunkyStyle`, a scripted `StyleBox`: shadow, rim, bottom lip, face, gloss, pressed
  state), `scripts/ui/ui_kit.gd` (`UIKit`: palette, font weights, labels, icon loader, style kinds
  navy/cream/card/paper/teal/coral/orange/yellow/green/disabled/slot/white, panels, buttons, pop/punch/shake/fade/
  count-up tweens, `format_int`, safe-area insets incl. debug `UI_SAFE=l,t,r,b`, `build_theme()`),
  `scripts/ui/chunky_button.gd` (`ChunkyButton`: press sink, bounce, click sfx, haptic tick).
- 32 hand-written SVG icons in `assets/ui/icons/` (list in `docs/ASSET_LICENSES.md`).

### HUD (functional baseline, not final polish)
- `scenes/ui/HUD.tscn` + `scripts/ui/hud.gd` (`class_name GameHUD`), full contract API: signals `pause_pressed,
  retry_pressed, next_pressed, map_pressed, resume_pressed, booster_selected`; `setup, set_goal_progress, set_shots,
  set_aiming, show_combo, show_message, set_boosters, show_pause, show_victory, show_defeat`.
  Navy level + goal pills, orange pause button, cream ammo pill with striped ball, aim hint only while aiming,
  pause / victory (stars pop in, exact coin breakdown from the result dict, Next dominant / Replay / Map) /
  defeat (Retry / Map, no shop) cards, booster button (hidden when none owned), safe-area margins, left-handed
  mirroring, PL/EN, works while the tree is paused, back button handling. Buttons whose signal has no listener fall
  back to Router so nothing is dead in previews.
- `scenes/ui/HUDPreview.tscn` + `scripts/ui/hud_preview.gd` — harness, state via env `UI_STATE`
  (`play|aiming|combo|pause|victory|victory_replay|defeat|boosters`).
- Real screenshots: `docs/screenshots/ui/hud_play_en.png`, `hud_pause_pl.png`, `hud_victory_pl.png`,
  `hud_victory_en_tablet.png` (768x1024), `hud_defeat_pl.png`, `hud_boosters_pl.png`,
  `hud_boosters_lefthanded_pl.png` (540x1170).

### Tests
`tests/unit/run_all.gd` (+ `unit_case.gd`, `test_economy.gd`, `test_save.gd`, `test_progression.gd`,
`test_inventory.gd`, `test_bonus.gd`, `test_settings.gd`, `test_data.gd`): 64 tests / 436 assertions, all green,
~0.4 s, temp save paths under `user://unit_tmp/`, exits 0/1, PASS/FAIL lines (CI-friendly).
Run: `tools/sandbox.sh ui run -s res://tests/unit/run_all.gd` or `tools/ci/run_tests.sh /tmp/ssbox/ui`.
Covers every TEST_PLAN economy/save case: L1 3★ = 175, replay = 0, 2★→3★ = 25, first L10 2★ = 300, milestone not
repaid, insufficient balance rejected, max tier, idempotent commit (also across restart), single-write commit,
atomic save + backup, corrupt recovery (backup, then defaults), migration from `data/save_example.json` (v1).

## How to render
`UI_STATE=victory UI_LANG=pl tools/sandbox.sh ui shot res://scenes/ui/HUDPreview.tscn /abs/out.png 150 540x960`
(use ≥150 frames for cards so the pop animations have finished; 540x1170 and 768x1024 for the other aspect ratios).

## Not done — ordered TODO for the next agent
1. **`scenes/boot/Bootstrap.tscn`** (project main scene — currently MISSING, the game cannot boot from it).
   Short splash: title built from `UIKit.label` + icons (ball, star), then `Router.go_to_map()`. Root Control + script
   `scripts/ui/bootstrap.gd`. Profile/Settings are already loaded by the time it runs.
2. **`scenes/menu/MainMenu.tscn`** + `scripts/ui/main_menu.gd` (map). Plan: full-screen 3D backdrop = the world's
   `environment_scene` from `Profile.get_worlds()` when `ResourceLoader.exists()` (own Camera3D, slow drift; simple
   procedural fallback otherwise); three world pages side by side (swipe in `_input` with a threshold + arrows +
   dots, start on `Router.map_world_hint` or the world of `Profile.get_current_level()`); per page a serpentine
   path of 20 nodes (4 columns × 5 rows) drawn in `_draw` using the world's `palette` (planks for boardwalk, rope
   dock for harbor, rail sleepers for alpine) with node medallions: completed (stars from `get_best_stars`),
   current (pulsing), locked (`lock` icon; tap → `UIKit.shake` + toast `MAP_LEVEL_LOCKED`); locked world page shows
   lock + `MAP_WORLD_LOCKED` with the previous world's name. Top bar: gear (settings), world title, coin pill
   (listen to `Profile.coins_changed`, `UIKit.count_to`). Bottom (thumb zone): Workshop button + big yellow
   `MAP_PLAY_LEVEL` CTA → `Router.play_level(selected)`. Back handler → confirm-quit dialog (`QUIT_TITLE`), hidden
   when `not Router.can_quit()`. Play `AudioService.play_music("menu")`.
3. **Star chest + daily reward popups** on the map: chest button with `CHEST_PROGRESS` from
   `Profile.get_chest_state()`, bounce when `claimable > 0`, opening animation (`chest` → `chest_open` icons, coin
   count-up, `AudioService.play_ui("chest_open")`), `Profile.claim_star_chest()`. Daily popup auto-opens once per
   session when `get_daily_reward_state().claimable`: 7-day strip from `state.cycle`, `claim_daily_reward()`.
4. **Settings panel** `scripts/ui/settings_panel.gd` (modal card used by the map and the pause card): rows with
   icons `music, sfx, vibration, language, fps, hand`, toggles → `Settings.toggle(key)`, segmented PL/EN and 30/60 →
   `Settings.set_value`. Refresh texts on `NOTIFICATION_TRANSLATION_CHANGED`. Back handler closes it.
5. **`scenes/menu/Workshop.tscn`** + `scripts/ui/workshop.gd`: SubViewport with `res://scenes/cannon/Cannon.tscn`
   (exists now; guard + primitive fallback) on a workbench, orbit drag with limited pitch, idle auto-rotate.
   Tabs `TAB_UPGRADES` (rows from `Profile.get_upgrade_info("power"|"ammo")`: tier pips, value → next value, cost,
   `UPGRADE_MAX`, insufficient → shake + `SHOP_INSUFFICIENT`), `TAB_BOOSTERS` (`buy_booster`, `SHOP_OWNED`),
   `TAB_SKINS` (`get_skin_info`, live preview via `Cannon.set_skin(id)`, buy/equip, `SHOP_STARS_REQUIRED`).
   Back handler → `Router.go_to_map()`. Note: the cannon agent ships 8 skins (incl. world looks); economy.json lists
   6 — align ids with `docs/agents/cannon.md` before building the Skins tab.
6. **HUD polish** (baseline works): proper 3-slot booster picker instead of the cycle button, sound toggles in the
   pause card, coin count-up + flying coins on victory, star "slam" with `AudioService.play_ui("star")`,
   `VICTORY_CHEST_READY` / `VICTORY_WORLD_UNLOCKED` lines (data is already in the result dict), goal intro toast
   (`HUD_GOAL_REMOVE_COUNT` / `HUD_GOAL_REMOVE_TAGGED`), long-string check in both languages, compare side by side
   with `design/01_CONCEPT_ART/01_boardwalk_gameplay.png` (pill rim colour, gloss, sizes).
7. **Screenshot matrix**: map, workshop (3 tabs), settings, daily, chest, HUD states × PL/EN × 540x960 / 540x1170 /
   768x1024 into `docs/screenshots/ui/`; iterate on looks.
8. **`assets/ui/theme.tres`**: add `tools/ui/build_theme.gd` (SceneTree script: `ResourceSaver.save(UIKit.build_theme(),
   "res://assets/ui/theme.tres")`, run in the sandbox, copy the file back). `UIKit.load_theme()` already prefers it.
9. **App icon** in `assets/ui/app_icon/` (1024 PNG + 432 adaptive fg/bg): author as SVG, rasterise with a small
   Godot script (`Image.load_svg_from_string`), then tell the lead (paths already announced in
   `docs/requests/ui-to-lead.md`).
10. Unit tests for Router back-handler stack and Localization fallback; a headless smoke test that instantiates
    `HUD.tscn` and calls the whole API.

## Known gaps / notes
- `user://` is shared by all agent sandboxes (same project name). Use `SNACK_SAVE_PATH` / `SNACK_SETTINGS_PATH` or
  `Profile.debug_set_state` for deterministic screenshots.
- `ChunkyStyle` relies on the scripted `StyleBox._draw` virtual (works in 4.6, Mobile renderer, verified by the
  screenshots; not yet checked on the Compatibility renderer).
- Font weight is set through the OpenType `wght` tag (`TextServer.name_to_tag`); string keys silently do nothing.
- Baloo 2 has no "→" or "★" glyphs — use icons, not those characters, in strings.
- The level-exists check in `Router.play_level` uses `res://data/levels/level_%02d.json` (CONTRACTS §5 naming).
