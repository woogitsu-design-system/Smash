# Gameplay agent — status

The campaign has 182 levels across ten map chapters and five environments. Alpine Trials (141–160) and Boardwalk Alleys (161–180, ninth page, existing Boardwalk scene) are complete. Harbor Load Line (tenth page, existing Harbor scene, goal `lower_height`) has started with levels 181 and 182; 182 is now the last campaign level. Level 170 is a regular level after a measured five-group milestone attempt failed; level 174 is the scaled-down milestone (four groups, four solver shots). Level 171 brings granted heavy balls back after three turntable levels, level 172 grants bounce balls with two iron posts, and level 173 brings burst balls back (first time since 167) with a back row and two iron posts. Level 174 keeps that burst row and adds a third post, a tall tower behind a short front post, for four groups and a 4-shot 3★ route. Level 175 is a breather after the milestone: three groups, normal balls, and the first protected item since 164, a cola glass on a low post in front of a tower. Level 176 starts the stretch toward the 180 finale and is the chapter's first level that combines the turntable with a granted ball: heavy balls 2 and 4 and a 90° turn after every shot. Level 177 combines the same 90° turntable with granted bounce balls 1 and 2: bounce ball 2 banks off a 45° iron weight along a lane that only lines up next to the weight after one turn. Level 178 combines the 90° turntable with granted burst balls 1 and 2: a pair of jars hides behind a post at 0° and behind an iron wall at 180°, and lines up in front of the cannon only after one turn, where burst ball 2 takes both. Level 179, the last regular level before the finale, drops the turntable and is the chapter's first level with two different granted special balls (heavy balls 1 and 4, burst ball 2), each paying off on exactly one group. Level 180, the chapter and campaign finale, combines both: a 90° turntable with a normal ball 1, heavy balls 2 and 6 and burst ball 3, four groups and a 4-shot 3★ route in which the turn decides when the heavy ball pays off. On 2026-11-30 the owner chose to skip the physical Android playtest for levels 61, 70, 80, 81, 90 and 100. The gameplay measurements below come from Godot simulations.

## Goal type `lower_height` (chapter 10, Etap 0)

Design: [harbor_load_line.md](../research/harbor_load_line.md). Level 181 is the first campaign level that uses it; fixtures 9301–9304 test it.

**Level file.** `"goal": {"type": "lower_height", "required": n, "line_y": y}`. `line_y` is the world height of a rope that hangs round the table (the table top is at 0.80). The loader requires `line_y` for this goal type and rejects it on any other type. It must satisfy `platform.top_y + 0.05 < line_y < tower_top_y`. Every counting item must start with the top of its bounds above `line_y`; otherwise the level does not load. Every unprotected item counts unless it has `counts_for_goal: false` (supports, posts, weights under the cargo). `required` defaults to the number of counting items. Recipe token: `lower(n, y)` in `tools/gameplay/level_recipes.py`. `layout_tool.py` runs the same rope checks and draws the rope in previews. `merge_solutions.py` writes the goal as "lower n below y Y".

**How it is judged.** A counting item scores when either of these is true:

- `GoalTracker` removed it. It fell off the table, shattered or fell into the water, exactly as for `remove_count`.
- At a verdict it stands still and the top of its bounds is below `line_y − 0.02`. "Still" means linear speed ≤ 0.12 m/s and angular speed ≤ 0.35 rad/s (`MOTION_LINEAR`, `MOTION_ANGULAR`). The top is computed as in the solver: the product's box is rotated by the body's basis and its AABB is taken.

A verdict is the end of `_verdict()` after each shot and the end of `_tick_turn()` on turntable levels. `GameFlow.tick_resolving` still gets `tracker.is_goal_reached()`. The short wait after a shot is therefore triggered only by full removal. A lowered item is judged after the normal settle, which is the same in Lite and Full.

Scoring is permanent. `HeightGoal.lowered` is never cleared, so an item that is lifted back above the rope keeps its score, and the counter never goes down. If a lowered item later leaves the table, it still counts once. Progress is the number of items in the union of `tracker.removed_ids()` and `lowered`. Losing a protected item still loses the level, even when the goal is reached.

**Code.** The new file `scripts/gameplay/height_goal.gd` (`HeightGoal`) is not in `CODE_FILES`. `Gameplay` creates it only for `lower_height`. `Gameplay.goal_progress()` and `goal_reached()` return the tracker's values for the other four goal types. They are used by the verdict, the end of a turn, the HUD progress, the last-shot warning and the defeat card. `get_snapshot()` stores `lowered`, and `apply_snapshot()` restores it. Outside Lite, a rope is drawn: a `TorusMesh` named `LoadLine` with radius `platform_radius + 0.04` and a 1.5 cm cross-section, coloured with the world palette's `path_dark`, at height `line_y`. It has no collision. It is a child of `Gameplay`, not of the Platform, so it does not turn with the table and is not among the table shapes the physics hash measures. The HUD uses the `crate` goal icon and shows a "Bring the cargo below the rope" banner (`GOAL_LOWER_HEIGHT`) until the first shot.

**Hashes.** `goal_tracker.gd`, `game_flow.gd` and the other `CODE_FILES` are unchanged, so the physics hash stays `a143328fb2b1068f`. `level_hash.gd` adds `gameplay.gd` and `height_goal.gd` to the hash of every `lower_height` level. Turntable levels already hash `gameplay.gd`, so this change re-stamped the hashes of the 15 turntable levels (110, 113, 120, 123, 134, 145, 149, 155, 168, 169, 170, 176, 177, 178, 180). Their recorded routes replay unchanged.

**Solver and probes.** The solver's `"removed"` is `goal_progress()`. For `lower_height`, `_score` adds, for each counting item that has not scored yet, `(top at start − top now) / (top at start − line_y)`, clamped to [0, 1]. `probe_first_shot.gd`, `gen/random_play.gd` and `slow_solutions_replay.gd` count through `goal_progress()`.

**Tests.** `test_flow.gd` covers the loader errors and seven flow cases on fixtures 9301 (crate on a sandbag plus a column of two parcels, rope at 1.35), 9302 (the same layout with `remove_count`) and 9303 (the same layout on a 90° turntable). It also checks the rope in the real scene and runs the solver smoke test on 9304, where two parcels sit on two non-counting crates and the rope is at 1.7. `tests/gameplay/test_lower_height_layout.py` covers the layout tool. Measured facts are in [harbor_etap0.md](../verification/harbor_etap0.md).

**Lab notes for chapter 10.** A `wood_crate_long` standing on its end (sx, top 1.84) does not tip over in place from one normal ball, whether hit high or low. It slides about 0.4 m backwards and shatters when it lands (crumble, break impulse 6). A shattered item still counts as removed. Light cardboard items on their end (`cardboard_box_large`, `milk_carton`, `cereal_box`) are thrown off the table. A `wood_crate` on one sandbag (top 1.44), hit low (y 1.22), drops whole onto the table (top 1.20).

## Harbor Load Line 181

Below the Line (181) is lab fixture 45163. Its product list and platform are identical; only `id`, `title` and `design` changed. It opens chapter 10 and the tenth map page `harbor_load_line` (existing Harbor scene, music, table skin and palette; `fallback_world` harbor; unlocked by completing `boardwalk_alleys`). It is the first campaign level with `lower_height`: `lower(4, 1.7)`, 5 normal balls, 3★ ≤ 2 and 2★ ≤ 3, no turntable, no protected item, 11 objects.

- **A, right** (0.6, 0.1): uncounted post of `iron_weight` p01 and `marshmallow_block` p04; counted `ring_toss_crate` p08 turned 90° (top 1.90); counted `plush_box` p10 moved forward to z 0.32, over the crate's overhang (top 2.36).
- **B, left** (−0.6, 0.1): the same post (p02, p05); counted `ring_toss_crate` p09 (top 1.90); counted `cotton_candy_tub` p11 moved outward to x −0.82 (top 2.42).
- **Divider**: three uncounted iron weights turned 90° at (0, 0.1), at the same depth as the groups.

The rope at 1.7 crosses both crates; every counted item starts with its top above it, and `0.80 + 0.05 < 1.7 < 2.42`. A ball low into a post (the crate or the marshmallow under it) takes the whole group: the crate and the top item come down together, and each one either rests on the table below the rope (lowered) or leaves the table (removed). A ball at the top item takes only that item and leaves the crate above the rope. Batteries (Lite): A crate 33/35 whole group (11 with an item lowered onto the table; the exact centre (0.6, 1.68, 0.1) and (0.65, 1.68, 0.1) take the crate only), A plush 20/20 plush only, A marshmallow 20/21 whole (15 lowered); B crate 34/35 whole, B tub 20/20 tub only, B marshmallow 13/15 whole (7 lowered), 2 tub only. The 3★ route is one low shot per post, in either order.

The stock Lite solver wins 3★ in 2 at beams 1, 2, 3 and 6 and real-scene (beam 6); the smallest winning beam is 1. It always opens on a crate or a marshmallow, never on a top item: beam 1 (−0.60, 1.40, 0.10) → (0.60, 1.22, 0.10). With a 1-shot limit (fixture 45663) there is no win at beams 1, 2, 3, 6 and 16 (best 2/4). The recorded route is R3, the two marshmallows: (0.6, 1.31, 0.1) → (−0.6, 1.31, 0.1).

Of 1760 random continuations after 11 forced wrong openings (both top items at three heights, divider top and bottom, a miss, both iron bases, the table; counted-only and all-item aims, 80 each), none reached 3★; counted-only aims gave 16–49 × 2★ per opening. By hand (Full), every one of ten wrong openings followed by A and B gave 2★ in 3. Of 200 unforced counted-only random routes (5-frame delay after ready), 57 reached 3★, 98 2★, 45 1★, 0 defeats; with all-item aims 19/24/48 and 109 defeats. The dense scan (391 aims) at shots 1 and 2, the half-step offset scan, the scans after A and after B, and 0.05 m grids with `PROBE_DELAY=5` at shots 1 and 2 (1476 each) found no shot that took two whole groups and none with 3+ credits.

Routes R3, R1 (solver), R2, W (plush first, 2★ in 3) and W2 (tub first, 2★ in 3) gave the same first contacts, progress per shot and stars in Lite, Full and Full with HUD; Full and Full with HUD were frame-identical, including the `removed` and `lowered` sets at every verdict. On R3 the sets are also identical in Lite. On R1, R2 and W2 the same item is lowered in one mode and removed in the other (it stays on the table or slides off: R1 crate p08, R2 crate p09 and tub p11, W2 crate p09); progress is unaffected. No counted, not-yet-scored item was moving at any verdict (15 runs); the longest resolve was 2.68 s.

Both strict stability windows passed (11 objects, 3.6 mm horizontal, 2.4 mm vertical, 0.23°; the crates stand 0.20 m above the rope). The closest campaign layouts are 67 (0.338), 180 (0.341) and 160 (0.344); the distance tool ignores goal type and rope height. Brown share 0 %. In the Mobile frame all four counted items are visible and the rope reads as a thin dark brown ring across both crates; it is weaker against the wooden stall on the left. All 181 solutions replayed to 3★ in 822 shots, physics hash `a143328fb2b1068f` unchanged; the level hash `c1253eee1657884a` was set by hand. Clearing 180 now unlocks `harbor_load_line` and continues to 181; clearing 181 completes the page and the campaign (`next_level` 0).

These findings are reusable for chapter 10:

- Groups at the back of the table lose everything over the edge and the rope does nothing; groups at z ≈ 0.1 leave about half of a group on the table below the rope after a post shot.
- Two groups side by side couple: a ball glancing off a crate corner, or bouncing off a `jelly_block` (bounce 0.55), crosses the table into the other group. A divider of iron weights at the same depth as the groups stops it; one set further back does not.
- A light top item centred on its crate can stay on the post after a centre hit; moving it over the crate's overhang (beyond the post below) makes it fall with the crate.
- A breakable glass item under a counted item shatters and leaves the item above asleep in the air. A counted iron weight on a soft post is still pushed off the table by a normal ball.

## Harbor Load Line 182

Lay Them Down (182) is lab fixture 47293. Its product list and platform are identical; only `id`, `title` and `design` changed. It is the second level of `harbor_load_line` (range [181, 182]): `lower(3, 1.2)`, 5 normal balls, 3★ ≤ 2 and 2★ ≤ 3, no turntable, no protected item, 7 objects. The cargo is a sandbag standing on end (`sandbag:sx`, 0.22 × 0.48 × 0.34, 4 kg, unbreakable, bounce 0).

- **A, middle** (0, 0.3): counted standing sandbag p01 on the table (top 1.28) and a counted `orange_bottle` p02 behind it at (0, −0.265) (top 1.42; 0.25 m gap).
- **B, left** (−0.65, 0.25): uncounted `marshmallow_block` p03 with a counted standing sandbag p05 on it (top 1.58).
- **Ice tower** (−0.33, −0.1), uncounted: two `ice_pillar` (p04, p06) and an `ice_cube` p07 (top 2.44), behind and between the groups.

A ball in the upper half of sandbag A (y ≥ 1.20) lays it down where it stood, and it knocks the bottle over: aim batteries at x ±0.06 gave A whole 10/14 at y 1.12, 13/14 at 1.16 and 14/14 at 1.20, 1.24 and 1.28 (the bottle is lowered or leaves the table). A ball at the middle of sandbag A (y 1.03) slides it back still standing (top 1.28, 10/10), the trap of the level. Sandbag B drops off its marshmallow onto the table and lies below the rope from any hit on the sandbag (15/15, 14 lowered); a low ball at the marshmallow takes nothing in 9 of 15 and can topple the ice tower into the bottle. Shots at the ice tower take nothing in 10 of 15. The bottle is hidden behind the sandbag, so a ball at it clips the sandbag and takes A whole. The 3★ route is one high shot at each sandbag, in either order.

The stock Lite solver wins 3★ in 2 at beams 1, 2, 3 and 6 and real-scene (beam 6); the smallest winning beam is 1: (0, 1.18, 0.3) → (−0.65, 1.48, 0.25). With a 1-shot limit (fixture 47793) there is no win at beams 1, 2, 3, 6 and 16 (best 2/3). The recorded route is (0, 1.24, 0.3) → (−0.65, 1.48, 0.25), whose `removed` and `lowered` sets are identical in Lite, Full and Full with HUD (all three lowered, none removed).

Of 1440 random continuations after 9 forced openings (the middle of A at three points, the marshmallow low, the bottom of sandbag B, the ice tower top and bottom, a miss, the table; counted-only and all-item aims, 80 each), none reached 3★. By hand (Full), each of eight wrong openings followed by A and B gave 2★ in 3. After the marshmallow or the ice-tower bottom, falling ice pushes the bottle about 0.17 m to the right: the centre aim then lays only the sandbag (13/14), while aims at x 0.08–0.12, y 1.20–1.28 still take both. Of 200 unforced counted-only random routes (5-frame delay), 49 reached 3★, 47 2★, 61 1★ and 43 were defeats (mostly repeated centre shoves of A); with all-item aims 3/14/40 and 143 defeats. The dense scans at shots 1 and 2, the half-step offset scan and the scans after A and after B found no shot that took two whole groups. The 0.05 m grids with `PROBE_DELAY=5` (1476 aims each, shots 1 and 2) found one: (−0.2, 1.4, 0) clips the left edge of sandbag A and deflects into sandbag B for a 1-shot win. Jittered grids around it give 1 of 81 aims; moving the ice tower to z 0.05–0.2 (47301–47303) did not change that. The solver never finds it.

Routes R1 (recorded), R2 (B first), R3 (0, 1.22 then −0.65, 1.52), W (middle of A first, 2★ in 3), W2 (marshmallow first, then the centre aim at A, which lays only the sandbag) and W3 (ice-tower top first, 2★ in 3) gave the same first contacts, progress per shot and stars in Lite, Full and Full with HUD. Full and Full with HUD were frame-identical. On R1, R3, W and W3 the sets also match in Lite. On R2 the bottle is lowered in Lite but leaves the table in Full; on W2 sandbag B leaves the table in Lite and is lowered in Full. No counted, not-yet-scored item was moving at any verdict (27 runs, max 0.0001 m/s); the longest resolve was 3.17 s.

Both strict stability windows passed (7 objects, 2.8 mm horizontal, 3.1 mm vertical, 0.31°). The closest campaign layouts are 131 (0.336), 91 (0.340) and 164 (0.344); 181 is at 0.455. Brown share 0 % (ice 57 %). In the Mobile frame both standing sandbags, the bottle top and the rope are readable; the ice tower is the tallest piece. All 182 solutions replayed to 3★ in 824 shots, physics hash `a143328fb2b1068f` unchanged; the level hash `41bec0412b060e1f` was set by hand. Clearing 181 now continues to 182; clearing 182 completes the page and the campaign (`next_level` 0).

These findings are reusable for chapter 10:

- A `sandbag:sx` standing on the table is the lay-down item: a high ball lays it in place (top 1.14), a centre or low ball slides it and it stays standing (top 1.28). `sandbag:sx/90` tips at any height. Crates, cardboard, planks and tins on their end are thrown off the table or break.
- Two standing sandbags in a row do not domino: the back one catches the front one leaning above the rope (gap ≤ 0.45). A sandbag in front of a light standing item (`orange_bottle`, 0.25 m gap) lays both. A centre shove moves the sandbag sideways in proportion to |x| (none at x 0, 0.14 m at x 0.45), so a domino pair has to stand at x ≈ 0.
- A standing sandbag raised on a post drops to the table from any hit. Anything behind it (a tower, a post) catches it leaning above the rope, and on an iron + marshmallow post a marshmallow shot leaves it lying on the iron (top 1.53).
- Small items stacked on a standing sandbag ride down with it and stay above the rope.

## Boardwalk Alleys 180

The Last Turn (180) is lab fixture 43231. Its product list and platform are identical; only `id`, `title` and `design` changed. It is the Boardwalk Alleys finale and the last campaign level: four groups, a solver minimum of four shots, 3★ ≤ 4 and 2★ ≤ 5 over 6 balls, and a 90° turn after every shot (shot k fires at 90·(k−1)°; in table coordinates a shot travels −z at 0°, +x at 90°, +z at 180° and −x at 270°). Ball 1 is normal, ball 2 heavy, ball 3 a burst ball and ball 6 heavy again (`ball_sequence` {2: heavy, 3: burst, 6: heavy}), so both heavy balls land on 90°. The stars follow the finale template (3★ ≤ min, 2★ ≤ min + 1, balls min + 2). The brief's 6–8 solver shots and a fifth group did not fit (rounds e1–e25, fixtures 43001–43294; see the verification note).

- **A, weight on the table** (counted): `iron_weight` p01 lying across the table (turned 90°) at (0.52, −0.05), with `peanut_tin` p02 touching it on the outside at (0.88, −0.05).
- **B, shelf at the front right** (counted): `jam_blue` p18 (y 2.13) on a post at (0.3, 0.5) of sandbag, iron, sandbag, iron (all turned 90°), and `tin_can_teal` p12 (y 1.54) on a lower post of sandbag and iron at (0.66, 0.58).
- **C, crates at the back centre**: two uncounted `ring_toss_crate` at (−0.25, −0.78) carrying a counted `gummy_tub` p13 (y 1.85) and `jam_orange` p16 (y 2.19).
- **D, tall post at the back left**: iron, sandbag, iron, sandbag, iron, iron at (−0.75, −0.42), carrying a counted `plush_box` p21 (y 2.91) and `jam_red` p22 (y 3.31). 22 objects.

The goal is `count(8)`. No item is protected.

A normal ball never moves the weight. A heavy ball pushes it off only at 90°, when the edge is about 0.56 m away along the shot and the tin lies behind the weight in that line: heavy ball 2 at the weight takes A in 16/20 after every opening (D, C, a miss); at 0° a heavy ball at the weight does nothing (19/20). The heavy ball's path at 90° is the table strip z ∈ [−0.17, 0.12] for x < 0.3; anything left there blocks the weight, which is why C and D stand at the back, where the debris of 0° shots falls off the back edge. Burst ball 3 at 180° at the blue jar takes the whole shelf (18/20 after D and A, 18/20 after C and A); at the tin, 10/20. Normal balls at the shelf take one item. A normal ball clears D (25/25 at 0°, 24/25 at 270°) and C (23/25 at 0°, 19/25 at 270°).

The 3★ route is: a normal ball at C or D (0°), heavy ball 2 at the weight (90°), burst ball 3 at the blue jar (180°), a normal ball at the other back post (270°). Each of the eight wrong normal-1 openings (weight, peanut tin, blue jar, tin, miss, table, both shelf columns) gave 2★ in 5 by hand (A, B, C, D in either order; 0- and 5-frame delay). Burst ball 3 spent on C or D leaves the shelf for two normal balls (2★ in 5); spent on nothing or the weight, 1★ in 6. Heavy ball 2 spent elsewhere leaves A for heavy ball 6 (at 90° again): 1★ at best. **One wasted shot can lose the level:** heavy ball 2 into the lower part of D at 90° topples the column along the shot, and its top iron (p20) lands in the weight's path; heavy ball 6 then hits p20 and A stays (0/20 after a heavy shot at the plush box; 11 of 40 aims in a grid over D). Rounds e20–e25 (moving A forward, sandbag tops on D, a curb) did not remove it; it is an open question for the owner.

The stock Lite solver wins at beam 1 (the smallest winning beam) in four shots by the intended route: (−0.14, 1.85, −0.78) → (0.05, 0.98, −0.88) → (−0.30, 1.89, −0.50) → (0.43, 3.20, −0.77), i.e. C, heavy at the peanut tin behind the weight (takes A), burst at the column under the blue jar (takes B), D. Beams 2, 3, 6 and real-scene (beam 6) found no 3★ in 4 (best 7/8). With a 3-shot limit (fixture 43731) it found no win at beams 1, 2, 3, 6 and 16. The recorded route is the beam-1 route.

Of 2720 random continuations after 17 forced prefixes (eight wrong normal-1 openings, five wasted heavy balls 2 after D, four wasted burst balls 3 after D and A; counted-only and all-item aims, 80 each), none reached 3★. Two prefixes are not wastes: heavy at the peanut tin at 90° pushes the weight (10/80 3★), and burst at the tin usually takes the whole shelf (45/80). Of 200 unforced counted-only random routes, 2 reached 3★, both by the intended route (10×2★, 37×1★, 151 defeats); with aims at all items 0 of 200.

Scans along the intended route (after C or D, after A, after B; 6 × 460 aims) and 0.05 m grids at shots 1–3 with a 5-frame delay (3 × 2378 aims) found no shot that took two whole groups. With only misses before the shot, the dense scan (4 × 460) and the half-step offset scan (OX 0.05, OY 0.075) found C and D together: heavy ball 2 at 90° 10 and 8 times (the heavy ball pushes D's column onto C), burst ball 3 at 180° 2 and 2 (plus B and C once in the offset scan), a normal ball 4 at 270° 0 and 1. None shortens the minimum (A still needs a heavy ball at 90°, and the 3-shot limit is unsolvable). Shot 1 never took two groups; an earlier draft with heavy ball 1 (fixture 43204) did, which is why ball 1 is normal.

Routes A (3★ in 4), W (miss, heavy at A, burst at the blue jar, C, D; 2★ in 5) and X (D, heavy at A, burst at C, blue jar, tin; 2★ in 5) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical; Lite credited 0–14 frames later.

Both strict stability windows passed (22 objects, 3.7 mm horizontal, 2.0 mm vertical, 0.13°). In the Mobile frame at 0° seven of the eight counted items are visible; the counted weight is hidden behind the shelf posts and shows up after one turn, where it looks like the post weights. The closest campaign layouts are 169 (0.336), 178 (0.341) and 82 (0.366). All 180 solutions replayed to 3★ in 820 shots, physics hash `a143328fb2b1068f` unchanged, before the hash `8af6822f21e5ce22` was set by hand.

There is no world after Boardwalk Alleys: clearing 180 completes the page and the campaign (`next_level` 0, no Next button), handled by the generic end-of-campaign code as 160 was when it was the last level.

These findings are reusable:

- On a turntable, a heavy-ball weight pays off only at the angle where it is close to the edge with its partner behind it, so the ball sequence picks the moment: put the heavy ball on that shot (and a spare heavy ball four shots later, on the same angle).
- A tall post upstream of the heavy ball's lane at the paying angle is a defeat risk: a heavy shot into its lower part topples the column along the shot into the lane.
- A heavy ball fired between two back posts at 0° glances off the first and carries into the second (two groups); a normal ball does not.
- A tall post in front of the cannon at the burst angle blocks the burst shelf behind it once its items are gone; keep tall columns to the side at that angle.
- Debris of 0° shots falls off the back edge, so back-row groups do not spoil a lane at 90°; front-left groups always did.

## Boardwalk Alleys 179

Heavy, Then Burst (179) is lab fixture 41263. Its product list and platform are identical; only `id`, `title` and `design` changed. It is the last regular level before the 180 finale: three groups, a solver minimum of three shots, 3★ ≤ 3 and 2★ ≤ 4 over 5 balls, no turntable. It is the first Boardwalk Alleys level (and the first since 100) that grants two different special balls: ball 1 is heavy, ball 2 is a burst ball and ball 4 is heavy again. Each special ball pays off on exactly one group; the third group falls to a normal ball. The groups are kept apart by height.

- **A, weight on the table** (counted): `iron_weight` p01 at (0.6, −0.3) with `jam_orange` p02 touching it behind, at (0.6, −0.66).
- **B, shelf on two posts** (counted): `jam_blue` p16 (y 2.13) on a post at (−0.33, −0.5) of sandbag, iron, sandbag, iron (all turned 90°), and `tin_can_teal` p14 (y 1.76) on a post one block lower at (−0.8, −0.15) of sandbag, iron, sandbag.
- **C, tall post at the back**: six uncounted iron weights at (0.08, −0.82), carrying a counted `gummy_tub` p19 (y 3.13) and `jam_red` p20 (y 3.47).
- An uncounted sandbag at the front (−0.3, 0.55). 20 objects.

The goal is `count(6)`. No item is protected and no single shot loses the level.

A normal ball cannot move the 6 kg weight (normal ball at A: 14/20 nothing, 6/20 the jar). The heavy ball pushes the weight and the jar off together (22/25 at the weight, 19/20 at the jar above it, 18/20 for heavy ball 4), but only because the jar touches the weight: with a gap it was 3–9/20. A burst pushes from the first contact and ignores walls, so its partner must lie between the contact and the edge: burst ball 2 at the blue jar takes the whole shelf (20/20 after A, 20/20 after a miss), but at the tin takes the tin only (20/20). Heavy or normal balls at the shelf take one item (heavy 20/20 single each, normal 15/20 single and 5/20 nothing). Any ball at C clears it (heavy 25/25, burst 20/20, normal 23/25).

The only 3★ route is: heavy ball 1 at the weight, burst ball 2 at the blue jar, a normal ball at C. A wrong heavy-1 opening leaves heavy ball 4 for A; hand continuations (5-frame delay) gave 2★ in 4 after each of the seven wrong openings that miss B (C low and high, miss, table, C's column, B's column, the front sandbag), and after heavy ball 1 at the blue jar or the tin (burst ball 2 at the other B item). A burst ball 2 spent on C, C's top or the tin leaves B for normal balls: 2★ in 4. Burst ball 2 into nothing gives 1★ in 5.

The stock Lite solver fails at beam 1 (best 5/6): its greedy first step is a heavy shot at (−0.1, 2.2) that takes the blue jar and then deflects into C's column (3 credits), and A plus the tin do not fit in two more shots. The smallest winning beam is 2: (0.73, 0.98, −0.30) → (−0.23, 2.13, −0.50) → (0.03, 3.46, −0.91). Beams 3 and 6 and real-scene (beam 6) also win in three, always A, then the blue jar, then C. With a 2-shot limit (fixture 41763) it found no win at beams 1, 2, 3, 6 and 16 (best 4/6). The recorded route is heavy at A (0.6, 1.0, −0.3), burst at the blue jar (−0.33, 2.2, −0.5), C (0.08, 3.13, −0.82).

Of 1440 random continuations after nine forced wrong heavy-1 openings and 960 after six wasted burst-2 prefixes (counted-only and all-item aims), none reached 3★. One more prefix is not a waste: burst ball 2 at C's column below its items ((0.08, 1.6–2.0, −0.82)) reaches the blue jar and the tin through the column and takes the whole shelf, leaving C's top; continuations then reached 3★ in 61/80 (counted-only) and 4/80 (all items). It still uses heavy at A, burst at B and normal at C. Of 200 unforced counted-only random routes, 9 reached 3★, all by the intended route (60×2★, 36×1★, 95 defeats); with aims at all items it was 1 of 200, also intended.

The dense scans (391 aims for shots 1–4), the half-step offset scans (OX 0.05, OY 0.075), a 0.05 m grid at shots 1–3 (1763 aims each, 5-frame delay) and a low table grid at shot 1 (656 aims) found no shot that took two whole groups. Shots with three or more credits: heavy ball 1 takes the blue jar and all of C in 7 of 1763 aims and all of B in 8; burst ball 2 takes the blue jar and all of C in 1. A normal ball at shot 3 never took all of B (the "gap shot" of earlier rounds, below).

Routes A2 (3★ in 3), W2 (heavy at C, burst at the blue jar, miss, heavy 4 at A; 2★ in 4) and X (heavy at A, burst at C, blue jar, tin; 2★ in 4) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical; Lite came 3–13 frames later. A first version of route A aimed the burst at the jar's lower edge (y 2.13) and in Full with HUD first touched the iron under the jar (p13) instead; the recorded route aims at y 2.2.

Both strict stability windows passed (20 objects, 2.2 mm horizontal, 1.5 mm vertical, 0.08°). All six counted items are visible in the Mobile frame; the orange jar shows only its lid above the counted weight, and the counted weight looks the same as the post weights. The closest campaign layouts are 82 (0.304), 166 (0.305), 177 (0.315), 94 (0.325) and 171 (0.330): above the ~0.3 floor, below the 0.32 aim. All 179 solutions replayed to 3★ in 816 shots before the hash `23bab011519411e1` was set by hand.

These findings are reusable:

- A heavy ball pushes a counted iron weight and a jar off together only when the jar touches the weight (18/20; 3–9/20 with a gap), and only along a clear path: a post column at x −0.2 in the way dropped it to 3/20.
- A burst at table height reaches half the table (radius 1.15 against a table radius of 1.08), so table-level groups couple. Put the burst pair on a shelf above the other groups.
- On a two-post shelf the burst must hit the inner item (the partner lies between the contact and the edge); at the outer item it takes that item only.
- A normal ball glancing off the inner side of the outer shelf item flew into the inner jar and took the whole shelf (10 of 1763 aims). A heavier outer item did not help; lowering the outer item by one block did (0 of 1763), because the glancing ball now hits the inner post's column.
- A burst ignores walls: a burst at a post column below its items can reach a shelf next to it.
- Fire risky grids both on the first ready frame and a few frames later (`PROBE_DELAY` in `tools/agent179/probe.gd`).

## Boardwalk Alleys 178

Burst at the Gate (178) is lab fixture 39132. Its product list and platform are identical; only `id`, `title` and `design` changed. It is a regular level: three groups, a solver minimum of three shots, 3★ ≤ 3 and 2★ ≤ 4 over 5 balls, and a 90° turn after every shot. It is the third turntable-plus-granted-ball level (176 heavy, 177 bounce, 178 burst): balls 1 and 2 are burst balls, so burst ball 2 always lands on the table turned 90°.

- **Gate G** (counted): `jam_blue` H p01 at (0.55, 0) (inner) and `jam_blue` Q p02 at (0.9, 0) (outer, near the edge), on the table.
- **Short post L** at (0.45, 0.62): uncounted iron weight, sandbag and iron weight, carrying a counted `gummy_tub` p10 (y 1.91) and `jam_red` p12 (y 2.25).
- **Tall post T** at (−0.58, −0.5): seven uncounted iron weights, carrying a counted `gummy_tub` p16 (y 3.49) and `jam_orange` p17 (y 3.83).
- **Wall**: an uncounted iron weight p05 at (0.55, −0.37), behind H.

The goal is `count(6)`. No item is protected and no single shot loses the level.

The decision is when to spend burst ball 2. A burst pushes from the hit item towards its partner in table coordinates, so the turn angle matters only through which jar the cannon can reach. At 0° H is hidden behind L's column (20/20 aims take nothing) and Q shows only on its outer edge (x 1.0–1.15 takes Q alone). After one turn the jars stand in line at the back centre with H in front, and burst ball 2 at H takes both: 20/20 after an L opening and 20/20 after a T opening. At 180° the wall hides H (20/20 nothing), and Q can be taken alone from a narrow strip at the table edge (x −1.10…−1.15, 6 of 21 aims). At 270° H is open to a normal ball once Q is gone. One normal ball clears each post: L at 0° 24/25, T at 0° 25/25 (also at its top), L at 180° 21/25, T at 180° 13/25 (20/25 aiming at least 0.1 m above the gummy tub; lower aims hit the column top).

The only 3★ route is: a post at 0°, burst ball 2 at H after the turn, the other post at 180°. Both post orders work. Every one of nine wrong burst-1 openings (H, Q, Q's top, L's column, T's column, the table, a miss, over T, the gap between the posts) leaves burst ball 2 for the gate, and hand continuations gave 2★ in 4 in both post orders (with a 5-frame firing delay). Spending burst ball 2 on the other post leaves the gate for normal balls: Q from the narrow strip at 180° and H at 270° give 2★ in 4. Burst ball 2 into nothing gives 1★ in 5.

The stock solver wins 3★ in three shots from beam 1: (−0.56, 3.83, −0.51) → (0.11, 0.97, −0.91) → (−0.56, 1.91, −0.63). Beams 2, 3 and 6 and real-scene (beam 6) also win in three, all T first, then the gate, then L. With a 2-shot limit (fixture 39632) it found no win at beams 1, 2, 3, 6 and 16 (best 4/6). The recorded route is T (−0.58, 3.6, −0.5), burst at H (0, 1.07, −0.55), L (−0.45, 2.0, −0.62).

Of 2560 random continuations after 32 forced wrong openings (sixteen openings × counted-only and all-item aims; nine wrong burst-1 openings and seven wasted burst-2 prefixes), none reached 3★. Of 200 unforced counted-only random routes, 30 reached 3★, all by the intended route (T/gate/L 20, L/gate/T 10), with 15×2★, 15×1★ and 140 defeats; with aims at all items it was 0 of 200 (3×1★).

The standard dense scans (391 aims for shots 1–4), the half-step offset scans (OX 0.05, OY 0.075) and a 0.05 m grid over the posts at shots 1–3 (1591 aims each, fired 5 frames after ready) found no shot that took two whole groups. At 90° 11 aims of the dense scan take the whole gate with burst ball 2; that is the intended shot. One grid aim takes T and part of L.

Routes A (T, burst at H, L; 3★ in 3), W (burst ball 1 at Q's edge at 0°, burst ball 2 at H, T, L; 2★ in 4) and X (L, burst ball 2 at T, Q from the strip at 180°, H at 270°; 2★ in 4) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical. Lite and Full differ by a few frames on A and W and by 27–39 frames on X's shots 3 and 4.

Both strict stability windows passed (17 objects, 9.6 mm, 0.26°). The top of T settles by about 1 cm in both windows, more than 177's 2.7 mm. In the Mobile frame at 0° five of the six counted items are visible; H stands behind L's column on purpose, which makes the gate harder to read. The closest campaign layouts are 172 (0.326), 153 (0.327), 177 (0.341), 102 (0.346) and 107 (0.347). All 178 solutions replayed to 3★ in 813 shots before the hash `a9e23937f8fcbf21` was set by hand.

These findings are reusable:

- A burst ball takes a two-item pair at almost any angle when both items are reachable; the push goes from the hit item to its partner in table coordinates. To make a burst pay off at one angle only, hide the inner item at the other angles (a post column at 0°, an uncounted iron wall at 180°) instead of relying on direction.
- Keep a hidden pair from standing side by side in front of the cannon: at 180° a normal ball between two side-by-side jars swept both (fixture 39051). A wall behind the inner jar fixed it.
- The stock solver breaks ties by the summed radius of the remaining counted items (larger first), so a gate near the centre with posts further out made it keep the gate and fail (fixture 39081). Put the posts further from the centre than the gate's mean radius.
- A sandbag at the top of a post's column deflected a low shot up into the other post (fixture 39121, one aim at (0.25, 2.05)). An iron–sandbag–iron column (39132) did not. A sandbag wall dropped its top bag on the hidden jar at 180°; an iron wall did not.
- Fire risky grids both on the first ready frame and a few frames later (`PROBE_DELAY` in `tools/agent178/probe.gd`).

## Boardwalk Alleys 177

Turn, Then Bank (177) is lab fixture 37287. Its product list and platform are identical; only `id`, `title` and `design` changed. It is a regular level: three groups, a solver minimum of three shots, 3★ ≤ 3 and 2★ ≤ 4 over 5 balls, and a 90° turn after every shot. It combines the turntable with granted bounce balls (balls 1 and 2), the second turntable-plus-granted-ball level after 176.

- **Lane W** (counted): `peanut_tin` p01 at (0, 0.17), `peanut_tin` p02 at (0, 0.52) and `jam_blue` p03 at (0, 0.87), in line with the cannon at 0°, the jar in front.
- **Bank post T** at (0.30, −0.35): an uncounted `iron_weight` turned 45° (p04, the bank) and five more uncounted iron weights, carrying a counted `gummy_tub` p14 (y 3.13) and `cotton_candy_tub` p15 (y 3.56).
- **Back-left post P** at (−0.35, −0.73): an uncounted iron weight and a sandbag, carrying a counted `popcorn_bucket` p09 (y 1.62) and `gummy_tub` p11 (y 2.03).

The goal is `count(7)`. No item is protected and no single shot loses the level.

The decision is when to spend the bounce balls. At 0° the lane points at the cannon with the jar in front, and the jar stops a ball. A ball at the jar takes only the jar (20/25, 5 nothing). A bounce ball 1 at the bank takes at most the jar: 19 jar, 2 jar and middle tin, 6 nothing of 27. After one turn the lane lies across the table 0.1–0.3 m in front of the bank's right face, and bounce ball 2 off that face rolls along it. Aimed over x −0.27…−0.07, y 0.96–1.08, it took all three in 24/24 after a T opening at the top of the gummy tub and 24/24 after a P opening. A row level with or behind the bank gets nothing from a bounce, so the bank works only at 90°. At 180° the lane hides behind P (0/32 aims). At 270° the lane lies across the table on the far side of the bank, and a normal ball at the right side of the middle tin takes all three (21/25; x −0.37…−0.31: 20/20). One ball clears each post: T at 0° 25/25 (0.18–0.32 m above the gummy tub's centre, x ±0.15), P at 0° 25/25, P at 180° 24/25 (x 0.25–0.45, y 1.70–2.00), T at 270° 25/25.

A T opening at the gummy tub's centre (y 3.13) instead of its top leaves the cotton candy tub on the post, and it falls during the bank shot; then the bank shot took the whole lane in only 12 of 28 aims.

The only 3★ route is: T at 0°, bounce ball 2 off the bank at 90°, P at 180°. Spending bounce ball 2 elsewhere leaves the lane for a normal ball at 270°, which is 2★ in 4. A jar or miss opening leaves bounce ball 2 for the bank; then P at 180° and T at 270° give 2★ in 4. Hand continuations confirmed this after 10 of 12 wrong openings. The exceptions:
- A bounce ball 1 at the bank's right side (0.42, 1.0, −0.35) clips the jar and pushes the middle tin beside the bank. The bank shot then takes only the near tin (24 of 24 aims), and the best finish found was 1★ in 5. Moving the lane 0.03 m left (fixture 37291) fixed this, but it made bounce-1 lane sweeps at 0° more common (about 14 of 188 aims instead of 2), so it was not used.
- A bounce ball 1 at P's column (−0.35, 1.3, −0.73) hits the jar's left side. When fired a few frames after the table is ready, it scatters the tins, and the bank shot then took both tins in 1 of 12 aims (2★ narrow).

The previous version (fixture 37272: P of two irons, T with four irons above the bank) had shots that skim P's top into T's top. At 180° after a jar or miss opening and the bank shot, a patch of about 5 × 5 cm took both posts, a second 3★ route. Separating the posts by height removed it. Variants on a 0.05 m grid over the posts at shots 1–3 (`pts.py`, 1092, 897 and 1092 aims):

| Variant | Two-post shots at 0°, 90° and 180° |
| --- | --- |
| 37272 (P two irons, T bank + 4) | 0, 9, 2 (+1 lane and T) |
| 37282 (T bank + 5) | 0, 4, 0 |
| 37284 / 37285 (P moved left) | 1, 8, 1 / 0, 3, 1 |
| 37283 (P one iron, T bank + 5) | 0, 0, 0, but P at 180° only 13/30: the popcorn stays on the table |
| 37286 (T bank + 6) | over the 4.1 m tower limit |
| **37287** (P iron + sandbag, T bank + 5) | 0, 0, 0 (also 0 when fired 5 frames after ready) |

On 37287, the standard dense scans (391 aims each for shots 1–4) and the half-step offset scans (OX 0.05, OY 0.075) found no shot that took two whole groups.

A bounce ball 1 can still take the whole lane at 0° from a glancing hit on the jar's edge: 2 of 188 aims on the jar face and around P's column. Those aims give 3★ through lane, T at 90° and P at 180°. Fixture 37272 had the same kind of shot (1 of 143 on the jar face).

Of 2560 random continuations after sixteen forced wrong openings (counted-only and all-item aims), none reached 3★. The openings were:
- bounce ball 1 at the bank's right, centre and left;
- the jar and its top, and the middle tin;
- T's and P's columns;
- the table, a miss, over T and the gap between the posts;
- four wasted bounce balls 2: T then bounce at P, P then bounce at T, T then a miss, T then bounce at the jar.

2★ came up in 0–9 of 80 counted-only continuations per opening. Of 200 unforced counted-only random routes, 0 reached 3★ (38×1★, 11×2★, 151 defeats); with aims at all items it was 0 of 200 (3×1★, 1×2★).

The stock solver (beam 3) wins 3★ in three shots: (0.19, 3.13, −0.35) → (−0.18, 0.98, −0.30) → (0.35, 1.93, 0.73). Beams 1 and 2 stop at 5/7; beam 6 and real-scene (beam 6) win in three. With a 2-shot limit (fixture 37787) it found no win at beams 1, 2, 3, 6 and 16 (best 5/7). The recorded route is T (0.30, 3.38, −0.35), bank (−0.19, 1.05, −0.30), P (0.35, 1.85, 0.73).

Routes A (T, bank, P; 3★ in 3), W (bounce at the bank's left that takes the jar, bank, P, T at 270°; 2★ in 4) and X (T, bounce ball 2 at P, a normal ball at the hidden lane at 180° that hits P's column, a normal ball along the lane at 270°; 2★ in 4) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical. On A and X, Lite was ready for shot 2 at frame 259 and Full at 182, so every later event in Lite comes about 75 frames later. W is frame-identical in all three modes.

Both strict stability windows passed (2.7 mm, 0.10°). In the Mobile frame both posts with their four counted items, the jar and the bank's corner are visible; the two tins show partly behind the jar. The closest campaign layouts are 137 (0.356), 94 (0.358), 62 (0.359) and 102 (0.361); in the chapter 172 (0.366). All 177 solutions replayed to 3★ in 810 shots before the hash `e6dea6af75ed4e3d` was set by hand.

These findings are reusable:

- A bounce ball off a 45° iron weight sweeps a lane only when the lane stands 0.1–0.3 m in front of the weight's face. A lane level with or behind the weight gets nothing. Place the lane so only one turn angle puts it there.
- A jar at the front of a lane stops a normal ball (jam-front alley); a peanut tin in front lets one ball sweep the lane. A glancing bounce ball on the jar's edge can still sweep the lane in a few aims.
- Keep 0.5 m between the near lane item and the bank's centre. At 0.46 m the first contact of the bank shot (bank or tin) flipped between Lite, Full and Full with HUD.
- Two back posts couple through shots that skim the shorter post's top into the taller one. A height gap of about 1.1 m between their top items (P iron + sandbag, T bank + 5 irons) removed it. A standard 0.1/0.15 m scan misses these shots; scan the posts' region on a 0.05 m grid.
- The lab probes and the solver fire on the first frame the table is ready. Firing a few frames later (as `rnd.gd` and a player do) changed chaotic outcomes: a bounce ball at the jar's edge took nothing at 0 frames and the whole lane at 1–30 frames. Measure risky shots both ways (`PROBE_DELAY` in `tools/agent177/probe.gd`).

## Boardwalk Alleys 176

Heavy After the Turn (176) is lab fixture 35860. Its product list and platform are identical; only `id`, `title` and `design` changed. It is a regular level that opens the stretch toward the 180 finale: three groups, a solver minimum of three shots, 3★ ≤ 3 and 2★ ≤ 4 over 5 balls. It delivers the one combination the chapter had not had: the 90° turntable (168–170) together with a granted ball. Balls 2 and 4 are heavy (as on 165 and 171), so shot k is fired after k−1 quarter turns and the heavy ball 2 always meets the table at 90°.

- **Alley W** (counted): an `iron_weight` turned 90° p01 at (0.36, −0.55) and a `peanut_tin` p02 at (0.72, −0.55), side by side across the back. Both stand on the table.
- **Left post P1**: five uncounted iron weights at (−0.80, 0), carrying a counted `plush_box` p13 (y 2.83) and `popcorn_bucket` p14 (y 3.30).
- **Right post P2**: three uncounted `sandbag`s turned 90° at (0.14, 0.85), carrying a counted `plush_box` p10 (y 1.69) and `popcorn_bucket` p12 (y 2.16).

The goal is `count(6)`. No item is protected and no single shot loses the level.

The decision is when to spend heavy ball 2. A normal ball never moves the 6 kg weight. At 0° the weight and the tin stand across the line of fire. After one turn they stand in line with the weight in front, and a heavy ball into the weight pushes it into the tin and both go off the back edge. The aims that work cover the left part and middle of the weight's face: 20/20 at x −0.63…−0.47, y 0.98–1.10 after P1, and 20/25 over ±0.16 m (the column at the right edge, x −0.39, takes nothing). After P2 the result was also 20/25. One ball at the plush box clears a post: P1 25/25 as the opening at 0°, 24/25 at 180°. For P2 at 180° the lower part of the box (y 1.57–1.65) gives 15/15 and y 1.69 gives 3/5. Higher aims (y 1.73–1.77) take only the plush box in 4 of 10. P2 as the opening at 0° takes the whole post with 22/25 aims at x −0.01…0.19, y 1.84–2.04. P1 is a tall post at the left edge and P2 is a short post in front and to the right, so no turn puts them in one ball path. Dense lateral scans (391 aims each for shots 1, 2 and 3, `scan.py`) found no shot that took two whole groups. Two kinds of shot did cross groups:

- A ball into P2's top sandbag at 0° (0.14, 1.62, 0.85) took the tin and the popcorn bucket. It is a wasted shot that finishes no group.
- A heavy ball 2 into P1's column at 90° took P1 and the tin in 2 of 25 aims. The weight stayed.

The only 3★ route is: a post at 0°, heavy ball 2 into the weight at 90°, the other post at 180°. If heavy ball 2 goes to a post, the weight waits for heavy ball 4 at 270°. At that angle the tin stands in front: 9 of 15 aims at the right half of the weight (x ≥ 0.55) take both, and the left half takes only the tin. Every other opening costs a shot.

Of 2560 random continuations after sixteen forced wrong openings, none reached 3★. Both counted-only and all-item aims were run. The openings were:
- P2's popcorn top and popcorn centre;
- P2's plush right edge, P2's top sandbag and P2's column;
- a normal ball at the tin and at the weight;
- P1's column and P1's popcorn top;
- the table, the gap between the posts, over P1 and a miss;
- three heavy-ball-2 wastes (P1 then heavy at P2, P1 then a miss, P1's column then P1).

After each opening, 2★ came up in 1–15 of 80 counted-only continuations. Hand continuations (heavy ball 2 at the weight, then both posts) reached 2★ in 4 shots after every opening that leaves P2 whole. Openings that take only P2's popcorn leave the plush box lying on the table near the middle. Their 2★ routes in the forced runs needed a low aim at the box on the table. An aim at P2's plush middle at (0.2, 1.85, 0.8), first meant as a wrong opening, takes the whole post (24/80 3★) and was dropped from the list.

Of 200 unforced counted-only random routes, 14 reached 3★. Thirteen opened with a whole post. One opened at P2's plush box only (0.00, 1.69, 0.85); its popcorn bucket fell back onto the table into the alley lane, and the heavy ball swept it off with the weight. That is a sloppy P2 opening rather than a wrong one. With aims at all items it was 0 of 200.

The stock solver wins 3★ in three shots in Lite with beams 1, 2, 3 and 6 and in real-scene mode (beam 6). Beam 1 is enough: P1 (−0.66, 2.83, 0), heavy (−0.55, 0.98, −0.36), P2 (−0.14, 2.30, −0.85). Beams 2, 3 and 6 open on P1 at (−0.80, 2.69, 0) and hit the weight lower and further left. With a 2-shot limit (fixture 36860) it found no win at beams 1, 2, 3, 6 and 16 (best 4/6).

Routes A, W and X gave the same first contacts, credits per shot and result in Lite, Full without HUD and Full with HUD:
- A: P1, heavy weight, P2; 3★ in 3.
- W: a normal ball at the weight, heavy weight, P2, P1; 2★ in 4.
- X: P1, heavy ball 2 wasted on P2, a normal ball at the weight, heavy ball 4 at the tin, which takes only the tin; lost after 5.

Full and Full with HUD were frame-identical. Items that fall into the sea move frames in Full. In A and X, P1's plush box is credited 3 frames earlier and its popcorn 16 frames later (143 → 159). The game is therefore ready for shot 2 16 frames later, and every later event moves by about 16 frames. The victory in A comes at 420 instead of 394. In W everything is frame-identical up to shot 4, where P1's plush box comes 4 frames earlier and the victory 17 frames later (456 → 473). A first version of route X aimed shots 3 and 4 into empty space. Those shots touched only scenery, and Lite logged a scenery first contact there that Full did not. That version was replaced.

Both strict stability windows passed (3.4 mm, 0.11°). In the Mobile frame, P1's plush box and popcorn, P2's plush box and popcorn, and the tin are visible. The counted weight shows only partly, as a navy face to the right of P2's sandbag column and under the tin. The closest campaign layouts are 175 (0.318), 166 (0.326) and 173 (0.365). That is below the 0.32 aim but above the ~0.3 bar. The distance comes from the iron and sandbag posts, not ice. All 176 solutions replayed to 3★ in 807 shots before the hash `880f9ce86ae02efe` was set by hand.

These findings are reusable:

- A heavy ball pushes an iron weight off the table only when the weight stands within about 0.6–0.68 m of the edge along the ball's travel. 35033 gave 15/15; weights further in (35030–35032) gave 3–8 of 20. A turntable alley therefore has to put the weight near the edge it will be pushed toward after the turn.
- The second alley item must not be a light, cheap credit. With a juice carton or a soda cup next to the weight, the greedy solver took the carton together with a post and left the weight with no heavy ball in line; it found no 3★ at any beam (35770, 35800, best 5/6). A 0.55 kg peanut tin (or a jam or orange jar) fixed it (35810–35814).
- Corridor walls along the heavy lane are clipped by the ball after the turn and block it (c6, 35700–35723). Uncounted walls help on 169 and 170, but not on a lane that a turn brings into line.
- Keep the second post out of the line to the first post at every angle. A post near the middle front deflected aims into the left post (35188, 35238, 35820, 35822; 35822 won in 2). A post at x ≈ 0.14–0.2 stayed clean.
- An iron-weight post in front of the alley hides a counted weight from the cannon (35814, otherwise a full pass). A narrow base of sandbags turned 90° lets the weight show beside it.

## Boardwalk Alleys 175

Over the Glass (175) is lab fixture 33467. Its product list and platform are identical; only `id`, `title` and `design` changed. It is a regular level and a breather after the 174 milestone: three groups, a solver minimum of three shots, 3★ ≤ 3 and 2★ ≤ 4 over 5 normal balls, no granted balls and no turntable. After heavy (171), bounce (172) and burst balls (173–174) it brings back a protected item for the first time since 164. On 164 the glass lay on the table in front of a lane; here it stands on a low post in front of a tower.

- **Glass G** (protected): uncounted two `sandbag`s turned 90° at (0, 0.50), carrying a protected `cola_glass` p09 (centre y 1.55, top y 1.86).
- **Centre tower C**: uncounted `iron_weight`, sandbag, iron weight, sandbag at (0, −0.35), carrying a counted `plush_box` p16 (y 2.19) and `cotton_candy_tub` p19 (y 2.68).
- **Left post L**: uncounted iron weight, sandbag, iron weight, sandbag, iron weight at (−0.80, −0.35), carrying a counted `gummy_tub` p20 (y 2.49) and `cotton_candy_tub` p21 (y 2.92).
- **Right post R**: uncounted iron weight, upright `sandbag`, iron weight at (0.80, −0.35), carrying a counted `plush_box` p15 (y 1.97) and `cotton_candy_tub` p18 (y 2.46).

The goal is `count(6)` with the glass kept on the table. The glass shatters at an impulse of 3.0, so any ball that touches it loses the level.

The decision is the height of the shot at the tower. The ball leaves the cannon low (pivot y 0.735) and is still rising when it passes the glass, so a ball at the middle of the plush box hits the glass even though the box looks clear of it from the camera. Aims at the plush box at y ≤ 2.2 lose: 19 of 25 aims across the box centre (x −0.16…0.16, y 1.98–2.22) shattered the glass; the other 6 credited nothing or one item and never the tower. Aims at the top of the box or the bottom of the tub (y 2.35–2.55) fly over the glass and take both items, 25/25 as the opening and 25/25 after both side posts. Aims at the middle or top of the tub usually take only the tub (21/25); the plush box is then still reachable from above (y 2.3–2.6 takes it), so nothing is stranded. On the side posts one ball at the lower item takes both (L gummy tub 24/25 at y 2.47–2.63, R plush box 24/25), while a ball at the top tub takes only the tub (L 25/25, R 19/25). Low aims at the gummy tub hit the iron weight under it. A ball into the right post's column also takes the whole post. The only 3★ route is the three posts, one ball each, in any order, with the tower shot over the glass. Any other opening costs a shot (2★ at best); a ball at the glass, at the middle of the plush box or just over the glass loses at once.

Of 2080 random continuations after thirteen forced wrong openings (the glass, the middle of the plush box, just over the glass, the tower tub's top, over the tower, the tower column, each side post's top tub, the low gummy aim, the left column, the table at the front and between the posts, and a miss), counted-only and all-item aims, none reached 3★. The three losing openings end the level; after the other ten, 2★ came up in 4–11 of 80 counted-only continuations, and hand continuations (the three posts) reached 2★ in 4 shots after each. Of 200 unforced counted-only random routes, 10 reached 3★, every one opening with a shot that took a whole post, and 137 were lost to the glass; with aims at all items it was 0 of 200. The stock solver wins 3★ in three shots in Lite with beams 1, 2, 3 and 6 and in real-scene mode (beam 6). Beam 1 is enough; it opens on the tower at (0, 2.52, −0.35), the bottom of the tub (beam 3 opens on the right post's tub bottom first). With a 2-shot limit (fixture 34467) it found no win at beams 1, 2, 3, 6 and 16 (best 4/6). Routes A (tower, L, R; 3★ in 3), W (the tower tub's top, the plush box, R, L; 2★ in 4) and X (the middle of the plush box; lost after one shot) gave the same first contacts, credits per shot and result in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical. Items that fall into the sea move frames in Full: in route A the plush box is credited 2 frames earlier, the right post's items swap credit order (338/376 → 340/328) and the victory boundary comes 26 frames earlier (384 → 358); in route W the plush box of shot 2 is credited 39 frames earlier (243 → 204), the game is ready for shot 3 37 frames earlier and for shot 4 73 frames earlier (378 → 305), and the victory comes 63 frames earlier (500 → 437); in route X the defeat comes one frame earlier. Both strict stability windows passed (2.79 mm, 0.11°). All six counted items and the glass are visible in the Mobile frame; the protection badge sits over the lower half of the centre plush box, whose top and bear ears show above it, which also marks the losing height. The closest campaign layouts are 174 (0.361), 169 (0.368) and 166 (0.377); 164, the other glass level, is 0.529 away. The distance comes from the iron and sandbag posts, not ice. All 175 solutions replayed to 3★ in 804 shots before the hash `66ad159867c2483b` was set by hand.

These findings are reusable:

- A protected item on a low post in front of a tower is a vertical version of 164's glass: the rising ball turns the middle of the tower's lower item into the trap. The tower height sets the window. With a 5-layer tower the plush box was above every losing line (all five solver aims at it took the tower: 33104, 33105, 33110, 33111). With a 3-layer tower (33100, 33101, 33107, 33112, 33113), or with the glass on three sandbags or two iron weights under a 4-layer tower (33114, 33115, 33138, 33139), at most one of the solver's ten tower aims took the tower and the rest lost or took only the tub. Two sandbags under the glass and a 4-layer tower behind it (33108, 33467) gave a clean window of about 0.25 m.
- Upper-item-only shots on a tower behind glass can strand the lower item if no safe aim remains under the glass line. Check the lower item again after the top one is gone (here y 2.3–2.6 still takes the plush box).
- A heavy lemonade jug on a side post fell onto the centre tower when shot (33362, 33416), and the solver won in 2 shots. Light items on the side posts stayed apart.

[Measurements, receipts and reproduction](../verification/boardwalk_level_175.md)

## Boardwalk Alleys 174

Four Stalls (174) is lab fixture 31151. Its product list and platform are identical; only `id`, `title` and `design` changed. It is the scaled-down chapter milestone: the five-group, 5–6 shot attempt at 170 failed, so 174 has four groups and a minimum of four stock-solver shots, with 3★ ≤ 4 and 2★ ≤ 5 over 6 balls. It combines the 173 burst row with three posts separated by height, as on 171–172: a tall tower stands behind a short front post and carries its items above it. Balls 1 and 5 are burst balls (`ball_sequence` {1: burst, 5: burst}); there is no turntable.

- **Back row R**: counted `tin_can_red` p01 (−0.45, −0.50), `cotton_candy_tub` p02 (0, −0.88) and `cotton_candy_tub` p03 (0.45, −0.50), with an uncounted `iron_weight` p04 turned 90° at (0, −0.30) in front of the middle tub.
- **Left post P1** (front left): five uncounted `sandbag`s turned 90° at (−0.75, 0.30), carrying a counted `plush_box` p19 (y 2.13) and `soda_cup` p21 (y 2.64).
- **Jam post P2** (front right): uncounted sandbag, `iron_weight`, sandbag at (0.80, 0.30), carrying a counted `jam_blue` p15 (y 1.77).
- **Tower P3** (back right, behind P2): uncounted iron weight, sandbag, iron weight, sandbag, iron weight, iron weight at (0.84, −0.15), carrying a counted `plush_box` p22 (y 2.91) and `cotton_candy_tub` p23 (y 3.40).

The goal is `count(8)` with 6 balls. The star limits are 3★ ≤ 4 and 2★ ≤ 5. There is no protected item and no shot that loses the level at once.

The one decision is where to spend the first burst ball. A burst ball at the row blows all three items over the back edge: at the weight 25/25 aims, at the middle tub 25/25, at the right tub 20/25, at the tin 12/25 (8 only part of the row, 5 nothing). A normal ball never took the whole row: 0 of 162 dense aims across the row plane (79 one item, 4 two, 79 nothing) and 0 of 45 aims at the three items. After the row, one normal ball clears each post: P1 24/25 aims (1 only the plush box), the jam 25/25 aims at its upper half (y 1.80–1.98; lower aims hit the sandbag under it, 20 of 35 over the full height), P3 25/25 aims at the plush box (aims at the top tub take both in 14/25). Post shots never took another group. A burst ball at post items takes only that post (45 aims: 15 P3, 12 P1, 7 P2, 9 one item, 2 nothing), never the row or a second post; a burst at the middle of the tower drops the jam from the next post, which does not shorten the route. The only 3★ route is the burst ball into the row, then the three posts in any order (4 shots). Any other first shot leaves the row for burst ball 5, so 2★ at best.

Of 1920 random continuations after twelve forced burst wrong openings (each post's items, each post's column, the jam, the table at the front and between the posts, over the row and a miss), counted-only and all-item aims, none reached 3★; 2★ came up in 1–24 of 80 counted-only continuations after every opening. Hand continuations (the three posts, a normal ball at the tin, burst ball 5 at the weight) reached 2★ in 5 shots after all twelve openings. Of 200 unforced counted-only random routes, 6 reached 3★, every one opening with the burst ball on a row item that took the whole row; with aims at all items it was 0 of 200. The stock solver in Lite needs beam 2: beam 1 ends at 7/8; beams 2, 3 and 6 and real-scene mode (beam 6) win 3★ in four shots, each time opening with the burst ball at the right cotton candy tub (0.45, 1.22, −0.50). With a 3-shot limit (fixture 31152) it found no win at beams 1, 2, 3, 6 and 16 (best 6/8 at beam 1, 7/8 at the others), so the minimum is four shots. Routes A (burst at the weight, P1, P3, jam; 3★ in 4), W (burst at the jam, P1, P3, normal ball at the tin, burst ball 5 at the weight; 2★ in 5) and X (burst at the tower's plush box, P1, jam, tin, burst ball 5; 2★ in 5) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical. Items that fall into the sea move frames in Full: in route A the tower's plush box is credited 44 frames earlier (398 → 354), the game is ready for shot 4 41 frames earlier and the jam is credited 41 frames earlier (415 → 374), the soda cup and the tower tub 7 frames later, and the victory boundary comes 82 frames later (485 → 567); in route W the left plush box is credited 37 frames earlier and the tower's plush box 53 frames earlier, so shot 4 and everything after it come 50 frames earlier; in route X the tower items come 8 frames earlier, the left plush box 40 frames earlier, and later events 2–3 frames later. Both strict stability windows passed (1.9 mm, 0.07°). All eight counted items are visible in the Mobile frame; the jam shows in front of the tower's lower weights. The closest campaign layouts are 173 (0.340), 168 (0.355) and 64 (0.382); the distance comes from the sandbag posts and the tower, not ice. All 174 solutions replayed to 3★ in 801 shots before the hash `6ef0de8c2a0b0453` was set by hand.

These findings are reusable:

- A turntable does not mix well with a post field: after a 90° turn two posts come into one line. Of eleven turntable variants of solver-clean layouts (25107–25362, 29204–29509, 31043) seven won in 3 shots. 25288, 29372 and 29389 held 4 shots at beam 3, but their base layouts had a front-centre post hiding the row (24288) or 7–8-layer towers (25389 swayed 14 mm), and the stabilised tower with a turntable (31043) fell to 3 shots, so the turntable was dropped.
- Posts in front of the centre (|x| ≤ 0.6, z ≥ 0.6) hide row items from the cannon (24222, 24288).
- A front post and a tower on the same side couple easily. With the jam on a 5-layer post (y ≈ 2.35) in front of a 6- or 7-layer tower (31021, 31031) one shot at the tower cleared both; with a 3-layer jam post in front of a 7-layer tower (31051) a low shot at the jam also brought down the tower items. The solver won in 3 on all three. A 3-layer jam post with a 6-layer tower (31041, 31151) and a 4-layer jam post with a 7-layer tower (31061, 7.7 mm in the strict window) held 4 shots.
- Mixed iron/sandbag towers of 6 layers moved 1.8–1.9 mm in the strict window; 7 iron weights 9.6 mm and 8 mixed layers 14 mm (31001, 25389).
- A sandbag in front of the row is a weaker trigger than an iron weight (25139: 10 of 20 burst aims took the row).

[Measurements, receipts and reproduction](../verification/boardwalk_level_174.md)

## Boardwalk Alleys 173

Back Row Blast (173) is lab fixture 22502. Its product list and platform are identical; only `id`, `title` and `design` changed. It is a regular level; the five-group milestone stays postponed (174–179). After 168–170 (turntable, normal balls), 171 (heavy balls) and 172 (bounce balls), 173 has no turntable and grants burst balls again, for the first time since 167: balls 1 and 4 are burst balls (`ball_sequence` {1: burst, 4: burst}). On 167 the burst target was a shelf high above the table; here it is a row on the table near the back edge, and the other two groups stand high on iron posts, out of the burst's reach.

- **Back row R**: counted `cotton_candy_tub` p01 (−0.45, −0.50), `popcorn_bucket` p02 (0, −0.88) and `tin_can_teal` p03 (0.45, −0.50), with an uncounted `iron_weight` p04 turned 90° at (0, −0.35) in front of the popcorn.
- **Right post P2** (front right): four uncounted `iron_weight`s at (0.80, 0.30), carrying a counted `plush_box` p13 (y 2.47) and `cotton_candy_tub` p15 (y 2.96).
- **Left post P1** (front left): five uncounted `iron_weight`s at (−0.80, 0.20), carrying a counted `orange_jar` p16 (y 2.85).

The goal is `count(6)` with 5 balls. The star limits are 3★ ≤ 3 and 2★ ≤ 4. There is no protected item and no shot that loses the level at once.

The decision is where to spend the first burst ball. A burst ball at the row blows all three items outward over the back edge: at the weight in front of the popcorn 25/25 aims, at the popcorn 25/25, at the left cotton candy tub 20/25 (5 only the tub), at the tin 15/25 (5 only the tin, 5 low aims hit the table). A normal ball never took the whole row: 0 of 162 dense aims across the row plane (x −0.65 to 0.65, y 0.90–1.30; 82 one item, 6 two, 74 nothing) and 0 of 45 aims at the three items. After the row, one normal ball at the jar takes it (20/25; 5 nothing) and one normal ball at the plush box takes both right-post items (24/25, 1 only the box). A burst ball at the posts takes the post items (27 aims: 15 P2 whole, 9 P1, 3 one P2 item) and never the row. The only 3★ route is the burst ball into the row, then the two posts in either order. Any other first shot leaves the row for burst ball 4 (or three normal balls), so 2★ at best.

Of 1920 random continuations after twelve forced burst wrong openings (the jar, the plush box, the right post's cotton candy tub, the middle and the foot of each post, the table at the front, between the posts and just in front of the weight, over the row and a miss), counted-only and all-item aims, none reached 3★; 2★ came up in 4–35 of 80 counted-only continuations after every opening. Hand continuations (jar, plush box, burst ball 4 at the weight) reached 2★ in 4 shots after all twelve openings; a burst at the left post's foot takes the left row tub (0.78 m away) and leaves the other two for burst ball 4. Of 200 unforced counted-only random routes, 42 reached 3★, every one opening with the burst ball on a row item that took the whole row; with aims at all items it was 0 of 200. The stock solver won 3★ in three shots in Lite with beams 1, 2, 3 and 6 and in real-scene mode (beam 6), each time opening with the burst ball at the left cotton candy tub (−0.45, 1.22 or 1.06, −0.50); with a 2-shot limit it found no win (fixture 22505, best 5/6, beams 6 and 16). Routes A (burst at the weight, jar, plush box; 3★), W (burst at the plush box, jar, normal ball at the left tub, burst ball 4 at the weight; 2★ in 4) and X (burst at the table in front of the weight, jar, plush box, burst ball 4 at the weight; 2★ in 4) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical. Items that fall into the sea move frames in Full: in route W the right post's cotton candy tub of shot 1 is credited 45 frames earlier (252 → 207) and the game is ready for shot 2 36 frames earlier, so every later contact and credit moves by 36 frames; the plush box is credited 2–8 frames earlier (A 275 → 273, W 203 → 195, X 325 → 322); the victory frame comes later in Full (A 283 → 299, X 419 → 429); everything else is frame-identical. Both strict stability windows passed (3.16 mm, 0.11°). All six counted items are visible in the Mobile frame; the popcorn shows above the weight. The closest campaign layouts are 171 (0.354), 172 (0.354) and 169 (0.371); within the world 167 is at 0.427. The distance comes from the two iron posts and the iron weight on the table, not ice. All 173 solutions replayed to 3★ in 797 shots before the hash `f6fe996867ded580` was set by hand.

These findings are reusable:

- A burst ball pushes items away from its contact point, so items between the burst and the table centre stay on the table. A cluster in the middle of the table (22011–22014: three light items around a plus of iron weights) lost all three to one burst only from one item (8/9 aims) and kept them all from the hub (0/9). A row near the back edge with the burst in front of it goes whole from any of its items or from the weight in front (22367, 22502).
- A spread cluster of light items with nothing between them chains under a normal ball (22001: 39 of 90 dense aims took all three). In a row at the back edge with 0.45 m gaps, normal balls take one item and push it backwards over the edge (0 of 162).
- Groups on posts 1.3 m or more above the table are out of reach of a table-level burst and vice versa; groups on the table have to be at least 1.15 m apart or heavy.
- On this low camera, a row item behind the line from the cannon to a front post or jar is hidden and its aims hit the front item first (22034, 22041: left tin behind the jar, right tin behind the post). With the posts at x ±0.8, z 0.2–0.3, row items at x ±0.45 stay clear.
- A five-weight post with a 0.9 kg orange jar moved 3.0 mm in the strict window; the same post with six weights moved 6.9–8.1 mm (22367, 22503).

[Measurements, receipts and reproduction](../verification/boardwalk_level_173.md)

## Boardwalk Alleys 172

Off the Post (172) is lab fixture 21627. Its product list and platform are identical; only `id`, `title` and `design` changed. It is a regular level; the five-group milestone stays postponed (173–179). After 168–170 (turntable, normal balls) and 171 (heavy balls), 172 has no turntable and grants bounce balls: balls 1 and 4 are bounce balls (`ball_sequence` {1: bounce, 4: bounce}), as on 166, but the bank is the foot of a post and the other two groups stand on iron posts.

- **Row R** (right, across the table, the 166 row mirrored): counted `tin_can_red` p02 (0.28, −0.08), `jam_blue` p03 (0.62, −0.18) and `tin_can_teal` p04 (0.94, −0.08).
- **Bank post B** (back left): an uncounted `iron_weight` turned 45° at (−0.25, −0.55) under four uncounted `iron_weight`s at yaw 0, carrying a counted `cotton_candy_tub` p14 (y 2.86).
- **Front post P** (front left): six uncounted `iron_weight`s at (−0.75, 0.20), carrying a counted `soda_cup` p16 (y 3.24) and `cotton_candy_tub` p17 (y 3.78).

The goal is `count(6)` with 5 balls. The star limits are 3★ ≤ 3 and 2★ ≤ 4. There is no protected item and no shot that loses the level at once.

The decision is where to spend the first bounce ball. A bounce ball at the right face of the bottom weight (x −0.19 to −0.11, y 0.95–1.09, plane z −0.45) leaves it to the right along the row and takes all three (25/25 aims). A normal ball at the same face takes nothing or one tin (30 of 33 nothing, 3 one tin). A normal ball at the row never took all three: 0 of 132 dense aims (x 0.05–1.10, y 0.90–1.22). A bounce ball straight at the row items takes the whole row in 4 of 45 aims (the left side of the inner tin; the solver uses this opening), otherwise one or two items. One normal ball at the cup takes both P items (22 of 25 aims at x −0.81 to −0.69, y 3.20–3.44, the rest only the cup), and one ball takes the bank-post tub (25/25). The only 3★ route is the bounce ball into the row, then P and the tub in either order. Any other first shot leaves the row for bounce ball 4, so 2★ at best.

Of 1920 random continuations after twelve forced bounce wrong openings (P cup, P top, P middle, the tub, the bank post middle, its left face, the table, a miss, each row item and over the row), counted-only and all-item aims, none reached 3★. Random continuations aim only at counted items, so they rarely return bounce ball 4 to the bank; 2★ came up in 1–15 of 80 after five openings. Hand continuations (P, the tub, bounce ball 4 into the bank) reached 2★ in 4 shots after all twelve openings; after the P-middle opening the P aim has to be at y 3.4 or higher, and after the inner-tin opening (it takes only that tin) bounce ball 4 into the bank takes the other two. Of 200 unforced counted-only random routes, 4 reached 3★, all opening with the bounce ball at the inner tin, which took the whole row; with aims at all items it was 0 of 200. The stock solver won 3★ in three shots in Lite with beams 1, 2, 3 and 6 and in real-scene mode (beam 6), each time opening with the bounce ball at the inner tin (0.20, 0.96, −0.08) and taking the row; with a 2-shot limit it found no win (fixture 21628, best 5/6, beams 6 and 16). Routes A (bounce into the bank, P, tub; 3★), W (bounce at P, tub, normal ball at the jam, bounce ball 4 into the bank; 2★ in 4) and X (bounce at the inner tin, P, tub, bounce ball 4 into the bank; 2★ in 4) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical. Items that fall into the sea move credit frames in Full: the P cotton candy tub of route W 7 frames earlier (188 → 181), the bank tub 3–4 frames earlier (A 361 → 357, W 310 → 307, X 345 → 342), other credits and contacts at most 1 frame. Both strict stability windows passed (2.9 mm, 0.10°). All six counted items are visible in the Mobile frame. The closest campaign layouts are 102 (0.350), 171 (0.360) and 119 (0.365); within the world 169 is at 0.380 and 166 at 0.449. The distance comes from the two iron posts, not ice. All 172 solutions replayed to 3★ in 794 shots before the hash `b9d387c67d7c238e` was set by hand.

These findings are reusable:

- A stack of `iron_weight`s all turned 45° is not stable: posts of four to seven such weights swayed 15–42 mm at the top in the strict window (21606, 21611–21617). Only the bottom weight needs the 45° turn for the bank; with the rest at yaw 0 the post moved 2.9 mm (21621–21627).
- A single back post with a lane stays close to 170 and 171 (0.24–0.31, sweeps 20001–20799). A second tall post at the front left lifted the distance to 0.35–0.37 (sweep 21200–21599).
- With the bank at z −0.45 or −0.65 a low normal ball that passes the inner tin slid along the bank face into the row and took it (1 of 132 dense aims on 21603 and 21605). At z −0.55 none did.
- The greedy solver finds the bounce opening at beam 1 because it takes three items and every other group has one or two. It prefers the inner tin's left side over the bank; both spend the bounce ball on the row.

[Measurements, receipts and reproduction](../verification/boardwalk_level_172.md)

## Boardwalk Alleys 171

Test of Strength (171) is lab fixture 18981. Its product list and platform are identical; only `id`, `title` and `design` changed. After three turntable levels with normal balls (168–170), 171 has no turntable and grants heavy balls again: balls 1 and 4 are heavy (`ball_sequence` {1: heavy, 4: heavy}), as on 165. It is a regular level; the five-group milestone stays postponed (172–179).

- **Cart C** (left, the 165 core): a counted `iron_weight` p01 (−0.55, −0.30) in front of a counted `soda_cup` p02 (−0.55, −0.63).
- **Lane L** (right edge): counted `popcorn_bucket` p03 (0.78, 0.40) and `orange_bottle` p04 (0.78, 0.00), in line with the cannon.
- **Pillar T** (back centre): six uncounted `iron_weight`s turned 90° at (0, −0.82), carrying a counted `plush_box` p11 (y 3.19) and `cotton_candy_tub` p12 (y 3.68).

The goal is `count(6)` with 5 balls. The star limits are 3★ ≤ 3 and 2★ ≤ 4. There is no protected item and no shot that loses the level at once.

Only a heavy ball moves the weight. A heavy ball at the weight takes the weight and the cup (28/35 aims; the other 7 are the lowest row, which hits the table), and a heavy ball at the cup also takes both (9/9). Normal balls never credited the weight: 0 of 169 dense aims at the cart after a heavy lane opening, 0 of 91 after a heavy pillar opening. A heavy ball at the lane takes the lane (30/30) and never the weight, and a heavy ball at the pillar items takes the pillar (25 of 30, the rest one item) and never the weight; in a dense heavy grid at the pillar, 0 of 91 aims credited the weight. Normal balls: lane 9/9, pillar 9/12 (3 high aims take only the tub). The only 3★ route is the heavy ball into the cart, then the pillar and the lane in either order. Any other first shot leaves the weight for heavy ball 4, so 2★ at best.

Of 1600 random continuations after ten forced heavy wrong openings (lane front, back and gap, pillar bottom, top and middle, the table, a miss, over the cart and beside it), counted-only and all-item aims, none reached 3★; 2★ stayed reachable after each (8–55 of 80 counted-only). Of 200 unforced counted-only random routes, 35 reached 3★, all opening on the cart (17 at the weight, 18 at the cup); with aims at all items it was 2 of 200, both from the cart. The stock solver won 3★ in three shots in Lite with beams 1, 2, 3 and 6 and in real-scene mode (beam 6), each time opening with the heavy ball into the cart; with a 2-shot limit it found no win (best 4/6, beams 6 and 16). Routes A (cart, pillar, lane; 3★), W (heavy lane, pillar, normal ball at the cup, heavy weight; 2★ in 4) and X (heavy pillar, lane, normal ball at the weight that takes only the cup, heavy weight; 2★ in 4) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical. In Full the plush box falls into the sea and is credited 4 frames earlier; in route X the game is ready for shot 2 37 frames later in Full (the pillar items settle in the water), so every later event moves by 37 frames. Both strict stability windows passed (2.20 mm, 0.05°). All six counted items are visible in the Mobile frame; the cup shows above the weight and the bottle top shows behind the popcorn bucket. The closest campaign layouts are 129 (0.340), 134 (0.349) and 82 (0.353); within the world the closest is 170 (0.355), and 165 is at 0.401. All 171 solutions replayed to 3★ in 791 shots before the hash `edbf6ea8ebdb110b` was set by hand.

These findings are reusable:

- A greedy beam solver does not find a route whose right opening removes fewer items than the alternatives and stays behind for two depths. The first draft ("clear the gate before the heavy ball": an orange jar in front of the counted weight, heavy balls 2 and 5) was clean in every aim battery but failed the Lite solver at beams 3–96 (best 7/8, fixture 19867), because a heavy ball at any other group hauls as much as at the weight.
- The solver breaks ties by the radial distance of the items left. Moving the lane to x 0.78 and the pillar to z −0.82 made the cart opening win the tie (18934 failed at beams 3 and 6, 18941 passed at beam 1).
- Items standing on a counted weight often stay on the table when a heavy ball pushes the weight away (popcorn, cups, a plush box, even grippy marshmallow blocks: the weight left without all its top items in 11–24 of 35 heavy aims, fixtures 18911–18936), so the weight's partner stands behind it, as on 165. Two items behind the weight stop it on the table (18901–18903).
- With a jam jar in front of the weight, heavy shots at the jar's top edge or past its side ram the weight off (2–9 of 221 dense aims). An orange jar and a weight turned 90° stopped that, but hide the weight from the cannon.
- A pillar of six or seven iron weights raises the layout distance from 0.22–0.27 to 0.32–0.34. A sandbag at the bottom of a seven-high pillar sways 10 mm and fails the strict window; all-iron pillars sway about 2 mm.

[Measurements, receipts and reproduction](../verification/boardwalk_level_171.md)

## Boardwalk Alleys 170

Turn and Wait (170) is lab fixture 17101. Its product list and platform are identical; only `id`, `title` and `design` changed. It is a regular level, not the milestone: the five-group milestone attempt (next section) failed, so the milestone moves to a later slot. Normal balls only, 90° turntable (`turn_step_degrees` 90). Three counted groups are kept apart by four uncounted walls of two stacked `iron_weight`s turned 90° at x ±0.33, z 0.33 and −0.17.

- **Lane L** (left): `soda_cup` p04 (−0.72, 0.50), `marshmallow_block` p05 (−0.72, 0.12) and `cotton_candy_tub` p06 (−0.72, −0.27), in line with the cannon.
- **Gate G** (right, as on 169): `jam_blue` p01 (0.72, 0.55) in front of two `juice_carton`s p02 (0.68, 0.12) and p03 (0.68, −0.28).
- **Back row R**: two uncounted posts at (−0.43, −0.70) and (−0.03, −0.70), each iron weight, sandbag, iron weight, sandbag, sandbag (all turned 90°), carrying a counted `cotton_candy_tub` p25 and `soda_cup` p26 (top at y ≈ 2.6).

The goal is `count(8)` with 6 balls. The star limits are 3★ ≤ 4 and 2★ ≤ 5. There is no protected item and no shot that loses the level at once.

Shots fall at 0°, 90°, 180°, 270° and 360°. L is in line only at 0° and 360°: at 180° the posts stand in front of it ("now or never", as on 168). G falls whole only at 180°, with the jar at the back behind the cartons ("wait for the turn", as on 169). R is a lane at 90° and 270°. The only 3★ route is L at 0°, R at 90°, G at 180° (3 shots). Any other opening leaves L for the fifth shot at 360°, so at most 2★. At 0° a ball at the jar takes only the jar (16/20 aims, 4 nothing), so a jar opening costs a shot. A ball over the jar sometimes takes both cartons (9/20); that does not shorten the route because L still waits. In dense grids L never fell whole at 90°, 180° or 270° (0 of 175, 195 and 175 aims). Intended shots: L at 0° 9/9, R at 90° 9/9, G at 180° 15/15, R at 270° 9/9; dense jar grid at 0°: no whole-gate ram in 143 aims.

Of 1920 random continuations after twelve forced wrong openings (the jar centre, high, low-left, right and over it, both wall tops, the table, the posts, each back item and a miss), counted-only and all-item aims, none reached 3★; 2★ stayed reachable after each (1–17 of 80 counted-only). Of 200 unforced counted-only random routes, 21 reached 3★, all opening on L; with aims at all items it was 0 of 200. The stock solver won 3★ in three shots in Lite with beams 1, 2, 3 and 6 and in real-scene mode, each time opening on L; with a 2-shot limit it found no win (best 5/8). Routes A (L, R, G; 3★), W (jar, R, cartons, L row at 270° into the wall, L at 360°; 2★ in 5) and X (over the jar, R, L at 180° into a post, jar at 270°, L at 360°; 2★ in 5) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical. Items falling into the sea move credit frames: in route A, Full credits the marshmallow block 3 frames later and the cotton candy tub 1 frame earlier than Lite; in route W, credits of shots 2, 3 and 5 come 1 frame later; in route X, one carton of shot 1 comes 1 frame earlier. Both strict stability windows passed (1.01 mm, 0.05°). All eight counted items are visible in the Mobile frame; the low marshmallow block lets the back cotton candy tub show over it. The closest campaign layouts are 169 (0.320), 167 (0.323) and 64 (0.329); the distance comes from the tall weight-and-sandbag posts, not ice. All 170 solutions replayed to 3★ in 788 shots before the hash `8ecc5d7cb7274461` was set by hand.

Rejected on the way: a centred back row (an over-jar escape), posts at the centre (they blocked the gate at 180°), a lane aligned with the ray (chains at 90°), bottles, juice cartons or popcorn as the back lane item (L at 180° leaked), a juice carton as the lane's middle item (fixture 16701, briefly wired in as 170: the back cotton candy tub was hidden behind it in the Mobile frame) and a gummy middle item (L at 180° leaked 2/195).

[Measurements, receipts and reproduction](../verification/boardwalk_level_170.md#poziom-170--turn-and-wait-fiks-17101)

## Boardwalk Alleys 170 milestone attempt (no level)

No milestone level 170 was added. The milestone brief asked for a 3★ route of 5–6 stock-solver shots with 7–8 balls, combining ideas from 161–169. Lab fixtures 14001–14652 tried five route units on a 90° turntable: a light lane, a jam-jar gate in front of two juice cartons (two shots at 0°, one shot at 180° with the jar at the back), a front row and a back row that come in line after a turn, and a fifth unit in the middle (a tower, a low jar, a lane on a counter, or a "grandstand" of three lanes and two raised rows). Every unit worked alone: at 180° the cartons take the jar at the back in 15/15 aims, while tins do it in only 10/15. The rows on iron/sandbag posts scored 9/9 at 90° and 270°. No full layout held up. Light Boardwalk items (popcorn 0.2 kg, cotton candy 0.15 kg, cartons 0.3 kg) fly across the 1.08 m table, so the stock solver in Lite always found a shot that cleared two units: 3★ in 2–4 shots on 14221, 14531–14563, 14611–14616, 14632–14644 and 14651–14652. Only grandstand 14631 needed exactly 5 solver shots, and its aim batteries failed (middle lane rarely whole, posts blocking the gate at 180° in 8/9, L and the middle lane falling together at 90°).

Reusable findings:
- With 90° steps and five shots there are three z slots (0°, 180°, 360°) and two x slots (90°, 270°). If each unit fits only one slot type, the only way to shorten the route is a double that takes two z units. A unit reachable in any slot (a centre tower) breaks this, and so does a two-item pair that can also be cleared across a gap.
- A jar used as its own route unit is fragile: any shot that also knocks the jar off counts as a double.
- A centre tower of iron weights and ice takes both top items in only 2–14 of 24 aims. Its top falls onto the back row, and in 1–5 of 24 aims it takes the whole tower and the whole row.
- With the side lanes at |x| ≈ 0.78, lines of fire to their back items pass close to the table centre, so a front-centre group must stay within |x| ≤ 0.2.
- Ice cubes and raised lanes raised the layout distance to 0.33–0.37 from 1–169, while flat spread layouts stayed at 0.13–0.28 (nearest 148, 129, 127, 106). Ice posts and ice towers, however, fall onto neighbouring groups.
- Light-item five-group layouts on this table should be treated as infeasible for a 5–6 shot route. A milestone needs fewer, heavier or walled units (see the 169 wall) or a level with more balls and a turn-limited unit.

[Measurements, receipts and reproduction](../verification/boardwalk_level_170.md)

## Boardwalk Alleys 169

Turn the Gate (169) is lab fixture 13234. Its product list and platform are identical; only `id`, `title` and `design` changed. Like 168 it has normal balls only and a 90° turntable (`turn_step_degrees` 90), but the decision is "wait for the turn" instead of "now or never". At the front right, a counted `jam_blue` p01 (0.72, 0.55) stands in front of a counted `tin_can_red` p02 (0.68, 0.15) and `tin_can_teal` p03 (0.68, −0.25), in line with the cannon. The same jar is the right end of a row across the front (z 0.55) with a counted `popcorn_bucket` p04 (x −0.25) and `cotton_candy_tub` p05 (x 0.20). An uncounted wall of an `iron_weight` and two `sandbag`s, all turned 90°, stands between the row and the tins at (0.34, 0.08). At the back left, an uncounted tower of three `iron_weight`s and two `ice_cube`s at (−0.75, −0.35) carries a counted `gummy_tub` p14 and a counted `orange_jar` p15 (top at y 3.52). The goal is `count(7)` with 5 balls. The star limits are 3★ ≤ 3 and 2★ ≤ 4. There is no protected item and no shot that loses the level at once.

The jar is a gate now and a tail after the turn. At 0° it stops the ball: 15 of 20 aims at it take only the jar and 5 take nothing; in a dense grid of 195 aims none took the jar with both tins, and 25 aims over the jar took nothing. At 90° the row stands in line at x 0.55 with the jar at the back, and one ball takes all three (15/15). At 180° the tins stand in line at x −0.68 without the jar, and one ball takes both (15/15). One ball at the tower takes both top items in 12 of 18 aims (6 high aims take only the orange jar). In a lateral grid of 192 aims across the front row at 0°, nothing reached a 3★ position: no shot took the row items together with the jar or the tower, and no shot took both tins. The only 3★ route is the tower at 0°, the row at 90° and the tins at 180°. Opening with the jar (the gate habit from 163) or with a row item leaves the tower for shot 4, so 2★ at best (routes W and X below).

Of 1760 random continuations after eleven forced wrong openings (the jar centre, high, low-left and over it, the popcorn bucket and its top, the cotton candy tub, the gap between the tub and the jar, the wall top, the table and a miss), counted-only and all-item aims, none reached 3★. 2★ stayed reachable after each (5–22 of 80 counted-only). Of 200 unforced counted-only random routes, 11 reached 3★, all opening on the tower; with aims at all items it was 0 of 200. The stock solver won 3★ in three shots in Lite, real-scene and beam-6 mode, each time opening on the tower. Routes A (tower, row, tins; 3★), W (jar, row, tins, tower at 270°; 2★ in 4) and X (popcorn bucket, row, tins, tower at 270°; 2★ in 4) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical. In route A, Full credited the jar of shot 2 eight frames before Lite (it falls into the sea), and the other contacts and credits came at most one frame apart; in routes W and X one credit of shot 4 moved by one frame. Both strict stability windows passed (2.12 mm, 0.08°). All seven counted items are visible in the Mobile frame; the tins show above the jar. The closest campaign layouts are 163 (0.334), 166 (0.339) and 107 (0.344). All 169 solutions replayed to 3★ in 785 shots before the hash `bb178df1d320e289` was set by hand.

These findings are reusable:

- On a 90° turntable, a heavy jar in front of a light lane gates it now, and the same jar at the end of a row across the front is the back of that row after one turn, where the light items push it off. The lane comes back into line after two turns without its gate.
- Items behind a 0.5 m orange jar are hidden from the cannon. Behind a 0.34 m jam jar, 0.32 m tins show above it.
- A ball through the gap between a row item and the gate reaches a lane item that is wider than the gate (marshmallow behind an orange jar: 15–16 of 192 lateral aims, 12801/12803). Narrow tins behind the gate are hidden from straight lines, but row items pushed sideways still fly into them (12813: 24 of 192). An uncounted wall between the row and the lane stops both and becomes the lane's alley wall after two turns.
- Tins set behind the right half of the jar were rammed together with the jar by a low left aim (13231: 3 of 195). Tins set 0.04 m left of the jar's centre were never rammed (13234: 0 of 195).
- A single counted item on top of the tower scores one credit, the same as the jar, and the stock solver's beam dropped it (12924: FAIL in all three modes, best 5/6). Two counted items on the tower make the right opening score two, and the solver finds it.
- A tower with ice on top drops its items when a row item is knocked into it: with two iron weights under three ice cubes a row shot also took the tower top (12833: 1 of 192; 12841: 3 of 192). Three iron weights under two ice cubes stopped that (12842: 0 of 192). Low balls that bounce off the table still drop tower items (13234: 4 of 192 lateral aims, 2 of them both items, nothing else credited), which is a tower opening; the beam-6 solver opened that way on 13211.

[Measurements, receipts and reproduction](../verification/boardwalk_level_169.md)

## Boardwalk Alleys 168

Before the Turn (168) is lab fixture 9855. Its product list and platform are identical; only `id`, `title` and `design` changed. Levels 165–167 granted special balls, so 168 has normal balls only and takes its decision from the layout and a 90° turntable (`turn_step_degrees` 90, the first turntable in Boardwalk Alleys). On the left, a lane of three counted items stands in line with the cannon at x −0.70: `popcorn_bucket` p04 (z 0.45), `juice_carton` p05 (z 0.05) and `orange_bottle` p06 (z −0.35). At the back, two uncounted posts stand across the cannon line at z −0.30, x 0.10 and 0.76; each is, from the bottom, `sandbag`, `iron_weight`, `sandbag`, `sandbag`, `iron_weight`, all turned 90°. They carry a counted `cotton_candy_tub` p19 (centre y 2.44) and a counted `orange_bottle` p20 (y 2.49). At the front right, a counted `orange_jar` p07 (0.40, 0.62) stands in front of an uncounted stack of four sandbags at (0.40, 0.15). The goal is `count(6)` with 5 balls. The star limits are 3★ ≤ 3 and 2★ ≤ 4. There is no protected item and no shot that loses the level at once.

The table turns 90° after every shot, so the shots are taken at 0°, 90°, 180° and 270°. The lane is in line at 0° and again at 180° (one ball takes it: 16/16 aims at 0°, 9/9 at 180°). The posts stand across the line at 0° and in line at 90°, where one ball takes both items (15 of 20 aims; the other 5 low aims hit the iron top and credit nothing, on 9844). Across the line they never go to one ball (0 of 136 aims at 0° and 180°, on 9844). The jar can be hit at 0° (10 of 12 aims take only the jar, 2 also a lane item) and again at 270°, but at 180° it stands behind the sandbag stack and the posts: 0 of 127 aims credited it. The only 3★ route is the jar at 0°, the posts at 90° and the lane at 180°. Opening with the lane, the natural choice, leaves the jar for shot 4, so 2★ at best (routes W and X below).

Of 1760 random continuations on 9855 after eleven forced wrong openings (lane centre, high, low and back-high, the tub, the post bottle, the right post's middle, the sandbag stack low, over the jar, the table, a miss), counted-only and all-item aims, none reached 3★. 2★ stayed reachable after each (8–50 of 80 counted-only). An aim at the stack's top over the jar hits the jar first; it is a jar opening and reached 3★ in 2 of 80. Of 200 unforced counted-only random routes, 2 reached 3★, both opening on the jar; with aims at all items it was 0 of 200. The stock solver won 3★ in three shots in Lite, real-scene and beam-6 mode, each time jar, posts, lane. Routes A (jar, posts, lane; 3★), W (lane, posts, miss, jar at 270°; 2★ in 4) and X (lane, posts, an aim at the hidden jar at 180° that hits the stack, jar at 270°; 2★ in 4) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD were frame-identical. Full credited the tub of shot 2 three frames before Lite (it falls into the sea), and every later contact and credit came one frame earlier. Both strict stability windows passed (2.88 mm, 0.13°). All six counted items are visible in the Mobile frame; of the lane bottle, only the cap shows behind the juice carton. The closest campaign layouts are 166 (0.334), 66 (0.348) and 163 (0.353). All 168 solutions replayed to 3★ in 782 shots before the hash `102344304afb6435` was set by hand.

These findings are reusable:

- On a 90° turntable, in-line lanes come back into line every two turns, and a row across the line comes into line after one turn. Something visible now and hidden behind a tall uncounted stack after two turns makes a "now or never" target without any special ball.
- A heavy item at the back of a lane is pushed off by the light items at 0°, but after a 180° turn it stands in front and, hit at its centre height, rams the whole lane (9921: 1 of 12 aims; 9931–9935: 1–7 of 35, chaotic). That ordering idea was dropped.
- A row on a long wooden crate (bridge) is not a unit: a low aim at an item's foot hits the crate's lip, the crate slides and both items fall, across the line as well (9972: 5 of 200 random routes reached 3★ this way). Iron-topped posts did not move (0 of 136 lateral aims took both).
- Three items on a 1.04 m crate stand almost touching and fall as a chain under gap aims (9954: 7 of 34 at 0°; 9973: 3 of 34). Two items 0.66 m apart never did.
- A three-sandbag stack (top 1.46) in front of the hidden jar let a ball bank off the post's iron top into the jar at 180° (2 of 98 aims). Four sandbags (top 1.68) stopped it (0 of 98).
- A ball that clips the left side of the front jar deflects left across the table; with the jar 1.0 m from the lane it took the whole lane as well, and the solver won in two shots (9844). Moving the jar and the stack 0.1 m further right (9855) stopped it (0 of 36 jar aims took the whole lane).

[Measurements, receipts and reproduction](../verification/boardwalk_level_168.md)

## Boardwalk Alleys 167

Top Shelf (167) is lab fixture 9823. Its product list and `ball_sequence` are identical; only `id`, `title` and `design` changed. After the heavy ball (165) and the bounce ball (166), the granted balls are burst balls (`ball_sequence` {1: burst, 4: burst}). At the back, three uncounted posts stand in a row across the table at z −0.42 and x −0.66, −0.22 and 0.22: each is two `iron_weight` with `sandbag` turned 90° on top, three sandbags on the outer posts and four on the middle one. The posts carry the shelf, high above the table: a counted `soda_blue` p20 and p22 on the outer posts (centre y 2.41) and a counted `jam_blue` p23 on the taller middle post (centre y 2.57). On the right, a lane of three counted items stands in line with the cannon at x 0.72: `cotton_candy_tub` p04 (z 0.40), `soda_cup` p05 (z 0.05) and `orange_bottle` p06 (z −0.30). At the front left, a counted `jam_blue` p07 (−0.75, 0.40) stands on the table. The goal is `count(7)` with 5 balls. The star limits are 3★ ≤ 3 and 2★ ≤ 4. There is no protected item and no shot that loses the level at once.

The choice is where to spend the first burst ball. A burst ball at the shelf takes all three shelf items (48/48 aims on 9823, y 2.35–2.5). A normal ball at the shelf takes one or two and never all three (0 of 120 aims). The lane goes whole to one ball (normal 6/6, burst 6/6), and the table jam goes to one ball (5/6 each; the miss is a low aim that hits the table first). Bursts at the posts take lane items when they are low and on the lane side, and shelf items only from the post tops (y 2.0); none took the shelf and the lane together (24 aims). The 3★ route is the burst ball into the shelf, then the lane and the jam in either order. A burst into the lane or the jam leaves the shelf for at least two normal balls or burst ball 4, so 2★ at best.

Of 1920 random continuations on 9823 after twelve forced wrong openings (lane centre, lane left, lane back high, jam, jam high, miss, each post low, the right post's middle, over the shelf, the table), counted-only and all-item aims, none reached 3★. 2★ stayed reachable after every one (7–65 of 80 counted-only). Of 200 unforced counted-only random routes, 69 reached 3★, every one opening with the burst into the shelf; with aims at all items it was 2 of 200, both bursts at a post's top sandbag just under the shelf. The stock solver won 3★ in three shots in Lite, real-scene and beam-6 mode, each time opening with the burst into the shelf. Routes A (shelf, lane, jam) and B (shelf, jam, lane) were frame-identical in Lite, Full without HUD and Full with HUD. On route W (burst into the lane, jam, a normal ball at the left soda, burst ball 4 into the shelf; 2★ in 4) the contacts, credits per shot and stars were the same, Full and Full with HUD were frame-identical, and Full credited the soda of shot 3 at frame 227 instead of 231, with the later contact and credits 2 frames earlier (the lane items fall into the sea after the burst). Both strict stability windows passed (1.33 mm, 0.04°). All counted items except the lane's soda cup, which stands behind the cotton candy tub, are visible in the Mobile frame; the bottle's top shows behind the tub, as on 161. The closest campaign layouts are 166 (0.354), 153 (0.361) and 126 (0.368). All 167 solutions replayed to 3★ in 779 shots before the hash `f49c04f2bbd8c7da` was set by hand.

These findings are reusable:

- A burst ball's radius (1.15 m) is larger than the table's (1.08 m). With light groups on the table, a single burst between them clears several: on 9714 a burst at the back centre or at the end of an iron parapet took all six counted items (8 of 24 aims), and a jar placed as a third group became a sweet spot that took everything (9721, 9722). Bursts need vertical separation: items 1.3–1.6 m above the table are out of reach of a burst at table height, and a burst on them does not reach the table.
- A burst does not clear a lane of jars: at the front of three jam, orange or gumball jars it took only the front jar, like a normal ball (9701–9703). A lane of peanut tins went whole to a normal ball (9704).
- A shelf of light items on a plank is cracked by shots (`fair_plank` breaks at 4.5) and bursts at its supports took the shelf and the nearby lane together (9731–9734). Posts of iron weights capped with sandbags turned 90° are unbreakable, and normal balls at them credited nothing in 21 of 24 aims (the other three knocked lane items by ricochet).
- A normal ball at the inner side of an outer shelf item deflects sideways along a level row and can take all three (9792: 4 of 96 aims; trace on 9805). Raising the middle item one sandbag higher stopped it (9814, 9823: 0 of 120), staggering the middle post back by 0.3 m also did (9811: 0/96), but a lower middle post weakened the burst (23–26 of 48 whole).
- The greedy solver failed on 9814 (best 6/7) because bursts at the right post next to the lane predicted four credits (lane plus one soda) and filled the beam, while their exact replays gave 2–4. Moving the posts 4 cm left and the lane 4 cm right (9823) left only shelf bursts in the first beam.

[Measurements, receipts and reproduction](../verification/boardwalk_level_167.md)

## Boardwalk Alleys 166

Corner Pocket (166) is lab fixture 9191. Its product list and `ball_sequence` are identical; only `id`, `title` and `design` changed. Balls one and four are bounce balls (`ball_sequence` {1: bounce, 4: bounce}); 165 taught the heavy ball, so this level uses a different granted ball and a bank shot. At the back centre an uncounted `iron_weight` p01 (0.20, −0.55) is turned 45°, so the cannon sees a diamond. Two uncounted `ice_cube` p06 and p08 (also turned 45°) stand on it with a counted `soda_blue` p10 on top (centre y 2.19). On the left, a counted row stands across the table, not along the cannon line: `tin_can_red` p02 (−0.28, −0.08), `jam_blue` p03 (−0.62, −0.18) and `tin_can_teal` p04 (−0.94, −0.08). At the front right, three uncounted `sandbag` p05, p07 and p09 (0.62, 0.45) carry a counted `orange_jar` p11 (centre y 1.71). The goal is `count(5)` with 5 balls. The star limits are 3★ ≤ 3 and 2★ ≤ 4. There is no protected item and no shot that loses the level at once.

The choice is where to spend the first bounce ball. A bounce ball at the left face of the weight (x 0.0–0.10, y 0.95–1.09) leaves it sideways along z −0.1 to −0.2 and takes the whole row (12/12 on 9191). A normal ball at the same points slides back along the face and takes nothing (0/12). A normal ball at the row never took all three (0 of 68 aims); it takes one or two. The soda (normal and bounce 12/12) and the jar (normal 14/15, once also the soda; bounce 15/15) each take one ball. The 3★ route is the bounce ball off the bank, then the soda and the jar in either order. Any other first target leaves the row for bounce ball 4, so 2★ at best.

Of 1760 random continuations on 9191 after eleven forced wrong openings (soda, tower middle, lower cube, jar, jar low, sandbags, the bank's right face, jam, outer tin, inner tin centre, miss), counted-only and all-item aims, none reached 3★. The left-face control gave 80/80 counted-only. 2★ stayed reachable: up to 23/80 random continuations after the jar opening, and hand continuations with bounce ball 4 into the bank confirmed 2★ after the miss, sandbag, tower, jam, outer tin, soda and jar openings. Of 200 unforced counted-only random routes, 12 reached 3★, all bounce into the row; with aims at all items it was 2 of 200, both off the weight. A tower piece used as a ram (bounce at the tower, normal at the jar, 40 random third shots) gave 0/240, and 0/360 after a jar or miss opening. The stock solver won 3★ in three shots in Lite (opening bounce off the bottom sandbag into the row), real-scene and beam 6 (opening at the bank centre). Routes A (bank, soda, jar), B (bank, jar, soda) and W (bounce at the soda, jar, miss, bounce 4 into the bank; 2★ in 4) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD; Full and Full with HUD frames are identical. The Full frames shift against Lite because the row drops into the sea: in shot 1 the jam is credited at frame 79 instead of 73 (removal order p04, p03, p02 instead of p03, p04, p02), later contacts and credits come one frame later, and on W the soda is credited at 101 instead of 102. Both strict stability windows passed (0.31 mm, 0.02°). All five counted items are visible in the Mobile frame. The closest campaign layouts are 163 (0.3195) and 82 (0.3199), above the 0.3 bar but just under the 0.32 aim. All 166 solutions replayed to 3★ in 776 shots before the hash `f7d4214aa5f858bd` was set by hand.

These findings are reusable:

- An `iron_weight` turned 45° is a reliable bank for the bounce ball. Off its left face the bounce ball runs sideways along z −0.1 to −0.2; a normal ball slides back along the face. A row on the bank path is a bounce-only target (9055: 9/9 bounce, 0/15 normal); a row further back (z −0.5) is not (9041: normal took the row 6/15).
- A flat lateral row with 1 cm gaps falls as a chain under normal inner-side aims (2–7/30). Stagger it and put a heavy item in the middle: tin, `jam_blue`, tin stopped every normal chain (0/68). Cups, soda or an apple in the middle leaked (1–5).
- An in-line lane next to the bank feeds bounce ricochets into the row (9114: 30/200 random routes to 3★, 9142: 14/200). Keep other targets high or far to the side.
- A tall ice tower on the bank leaves rams. A fallen ice pillar pushed into the row (9163: 7/360), and the debris of a three-cube tower shoved the inner tin in front of the jam (9182: 3/480). Two cubes (9191) gave 0/600.
- Without a second granted bounce ball, a wasted first bounce left only 1★ in random continuations (9163). Granting ball 4 as well keeps 2★ reachable after a wrong opening.
- A tall front tower hides what stands behind it in the Mobile frame (9091), as on 164 and 165.

[Measurements, receipts and reproduction](../verification/boardwalk_level_166.md)

## Boardwalk Alleys 165

Iron Lane (165) is lab fixture 9517. Its product list and `ball_sequence` are identical; only `id`, `title` and `design` changed. It closes the first quarter of the world and is the first Boardwalk Alleys level with granted balls: balls one and four are heavy (`ball_sequence` {1: heavy, 4: heavy}). On the left, a counted `iron_weight` p01 (−0.55, −0.30) stands in front of a counted `soda_cup` p02 (−0.55, −0.63). The cup is taller than the weight (0.56 m against 0.36 m), so it shows above it. On the right, a lane of three light counted items stands in line with the cannon at x 0.30, rising towards the back: `gummy_tub` p03 (z 0.40), `cotton_candy_tub` p04 (z 0.00) and `orange_bottle` p05 (z −0.40). At the front right, two uncounted `wood_crate_small` p06 and p07 carry a counted `orange_jar` p08 (0.72, 0.40, centre at y 1.77). The goal is `count(6)` with 5 balls. The star limits are 3★ ≤ 3 and 2★ ≤ 4. There is no protected item and no shot that loses the level at once.

The choice is where to spend the first heavy ball. A heavy ball at the face of the weight (x −0.65 to −0.45, y 1.0–1.15, plane z −0.12) drives it into the cup, and both go off the back rim (20/20 on 165). An aim over the weight (y 1.25–1.3) takes only the cup. A normal ball never removed the weight: 0 of 30 aims up to the top edge (y 1.32), and two normal top-edge hits in a row left it standing (9/9). In 25 of the 30 aims the nudged weight knocked the cup off. One ball takes the whole lane and nothing else (normal 24/24, heavy 20/20), and one ball takes the jar alone (normal 15/15, heavy 15/15). A heavy ball into the lane scores three at once, more than the two on the weight, but then the weight waits for heavy ball 4, which pushed the lone weight off in 45/45 aims on 9517 (three table states). Every such opening ends at 2★ or lower.

The 3★ route is the heavy ball into the weight, then the lane and the jar in either order. Of 720 random continuations on 9517 after nine forced wrong heavy openings (lane centre, lane top, low into the lane, the jar, the crates, over the weight, over the weight at the cup, low in front of the weight, a miss), none reached 3★; 2★ stayed reachable after each of them (10–55 of 80). The correct opening at the face or the outer edge of the weight gave 57 and 58 of 80. Of 200 unforced counted-only random routes, 40 reached 3★, every one opening on the weight and cup; with aims at all items it was 21 of 200, with the same opening. The stock solver found no 3-shot route in Lite, real-scene or beam-6 mode (best 5/6), because the greedy beam fills with heavy lane openings; on 9517 beam 10 also failed. With `SOLVE_BEAM=16` it won 3★ in three shots, opening with the heavy ball into the weight. Level 160 had the same trait. Routes A (heavy into the weight, lane, jar), B (weight, jar, lane) and W (heavy into the lane, jar, miss, heavy into the weight; 2★ in 4) gave identical first contacts, contact frames, credit frames and stars in Lite, Full without HUD and Full with HUD, on 9517 and on 165. Unlike 161, 163 and 164, no Full frame shift appeared. Both strict stability windows passed (0.12 mm). All six counted items are visible in the Mobile frame. The closest campaign layouts are 127 (0.325), 158 (0.328) and 164 (0.336); 152, 156 and 160 are 0.406, 0.478 and 0.343 away. All 165 solutions replayed to 3★ in 773 shots before the hash `a8e6ec30edad0c2e` was set by hand.

These findings are reusable:

- A heavy ball does not move two iron weights standing in line (9402: 0/9). The world plan's line of weights does not work.
- A counted iron weight needs to stand far enough back and out to the side for a heavy face hit to push it off the rim. At z −0.10 and −0.15 (x −0.38) it stayed on the table (0/30). At x −0.45 to −0.55 and z −0.30 to −0.35, every face hit removed it (20/20 on each of 9491–9494). Nearer the centre line (x −0.30 and −0.38 at z −0.30) only 10 and 15 of 30 grid aims removed it.
- The camera is low. A low item behind an iron weight or a jar of the same height is fully hidden from the cannon. Lanes stay readable when they rise towards the back.
- A lane of jars rising towards the back gives a normal ball a top-edge escape. An aim at the top of the front jar (y 1.13) took both jars in 3–4 of 30 aims (9441–9444), as on 163.
- A tower next to a lane needs a heavy base. With an ice pillar under it, off-centre aims at the lane's front tub pushed the tub into the pillar and dropped the tower's top item (3–8 of 24 aims, 9505–9515). Two small wooden crates did not move (24/24).
- Keep the cannon's line to a heavy-ball target clear. A front pair or a front-centre tower clipped the heavy ball on its way to the weight (9471: 6/15, 9483: 9/15).

[Measurements, receipts and reproduction](../verification/boardwalk_level_165.md)

## Boardwalk Alleys 164

Mind the Glass (164) is lab fixture 9321. Its product list is identical; only `id`, `title` and `design` changed. It is the first Boardwalk Alleys level with a protected item, and it adds an orange jar and marshmallow blocks to the world. On the left, a protected `cola_glass` p01 lies on its side across the front of a lane at (−0.55, 0.65) (`cola_glass:sx`, top at y 1.09). Behind it, three counted items stand in line with the cannon at x −0.55: `orange_bottle` p02 (z 0.31), `orange_bottle` p03 (z −0.04) and `cotton_candy_tub` p04 (z −0.39). On the right, a counted `orange_jar` p05 (0.55, 0.30) stands in front of two counted `marshmallow_block` p06 (z −0.10) and p07 (z −0.50). The goal is `count(6)` with 5 normal balls, and the glass must stay on the table. The star limits are 3★ ≤ 3 and 2★ ≤ 4.

The lane needs a ball over the glass. Aims at the front bottle (z 0.31) at y ≤ 1.25 hit the glass, which falls off and loses the level (9/9; seven of them also took the whole lane). Aims at y 1.3–1.5 fly over the glass and take all three lane items (12/12). The bottle's centre is at y 1.11 and the solver's high point on it is y 1.30, so the middle of the bottle you can see behind the glass is the trap. The jar takes two shots in a fixed order. Every aim at the jar (49/49, y 0.95–1.4) took it; 43 took only the jar. Four low aims at its inner side bounced the ball across the table into the back tub p04, and two also took the back marshmallow. A ball just over the jar (y 1.45) grazes it and credits nothing. After the jar, one ball takes both marshmallows (28/28 at y 0.95–1.1). No jar aim knocked the glass off or took the whole lane or both marshmallows.

The 3★ route is the lane over the glass, the jar, then the marshmallows, with the lane at any point in the order. A low ball at the lane loses the level at once; a ball over the jar or a miss costs a shot. Of 560 random continuations after seven forced wrong openings (over the jar at y 1.6 and 1.45, miss, too high over the lane, the centre of the front bottle, the tub's high point, the glass), none reached 3★; 2★ remained reachable after the non-losing ones (8–11 of 80). Of 200 unforced counted-only random routes, 24 reached 3★ (163: 28) and 165 ended with no stars, almost all of them lost to the glass. With aims at all items it was 14 of 200. The stock solver won 3★ in three shots in Lite and real-scene (lane over the glass, jar, marshmallows) and in beam-6 mode (jar first). Routes A (lane, jar, marshmallows), B (jar, marshmallows, lane), W (over the jar, then A; 2★ in 4) and D (centre of the front bottle; lost after one shot) gave the same first contacts, credits per shot and results in Lite, Full without HUD and Full with HUD. Full and Full with HUD gave identical frames, and routes A and B were frame-identical in all three modes. On route W, Full's later shots and credits came 7–9 frames after Lite's; on route D one credit was one frame earlier. As on 161 and 163, the Boardwalk water is the likely cause; this was not isolated. Both strict stability windows passed (0.00 mm; the lying glass does not roll). The closest campaign layouts are 162 (0.316), 127 (0.318), 148 and 163 (0.320). 161 is 0.472 away. All 164 solutions replayed to 3★ in 770 shots before the hash `ed87be79ef1c8fac` was set by hand.

These findings are reusable:

- A protected item behind or beside light lane items is lost to almost every shot at the lane. Glass at the end of a lane (9301), behind the front tub of a slanted row (9311/9312, even on the cut that takes the row) and behind the gap of a 161-style pair (9321/9322 drafts) fell in 18/18, 40/40 and 51/54 aims. Put protected items in front of a lane, where only a high ball clears them.
- A low aim at the inner side of a glass jar can bounce the ball along the table diagonally across to the other side. On 9381 and 9382 this took a whole lane from the side, so the stock solver won in two shots. Keep the jar lane further back than the other lane, so the ball reaches only its back item.
- With an upright jam jar in front, the solver's high point on the lane items stayed below the window, and the solver failed (9395, 9301). A glass lying on its side (0.29 m) lowers the window to y 1.3, which the solver's high point on a 0.62 m bottle reaches.
- Stacking two tubs at the front of a protected lane made the solver win, but high balls took the top tub and the back and left the bottom tub behind the glass, where no ball can reach it. Avoid layouts that can be stranded.
- Three separate groups do not fit on the 1.08 m table: single items placed in front, in the middle or at the side flew into the other groups (9351–9373).

[Measurements, receipts and reproduction](../verification/boardwalk_level_164.md)

## Boardwalk Alleys 163

Heavy at the Gate (163) is lab fixture 9497. Its product list is identical; only `id`, `title` and `design` changed. It is the first Boardwalk Alleys level with three solver shots, and it uses new product families: sandbags, a jam jar and tin cans. On the left, an uncounted `wood_crate_long` p02 lies along z at (−0.70, −0.18) as a counter. Two counted `orange_bottle` p09 (−0.70, 0.17) and p11 (−0.70, −0.53) and a counted `cotton_candy_tub` p10 (−0.70, −0.18) stand on it. In front of the counter, two uncounted sandbags form the gate at (−0.70, 0.52): p01 lies flat and p08 stands on its edge on top (`sandbag:sz`), so the gate's top is at y 1.36. On the right, a counted `jam_blue` p03 (0.25, 0.85) stands in front of four counted tin cans p04–p07 at x 0.25 (z 0.45, 0.05, −0.35, −0.75). The goal is `count(8)` with 5 normal balls. The star limits are 3★ ≤ 3 and 2★ ≤ 4.

The counter needs a high ball. Aims in the plane of the sandbags (z 0.52) at y ≤ 1.45 credited nothing (25/25); aims at y ≥ 1.5 took all three counter items (19/20, one took two). Of the solver's five standard aim points on each counter item (centre, left, right, low, high), three cleared the whole counter: the high points of both bottles and the right point of the front bottle. The tub's high point took the two bottles. The other eleven hit the top sandbag; ten credited nothing and the centre of the front bottle credited one item. Aiming at the middle of the bottle you can see above the sacks is therefore the trap. The jam lane needs two shots in a fixed order. A ball at the jar takes only the jar (30/30 aims at y 0.95–1.2). A ball over the jar (y ≥ 1.3) passes over the 0.32 m cans and credits nothing (15/15). After the jar, one ball down the lane takes all four cans (30/30 aims at y 0.95–1.2; one of them also knocked a counter bottle off). On a flat lane with a jar in front of taller items (cups, bottles, macarons), the jar's top edge took the whole lane in 3–6 of 55 aims, so the short cans are what keep the jar as a separate shot.

The 3★ route is the counter over the sacks, the jar, then the cans, with the counter at any point in the order. Every wrong opening costs a shot. Of 640 random continuations after eight forced wrong openings (gate centre, gate top, the centre of each counter item, over the jar at y 1.3 and 1.4, miss), none reached 3★; 2★ remained reachable after each (9–13 of 80). Of 200 unforced counted-only random routes, 28 reached 3★ (161: 11, 162: 19). With aims at all items it was 4 of 200. The stock solver won 3★ in three shots in Lite and real-scene (counter high, jar, cans) and in beam-6 mode (jar, cans, counter). Routes A (counter, jar, cans), B (jar, cans, counter) and W (middle of the front bottle, then the 3★ route; 2★ in 4) gave the same first contacts, credits per shot and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD gave identical frames, and route B was frame-identical in all three modes. On route A, Full credited one can 29 frames later than Lite. On route W, Full credited the second shot's counter items in a different order and frame, and later contacts came 6 frames earlier. As on 161, the Boardwalk water is the likely cause; this was not isolated. Both strict stability windows passed (0.01 mm). The closest campaign layouts are 129 and 160 (0.308), then 148 and 107 (0.313). 161 is 0.455 away and 162 is 0.428. All 163 solutions replayed to 3★ in 767 shots before the hash `8c5fdf4ef4160b1e` was set by hand.

These findings are reusable:

- Flat two-lane layouts (a gated lane and a jar lane) stayed at 0.18–0.30 from the campaign in static sweeps. Raising one lane's items onto a long crate and building the gate from a flat and an on-edge sandbag (rubber, rotated) reached 0.308.
- A gate of a wood crate under a sandbag (9495, same height) blocked the same aims, but the stock solver failed in real-scene and beam-6 mode. Its score rewards cracked and broken wooden crates, so the beam filled with crate hits. Use unbreakable sandbags or iron weights for gates on solver-checked levels.
- A gate's top has to sit between the lines to the centre and to the top of the items behind it. Three flat sandbags (y 1.46) blocked every solver aim. Two (y 1.24) let every aim through, which made the gate pointless: 84 of 200 unforced random routes won 3★ on 9476.
- An iron weight in front of a lane on the bare table (y 1.16) can only be cleared from y ≥ 1.3, which the stock solver never aims at (9431–9446).

[Measurements, receipts and reproduction](../verification/boardwalk_level_163.md)

## Boardwalk Alleys 162

Only One Lane Points Home (162) is lab fixture 9543. Its product list is identical; only `id`, `title` and `design` changed. It keeps the lane from 161 and adds a second line that does not point at the cannon. On the right, three counted items stand in line with the cannon on the bare table, with no walls: `cotton_candy_tub` p01 (0.6, 0.5), `soda_cup` p02 (0.6, 0.1) and `cotton_candy_tub` p03 (0.6, −0.3). On the left, three counted `cotton_candy_tub` stand in a slanted row: p04 (−0.80, 0.40), p05 (−0.53, 0.05) and p06 (−0.26, −0.30). Seen from the cannon (0, 3.6), each tub in the row sits 0.32–0.35 m to the side of the one in front. The goal is `count(6)` with 5 normal balls. The star limits are 3★ ≤ 2 and 2★ ≤ 3.

The lane goes whole: 19/20 aims at the front tub (x 0.52–0.68, y 0.93–1.29); the one partial aim (0.68, 0.93) hit the table first. The slanted row only goes whole from a cut. A ball at the middle or outer part of the front tub p04 takes only that tub: 24/24 aims at x ≤ −0.77 (y 0.95–1.25). A ball at its inner side, or into the gap between p04 and p05, clips p04, carries on along the row into p05, and the knocked tubs take p06: 6 of 8 aims at x −0.74/−0.71 and 10/10 gap aims (x −0.725 to −0.605, z 0.225) took all three. A ball between p05 and p06 takes those two (6/6). The lane and the cut win 3★ in two shots in either order. A front-centre shot at the row, the natural lane shot from 161, leaves two more tubs and therefore at most 2★.

Routes A (lane, cut), B (cut, lane) and W (front-centre of the row, lane, p05/p06 gap; 2★ in 3) gave identical first contacts, frames, credits and stars in Lite, Full without HUD and Full with HUD. The items leave over the sides of the table, not into the sea behind it, so the water frame shift seen on 161 did not occur. The stock solver won 3★ in two shots in Lite and real-scene (lane back, then the outer side of p05, which is the same cut) and in beam-6 mode (inner side of p04, then the lane). Of 200 unforced counted-only random routes, 19 reached 3★, all through the whole lane and the whole row. Of 640 random continuations after eight forced wrong openings (row front centre, outer, high and low; p05 centre; p05/p06 gap; p06; miss), none reached 3★; 2★ remained reachable after each (11–73 of 80). Lane grids after three wrong openings (88 aims) gave no 3★ either. Both strict stability windows passed (0.01 mm). The closest campaign layouts are 127 (0.347), 139 (0.351) and 148 (0.365); 161 is 0.453 away. All 162 solutions replayed to 3★ in 764 shots before the hash `ff53776ca20634bd` was set by hand.

The first candidate, 9511, had the lane at x 0.46. Aims at the lane's edges also knocked a lane item into the back tub of the row (11 of 24 right-edge aims), and after a wrong opening one low right-edge aim took the lane, p05 and p06, which is a 3★ escape. Moving the lane to x 0.6 and 5 cm forward (9543) cut that to 3 of 32 aims taking p06 alone, with no escape.

These findings are reusable:

- Light cylinders in a slanted row about 0.33 m apart as seen from the cannon go whole when the front item is clipped on its inner side; a centre hit takes only the front item. In a row of four (9531–9534) a cut took two or four and a p05/p06 gap took three, so a single plus one cut still cleared the row in two shots.
- Without walls a lane of light plastic tubs goes whole from almost every front aim (19/20 here, 20/20 on 9511); with walls, 161 had 13/20.
- Lane debris travels sideways as well as back. A lane in the middle of the table scattered into rows on both sides (9521–9523: 5–7 credits from one lane shot), and a lane whose back item stood 0.72 m from a row's back item reached it from 11 of 24 right-edge aims. At 0.86 m, 3 of 32 still did.

[Measurements, receipts and reproduction](../verification/boardwalk_level_162.md)

## Boardwalk Alleys 161

Boardwalk Alleys is the ninth map page (`boardwalk_alleys`, planned range 161–180). It reuses the Boardwalk scene, music, table skin and palette and unlocks when Alpine Trials is complete. The plan in `docs/research/levels_1000.md` lists a Boardwalk festival variant for 101–200. Alpine had already been used for three chapters, which is the plan's limit. The headline mechanic is the lane, which is catalogue item A4. Light items standing one behind another in line with the cannon all go off the table with one ball. The plan's code mechanics for 101–200 (wind, height goal, table surface, explosive snack) would change files covered by the physics hash `a143328fb2b1068f`, so they were not used. Dominoes were measured and rejected. The layout tool's AABB footprints keep 45° boxes at least 0.66 m apart. In staircase chains of yaw-0 cookie boxes, the ball carried the first box away and the next boxes slid 0.1–0.2 m and stayed standing (1 credit in 24 aims). [World design and the next four level concepts](../research/boardwalk_alleys.md)

One Ball Down the Lane (161) is lab fixture 9671. Its product list is identical; only `id`, `title` and `design` changed. On the right, two uncounted `wood_crate_long` walls lie along z at x 0.05 and 0.79 (z 0.1, yaw 90). Between them, in line with the cannon, stand three counted items: `chips_tube` p01 (0.42, 0.55), `milk_carton` p02 (0.42, 0.15) and `orange_bottle` p03 (0.42, −0.25). On the left, two counted `chips_tube` p08/p09 stand on uncounted `ice_cube` pedestals p06 (−0.37, 0.3) and p07 (−0.79, 0.3). The goal is `count(5)` with 5 normal balls. The star limits are 3★ ≤ 2 and 2★ ≤ 3.

A ball into the front of the lane takes the whole line: 13 of 20 aims at the front tube, including all 10 aims at y ≥ 1.17. The 7 partial results all came from aims at y ≤ 1.05. A ball between the two tubes takes both (9/9), and a ball at one tube takes only that tube (29/30). The walls credit nothing (18/18). The lane and the gap win 3★ in two shots in either order. Any other opening leaves two groups and therefore at most 2★. In 560 random continuations after seven forced wrong openings (each tube, lane edge, low lane aim, each wall, miss), no route reached 3★. Of 200 unforced counted-only random routes, 11 reached 3★, all through the lane and the gap.

Routes A (lane, gap), B (gap, lane) and W (one tube, lane, other tube; 2★ in 3) gave the same first contacts, credits, credit order and stars in Lite, Full without HUD and Full with HUD. Full and Full with HUD gave identical frames. On A and B, Full credits the lane items 1–6 frames earlier than Lite. Those items fly off the back of the table over the sea, and their positions differ only after they reach the water. The Boardwalk water, which Lite does not have, is the likely cause; this was not isolated in a separate measurement. The stock solver won 3★ in two shots in Lite, real-scene and beam-6 mode. Both strict stability windows passed (0.03 mm). The closest campaign layouts are 126 (0.311), 135 (0.312) and 139 (0.317). Within 141–160 the range is 0.366 (151) to 0.577 (145). All 161 solutions replayed to 3★ in 762 shots before the hash `468142375c5fecdf` was set by hand. The front tube hides most of the milk carton; the carton's top edge and the bottle's neck are visible.

These findings are reusable:

- A lane clears whole only when its front item is light and the ball hits the upper half. A `jam_red` in front stopped the ball (8/20 aims credited only the jar).
- Lower front items improve visibility but lose the effect. With a tin can, popcorn bucket or gummy tub in front, 1–6 of 20 aims cleared the whole lane. Raising the back items on pedestals stops the ball at the pedestal (0–9/20).
- A pair of tubes on ice-cube pedestals 0.42 m apart gives a clean "one ball between them" double (9/9) and clean singles.

[Measurements, receipts and reproduction](../verification/boardwalk_level_161.md)

## Alpine Trials 160

Save the Heavy Ball (160) is lab fixture 9935: series q27 fixture 9931 plus a second heavy ball. Its product list and `ball_sequence` are identical; only `id`, `title` and `design` changed. It is the Alpine Trials finale and combines two ideas: the 159 plank gate with a protected glass, and a loose iron weight that only a heavy ball removes (152, 156). At the front left a gate stands across the line of fire. Its legs are uncounted iron-weight-plus-sandbag columns, p01/p05 (−0.84, 0.26) and p02/p06 (−0.2, 0.26). An uncounted `fair_plank` p08 (−0.52, 0.26) lies across them, and two counted `gumball_jar` stand at its ends, p09 (−0.94, 0.26) and p10 (0.06, 0.26). Right behind the plank a protected `cola_glass` p07 stands on an uncounted small crate p03 (−0.52, −0.16). A counted `iron_weight` p04 stands alone on the table at the back right (0.6, −0.3). The goal is `count(3)` with the glass kept on the table. The level has 5 balls; balls 1 and 4 are heavy. The star limits are 3★ ≤ 3 and 2★ ≤ 4.

The choice is where to spend the first heavy ball. Fired at the weight, it pushes it off the rim (16/20 Lite aims; the 4 misses are the lowest aims, which hit the table first), and two normal balls take the jars one at a time: 3★ in three. A normal ball never removes the weight: 0 of 71 single aims (centre, wide, top, and after both jars) and 0/6 two-hit attempts. A wasted first heavy ball therefore leaves the weight for heavy ball 4, and the best result is 2★. A ball into the plank shoves it into the glass: 10/10 normal aims and 80/80 forced random routes after a heavy plank shot lose the level. This is the only instant-defeat trap. Jar shots take one jar only (heavy 18/18, normal 30/30, inner halves 12/12).

Routes A (heavy at the weight, right jar, left jar), W (heavy at the left jar, right jar, miss, heavy at the weight) and T (heavy into the plank) gave the same first contacts, frames, credits and stars in Lite, Full without HUD and Full with HUD: 3★ in 3, 2★ in 4 and defeat after 1. The stock solver won 3★ in three shots in beam-6 mode (weight first). Lite and real-scene found no 3-shot win (best 2/3), because they greedily open on a jar. Of 200 unforced counted-only random routes, 33 gave 3★, and every one opened with the heavy ball on the weight. Of 560 random routes after seven forced wasted heavy openings (each jar, each leg, miss, low weight aim, table), none gave 3★, and each opening still had 2★ wins (10–40 of 80). Both strict windows passed (0.04 mm). The closest campaign layouts are 113 (0.325), 107 and 119 (0.328), and 159 (0.337). Within 141–159 the range is 0.337 (159) to 0.542. All 160 solutions replayed to 3★ in 760 shots before the hash `7dbd7b5055306291` was set by hand. The map page builds its medallions from the world range with no hard cap; its layout is designed for 20, and the menu tests pass with 20 nodes.

These findings are reusable:

- A heavy-only weight is a fair gate only if a second heavy ball comes later. On 9931 (heavy ball 1 only) every wasted opening ended in defeat: 1200/1200 forced random routes over 10 openings. Adding heavy ball 4 turned all of them into 2★ results without opening a 3★ escape.
- Weight placement matters. At radius ≈ 0.8 (9913) a normal ball at the top of the weight credited it (2/9). At (0.4, −0.55) (9921) two normal hits removed it (6/6), and a jar shot deflected into it once (1/20, a 3★ escape). At (0.6, −0.3) (9931/9935) neither happened.
- Two gates on one table couple. With the 158 beam gate at the back right and the 159 plank gate at the front left, the plank gate's right jar sits 0.5–0.6 m from the beam gate. Crate-edge shoves, leg shoves and jar deflections credited items of the other gate in every variant (q1–q24, about 115 fixtures). The worst cases were 12/120 forced 3★ routes on 9752 and 9/120 on 9773.
- The 158 beam needs ice on top of its front leg. Rigid or rubber tops (sandbag, iron) stop the beam (0/20), and moving the back leg further back also kills it.
- Iron-plus-sandbag legs keep the plank gate rigid. Iron-plus-toffee-tin legs and a `wood_crate_long` beam gave doubles without glass loss.

[Measurements, receipts and reproduction](../verification/alpine_level_160.md)

## Alpine Trials 159

One Jar at a Time (159) is lab fixture 9701 (series q5). Its product list is identical; only `id`, `title` and `design` changed. A gate stands at the back left, across the line of fire. Its legs are two uncounted two-high iron-weight columns, p01/p06 (−0.7, −0.42) and p02/p07 (0.1, −0.42). An uncounted `fair_plank` p11 (−0.3, −0.42) lies across them. Two counted `gumball_jar` stand at the plank ends, p14 (−0.8, −0.42) and p15 (0.2, −0.42). Right behind the plank, a protected `cola_glass` p08 stands on an uncounted small crate p03 (−0.3, −0.84). At the front right, two counted `chips_tube` p12 (0.76, 0.45) and p13 (0.869, 0.0) stand in line with the cannon on columns of a small crate and an ice cube. The goal is `count(4)` with the glass kept on the table. The level has 5 normal balls. The star limits are 3★ ≤ 3 and 2★ ≤ 4.

The choice is how to take the jars. Level 158 taught that a ball into the beam takes both jars. Here a ball into the plank also drops both jars, but the plank shoves the glass off its crate, and the level is lost at once: 28/28 Lite aims, 6/6 Full aims and 120/120 forced random routes. A ball at a jar takes only that jar and leaves the glass standing: 30/30 Lite aims, 24/24 aims at the inner halves and 6/6 Full aims. Both jars one at a time plus one ball through the front tube win 3★ in three shots, in any order. A wasted shot (leg, tube column, miss) costs a star.

Lite, Full without HUD and Full with HUD gave the same first contacts, frames, credits and stars on four routes, at 9701 and at 159. The stock solver won 3★ in three shots in Lite, real-scene and beam-6 mode. Each route opened on the back tube column, then took the jars singly, and none touched the plank. Of 400 unforced random routes, 5 gave 3★, all through the jars singly and the tubes. 1320 random routes after 11 forced wasted openings (leg centre/low/high/edges on both legs, tube column, miss) gave no 3★. A ball into the table in front of the cannon bounces into the right jar and credits it, so that opening is a jar shot, not a wasted one. Both strict windows passed (0.1 mm). The closest campaign layouts are 117 (0.321) and 158 (0.324). Within 141–158 the range is 0.324 (158) to 0.521. All 159 solutions replayed to 3★ in 757 shots before the hash `e68cc1f92aa73e12` was set by hand.

These findings are reusable:

- A protected glass on a small crate right behind a beam is a reliable penalty for a beam shot. The beam slides back into it every time (43/43 on 9728, 28/28 on 9701). A glass standing on the table behind a beam survived 1–8 of 28 beam doubles (9711–9727).
- Two jars side by side on one long crate are not two separate targets. A ball at the inner half of either jar took both (9753: 8/18 and 6/18), and the stock solver found that double. A `fair_plank` puts the jars 1.12 m apart and removes it (9772, 9701: 24/24 inner aims took one jar).
- Small-crate legs fail under a high leg aim (double without loss, 2/6). Two-high iron legs never gave a double without the penalty.
- Keep a normal-ball pair away from the gate jars. Next to the gate, a ball through the pair also credited a jar (9772, 9781–9785: 2–5 of 9 aims). At (0.73, 0.38) a wide grid still found pair-plus-jar triples (9787: 6/27). Moving the gate to x = −0.3 removed them (9701: 27/27 exact pairs).
- In the 158 in-line gate the back jar cannot be sniped: the ball dips onto the crate top first (series q1; its ids 9701–9706 were later reused for q5).

[Measurements, receipts and reproduction](../verification/alpine_level_159.md)

## Alpine Trials 158

Strike the Beam (158) is lab fixture 9997. Its product list is identical; only `id`, `title` and `design` changed. A gate stands on the left along the line of fire. Its front leg is an uncounted ice pillar p01 (−0.35, 0.0). Its back leg is an uncounted iron weight p02 (−0.35, −0.6) topped by a toffee tin p05, so both legs are 0.62 high. An uncounted long crate p08 (−0.35, −0.3) turned 90° lies across them as a beam. Two counted jars stand on the beam in one line with the cannon: `jam_red` p11 (−0.332, −0.1) and `jam_orange` p12 (−0.368, −0.5). At the front right, two counted `gummy_tub` p09 (0.55, 0.6) and p10 (0.633, 0.15) stand in line on columns of a small crate and an ice cube. The goal is `count(4)`, all four counted items. The level has 5 normal balls. The star limits are 3★ ≤ 2 and 2★ ≤ 3.

From the cannon the gate looks like one column: ice pillar, crate face, jar. The choice is where to hit it. Levels 154 and 155 taught the free outer leg. Here a ball into the ice leg only shoves it under the crate and the gate keeps standing: no jar in 42 grid aims or in 600 forced random routes. A ball at a jar takes that jar at most (15/15 single). A ball into the crate face pushes the beam back and both jars drop off the back edge (12/12 grid aims at y 1.51–1.63, 6/6 in Full). Beam plus front tub wins 3★ in two shots. Every other opening costs a shot, so it ends at 2★ at best. This makes 158 gentler than 156 and 157.

Lite, Full without HUD and Full with HUD gave the same first contacts, credits and stars on four routes at 158. The stock solver found 3★ in two shots in Lite, real-scene and beam-6 mode, each opening on the beam (first contact p08). Of 400 unforced random routes, 26 gave 3★. 21 opened on the beam or the tubs and finished with the other. Four aimed at the hidden lower half of the back jar, where the first contact is the crate face. One took the tubs first and then grazed the pillar's right edge. 1440 random routes after 12 forced wrong openings (leg centre/low/high/left/right, iron leg, front jar centre/top, back jar top, tub column, table, miss) gave no 3★. Both strict windows passed (0.3 mm). The closest campaign layouts are 117 (0.310), 109 (0.312) and 152 (0.313). Within 141–157 the range is 0.313 (152) to 0.549 (142). All 158 solutions replayed to 3★ in 754 shots before the hash `0d523e999b423bd6` was set by hand.

These findings are reusable:

- A gate of two ice-pillar legs under a long crate is no trap. A ball into a leg drops the beam, and the crumbling crate throws the jars 5–9 m off the table in 5–12 of 42 leg aims (9960–9965).
- Making the back leg rigid (iron weight plus toffee tin, same height as the ice pillar) turns it into a reliable trap. A ball into the ice leg shoves the pillar under the crate and the beam stays up (9948, 9997).
- On that rigid gate, only the crate face takes both jars. A ball at the front jar takes one, because the crate holds the back jar.
- A ball that only grazes the pillar's inner edge still spins it out and drops the jars (3 pairs in 12 such aims). Keep that in mind when a leg must be a trap.
- Keep the second pair out of the leg's deflection cone. With tin cans beside and behind the gate (first 9995), a leg shot knocked both cans down, and a second leg shot once took all four items.
- Jars on this gate credit only by leaving the table, never by breaking. Low gates (9940/9941, small-crate legs) credited nothing at all.

[Measurements, receipts and reproduction](../verification/alpine_level_158.md)

## Alpine Trials 157

Bank Before the Cans (157) is lab fixture 9875. Its product list is identical; `id`, `title` and `design` changed, and the lab goal `remove_percent` 100 is written as `count(3)`, which needs the same three items. An uncounted iron weight p01 (0, −0.5) turned −27° stands at the centre back. Its front face points forward left and works as a bank. A counted `jam_blue` p02 (−0.62, 0.1) stands behind a one-high uncounted iron screen p03 (−0.6, 0.55), so only its lid shows over the screen. Two counted tin cans, `tin_can_red` p12 (0.48, 0.15) and `tin_can_teal` p13 (0.54, −0.3), stand on two-high iron columns, in one line with the cannon. Two uncounted four-high ice-pillar columns stand at the right (0.92, −0.1) and behind the bank (0, −0.92). The goal is all three counted items. The level has 5 balls, and balls one and three are granted bounce balls (`ball_sequence` {1: bounce, 3: bounce}). The star limits are 3★ ≤ 2 and 2★ ≤ 3.

The choice is what to do with the first bounce ball. The only way to the jar is a bounce ball banked off the iron plate (15/15 Lite aims on the face at y 1.0–1.16, 6/6 in Full). A normal ball off the same face runs back left past the jar. Normal balls never credited the jar: 84 aims on 9875 (bank, screen, lid, cans, ice columns) and 144 on the bare core 9860–9865. The tempting can pair falls to one normal ball through the red can (10/10 can hits). Bank plus cans wins 3★ in two shots. A first bounce ball spent anywhere else leaves the jar for the bounce on shot 3, so the run ends at 2★ at best.

Lite, Full without HUD and Full with HUD gave the same first contacts, credits and stars on four routes at 157. The stock solver found no 3★ in Lite or real-scene mode (best 2/3), because it opens on the cans. With `SOLVE_BEAM=6` it won through the bank (aim behind the plate, first contact p01). The 3★ proof is the recorded route A, as on 153. Of 240 unforced random routes, one gave 3★: it opened with the bounce ball on the jar. 1920 random routes after 16 forced openings that missed the jar (cans, columns, screen, lid, plate edge, table, miss) gave no 3★. Both strict windows passed (0.9 mm). The closest campaign layout is 156 (0.377). Within 141–156 the range is 0.377 (156) to 0.563 (142). All 157 solutions replayed to 3★ in 752 shots before the hash `05059cbe777b6cf0` was set by hand.

These findings are reusable:

- A single iron weight turned about −27° is a reliable bank for the bounce ball: the whole face credited a jar 0.7 m away. A normal ball leaves it about 15° back to the side, roughly 50° from the bounce path. Keep the normal ball's exit path empty: a crate tower there (9840) bounced it into the jar (3/15).
- A bank wall of two weights stacked on each other loses its top weight to the bounce ball (9801). Use one weight.
- Light tin cans (0.2 kg) on equal-height iron columns in line make a reliable normal-ball pair. Jars in line do not (9867, 9869), and unequal columns break the pair (9872: 1/15).
- A bounce ball aimed low at a can on an iron column clips the column top and credits nothing. A normal ball at the same point still takes both cans.
- Check the jar in a Mobile frame: a two-high screen (9870) hid it completely.

[Measurements, receipts and reproduction](../verification/alpine_level_157.md)

## Alpine Trials 156

Down the Alley (156) is lab fixture 9662 with `id`, `title` and `design` changed and the 2★ limit lowered from 4 to 3 shots, as on 154 and 155. Star limits do not change the physics, so every route keeps its credits. An uncounted iron block p01 (0, −0.16) stands in front of two counted jars in one line, `jam_orange` p02 (0, −0.53) and `jam_blue` p03 (0, −0.88), at the back rim. Two uncounted iron weights turned 90° (±0.42, −0.64) form the alley walls. A lone counted iron weight p06 stands on the table at the right (0.78, −0.2). A counted `orange_jar` p10 tops a tower of an ice pillar and two large wooden crates at the front left (−0.75, 0.3). The goal is `remove_percent` 75, which means three of the four counted items. The level has 5 balls, and balls one and three are granted heavy balls (`ball_sequence` {1: heavy, 3: heavy}). The star limits are 3★ ≤ 2 and 2★ ≤ 3.

The choice is where to spend the first heavy ball. On level 152 the heavy ball belonged on the weight. Here the weight also leaves only to a heavy ball, but for one credit. A heavy ball into the block drives it down the alley, and the block pushes both jars off the back rim for two credits (54/54 Lite aims, 25/25 Full aims). A normal ball never pushed iron off the table (35 aims at the block, 25 at the weight, 36 at the walls) and never reached both alley jars (21 aims over the block, one credited p03). The block plus the tower wins 3★ in two shots. Every other opening credits at most one item, and the normal second ball adds at most one more, so the run can reach at most 2★. The second heavy ball on shot 3 then opens the alley for 2★.

Lite, Full without HUD and Full with HUD gave the same first contacts, credits and stars on five routes, at 9662 and at 156. The stock solver won 3★ in two shots in Lite, in real-scene mode and with `SOLVE_BEAM=6`, each time with the first heavy ball in the alley. Of 240 unforced random routes, 37 gave 3★, all opening with both alley jars. 2040 random routes after 17 forced wasted openings (weight, tower, walls, high or low misses of the block) gave no 3★. Both strict windows passed (1.9 mm). The closest campaign layout is 113 (0.315). Within 141–155 the closest is 141 (0.335). All 156 solutions replayed to 3★ in 750 shots before the hash `4b3bf302531b85ad` was set by hand.

These findings are reusable:

- A heavy ball shoves a single iron block about 0.5 m, and the block carries in-line jars behind it off the rim. A normal ball moved the same block at most 13 cm (35 aims).
- A jar in line directly behind the block can stop on the rim when the hit is dead centre (9640: Full 13/15). Moving the block 6 cm back, to 1.5 cm from the first jar, fixed it (9662: Full 25/25).
- Alley jars need side walls. Without them, a heavy ball off the inner corner of the lone weight (9632) or a second block (9604) deflected into the back jar for a two-credit wrong opening.
- An iron weight standing on other weights, or near the back rim, falls to one normal ball on its top edge (9604: 7/9, 9632: 6/25). Keep a heavy-only weight on the table and away from the rim.

[Measurements, receipts and reproduction](../verification/alpine_level_156.md)

## Alpine Trials 155

Wait for the Turn (155) is lab fixture 9438 with only `id`, `title` and `design` changed. It puts the level 154 deck on a 90° turntable, turned so that at 0° the deck lies along z, end-on to the cannon. A long wooden crate (x = 0, z = −0.54) rests on two uncounted ice pillars, p01 at the front (z = −0.2) and p02 at the back (z = −0.88), with an uncounted small crate in the gap. Two counted iron weights (p13, p14) ride the crate. An uncounted three-high column of small crates beside the front pillar (0.37, −0.3) becomes the rear brace after the turn. A second such column in front of the deck end (0, 0.25) hides the deck from the cannon at 0°. Two counted jars stand on the table: `jam_orange` p05 (−0.6, 0.3) and `jam_blue` p06 (0.55, 0.5). The goal is `remove_percent` 75, which means three of the four counted items. The level has 5 normal balls, 3★ ≤ 2 / 2★ ≤ 3 and `turn_step_degrees` 90.

At 0° the deck cannot be released. After one turn it lies as on level 154, with the free outer leg p02 at front left (−0.88, 0). A ball there slides both weights off the rim for two credits (15/15 Lite aims, 14/15 Full). A jar at 0° and the outer leg at 90° win 3★ in two shots. At 0°, 124 aims at the deck end, the front column and the deck sides never credited a weight, even with each line followed by a deliberate miss so that late collapse credits would show. Only ricochets into a jar scored (16 aims). After such a wasted opening, the best 90° shot gave two credits (3 × 136 aims), so the route ends on 2★.

Lite, Full without HUD and Full with HUD gave the same first contacts, credits and stars on four routes, at 9438 and at 155. The stock solver won 3★ in two shots in Lite, in real-scene mode and with `SOLVE_BEAM=6`, each time jar p05 then the outer leg. 240 unforced random routes gave no 3★. 2040 random routes after 17 forced wasted openings gave no 3★. Both strict windows passed (1.5 mm). The closest campaign layouts are 114 (0.308) and 151 (0.308). Level 154 is at 0.402. All 155 solutions replayed to 3★ in 748 shots before the hash `c0a6331365569e82` was set by hand.

These findings are reusable:

- On a turntable, a deck end left exposed at 0° is not safe even when every shot at it credits nothing. In 9436 a front hit pushed the pillar–crate–pillar row back and the inner pillar flew out. The deck then collapsed slowly, after the verdict and through the turn, and its weights and a jar were credited to the next shot (13/120 forced routes gave 3★). Shield the end, and probe single shots followed by a miss.
- A shield column of small crates kept the distance at 0.308. The same column of iron weights fell to 0.288 (116).
- A jar whose 90° lane passes the loosened deck turns a wasted opening into 3★ (9435, 11/120).

[Measurements, receipts and reproduction](../verification/alpine_level_155.md)

## Alpine Trials 154

Free the Outer Leg (154) is lab fixture 9347 with only `id`, `title` and `design` changed. It was the second attempt at 154, after the rejected turntable drafts below. A long wooden crate on the left (x = −0.54) rests on two uncounted ice pillars, the inner p01 (x = −0.2) and the outer p02 (x = −0.88). Two counted iron weights stand on the crate (p15, p16). An uncounted three-high iron column stands behind the inner pillar (x = −0.3, z = −0.38) and braces it. An uncounted small wooden crate fills the gap between the pillars. Three counted jars stand on the right: p04 on the table, and p17 and p18 on three-high iron columns. The goal is `remove_percent` 60, which means three of the five counted items. The level has 5 normal balls and 3★ ≤ 2 / 2★ ≤ 3.

The choice is which leg to shoot. A ball on the free outer pillar knocks it out, the crate tips outward and both weights slide off the rim for two credits (15/15 aims in Lite and in Full). The braced inner pillar does not move (90/90 Lite aims and 12/12 Full aims gave 0 credits). Shots at the weights, the column and the gap crate also gave 0 credits. A normal ball cannot push a weight off the table. Any zero-credit opening therefore leaves at most two credits for the second shot, which is short of 3★. The outer leg plus any jar wins 3★ in two shots. The wrong leg and then the outer leg gives 2★. The wrong leg and then three jars gives 1★.

Lite, Full without HUD and Full with HUD gave the same first contacts, credits and stars on five routes, at 9347 and at 154. Frame numbers after the release differ between Lite and Full by −6 to +38, because the weights fall beside scenery that Lite does not have. The stock solver won 3★ in two shots in Lite, in real-scene mode and with `SOLVE_BEAM=6`, each time opening on the outer pillar. In 240 unforced random routes there were four 3★ results, all through p02. 840 random routes after seven forced wrong openings gave no 3★. Both strict windows passed (0.66 mm). The closest campaign layout is 120 (0.306). Within 141–153 the closest is 153 (0.378). All 154 solutions replayed to 3★ in 746 shots before the hash `08e5fdb08ce821c1` was set by hand.

These findings are reusable:

- A support that is shattered in one frame is freed without waking the sleeping bodies on it, so they float. Use supports that are knocked out, not broken.
- Light items on a deck are swept by direct shots. Counted iron weights on a deck are not.
- A rear iron column stops top shots from shoving the deck and braces one leg.
- Releasing to the right rim failed in Full in 4 of 15 shots. One weight landed on the other beside the table, its centre stayed at 0.66 m and the threshold is 0.65 m. The mirrored layout released 15 of 15.
- Without the gap crate, a ball grazing the inner pillar ricocheted into the outer pillar in 3 of 140 aims.

[Measurements, receipts and reproduction](../verification/alpine_level_154.md#154--free-the-outer-leg-lab-9347)

## Alpine Trials 154 attempt (no level added)

No draft became level 154. The idea was a 45° turntable with pairs of light tin cans that line up with the cannon only at certain angles: a lone target first, the red pair after the first turn and the teal pair after the second (3★ in three shots), while the mixed pairs already in line at 0° tempt a two-credit opening that should end at 2★. The primitive works: an in-line pair of 0.2 kg cans 0.4–0.5 m apart gave two credits from 9/9 aims. On 9210 (pairs on single iron weights, lone can on two ice cubes) the intended route won 3★ with identical contacts and credits in Lite, Full and Full with HUD, and both trap openings gave 2★ in four shots. Of 60 three-target orders, only the intended one won. Both strict windows passed (0.1 mm). Every variant that reached a layout distance of about 0.3 still had an escape. The stock solver won 3★ after a trap opening on 9210, 9214, 9218 and 9220, and the real-scene solver did so on 9216. The causes were ricochets off the empty plinth that stays in the surviving partner's lane, ice towers knocked down by debris, tall bottles toppling onto neighbours, and 0.4 kg tubs that stay on the table and form new lines. Flat cans were cleaner but sat 0.26–0.28 from 107 and 141. A short bounce-ball probe behind a crate screen credited 0 of 19 aims. The next attempt needs another mechanic or a way to raise the layout distance without obstacles in the lanes. [Measurements and receipts](../verification/alpine_level_154.md)

## Alpine Trials 153

Burst Above the Glass (153) is lab fixture 9204 with only `id`, `title` and `design` changed. At the back (z = −0.35) an uncounted gate of two three-high iron-weight columns (x = ±0.45) carries a long wooden crate with an iron weight clamped on its centre. Two counted jars stand on the crate (p11, p13) and one on the clamp (p14). Two more counted jars stand at the front (p04, p05 at x = ±0.85, z = 0.3). A protected, uncounted cola glass p03 stands inside the gate. The goal is all five jars. The level has 5 balls, and the third is a granted burst ball (`ball_sequence` {3: burst}). The star thresholds are 3★ ≤ 3 and 2★ ≤ 4.

The choice is the order. A normal ball never credited more than one jar on the full gate (274 aims) or at the front (50 aims). The burst on the top of the full gate credited all three gate jars from 40 of 63 aims (47 of 49 near the centre). Front jars first, then the burst, wins 3★ in three shots. Starting on the gate gives 2★ (four shots) or 1★ (five shots). A normal ball into the middle of the gate breaks the glass, which is a defeat. Lite, Full without HUD and Full with HUD gave identical contacts, frames and credits for all four routes, at 9204 and at 153. The stock solver did not find 3★ (best 4/5 with `SOLVE_BEAM=6`), because it takes gate jars first, so the 3★ proof is the recorded route A (hash `6c5adfdff17d35dc`). Both strict windows passed (0.58 mm). The closest campaign layout is 62 (0.316). Within 141–152 the closest is 149 (0.377). All 153 solutions replayed to 3★ in 744 shots before the hash was set by hand. Rejected families: burst-only boards (the burst or one normal cleared every cluster), ice-pillar and crate-column gates (a normal hit on a column or a light ice beam dropped all top items), and staggered jars on weights (the burst got all three from only 18 of 63 aims). [Measurements, receipts and reproduction](../verification/alpine_level_153.md)

## Alpine Trials 152

Iron Before the Jars (152) is lab fixture 9286 with only `id`, `title` and `design` changed. The goal is to remove all three counted items: an iron weight p02 at the centre back (z = −0.6) and two jars on two-high, uncounted ice posts at x = ±0.75. The level has 5 balls, and the first is a granted heavy ball (`ball_sequence` {1: heavy}). The star thresholds are 3★ ≤ 3 and 2★ ≤ 4. Metal never breaks, so the weight counts only once it leaves the table. In a 126-aim Lite grid, a single normal ball never knocked it off, and the heavy first ball credited exactly p02 from 107 of the aims. Two normal hits on the top edge (y 1.13–1.18) tip it off. A normal hit on the middle of the face moves it about 135 mm.

The choice is where to spend the heavy ball. Heavy on the weight, then both jars, wins 3★ in three shots. Heavy on a jar wins at most 2★ in four shots (two precise top-edge hits). With face hits it ends in defeat with the weight still on the table. Lite, Full without HUD and Full with HUD gave identical contacts, frames and credits for all three routes, at 9286 and at 152. The stock solver found 3★ in three shots in Lite and real-scene mode, both opening on the weight. Both strict windows passed (0.3 mm). The closest campaign layout is 73 (0.300). Within 141–151 the closest is 144 (0.362). The recorded route A uses exact binary32 aims (hash `64a82c2a23261f88`). All 152 solutions replayed to 3★ in 741 shots before the hash was set by hand. The rejected long-crate variant (9304, 9280–9284) failed because a normal ball on the crate's top edge cracks it and then breaks it with a second hit in the same shot. [Measurements, receipts and reproduction](../verification/alpine_level_152.md#152--iron-before-the-jars-lab-9286)

## Alpine Trials 151

Crates Above and Below (151) is lab fixture 9270 with only the `id` changed. Its goal is to clear two of three small wooden crates: two on the rear rim and one on a cracked, uncounted ice cube. It has 5 Normal shots and 3★ ≤ 3 / 2★ ≤ 4. The low opening on p01 and the high opening on p04 each make first contact with their crate and credit only that crate. The shared finish on p03 wins both routes with 3★ in two shots and leaves the opposite crate untouched. Lite, Full without HUD and Full with HUD gave identical contacts, frames and credits, at 9270 and at 151. Every pair of crates wins, and ±30 mm finish offsets all won, so the level is a deliberate breather after 150.

The recorded Lite solution is the low route with the exact plan words (hash `e0375270c1416c98`). Before the hash was stamped, all 151 recorded solutions replayed to 3★ in 738 shots. Do not use `merge_solutions.py --stamp` for single additions: it rewrites the key order of entries 141–143. Set the replayed hash directly instead. The measurement script `measure.gd` (per-shot first contact, credits and body poses in lite/full/fullhud) is in the receipts archive. [Measurements, receipts and reproduction](../verification/alpine_level_151.md)

## Alpine Trials 152 drafts (not promoted)

Draft 153 "Bottle Over Can" (lab 9271) and held draft 152 "Cola and Carton" (lab 9272; 9273 adds a granted heavy first ball) passed both strict stability windows, but neither became level 152. On 9271 the high aim made first contact with the rear bottle and the low aim with the front can, as modelled. The low aim still credited the bottle five frames later. Every aim from y = 0.92 up credited it, and all three two-shot orders won 3★ in Lite, Full and Full with HUD. So the aim height is not a real decision, and the layout sits at 0.086 from 149 and 0.110 from 141. On 9273 only a heavy shot through the bottle into the carton credits two items (3★ in two shots in all modes), but that route repeats 148, and the silhouette stays at 0.154 from 148. A next candidate needs a new silhouette (distance from 141–151 around 0.3, as for 151) and a choice that changes credits. [Measurements and receipts](../verification/alpine_level_152.md)

## Second Shift 121–125

Second Shift follows Alpine Return on a separate map page and uses the Candy Works scene. Completing 120 unlocks 121, including on a save made when 120 was the campaign finale. The first batch covered levels 121 through 125.

| Level | Layout and goal | Lite credits | Full-scene credits |
|---|---|---|---|
| 121 Pastry Counter | Staggered pastries and packaging, clear 8 of 11 | 4, 8 | 4, 6, 8 |
| 122 Counter Check | Offset lollipop screen and raised macaron, clear 3 of 4 tagged sweets | 2, 3 | 2, 3 |
| 123 Cooling Loop | Four cooling stations around a table that turns 90° between shots, clear 7 of 8 ice pieces | 4, 7 | 3, 5, 6, 7 |
| 124 Tray Service | Clear 8 of 9 while keeping the marked candy apple tray on the table | 4, 9 | 3, 7, 9 |
| 125 Gold Sieve | Five gold sweets around a low iron hub and a high jelly stand, clear four with a Burst grant on shot three | 2, 3, 5 | 1, 3, 5 |

All ten strict no-shot checks passed. Each exact recorded route earned three stars in a fresh replay with the base cannon. The prefixes measure the listed routes. [Test results](../verification/candy_second_shift.md) · [Lite solutions](../../tests/gameplay/solutions.json) · [Full-scene aims](../../tests/gameplay/candy_second_shift_real)

## Second Shift 126–130

Level 125 leads to Packing Rail on the same map page. A previous completed-125 save resumes at 126. Dispatch Hall closed that five-level batch.

Raising the Counter Carom quota from three to four extended its recorded full-scene route from two shots to three. Dispatch Hall's quota rose from 11 to 15. The exact original two-shot route reached 11, and the revised proof reached 15 in four shots. Both changes preserve the original first two full-scene aim points. All five final variants passed both strict settles and independent three-star replays. [Candidate, calibration and campaign receipts](../verification/candy_second_shift_126_130.md)

## Second Shift 131–135

Freezer Break follows Dispatch Hall on the existing Candy Works chapter page. The five layouts introduce a precracked slab, tall jelly stairs, a protected rear jar, a 45° turning table and a second-shot Heavy ball. Independent full-scene replays used 1, 2, 1, 3 and 3 shots, with three stars in each. [Strict stability, replay and campaign receipts](../verification/candy_second_shift_131_135.md)

## Second Shift 136–140

Sample Counter follows Parcel Press on the same map page. The five layouts cover optional samples, required screened goods, a protected gold sample, an opening Burst and a low-gate finale. The full-scene three-star routes used 1, 3, 3, 2 and 5 shots. A completed-135 save resumes at 136 and Closing Bell completes Second Shift. [Strict stability, replay and campaign receipts](../verification/candy_second_shift_136_140.md)

## Alpine Return 101–105

The sixth map chapter opens after Rooftop Fair. A save that already cleared level 100 resumes at level 101. The chapter uses the Alpine Station environment and introduces five layouts with four goal types.

| Level | Title | Goal | Lite 3★ shots | Full-scene 3★ shots | 3★ limit | Base shots | Settle displacement |
|---:|---|---|---:|---:|---:|---:|---:|
| 101 | Alpine Supply Run | Remove 90% of the counted goods | 4 | 4 | 6 | 12 | 1.67 mm |
| 102 | Alpine Cargo Tiers | Remove 10 tagged products | 2 | 3 | 6 | 12 | 1.92 mm |
| 103 | Switchback Ice | Break 13 ice pieces | 3 | 4 | 5 | 10 | 0.71 mm |
| 104 | Freight Under Ice | Remove 12 counted products | 4 | 4 | 6 | 12 | 5.59 mm |
| 105 | Glacier Gate | Remove all 9 tagged products | 4 | 5 | 7 | 14 | 2.08 mm |

Both no-shot checks at 210 and 1,200 ticks passed on every layout. The shot counts are from recorded wins with the base cannon, ordinary energy and no boosters. Switchback Ice was authored for this chapter. The other four levels adapt measured Alpine lab layouts to campaign progression. [Lite solutions](../../tests/gameplay/solutions.json) · [Full-scene aims](../../tests/gameplay/alpine_return_real) · [Mobile renderer captures](../screenshots/gameplay/levels_101-105.png)

To replay in a private imported project, use `tests/gameplay/slow_solutions_replay.gd -- 101 105` for lite. For each full-scene route pass `SOLVE_REAL=1` to Godot's `tools/gameplay/gen/replay_progress.gd`, followed by the level ID and the path to its stored aim JSON. A successful full-scene result has `won:true` and one removal count per stored shot.

## Alpine Return 106–110

A save that already cleared 105 resumes at 106 on the same Alpine Return page. These five layouts include a fixed heavy-ball grant, a protected crate, an open ring of stands, angled rear shelves, and the campaign's first stepped table.

| Level | Title | Goal or mechanic | Lite 3★ shots | Full-scene 3★ shots | 3★ limit | Base shots | Settle displacement |
|---:|---|---|---:|---:|---:|---:|---:|
| 106 | Freight Relay | Remove 12 counted products. Shot four grants a heavy ball. | 4 | 4 | 5 | 12 | 0.09 mm |
| 107 | Keep the Crate | Remove seven counted products and protect the crate. | 3 | 3 | 5 | 9 | 0.11 mm |
| 108 | Snowline Circuit | Remove 14 counted products around an open ring. | 5 | 4 | 6 | 12 | 0.16 mm |
| 109 | Switchback Depot | Remove 94% of counted freight, or 17 of 18 products. | 4 | 5 | 7 | 14 | 1.80 mm |
| 110 | Summit Sorting Deck | Remove 13 counted products. The table turns 45° between shots. | 4 | 4 | 6 | 13 | 0.23 mm |

Both no-shot windows passed on all five boards. In the exact 106 routes the fourth projectile was the granted heavy ball. A separate shot that knocked the protected crate off 107 caused defeat even with eight shots remaining. The full 110 route with the HUD recorded three completed turns to 45°, 90°, and 135°, and the ammo count dropped from 13 to 9. The turntable stopped after victory. [Lite solutions](../../tests/gameplay/solutions.json) · [Full-scene aims](../../tests/gameplay/alpine_return_real) · [Mobile renderer captures](../screenshots/gameplay/levels_106-110.png)

## Alpine Return 111–115

A save that already cleared 110 resumes at 111 on the same Alpine Return page. These boards use low ice benches, separated cargo groups, a turning screen, isolated jam targets, and a protected bottle beside counted cargo.

| Level | Title | Goal or mechanic | Lite 3★ shots | Full-scene 3★ shots | 3★ limit | Base shots | Settle displacement |
|---:|---|---|---:|---:|---:|---:|---:|
| 111 | Ice Bench Junction | Break eight ice pieces across two benches and the right lane. | 3 | 3 | 5 | 11 | 0.03 mm |
| 112 | Signal Flare | Remove 11 counted products. Shot two grants a burst ball. | 4 | 3 | 5 | 10 | 0.31 mm |
| 113 | Switchback Screen | Remove 10 counted products. A 90° turn opens another view of the screened cargo. | 3 | 4 | 6 | 12 | 0.07 mm |
| 114 | Jam Switchyard | Remove six of seven orange jars along the front and sides. | 5 | 5 | 6 | 10 | 0.02 mm |
| 115 | Guard the Signal | Remove 19 counted products and protect the bottle beside the right-hand cargo. | 5 | 4 | 6 | 13 | 1.01 mm |

Both no-shot windows passed on all five boards. On the recorded full route, the burst shot on 112 helped remove 11 targets. The same three aims with ordinary balls cleared eight. On 113, the opening shot removed three targets and the first turn brought a previously screened can into view. Shot two hit that can first and removed four targets. On 114 the recorded route starts on the right and finishes on the left. On 115 the full route keeps the bottle and removes two targets near it. An alternative shot aimed at the crate behind the bottle hit the bottle first and caused defeat. [Lite solutions](../../tests/gameplay/solutions.json) · [Full-scene aims](../../tests/gameplay/alpine_return_real) · [Mobile renderer captures](../screenshots/gameplay/levels_111-115.png)

A lab comparison moved 112's burst grant to shot three and replayed the same three aims in the full scene. The updated schedule cleared eight targets. [Burst timing and contact observations](../verification/alpine_112_burst_order.md)

## Alpine Return 116–120

A save that already cleared 115 resumes at 116 on Alpine Return. The page now has twenty levels. Level 120 completes the chapter.

| Level | Title | Goal or mechanic | Lite 3★ shots | Full-scene 3★ shots | 3★ limit | Base shots | Settle displacement |
|---:|---|---|---:|---:|---:|---:|---:|
| 116 | Side Door Freight | Remove 90% of the counted goods, or 15 of 16. | 4 | 5 | 6 | 13 | 0.71 mm |
| 117 | Echo Pass | Remove 14 counted products. Shot three grants a bouncy ball. | 4 | 6 | 7 | 12 | 0.14 mm |
| 118 | Ice Causeway | Break 14 ice pieces around a span that runs into depth. | 4 | 3 | 6 | 12 | 0.37 mm |
| 119 | Lime Freight Ramp | Clear nine of ten lime cans from the raised rack, loading blocks, and rim. | 5 | 4 | 6 | 12 | 0.06 mm |
| 120 | Summit Exchange | Clear 29 of 30 counted products. The table turns 45° between shots and shot four grants a heavy ball. | 5 | 5 | 6 | 15 | 0.55 mm |

Both no-shot windows passed on all five boards. On 116 the full route opened with nine removals. Swapping the first two aims changed that opening to one, and both routes won in five shots. On 117 the recorded bouncy ball rebounded from the table and reached another product across the lane. The ordinary-ball trial with the same aims followed a different path and also won. On 118 a footing probe removed six pieces, while a shot into the span removed one. On 119 both routes began high at the rear before clearing different lanes, each leaving one lime can.

The full route on 120 cleared 11, 19, 22, 27, and 29 products after successive shots. Four turns completed before the fifth shot. The heavy shot removed five products, including targets from the end stack and right rim. The final aim cleared another stand and a left-side jar. An earlier four-shot route cleared 27 at the lower quota. Its same four aims fell short of the final 29-product goal. [Lite solutions](../../tests/gameplay/solutions.json) · [Full-scene aims](../../tests/gameplay/alpine_return_real) · [Mobile renderer captures](../screenshots/gameplay/levels_116-120.png)

## Alpine generator lab

Six seed-41 `spread` layouts have full-scene 3★ routes with the base cannon. The routes take 2–7 shots and use calibrated lab fixtures outside the campaign. [Exact aim points, removal counts and replay commands](../../tests/gameplay/alpine_spread_real/README.md)

[Mobile-renderer starting poses for 9107 (left, 9 tagged targets) and 9112 (right, 11 pieces).](../screenshots/gameplay/alpine_spread_lab.jpg)

## Stepped turntable

Set `platform.turn_step_degrees` to 45 or 90 in a level to enable a positive world-Y turn. The camera and cannon stay fixed. After a nonterminal verdict, surviving products move together around the platform centre for 0.5 seconds of physics time. The collision slab is circular and stays fixed. A shot can start once the products regain their collision layers and their linear and angular velocities have rotated with the layout. Items already off the table continue falling independently.

Lite simulations use the same physics ticks as the visible scene. A READY snapshot carries the completed step count, body poses, velocities and sleep flags. Restoring that snapshot into a fresh turntable simulation skips the initial tower settle. Fixture 9200 covers full-scene pause and HUD Resume during 45° and 90° turns, shot-two grants after restoring a READY state, and two-shot wins at both angles in lite and full-scene runs. [Turntable lab results and reproduction](turntable_lab.md)

## Rooftop Fair 81–100

The fifth campaign world opens after level 80, including for players whose save had already finished Candy Works. Tin-can pyramids, striped fair planks and sandbag stands share the table with drinks, prizes and ice. Level 90 is the midway milestone and level 100 is the finale.

Each row gives a verified three-star finish with the base cannon, ordinary energy and no boosters. Lite and full-scene runs can use different aim points. Shot counts describe the recorded reference routes, which establish an upper bound on the number of shots needed. Jitter runs search a different set of aim points. The three-star limit is the larger of lite plus one shot and the observed full-scene win.

| Level | Title | Goal | Lite | Full scene | 3★ limit | Base shots |
|---:|---|---|---:|---:|---:|---:|
| 81 | Fair Welcome | remove_count | 5 | 6 | 6 | 12 |
| 82 | Can Alley | remove_tagged | 5 | 6 | 6 | 12 |
| 83 | Sandbag Wall | remove_count | 5 | 5 | 6 | 12 |
| 84 | Plank Bridge | remove_percent | 5 | 6 | 6 | 12 |
| 85 | Lemonade Stand | remove_tagged | 6 | 7 | 7 | 12 |
| 86 | Strongman | remove_count | 6 | 6 | 7 | 13 |
| 87 | Popcorn Towers | remove_percent | 6 | 6 | 7 | 13 |
| 88 | Prize Shelf | remove_tagged | 7 | 7 | 8 | 12 |
| 89 | Shooting Gallery | remove_count | 7 | 8 | 8 | 14 |
| 90 | Midway Madness | remove_count | 8 | 9 | 9 | 16 |
| 91 | Snow Cone Stand | break_ice | 6 | 7 | 7 | 12 |
| 92 | Cotton Candy Clouds | remove_percent | 6 | 6 | 7 | 14 |
| 93 | Ring Toss | remove_count | 7 | 7 | 8 | 14 |
| 94 | Knock 'Em Down | remove_tagged | 8 | 8 | 9 | 14 |
| 95 | Prize Booth | remove_count | 8 | 8 | 9 | 15 |
| 96 | Grandstand | remove_percent | 8 | 9 | 9 | 15 |
| 97 | High Striker | remove_count | 8 | 8 | 9 | 15 |
| 98 | Prize Vault | remove_tagged | 9 | 11 | 11 | 15 |
| 99 | Clean Sweep | remove_percent | 10 | 11 | 11 | 16 |
| 100 | Rooftop Fair Finale | remove_count | 10 | 11 | 11 | 19 |

Rebuild with `python3 tools/gameplay/layout_tool.py build`. The exact lite shot coordinates and content hashes are in `tests/gameplay/solutions.json`. The starting poses rendered with the Mobile renderer are in `docs/screenshots/gameplay/levels_81-100.png`.

The full-scene reference uses the last three-star shot on 81, 82, 84, 85, 89, 90, 91, 96, 98, 99 and 100. In the finale the unseeded 3×5 beam reached 25 of 26 targets within 11 shots. A search continued from a previously measured line found the recorded 10-shot win, which also replayed from a fresh start. A separate full-scene route clears 26 in 11.

All 100 campaign layouts passed the 3.5-second stability check and their recorded lite routes replayed with zero stale hashes. All 20 new full-scene routes were also replayed separately. The chapter uses every one of the 12 fair products. Goal types are 9 count, 5 tagged, 5 percentage and 1 ice, with at most two of the same type in a row. A structural comparison calibrated on levels 1–60 found no pair below the global 1st-percentile distance. Levels 86 and 98 were the closest pair within this chapter. Fixed-aim replays measured how small changes to the aim point affect nine Rooftop Fair routes. Human timing, touch accuracy and on-device performance remain unmeasured in this review. [Fixed-aim results](../verification/rooftop_fixed_aim.md)

## Candy Works 61–80 (M1 part 1, 2026-11-30, DONE — newest section)
Task: 20 hand-designed levels in world `candy_works` with the candy products and the new mechanics (iron weights, jelly,
marshmallow, golden candy via `remove_tagged` on `golden`, protected item, level-granted balls). Lands in batches of five;
after every batch the repo is consistent (recipes ⇔ level files ⇔ `index.json` ⇔ `solutions.json`, CI green).

Work mode: drafts are iterated in a private copy (`/tmp/cw2/work`, sandboxes `cw2_*`; lab layouts with ids ≥ 9000 in
`/tmp/cw2/lab/*.py` + `run.sh`), `/tmp/cw2/land.sh <last id>` copies the finished recipes into the repo and builds.
A first agent left 20 draft recipes and two profile runs in `/tmp/cw` (nothing landed); they were the starting point.
Per batch: removal profile → `required` → lite solve + `SOLVE_REAL=1` solve (separate boxes) → stars = max(lite + 1, real)
→ land → incremental `check_levels.sh solve` in the repo → `merge_solutions.py` → `status` → CI.

Design findings (profiles at solver settings):
- **Iron weights really are immovable** for the normal ball and nearly so for the heavy one. Anything *unbreakable or
  dent-only* (tubs, tins, golden candy, jelly, boxes) that ends up in a niche between weights with a fence behind can
  never be removed (draft 70: stuck at 23 of 26 for 11 shots; draft 74: 7 of 11; draft 72: one golden candy took 5 extra
  shots). Only `shatter` / `crumble` goods (gumball / jam jars, macarons, candy canes, ice, wood) may stand in such cages.
- Macarons shatter at once: as tagged targets they need shelter (between / behind weights) to cost a shot each.
- Jelly blocks on the table are not costly (they are pushed off like tubs); marshmallow tiers and separate stacks on
  weight pedestals are what gives a smooth one-to-three-per-shot curve.
- Real-scene searches of these small levels take 30–70 s each (alpine: 2–6 min).

Status table (lite / real = solver shots; 3★ = max(lite + 1, real)):

| L | Title | Idea | Mechanic | Goal | Shots | 3★/2★ | lite | real |
|---:|---|---|---|---|---:|---:|---:|---:|
| 61 | Sweet Welcome | small tower of sweets on candy-cane decks, tins / tub / jars around it | breather, candy products only | remove 16 of 17 | 9 | 4/6 | 3 | 3 |
| 62 | Paperweights | tower on two iron weights, a gumball jar hidden behind each, third weight as back stop | **iron weights** (first) | remove 12 (all counting) | 10 | 5/7 | 4 | 4 |
| 63 | Macaron Shelf | pink pastries between, on and behind three weights | iron weights as shelter | `remove_tagged` macaron + cupcake, 11 of 12 | 10 | 5/7 | 4 | 4 |
| 64 | Jelly Wobble | tower on jelly legs, jelly stools in front and behind | **jelly blocks** (first) | `remove_percent` 90 % = 17 of 18 | 10 | 5/7 | 4 | 4 |
| 65 | Golden Ticket | five golden sweets: three on pedestals, two lying behind | **golden candy** (first) | `remove_tagged` `golden`, 5 of 5 | 10 | 5/7 | 4 | 3 |
| 66 | Marshmallow Mountain | two hills of marshmallow bricks with jelly and sweets between, two weights as back stop | **marshmallow grip** (first) | remove 18 of 19 | 11 | 6/8 | 5 | 5 |
| 67 | Heavy Delivery | three golden sweets behind a wall of three weights with boxes on it | **granted balls** (first): heavy on shots 2 and 4 | `remove_tagged` `golden`, 3 of 3 | 10 | 6/8 | 5 | 5 |
| 68 | Candy Cane Bridge | two piers on weights, three cane spans, marshmallows under the arch; jars and a macaron stack peek from behind the weights | weights as shelter + marshmallow | remove 22 of 24 | 13 | 7/10 | 6 | 6 |
| 69 | Gumball Twins | twin towers on wooden crates with golden tops, a jar hidden behind each crate, jelly stool and small crate between | classics (wood) + jelly + golden | `remove_percent` 95 % = 21 of 22 | 13 | 7/10 | 6 | 5 |
| 70 | Sugar Factory | milestone: rack on three weights with jars in the niches, cane decks, tower on top, two weight pedestals + crate in front, two-high iron fence behind | iron rack / fence | remove 29 of 30 | 16 | 9/12 | 8 | 7 |
| 71 | Cake Guard | tower on two weights (jars behind them), macarons on side pedestals, the protected cupcake tray on a weight right in front | **protected item** (first), breather | remove 12 of 14, cake must stay | 10 | 4/6 | 3 | 4 |
| 72 | Bouncy Castle | six golden sweets on four jelly towers, on the keep and at the gate | jelly + golden | `remove_tagged` `golden`, 6 of 6 | 10 | 5/7 | 4 | 4 |
| 73 | Ice Cream Parlour | ice lollies on a cane counter with ice-cube legs, freezer stack against an iron fence | classics (ice) + iron fence | `break_ice` 11 of 12 | 12 | 6/9 | 5 | 5 |
| 74 | Wrecking Ball | wall of three weights with macarons / a jar right behind, tower on two wooden crates further back | granted balls: heavy on shots 2 and 4; iron wall | remove 10 of 12 | 12 | 6/9 | 5 | 6 |
| 75 | Popping Candy | little stacks inside a horseshoe of weights, a small crate at each end | granted balls: burst on shots 2 and 4 | remove 21 of 22 | 12 | 6/9 | 5 | 6 |
| 76 | Sugar Pyramid | two-deep pyramid of tubs, jars, marshmallows, tins and cupcakes in front of an iron fence | marshmallow + fence | `remove_percent` 95 % = 29 of 30 | 14 | 8/11 | 7 | 7 |
| 77 | Stairway | four stacks rising on a row of weights, a gumball jar behind each weight, golden candy on a jelly stool at the back | granted balls: heavy on shots 4 and 6 | remove 21 of 22 | 13 | 7/10 | 6 | 4 |
| 78 | Cage Match | iron pillars, iron gate and a weighted cane roof around jam and gumball jars | granted balls: heavy on shots 3 and 5; iron cage | remove 11 of 13 | 13 | 6/9 | 5 | 5 |
| 79 | Chimney Stacks | three chimneys on wooden crates, two small crates with tubs in front, cola bottles and orange jars between and behind | granted balls: heavy on shots 3 and 5; classics (wood, cola, orange jar) | `remove_percent` 100 % = 27 of 27 | 14 | 7/10 | 6 | 5 |
| 80 | Candy Works Finale | wall of three weights with golden sweets on it, cola / orange jar right behind, the tallest tower on three wooden crates further back | granted balls: heavy on shots 5 and 9; iron wall | remove 25 of 26 | 19 | 11/15 | 10 | 11 |

Batch log:
1. **61–65 landed.** `check_levels.sh solve` (incremental): 5 solved, merged; `status`: 65 up to date, 0 stale, 0 unsolved.
   `tests/unit/test_progression.gd` updated (`max_level == 80`, L61 / L80 → `candy_works`, L81 → `""`): the world is
   declared 61–80 in `worlds.json`, so `max_level` is 80 as soon as level 61 exists — **between batches the levels
   after the last landed one are declared but have no file** (fine for tests; do not ship an APK from a partial chapter).
   `tools/ci/run_tests.sh` on sandbox `cw_ci`: all 15 suites PASS (`test_menus.gd` needed no change).
2. **66–70 landed.** Lab batches c–i (`/tmp/cw2/lab`): bridge, twins and factory all cleared in 3–5 shots until they got
   "sticky" pieces — glass peeking from behind a single weight with an open back (one shot each), counted wooden crates
   (two hits), marshmallows. A jar *between* two weights (front and back) or behind two-high weights is practically
   unreachable (lab 70I, 74A, 79A: stuck for 5–10 shots) — not used. `zs()` on tokens that already carry `x,z` appends a
   third number that the parser ignores (draft `zs(FENCE3, -0.04)` did nothing); removed. Incremental solve: 5 solved,
   merged; `status`: 70 up to date, 0 stale, 0 unsolved. The solver's line for 67 uses both granted heavy balls.
3. **71–75 landed.** CI after batch 2 (sandbox `cw_ci`): all 15 suites PASS. Findings: the removal profile ignores
   nothing but is misleading for a **protected** level — first 71 (`13 of 14`) had profile 5 shots but the solver found no
   3★ line in 10 (real scene: 9 shots), because the last pieces sit next to the cake; `12 of 14` is 3 / 4 shots.
   First 74 (`11 of 12`): lite 6 but no real-scene line in 11 shots → `10 of 12` (lite 5, real 6). A **front wall of
   weights** is the strongest difficulty device of the chapter (the alpine bench again): 12 objects behind it take 8 shots.
   A broken lab layout (overlapping footprints) can hang `test_stability.gd` for minutes — `run.sh` now uses `timeout 60`.
   Incremental solve: 5 solved, merged; `status`: 75 up to date, 0 stale, 0 unsolved.
4. **76–80 landed.** Lab batches k–q for the finale: every rack-style finale (70's structure plus crates, cola peeks, a
   weight wall; 32–36 counting pieces) was fully cleared by shot 8 or had a piece that never comes out (niche jar behind
   the wall); the wall + tower-on-crates layout of 74, scaled up, gives the long smooth tail
   (profile 15,18,19,21,22,22,23,24,25 of 26). 78 as `remove_tagged: glass` was 4 shots for 5 of 6 and unsolvable for
   6 of 6 → count goal; `12 of 13` had no real-scene line in 11 shots → `11 of 13`. 79 at 95 % was 5 shots → 100 %
   (no iron weights in it, nothing can get stuck). Granted-ball shots were moved so that the 3★ line reaches all of them
   (78: 3, 5; 79: 3, 5; 80: first 4, 8 — see step 6). Incremental solve: 5 solved, merged; `status`: **80 up to date, 0 stale, 0 unsolved**.
5. **Final verification** (after the last edit of recipes / levels): `tools/sandbox.sh cw_ci import &&
   tools/ci/run_tests.sh /tmp/ssbox/cw_ci` → **all 15 suites PASS**; `FORCE=1 SS_BOX=cw_replay check_levels.sh replay` →
   **80 level(s) replayed, 0 skipped, 0 stale, 0 failures**; `status`: 80 up to date. Contact sheet of all 20 start poses
   (Mobile renderer, 405x720 frames, 5 columns): `docs/screenshots/gameplay/levels_61-80.png` — looked at: pastel, colourful,
   iron weights read as dark anchors; densest are 70 (40 pieces) and 75; 73 is a block of blue ice (the freezer stack is
   partly hidden behind the lolly counter).

6. **Finale re-timed.** With heavy balls on shots 4 and 8 the finale was lite 9 / real 9 (3★ 10). Same layout, other
   timings (lab ids 9820–9833, lite): 5+8 → 12, 7 only → 12, 5+9 → **10**, 6+9 / 5+10 / 4+9 / 4 only / none → no line in
   12 shots (24 of 25). Landed **5 and 9**: lite 10, real 11, 3★ 11 (level 60: 11 / 11 / 12). The spread shows that the
   25th piece (of 26) is touchy — the timing of the heavy ball is a strong and cheap difficulty lever, but a chaotic one.
   Re-solved (incremental: 1 level), merged, `status` 80 up to date. Re-run after this last edit: CI **15 / 15 suites PASS**,
   forced replay **80 replayed, 0 failures**, real-scene solve of the landed level 80: 3★ in 11; level 80 re-rendered into the sheet.

**Status: DONE.** Solver shots (lite) run 3,4,4,4,4,5,5,6,6,**8** | 3,4,5,5,5,7,6,5,6,**10**; 3★ thresholds
4,5,5,5,5,6,6,7,7,**9** | 4,5,6,6,6,8,7,6,7,**11** (alpine ended at lite 11 / 3★ 12). Goal types: 11 × `remove_count`
(71 with a protected item), 4 × `remove_percent` (90, 95, 95, 100), 4 × `remove_tagged` (pastry product ids, 3 × `golden`),
1 × `break_ice`; never three of a kind in a row. Granted balls in 7 levels (67, 74, 77, 78, 79, 80 heavy; 75 burst); every
granted shot lies inside the recorded 3★ line (80: shots 5 and 9 of 10). Wood in 69, 70, 74, 75, 79, 80 (2–5 pieces each); no `metal`-tag goal.

Not changed: physics, `data/products.json`, `data/projectile.json`, any script, levels 1–60, `tools/ci/run_tests.sh`.
Changed: `tools/gameplay/level_recipes.py` (+ `stacks()` helper and the candy blocks), `data/levels/level_61..80.json`,
`data/levels/index.json`, `data/level_plan.json`, `tests/gameplay/solutions.json`, `docs/agents/gameplay_solutions.md`,
`tests/unit/test_progression.gd`, `docs/screenshots/gameplay/levels_61-80.png`, this log.

Gaps / notes of this pass:
- **The chapter is easier than Alpine**: 16 of 20 levels are lite ≤ 6 (alpine ran 5–11), 61 opens at 3 (alpine at 6), 76–79 run
  7, 6, 5, 6 instead of climbing, the finale is lite 10 vs 11. Candy goods are light and the towers
  collapse; only iron walls, peeking glass and counted crates slow the solver. Raising it needs more wall / cage levels.
- Zero real-scene margin (real = 3★): 71 (4 = 4, the protected level), 74, 75 (6 = 6), 80 (11 = 11). 78 and 74 have two pieces of slack because one more piece had no
  real-scene line. Full clears: 62 (12 counting), 65, 67, 72 (golden: cannot get stuck, no fence), 79 (100 %, no weights).
- Jelly levels (64, 72) showed no lite / real gap (4 / 4 both); the products note expected a larger one.
- **Decision for the lead — level 71:** the protected cake has no in-scene marker and no HUD cue (the HUD shows only 0/12),
  so the lose condition is invisible to the player. Either the ui / gameplay lanes add the cue (roadmap A1), or `^` is
  dropped from the recipe and 71 is re-solved (one command). No `test_flow` case for a protected campaign level was added.
- The jitter check of the roadmap was not run. The removal profile does not model "protected" well (see batch 3).
- `70`: the two lower candy canes rest on the niche jars, not on the rack weights (`=` flag; layout warning "centre of mass
  not over its supports" is expected; stability passes, 25 s long run not done).
- Scratch files (`/tmp/cw2/…`, sandboxes `cw2_*`, `cw_land`, `cw_ci`, `cw_replay`, `cw_render`) are not in the repo.

## Harbor colour pass (2026-11-29 night, DONE)
Task (owner-approved, HANDOVER §5 item 5): harbor towers 21–40 read too brown; rebalance toward colourful products,
keep each level's identity and difficulty slot, no physics change, only existing products.

**Brownness proxy** — new tool `tools/gameplay/brown_share.py`: orthographic front view of the tower (the camera looks
down −Z), 1 cm cells, every product paints its axis-aligned front silhouette, the piece nearest to the camera wins the
cell. Families: **brown** = `wood_crate`, `wood_crate_small`, `wood_crate_long`, `shipping_box`, `cardboard_box_large`;
**ice** = `ice_*`; **colour** = everything else. Brown share = brown cells / painted cells. Target ≤ 25–30 % per level.
The proxy ignores perspective, top faces and the HUD; the contact sheet is the acceptance test.

Work mode: everything is iterated in a private copy of the tree (`/tmp/hc/work`, sandboxes `hc_*`), and a batch of
levels lands in the repo only complete (recipes + rebuilt JSON + re-recorded `solutions.json`), so the tree never holds
a stale level.

Work log (each finished step is appended here):
1. Baseline (before any edit), `python3 tools/gameplay/brown_share.py`:
```
level  brown%  ice%  colour%   pieces brown/ice/colour
   21   32.1    7.4   60.6     4/1/18  Harbor Welcome
   22   31.7    6.5   61.8     6/1/20  Peanut Rollers
   23   49.0    0.0   51.0     8/0/17  Split Cargo
   24   61.3    5.6   33.1     12/1/15  Tin Hunt
   25   45.6    0.0   54.4     7/0/15  Heavy Lift
   26   40.9    7.2   51.9     6/1/18  Marmalade Run
   27   48.9   34.6   16.6     9/12/6  Cold Storage
   28   34.9   13.7   51.4     7/2/16  The Gate
   29   48.4    0.0   51.6     8/0/15  Dockside Mix
   30   54.0    4.8   41.2     12/1/21  Harbor Master
   31   46.0   11.0   43.0     10/2/19  Tin Parade
   32   51.6    0.0   48.4     9/0/17  Cookie Stowaways
   33   25.6    0.0   74.4     5/0/26  Carnival Pyramid
   34   57.0   36.8    6.1     12/13/2  Ice Dock
   35   64.1    5.1   30.8     15/1/13  Glass Cargo
   36   32.9    4.7   62.3     10/1/22  Deep Hold
   37   53.0   11.1   35.9     9/3/16  Twin Cranes
   38   30.8    0.0   69.2     6/0/22  Three Masts
   39   48.0    9.9   42.1     9/2/20  High Tide
   40   44.6    5.4   49.9     10/2/25  Harbor Finale
```
   Before renders of 21–40 (405x720, frozen sandbox `hc_before`) kept in `/tmp/hc/before`; backups of the old level
   files, recipes and `solutions.json` in `/tmp/hc/`. Level 33 (25.6 %) is already inside the target and stays as is.

2. New recipes for 19 levels (33 untouched), written in the work copy. Levers, smallest physics impact first:
   `shipping_box` → `cracker_box` (same size / mass / friction); `cardboard_box_large` → `cookie_box` / `cereal_box:sx`
   (lying, 0.50 high) / cracker boxes; upper-storey crate legs → cracker boxes (`LEGS3_BOX`); cage posts of small crates →
   cans / tins / jam jars; a second long-crate deck → row of four cracker boxes (`BOXES_4`), four cookie packs
   (`PACKS_4`), ice slabs or an ice beam. Kept in wood: one rack (`LEGS3` + `LINTELS`) or the long-crate decks that are the
   level's idea. All 20 pass stability; draft contact sheet looked at (clearly more colourful, racks still read as wood).
3. Removal profiles (solver settings, `/tmp/hc/prof1..3`) → `required` re-calibrated where the lighter towers got easier:
   25 `count(20)` → `count(23)` (full clear, 23 objects), 30 `count(28)` → `count(35)` of 36, 34 `ice(12)` → `ice(15)`
   (all ice; two more slabs), 36 `count(27)` → `count(28)` of 34, 40 `count(34)` → `count(39)` (full clear, 39 objects).
   (First calibration only — 25 ended at `count(22)`, 36 at `count(27)`, 27 at `ice(11)`: steps 4–5; final values in the table.)
   Level 31 with ice-slab deck fell to 3 shots → deck of cracker boxes over tins caged between jam jars (4 shots).
   Level 39 with three cracker-box legs fell to 6 shots → centre leg stays wood, two tins stowed behind the rack (8 shots).

4. Lite solve of the 19 changed levels (`SOLVE_EXTRA=5`, `/tmp/hc/lite1`, `lite2`), solver shots old → new:
   21: 5→5, 22: 6→6, 23: 5→5, 24: 5→5, 25: 6→6, 26: 5→5, 27: 4→4 (with `ice(11)` of 12; `ice(12)` needs 5), 28: 6→6,
   29: 5→6, 30: 7→7, 31: 4→4, 32: 5→5, 34: 5→5, 35: 5→5, 36: 8→7 (`count(27)` of 34; `count(28)` needs 9), 37: 8→8,
   38: 7→7, 39: 8→8, 40: 8→8. Level 39 is touchy: a jar instead of the lying tin in front of the centre leg → 5 shots.
   Long stability run (25 s instead of 3.5 s, test constant patched in the sandbox only) for 21, 23–25, 27, 29–32, 34–37,
   39, 40: all PASS, nothing creeps (the towers with cracker-box legs under a loaded deck move ≤ 6.4 mm, all in the first 0.5 s).

5. Real-scene solve (`SOLVE_REAL=1 SOLVE_EXTRA=4`, beam 3, `/tmp/hc/realA`, `realB`): 21: 5, 22: 5, 23: 5, 24: 6, 26: 5,
   27: 4, 28: 6, 29: 6, 30: 7, 31: 4, 32: 4, 34: 5, 35: 4, 36: 6, 37: 6, 38: 6, 39: 7, 40: 9. Level 25 as a full clear
   (`count(23)`): lite 6, real **8** (beam 5 too) → goal lowered to `count(22)` of 23: lite 5, real 7, 3★ stays 7.
6. Stars = max(lite + 1, real) written into the recipes — changed: 29 (6, 10) → (7, 10), 31 (7, 9) → (5, 8) (the old 7 came
   from the old tower's real-scene result; lite was and is 4), 36 (9, 10) → (8, 10). Final lite solve of the 19 levels
   without `SOLVE_EXTRA` (`/tmp/hc/final`): 19 PASS, merged (`merge_solutions.py`, 19 solutions with hashes).
7. **Landed in the repo in one step** (recipes, `data/levels/level_21..40.json` — 33 byte-identical —, `level_plan.json`,
   `solutions.json`, `gameplay_solutions.md`). `check_levels.sh status`: 60 up to date, 0 stale, 0 unsolved.
   `tools/sandbox.sh gp2 import && tools/ci/run_tests.sh /tmp/ssbox/gp2`: **all 15 suites PASS** (unit, cannon, alpine,
   boardwalk, candy_works, harbor, rooftop_fair, flow, level_hashes, stability, water, integration, products, hud, menus).
   `FORCE=1 SS_BOX=gp2 check_levels.sh replay`: **60 replayed, 0 skipped, 0 stale, 0 failures**.
8. Renders: `docs/screenshots/gameplay/harbor_colour_before.png` / `harbor_colour_after.png` (levels 21–40, 405x720 frames,
   5 columns, Mobile renderer; before = frozen pre-change tree, after = final repo files in `gp2`). Looked at both:
   every tower now shows green / yellow / blue / red goods between at most one wooden rack or two–three wooden decks;
   the brownest are 39 (two long-crate decks are the level's idea) and 36 (two-deep crate hold).

**Status: DONE.** Result (brown = `brown_share.py` front-face share; pieces = brown pieces in the level; lite / real = solver shots):

| L | brown % before → after | pieces brown/ice/colour | 3★ old → new | lite old → new | real new | goal |
|---:|---|---|---|---|---|---|
| 21 | 32.1 → 23.7 | 4/1/18 → 2/1/20 | 6 → 6 | 5 → 5 | 5 | 23 of 23 |
| 22 | 31.7 → 28.0 | 6/1/20 → 4/1/22 | 7 → 7 | 6 → 6 | 5 | 27 of 27 |
| 23 | 49.0 → 22.0 | 8/0/17 → 4/0/21 | 6 → 6 | 5 → 5 | 5 | 25 of 25 |
| 24 | 61.3 → 26.6 | 12/1/15 → 5/2/20 | 6 → 6 | 5 → 5 | 6 | 13 tins |
| 25 | 45.6 → 23.7 | 7/0/15 → 4/1/18 | 7 → 7 | 6 → 5 | 7 | **22 of 23** (was 20 of 22) |
| 26 | 40.9 → 29.9 | 6/1/18 → 4/1/20 | 6 → 6 | 5 → 5 | 5 | 14 jars |
| 27 | 48.9 → 20.6 | 9/12/6 → 5/12/12 | 5 → 5 | 4 → 4 | 4 | **11 of 12 ice** (was 12 of 12) |
| 28 | 34.9 → 25.6 | 7/2/16 → 5/2/18 | 7 → 7 | 6 → 6 | 6 | 24 of 25 |
| 29 | 48.4 → 19.7 | 8/0/15 → 4/0/19 | 6 → 7 | 5 → 6 | 6 | 95 % = 22 of 23 |
| 30 | 54.0 → 21.7 | 12/1/21 → 5/1/30 | 8 → 8 | 7 → 7 | 7 | **35 of 36** (was 28 of 34) |
| 31 | 46.0 → 21.9 | 10/2/19 → 5/2/26 | 7 → 5 | 4 → 4 | 4 | 19 metal (all) |
| 32 | 51.6 → 30.1 | 9/0/17 → 5/0/22 | 6 → 6 | 5 → 5 | 4 | 14 of 15 cookies |
| 33 | 25.6 → 25.6 | 5/0/26 → 5/0/26 | 5 → 5 | 4 → 4 | 4 (old run) | unchanged level |
| 34 | 57.0 → 22.5 | 12/13/2 → 5/15/7 | 6 → 6 | 5 → 5 | 5 | **15 of 15 ice** (was 12 of 13) |
| 35 | 64.1 → 23.6 | 15/1/13 → 5/3/21 | 6 → 6 | 5 → 5 | 4 | 13 glass |
| 36 | 32.9 → 27.6 | 10/1/22 → 10/1/23 | 9 → 8 | 8 → 7 | 6 | 27 of **34** (was of 33) |
| 37 | 53.0 → 23.5 | 9/3/16 → 5/3/26 | 9 → 9 | 8 → 8 | 6 | 90 % = **31 of 34** (was 26 of 28) |
| 38 | 30.8 → 14.2 | 6/0/22 → 3/0/25 | 8 → 8 | 7 → 7 | 6 | 27 of 28 |
| 39 | 48.0 → 31.2 | 9/2/20 → 5/2/26 | 9 → 9 | 8 → 8 | 7 | 95 % = **32 of 33** (was 30 of 31) |
| 40 | 44.6 → 23.1 | 10/2/25 → 5/2/32 | 9 → 9 | 8 → 8 | 9 | **39 of 39** (was 34 of 37) |

Not changed: physics, `data/products.json`, `data/projectile.json`, any script, levels 1–20 and 41–60, level 33, shot limits,
2★ thresholds (except 31: 9 → 8). No new products used (the products lane's candy products are not in any level).

Notes / gaps of this pass:
- Over the 30 % mark on the proxy: **39 (31.2 %)** and 32 (30.1 %); 26 is at 29.9 %. Level 39 keeps both long-crate pairs
  (the crates riding on rolling tins are the level); with three cracker-box legs it would be 30.2 % but only 6 solver shots.
- Zero real-scene margin (real = 3★): 24, 25, 40. Real-scene runs of 29, 31, 36 were made before their stars changed
  (stars are not part of the physics; their real results 6 / 4 / 6 are inside the new thresholds 7 / 5 / 8).
- Difficulty moves: 29 one shot harder (3★ 6 → 7), 36 one easier (9 → 8), 31 back to 5 (was 7 only because of the old
  real-scene result). Sum of harbor 3★ thresholds 138 → 136. 21–23 are still full clears, 40 is now a full clear (39 of 39).
- Level 39 is sensitive: one front piece swapped (lying tin → jar) changed the lite result from 8 to 5 shots.
- Cracker-box legs (`LEGS3_BOX`, 0.25 kg) under a loaded long-crate deck are used in 30, 32, 34, 35, 40 and as outer legs
  in 39: they sink ≤ 6.4 mm and hold for 25 s, but have not been watched on a phone (Compatibility / other CPU).
- Colour variety is limited by the catalogue: no colourful piece longer than 0.55 m exists except ice, so a rack with
  niches still needs two long wooden crates. A colourful long product (e.g. a 1.0 m candy / biscuit box) from the products
  lane would let the remaining racks go below 20 %.
- The harbor tables further down ("Level set (harbor 21–40)", "Level design findings — harbor") describe the pre-colour
  towers and thresholds; this section and `data/level_plan.json` win. `levels_21-40.png` is the old sheet.
- The brown share is a front-view proxy (no perspective, no top faces); the contact sheets are the visual proof.
- Scratch files of this pass (`/tmp/hc/…`) are not in the repo.

## M0 foundations + level-granted balls (2026-11-29 evening, DONE)
Task: milestone M0 of `docs/research/levels_1000.md` (no new levels, no physics change) plus the owner-approved
mechanic "level-granted special balls". Baseline before any edit (sandbox `gp`): CI suite all PASS, replay 60 / 0.

Work log (each finished step is appended here):
1. **One resolver for "which levels exist"** — `LevelLoader` (`level_ids()`, `level_exists()`, `level_path()`,
   `ids_from_args()`, `world_of()`, `is_lab_id()`, `LAB_ID_MIN = 9000`) reads the new `data/levels/index.json`
   (written by `layout_tool.py build`; id, file, world). File-name rule `level_%02d.json` (two digits minimum, so
   1–60 keep their names, 100 → `level_100.json`). Ids not in the index fall back to a file probe (lab levels).
   `Gameplay.MAX_LEVEL_ID` removed. Default ranges of `test_stability.gd`, `slow_solvability.gd`,
   `removal_profile.gd` come from the index; `test_stability.gd` also checks index ⇔ files ⇔ worlds.
   UI lane (authorized): `map_page.gd`, `router.gd`, `bootstrap.gd`, `tests/ui/test_menus.gd` call
   `LevelLoader.level_exists()` instead of probing `level_%02d.json` themselves.
2. **Granted balls, game side** — `ball_sequence` in the level file (schema below), `LevelDefinition.granted_ball()`,
   fire pipeline, optional HUD call `set_next_ball(variant, granted)`; `hud.gd` + `fallback_hud.gd` show it.
   Recipes: `level(..., balls={3: "heavy"})`. Existing 60 level files and `level_plan.json` are byte-identical after a rebuild.
3. **Lab ids ≥ 9000** — `layout_tool.py`: campaign recipes must use ids < 9000, `--recipes/--out` builds must use
   ids ≥ 9000 (the old convention was ≥ 100); lab levels are never indexed and `Gameplay` never commits a reward for
   them. Repo fixtures: `tests/gameplay/levels/level_9001.json` / `level_9002.json` (recipes in
   `fixture_recipes.py` next to them); `LevelLoader` finds ids ≥ 9000 in `data/levels/` first (scratch files in a
   sandbox), then in `tests/gameplay/levels/`.
4. **World mapping** — `data/worlds.json` (ui lane) now declares `candy_works` 61–80 and `rooftop_fair` 81–100 with
   a new key `fallback_world` (boardwalk / harbor). `Gameplay._resolve_world_fallback()`: while the world's own scene
   (`environment_scene` or `scenes/world/<id>/<Id>.tscn`) is missing, the level borrows the fallback world's whole look
   (scenery, platform skin, music, camera tweak, default cannon skin); as soon as `CandyWorks.tscn` exists it is used
   with no further change. `ProgressionService.playable_worlds()` (ui lane) hides declared worlds after the last one
   that has an authored level, so the map, `max_level` (60) and the unlock chain are unchanged until `level_61.json`
   is built — then page 4 appears by itself.
5. `test_flow.gd` grew from 72 to 120 checks: world fallback (fixtures 9001 / 9002 in the real scene), `ball_sequence`
   schema, granted balls end to end, solver on the fixture (3★ in 3 shots, 66 sims). Run time ≈ 80 s without
   `--fixed-fps` (was ≈ 13 s). `CandyWorks.tscn` landed from the environment agent while this ran: fixture 9001 now
   loads it (own look), fixture 9002 (`rooftop_fair`) still exercises the fallback path (Harbor look).
6. **Content hashes** — `tests/gameplay/support/level_hash.gd` (the only implementation; Python copies, never
   computes). Every entry of `tests/gameplay/solutions.json` now has `hash` (and `sims`, back-filled from the old
   log); the file has a `physics` header with the six shared parts. Stamped by a forced full replay:
   **60 replayed, 0 failures** (with all gameplay changes of this pass). `git diff` of `solutions.json` is
   insertions only (shot floats untouched). New CI test `test_level_hashes.gd`; `slow_solutions_replay.gd`,
   `slow_solvability.gd`, `check_levels.sh` and `merge_solutions.py` are hash-aware / incremental (see below).
   Checked in a scratch sandbox: renaming a level's `title` + re-indenting the file → nothing stale; moving one
   product of level 12 by 1 mm → exactly level 12 stale (and its recorded solution really fails: 15/18 in 4 shots);
   `jam_blue` mass + 0.01, a tint change of `cola_glass` and a brand-new product → exactly the 16 levels that use `jam_blue`.
7. UI lane, map with more than three worlds: `map_page.gd` backdrop falls back to the `fallback_world` drawing,
   `menu_preview.gd` got `UI_WORLDS=all` + save preset `sixty`, `test_menus.gd` case F (five pages, level 61 current,
   Rooftop Fair locked; 110 checks). The page / dot code in `main_menu.gd` was already data-driven and is unchanged.
8. Renders (Mobile renderer, sandbox): `docs/screenshots/gameplay/granted_ball_fixture9001_candy_works.png` (fixture 9001
   in the real `CandyWorks.tscn` after shot 1 — the ammo pill shows the heavy ball granted for shot 2) and
   `map_page4_candy_works_preview.png` (`UI_WORLDS=all UI_SAVE=sixty UI_LEVELS=70 UI_NO3D=1`: page 4 of 5, five dots,
   level 61 current; drawn backdrop borrowed from the boardwalk because Candy Works has no drawn one).
9. Review fixes: (a) **a save that finished level 60 must get level 61 when it ships** — the stored
   `highest_unlocked_level` is clamped to the last level (60), so `ProgressionService.highest_unlocked()` now treats a
   completed "highest unlocked" level as unlocking its successor (`apply_win` reads the old value before marking the
   level completed); new unit test `test_save_that_finished_the_old_last_level_gets_the_new_world`. (b) The rewritten
   merge path of `merge_solutions.py` was run on a sandbox copy with freshly solved levels 1 and 2: 60 entries, header
   intact, `solutions.json` byte-identical to the repo's (the solver found the same lines).
10. **Final verification** (sandbox `gp`, after the last edit): `tools/ci/run_tests.sh /tmp/ssbox/gp` → **all 14 suites
   PASS** (unit, cannon, alpine, boardwalk, candy_works, harbor, flow, level_hashes, stability, water, integration,
   products, hud, menus); forced full replay `slow_solutions_replay.gd` → **60 replayed, 0 skipped, 0 stale,
   0 failures**. (One earlier run had `tests/environment/test_candy_works.gd` red on `has Scenery/Foliage` while the
   environment agent was still writing its scene; it passed in the runs before and after.) `layout_tool.py build` leaves
   `data/levels/level_*.json` and `data/level_plan.json` byte-identical; `solutions.json` diff = 132 insertions, 0 deletions.
   `check_levels.sh` modes exercised: `status`, `replay` (forced and incremental), `solve` (incremental: "0 of 60
   need a new proof"), `solve 0 9001` (fixture: 3★ in 3 shots). `profile` / `both` were not re-run after the rewrite.

**Status: DONE.** Not changed: physics, `data/projectile.json`, the 60 level files, `CONTRACTS.md`, `tools/ci/run_tests.sh`,
`export_presets.cfg`, anything under `scenes/world`, `tools/environment`, `assets/environment`.

UI-lane files touched (authorized by the lead for this task): `scripts/ui/map_page.gd`, `scripts/ui/map_backdrop.gd`,
`scripts/ui/hud.gd`, `scripts/ui/bootstrap.gd`, `scripts/ui/menu_preview.gd`, `scripts/autoload/router.gd`,
`scripts/meta/progression_service.gd`, `data/worlds.json`, `i18n/strings.csv`, `tests/ui/test_hud.gd`,
`tests/ui/test_menus.gd`, `tests/unit/test_data.gd`, `tests/unit/test_progression.gd`.

New files of this pass (all already in the lead's WIP checkpoint c266053; only this log changed after it): `data/levels/index.json`,
`tests/gameplay/levels/` (`level_9001.json`, `level_9002.json`, `fixture_recipes.py`),
`tests/gameplay/support/level_hash.gd`, `tests/gameplay/test_level_hashes.gd`, `tools/gameplay/level_hashes.gd`,
`docs/screenshots/gameplay/granted_ball_fixture9001_candy_works.png`, `…/map_page4_candy_works_preview.png`.

Gaps / follow-ups of this pass:
- **Worlds 4–5 are declared but hidden** until their first level exists: today `Profile.get_world_of_level(61)` is `""`
  and `get_max_level()` is 60. When `level_61.json` lands, `tests/unit/test_progression.gd` (`max_level == 60`,
  `L61 → ""`) and `tests/ui/test_menus.gd` case A/D expectations about the last page flip and need updating.
- **The hash guard is live in CI now, before the physics freeze**: another lane that edits a product's physics keys,
  `data/projectile.json`, the cannon pivot / platform collider or one of the nine hashed scripts turns CI red until
  `tools/gameplay/check_levels.sh replay` is run (and `solve` + merge for levels that no longer win).
- M0 items **not** done here (outside the task): determinism experiment on a GitHub runner, lite / real parity
  experiment, generator v0, novelty thresholds, level packs. The physics-freeze note in `DECISIONS.md` waits for the phone test.
- `test_level_hashes.gd` is strict on purpose. It has only run in this container; the hash contains nothing
  machine-specific by design (rounded numbers, engine version string, file text), but the first CI run is the proof.
- No campaign level uses `ball_sequence` yet (only fixture 9001), so the mechanic has not been play-tested and the
  ammo-pill icon is the only cue (no text, no animation on the cannon). The booster picker stays usable on a granted
  shot although the selection then waits for the next shot — may want a hint in the UI lane.
- `candy_works` / `rooftop_fair` have no platform skin, music or drawn map backdrop of their own: the platform and
  audio code fall back to boardwalk, the map backdrop to the `fallback_world` drawing (cannon / ui lanes).
- `data/level_01.json` (legacy, repo root of `data/`) is still unused; the loader's legacy path is kept.
- `tools/products/measure_crate_impulse.gd` (products lane) still has its own level range.
- `test_flow.gd` now takes ≈ 80 s on CI (real-time physics; the new cases wait for five missed shots and run a small solver).

### Schema decisions of this pass (CONTRACTS-style; the lead may copy them into CONTRACTS.md)
```jsonc
// data/levels/level_XX.json — new optional key
"ball_sequence": {"3": "heavy", "5": "burst"}   // canonical: object, key = shot number (1 = first shot of the attempt)
"ball_sequence": ["normal", "normal", "heavy"]  // also accepted: list, entry i = shot i + 1; "normal" / "" / null = ordinary ball
```
- Variants: `heavy` | `burst` | `bounce` (`ProjectileFactory.VARIANTS`, physics in `data/projectile.json`; unchanged).
- Shot numbers are **absolute** and must be ≤ `base_shots`: workshop bonus shots come after the base shots and never
  shift the sequence. Unknown variant, shot < 1 or > `base_shots`, a non-numeric key or a wrong type is a **load error**.
- On a granted shot the level's ball is fired **free**: `Profile.consume_booster` is not called, the inventory is not
  read (works with no profile at all, as in lite sims). If the player has a booster selected, it is neither used nor
  spent on that shot and stays selected for the next shot without a granted ball.
- Game API: `LevelDefinition.ball_sequence` (`{int shot: String}`), `LevelDefinition.granted_ball(shot) -> String`,
  `Gameplay.granted_ball_for_next_shot() -> String` (from `shots_used + 1`; snapshots already carry `shots_used`, so
  the solver, the replay and the removal profile need no special case and solutions stay plain aim points).
- HUD (optional, called `has_method`-guarded after `setup`, after every shot and after `apply_snapshot`):
  `func set_next_ball(variant: String, granted: bool) -> void` — `GameHUD` swaps the ammo pill's ball icon to
  `booster_<variant>.svg` (node `AmmoIcon`), `get_next_ball()` for tests; `FallbackHUD` prints H / B / J.
- Recipes: `level(..., balls={3: "heavy"})` or a list; `layout_tool.py` validates it and writes the object form into the
  level file and into `level_plan.json` (key present only when the level grants something, so 1–60 are unchanged).

```jsonc
// data/levels/index.json — written by `layout_tool.py build`; the list of campaign levels
{"schema_version": 1, "lab_id_min": 9000, "level_count": 60, "levels": [
 {"id": 1, "file": "level_01.json", "world": "boardwalk"}, ...]}
```
- File names stay `level_%02d.json` (two digits minimum: `level_61.json`, `level_100.json`, `level_1000.json`); the index
  is authoritative, the name rule is the fallback for ids that are not indexed. `export_presets.cfg` already ships
  `data/levels/*.json`, so the index is in the APK. `level_plan.json` (design summary) is unchanged and still written.
- Everybody asks `LevelLoader`: `level_exists(id)`, `level_ids()`, `max_level_id()`, `world_of(id)`, `level_path(id)`,
  `ids_from_args(args)`, `is_lab_id(id)`. `test_stability.gd` fails when the index and the files disagree.
- **Lab / fixture ids ≥ 9000** (`LevelLoader.LAB_ID_MIN`, `layout_tool.LAB_ID_MIN`): never indexed, never rewarded,
  resolved by file name in `data/levels/` (scratch levels in a sandbox) then `tests/gameplay/levels/` (repo fixtures).

```jsonc
// data/worlds.json — new optional key per world (ui lane owns the file)
"fallback_world": "boardwalk"   // whose look to borrow while this world's `environment_scene` does not exist
```
- Declared now: `candy_works` 61–80 (fallback boardwalk, scene `res://scenes/world/candy_works/CandyWorks.tscn`),
  `rooftop_fair` 81–100 (fallback harbor, scene `res://scenes/world/rooftop_fair/RooftopFair.tscn`), with `name_key`s
  `WORLD_CANDY_WORKS` / `WORLD_ROOFTOP_FAIR`, palettes, `music` / `platform_skin` = the world id (the audio and
  platform code fall back to boardwalk for ids they do not know — cannon lane, not changed).
- A world is **playable** (map page, `Profile.get_max_level()`, unlock chain) only up to the last world that has an
  authored level: `ProgressionService.playable_worlds()`. `ProgressionService.include_unbuilt_worlds` (static, previews
  and tests) switches the filter off.

```jsonc
// tests/gameplay/solutions.json
{"note": "...", "hash_note": "...",
 "physics": {"hash": "5682a1505195837b", "parts": {"cannon": "pivot 0.0000,0.7350,3.6000 barrel 0.6200 speed 15.0000 gravity 9.8000",
             "code": "…", "engine": "4.6.0.stable", "platform": "…", "project": "…", "projectile": "…"}},
 "solutions": [{"level": 1, "stars": 3, "shots_used": 2, "removed": 10, "required": 9, "sims": 140,
                "hash": "5cdfcc1a1ede9c6c", "shots": [[x, y, z], ...]}, ...]}
```
- `hash` = first 16 hex digits of sha256 over three parts: **level** (the level file without `title`, `design`,
  `layout_status`, in a canonical form that ignores key order, whitespace and int / float spelling), **products**
  (per product id the level uses: `dimensions, collider, collider_radius, collider_height, material, mass, friction,
  bounce, break_impulse, damage_mode, tags`), **physics** (shared): `data/projectile.json`; the `physics/3d/*`,
  `physics/jolt_physics_3d/*` and tick-rate project settings; launch pivot / barrel length / launch speed / gravity as a
  lite `Gameplay` really uses them (so a change of `Cannon.tscn` shows up); the collision shapes of the real
  `Platform.tscn`; the Godot version; the text of nine gameplay scripts (`product_body`, `projectile`,
  `projectile_factory`, `tower_builder`, `ballistics`, `aim_controller`, `goal_tracker`, `game_flow`, `destruction_service`).
- **Not covered**: `gameplay.gd` (changes for flow / HUD reasons; a forced replay covers it), `water_service.gd`
  (not in lite), `level_loader.gd`, `star_evaluator.gd`, `scripts/core/arena.gd` (lead; table radius / kill height), the Jolt build beyond the engine version string, the CPU family.
- **This is the physics-freeze guard**: `tests/gameplay/test_level_hashes.gd` runs in CI (≈ 1 s) and fails when any
  campaign level has no solution or a stale hash, naming the levels and the physics parts that moved. Even a comment
  edit in one of the nine scripts trips it — the fix is one command (`check_levels.sh replay`, ≈ 40 s for 60 levels).
- Workflow after any change: `SS_BOX=<box> tools/gameplay/check_levels.sh status` (what is stale) → `… replay`
  (replays only the stale levels, stamps the ones that still win 3★) → `… solve` (no ids: replays, then solves only what
  is still stale / unsolved) → `merge_solutions.py` (merges only the levels just solved; refuses anything that is not a
  3★ lite solution). `FORCE=1` or explicit ids override the hashes. `slow_solutions_replay.gd` without arguments
  (= `RUN_SLOW=1`) still replays **everything**; `-- changed` is the incremental mode.

## Breakable-crate + lower-pivot pass (2026-11-29, DONE — superseded only where the M0 section says so)
Trigger: wooden crates became breakable (`crumble`, break_impulse 4.5 / 5.0 / 6.0: a normal ball cracks, the second hit
breaks, a heavy ball breaks at once), `max_contacts_reported` 8 → 24, water past the deck edge in the real scenes.
Owner decision: re-solve all 60, new 3★ thresholds, rebuild levels that became trivial (1–2 solver shots; the opening
tutorial levels may stay easy). Policy: **3★ = lite solver shots + 1 and ≥ real-scene solver shots**.

Statements further down that are no longer true: "two-deep crate plinth is practically immovable (≈ 3 shots per
crate)" (crates now break in two hits), "threshold − 1 everywhere", and the old thresholds in the level-set tables.

Work log (steps, each finished step is appended here):
1. Lite solve of all 60 with the OLD levels, `SOLVE_EXTRA=8` (≈ 17 min, JOBS=3; results `/tmp/gp/lite1`, not merged). Stability 60/60.
   All solved. `level: old solver shots → new solver shots` (lite): 1:2→2, 2:2→2, 3:2→2, 4:3→3, 5:3→3, 6:3→3, 7:4→4, 8:4→4, 9:4→3, 10:5→5, 11:3→3, 12:3→3, 13:4→4, 14:4→4, 15:4→4, 16:5→5, 17:5→5, 18:5→5, 19:5→5, 20:6→6, 21:5→4, 22:5→6, 23:5→5, 24:5→5, 25:6→5, 26:5→5, 27:4→4, 28:6→5, 29:6→5, 30:7→7, 31:4→4, 32:5→5, 33:5→5, 34:5→5, 35:6→6, 36:6→5, 37:7→7, 38:8→8, 39:8→8, 40:9→8, 41:6→6, 42:6→5, 43:6→6, 44:5→5, 45:6→6, 46:7→7, 47:6→6, 48:8→4, 49:5→5, 50:10→6, 51:8→8, 52:6→6, 53:8→8, 54:8→8, 55:8→7, 56:9→9, 57:7→5, 58:7→7, 59:10→9, 60:11→10.
   No level fell to 1–2 shots except the tutorial 1–3 (2 shots before and now). Biggest drops: 48 (8 → 4), 50 (9/10 → 6),
   57 (6 → 5), 9 (4 → 3), 21 (5 → 4), 59/60 (10/11 → 9/10). Candidates for a rebuild (curve dips): 48, 50.
2. Real-scene solve started, then **stopped after 6 levels** (real: 1–3 = 2 shots, 4 = 2, 5 = 3, 6 = 2): the lead
   announced that the cannon's launch pivot drops from y 0.985 to **0.735** (option A of
   `docs/requests/cannon-to-gameplay.md`), which changes every trajectory. Step 1's numbers are therefore only a
   guide (old pivot).
3. `data/projectile.json` → `launch.pivot = [0, 0.735, 3.6]` (done). `Gameplay._check_cannon_geometry()` takes the pivot
   from the real `Cannon.tscn` nodes (lite mode too), so until the cannon agent's change is in the tree the solver
   would still shoot from 0.985. Provisional runs therefore use `/tmp/gp/run.sh` (scratch copy of `check_levels.sh`
   with `PATCH=1`: seds the pivot to 0.735 in the *sandbox copy* of `Cannon.tscn` / `toy_cannon.gd`; repo untouched).
   **Final solve / thresholds / solutions.json only after the cannon change has landed** (lead will say so).
4. Lite solve, new pivot, all 60 (`/tmp/gp/lite2`; the patched sandbox scene was byte-identical to the cannon change
   that landed in commit 12f321c). Solver shots: 1–3: 2; 4,5: 3; 6: **2**; 7,8: 5; 9: 3; 10: 5; 11: 3; 12: 4; 13: 3;
   14,15: 4; 16–19: 5; 20: 6; 21: 5; 22: 6; 23: **3**; 24: 5; 25: 6; 26: 5; 27: 4; 28: 6; 29: 5; 30: 7; 31: 4; 32: 5; 33: 4;
   34: 5; 35: 5; 36: 8; 37: 8; 38: 7; 39: 8; 40: 8; 41: 6; 42: 6; 43: 7; 44: 5; 45: 7; 46: 6; 47: 8; 48: 5; 49: 4; 50: 9;
   51: 7; 52: 4; 53: 9; **54: unsolved (18/19 in 17 shots)**; 55: 5; **56: unsolved (34/35 in 18)**; 57: 6; 58: 8; 59: 9; 60: 11.
5. Why 54 / 56 failed: the greedy search ranks by removed count, and the first hit on a crate only cracks it (removes
   nothing), so crates were never finished. **Solver fix** (`tests/gameplay/support/solver.gd::_score`): tie-break
   bonus for a cracked wooden crate (+3) and for a broken non-counting (shield) crate (+6). With it 54 → 9 shots,
   56 → 9 shots, 23 → 3 shots (unchanged).
6. Lite solve of all 60 with the fixed solver (`/tmp/gp/lite3`), solver shots: 1–3: 2; 4,5: 3; 6: 2; 7,8: 5; 9: 3; 10: 5;
   11: 3; 12: 4; 13: 3; 14,15: 4; 16–19: 5; 20: 6; 21: 5; 22: 6; 23: 3; 24: 5; 25: 6; 26: 5; 27: 4; 28: 6; 29: 5; 30: 7;
   31: 4; 32: 5; 33: 4; 34: 5; 35: 5; 36: 8; 37: 8; 38: 7; 39: 8; 40: 8; 41: 6; 42: 6; 43: 7; 44: 5; 45: 7; 46: 6; 47: 8;
   48: 6; 49: 4; 50: 6; 51: 7; 52: 4; 53: 10; 54: 9; 55: 6; 56: 9; 57: 4; 58: 10; 59: 9; 60: 11.
7. **Rebuilds** (recipes edited, JSON rebuilt; lab variants solved first in box `gp_lab`, ids 1xx from `/tmp/gp/lab.py`).
   Cut-off: levels 1–3 are the tutorial (2 solver shots, kept). Trivial: 6 (2 shots), 23 (3 shots in the harbor);
   curve dips: 9, 13, 49, 50 (milestone at 6), 52, 57.
   | L | change | lite before → after |
   |---|---|---|
   | 6 | `count(16)` → `count(17)` | 2 → 3 |
   | 9 | all 6 red jars instead of 5 | 3 → 4 |
   | 13 | `count(21)` → `count(22)` | 3 → 4 |
   | 23 | `count(23)` → `count(25)` (full clear) | 3 → 5 |
   | 49 | + 2 cookie boxes standing behind the rack, `tagged(13)` | 4 → 6 |
   | 50 | the two milk cartons at the back became small crates, `count(33)` (full clear) | 6 → 9 |
   | 52 | + 2 ice pillars behind the glacier, `ice(20)` | 4 → 7 |
   | 57 | + 2 juice cartons behind the car, `tagged(19)` (all drinks) | 4 → 6 |
   Crates now cost ≈ 1 shot each once the collapse has cracked them (profile of 6, 13, 23: one crate per shot in the tail).
8. Real-scene results so far (`SOLVE_REAL=1 SOLVE_EXTRA=4`; `/tmp/gp/real3` unchanged levels, `/tmp/gp/real4` rebuilt):
   1–3: 2; 4,5: 3; 6: 4; 7: 3; 8: 5; 9: 4; 10: 5; 11: 3; 12: 4; 13: 5; 14: 6; 15: 4; 16: 4; 17–19: 5; 20: 6; 21: 4; 22: 5;
   23: 6; 24: 5; 25: 6; 26: 5; 27: 4; 28: 6; 29: 5; 30: 7; 31: **9** (lite 4); 32: 5; 33: 4; 34: 4; 35: 6; 36: 7; 37: 8;
   38: 6; 39: 8; 49: 6; 50: 7; 52: 6; 57: 7. The first background job hit its 30-min limit at level 39; the remaining 17
   (40–48, 51, 53–56, 58–60) were restarted and finished: 40: 8; 41: 7; 42: 5; 43: 5; 44: 4; 45: 7; 46: 6; 47: 6; 48: 5;
   51: 6; 53: 9; 54: 9; 55: 5; 56: 9; 58: 7; 59: 11; 60: 11.
9. `DestructionService.dent()` now calls `VFXPool.spawn_crack(material, pos, tint)` on the first crumble stage
   (request at the bottom of `docs/requests/cannon-to-gameplay.md`; cosmetic only, not active in lite).
   **Not done, logged only:** the same request notes that products can hang in the air > 1 s when a *sleeping* support is
   shattered without a ball (review tool); waking the neighbours of a destroyed body would change the physics behind all
   60 proofs, so it needs its own re-solve pass.
10. Thresholds written into the recipe `stars` (`/tmp/gp/apply.py`: 3★ = max(lite + 1, real)), JSON rebuilt.
    Level 31: the beam-3 real-scene search needed 9 shots (lite 4); a beam-5 real search (`SOLVE_BEAM=5`) found 7 →
    3★ 7 / 2★ 9 (was 5 / 8). 2★ thresholds and base shots are otherwise unchanged.
11. Final lite run of all 60 without `SOLVE_EXTRA` (`/tmp/gp/final`): **60 PASS**, stability 60/60. Merged into
    `tests/gameplay/solutions.json` + `docs/agents/gameplay_solutions.md`. `slow_solutions_replay.gd`: **60 levels,
    0 failures**. `tools/ci/run_tests.sh /tmp/ssbox/gameplay`: all 12 suites PASS (unit, cannon, 3 × environment,
    flow, stability, water, integration, products, hud, menus).

12. After the `spawn_crack` edit: real-scene re-check of 6, 13, 23, 57 at the final thresholds (no `SOLVE_EXTRA`) — 4 PASS
    with the same shot counts (4, 5, 6, 7). Level 31's solver output regenerated at the final threshold; replay re-run: 60 / 0.
    Rebuild kinds: 6, 9, 13, 23 = goal only (`required`); 49, 50, 52, 57 = layout + goal. 21–23 are now three full clears in a row.

**Result (final).** lite = `slow_solvability.gd` shots, real = same search with `SOLVE_REAL=1` (beam 3 unless noted).

| L | old 3★ | new 3★ | lite | real | 2★ / shots | rebuilt |
|---:|---:|---:|---:|---:|---|---|
| 1 | 2 | 3 | 2 | 2 | 4 / 6 |  |
| 2 | 3 | 3 | 2 | 2 | 5 / 7 |  |
| 3 | 3 | 3 | 2 | 2 | 5 / 7 |  |
| 4 | 4 | 4 | 3 | 3 | 6 / 8 |  |
| 5 | 4 | 4 | 3 | 3 | 6 / 8 |  |
| 6 | 4 | 4 | 3 | 4 | 6 / 9 | yes |
| 7 | 5 | 6 | 5 | 3 | 7 / 9 |  |
| 8 | 5 | 6 | 5 | 5 | 8 / 10 |  |
| 9 | 5 | 5 | 4 | 4 | 8 / 10 | yes |
| 10 | 6 | 6 | 5 | 5 | 9 / 12 |  |
| 11 | 4 | 4 | 3 | 3 | 6 / 9 |  |
| 12 | 4 | 5 | 4 | 4 | 7 / 10 |  |
| 13 | 5 | 5 | 4 | 5 | 8 / 11 | yes |
| 14 | 5 | 6 | 4 | 6 | 8 / 11 |  |
| 15 | 5 | 5 | 4 | 4 | 8 / 12 |  |
| 16 | 6 | 6 | 5 | 4 | 9 / 12 |  |
| 17 | 6 | 6 | 5 | 5 | 9 / 12 |  |
| 18 | 6 | 6 | 5 | 5 | 9 / 13 |  |
| 19 | 6 | 6 | 5 | 5 | 9 / 13 |  |
| 20 | 7 | 7 | 6 | 6 | 10 / 14 |  |
| 21 | 6 | 6 | 5 | 4 | 9 / 13 |  |
| 22 | 6 | 7 | 6 | 5 | 9 / 13 |  |
| 23 | 6 | 6 | 5 | 6 | 9 / 13 | yes |
| 24 | 6 | 6 | 5 | 5 | 9 / 13 |  |
| 25 | 7 | 7 | 6 | 6 | 10 / 14 |  |
| 26 | 6 | 6 | 5 | 5 | 9 / 13 |  |
| 27 | 5 | 5 | 4 | 4 | 8 / 12 |  |
| 28 | 7 | 7 | 6 | 6 | 10 / 14 |  |
| 29 | 7 | 6 | 5 | 5 | 10 / 14 |  |
| 30 | 8 | 8 | 7 | 7 | 12 / 16 |  |
| 31 | 5 | 7 | 4 | 7 (beam 5; beam 3: 9) | 9 / 12 |  |
| 32 | 6 | 6 | 5 | 5 | 9 / 13 |  |
| 33 | 6 | 5 | 4 | 4 | 9 / 13 |  |
| 34 | 6 | 6 | 5 | 4 | 9 / 13 |  |
| 35 | 7 | 6 | 5 | 6 | 10 / 14 |  |
| 36 | 7 | 9 | 8 | 7 | 10 / 14 |  |
| 37 | 8 | 9 | 8 | 8 | 12 / 16 |  |
| 38 | 9 | 8 | 7 | 6 | 13 / 17 |  |
| 39 | 9 | 9 | 8 | 8 | 13 / 17 |  |
| 40 | 10 | 9 | 8 | 8 | 14 / 18 |  |
| 41 | 7 | 7 | 6 | 7 | 10 / 14 |  |
| 42 | 7 | 7 | 6 | 5 | 10 / 14 |  |
| 43 | 7 | 8 | 7 | 5 | 10 / 14 |  |
| 44 | 6 | 6 | 5 | 4 | 9 / 13 |  |
| 45 | 7 | 8 | 7 | 7 | 10 / 14 |  |
| 46 | 8 | 7 | 6 | 6 | 12 / 16 |  |
| 47 | 7 | 9 | 8 | 6 | 10 / 14 |  |
| 48 | 9 | 7 | 6 | 5 | 13 / 17 |  |
| 49 | 6 | 7 | 6 | 6 | 9 / 13 | yes |
| 50 | 11 | 10 | 9 | 7 | 15 / 19 | yes |
| 51 | 9 | 8 | 7 | 6 | 13 / 17 |  |
| 52 | 7 | 8 | 7 | 6 | 10 / 14 | yes |
| 53 | 9 | 11 | 10 | 9 | 13 / 17 |  |
| 54 | 9 | 10 | 9 | 9 | 13 / 17 |  |
| 55 | 9 | 7 | 6 | 5 | 13 / 17 |  |
| 56 | 10 | 10 | 9 | 9 | 14 / 18 |  |
| 57 | 8 | 7 | 6 | 7 | 12 / 16 | yes |
| 58 | 8 | 11 | 10 | 7 | 12 / 16 |  |
| 59 | 11 | 11 | 9 | 11 | 15 / 19 |  |
| 60 | 12 | 12 | 11 | 11 | 16 / 20 |  |

Notes / gaps of this pass:
- Zero real-scene margin (real = 3★): 6, 13, 14, 23, 35, 41, 57, 59 (and 31 with beam 5). Level 14, 31 and 59 are where
  the real-scene search needed 2+ more shots than lite; 7, 43, 47, 50, 58 are the opposite (real 2–3 fewer).
- Level 1 now follows the uniform rule (3★ 3, was 2 = solver).
- Easy spots left on purpose: 1–3 (tutorial, 2 shots), 11 (first ice goal, 3), 27 / 33 (4). 31 has a loose 3★ (lite 4,
  3★ 7) because of the real-scene result.
- The solver's `_score` now rewards cracked / broken crates (see step 5) — keep it when adding levels.
- Lower pivot (0.735, below the table top 0.80): shots at pieces lying flat on the table arrive on a rising arc and can
  clip the rim; `aim.min_y` (0.35) was left as is. Not play-tested by a human.
- Old sections below still describe the pre-crate thresholds and "immovable plinths"; this section wins.
- Scratch tools used (`/tmp/gp/run.sh`, `apply.py`, `lab.py`) are not in the repo; `check_levels.sh` does the same
  without the sandbox pivot patch (no longer needed).

## What changed in the alpine pass (levels 41–60)
1. **Levels 41–60** (`tools/gameplay/level_recipes.py`, section "ALPINE 41-60" → `data/levels/level_41..60.json`,
   `data/level_plan.json` with 60 levels / worlds `boardwalk`, `harbor`, `alpine`). Levels 1–40 and their recorded
   solutions are byte-for-byte unchanged. New recipe helpers: `zs(row, z)` / `rows(z, layers)` (write a tower at z = 0,
   place it at any depth), `masts([(x, z, [bottom → top]), …])` (separate stacks of different heights) and the blocks
   `BENCH`, `SLEEPERS`, `TALL5`, `TALL4`, `CANS5`, `JARS4`, `CARTONS4`, `COOKIES3`.
2. **Less wood, more ice, more colour** (the harbor gap #2): 76 wooden pieces in 581 objects (13 %, harbor 135 / 560 =
   24 %), 191 ice pieces (33 %, harbor 8 %); the front-facing wood area per level is 0.4–2.0 m² (harbor 0.7–3.5 m²).
   Five levels have only one or two wooden pieces (42, 47, 52, 55: the bench; 54: bench + counter).
3. **`tests/gameplay/test_flow.gd`**: the world-selection part also covers level 41 (world `alpine`, environment with
   fallback, deck collider, platform skin, music) — 72 checks now.
4. **Dev render**: `debug_fire` accepts a sequence `SS_TARGET="x,y,z;x,y,z"` and fires each next shot as soon as the
   previous one has resolved (the solver's rule), so a render can show the state after the first *n* solver shots.
   Nothing else in `scripts/gameplay/` changed.
5. **Real-scene cross-check** (`SOLVE_REAL=1` in `slow_solvability.gd`): the same beam search with the real scenery,
   VFX and debris instead of lite mode. The extra physics bodies change Jolt's contact ordering, so chaotic collapses
   come out differently (measured: the first two recorded shots of level 60 remove 2 + 24 objects in lite and 2 + 2 in
   the real scene; single "avalanche" shots differ by 0–3 objects). The greedy search therefore needs a different
   number of shots: real − lite = +1, −1, 0, +1, −1, 0, 0, −2, +1, +1 | 0, −1, +1, −1, −1, −2, +2, 0, 0, 0 for 41–60.
   Policy for the alpine world: **3★ threshold = lite solver + 1 and ≥ the real-scene solver.** Two levels had to
   change for that: 41 (first version: full clear, lite 6 / real 8 → rebuilt with luggage crates, 24 of 26, lite 6 /
   real 7) and 57 (17 of 17: lite 8 / real 11 → 16 of 17: lite 6 / real 8, threshold 8).
6. No change to the solver's search, the stability test or the solutions format. Levels 1–40 were **not** cross-checked
   in the real scene (their thresholds are lite solver + 1 as before).

## What changed in the harbor pass (levels 21–40)
1. **Levels 21–40** (`tools/gameplay/level_recipes.py` → `data/levels/level_21..40.json`, `data/level_plan.json` with
   40 levels / worlds `boardwalk`, `harbor`). New reusable blocks: `LEGS3` + `LINTELS` (wide crate rack with two
   niches), `SMALL3` (cage row), `ROLLERS_3/6` (tins lying on their side), `WIDE_JARS_BOXES`, `JARS_COOKIE`, …
2. **World selection** was already wired in `gameplay.gd` (`world_info` from `data/worlds.json` → `environment_scene`
   with fallback to `res://scenes/world/<world>/<World>.tscn`, then Boardwalk; `Platform.set_skin(platform_skin)`;
   `AudioService.play_music(music)`). Nothing had to change; it is now *tested* (`test_flow.gd`, levels 1 and 21,
   non-lite, real `Harbor.tscn`: environment path, deck collider, platform skin `harbor`, requested music `harbor`).
3. **`tests/gameplay/test_flow.gd`** (CI, ≈ 15 s): cancel keeps ammo; pause freezes ball, state clock and ammo, blocks
   shooting, resume continues the same flight; the last shot wins (victory is judged before "out of ammo"); the last
   shot loses without a commit; reward committed exactly once (also when the verdict code is re-run); retry calls the
   Router once, re-enables physics after a paused retry and the reloaded level starts from scratch; world selection.
4. **Tooling**: `check_levels.sh` takes `SS_BOX` / `SS_OUT` / `JOBS` (long searches run in their own sandbox, so a
   later sync cannot swap level files under a running search); `contact_sheet.sh`; `merge_solutions.py` drops Godot's
   "resources still in use at exit" line from the raw log.

## What changed in the boardwalk pass (levels 1–20)
1. **Debris warning** (`products-to-gameplay.md` #1): `destruction_service.gd::_spawn_debris` clears `mi.owner` before
   re-parenting a piece → no more "will make owner … inconsistent" lines.
2. **Framing** (`camera_rig.gd::compute_framing`): camera at `Arena.CAMERA_POS + (0, 0.45, 0.5)` (inside the ±0.5 m
   envelope), looking down ≈ 9°, vertical FOV 48.5° on 9:16 (+2.5°). On 9:16 the table is ≈ 60 % of the screen width,
   the cannon carriage ≈ 45 % (clear of the ammo pill), the cannon top sits at ≈ 70–74 % of the height and the tallest
   allowed tower (top y = 4.10) ends under the HUD pills. Tall phones widen the lens (`pow(k, 0.7)`, 19.5:9 → ≈ 55°)
   and push the tower top down to 15 % (notch + HUD); tablets come in 4 %. Short towers get a 5 % tighter lens.
   The old "move closer for short towers" logic is gone (it made the cannon fill 65 % of the width).
3. **Levels 1–3 reworked, 4–20 authored** (`tools/gameplay/level_recipes.py` → `data/levels/level_01..20.json`,
   `data/level_plan.json`).
4. **Tooling**: removal profile, parallel check script, lab options for the layout tool, exact solution log + replay.

## Level set (boardwalk 1–20)
`objects / goal / shots / 3★ / 2★ / solver shots` — full table with aim points: `docs/agents/gameplay_solutions.md`.

| L | Title | Mechanic | Obj | Goal | Shots | 3★/2★ | Solver |
|---:|---|---|---:|---|---:|---:|---:|
| 1 | First Stack | squat 3-box base, easy support | 12 | remove 9 | 6 | 2/4 | 2 |
| 2 | Double Trouble | two legs + bridged tiers | 14 | remove 12 | 7 | 3/5 | 2 |
| 3 | Rolling Cans | ice beams riding on lying cans (rollers) | 16 | remove 12 | 7 | 3/5 | 2 |
| 4 | Heavy Heart | heavy crate column in the centre | 18 | remove 15 | 8 | 4/6 | 3 |
| 5 | Cardboard Bridge | cookie-pack bridges between crate pillars | 20 | remove 16 | 8 | 4/6 | 3 |
| 6 | Thin Ice | upper storeys on two cracked ice pillars | 20 | remove 16 | 9 | 4/6 | 3 |
| 7 | Tipping Point | weight shift: tower balanced on one ice cube | 23 | remove 18 | 9 | 5/7 | 4 |
| 8 | Linked Up | two crate towers linked by beams | 24 | remove 20 | 10 | 5/8 | 4 |
| 9 | Red Jar Hunt | `remove_tagged` jam_red, jars in crate niches | 25 | 5 of 6 red jars | 10 | 5/8 | 4 |
| 10 | The Big One | milestone: tall tower, two-storey crate base | 28 | remove 24 | 12 | 6/9 | 5 |
| 11 | Ice Works | `break_ice` — tower ice + loose ice blocks | 25 | clear 9 ice | 9 | 4/6 | 3 |
| 12 | Frozen Bridge | `break_ice` — ice bridge, pillars, loose ice | 32 | clear 18 ice | 10 | 4/7 | 3 |
| 13 | Triple Stack | three separate columns, one top beam | 24 | remove 21 | 11 | 5/8 | 4 |
| 14 | Roller Deck | two roller decks over a plinth | 24 | remove 20 | 11 | 5/8 | 4 |
| 15 | Crate Fortress | 3×2 plinth, loose crate row, two-deep cans | 30 | remove 24 | 12 | 5/8 | 4 |
| 16 | Blue Hunt | `remove_tagged` soda_blue + jam_blue | 27 | all 10 blue | 12 | 6/9 | 5 |
| 17 | Balancing Act | `remove_percent` 80 %, balanced two-deep tower | 31 | remove 25 | 12 | 6/9 | 5 |
| 18 | Twin Peaks | two wide towers joined at the top | 33 | remove 29 | 13 | 6/9 | 5 |
| 19 | Glass House | `remove_tagged` tag `glass` | 35 | all 14 glass | 13 | 6/9 | 5 |
| 20 | Boardwalk Finale | three crate storeys + two-deep tower | 36 | remove 30 | 14 | 7/10 | 6 |

**Deviations from the GDD §4 table (after physical validation, as the GDD asks):** object counts, shot limits and star
thresholds of 1–10 are the GDD's, except level 7 (23 objects instead of 22). `required` was raised where the GDD value
was a one- or two-shot win for the solver: L1 8→9, L2 11→12, L4 14→15, L10 23→24. Level 9 asks for 5 of 6 red jars.
Level 3's "sloped base" is realised as cans lying on their side (rollers) — see gaps.

## Level design findings (measured with `removal_profile.gd`; keep in mind when authoring 21–60)
- One ball (0.45 kg, 15 m/s) sweeps **every light product above the hit point** off a single-row ice-beam tower —
  ice (friction 0.12) lets whole tiers slide. A 28-object single-row tower loses 23 objects to one shot. Two-deep
  tiers and "three columns under one heavy top" do not help (27–29 objects in one shot).
- Difficulty therefore comes from what stays on the table:
  - **H — two-deep crate plinth on the table** (`PLINTH_2X2`, `PLINTH_3X2`, `COLUMNS`): practically immovable
    (≈ 3 shots per crate). It is the scenery the tower stands on; never require these.
  - **M — single crates** on the table edge (`FLANK_CRATES`), on top of a plinth, or a crate wedged between two
    columns: one good shot each (wedged: two). `required = lights + k·M` sets the tail of the level.
  - **Singles on the table** (ice blocks, jars, bottles standing around / in niches between crate columns): one shot
    each, and they survive the collapse — the lever for `break_ice` / `remove_tagged` goals.
  - **Separate columns** (level 13) are the only way to make the *lights* need more than 1–2 shots.
- `remove_tagged` on fragile glass: a direct hit shatters a jar (counts); jars up in the tower fall with it.
- Ice-goal levels are quick (ice slides off the table), hence the lower thresholds of 11–12.
- The profile tool uses 3 aim points per product and is weaker than the real solver (5 points): always confirm with
  `slow_solvability.gd` before fixing `required`.
- Tower top limit is y = 4.10 (`MAX_TOWER_TOP_Y`, matches `GameCameraRig.FRAME_TOP_Y`).

## Level set (harbor 21–40, "Harbor Festival")
`objects / goal / shots / 3★ / 2★ / solver shots` — aim points: `docs/agents/gameplay_solutions.md`.

| L | Title | Mechanic | Obj | Goal | Shots | 3★/2★ | Solver |
|---:|---|---|---:|---|---:|---:|---:|
| 21 | Harbor Welcome | two heavy long-crate decks on big cardboard boxes, tin stowed under the first | 23 | remove 23 | 13 | 6/9 | 5 |
| 22 | Peanut Rollers | long crate riding on tins lying on their side, two side stacks, loose rolling tins | 27 | remove 27 | 13 | 6/9 | 5 |
| 23 | Split Cargo | split tower: two separate stacks with crate decks, goods in the gap | 25 | remove 23 | 13 | 6/9 | 5 |
| 24 | Tin Hunt | `remove_tagged` peanut_tin — rack niches, cage row, quay, top | 28 | 13 tagged | 13 | 6/9 | 5 |
| 25 | Heavy Lift | three long-crate storeys, side stacks on shipping boxes | 22 | remove 20 | 14 | 7/10 | 6 |
| 26 | Marmalade Run | `remove_tagged` orange_jar + jam_red — jars stacked inside a gate, between heavy decks | 25 | 14 tagged | 13 | 6/9 | 5 |
| 27 | Cold Storage | `break_ice` — cubes in rack niches, four cubes carrying the next heavy deck | 27 | clear 12 ice | 12 | 5/8 | 4 |
| 28 | The Gate | gate: three-crate legs, heavy lintel, stack hidden inside | 25 | remove 24 | 14 | 7/10 | 6 |
| 29 | Dockside Mix | `remove_percent` 95 % — tall slim stack beside a low crate pile | 23 | remove 22 (95 %) | 14 | 7/10 | 6 |
| 30 | Harbor Master | milestone: two-storey crate rack with stowed goods, two heavy decks, tower on top | 34 | remove 28 | 16 | 8/12 | 7 |
| 31 | Tin Parade | `remove_tagged` tag `metal` — tins in niches, cans lying in cages, tins rolling under ice | 31 | 19 tagged | 12 | 5/8 | 4 |
| 32 | Cookie Stowaways | `remove_tagged` tag `cookies` — boxes stowed two-deep in a tall rack | 26 | 14 tagged | 13 | 6/9 | 5 |
| 33 | Carnival Pyramid | `remove_tagged` peanut_tin + orange_jar — fairground pyramid on a crate counter | 31 | 25 tagged | 13 | 6/9 | 5 |
| 34 | Ice Dock | `break_ice` — two-level rack, an ice cube in every niche | 27 | clear 12 ice | 13 | 6/9 | 5 |
| 35 | Glass Cargo | `remove_tagged` tag `glass` — bottles in tall niches, jam caged between small crates | 29 | 13 tagged | 14 | 7/10 | 6 |
| 36 | Deep Hold | two-deep: 2×2 plinth, two double long-crate decks, two-deep tiers | 33 | remove 27 | 14 | 7/10 | 6 |
| 37 | Twin Cranes | `remove_percent` 90 % — twin towers on a shared rack, bridged by ice at the top | 28 | remove 26 (90 %) | 16 | 8/12 | 7 |
| 38 | Three Masts | three separate eight-storey masts | 28 | remove 27 | 17 | 9/13 | 8 |
| 39 | High Tide | `remove_percent` 95 % — two heavy crates riding on six rolling tins above a rack | 31 | remove 30 (95 %) | 17 | 9/13 | 8 |
| 40 | Harbor Finale | finale: two-storey rack, heavy decks on rolling tins, split ice deck | 37 | remove 34 | 18 | 10/14 | 9 |

3★ thresholds run 6,6,6,6,7,6,5,7,7,**8** | 5,6,6,6,7,7,8,9,9,**10** (level 20: 7): the world opens one notch below the
boardwalk finale, the two ice levels and the first level after the milestone are breathers, the finale is the hardest
level of the game so far. Shot limits 12–18 (level 20: 14). Goal types: 9 × `remove_count`, 6 × `remove_tagged`
(3 by product id, 3 by tag), 2 × `break_ice`, 3 × `remove_percent`.
Levels 21 and 22 ask for **everything** on the table (23/23, 27/27): with anything less the solver needs only 3–4 shots;
both are built so that every piece is light or loosely supported (profile: all removed after 5 shots).

## Level design findings — harbor (measured)
- **Ice decks = one-shot towers** (as in the boardwalk): the first drafts of 21–40 with `ice_beam` / `ice_slab` decks
  lost 60–80 % of their objects to the first ball (e.g. draft 30: 25 of 35), then only crates were left.
- **`wood_crate_long` decks** (3.6 kg, friction 0.65) do not slide: a tower of long-crate storeys loses one deck's worth
  of goods per shot (level 25: 10 → 13 → 15 → 17 → 19 → 20). Ice is now only used above the wooden part.
- **Crate rack** (`LEGS3` + `LINTELS`): three crates turned 90° leave two 0.44 m niches under two long crates. Goods in
  a niche are sheltered from the collapse and need a shot into the niche. With **wooden** upper legs a two-storey rack
  stays up (level 30: 12 → 17 → 20 → 22 → 24 → 26 → 28); with `shipping_box` upper legs it is knocked apart 1–2 shots
  sooner (level 32 uses that on purpose, level 40 mixes both).
- **Rollers** (tins on their side under a long crate) always dump the deck with the first hit; `:sx` rolls away from
  the cannon, `:sz` sideways. They make a level *easier* — pair them with a light base (22) or sturdy racks (39, 40).
- **Jars stacked in a gate / caged between small crates** (26, 35) come out about one per shot
  (level 26: 8 → 10 → 12 → 13 → 14; level 35: 6 → 8 → 10 → 11 → 12 → 13).
- Light boxes under heavy loads (`shipping_box` / `cookie_pack` under long crates, tall single-item masts) sink a few
  millimetres and lean (Jolt tolerates ≈ 2 cm penetration): top pieces settle up to 9–14 mm in the first 0.5 s
  (levels 21, 23, 38: 9.0 / 8.1 / 13.8 mm; test limit 20 mm) and then stand still (checked for 20 s). A `cookie_pack` under two long crates gave 18 mm —
  avoid it (level 26 was rebuilt for that reason).
- **Calibrating `required`**: the quick profile (beam 2, 3 aim points) over-estimates the real solver by 1–2 shots.
  `SOLVE_BEAM=3 SOLVE_OFFSETS=5 tools/gameplay/check_levels.sh profile 10 <ids>` runs the profile with the solver's
  own settings; `required = profile[n]` then makes the solver need exactly `n` shots (held for all 20 levels).
  ≈ 1–4 min per level, 4 in parallel.
- Solver strength on tagged / ice goals: it clears 2–3 separated targets with one low shot more often than expected;
  such levels end up at 4–6 shots however many niches they have. Count / percent goals that include heavy crates
  reach 7–9.

## Level set (alpine 41–60, "Alpine Station")
`objects / goal / shots / 3★ / 2★ / solver shots`, wood and ice pieces — aim points: `docs/agents/gameplay_solutions.md`.

| L | Title | Mechanic | Obj | Goal | Shots | 3★/2★ | Solver | Wood / ice |
|---:|---|---|---:|---|---:|---:|---:|---:|
| 41 | Alpine Welcome | four crates riding on ice decks all the way up; luggage (small crate + can) at both front corners | 26 | remove 24 | 14 | 7/10 | 6 | 6 / 5 |
| 42 | Station Bench | the bench: a long crate across the front, ice tower behind it, two bottle necks showing over the bench | 26 | remove 23 | 14 | 7/10 | 6 | 1 / 7 |
| 43 | Station Kiosk | counter (long crate mid-table) with goods on and behind it, luggage crates at both ends, ice shelves on two crates at the back | 30 | remove 25 | 14 | 7/10 | 6 | 5 / 4 |
| 44 | Icicle Works | `break_ice` — ice tower plus cubes walled in by three crates (they cannot be pushed out, only crushed) | 27 | clear 14 ice (all) | 13 | 6/9 | 5 | 3 / 14 |
| 45 | Railway Sleepers | two long crates lying lengthwise, three jars in the channel between them (closed by a crate), two-row ice tower | 29 | remove 27 | 14 | 7/10 | 6 | 4 / 9 |
| 46 | Two Summits | `remove_percent` 90 % — twin ice towers, each on a two-deep pair of crates | 29 | remove 27 (90 %) | 16 | 8/12 | 7 | 4 / 9 |
| 47 | Red Signal | `remove_tagged` tag `red` — bottles and half-hidden jars behind the bench, red cans / jars / cola on the ice | 27 | 13 tagged (all) | 14 | 7/10 | 6 | 1 / 6 |
| 48 | Top Heavy | five stacks, each with a crate riding high on ice legs | 25 | remove 25 (all) | 17 | 9/13 | 8 | 5 / 9 |
| 49 | Cookie Express | `remove_tagged` tag `cookies` — boxes lying in rack niches under ice lintels, packs on the table, two decks | 23 | 11 tagged (all) | 13 | 6/9 | 5 | 3 / 4 |
| 50 | Station Master | milestone: bench with ice behind it, tall tower on two crate legs, two more crates half-way up | 33 | remove 32 | 19 | 11/15 | 10 | 5 / 11 |
| 51 | Five Pines | five separate masts — three on crates, two on small crates | 30 | remove 29 | 17 | 9/13 | 8 | 5 / 7 |
| 52 | Glacier | `break_ice` — pillars, cubes and slabs all the way up, three cubes safe behind the bench | 27 | clear 18 ice (all) | 14 | 7/10 | 6 | 1 / 18 |
| 53 | Ski Slope | nine separate stacks in three rising rows (grandstand) | 36 | remove 35 | 17 | 9/13 | 8 | 5 / 10 |
| 54 | Glass Pass | `remove_tagged` tag `glass` — two barriers (bench + counter), bottle necks behind both, jars beside and on them | 24 | 19 of 20 tagged | 17 | 9/13 | 8 | 2 / 2 |
| 55 | Avalanche | `remove_percent` 95 % — two-deep pyramid of ice cubes, cans and jars behind the bench | 33 | remove 32 (95 %) | 17 | 9/13 | 8 | 1 / 18 |
| 56 | Triple Summit | three ice towers on single crates, two foothills on small crates in front | 36 | remove 35 | 18 | 10/14 | 9 | 5 / 12 |
| 57 | Refreshment Car | `remove_tagged` tag `drink` — cans behind the bench, juice / milk / cola on the ice decks | 24 | 16 of 17 tagged | 16 | 8/12 | 6 | 3 / 4 |
| 58 | Frozen Vault | `break_ice` — crate rack with a back wall (the cubes inside must be crushed), long crate on cracked pillars | 22 | clear 13 ice (all) | 16 | 8/12 | 7 | 5 / 13 |
| 59 | The Viaduct | piers of crate + ice, jars and ice under the arches against a back wall, a train of crates on top | 35 | remove 35 (all) | 19 | 11/15 | 10 | 6 / 16 |
| 60 | Summit Express | grand finale: sleepers + buffer stop form a vault with jars and ice locked inside, two-row ice tower, crates up to the summit | 39 | remove 38 | 20 | 12/16 | 11 | 6 / 13 |

3★ thresholds run 7,7,7,6,7,8,7,9,6,**11** | 9,7,9,9,9,10,8,8,11,**12** (harbor: 6,6,6,6,7,6,5,7,7,**8** | 5,6,6,6,7,7,8,9,9,**10**):
the world opens three notches below the harbor finale, climbs to the milestone at 50 (the hardest level so far), drops
back for 51–58 and ends with the two hardest levels of the game. Shot limits 13–20. Goal types: 11 × `remove_count`,
4 × `remove_tagged` (all by tag: `red`, `cookies`, `glass`, `drink`), 3 × `break_ice`, 2 × `remove_percent`.
Full clears on purpose: 48 and 59 (count), the three ice goals and the tagged goals of 47 and 49.

Solver shots lite / real scene / 3★ threshold: 41: 6/7/7 · 42: 6/5/7 · 43: 6/6/7 · 44: 5/6/6 · 45: 6/5/7 · 46: 7/7/8 ·
47: 6/6/7 · 48: 8/6/9 · 49: 5/6/6 · 50: 10/11/11 · 51: 8/8/9 · 52: 6/5/7 · 53: 8/9/9 · 54: 8/7/9 · 55: 8/7/9 ·
56: 9/7/10 · 57: 6/8/8 · 58: 7/7/8 · 59: 10/10/11 · 60: 11/11/12.

Removed objects after each shot of the recorded solutions (exact lite replays): 41: 15,18,20,21,22,24 · 42: 15,19,21,22,22,23 ·
43: 16,19,20,23,24,25 · 44: 10,11,13,13,14 · 45: 13,21,23,24,25,27 · 46: 14,20,23,25,25,26,27 · 47: 7,8,9,12,12,13 ·
48: 14,20,21,22,23,24,24,25 · 49: 7,8,9,10,11 · 50: 2,19,23,26,27,27,27,31,31,32 · 51: 15,21,23,24,26,27,28,29 ·
52: 10,13,15,16,17,18 · 53: 11,22,26,28,31,33,34,35 · 54: 7,11,14,15,16,17,18,19 · 55: 15,21,24,26,28,30,31,32 ·
56: 7,28,30,31,32,33,34,34,35 · 57: 9,12,13,14,15,16 · 58: 6,8,10,11,12,12,13 · 59: 18,23,25,27,29,30,32,33,34,35 ·
60: 2,26,29,30,31,33,35,37,37,37,38.

## Level design findings — alpine (measured with `removal_profile.gd` at solver settings)
- **Ice towers are 3–5-shot levels whatever they look like.** Eight lab layouts (crates on ice decks, five masts on small
  crates, a back stop, twin towers, pillar colonnades, small-crate racks with ice lintels, three slim towers) were all
  *fully* cleared in 4–6 shots. First drafts of 44 (2 shots), 48 (3), 53 with can rollers (3) and 43 as a tagged level
  (3–4) had to be rebuilt.
- **Crates riding on ice are cheap**: they tumble off with the avalanche (draft 48: four crates on pillars, 24 objects,
  everything gone in 3 shots; two *long* crates on pillars: 4 shots, also with a buffer stop behind). They are scenery
  that falls spectacularly, not difficulty — unless something keeps them on the table (bench, level 50).
- What does cost shots, with far fewer wooden pieces than a harbor rack:
  - **Bench** (one `wood_crate_long` across the front, z = 0.78): nothing lower than ≈ 0.5 m behind it can be hit.
    Sheltered *ice* comes out smoothly (it slides when the bench is shoved: 52: 10,13,15,16,17,18; 55: 15,21,24,…,32),
    sheltered *cans* about one per shot (57), bottle necks can be shot over it (one each). Sheltered *jars* and *crates*
    are a grind (first draft of 50: stuck at 28–30 of 36 from shot 3 to shot 11; first draft of 54: one more jar in six
    shots) — avoid, or put the jar half behind the bench end (47).
  - **Sleepers** (`wood_crate_long/90`, lying lengthwise): 2–3 shots each; with a crate / long crate closing the channel
    behind them the jars inside cannot be pushed out and are shattered one per shot (45, 60).
  - **Back wall** behind rack niches or arches (58, 59): ice has to be crushed (crack, then break), jars shattered.
  - **Two-deep crate pair** (46): ≈ 3 shots per pair.
  - **Separate stacks on single crates** (48, 51, 53, 56): about one shot per crate and the smoothest curve
    (51: 15,21,23,24,26,27,28,29). 41's luggage crates at the front corners work the same way
    (lab profile: 15,18,20,22,24,25,26 for everything).
- **Full clears are fragile.** A goal that needs the last stubborn piece (41 first version: 22 of 22; 57: 17 of 17) is
  where the lite and the real-scene search differed most (6 vs 8 and 8 vs 11 shots). One piece of slack fixed both.
- **Tagged goals on fragile goods are easy** (glass shatters on any direct hit, cartons fly): a tagged level needs
  targets that are sheltered *and* separate — bottle necks behind two barriers (54), cans behind the bench (57),
  boxes in niches (49, still only 5 shots).
- The removal profile at solver settings predicted the solver's shot count exactly for all 20 levels again
  (`required = profile[n]` ⇒ solver needs `n`). A profile run takes 35–120 s per level, so a "lab" recipe file with
  ids ≥ 100 (see Tools) is the fastest way to compare ideas: four lab batches (22 layouts) cost ≈ 20 min in total.
- Every draft passed the stability test on its first build. The only large settle was a draft of 43 with `cookie_pack`
  toppers on crates under an ice beam (15.5 mm — the harbor finding again); the final set stays ≤ 4.7 mm (level 50).

## Architecture (`scripts/gameplay/`, all statically typed, no `@tool`)
| File | Role |
|---|---|
| `gameplay.gd` (`Gameplay`, root of `scenes/gameplay/Gameplay.tscn`) | Assembles everything at runtime with `ResourceLoader.exists()` + fallbacks; wires modules; fire pipeline; verdict; reward commit (once); pause; boosters; slow-mo/juice; HUD calls (all `has_method`-guarded); test API (`fire_at`, `get_snapshot`, `apply_snapshot`, `debug_fire`, `debug_aim`). `options` dict (`level_id`, `lite`, `energy_multiplier`, `bonus_shots`, `profile`, `hud`, tooling only: `goal_required`, `base_shots_override`) is set before `add_child`. Debug builds: env `SS_LEVEL` picks the level, `SS_TARGET=x,y,z` the `debug_fire` target (renders). |
| `game_flow.gd` (`GameFlow`) | `LOADING→READY→AIMING→SHOT_IN_FLIGHT→RESOLVING→READY\|VICTORY\|DEFEAT`, pause as an overlay flag, `tick_resolving()` = 0.35 s settle / 4 s timeout / +2 s extension / 1.1 s linger after the goal is reached. |
| `level_definition.gd`, `level_loader.gd`, `tower_builder.gd` | Validated JSON → `LevelDefinition` → `ProductBody` nodes. Goal types `remove_count`, `remove_tagged` (`product_ids`/`tags`), `break_ice`, `remove_percent`; per-item `counts_for_goal`, `protected`, `cracked`, `break_impulse_scale`. |
| `product_catalog.gd` | Loads `data/products.json` v2. |
| `product_body.gd` (`ProductBody`) | RigidBody3D per product, contact-impulse damage in `_integrate_forces`: `shatter`, `dent`, `crumble` (ice: crack first, break on the next solid hit or at ≥ 1.6× threshold). |
| `destruction_service.gd` | Shatter/dent handling, 40 pooled debris bodies (never affect the puzzle), VFX + audio hooks. |
| `goal_tracker.gd` | Unique ids; removed = destroyed, or centre of mass ≥ 0.15 below the top and (outside the radius or under the slab) for ≥ 0.25 s, or below `KILL_Y`; protected items → `protect_failed`. |
| `water_service.gd` (`WaterService`) | Sea around the deck (boardwalk, harbor). Reads `water_y` / `deck_rect` metadata from the environment root; a body outside the deck rectangle that reaches the surface splashes once and is then driven by the service (float + bob + shrink away, or sink). 24 fixed slots, no per-frame allocation. See "Water". |
| `star_evaluator.gd`, `combo_tracker.gd` | Stars from shots used; removal chains → `HUD.show_combo`, ≥ 5 → `MEGA_SMASH`. |
| `ballistics.gd`, `aim_controller.gd`, `trajectory_guide.gd` | Fixed-speed ballistic solve, reach clamp, camera raycast, touch-first `_unhandled_input`, cancel rules, dotted guide from the same math. |
| `projectile.gd`, `projectile_factory.gd` | Ball RigidBody3D (0.45 kg, CCD, 15 m/s), variants `heavy`/`burst`/`bounce` from `data/projectile.json`. |
| `camera_rig.gd` | Concept framing per aspect and tower height (pure `compute_framing()` / `project_point()`), recoil, shake, win nudge. |
| `fallback_world.gd`, `fallback_cannon.gd`, `fallback_hud.gd` | Primitive stand-ins with the same APIs. |

## Water (products that fall into the sea)

Phone playtest: "when products fall off the back into the sea they roll instead of sinking or floating". Cause: the
world's deck collider was a 60 x 60 m box, i.e. an invisible floor over the sea. The environment now ships a collider
that is exactly the visible deck and declares the sea on its root (`water_y = -1.1`, `deck_rect` = Rect2 in x/z; see
`docs/agents/environment.md` "Water contract"). Alpine declares nothing (solid ground all round) and is unchanged.

- `Gameplay` creates a `WaterService` only when the instanced environment has the metadata and the game is **not lite**.
  `Gameplay.water` is `null` otherwise. Lite sims (solver, replay, stability, `tools/gameplay/*`) still use
  `FallbackWorld`'s big floor and never see water, so `solutions.json` and all level tooling are unaffected; the verdict
  cannot depend on it either way, because anything at the water (y <= -1.1) is far below the "off the platform" line
  (table top - 0.30 = 0.50) and was already counted.
- Each physics tick `Gameplay._scan_water()` offers products (cheap y pre-check) and the ball to `WaterService.try_enter()`.
  On entry: one splash (`VFXPool.spawn_splash(pos, size)` + `AudioService.play_splash(size, pos)`, both `has_method`-guarded;
  size = 0.2 + 0.3·mass + 0.4·bounding radius, clamped to 1, so heavy crates get `splash_big`), `damage_enabled = false`,
  and `GoalTracker.notify_removed(body)` (counts at once; idempotent - it would have counted <= 0.25 s later anyway).
- **Floaters** (every material except glass / metal, plus the ball): gravity off, linear damp 2.6, spring to the surface
  (34 s^-2) with a 3 cm bob, 30 % of the entry velocity kept so they drift a little; after 3.1 s the visual shrinks for
  0.6 s and the body is freed. **Sinkers** (glass, metal): 12 % of the entry velocity, 1.25 m/s^2 down with damp 3.2
  (~0.4 m/s), freed once fully under the (opaque) surface, 3.5 s at the latest. Float/sink is by material, not by
  mass / volume: the catalogue masses are toy values (every product comes out at 2-28 kg/m^3).
- Debris (`DestructionService._water_step`): a pooled piece that lands in the sea makes a small splash (rate-limited by
  the service), then bobs (light materials) or sinks (glass / metal) and is released within 1.5 s; gravity / damping are
  restored when the pool slot is reused.
- Freed products are erased from `Gameplay.bodies` through `WaterService.body_removed`; the ball clears
  `Gameplay.projectile`. Pause stops `WaterService` and `DestructionService` ticking (the physics server is stopped,
  so float timers must not run on a frozen screen).
- Also wired here for the lead: the first (crack) stage of a product calls `AudioService.play_crack(material, ...)`
  (wood -> `crack_wood.ogg`, others fall back to an impact); the full break keeps `break_<material>`.
- Dev render: `tests/gameplay/support/water_demo.gd` throws N products over the back / right edge of the real scene and saves a
  frame sequence, optionally from a close camera at the deck edge (`back` / `side`); usage in the file header.
  Frames: `docs/screenshots/water/`.
- Test: `tests/gameplay/test_water.gd` (CI, 25 s under `run_tests.sh`, 30 checks, real scene without HUD): floater bobs at the surface and is freed
  within 5 s, sinker goes under, product on the deck rests at y = 0, pause keeps a floater alive, debris splashes and the
  pool is restored, the ball floats and is forgotten.

## Tools (`tools/gameplay/`)
- `level_recipes.py` — the hand-written recipes (one `level(...)` per level, reusable base/tier blocks at the top).
- `layout_tool.py build|preview|check [ids]` — recipes → exact resting poses → `data/levels/*.json` + `level_plan.json`.
  Token flags: `!` not counting, `~` cracked, `^` protected, `+` stacked in the same layer, `=` deliberately rests on
  only some of the pieces below. `--recipes <file.py> --out <dir>` builds scratch ("lab") levels without touching the
  repo data (ids **≥ 9000** — the tool refuses lower ids for lab builds since the M0 pass — written straight into
  `/tmp/ssbox/<box>/data/levels` work with every test script). A lab file
  can `import level_recipes as R` and reuse `R.rows`, `R.masts`, `R.BENCH`, …; run the profile on it with
  `SOLVE_BEAM=3 SOLVE_OFFSETS=5 godot --headless --path /tmp/ssbox/<box> --fixed-fps 60 -s res://tools/gameplay/removal_profile.gd -- <id> <id> 12`
  (use a box that `check_levels.sh` does not sync, e.g. `gp_lab` — the sync deletes files that are not in the repo).
- `check_levels.sh <profile|solve|both|stability|status|replay> [max_profile_shots] [ids…]` — rebuild, sync the sandbox,
  stability, then 4 parallel processes of the removal profile and/or the real solver; results in `/tmp/ss_solve/`.
  Default ids come from `data/levels/index.json`; `solve` without ids is incremental by content hash, `status` lists
  stale / unsolved levels, `replay` re-proves and re-stamps stale ones (M0 section, "Workflow after any change").
- `level_hashes.gd` — prints the hash state of every campaign level (`STALE …` / `UNSOLVED …` lines for scripts).
  Env: `SS_BOX` (sandbox name, default `gameplay`; use another one for long runs), `SS_OUT` (result dir), `JOBS`,
  and the solver's `SOLVE_BEAM` / `SOLVE_OFFSETS` / `SOLVE_EXTRA`.
- `removal_profile.gd` — "how many products can N shots remove?" (solver with the goal overridden to *everything*);
  prints the best removed count after each shot and what is left on the table. Use it to pick `required`.
- `merge_solutions.py [dir]` — `<dir>` (default `/tmp/ss_solve`) → `tests/gameplay/solutions.json` +
  `docs/agents/gameplay_solutions.md`. Incremental since the M0 pass: levels without a `solution_XX.json` in `<dir>` keep
  their recorded entry; only 3★ lite solutions (with a hash) are recorded. `--stamp <replay_out.json>` stores new hashes
  after a successful replay. The `.md` log is rewritten on a merge (its raw-output section then shows the last run only).
- `render_level.sh <level> <out.png> [WxH] [idle|aim|fire] [frames,out2.png]` — real render of one level
  (`SS_TARGET="x,y,z"` for the shot or `"x,y,z;x,y,z"` for a sequence, `SS_BOX=<name>` to use another sandbox while
  tests run in `gameplay`). ≈ 1 s per frame on lavapipe when nothing else runs.
- `contact_sheet.sh <first> <last> <out.png> [cols] [WxH] [tile_width]` — renders every start pose and tiles them
  (≈ 1 min per level on lavapipe; `KEEP=<dir>` keeps the frames so single levels can be re-rendered and re-tiled).
- `brown_share.py [--dir <levels dir>] [ids…]` — colour-family share (brown / ice / colour) of a tower's front faces; default levels 21–40.
- `print_aabb.gd` — merged visual AABB of any scene (used to measure the cannon: carriage 1.56 m, barrel 0.44 m wide).

## Tests (`tests/gameplay/`)
- `test_stability.gd` (CI, ≈ 18 s (3 s with `--fixed-fps 60`) for 60 levels): every level, no shot, 3.5 s; ≤ 2 cm / ≤ 2°; nothing damaged or removed.
- `test_flow.gd` (CI, ≈ 80 s, 120 checks; + world fallback, `ball_sequence`, granted balls, solver on fixture 9001): cancel / pause / resume / last shot wins or loses / reward once / retry /
  world selection (levels 1, 21, 41) — see "What changed in the harbor pass".
- `slow_solvability.gd` (`RUN_SLOW=1`): beam search (beam 3, 5 aim points per product) for a 3★ win within the level's
  threshold; writes `solution_XX.json` with the exact float aim points. `SOLVE_REAL=1` runs the same search in the
  real scene (2–6 min per alpine level; cross-check only, never merge those files into `solutions.json` — the replay
  test runs in lite mode).
- `test_level_hashes.gd` (CI, ≈ 1 s): every campaign level has a recorded solution whose content hash is current —
  the physics-freeze guard (M0 section).
- `levels/level_9001.json`, `level_9002.json` (+ `fixture_recipes.py`): fixture levels for `test_flow.gd`.
- `slow_solutions_replay.gd` (`RUN_SLOW=1`, ≈ 40 s for 60 levels): replays `tests/gameplay/solutions.json` and expects VICTORY + 3★ on
  every level (`-- changed`: only levels with a stale hash; a campaign level without a solution is a FAIL). Kept out of the CI set on purpose: it needs bit-identical physics (same Godot build / CPU family).
- `test_water.gd` (CI, ≈ 25 s): see "Water".
- `support/level_sim.gd`, `support/solver.gd` (now with `extra_options`, `profile`, `profile_left`).
- Run: `tools/sandbox.sh gameplay import` then
  `godot --headless --path /tmp/ssbox/gameplay --fixed-fps 60 -s res://tests/gameplay/test_stability.gd`.

## Screenshots (`docs/screenshots/gameplay/`, real Mobile-renderer frames)
- `level05_1_before.png` / `_2_impact.png` / `_3_after.png`, same for `level10_*` and `level15_*` (scripted first
  solver shot, 0.4 s and ≈ 3.8 s after firing).
- `framing_540x960.png`, `framing_540x1170.png`, `framing_768x1024.png` (level 10), `levels_01-10.png`,
  `levels_11-20.png` (contact sheets of all 20 start poses).
- Harbor: `levels_21-40.png` (contact sheet of the 20 start poses, real `Harbor.tscn`, harbor platform skin),
  `level25_*`, `level30_*`, `level40_*` (`_1_before`, `_2_impact` 0.4 s and `_3_after` ≈ 3.8 s after the first
  solver shot; level 40's first ball pushes the roller deck off the rack — 11 removed and counting in the last frame).
- Alpine: `levels_41-60.png` (contact sheet of the 20 start poses, real `Alpine.tscn`, alpine platform skin),
  `level45_*`, `level50_*`, `level60_*`: `_1_before`, `_2_impact` (0.4 s after the shot) and `_3_after` (≈ 3.8 s
  after it). Level 45: the first recorded solver shot (13/27 in the frame and in the lite replay; a headless real-scene run of
  the same shot ends at 15 once everything has settled). The recorded
  solutions of 50 and 60 open with a set-up shot that only knocks out an ice pillar (2 removed), so their frames show a
  scripted avalanche shot instead — 50 at (0.6, 1.45, −0.3), 60 at (−0.7, 2.2, 0.0), picked from a lite grid scan of
  single first shots and checked in the real scene (lite 21 / real 20 and 20 / 20 removed; 19/32 and 19/38 with pieces
  still falling in the frames).

## Known gaps / next steps
1. **Lite and real scene are not the same simulation.** The recorded solutions (and the replay test) are exact in lite
   mode only; in the real scene the extra bodies (debris pool, scenery collider) reorder Jolt's contacts and a chaotic
   collapse can end very differently (level 60, shots 1–2: 26 removed in lite, 4 in the real scene). The alpine
   thresholds are covered by a separate real-scene search (see the lite / real / 3★ list above), but with **no margin**
   on 41, 44, 49, 50, 53 and 57 (real-scene solver shots = 3★ threshold). Levels 1–40 have never been searched in the
   real scene; `SOLVE_REAL=1 tools/gameplay/check_levels.sh solve 0 $(seq 1 40)` would take ≈ 1.5 h on 4 cores.
   Both searches are greedy, so each number is an upper bound with roughly ± 2 shots of noise.
2. **Alpine tails contain "shove" shots.** The recorded solutions of 42, 44, 46, 47, 48, 56 and 58 have one shot that
   removes nothing, 50 has three (27,27,27 → 31 and 31 → 32) and 60 two (37,37,37 → 38): they push the bench / a
   sleeper / a crate towards the edge. Harbor 40 made progress with every shot. If that feels like a grind in a
   play-test, lower `required` by one on 50 and 60 (their curves then end at shot 8) and re-run both solvers.
3. **Fewer crates, but difficulty is still wood**: every level above 6 solver shots gets there through a bench,
   sleepers, a wall or single crates on the table (13 % of the pieces, see the alpine findings). Crates *riding on
   ice* — the picture of concept 03 — are only decoration for the solver: they fall off with the first avalanche.
   The benches also hide the bottom 0.4 m of seven towers (42, 47, 50, 52, 54, 55, 57).
4. Alpine tagged / ice levels: 44 and 49 need only 5 lite solver shots (3★ = 6, one below the world's opening levels);
   49 is deliberately the breather before the milestone. Harbor 27 and 31 (3★ = 5) are unchanged.
5. Full clears: 21, 22, 48, 59 (and most tagged / ice goals). Not play-tested by a human.
6. Tower heights above the table run from 2.1 m (54: two barriers and a display on the counter) to 3.25 m (46, 56);
   nine alpine levels are ≥ 2.9 m (41, 42, 44, 46, 47, 50, 52, 59, 60), the mast / pyramid levels (48, 51, 53, 55) are
   2.2–2.6 m. Limit 3.3 m. "Tall towers" of the brief hold for about half of the world.
7. Harbor towers are browner than concept 02 (unchanged, see "Level set (harbor)"); the alpine blocks (`BENCH`,
   `SLEEPERS`, masts on single crates) would let a later pass swap some harbor racks for less wood.
8. Initial settle of up to 13.8 mm (level 38) from light boxes under load — static after 0.5 s, inside the 20 mm test
   limit. Alpine: ≤ 4.7 mm.
9. No real slope and no `protect`-style level (unchanged: the layout tool has no tilted resting poses, the solver has
   no notion of "avoid").
10. Back rows of two-deep tiers, niche goods and everything low behind a bench are partly hidden from the gameplay
    camera (the camera looks down ≈ 9°, so jars behind the bench show only their lids).
11. Solver shots are an upper bound (greedy beam search); a clever player may beat them. No human play-test, no device
    build, no Compatibility-renderer check in this pass.
12. In the alpine renders a street lamp of `Alpine.tscn` stands right beside the table on the right and overlaps the
    edge of wide towers on screen (e.g. `levels_41-60.png`, level 42). Environment agent's scene — not changed, not
    filed as a request.
13. Godot prints `ERROR: 2 resources still in use at exit` when the headless solver / profile scripts quit (it does
    not affect results or the CI verdict).
14. Legacy `data/level_01.json` (repo root of `data/`) is unused (loader prefers `data/levels/`); not in my lane.

## Real test output (last run, pasted verbatim)
`tools/sandbox.sh gameplay import && tools/ci/run_tests.sh /tmp/ssbox/gameplay` (52 s wall clock in total, exit 0):
```
==== test summary ====
PASS  tests/unit/run_all.gd
PASS  tests/cannon/test_cannon.gd
PASS  tests/environment/test_alpine.gd
PASS  tests/environment/test_boardwalk.gd
PASS  tests/environment/test_harbor.gd
PASS  tests/gameplay/test_flow.gd
PASS  tests/gameplay/test_stability.gd
PASS  tests/integration/test_playable.gd
PASS  tests/products/test_catalog.gd
PASS  tests/ui/test_hud.gd
PASS  tests/ui/test_menus.gd
```
`tests/gameplay/test_stability.gd` (60 levels):
```
PASS level 01 stability: 12 objects, 3.5 s, max move h=0.5 mm v=0.5 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 02 stability: 14 objects, 3.5 s, max move h=4.4 mm v=1.6 mm, max tilt 0.14 deg, removed=0 damaged=0 state=READY
PASS level 03 stability: 16 objects, 3.5 s, max move h=5.0 mm v=3.0 mm, max tilt 1.16 deg, removed=0 damaged=0 state=READY
PASS level 04 stability: 18 objects, 3.5 s, max move h=6.5 mm v=4.3 mm, max tilt 0.18 deg, removed=0 damaged=0 state=READY
PASS level 05 stability: 20 objects, 3.5 s, max move h=0.2 mm v=0.3 mm, max tilt 0.01 deg, removed=0 damaged=0 state=READY
PASS level 06 stability: 20 objects, 3.5 s, max move h=0.6 mm v=3.0 mm, max tilt 0.07 deg, removed=0 damaged=0 state=READY
PASS level 07 stability: 23 objects, 3.5 s, max move h=3.7 mm v=2.6 mm, max tilt 0.10 deg, removed=0 damaged=0 state=READY
PASS level 08 stability: 24 objects, 3.5 s, max move h=0.7 mm v=1.5 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 09 stability: 25 objects, 3.5 s, max move h=0.9 mm v=0.7 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 10 stability: 28 objects, 3.5 s, max move h=1.0 mm v=1.7 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 11 stability: 25 objects, 3.5 s, max move h=0.9 mm v=2.1 mm, max tilt 0.06 deg, removed=0 damaged=0 state=READY
PASS level 12 stability: 32 objects, 3.5 s, max move h=0.4 mm v=1.0 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 13 stability: 24 objects, 3.5 s, max move h=1.1 mm v=2.4 mm, max tilt 0.06 deg, removed=0 damaged=0 state=READY
PASS level 14 stability: 24 objects, 3.5 s, max move h=5.1 mm v=3.9 mm, max tilt 0.99 deg, removed=0 damaged=0 state=READY
PASS level 15 stability: 30 objects, 3.5 s, max move h=0.7 mm v=2.5 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 16 stability: 27 objects, 3.5 s, max move h=2.4 mm v=3.6 mm, max tilt 0.11 deg, removed=0 damaged=0 state=READY
PASS level 17 stability: 31 objects, 3.5 s, max move h=2.9 mm v=2.1 mm, max tilt 0.11 deg, removed=0 damaged=0 state=READY
PASS level 18 stability: 33 objects, 3.5 s, max move h=1.6 mm v=1.0 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 19 stability: 35 objects, 3.5 s, max move h=3.2 mm v=2.5 mm, max tilt 0.14 deg, removed=0 damaged=0 state=READY
PASS level 20 stability: 36 objects, 3.5 s, max move h=0.7 mm v=1.0 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 21 stability: 23 objects, 3.5 s, max move h=9.0 mm v=2.5 mm, max tilt 0.22 deg, removed=0 damaged=0 state=READY
PASS level 22 stability: 27 objects, 3.5 s, max move h=1.3 mm v=4.5 mm, max tilt 0.07 deg, removed=0 damaged=0 state=READY
PASS level 23 stability: 25 objects, 3.5 s, max move h=8.1 mm v=1.9 mm, max tilt 0.20 deg, removed=0 damaged=0 state=READY
PASS level 24 stability: 28 objects, 3.5 s, max move h=0.7 mm v=0.9 mm, max tilt 0.03 deg, removed=0 damaged=0 state=READY
PASS level 25 stability: 22 objects, 3.5 s, max move h=1.5 mm v=0.8 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 26 stability: 25 objects, 3.5 s, max move h=4.1 mm v=6.8 mm, max tilt 0.15 deg, removed=0 damaged=0 state=READY
PASS level 27 stability: 27 objects, 3.5 s, max move h=0.5 mm v=1.2 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 28 stability: 25 objects, 3.5 s, max move h=1.2 mm v=6.2 mm, max tilt 0.21 deg, removed=0 damaged=0 state=READY
PASS level 29 stability: 23 objects, 3.5 s, max move h=6.6 mm v=2.9 mm, max tilt 0.14 deg, removed=0 damaged=0 state=READY
PASS level 30 stability: 34 objects, 3.5 s, max move h=0.3 mm v=1.9 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 31 stability: 31 objects, 3.5 s, max move h=2.0 mm v=1.2 mm, max tilt 0.49 deg, removed=0 damaged=0 state=READY
PASS level 32 stability: 26 objects, 3.5 s, max move h=1.1 mm v=2.4 mm, max tilt 0.07 deg, removed=0 damaged=0 state=READY
PASS level 33 stability: 31 objects, 3.5 s, max move h=0.3 mm v=0.3 mm, max tilt 0.01 deg, removed=0 damaged=0 state=READY
PASS level 34 stability: 27 objects, 3.5 s, max move h=0.6 mm v=1.0 mm, max tilt 0.03 deg, removed=0 damaged=0 state=READY
PASS level 35 stability: 29 objects, 3.5 s, max move h=0.5 mm v=1.7 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 36 stability: 33 objects, 3.5 s, max move h=0.4 mm v=0.5 mm, max tilt 0.03 deg, removed=0 damaged=0 state=READY
PASS level 37 stability: 28 objects, 3.5 s, max move h=3.2 mm v=3.3 mm, max tilt 0.10 deg, removed=0 damaged=0 state=READY
PASS level 38 stability: 28 objects, 3.5 s, max move h=13.8 mm v=2.9 mm, max tilt 0.46 deg, removed=0 damaged=0 state=READY
PASS level 39 stability: 31 objects, 3.5 s, max move h=0.4 mm v=2.0 mm, max tilt 0.03 deg, removed=0 damaged=0 state=READY
PASS level 40 stability: 37 objects, 3.5 s, max move h=2.9 mm v=1.8 mm, max tilt 0.26 deg, removed=0 damaged=0 state=READY
PASS level 41 stability: 26 objects, 3.5 s, max move h=2.5 mm v=2.5 mm, max tilt 0.09 deg, removed=0 damaged=0 state=READY
PASS level 42 stability: 26 objects, 3.5 s, max move h=1.1 mm v=1.0 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 43 stability: 30 objects, 3.5 s, max move h=0.2 mm v=0.3 mm, max tilt 0.01 deg, removed=0 damaged=0 state=READY
PASS level 44 stability: 27 objects, 3.5 s, max move h=1.9 mm v=1.9 mm, max tilt 0.07 deg, removed=0 damaged=0 state=READY
PASS level 45 stability: 29 objects, 3.5 s, max move h=0.8 mm v=0.7 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 46 stability: 29 objects, 3.5 s, max move h=1.1 mm v=1.2 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 47 stability: 27 objects, 3.5 s, max move h=0.9 mm v=0.6 mm, max tilt 0.05 deg, removed=0 damaged=0 state=READY
PASS level 48 stability: 25 objects, 3.5 s, max move h=1.2 mm v=1.1 mm, max tilt 0.07 deg, removed=0 damaged=0 state=READY
PASS level 49 stability: 23 objects, 3.5 s, max move h=0.7 mm v=1.1 mm, max tilt 0.02 deg, removed=0 damaged=0 state=READY
PASS level 50 stability: 33 objects, 3.5 s, max move h=4.7 mm v=2.1 mm, max tilt 0.13 deg, removed=0 damaged=0 state=READY
PASS level 51 stability: 30 objects, 3.5 s, max move h=0.6 mm v=0.3 mm, max tilt 0.03 deg, removed=0 damaged=0 state=READY
PASS level 52 stability: 27 objects, 3.5 s, max move h=0.7 mm v=2.5 mm, max tilt 0.10 deg, removed=0 damaged=0 state=READY
PASS level 53 stability: 36 objects, 3.5 s, max move h=0.9 mm v=0.4 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 54 stability: 24 objects, 3.5 s, max move h=0.4 mm v=0.4 mm, max tilt 0.02 deg, removed=0 damaged=0 state=READY
PASS level 55 stability: 33 objects, 3.5 s, max move h=0.4 mm v=0.2 mm, max tilt 0.02 deg, removed=0 damaged=0 state=READY
PASS level 56 stability: 36 objects, 3.5 s, max move h=1.9 mm v=1.5 mm, max tilt 0.07 deg, removed=0 damaged=0 state=READY
PASS level 57 stability: 24 objects, 3.5 s, max move h=0.3 mm v=1.0 mm, max tilt 0.03 deg, removed=0 damaged=0 state=READY
PASS level 58 stability: 22 objects, 3.5 s, max move h=1.3 mm v=0.4 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY
PASS level 59 stability: 35 objects, 3.5 s, max move h=1.7 mm v=2.8 mm, max tilt 0.08 deg, removed=0 damaged=0 state=READY
PASS level 60 stability: 39 objects, 3.5 s, max move h=0.7 mm v=2.1 mm, max tilt 0.10 deg, removed=0 damaged=0 state=READY
stability: 60 level(s), 0 failure(s)
```
`tests/gameplay/test_flow.gd`: 72 PASS lines, 0 FAIL, 0 SKIP; the alpine part:
```
PASS level 41 belongs to world 'alpine'
PASS level 41 reads its world entry from worlds.json
PASS level 41 environment = res://scenes/world/alpine/Alpine.tscn
PASS level 41 has a deck collider
PASS level 41 platform skin = alpine
PASS level 41 requested music 'alpine'
PASS level 41 reaches READY with its world scenery
flow: 0 failure(s)
```
`tests/gameplay/slow_solvability.gd`, lite mode (the recorded solutions; 1–40 from the harbor pass, unchanged and
replayed again; 41–60 from this pass, 3 processes alongside the renders ≈ 20 min, 41 and 57 re-run after their rework):
```
PASS level 01 3★ in 2 shot(s) (limit 2, 9/9 removed, 130 sims, 8.0s): (0.54, 1.14, 0.00) -> (-0.71, 1.01, -0.01)
PASS level 02 3★ in 2 shot(s) (limit 3, 12/12 removed, 125 sims, 9.4s): (0.50, 1.33, 0.00) -> (0.34, 1.01, -0.05)
PASS level 03 3★ in 2 shot(s) (limit 3, 12/12 removed, 195 sims, 23.9s): (-0.25, 1.99, 0.00) -> (-0.15, 1.42, -0.02)
PASS level 04 3★ in 3 shot(s) (limit 4, 15/15 removed, 273 sims, 22.5s): (-0.50, 1.97, 0.00) -> (-0.52, 1.09, -0.78) -> (0.69, 1.05, 0.71)
PASS level 05 3★ in 3 shot(s) (limit 4, 16/16 removed, 343 sims, 30.9s): (-0.43, 1.49, -0.21) -> (-0.08, 1.27, 0.15) -> (0.55, 1.65, -0.29)
PASS level 06 3★ in 3 shot(s) (limit 4, 16/16 removed, 303 sims, 30.2s): (-0.43, 2.56, -0.00) -> (0.07, 1.12, -0.73) -> (0.57, 1.13, -0.01)
PASS level 07 3★ in 4 shot(s) (limit 5, 18/18 removed, 531 sims, 73.0s): (0.00, 1.91, -0.00) -> (-0.23, 1.42, 0.02) -> (0.81, 1.14, 0.00) -> (-0.97, 1.01, 0.00)
PASS level 08 3★ in 4 shot(s) (limit 5, 20/20 removed, 436 sims, 42.9s): (0.55, 2.62, 0.00) -> (0.11, 0.98, 0.00) -> (0.55, 1.56, -0.00) -> (-0.71, 1.43, 0.00)
PASS level 09 3★ in 4 shot(s) (limit 5, 5/5 removed, 696 sims, 89.8s): (-0.30, 1.45, 0.00) -> (0.36, 0.87, 0.19) -> (-0.35, 0.97, 0.19) -> (0.45, 1.28, -0.17)
PASS level 10 3★ in 5 shot(s) (limit 6, 24/24 removed, 694 sims, 91.7s): (-0.43, 1.74, 0.00) -> (0.11, 1.43, -0.00) -> (-0.45, 1.43, -0.03) -> (0.97, 1.01, -0.00) -> (-0.81, 1.01, -0.00)
PASS level 11 3★ in 3 shot(s) (limit 4, 9/9 removed, 493 sims, 78.1s): (-0.50, 1.97, -0.00) -> (0.11, 1.01, 0.21) -> (-0.71, 1.30, 0.05)
PASS level 12 3★ in 3 shot(s) (limit 4, 18/18 removed, 465 sims, 77.1s): (0.00, 1.26, -0.21) -> (0.00, 1.00, -0.36) -> (-0.13, 1.21, -0.01)
PASS level 13 3★ in 4 shot(s) (limit 5, 21/21 removed, 566 sims, 81.8s): (0.10, 3.01, 0.00) -> (-0.56, 1.01, 0.00) -> (0.56, 1.01, -0.00) -> (0.95, 1.20, 0.17)
PASS level 14 3★ in 4 shot(s) (limit 5, 20/20 removed, 421 sims, 52.8s): (0.25, 1.66, 0.00) -> (-0.27, 1.39, 0.06) -> (-0.97, 1.01, -0.00) -> (0.81, 1.14, 0.00)
PASS level 15 3★ in 4 shot(s) (limit 5, 24/24 removed, 591 sims, 98.5s): (0.00, 2.35, -0.00) -> (0.70, 1.43, -0.00) -> (0.16, 1.43, -0.01) -> (-0.56, 1.56, -0.01)
PASS level 16 3★ in 5 shot(s) (limit 6, 10/10 removed, 605 sims, 88.2s): (-0.50, 2.17, -0.00) -> (-0.00, 1.07, 0.73) -> (0.11, 0.97, -0.41) -> (0.95, 0.87, -0.02) -> (-0.97, 1.07, 0.00)
PASS level 17 3★ in 5 shot(s) (limit 6, 25/25 removed, 689 sims, 81.5s): (-0.60, 1.87, 0.00) -> (-0.81, 1.14, -0.00) -> (-0.00, 1.51, -0.00) -> (0.81, 1.14, -0.00) -> (-0.96, 1.00, -0.56)
PASS level 18 3★ in 5 shot(s) (limit 6, 29/29 removed, 674 sims, 89.4s): (0.55, 1.80, -0.00) -> (-0.11, 0.98, 0.00) -> (-0.55, 1.01, -0.21) -> (-0.57, 1.56, -0.02) -> (0.64, 1.56, -0.02)
PASS level 19 3★ in 5 shot(s) (limit 6, 14/14 removed, 644 sims, 76.6s): (-0.43, 1.32, 0.21) -> (-0.00, 1.07, -0.20) -> (0.00, 1.07, 0.21) -> (-0.20, 0.97, 0.71) -> (0.58, 1.07, 0.59)
PASS level 20 3★ in 6 shot(s) (limit 7, 30/30 removed, 1027 sims, 132.0s): (-0.11, 2.43, -0.15) -> (0.09, 1.82, -0.00) -> (-0.39, 1.82, -0.07) -> (0.70, 1.43, 0.00) -> (0.16, 1.43, -0.01) -> (-0.56, 1.56, -0.01)
PASS level 21 3★ in 5 shot(s) (limit 6, 23/23 removed, 484 sims, 61.6s): (-0.31, 2.43, 0.00) -> (0.00, 1.50, -0.00) -> (0.10, 0.98, -0.00) -> (-0.63, 1.20, 0.61) -> (0.68, 1.05, 0.56)
PASS level 22 3★ in 5 shot(s) (limit 6, 27/27 removed, 464 sims, 98.6s): (-0.29, 2.65, 0.00) -> (-0.31, 1.42, 0.00) -> (0.10, 0.98, 0.80) -> (0.92, 0.97, 0.34) -> (-0.85, 1.14, -0.03)
PASS level 23 3★ in 5 shot(s) (limit 6, 23/23 removed, 569 sims, 93.1s): (-0.37, 1.79, -0.00) -> (0.49, 1.90, 0.00) -> (-0.00, 1.20, -0.06) -> (0.52, 1.47, -0.01) -> (-0.55, 1.14, -0.01)
PASS level 24 3★ in 5 shot(s) (limit 6, 13/13 removed, 959 sims, 161.9s): (-0.52, 2.08, -0.00) -> (0.36, 1.82, 0.00) -> (-0.07, 0.97, 0.49) -> (0.61, 0.98, -0.09) -> (0.89, 2.60, 0.11)
PASS level 25 3★ in 6 shot(s) (limit 7, 20/20 removed, 692 sims, 84.2s): (-0.31, 2.35, 0.00) -> (0.15, 0.90, -0.51) -> (-0.72, 1.20, 0.32) -> (0.65, 1.01, 0.00) -> (0.26, 0.88, -0.12) -> (0.30, 1.43, -0.03)
PASS level 26 3★ in 5 shot(s) (limit 6, 14/14 removed, 574 sims, 67.6s): (0.46, 1.43, 0.00) -> (-0.06, 1.31, -0.02) -> (-0.18, 0.97, -0.00) -> (-0.18, 0.87, -0.00) -> (0.78, 1.01, -0.01)
PASS level 27 3★ in 4 shot(s) (limit 5, 12/12 removed, 786 sims, 127.6s): (-0.21, 2.25, -0.00) -> (0.28, 1.96, -0.00) -> (-0.12, 1.01, 0.00) -> (0.42, 1.12, -0.13)
PASS level 28 3★ in 6 shot(s) (limit 7, 24/24 removed, 607 sims, 75.4s): (-0.60, 1.55, 0.00) -> (0.60, 1.42, -0.01) -> (0.01, 0.89, -0.01) -> (0.11, 1.05, -0.70) -> (0.70, 1.14, -0.07) -> (-0.45, 1.20, 0.64)
PASS level 29 3★ in 6 shot(s) (limit 7, 22/22 removed, 602 sims, 75.3s): (-0.20, 0.97, 0.70) -> (0.30, 1.30, -0.00) -> (0.60, 0.97, -0.55) -> (0.29, 1.01, -0.17) -> (0.08, 1.01, -0.63) -> (1.39, 0.94, -0.46)
PASS level 30 3★ in 7 shot(s) (limit 8, 28/28 removed, 1500 sims, 226.2s): (-0.75, 2.24, -0.00) -> (0.75, 2.24, -0.00) -> (-0.52, 1.84, -0.00) -> (-0.42, 1.46, 0.01) -> (0.24, 2.13, 0.02) -> (0.00, 1.43, -0.01) -> (0.33, 1.09, 0.60)
PASS level 31 3★ in 4 shot(s) (limit 5, 19/19 removed, 816 sims, 128.8s): (-0.31, 0.97, -0.00) -> (-0.83, 2.21, -0.00) -> (-0.00, 1.93, -0.00) -> (0.17, 1.67, 0.01)
PASS level 32 3★ in 5 shot(s) (limit 6, 14/14 removed, 849 sims, 102.0s): (-0.72, 1.43, -0.00) -> (0.53, 1.40, 0.00) -> (-0.59, 1.39, -0.01) -> (-0.84, 0.88, -0.00) -> (0.85, 1.85, -0.01)
PASS level 33 3★ in 5 shot(s) (limit 6, 25/25 removed, 699 sims, 93.2s): (0.07, 1.82, 0.00) -> (-0.76, 2.10, -0.05) -> (0.83, 1.43, -0.00) -> (-0.32, 0.98, -0.00) -> (0.43, 0.87, -0.00)
PASS level 34 3★ in 5 shot(s) (limit 6, 12/12 removed, 1214 sims, 126.5s): (-0.00, 3.38, 0.00) -> (-0.42, 1.12, -0.00) -> (0.51, 1.12, 0.44) -> (0.30, 1.84, 0.00) -> (0.45, 1.00, -0.90)
PASS level 35 3★ in 6 shot(s) (limit 7, 13/13 removed, 1452 sims, 145.6s): (-0.80, 3.09, -0.00) -> (0.42, 1.11, 0.00) -> (-0.42, 1.11, -0.00) -> (-0.26, 2.23, -0.00) -> (0.76, 2.35, 0.00) -> (-0.00, 1.43, -0.01)
PASS level 36 3★ in 6 shot(s) (limit 7, 27/27 removed, 1287 sims, 177.0s): (0.26, 2.65, 0.16) -> (-0.27, 1.93, -0.20) -> (0.27, 1.93, -0.20) -> (0.26, 1.93, -0.21) -> (-0.27, 0.88, -0.21) -> (-0.01, 0.97, 0.55)
PASS level 37 3★ in 7 shot(s) (limit 8, 26/26 removed, 895 sims, 107.2s): (-0.74, 1.89, 0.00) -> (0.86, 2.63, 0.00) -> (-0.32, 0.98, -0.00) -> (0.53, 1.56, -0.01) -> (-0.53, 1.56, -0.01) -> (0.40, 1.20, 0.70) -> (-0.90, 1.01, -0.03)
PASS level 38 3★ in 8 shot(s) (limit 9, 28/27 removed, 908 sims, 117.3s): (-0.72, 1.56, -0.00) -> (0.16, 1.43, -0.00) -> (0.72, 1.14, -0.00) -> (0.72, 1.01, -0.00) -> (-0.88, 1.01, -0.00) -> (-0.38, 0.90, 0.66) -> (-0.00, 1.14, -0.02) -> (0.01, 0.96, 0.45)
PASS level 39 3★ in 8 shot(s) (limit 9, 30/30 removed, 738 sims, 94.6s): (0.79, 1.81, 0.00) -> (-0.42, 1.07, 0.00) -> (-0.31, 0.97, -0.00) -> (0.53, 0.97, -0.00) -> (-0.21, 1.43, -0.01) -> (0.55, 1.56, -0.02) -> (-0.74, 1.01, -0.01) -> (0.87, 1.14, -0.01)
PASS level 40 3★ in 9 shot(s) (limit 10, 34/34 removed, 1216 sims, 133.8s): (-0.32, 1.05, -0.00) -> (-0.12, 1.43, -0.00) -> (-0.21, 1.85, -0.00) -> (0.45, 1.41, -0.08) -> (-0.12, 1.01, 0.00) -> (0.00, 1.01, -0.46) -> (-0.65, 0.90, -0.38) -> (-0.96, 1.14, -0.12) -> (-0.96, 1.01, -0.22)
PASS level 41 3★ in 6 shot(s) (limit 7, 24/24 removed, 672 sims, 49.5s): (0.70, 1.39, 0.55) -> (-0.79, 1.39, 0.55) -> (0.17, 1.10, 0.72) -> (0.38, 1.10, 0.23) -> (-0.17, 1.10, 0.75) -> (-0.62, 1.14, -0.31)
PASS level 42 3★ in 6 shot(s) (limit 7, 23/23 removed, 617 sims, 64.1s): (0.30, 1.49, -0.10) -> (-0.20, 1.51, -0.30) -> (0.84, 0.86, 0.26) -> (0.61, 0.97, -0.20) -> (0.48, 0.87, -0.22) -> (0.13, 0.94, -0.83)
PASS level 43 3★ in 6 shot(s) (limit 7, 25/25 removed, 897 sims, 141.9s): (-0.36, 1.60, 0.30) -> (0.13, 1.39, 0.30) -> (-0.86, 1.09, 0.22) -> (-0.77, 0.98, -0.24) -> (0.86, 1.09, 0.20) -> (-0.38, 0.92, -0.25)
PASS level 44 3★ in 5 shot(s) (limit 6, 14/14 removed, 544 sims, 98.0s): (-0.43, 1.32, -0.00) -> (0.18, 1.42, 0.14) -> (0.59, 0.88, -0.51) -> (-0.01, 1.00, -0.12) -> (-0.04, 1.12, -0.55)
PASS level 45 3★ in 6 shot(s) (limit 7, 27/27 removed, 747 sims, 144.7s): (0.59, 1.65, -0.38) -> (-0.40, 1.65, -0.37) -> (0.10, 0.97, -0.36) -> (-0.13, 0.97, -0.03) -> (0.08, 1.07, -0.40) -> (0.12, 1.07, -0.50)
PASS level 46 3★ in 7 shot(s) (limit 8, 27/27 removed, 810 sims, 135.0s): (-0.47, 2.26, -0.20) -> (0.47, 1.80, 0.00) -> (-0.59, 1.52, -0.07) -> (0.12, 1.00, -0.04) -> (-0.58, 0.88, -0.21) -> (-0.67, 1.14, -0.59) -> (-0.81, 1.14, -0.39)
PASS level 47 3★ in 6 shot(s) (limit 7, 13/13 removed, 697 sims, 94.6s): (0.00, 1.71, -0.30) -> (0.02, 1.47, 0.35) -> (0.60, 0.87, 0.40) -> (0.72, 1.07, 0.25) -> (-0.38, 1.01, 0.58) -> (-0.88, 1.07, -0.08)
PASS level 48 3★ in 8 shot(s) (limit 9, 25/25 removed, 568 sims, 84.4s): (0.00, 0.88, -0.55) -> (-0.39, 1.14, 0.17) -> (-0.06, 1.12, -0.16) -> (0.15, 1.01, -0.79) -> (0.13, 1.06, -0.37) -> (0.34, 1.22, -0.53) -> (-0.63, 1.06, 0.44) -> (-0.60, 1.06, -0.36)
PASS level 49 3★ in 5 shot(s) (limit 6, 11/11 removed, 639 sims, 90.0s): (-0.32, 1.67, 0.00) -> (0.55, 0.92, -0.00) -> (0.57, 0.92, -0.22) -> (-0.13, 0.95, 0.30) -> (-0.33, 0.92, -0.33)
PASS level 50 3★ in 10 shot(s) (limit 11, 32/32 removed, 1279 sims, 177.2s): (-0.62, 1.54, -0.30) -> (-0.85, 1.28, 0.30) -> (0.85, 1.28, 0.30) -> (0.42, 1.00, 0.34) -> (-0.27, 1.47, 0.20) -> (-0.89, 1.01, -0.53) -> (0.36, 1.01, 0.63) -> (-0.91, 1.01, -0.62) -> (0.30, 1.01, 0.36) -> (-0.89, 1.00, -0.47)
PASS level 51 3★ in 8 shot(s) (limit 9, 29/29 removed, 888 sims, 124.7s): (0.33, 1.65, -0.45) -> (-0.12, 1.45, 0.32) -> (-0.35, 1.09, -0.44) -> (0.23, 0.97, -0.58) -> (0.41, 1.09, -0.86) -> (-0.54, 0.87, -0.64) -> (-0.22, 1.01, -0.16) -> (0.81, 1.14, 0.22)
PASS level 52 3★ in 6 shot(s) (limit 7, 18/18 removed, 712 sims, 71.3s): (-0.60, 1.70, -0.30) -> (0.72, 1.52, -0.31) -> (-0.12, 1.49, -0.35) -> (-0.54, 1.00, 0.32) -> (-0.02, 1.01, 0.61) -> (-0.31, 1.01, 0.42)
PASS level 53 3★ in 8 shot(s) (limit 9, 35/35 removed, 1228 sims, 191.4s): (-0.50, 1.42, 0.00) -> (0.38, 1.40, -0.52) -> (0.45, 1.00, -0.52) -> (0.70, 1.00, -0.52) -> (-0.02, 1.14, -0.09) -> (0.53, 1.01, -0.16) -> (0.08, 1.01, -0.28) -> (-0.86, 0.98, 0.51)
PASS level 54 3★ in 8 shot(s) (limit 9, 19/19 removed, 1039 sims, 71.7s): (0.36, 1.88, -0.00) -> (0.37, 1.49, -0.01) -> (-0.36, 1.49, -0.02) -> (-0.87, 0.97, 0.37) -> (0.90, 0.97, 0.34) -> (-0.95, 0.97, -0.00) -> (0.97, 0.97, -0.02) -> (-0.41, 1.12, -0.55)
PASS level 55 3★ in 8 shot(s) (limit 9, 32/32 removed, 1033 sims, 114.5s): (0.21, 1.58, 0.12) -> (-0.76, 1.43, -0.30) -> (0.99, 1.00, 0.11) -> (0.54, 1.00, 0.11) -> (-0.99, 1.00, 0.12) -> (-0.45, 0.88, 0.16) -> (0.35, 1.01, 0.36) -> (-0.37, 1.12, -0.71)
PASS level 56 3★ in 9 shot(s) (limit 10, 35/35 removed, 956 sims, 154.7s): (0.15, 1.65, -0.00) -> (-0.14, 1.59, -0.24) -> (0.00, 1.13, -0.00) -> (0.01, 1.22, -0.58) -> (-0.47, 1.38, 0.47) -> (-0.88, 1.01, -0.19) -> (-0.46, 0.98, 0.64) -> (0.70, 1.14, -0.00) -> (0.78, 1.19, 0.14)
PASS level 57 3★ in 6 shot(s) (limit 8, 16/16 removed, 867 sims, 60.3s): (-0.43, 2.12, -0.25) -> (0.63, 1.72, -0.27) -> (-0.55, 1.14, -0.25) -> (0.47, 0.89, 0.38) -> (0.39, 1.01, -0.26) -> (-0.55, 1.01, -0.26)
PASS level 58 3★ in 7 shot(s) (limit 8, 13/13 removed, 830 sims, 72.6s): (-0.42, 1.38, 0.00) -> (0.11, 1.37, 0.09) -> (0.57, 1.54, 0.03) -> (0.39, 1.00, 0.71) -> (0.43, 0.88, -0.12) -> (-0.43, 1.12, 0.06) -> (-0.54, 1.12, -0.69)
PASS level 59 3★ in 10 shot(s) (limit 11, 35/35 removed, 1244 sims, 150.6s): (0.00, 1.94, 0.00) -> (0.28, 1.39, -0.35) -> (-0.31, 1.31, 0.05) -> (-0.86, 0.88, -0.04) -> (-0.40, 0.88, -0.36) -> (0.31, 1.00, -0.31) -> (0.57, 1.00, -0.31) -> (-0.03, 1.14, -0.18) -> (0.92, 1.01, -0.03) -> (-0.93, 0.97, -0.32)
PASS level 60 3★ in 11 shot(s) (limit 12, 38/38 removed, 1567 sims, 289.9s): (-0.50, 1.92, -0.30) -> (0.06, 1.54, -0.31) -> (-0.31, 1.28, 0.36) -> (0.29, 0.97, 0.40) -> (-0.31, 0.97, -0.02) -> (-0.47, 1.01, 0.05) -> (-0.35, 1.01, -0.88) -> (0.20, 1.07, 0.31) -> (0.45, 1.01, 0.08) -> (0.66, 1.14, -0.25) -> (0.76, 1.14, -0.58)
```
`tests/gameplay/slow_solutions_replay.gd`: 60 PASS lines, `solutions replay: 60 level(s), 0 failure(s)`.

`SOLVE_REAL=1 tests/gameplay/slow_solvability.gd` — the real-scene cross-check for 41–60 (not stored as solutions;
41–43 and 45–60 were searched with `SOLVE_EXTRA=2`, which only allows a deeper search when no 3★ line is found):
```
PASS level 41 3★ in 7 shot(s) (limit 7, 24/24 removed, 815 sims, 142.8s): (-0.61, 1.39, 0.55) -> (-0.06, 0.93, 0.63) -> (0.34, 0.90, -0.86) -> (-0.14, 0.94, 0.21) -> (0.37, 1.01, -0.26) -> (-0.58, 1.01, -0.03) -> (-0.44, 1.01, -0.15)
PASS level 42 3★ in 5 shot(s) (limit 7, 23/23 removed, 535 sims, 90.3s): (0.30, 1.49, -0.10) -> (-0.32, 1.53, -0.19) -> (0.84, 0.94, 0.42) -> (-0.53, 0.87, -0.11) -> (-0.53, 1.07, -0.11)
PASS level 43 3★ in 6 shot(s) (limit 7, 25/25 removed, 867 sims, 193.9s): (-0.45, 1.45, 0.30) -> (0.26, 1.42, -0.60) -> (-0.86, 1.09, 0.20) -> (0.86, 1.09, 0.20) -> (0.58, 0.92, -0.34) -> (0.58, 0.92, -0.34)
PASS level 44 3★ in 6 shot(s) (limit 6, 14/14 removed, 697 sims, 119.3s): (-0.43, 1.32, -0.00) -> (0.56, 1.32, -0.43) -> (-0.66, 1.00, 0.42) -> (0.37, 1.12, -0.43) -> (0.04, 0.88, -0.67) -> (-0.20, 0.88, -0.28)
PASS level 45 3★ in 5 shot(s) (limit 7, 27/27 removed, 724 sims, 186.9s): (-0.17, 2.19, -0.08) -> (0.40, 1.26, -0.38) -> (0.16, 1.01, -0.74) -> (0.00, 1.14, -0.75) -> (0.00, 1.14, -0.77)
PASS level 46 3★ in 7 shot(s) (limit 8, 27/27 removed, 735 sims, 174.6s): (-0.43, 1.65, 0.00) -> (0.20, 1.45, 0.01) -> (0.00, 1.12, 0.00) -> (-0.84, 1.32, -0.00) -> (-0.58, 0.88, -0.21) -> (-0.68, 1.14, -0.60) -> (-0.96, 1.01, -0.38)
PASS level 47 3★ in 6 shot(s) (limit 7, 13/13 removed, 1017 sims, 260.9s): (-0.00, 1.46, -0.30) -> (0.51, 1.85, -0.36) -> (0.72, 1.11, -0.41) -> (-0.11, 1.47, 0.15) -> (-0.70, 0.97, 0.44) -> (0.88, 0.97, -0.16)
PASS level 48 3★ in 6 shot(s) (limit 9, 25/25 removed, 502 sims, 90.8s): (-0.00, 0.88, -0.55) -> (-0.68, 2.11, 0.55) -> (-0.28, 1.11, 0.29) -> (0.44, 1.22, 0.47) -> (-0.05, 1.12, -0.20) -> (0.16, 1.01, -0.87)
PASS level 49 3★ in 6 shot(s) (limit 6, 11/11 removed, 727 sims, 122.2s): (-0.32, 1.67, 0.00) -> (0.30, 0.90, 0.74) -> (-0.15, 0.90, 0.75) -> (0.73, 1.17, -0.16) -> (-0.50, 0.96, 0.36) -> (-0.86, 0.90, 0.13)
PASS level 50 3★ in 11 shot(s) (limit 11, 32/32 removed, 1222 sims, 249.8s): (0.62, 1.54, -0.30) -> (-0.64, 1.14, -0.30) -> (-0.77, 1.10, 0.30) -> (-0.85, 1.28, 0.30) -> (0.46, 1.46, -0.43) -> (-0.50, 1.00, -0.10) -> (0.12, 0.95, -0.67) -> (-0.53, 1.00, -0.71) -> (0.27, 1.00, -0.94) -> (-0.12, 1.01, -0.04) -> (0.53, 1.01, -0.29)
PASS level 51 3★ in 8 shot(s) (limit 9, 29/29 removed, 868 sims, 198.3s): (-0.33, 1.48, -0.45) -> (0.50, 1.10, -0.89) -> (-0.01, 1.07, -0.32) -> (0.72, 1.14, -0.03) -> (-0.35, 1.09, -0.46) -> (-0.45, 0.98, -0.47) -> (0.15, 1.01, -0.31) -> (-0.00, 1.14, -0.73)
PASS level 52 3★ in 5 shot(s) (limit 7, 18/18 removed, 644 sims, 142.0s): (-0.64, 1.52, -0.30) -> (0.47, 1.58, -0.31) -> (0.45, 1.00, 0.36) -> (0.04, 1.12, -0.14) -> (0.12, 0.88, -0.43)
PASS level 53 3★ in 9 shot(s) (limit 9, 35/35 removed, 1416 sims, 351.8s): (-0.62, 1.85, -0.52) -> (-0.64, 1.74, -0.02) -> (0.19, 1.29, 0.56) -> (-0.00, 1.14, -0.00) -> (0.16, 1.01, -0.21) -> (0.90, 1.07, 0.03) -> (0.10, 1.01, -0.40) -> (-0.66, 0.98, 0.51) -> (-0.68, 1.14, -0.18)
PASS level 54 3★ in 7 shot(s) (limit 9, 19/19 removed, 940 sims, 139.4s): (-0.43, 1.66, 0.00) -> (0.36, 1.49, -0.01) -> (0.00, 1.49, -0.10) -> (0.87, 0.97, 0.37) -> (0.96, 0.97, 0.01) -> (-0.88, 0.97, 0.38) -> (-0.96, 0.97, 0.00)
PASS level 55 3★ in 7 shot(s) (limit 9, 32/32 removed, 860 sims, 152.3s): (-0.12, 1.43, 0.12) -> (0.29, 1.52, 0.27) -> (-0.55, 1.00, -0.30) -> (-0.71, 1.00, -0.47) -> (0.85, 1.00, 0.13) -> (0.29, 1.01, 0.41) -> (-0.66, 0.88, -0.47)
PASS level 56 3★ in 7 shot(s) (limit 10, 35/35 removed, 715 sims, 143.6s): (0.06, 1.65, -0.00) -> (-0.66, 1.39, 0.22) -> (0.85, 1.01, -0.01) -> (-0.12, 1.01, -0.00) -> (0.55, 0.98, 0.51) -> (-0.87, 1.01, -0.10) -> (-0.44, 1.09, 0.31)
PASS level 57 3★ in 8 shot(s) (limit 8, 16/16 removed, 918 sims, 118.2s): (0.43, 2.12, -0.25) -> (0.53, 1.03, 0.41) -> (0.10, 1.18, 0.04) -> (-0.49, 1.52, -0.35) -> (0.01, 1.14, 0.63) -> (0.72, 1.01, -0.36) -> (0.78, 1.01, -0.74) -> (-0.75, 0.95, 0.09)
PASS level 58 3★ in 7 shot(s) (limit 8, 13/13 removed, 760 sims, 106.9s): (0.42, 1.38, 0.00) -> (-0.40, 1.32, -0.00) -> (-0.43, 1.12, -0.07) -> (-0.41, 1.00, -0.35) -> (-0.82, 1.53, -0.09) -> (0.54, 1.00, 0.05) -> (0.96, 1.01, -0.03)
PASS level 59 3★ in 10 shot(s) (limit 11, 35/35 removed, 1204 sims, 226.7s): (-0.00, 1.94, 0.00) -> (0.01, 1.15, -0.39) -> (0.30, 1.40, -0.34) -> (-0.40, 0.87, 0.10) -> (-0.60, 0.88, -0.68) -> (0.42, 1.07, 0.12) -> (0.94, 1.01, 0.00) -> (-0.89, 1.14, -0.00) -> (-0.12, 1.01, -0.09) -> (-0.15, 1.01, -0.99)
PASS level 60 3★ in 11 shot(s) (limit 12, 38/38 removed, 1442 sims, 283.8s): (0.36, 2.14, 0.00) -> (0.14, 1.32, 0.33) -> (-0.31, 1.47, -0.19) -> (0.18, 0.97, 0.38) -> (-0.08, 0.97, 0.03) -> (0.19, 1.07, -0.01) -> (0.32, 0.97, -0.37) -> (0.00, 1.14, -0.97) -> (-0.66, 1.14, 0.06) -> (-0.68, 0.88, -0.02) -> (-0.73, 0.88, -0.35)
```

Not run / not done: any device build, a human play-test of the thresholds, a Compatibility-renderer check, a real-scene
search for levels 1–40, renders of alpine levels other than the 20 start poses and the shots of 45, 50, 60.

## Alpine generator lab (M0)

The seed-41 reference chapter uses lab IDs 9100–9119. Its recipe rebuilds with the existing layout tool. The generation command, novelty thresholds and opt-in Godot pass-rate benchmark are documented in [the generator README](../../tools/gameplay/gen/README.md).
