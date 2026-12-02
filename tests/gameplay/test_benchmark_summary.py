"""Check benchmark reports and resume behavior without running Godot."""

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



def stability_output(level, *, long, passed=True):
    duration = "20.0" if long else "3.5"
    verdict, displacement, horizontal, vertical, worst = (
        ("PASS", "1.07", "1.0", "0.4", "")
        if passed
        else ("FAIL", "12.22", "12.0", "2.3", "  worst=p32(ice_cube)")
    )
    failures = int(not passed)
    return (
        f"LAB level {level} max displacement {displacement} mm\n"
        f"{verdict} level {level} stability: 24 objects, {duration} s, "
        f"max move h={horizontal} mm v={vertical} mm, max tilt 0.04 deg, "
        f"removed=0 damaged=0 state=READY{worst}\n"
        f"stability: 1 level(s), {failures} failure(s)",
        failures,
    )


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
                    line, code = stability_output(uid, long=long, passed=(uid, long) != ("9102", True))
                    kwargs["stdout"].write(line + "\n")
                    return subprocess.CompletedProcess(command, code)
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
            self.assertNotIn("profile_calibration", summary["levels"][1])
            self.assertFalse(summary["levels"][2]["long_settle_passed"])



    def test_stability_load_errors_are_not_cached_as_f4(self):
        entries = [{"id": uid, "draw": 1, "target": 5} for uid in range(9100, 9104)]
        measured_fails = {("9100", False), ("9102", True)}
        invalid_loads = {("9101", False), ("9103", True)}
        settling = []
        profiled = []
        recovering = False

        def fake_run(command, **kwargs):
            if "-s" not in command:
                return subprocess.CompletedProcess(command, 0)
            script_at = command.index("-s")
            script, _, level = command[script_at + 1 : script_at + 4]
            if script.endswith("/test_stability.gd"):
                long = kwargs["env"]["LAB_LONG_SETTLE"] == "1"
                stage = (level, long)
                settling.append(stage)
                if not recovering and stage in invalid_loads:
                    line = f"FAIL level {level}: level data invalid\nstability: 1 level(s), 1 failure(s)"
                    code = 1
                else:
                    line, code = stability_output(level, long=long, passed=stage not in measured_fails)
            elif script.endswith("/removal_profile.gd"):
                profiled.append(level)
                counts = [4, 5, 6, 6, 7] if level == "9101" else [2, 6, 5, 6, 7]
                line = (f"PROFILE L{level} objects=24 counting=7 required=6 stars=6/9  "
                        f"removed-after-shot={counts}  (300 sims, 1s)")
                code = 0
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

            with (
                patch("benchmark.run_fingerprint", return_value={}),
                patch("benchmark.layout.load_products", return_value={}),
                patch("benchmark.layout.build_layout", return_value=[]),
                patch("benchmark.layout.counting_items", return_value=7),
                patch("benchmark.subprocess.run", side_effect=fake_run),
            ):
                with self.assertRaisesRegex(RuntimeError, "Benchmark incomplete"):
                    run_benchmark(out, entries, 5, False, box, targeted=True)
                self.assertEqual(settling, [
                    ("9100", False), ("9101", False), ("9102", False), ("9102", True),
                    ("9103", False), ("9103", True),
                ])
                self.assertEqual(profiled, [])
                result = json.loads((out / "benchmark.json").read_text())
                self.assertEqual((result["validated"], result["errors"], result["passed"]), (2, 2, 0))
                self.assertIsNone(result["pass_fraction_after_static"])
                for row in result["levels"][::2]:
                    self.assertEqual(row["failed_filter"], 4)
                    self.assertNotIn("error", row)
                for row in result["levels"][1::2]:
                    self.assertTrue(row["error"])
                    self.assertNotEqual(row.get("failed_filter"), 4)
                    self.assertFalse(row["long_settle_passed"])

                recovering = True
                settling.clear()
                run_benchmark(out, entries, 5, True, box, targeted=True)
                self.assertEqual(settling, [("9101", False), ("9101", True), ("9103", False), ("9103", True)])
                self.assertEqual(profiled, ["9101", "9103"])
                result = json.loads((out / "benchmark.json").read_text())
                self.assertEqual((result["validated"], result["errors"], result["passed"]), (4, 0, 0))
                self.assertEqual([row["failed_filter"] for row in result["levels"]], [4, 5, 4, 6])
                self.assertTrue(all(row["long_settle_passed"] for row in result["levels"][1::2]))
                for row, depth in zip(result["levels"][1::2], [3, 2]):
                    self.assertEqual(row["profile_calibration"], {
                        "counting_total": 7,
                        "target_depth": 5,
                        "computed_required": 6,
                        "first_crossing": depth,
                    })
                    self.assertNotIn("required", row)
                    recorded = json.loads((out / str(row["id"]) / "result.json").read_text())
                    self.assertEqual(recorded, row)
                for row in result["levels"][::2]:
                    self.assertNotIn("profile_calibration", row)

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
                line, code = stability_output(level, long=kwargs["env"]["LAB_LONG_SETTLE"] == "1")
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
                for row in result["levels"]:
                    self.assertEqual(row["profile_calibration"]["computed_required"], row["required"])
                    self.assertEqual(row["profile_calibration"]["first_crossing"], 5)


    def test_resume_requires_proof_from_the_current_solve(self):
        level = 9100
        entry = {"id": level, "draw": 1, "target": 5}
        recipe = {"id": level, "layers": [], "goal": {"type": "remove_count", "required": 6}}
        aims = [[1.0, 1.0, -0.5], [0.5, 1.0, -0.5], [0.0, 1.0, -0.5], [-0.5, 1.0, -0.5]]
        proof_bytes = (json.dumps({
            "level": level, "solved": True, "stars": 3, "shots_used": 4,
            "three_star_max_shots": 6, "removed": 6, "required": 6,
            "sims": 250, "seconds": 1.0, "hash": "e" * 64, "physics": {}, "shots": aims,
        }) + "\n").encode()
        proof_name = f"solution_{level}.json"
        solve_calls = 0
        replayed_proofs = []

        def fake_run(command, **kwargs):
            nonlocal solve_calls
            if "-s" not in command:
                return subprocess.CompletedProcess(command, 0)
            script = command[command.index("-s") + 1]
            code = 0
            if script.endswith("/test_stability.gd"):
                line, code = stability_output(level, long=kwargs["env"]["LAB_LONG_SETTLE"] == "1")
            elif script.endswith("/removal_profile.gd"):
                line = ("PROFILE L9100 objects=24 counting=7 required=6 stars=6/9  "
                        "removed-after-shot=[2, 3, 4, 5, 6, 7]  (300 sims, 1s)")
            elif script.endswith("/slow_solvability.gd"):
                solve_calls += 1
                height = 2 if solve_calls == 2 else 1
                points = " -> ".join(f"({x:.2f}, {height:.2f}, {z:.2f})" for x, _, z in aims)
                line = (f"PASS level {level} 3★ in 4 shot(s) (limit 6, 6/6 removed, 250 sims, 1.0s): {points}"
                        "\nsolvability: 1 level(s), 0 failure(s)")
                if solve_calls != 2:
                    (Path(command[-1]) / proof_name).write_bytes(proof_bytes)
            elif script.endswith("/replay_progress.gd"):
                replayed_proofs.append(Path(command[-1]).read_bytes())
                if len(replayed_proofs) == 1:
                    line, code = "Replay failed: level failed to load", 1
                else:
                    line = 'REPLAY {"removed":[1,3,4,6],"won":true}'
            else:
                self.fail(f"Unexpected native stage: {script}")
            kwargs["stdout"].write(line + "\n")
            return subprocess.CompletedProcess(command, code)

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "output"
            box = Path(directory) / "box"
            out.mkdir()
            (box / "tests/gameplay/levels").mkdir(parents=True)
            (out / "generation.json").write_text(json.dumps({"seed": 41, "levels": [entry]}))
            (out / "chapter_03.py").write_text(f"LEVELS = {[recipe]!r}\n")
            (out / f"level_{level}.json").write_text("{}")
            slot = out / str(level)
            calibrated = {"id": level, "goal": recipe["goal"], "stars": {"three_star_max_shots": 6}}

            with (
                patch("benchmark.run_fingerprint", return_value={}),
                patch("benchmark.layout.load_products", return_value={}),
                patch("benchmark.layout.build_layout", return_value=[]),
                patch("benchmark.layout.counting_items", return_value=7),
                patch("benchmark.layout.to_level_json", return_value=calibrated),
                patch("benchmark.subprocess.run", side_effect=fake_run),
            ):
                with self.assertRaisesRegex(RuntimeError, "Benchmark incomplete"):
                    run_benchmark(out, [entry], 5, False, box, targeted=True)
                self.assertEqual((slot / proof_name).read_bytes(), proof_bytes)
                self.assertEqual(replayed_proofs, [proof_bytes])

                # The resumed solve reports a different line and leaves no proof for that invocation.
                with self.assertRaisesRegex(RuntimeError, "Benchmark incomplete"):
                    run_benchmark(out, [entry], 5, True, box, targeted=True)
                self.assertEqual(solve_calls, 2)
                self.assertEqual(replayed_proofs, [proof_bytes])
                self.assertIn("(1.00, 2.00, -0.50)", (slot / "solve.log").read_text())
                result = json.loads((slot / "result.json").read_text())
                self.assertTrue(result["error"])
                self.assertNotIn("three_star_replay", result)
                summary = json.loads((out / "benchmark.json").read_text())
                self.assertEqual((summary["validated"], summary["errors"], summary["passed"]), (0, 1, 0))

                # A freshly written proof may have exactly the same bytes as the earlier one.
                run_benchmark(out, [entry], 5, True, box, targeted=True)
                self.assertEqual(solve_calls, 3)
                self.assertEqual(replayed_proofs, [proof_bytes, proof_bytes])
                self.assertEqual((slot / proof_name).read_bytes(), proof_bytes)
                result = json.loads((slot / "result.json").read_text())
                self.assertIsNone(result["failed_filter"])
                self.assertIs(result["three_star_replay"], True)


if __name__ == "__main__":
    unittest.main()
