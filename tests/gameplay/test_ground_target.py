"""Check the measured ground-target fixture, fallback accounting and resume selection."""

import copy
import hashlib
import json
import runpy
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import patch

GENERATOR = Path(__file__).resolve().parents[2] / "tools/gameplay/gen"
sys.path.insert(0, str(GENERATOR))

import alpine_lab as lab
import benchmark
from ground_target import add_ground_target


class GroundTargetTest(unittest.TestCase):
    def test_measured_fixture_and_control(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            control, trial = root / "control", root / "trial"
            control.mkdir()
            trial.mkdir()
            lab.generate(17, control, "spread")
            lab.generate(17, trial, "spread", 9103)
            control_meta = json.loads((control / "generation.json").read_text())
            trial_meta = json.loads((trial / "generation.json").read_text())
            self.assertNotIn("ground_target", control_meta)
            report = trial_meta["ground_target"]
            self.assertEqual((report["attempts"], report["total_proposals"]), (90, 105))
            self.assertEqual(report["attempts"], 1 + sum(report["rejected"].values()))
            self.assertEqual(report["fixture_sha256"],
                             "8fd86752f98aa34247ad68fa6cd09c1f1cf106bfed0e11dca777b4526768f379")
            for a, b in zip(control_meta["mutations"], trial_meta["mutations"]):
                name = lab.layout.level_file_name(a["id"])
                if a["id"] == report["id"]:
                    self.assertEqual(b["attempts"] - a["attempts"], report["attempts"])
                    self.assertEqual(hashlib.sha256((trial / name).read_bytes()).hexdigest(),
                                     report["fixture_sha256"])
                else:
                    self.assertEqual(a, b)
                    self.assertEqual((control / name).read_bytes(), (trial / name).read_bytes())
            for i, entry in enumerate(trial_meta["levels"]):
                ds = entry["chapter_distances"]
                recent, chapter, global_min = trial_meta["thresholds"]
                self.assertEqual(len(ds), i)
                self.assertGreaterEqual(min(ds, default=1), max(chapter, global_min))
                self.assertGreaterEqual(min(ds[-5:], default=1), recent)

    def test_no_legal_placement(self):
        spec = runpy.run_path(str(GENERATOR / "chapter_03.py"))["LEVELS"][0]
        recipes = [copy.deepcopy(spec)]
        entries = [{"id": spec["id"], "draw": 7}]
        mutations = [{"id": spec["id"], "attempts": 11, "accepted": False}]
        # Make every proposal fail an existing gate. No accepted spread state should be lost.
        report = add_ground_target(0, recipes, entries, mutations, [], [],
                                   lab.layout.load_products(), lambda *args: (1, [], set(), 0),
                                   (0.3, 0.2, 0.1))
        self.assertFalse(report["accepted"])
        self.assertEqual(report["attempts"], report["grid_points"])
        self.assertEqual(report["attempts"], sum(report["rejected"].values()))
        self.assertEqual(mutations[0]["attempts"], 11 + report["attempts"])
        self.assertEqual(report["total_proposals"], 18 + report["attempts"])
        self.assertEqual(report["fixture_sha256"], report["spread_fixture_sha256"])
        self.assertEqual(recipes, [spec])
        self.assertFalse(mutations[0]["accepted"])

    def test_cli_pins_resume_to_recorded_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            (out / "run.json").write_text("{}")
            meta = {"seed": 17, "grammar": "spread", "levels": [], "ground_target": {"id": 9103}}
            (out / "generation.json").write_text(json.dumps(meta))
            args = ["alpine_lab", "--seed", "17", "--out", directory, "--benchmark", "--resume"]
            with patch.object(benchmark, "run_benchmark") as runner:
                for extra in ([], ["--ground-target", "9103"]):
                    with patch.object(sys, "argv", args + extra):
                        lab.main()
                self.assertEqual(runner.call_count, 2)
                for extra in (["--ground-target", "9104"], ["--grammar", "v0", "--ground-target", "9103"]):
                    with patch.object(sys, "argv", args + extra), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                        lab.main()
                del meta["ground_target"]
                (out / "generation.json").write_text(json.dumps(meta))
                with patch.object(sys, "argv", args + ["--ground-target", "9103"]), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                    lab.main()
                self.assertEqual(runner.call_count, 2)


if __name__ == "__main__":
    unittest.main()
