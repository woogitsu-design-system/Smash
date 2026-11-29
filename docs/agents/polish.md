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

## Step 2 — in-game VFX (DONE, one real impact frame rendered)
- `scripts/vfx/vfx_pool.gd`: puffs smaller + less opaque (size 0.24→0.17, alpha 0.8→0.55, 5 particles), dust likewise
  (0.30→0.23, alpha 0.45); darker/saturated `COL_*`; break chips/splinters/drops use `_vivid(tint)` (product tint pushed to
  a saturated bright colour) with much higher tint weight; new pooled kind `Kind.STAR` (3 emitters, appended to the enum):
  crisp 64 px 8-point alpha-blended star, `no_depth_test`, 0.2 s — `spawn_impact` adds it for strength ≥ 0.5 on top of the
  warm additive glow. Public API unchanged; pool is still fixed-size (`get_pool_size()` = 36).
- FOUND: ball hits on light products never produced impact VFX in-game — cans report contact impulses < 0.8 N·s, below
  the `impulse > 1.2` gate in `Gameplay._on_impact`. Fix: `_on_projectile_first_contact` now calls
  `spawn_impact(pos, Vector3.BACK, 1.0)` (all variants except `burst`, which has its own ring).
- Verified: `docs/screenshots/polish/impact_level07.png` (level 7, 1 frame after first contact) and
  `impact_level07_frames18-24_zoom.png` (frames 18,19,20,21,22,24 after the shot, cropped).
- Tool: `tools/polish/shot_seq.gd` — like `tools/shot.gd` but saves a list of frame offsets after `SHOT_CALL`:
  `SS_LEVEL=7 SHOT_CALL=debug_fire tools/sandbox.sh polish render --fixed-fps 60 --resolution 540x960 -s res://tools/polish/shot_seq.gd -- res://scenes/gameplay/Gameplay.tscn /abs/prefix 70 18,19,20`

## Not done / gaps
- Step 3 (cannon triangle reduction) NOT started — time box.
- Break VFX colours (chips/splinters/drops with product tint) were tuned but not re-rendered in-game; only the ball
  impact frame was reviewed. The star spawns at the first contact point, which can sit slightly beside the ball.
- Tagged-goal hint uses the first product id's tint only (levels 16/26/33 mix two products).
