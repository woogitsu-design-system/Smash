"""Fixture levels for tests/gameplay (lab ids >= 9000: never indexed, never shipped).

Rebuild after editing:
    python3 tools/gameplay/layout_tool.py --recipes tests/gameplay/levels/fixture_recipes.py --out tests/gameplay/levels build
LevelLoader finds them by id (tests/gameplay/levels/level_<id>.json) when no file of that name is in data/levels/.
"""
import level_recipes as R

LEVELS = []


def level(*args, **kwargs):
    R.level(*args, **kwargs)
    LEVELS.append(R.LEVELS.pop())


# 9001 - level-granted balls + a declared world whose scene may not exist yet (candy_works).
# Three wooden crates carry three cans. A normal ball only cracks a crate; the heavy ball granted for shot 2
# breaks one at once, the burst ball of shot 4 shoves what is left.
level(9001, "candy_works", "Fixture: granted balls", R.count(5), 8, (6, 7), [
    "wood_crate@-0.56 wood_crate@0 wood_crate@0.56",
    "soda_blue@-0.56 soda_lime@0 soda_blue@0.56",
], design="test fixture: ball_sequence {2: heavy, 4: burst}", balls={2: "heavy", 4: "burst"})

# 9002 - a world that is declared in data/worlds.json but has no scene: borrows the look of its fallback_world.
level(9002, "rooftop_fair", "Fixture: world fallback", R.count(2), 4, (2, 3), [
    "cereal_box@-0.3 cereal_box@0.3",
    "soda_blue@0",
], design="test fixture: world without a scene")
# 9301-9304 - lower_height (rope goal, docs/research/harbor_load_line.md, Etap 0). Ids are those of the items.
# Front left: a counting wooden crate (p03) on a sandbag (top 1.44). A ball low into the crate knocks it onto the
# table, where it lies whole with its top at 1.22 - below the rope at 1.35 - without leaving the table.
# Back right: two non-counting wooden crates carry two counting parcels (p05 top 2.06, p06 top 2.26).
# Back centre: a protected glass (p02).
LOAD_LINE = [
    "sandbag@-0.4,0.3! cola_glass@0,-0.75^ wood_crate@0.45,-0.35!",
    "wood_crate@-0.4,0.3 wood_crate@0.45,-0.35!",
    "shipping_box@0.45,-0.35",
    "cookie_pack@0.45,-0.35",
]
level(9301, "harbor", "Fixture: lay it down", R.lower(3, 1.35), 3, (2, 3), LOAD_LINE,
      design="test fixture: lower_height, a crate on a sandbag and a column of two parcels")
# the same layout with a removal goal: a crate knocked onto the table does not count
level(9302, "harbor", "Fixture: lay it down (removal)", R.count(3), 3, (2, 3), LOAD_LINE,
      design="test fixture: 9301 with remove_count")
# the same layout on a turntable (90 degrees after every shot)
level(9303, "harbor", "Fixture: lay it down (turntable)", R.lower(3, 1.35), 3, (2, 3), LOAD_LINE,
      design="test fixture: 9301 on a turntable", turn_step_degrees=90)
# 9304 - "base instead of the top": two counting parcels on two non-counting wooden crates; a ball into the
# bottom crate drops both parcels onto the table below the rope (solver smoke test).
level(9304, "harbor", "Fixture: base instead of the top", R.lower(2, 1.7), 3, (1, 2), [
    "wood_crate@0,-0.3!",
    "wood_crate@0,-0.3!",
    "shipping_box@0,-0.3",
    "cookie_pack@0,-0.3",
], design="test fixture: lower_height solver smoke test")
