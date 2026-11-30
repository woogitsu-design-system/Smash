"""Check the generator's optional placement skip after a known layout warning."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

GAMEPLAY = Path(__file__).resolve().parents[2] / "tools/gameplay"
sys.path.insert(0, str(GAMEPLAY))

import layout_tool as layout


class LayoutWarningTest(unittest.TestCase):
    def test_skip_preserves_default_geometry_and_delayed_errors(self):
        catalog = layout.load_products()
        base = ["ice_cube@1.10,0", "jam_red@0,0"]
        with_suffix = [*base, "jam_red@0,0^"]
        full = layout.build_layout(with_suffix, catalog)
        self.assertIn("footprint leaves the table", full[0].warnings)
        self.assertEqual(full[2].supports, ["p02"])
        self.assertAlmostEqual(full[2].bottom, full[1].top)

        with patch.object(layout, "_footprint_overlap", wraps=layout._footprint_overlap) as overlap:
            brief = layout.build_layout(with_suffix, catalog, skip_placement_after_warning=True)
        overlap.assert_not_called()
        self.assertEqual(brief[0], full[0])
        self.assertEqual([(item.item_id, item.product_id, item.counts, item.protected) for item in brief],
                         [(item.item_id, item.product_id, item.counts, item.protected) for item in full])

        bad_radius = {**catalog, "jam_red": {**catalog["jam_red"], "collider_radius": "bad"}}
        cases = (([*base, "unknown@0,0"], catalog, ValueError), (with_suffix, bad_radius, TypeError))
        for layers, products, error in cases:
            with self.subTest(layers=layers, error=error):
                with self.assertRaises(error) as complete:
                    layout.build_layout(layers, products)
                with self.assertRaises(error) as shortened:
                    layout.build_layout(layers, products, skip_placement_after_warning=True)
                self.assertEqual(shortened.exception.args, complete.exception.args)


if __name__ == "__main__":
    unittest.main()
