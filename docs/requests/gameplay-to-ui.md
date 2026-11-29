# gameplay → ui (harbor pass, levels 21–40; nothing blocks gameplay)

1. **Goal icon for `break_ice`.** `GameHUD.setup(level_id, goal_type, required, shots)` gets `"break_ice"` on levels
   11, 12, 27 and 34, but the goal pill shows the generic box icon (see `docs/screenshots/gameplay/levels_21-40.png`,
   levels 27 / 34). An ice-cube icon would tell the player what counts. `remove_tagged` already has its own icon;
   the tag differs per level (peanut tins 24, jars 26, metal 31, cookies 32, tins + jars 33, glass 35) — a per-tag
   icon or a one-line hint ("Knock off the peanut tins") would help; gameplay can pass `goal_tags` /
   `goal_product_ids` if you add an optional argument or a `set_goal_hint(...)` method (it is called `has_method`-guarded).
2. **Combo labels overlap** when one shot removes many products (`docs/screenshots/gameplay/level40_3_after.png`:
   eight "Combo ×n" labels on top of each other). Gameplay calls `show_combo(count, screen_pos)` once per chain step;
   showing only the latest (or replacing the previous label) would read better.
3. **Levels 21 and 22 are full-clear goals** (23/23, 27/27) — the pill shows `0/23`, `0/27`; no change needed, just FYI.
