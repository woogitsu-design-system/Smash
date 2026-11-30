"""Check measured-slot proposal counts without running Godot."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

GAMEPLAY = Path(__file__).resolve().parents[2] / "tools/gameplay"
sys.path[:0] = [str(GAMEPLAY), str(GAMEPLAY / "gen")]
from benchmark import run_benchmark, write_summary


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


    def test_targeted_resume_checks_long_stability_and_keeps_other_slots(self):
        entries = [{"id": uid, "draw": uid - 9099} for uid in range(9100, 9103)]
        generation = {"seed": 41, "levels": entries}
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "output"
            box = Path(directory) / "box"
            out.mkdir()
            (box / "tests/gameplay/levels").mkdir(parents=True)
            (out / "generation.json").write_text(json.dumps(generation))
            (out / "chapter_03.py").write_text("LEVELS = []")
            (out / "run.json").write_text("{}")
            for entry in entries:
                uid = entry["id"]
                (out / f"level_{uid}.json").write_text("{}")
            for uid, gate in [(9100, 5), (9101, 6)]:
                slot = out / str(uid)
                slot.mkdir()
                (slot / "result.json").write_text(json.dumps({"id": uid, "failed_filter": gate}))

            stages = []

            def fake_run(command, **kwargs):
                if "--fixed-fps" in command:
                    uid = command[-1]
                    long = kwargs["env"]["LAB_LONG_SETTLE"] == "1"
                    stages.append((uid, long))
                    verdict = "FAIL" if (uid, long) == ("9102", True) else "PASS"
                    kwargs["stdout"].write(f"{verdict} level {uid} stability\n")
                return subprocess.CompletedProcess(command, 0)

            with (
                patch("benchmark.run_fingerprint", return_value={}),
                patch("benchmark.subprocess.run", side_effect=fake_run),
            ):
                run_benchmark(out, [entries[1]], 5, True, box, targeted=True)
                run_benchmark(out, [entries[1]], 5, True, box, targeted=True)
                self.assertEqual(stages, [("9101", True)])
                run_benchmark(out, [entries[2]], 5, True, box, targeted=True)
                self.assertEqual(stages[-2:], [("9102", False), ("9102", True)])
                with self.assertRaisesRegex(ValueError, "excludes previously measured"):
                    run_benchmark(out, entries[:2], 5, True, box)

            summary = json.loads((out / "benchmark.json").read_text())
            self.assertEqual(summary["attempted_draws"], 6)
            self.assertEqual(summary["validated"], 3)
            self.assertEqual([r["failed_filter"] for r in summary["levels"]], [5, 6, 4])
            self.assertTrue(summary["levels"][1]["long_settle_passed"])
            self.assertFalse(summary["levels"][2]["long_settle_passed"])


if __name__ == "__main__":
    unittest.main()
