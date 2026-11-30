"""Check measured-slot proposal counts without running Godot."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

GAMEPLAY = Path(__file__).resolve().parents[2] / "tools/gameplay"
sys.path[:0] = [str(GAMEPLAY), str(GAMEPLAY / "gen")]
from benchmark import write_summary


class ProposalSummaryTest(unittest.TestCase):
    def test_partial_completed_error_and_control(self):
        entries = [{"id": 9100, "draw": 7}, {"id": 9101, "draw": 14}]
        passed = {"id": 9100, "failed_filter": None}
        failed = {"id": 9101, "failed_filter": 6}
        generation = {
            "seed": 41,
            "grammar": "spread",
            "mutations": [{"id": 9100, "attempts": 2}, {"id": 9101, "attempts": 4}],
        }
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)

            def summary(results, source=generation):
                write_summary(out, entries, source, results)
                return json.loads((out / "benchmark.json").read_text())

            partial = summary([failed])
            self.assertEqual(partial["attempted_draws"], 14)
            self.assertEqual(partial["mutation_attempts"], 4)
            self.assertEqual(partial["total_proposals"], 18)

            completed = summary([passed, failed])
            self.assertEqual(completed["attempted_draws"], 21)
            self.assertEqual(completed["mutation_attempts"], 6)
            self.assertEqual(completed["total_proposals"], 27)
            self.assertEqual(completed["pass_fraction_of_draws"], 1 / 21)
            self.assertEqual(completed["pass_fraction_of_proposals"], 1 / 27)
            self.assertEqual(completed["pass_fraction_after_static"], 1 / 2)

            interrupted = summary([passed, {"id": 9101, "error": "timeout"}])
            self.assertEqual(interrupted["total_proposals"], 27)
            self.assertIsNone(interrupted["pass_fraction_of_proposals"])

            control = summary([passed, failed], {"seed": 41})
            for field in ("grammar", "mutation_attempts", "total_proposals", "pass_fraction_of_proposals"):
                self.assertNotIn(field, control)


if __name__ == "__main__":
    unittest.main()
