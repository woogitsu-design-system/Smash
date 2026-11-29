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
