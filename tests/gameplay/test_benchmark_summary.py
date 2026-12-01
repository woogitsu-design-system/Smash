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
from benchmark import run_benchmark, solve_passed, write_summary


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


    def test_solve_result_requires_complete_native_marker(self):
        path = Path("solve.log")
        win = "PASS level 9100 3★ in 2 shot(s) (limit 6, 6/6 removed, 121 sims, 0.1s): (1.00, 1.00, 1.00)"
        low_stars = "FAIL level 9100 solved but only 2★ in 7 shots (3★ limit 6): (1.00, 1.00, 1.00)"
        self.assertTrue(solve_passed(win, 0, "9100", path))
        self.assertFalse(solve_passed(low_stars, 1, "9100", path))
        for line, code in (("PASS level 9100 3★fake", 0), (low_stars.split(":")[0] + ":", 1), (win, 1)):
            with self.subTest(line=line, code=code):
                with self.assertRaisesRegex(RuntimeError, "Invalid solve result: solve.log"):
                    solve_passed(line, code, "9100", path)

    def test_solve_errors_do_not_become_cached_f7_rejections(self):
        entries = [{"id": uid, "draw": 1, "target": 5} for uid in range(9100, 9103)]
        valid_miss = "FAIL level {level} no solution within 6 shots (best 5/6 removed, 121 sims, 0.1s) "
        first_logs = {
            "9100": valid_miss.format(level=9100),
            "9101": 'FAIL level 9101: invalid data ["level file is missing"]',
            "9102": "FAIL level 9102 no solution within 6 shots (best ?/? removed, 0 sims, 0.0s) level failed to load",
        }
        attempts = []
        recovering = False

        def fake_run(command, **kwargs):
            if "-s" not in command:
                return subprocess.CompletedProcess(command, 0)
            script_at = command.index("-s")
            script, _, level = command[script_at + 1 : script_at + 4]
            if script.endswith("/test_stability.gd"):
                line, code = f"PASS level {level} stability", 0
            elif script.endswith("/removal_profile.gd"):
                line = (f"PROFILE L{level} objects=24 counting=7 required=6 stars=6/9  "
                        "removed-after-shot=[2, 3, 4, 5, 6, 7]  (300 sims, 1s)")
                code = 0
            elif script.endswith("/slow_solvability.gd"):
                attempts.append(level)
                line = valid_miss.format(level=level) if recovering else first_logs[level]
                loaded_levels = 0 if line.startswith(f"FAIL level {level}: invalid data") else 1
                line += f"\nsolvability: {loaded_levels} level(s), 1 failure(s)"
                code = 1
            else:
                self.fail(f"Unexpected native stage: {script}")
            kwargs["stdout"].write(line + "\n")
            return subprocess.CompletedProcess(command, code)

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "output"
            box = Path(directory) / "box"
            out.mkdir()
            (box / "tests/gameplay/levels").mkdir(parents=True)
            (out / "generation.json").write_text(json.dumps({"seed": 41, "levels": entries}))
            specs = [
                {"id": entry["id"], "layers": [], "goal": {"type": "remove_count", "required": 6}}
                for entry in entries
            ]
            (out / "chapter_03.py").write_text(f"LEVELS = {specs!r}\n")
            for entry in entries:
                (out / f"level_{entry['id']}.json").write_text("{}")

            def calibrated(spec, _items, _catalog):
                return {"id": spec["id"], "goal": spec["goal"], "stars": {"three_star_max_shots": 6}}

            with (
                patch("benchmark.run_fingerprint", return_value={}),
                patch("benchmark.layout.load_products", return_value={}),
                patch("benchmark.layout.build_layout", return_value=[]),
                patch("benchmark.layout.counting_items", return_value=7),
                patch("benchmark.layout.to_level_json", side_effect=calibrated),
                patch("benchmark.subprocess.run", side_effect=fake_run),
            ):
                with self.assertRaisesRegex(RuntimeError, "Benchmark incomplete"):
                    run_benchmark(out, entries, 5, False, box, targeted=True)
                self.assertEqual(attempts, ["9100", "9101", "9102"])
                result = json.loads((out / "benchmark.json").read_text())
                self.assertEqual((result["validated"], result["errors"], result["passed"]), (1, 2, 0))
                self.assertIsNone(result["pass_fraction_after_static"])
                self.assertEqual(result["levels"][0]["failed_filter"], 7)
                for row in result["levels"][1:]:
                    self.assertTrue(row["error"])
                    self.assertNotEqual(row.get("failed_filter"), 7)

                recovering = True
                run_benchmark(out, entries, 5, True, box, targeted=True)
                self.assertEqual(attempts, ["9100", "9101", "9102", "9101", "9102"])
                result = json.loads((out / "benchmark.json").read_text())
                self.assertEqual((result["validated"], result["errors"], result["passed"]), (3, 0, 0))
                self.assertEqual([row["failed_filter"] for row in result["levels"]], [7, 7, 7])


if __name__ == "__main__":
    unittest.main()
