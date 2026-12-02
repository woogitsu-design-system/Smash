"""Compare seed-41 controls and both directions of the spread grammar's novelty gate."""

import json
import runpy
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

GENERATOR = Path(__file__).resolve().parents[2] / "tools/gameplay/gen"
sys.path.insert(0, str(GENERATOR))

import alpine_lab as lab
from geometry import distance, signature


class SpreadGrammarTest(unittest.TestCase):
    def test_paired_chapter(self):
        catalog = lab.layout.load_products()
        original = runpy.run_path(str(GENERATOR / "chapter_03.py"))["LEVELS"]
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            lab.generate(41, out, "spread")
            revised = runpy.run_path(str(out / "chapter_03.py"))["LEVELS"]
            manifest = json.loads((out / "generation.json").read_text())

        self.assertEqual(sum(entry["draw"] for entry in manifest["levels"]), 2282)
        self.assertEqual(sum(m["attempts"] for m in manifest["mutations"]), 284)
        expected_outcomes = {
            "gate_1": 77, "gate_2": 110, "target_supply": 20,
            "not_grounded": 50, "novelty": 19, "accepted": 7,
        }
        totals = Counter()
        for change in manifest["mutations"]:
            outcomes = change["spread_outcomes"]
            proposals, spacing = outcomes["proposals"], outcomes["spacing"]
            self.assertEqual(proposals.keys(), expected_outcomes.keys())
            self.assertEqual(sum(proposals.values()) + (spacing is not None), change["attempts"])
            self.assertEqual(proposals["accepted"], int(change["accepted"]))
            self.assertEqual(spacing is not None, "spacing_proposal" in change)
            totals.update(proposals)
        self.assertEqual(totals, expected_outcomes)
        refinements = [m for m in manifest["mutations"] if "spacing_proposal" in m]
        self.assertEqual([m["id"] for m in refinements], [9107])
        self.assertEqual(refinements[0]["spread_outcomes"]["spacing"], "accepted")
        self.assertEqual(refinements[0]["spacing_proposal"], {
            "from_x": 0.66, "to_x": -0.22, "z": 0.55, "accepted": True,
        })
        self.assertEqual(revised[7]["layers"][-1], "jam_red@-0.22,0.55")
        self.assertTrue(any(m["accepted"] for m in manifest["mutations"]))
        self.assertTrue(any(m["attempts"] and not m["accepted"] for m in manifest["mutations"]))
        self.assertEqual(len(revised), len(original))
        recent, chapter, global_min = manifest["thresholds"]
        signatures = []
        for before, after, change, entry in zip(original, revised, manifest["mutations"], manifest["levels"]):
            self.assertEqual(before["id"], entry["id"])
            self.assertEqual(change["id"], entry["id"])
            if change["accepted"]:
                self.assertGreaterEqual(change["targets"], change["original_targets"] + 2)
                self.assertEqual(after["stars"], before["stars"])
                self.assertEqual(after["goal"]["type"], before["goal"]["type"])
            else:
                self.assertEqual(after, before)
            items = lab.layout.build_layout(after["layers"], catalog)
            sig = signature(items, catalog)
            distances = [distance(sig, other) for other in signatures]
            self.assertEqual(distances, entry["chapter_distances"])
            self.assertGreaterEqual(min(distances, default=1), max(chapter, global_min))
            self.assertGreaterEqual(min(distances[-5:], default=1), recent)
            signatures.append(sig)


if __name__ == "__main__":
    unittest.main()
