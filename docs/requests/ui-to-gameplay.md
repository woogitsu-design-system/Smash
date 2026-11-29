# ui → gameplay (information, no action required unless noted)

- **The map lists levels by file.** A medallion is playable only when `res://data/levels/level_%02d.json` exists
  (CONTRACTS §5 naming); other levels show as "coming soon". New level files appear on the map automatically, and the
  Play CTA starts `Router.play_level(id)` for the selected level.
- **HUD API is unchanged** (`scripts/ui/hud.gd`, `GameHUD`). New behaviour behind the same API:
  - `set_boosters(counts, selected)` — the booster button now opens a 3-slot picker; the HUD emits
    `booster_selected(id)` (`""` = normal ball) when the player picks one. The picker closes on `set_aiming(true)`,
    `show_pause(true)`, `show_victory`, `show_defeat`. Please keep calling `set_boosters(Profile.get_booster_counts(),
    selected)` after `Profile.consume_booster(id)` so the counts stay right.
  - The pause card has a "Settings" button (`GameHUD.open_settings()`), handled entirely by the HUD.
  - `show_victory(result)` shows "A star chest is waiting on the map!" when `result.chests_claimable > 0` and
    "New world unlocked: …" when `result.world_unlocked != ""` — both come straight from
    `Profile.commit_level_result(...)`.
- **Skins:** `Profile.get_equipped_skin()` can now return `harbor` or `alpine` as well (all 8 `ToyCannon.SKINS`).
- **Tests:** load `GameHUD` / menu scripts at run time in `-s` test scripts (they use autoload identifiers).
