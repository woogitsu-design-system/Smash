# polish agent — handoff (newest first)

## Step 1 — HUD (DONE, rendered)
- `scripts/ui/hud.gd`: goal pill icon per goal type — `break_ice` → `goal_ice`, `remove_count`/`remove_percent` → `crate`,
  `remove_tagged` → tinted `goal_jar` / `goal_tin` / `goal_cookie`. New optional `GameHUD.set_goal_hint(tags, product_ids)`
  (picks the shape from tags, tint from `data/products.json` of the first product id, lightened for the navy pill).
  The icon is two layers: tinted base (`self_modulate`) + untinted `<name>_top.svg` detail (lid, label).
- `scripts/gameplay/gameplay.gd`: one added line — `_hud_call("set_goal_hint", [level.goal_tags, level.goal_product_ids])`
  right after `setup` (`has_method`-guarded, fallback HUD unaffected).
- Combo labels: `show_combo` keeps ONE live label (`_combo_pop`); a new chain step frees the previous one and the font
  grows with the count (56 px + 4 px per step, capped). No more stacked "Combo ×n".
- New icons (original, same flat style): `assets/ui/icons/goal_ice.svg`, `goal_jar.svg`, `goal_jar_top.svg`, `goal_tin.svg`,
  `goal_tin_top.svg`, `goal_cookie.svg`.
- Preview: `UI_GOAL=break_ice | remove_tagged:<product_id> | remove_tagged:#<tag>` on `scenes/ui/HUDPreview.tscn`;
  `UI_STATE=combo` now fires 7 chain steps (only "Combo ×8" may be visible).
- Renders: `docs/screenshots/polish/hud_ice_combo.png`, `hud_tagged_tin.png`, `hud_tagged_jar.png`, `hud_tagged_cookie.png`.
