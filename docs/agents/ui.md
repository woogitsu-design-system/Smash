# ui agent — status & handover

Two sessions. Session 1 built the autoloads, meta services, UI kit and the HUD baseline; session 2 built every menu
screen, the popups, the app icon and the UI tests. Everything listed under **What exists** is rendered, looked at
(screenshots in `docs/screenshots/ui/`) and covered by tests where it is logic. Nothing is committed.

## What exists

### Screens (all built in code from `UIKit`; scenes are thin `.tscn` roots with a script)
| Screen | Scene / script | Notes |
|---|---|---|
| Boot splash | `scenes/boot/Bootstrap.tscn`, `scripts/ui/bootstrap.gd` | → `Router.go_to_map()` (verified by a real run of the main scene); falls back to the newest authored level if the map scene is missing |
| World map | `scenes/menu/MainMenu.tscn`, `scripts/ui/main_menu.gd` (`MainMenu`) | see below |
| Workshop | `scenes/menu/Workshop.tscn`, `scripts/ui/workshop.gd` (`Workshop`) + `workshop_stage.gd` (`WorkshopStage`) | see below |
| Settings | `scripts/ui/settings_panel.gd` (`SettingsPanel`, a `UIModal`) | opened from the map gear and the HUD pause card |
| Daily reward | `scripts/ui/daily_popup.gd` (`DailyPopup`) | 7-day strip, auto-opens once per day on the map |
| Star chest | `scripts/ui/chest_popup.gd` (`ChestPopup`) | opening animation or progress to the next chest |
| HUD | `scenes/ui/HUD.tscn`, `scripts/ui/hud.gd` (`GameHUD`) | contract API unchanged; + booster picker, settings in pause, chest / world notices on victory |
| Preview harnesses | `scenes/menu/MenuPreview.tscn` (`scripts/ui/menu_preview.gd`), `scenes/ui/HUDPreview.tscn` | screenshots / QA only |

**World map.** One page per world from `data/worlds.json` (boardwalk / harbor / alpine), changed by horizontal drag
(threshold + rubber band + flick), the arrows beside the title, or `go_to_page()`; dots show the page. Each page
(`map_page.gd`, `MapPage`) is a drawn serpentine path (4 × 5, level 1 at the bottom in the thumb zone; style
`planks` / `rope` / `rails` and colours from the world's `palette`) with 20 medallions (`level_node.gd`, `LevelNode`):
`DONE` (world colour, 0–3 gold stars), `CURRENT` (bigger, yellow, pulsing rings), `OPEN`, `LOCKED` (navy + lock, tap →
shake + "Najpierw ukończ poziom N") and `SOON` (translucent, dashed rim — the level's `data/levels/level_XX.json` does
not exist yet; tap → "Ten poziom jest jeszcze w budowie"). The travelled part of the path is brighter. A bobbing ball
marks the selected level; tapping a playable medallion selects it, tapping it again (or the CTA) plays it. The big
yellow CTA shows "Graj / Poziom N" ("Powtórz" for a finished level, grey "Już wkrótce" with a lock when the level file is
missing). Top: settings gear, daily gift (red dot when claimable), coin pill (`coin_pill.gd`, count-up). Bottom:
Workshop, CTA, star-chest button with a progress bar and a badge + hop when a chest is waiting. Locked world pages are
dimmed and show a lock card "Ukończ świat …, aby odblokować". Android back → quit dialog (never on iOS / web).
**Backdrop:** the world's real 3D `environment_scene` is instanced behind the page with its own slowly drifting
`Camera3D` (`Boardwalk.tscn` today); every page also has a vector-drawn backdrop (`map_backdrop.gd`, `MapBackdrop`:
boardwalk / harbor / alpine illustrations) that is shown whenever the 3D scene is missing, on the pages of other
worlds while one world's 3D is loaded, and during page slides. When `Harbor.tscn` / `Alpine.tscn` appear they are
picked up automatically (one 3D world loaded at a time, swapped under the drawn backdrop).
`MainMenu.use_3d_backdrop = false` turns the 3D off.

**Workshop.** `WorkshopStage` is real 3D rendered full-screen behind the UI: `Cannon.tscn` on a turntable on a plank
workbench, pegboard wall, shelf of paint cans, toolbox, the real `Ball.tscn` in its four variants, one shadow-casting
light (primitive meshes + two tiny procedural shaders, no images; fallback cannon from primitives if the scene is
missing). Drag in the preview area: horizontal = spin the turntable (free, with inertia), vertical = camera pitch
limited to 4°–46°; after 2.5 s idle it drifts on its own. The camera is re-framed so the cannon sits in the middle of the
free area on every aspect ratio. Tabs:
- **Ulepszenia** — Moc I–IV and Amunicja I–II: tier chip (roman numeral), tier pips, current → next value
  (`+12% → +18%`, `+1 → +2`), price button (green; grey but still tappable when too expensive → shake + toast
  "Brakuje N monet"), yellow **MAKS** badge at the last tier.
- **Wspomagacze** — heavy / burst / bounce: icon, description, "Posiadasz: N", price button, the "optional" hint.
- **Skórki** — 4 × 2 tiles for the cannon's 8 skins (swatch from the real palette, price / star requirement / owned /
  equipped). Tapping a tile previews it live on the 3D cannon (`set_skin`); the action bar offers Kup (auto-equips),
  Załóż, Założona, or the star progress (`30 / 75`) for star-locked skins. Leaving the tab restores the equipped skin.

Purchases call `Profile.buy_*` first (one atomic save) and then animate (sparkles, "Kupiono!", cannon hop / recoil).
Back button / Android back → map.

**Popups** share `ui_modal.gd` (`UIModal`: dim, cream card, coloured title ribbon, round close button, pop-in, back
handler, works while paused) and `ui_fx.gd` (`UIFx`: coin burst flying to the coin pill, sunburst, sparkles, flash,
float text, pulse / hop, draw helpers). Settings rows: Muzyka, Efekty dźwiękowe, Wibracje (`toggle_switch.gd`), Język
PL/EN and Liczba klatek 30/60 (`segmented.gd`), Układ dla leworęcznych. Daily: claimed days green with a check, today
raised yellow and pulsing, day 7 a big gift; claim → `Profile.claim_daily_reward()` then coin burst + count-up; after
claiming it shows the time to the next reward. Chest: wobbling chest "Dotknij, aby otworzyć" → squash, rattle, flash,
opens with a sunburst, 16 coins spray and fly to the counter, "+80" counts up; "Następna skrzynia" when more are waiting;
without a chest it shows "Zbierz jeszcze N gwiazdek" + progress bar. Rewards are committed before the animation.

**HUD additions (API unchanged):** the booster button now opens a 3-slot picker (`Slot_heavy/burst/bounce`, counts,
selected = yellow, not owned = grey; picking the selected one again = normal ball; closes on aim / pause / result) and
carries a count badge; pause card has "Ustawienia"; victory card shows "Na mapie czeka skrzynia gwiazdek!" /
"Nowy świat odblokowany: …" from the result dictionary. New public helpers: `open_settings()`, `is_booster_tray_open()`.

### Autoloads (public API of the stubs kept, v2 API from CONTRACTS §5 added) — unchanged in session 2
- `scripts/autoload/profile.gd` — every mutation is ONE atomic file write.
  - v1: `get_coins, get_power_level, get_ammo_level, get_energy_multiplier, get_bonus_shots, get_best_stars,
    is_level_completed, is_level_unlocked, get_highest_unlocked_level, get_equipped_skin, commit_level_result,
    buy_upgrade` + signals `coins_changed, reward_committed, purchase_committed`.
  - v2: `get_booster_count, get_booster_counts, get_booster_ids, get_booster_cost, buy_booster, consume_booster,
    get_owned_skins, get_skin_ids, get_skin_info, buy_skin, equip_skin, get_total_stars, get_world_progress,
    is_world_unlocked, get_worlds, get_world_of_level, get_claimable_chests, get_chest_state, claim_star_chest,
    get_daily_reward_state, claim_daily_reward, get_current_level, get_max_level, get_best_shots,
    get_upgrade_info, flush` + signals `boosters_changed, skin_changed, chest_claimed, daily_claimed,
    profile_loaded, save_failed`.
  - `commit_level_result(attempt_id, level, stars, shots)` is idempotent per attempt id, returns `{ok, attempt_id,
    level_id, stars, shots_used, previous_best, first_clear, new_stars, coins:{base,stars,milestone,total}, balance,
    unlocked_level, next_level (0 = none), highest_unlocked_level, total_stars, chests_claimable, world_completed,
    world_unlocked}`.
  - QA: env `SNACK_SAVE_PATH`; `Profile.debug_set_state({...})` changes the in-memory save without writing;
    `Profile.setup(path)` re-points the profile at another file (tests).
- `scripts/autoload/settings.gd` — music / sfx / haptics / language / fps / left_handed, validated `set_value`,
  `toggle`, atomic `user://settings.json` (env `SNACK_SETTINGS_PATH`), applies locale + `Engine.max_fps`, registers
  translations. Debug env (not persisted): `UI_LANG=pl|en`, `UI_LEFT=1`.
- `scripts/autoload/router.gd` — iris-wipe transition, `play_level, go_to_map, go_to_workshop, reload_level, go_to,
  current_level_id, map_world_hint`, `toast(text)`, back stack (`push_back_handler(owner, callable)`, `handle_back()`,
  Android `NOTIFICATION_WM_GO_BACK_REQUEST` + `ui_cancel`), `can_quit()/quit_game()` (never on iOS).

### Meta services (`scripts/meta/`, pure, no autoload dependencies) — unchanged
`json_store.gd`, `save_repository.gd` (schema v2, v1→v2 migration, sanitizer, corrupt → backup → defaults),
`economy_service.gd`, `progression_service.gd`, `inventory_service.gd`, `bonus_service.gd`, `localization.gd`.

### Data
- `data/economy.json` schema v2: boosters heavy 100 / burst 150 / bounce 120; **8 skins = the cannon's 8 looks**
  (`ToyCannon.SKINS`): default, sunset 400, mint 25★, ocean 900, harbor 1200, festival 75★, alpine 1500, midnight 1800;
  swatches copied from `ToyPalettes.CANNON` (body / joint / wheel face). Star chest every 10★ paying
  `min(75 + 5·(n−1), 150)`; daily cycle 20/30/40/50/60/80/150.
- `data/worlds.json` schema v2: + `palette.path`, `palette.path_dark`, `palette.path_style` (`planks|rope|rails`).
- `i18n/strings.csv`: EN + PL for every screen (new in session 2: `MAP_LEVEL_N, MAP_SOON, MAP_ALL_DONE_SHORT,
  CHEST_NEED, CHEST_NEXT, SKIN_HARBOR, SKIN_ALPINE, WORKSHOP_DRAG_HINT`).

### UI kit
- `assets/fonts/Baloo2.ttf` + `Baloo2-OFL.txt` (OFL; Polish glyphs verified).
- `scripts/ui/chunky_style.gd` (`ChunkyStyle`), `ui_kit.gd` (`UIKit`: palette, fonts, labels, icons incl.
  `big_icon()`, style kinds navy/cream/card/paper/teal/coral/orange/yellow/green/disabled/slot/white, panels, buttons,
  tweens, `format_int`, safe-area insets incl. debug `UI_SAFE=l,t,r,b`), `chunky_button.gd` (`ChunkyButton`, new
  `tight_margins`), `coin_pill.gd`, `toggle_switch.gd`, `segmented.gd`, `ui_modal.gd`, `ui_fx.gd`.
- 33 hand-written SVG icons in `assets/ui/icons/` (new: `arrow_left`) and 512 px copies of 12 of them in
  `assets/ui/icons/big/` (written by `tools/ui/make_big_icons.py`; hero art for the chest popup and workshop badges).
- App icon: `assets/ui/app_icon/icon_1024.png` (+ `icon_512.png`, `icon_192.png`), `adaptive_foreground_432.png`,
  `adaptive_background_432.png`. Original vector art (striped ball bursting through four snacks, no text, no brands):
  `python3 tools/ui/make_app_icon.py` writes `tools/ui/app_icon/*.svg` (folder has `.gdignore`), then
  `tools/sandbox.sh ui run -s res://tools/ui/build_app_icon.gd` rasterises and the PNGs are copied back from
  `/tmp/ssbox/ui/assets/ui/app_icon/`. Paths are announced in `docs/requests/ui-to-lead.md`.

### Tests
- `tests/unit/run_all.gd` — 64 tests (economy, save, progression, inventory, bonus, settings, data).
  `test_inventory.gd` now expects 8 skins + harbor / alpine prices.
- `tests/ui/test_menus.gd` — 99 checks, headless: map (3 pages × 20 nodes; node states for a fresh save, 5 levels
  done, a finished world and "only authored level files"; locked-world card; coin pill; chest badge; a real tap on a
  medallion and a real swipe to the next page through `push_input`; chest pays once; daily pays once; settings rows
  write `Settings`; language switch retitles the map; back → quit dialog; 3D backdrop on / off) and workshop (real
  cannon, 3 tabs, insufficient funds, sequential tiers to MAX, boosters, skins vs `ToyCannon.SKINS`, preview ≠ equip,
  buy / equip / star-locked, orbit limits). Uses `Profile.setup(tmp)` + `Profile.debug_set_state`, never the real save.
- `tests/ui/test_hud.gd` — HUD contract smoke test (signals, methods, booster picker, pause → settings → back order,
  victory notice).
- Run: `tools/sandbox.sh ui import && tools/ci/run_tests.sh /tmp/ssbox/ui`.

## How to render
```
# menu screens (env documented at the top of scripts/ui/menu_preview.gd)
UI_SAVE=rich UI_LEVELS=20 UI_DAILY=none UI_LANG=pl \
  tools/sandbox.sh ui shot res://scenes/menu/MenuPreview.tscn /abs/map.png 90 540x960
UI_SCENE=workshop UI_SAVE=rich UI_STATE=skin:ocean UI_LANG=en \
  tools/sandbox.sh ui shot res://scenes/menu/MenuPreview.tscn /abs/workshop.png 60 540x960
# UI_STATE (map): daily | daily_claim | chest | chest_open | settings | quit | page:<n>
# UI_STATE (workshop): upgrades | boosters | skins | skin:<id>;   UI_SAVE: fresh | mid | poor | rich | done
# HUD: UI_STATE = play | aiming | combo | pause | settings | victory | victory_replay | victory_chest | defeat |
#      boosters | booster_tray | protected | protected_lost | defeat_protected
UI_STATE=victory UI_LANG=pl tools/sandbox.sh ui shot res://scenes/ui/HUDPreview.tscn /abs/out.png 150 540x960
```
`UI_LEVELS=N` pretends levels 1..N are authored (the map then shows the look it will have with all levels); without it
the map shows the real state (only levels with a JSON file are playable, the rest are "coming soon").
Set `SNACK_SAVE_PATH` / `SNACK_SETTINGS_PATH` to scratch files for deterministic shots (`user://` is shared by all
sandboxes).

## Screenshots (`docs/screenshots/ui/`, real Mobile-renderer renders, 540x960 unless the name says otherwise)
`map_boardwalk_progress_{pl,en}` (12 levels done), `map_real_levels_{pl,en}` (2 levels done, real level files, no
`UI_LEVELS`), `map_fresh_first_run_pl`, `map_harbor_locked_{pl,en}`, `map_alpine_locked_pl`,
`map_harbor_unlocked_pl` (`UI_LEVELS=60`), `map_no3d_fallback_pl` (drawn boardwalk backdrop), `map_tall_540x1170_en`
(with a simulated notch inset), `map_tablet_768x1024_pl`, `daily_{pl,en}`, `daily_claimed_pl`,
`daily_tablet_768x1024_en`, `chest_ready_en`, `chest_open_{pl,en}`, `chest_progress_{pl,en}`, `settings_{pl,en}`,
`settings_tall_540x1170_pl`, `quit_{pl,en}`, `workshop_upgrades_{pl,en}`, `workshop_upgrades_max_en`,
`workshop_boosters_{pl,en}`, `workshop_boosters_poor_pl`, `workshop_skins_{pl,en}`, `workshop_skins_starlocked_pl`,
`workshop_skins_tall_540x1170_pl`, `workshop_upgrades_tablet_768x1024_en`, HUD: `hud_play_en`, `hud_pause_pl`,
`hud_pause_settings_en`, `hud_boosters_pl`, `hud_booster_picker_pl`, `hud_boosters_lefthanded_pl` (540x1170),
`hud_victory_pl`, `hud_victory_chest_pl`, `hud_victory_en_tablet`, `hud_defeat_pl`.

## Known gaps / notes for whoever continues
- **Harbor / alpine have no 3D scene yet** → their pages show the drawn backdrop (by design). Nothing to change in the
  UI when the scenes arrive; check the camera drift (`MainMenu._update_camera`) against each new world.
- **Playable = has a level file.** When this session started only levels 1–3 existed (17 medallions "coming soon");
  the gameplay agent added `level_04 … level_20` while the screenshots were being rendered, and the map picked them up
  without any change. Harbor / alpine levels (21–60) do not exist yet → "coming soon" once those worlds unlock.
- **Audio is still the lead's stub**, so none of the UI sounds were heard. Ids used by the menus: `click, back, buy,
  error, coin, whoosh, chest_open, daily_reward, booster_select, pause` and music `menu`.
- Not rendered on the **Compatibility** renderer (ChunkyStyle uses the scripted `StyleBox._draw`; the workshop uses two
  simple spatial shaders; the map uses `GradientTexture2D`). Not run on a device: touch feel of the page swipe, haptics
  and the real safe area (`DisplayServer.get_display_safe_area`) are only simulated (`UI_SAFE`).
- The menu renders the full 3D world (or the workshop bench) under opaque UI — **not profiled on a phone**. If it is
  too heavy: `MainMenu.use_3d_backdrop = false` (drawn backdrops) is a one-line switch.
- `assets/ui/theme.tres` was **not** generated; screens style themselves through `UIKit` (nothing depends on it).
- No "new level unlocked" travel animation on the map after a win, no flying coins on the HUD victory card, no star
  slam sound hook — polish that was not done.
- The big SVG icons are flat vector art (chest, gift); crisp, but simpler than the 3D props.
- `user://` is shared by all agent sandboxes — always override the save path for previews.
- Font weight is set through the OpenType `wght` tag; Baloo 2 has no "★" / "✓" glyphs — use icons.
- `-s` test scripts must not reference classes that use autoload identifiers by class name (compile order); load the
  scripts / scenes at run time as the UI tests do.

## 2026-11-29 — map backdrops for Candy Works and Rooftop Fair
- `scripts/ui/map_backdrop.gd`: `_draw_candy_works()` (mint hall, arched windows, candy-stripe column, gumball
  machine, conveyor with gift boxes, lollipops, pastel bunting, cream/peach checkered floor) and
  `_draw_rooftop_fair()` (sunset skyline, ferris wheel, water tower, striped stall, balloons, fair lights, pennants,
  brick parapet, slate roof tiles); shared `_tiles()` perspective floor. `has_art()` now lists both, so their pages no
  longer borrow the `fallback_world` drawing. Both worlds have a 3D scene, so the drawing is what shows with
  `MainMenu.use_3d_backdrop = false` and while another page's 3D world is on screen.
- Strings: `WORLD_CANDY_WORKS` (Candy Works / Fabryka Słodyczy) and `WORLD_ROOFTOP_FAIR` (Rooftop Fair / Jarmark na
  Dachach) were already in `i18n/strings.csv`; verified in renders (title + "Ukończ świat … aby odblokować").
  `data/worlds.json` untouched (palettes / path styles already there).
- Renders (`UI_WORLDS=all UI_SAVE=sixty UI_LEVELS=100`, `UI_STATE=page:3|page:4`, 540x960):
  `docs/screenshots/ui/map_candy_works_{pl,en}.png`, `map_rooftop_fair_{pl,en}.png` (3D backdrop, menu camera drift
  looks right in both scenes), `map_candy_works_drawn_pl.png`, `map_rooftop_fair_drawn_en.png` (`UI_NO3D=1`).
- Tall / tablet renders of the drawn pages (`UI_NO3D=1`): `map_candy_works_drawn_tall_540x1170_en.png`,
  `map_candy_works_drawn_tablet_768x1024_pl.png`, `map_rooftop_fair_drawn_tall_540x1170_pl.png`,
  `map_rooftop_fair_drawn_tablet_768x1024_en.png` - layouts hold at all three aspects.
- Not done: no new test in `tests/ui` (case F already covers 5 pages); the Rooftop Fair page was only rendered locked (dimmed).

## 2026-11-30 — protected items are visible (level 71 "Cake Guard")
Problem: a product marked `"protected": true` loses the level when it leaves the table, but the player saw only `0/12`.
- **New** `scripts/ui/shield_icon.gd` (`ShieldIcon`): shield-with-heart badge drawn in `_draw` (no texture, no text;
  `broken = true` = coral + crack). No SVG was added (assets are outside this task's scope).
- **New** `scripts/ui/protected_marker.gd` (`ProtectedMarker`): 2D badge with a halo, pulse ring and pointer that floats
  above one protected body. Child of the HUD (`ProtectedMarkers` layer, under the pills), follows
  `get_global_transform_interpolated()` projected with the gameplay camera, keeps its last spot when the body is freed
  or behind the camera, `lose()` = crack + pop + shake + coral ring, sinks, frees itself after 1.6 s. No autoloads.
- `scripts/ui/hud.gd`: `set_protected_items(items, camera)` (chip `ProtectChip` in the goal pill, banner `ProtectHint`
  "Keep it on the table!" under the top row until the first shot, one marker per item), `show_protected_lost(item_id)`
  (marker fail feedback, chip breaks, "Oh no!" pop at the item), helpers `has_protected_items()`,
  `is_protected_lost()`, `protected_marker_count()`. `setup()` resets all of it. `show_defeat` keeps its 3 arguments
  and switches the card to "It fell off!" + broken shield + reason (`DefeatTitle`, `DefeatProtectedReason`) when a
  protected item was lost; the progress line stays, the "So close" line is dropped.
- `scripts/gameplay/gameplay.gd` (wiring only, not hashed): `protected_bodies()`, `_configure` calls
  `set_protected_items`, `tracker.protected_lost` → `_on_protected_lost` → HUD call + `error` sound + haptic.
  The defeat itself still comes from `_verdict` (unchanged) when the running / next shot resolves.
- `i18n/strings.csv` (4 appended rows, en + pl): `HUD_PROTECT_HINT`, `MSG_PROTECTED_LOST`, `DEFEAT_PROTECTED_TITLE`,
  `DEFEAT_PROTECTED_HINT`.
- `scripts/ui/hud_preview.gd`: `UI_STATE=protected | protected_lost | defeat_protected`.
- Tests: `tests/ui/test_hud.gd` (chip / hint / localised text / marker above the item, follows it, not a child of the
  body / hint leaves on the first shot / loss with the body freed / defeat reason / marker frees itself / `setup`
  resets / ordinary defeat unchanged); `tests/gameplay/test_flow.gd` `_test_protected_item_lost` on campaign level 71
  (lite): a miss keeps the level alive, the tray shoved off the edge emits `protected_lost` once and tells the HUD at
  once, the verdict of the next shot is DEFEAT with shots to spare, no reward; a reached goal (tooling option
  `goal_required: 1`) does not save the level. The tray is shoved with an impulse because a direct hit with the
  ordinary ball only pushes it into the tower (it sits on an iron weight) - the test must not depend on a solver line.
- Hashed physics scripts untouched; `test_level_hashes` green.
- Renders: `docs/screenshots/ui/protected_71.png` (real level 71 at start: chip, hint, marker over the cupcake tray),
  `hud_protected_lost_pl.png`, `hud_defeat_protected_{pl,en}.png` (HUDPreview).
- Not done / notes: the marker is 2D (always on top of the tower, by design; hidden under result cards); no outline
  shader on the product itself; no dedicated sound (uses `error`); the hint shows a shield only, not a picture of the
  product (no 2D product icons exist). With several protected items each gets a marker, but the defeat text is generic.
