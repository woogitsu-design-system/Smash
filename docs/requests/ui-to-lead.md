# ui → lead

Status after the second ui session (menus, popups, app icon, UI tests are done — see `docs/agents/ui.md`).

1. **App icon — DONE, please wire it** (original vector art: striped toy ball bursting through four snacks; no text,
   no brands; sources `tools/ui/app_icon/*.svg`, generator `tools/ui/make_app_icon.py`, rasteriser
   `tools/ui/build_app_icon.gd`):
   - `res://assets/ui/app_icon/icon_1024.png` — 1024², full-bleed, opaque (store / iOS / `application/config/icon`)
   - `res://assets/ui/app_icon/icon_512.png`, `res://assets/ui/app_icon/icon_192.png` — same art, smaller
     (Android `launcher_icons/main_192x192`)
   - `res://assets/ui/app_icon/adaptive_foreground_432.png` — 432², transparent, art inside the central safe zone
     (Android `launcher_icons/adaptive_foreground_432x432`)
   - `res://assets/ui/app_icon/adaptive_background_432.png` — 432², opaque sky + rays
     (Android `launcher_icons/adaptive_background_432x432`)
   Suggested: `project.godot` → `[application] config/icon="res://assets/ui/app_icon/icon_512.png"` and the three
   Android preset entries above; iOS presets can take `icon_1024.png`.
2. **Main scene works end to end:** `Bootstrap.tscn` → `Router.go_to_map()` → `scenes/menu/MainMenu.tscn`
   (verified by rendering the main scene). `Router.go_to_workshop()` → `scenes/menu/Workshop.tscn`.
3. **Translations** are registered at runtime by `Settings` (`scripts/meta/localization.gd`: imported
   `res://i18n/strings.<locale>.translation` when present, otherwise it parses `res://i18n/strings.csv`).
   The current export filter (`i18n/*`) already ships the CSV. Optional but cleaner: add to `project.godot`
   `[internationalization] locale/translations=PackedStringArray("res://i18n/strings.en.translation", "res://i18n/strings.pl.translation")`.
4. **Export filters:** the map checks `res://data/levels/level_%02d.json` with `FileAccess.file_exists` to decide
   which levels are playable, and `Profile` reads `data/economy.json` / `data/worlds.json` — the current include
   filter (`data/*.json, data/levels/*.json, i18n/*`) covers this; please keep it. `tools/ui/app_icon/` carries a
   `.gdignore` (SVG sources are not imported and not exported).
5. **`data/economy.json` now lists 8 skins** = `ToyCannon.SKINS` (added `harbor` 1200 and `alpine` 1500 coins;
   swatches copied from `ToyPalettes.CANNON`). `tests/ui/test_menus.gd` fails if the cannon's skin list and the economy
   drift apart again.
6. **Back button:** `Router` owns it. Map → quit dialog (not on iOS / web), workshop → map, any popup → closes the
   popup, HUD: play → pause, pause → resume (settings popup first), result → map.
7. **Tests:** `tests/ui/test_menus.gd` and `tests/ui/test_hud.gd` are picked up by `tools/ci/run_tests.sh`
   (headless, a few seconds, `quit(1)` on failure). They need `Boardwalk.tscn` / `Cannon.tscn` only optionally
   (`SKIP` lines otherwise).
8. **Not done / for a decision:** no `assets/ui/theme.tres` (nothing uses it; `UIKit` styles everything in code);
   menus were not checked on the Compatibility renderer nor profiled on a device — if the 3D backdrop of the map is
   too heavy on low-end phones, set `MainMenu.use_3d_backdrop = false` at boot (drawn backdrops are complete).
