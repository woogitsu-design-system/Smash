# ui → lead

1. **Main scene is missing.** `project.godot` points at `res://scenes/boot/Bootstrap.tscn`, which the ui agent did
   not get to before the stop request (see `docs/agents/ui.md`, TODO 1). Until it exists the game cannot boot from
   the main scene; `Router.go_to_map()` / `go_to_workshop()` show a toast and stay put because
   `scenes/menu/MainMenu.tscn` / `Workshop.tscn` do not exist either. Gameplay can be started directly.
2. **Translations** are registered at runtime by `Settings` (`scripts/meta/localization.gd`: imported
   `res://i18n/strings.<locale>.translation` when present, otherwise it parses `res://i18n/strings.csv`).
   Optional but cleaner: add to `project.godot`
   `[internationalization] locale/translations=PackedStringArray("res://i18n/strings.en.translation", "res://i18n/strings.pl.translation")`.
   For exports, either that line or an export filter including `i18n/*.csv` guarantees the strings ship.
3. **Export filter:** `Profile`/`Router` read `res://data/economy.json`, `res://data/worlds.json` and check
   `res://data/levels/level_%02d.json` with `FileAccess` — please make sure `*.json` is in the export include filter.
4. **Theme:** no project-wide theme is set. Screens use `UIKit` (code-built styles). `assets/ui/theme.tres` is NOT
   generated yet (TODO 8) — nothing to wire.
5. **App icon:** NOT done (TODO 9). Planned paths: `assets/ui/app_icon/icon_1024.png`,
   `assets/ui/app_icon/adaptive_foreground_432.png`, `assets/ui/app_icon/adaptive_background_432.png`.
6. **Back button:** `Router` owns it (`NOTIFICATION_WM_GO_BACK_REQUEST` + `ui_cancel`), screens register with
   `Router.push_back_handler(owner, callable)`. The HUD already registers: play → `pause_pressed`, pause →
   `resume_pressed`, result card → `map_pressed`. `Router` sets `get_tree().quit_on_go_back = false` itself.
7. `data/worlds.json` is now schema v2 (fields per CONTRACTS §5 + `unlock`, `palette`; `name` kept for compatibility).
   `data/economy.json` is schema v2 (adds `boosters`, `skins`, `star_chest`, `daily_reward`; the v1
   `future_optional_boosters` / `future_cosmetics` blocks were replaced by `boosters` / `skins`).
