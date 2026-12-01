"""Verify Alpine's one-board shot budget amendment and resume contract."""

from contextlib import nullcontext, redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

GENERATOR = Path(__file__).resolve().parents[2] / "tools/gameplay/gen"
sys.path.insert(0, str(GENERATOR))

import alpine_lab as lab
import benchmark


def cli(out, *args):
    with (
        patch.object(sys, "argv", ["alpine_lab", "--seed", "17", "--out", str(out), *args]),
        redirect_stdout(StringIO()),
        redirect_stderr(StringIO()),
    ):
        lab.main()


class ShotBudgetTest(unittest.TestCase):
    def test_only_selected_budget_changes_after_geometry_amendment(self):
        with tempfile.TemporaryDirectory() as directory:
            control, trial = Path(directory) / "control", Path(directory) / "trial"
            control.mkdir()
            trial.mkdir()
            lab.generate(17, control, "spread", ground_target=9103)
            lab.generate(17, trial, "spread", ground_target=9103, cap_shots=(9103, 9))

            control_meta = json.loads((control / "generation.json").read_bytes())
            trial_meta = json.loads((trial / "generation.json").read_bytes())
            self.assertTrue(control_meta["ground_target"]["accepted"])
            self.assertEqual(trial_meta.pop("cap_shots"), {"id": 9103, "original": 12, "shots": 9})
            self.assertEqual(trial_meta, control_meta)
            controls = sorted(control.glob("level_*.json"))
            self.assertEqual(len(controls), 20)
            self.assertEqual({p.name for p in trial.glob("level_*.json")}, {p.name for p in controls})
            for raw in controls:
                changed = (trial / raw.name).read_bytes()
                if raw.name == "level_9103.json":
                    original, amended = json.loads(raw.read_bytes()), json.loads(changed)
                    self.assertEqual(original["base_shots"], 12)
                    self.assertEqual(amended.pop("base_shots"), 9)
                    self.assertEqual(amended["stars"]["two_star_max_shots"], 9)
                    original.pop("base_shots")
                    self.assertEqual(amended, original)
                else:
                    self.assertEqual(changed, raw.read_bytes(), raw.name)

            original = runpy.run_path(str(control / "chapter_03.py"))["LEVELS"]
            amended = runpy.run_path(str(trial / "chapter_03.py"))["LEVELS"]
            next(recipe for recipe in original if recipe["id"] == 9103)["shots"] = 9
            self.assertEqual(amended, original)

    def test_invalid_budget_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(lab.layout, "load_products") as load:
            out = Path(directory)
            for selection in (
                (9099, 7), (9120, 7), ("9100", 7), (9100.0, 7),
                (9100, True), (9100, 7.0), (9100, 0), (9100, 6), (9100, 9), (9100, 10),
            ):
                with self.subTest(selection=selection), self.assertRaises(ValueError):
                    lab.generate(17, out, cap_shots=selection)
            self.assertEqual(list(out.iterdir()), [])
            load.assert_not_called()

    def test_cli_accepts_a_cap_with_default_grammar(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "v0"
            with patch.object(lab, "generate", return_value=[]) as generate:
                cli(out, "--cap-shots", "9100", "7")
            generate.assert_called_once()
            self.assertIn("v0", generate.call_args.args)
            self.assertEqual(tuple(generate.call_args.kwargs["cap_shots"]), (9100, 7))

    def test_resume_inherits_or_matches_the_exact_saved_amendment(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            (out / "run.json").write_text("{}")
            path = out / "generation.json"
            entry = {"id": 9103}
            metadata = {"seed": 17, "grammar": "spread", "levels": [entry],
                        "cap_shots": {"id": 9103, "original": 12, "shots": 10}}
            path.write_text(json.dumps(metadata))
            resume = ("--benchmark", "--resume", "--level", "9103")
            with (
                patch.object(benchmark, "benchmark_output", side_effect=lambda *args: nullcontext()),
                patch.object(benchmark, "run_benchmark") as runner,
                patch.object(lab, "generate") as generate,
            ):
                cli(out, *resume)
                cli(out, *resume, "--cap-shots", "9103", "10")
                self.assertEqual(runner.call_count, 2)
                for level, shots in (("9104", "10"), ("9103", "11")):
                    with self.subTest(level=level, shots=shots), self.assertRaises(SystemExit) as exited:
                        cli(out, *resume, "--cap-shots", level, shots)
                    self.assertEqual(exited.exception.code, 2)
                del metadata["cap_shots"]
                path.write_text(json.dumps(metadata))
                cli(out, *resume)
                with self.assertRaises(SystemExit) as exited:
                    cli(out, *resume, "--cap-shots", "9103", "10")
                self.assertEqual(exited.exception.code, 2)
                self.assertEqual(runner.call_count, 3)
                generate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
