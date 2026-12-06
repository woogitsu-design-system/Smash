"""Layout-tool side of the lower_height goal (recipe token `lower(n, y)`): the same rope checks as LevelLoader."""

import sys
import unittest
from pathlib import Path

GAMEPLAY = Path(__file__).resolve().parents[2] / "tools/gameplay"
sys.path.insert(0, str(GAMEPLAY))

import layout_tool as layout  # noqa: E402
import level_recipes as recipes  # noqa: E402

# a counting crate on a non-counting sandbag (top 1.44) and a counting can on the table (top 1.269)
LAYERS = ["sandbag@-0.4,0.3! soda_blue@0.4,0", "wood_crate@-0.4,0.3"]


def spec(goal):
    return {"id": 9100, "world": "harbor", "title": "t", "goal": goal, "shots": 3, "stars": (2, 3), "layers": LAYERS}


class LowerHeightLayoutTest(unittest.TestCase):
    def setUp(self):
        self.products = layout.load_products()
        self.placed = layout.build_layout(LAYERS, self.products)

    def errors(self, goal):
        return layout.validate_spec(spec(goal), self.placed, self.products)

    def test_token_and_level_json(self):
        goal = recipes.lower(2, 1.2)
        self.assertEqual(goal, {"type": "lower_height", "required": 2, "line_y": 1.2})
        self.assertEqual(self.errors(goal), [])
        self.assertEqual(layout.counting_items(spec(goal), self.placed, self.products), 2)
        level = layout.to_level_json(spec(goal), self.placed, self.products)
        self.assertEqual(level["goal"], {"type": "lower_height", "required": 2, "line_y": 1.2})

    def test_rope_errors(self):
        self.assertIn("goal.line_y (a number) is required for lower_height",
                      self.errors({"type": "lower_height", "required": 2}))
        for y in (0.84, 1.45):   # on the table / above the top of the layout (1.44)
            with self.subTest(line_y=y):
                self.assertTrue(any("must be above the table top" in e for e in self.errors(recipes.lower(2, y))))
        low = self.errors(recipes.lower(2, 1.3))   # the can (top 1.269) already starts below the rope
        self.assertEqual(len(low), 1)
        self.assertIn("p02", low[0])
        self.assertIn("goal.line_y is only used by lower_height",
                      self.errors({"type": "remove_count", "required": 2, "line_y": 1.2}))


if __name__ == "__main__":
    unittest.main()
