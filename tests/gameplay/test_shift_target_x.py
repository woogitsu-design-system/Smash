"""Verify Alpine's one-item X amendment and its stock resume behavior."""

from contextlib import nullcontext, redirect_stderr, redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import re
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

GENERATOR = Path(__file__).resolve().parents[2] / "tools/gameplay/gen"
sys.path.insert(0, str(GENERATOR))

import alpine_lab as lab
import benchmark


UID = 9105
TARGET_FILE = f"level_{UID}.json"
BASE_SHA = "105b2027698520604c39d0fbaf86c67ebac771e49f5c7e3ae938704a945bbec0"
SHIFT_SHA = "bb02c55763ad93b46bd319b4998bebf439e0b707ba03308e65ace974f11c2741"


def cli(out, *args):
    with (
        patch.object(sys, "argv", ["alpine_lab", "--seed", "123", "--out", str(out), *args]),
        redirect_stdout(StringIO()),
        redirect_stderr(StringIO()),
    ):
        lab.main()


def load_json(path):
    return json.loads(path.read_bytes())


def fixture_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ShiftTargetXTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.root = Path(scratch.name)
        cls.control, cls.shift = cls.root / "control", cls.root / "shift"
        cli(cls.control, "--grammar", "spread")
        cli(cls.shift, "--grammar", "spread", "--shift-target-x", str(UID), "p10", "+100")

    def test_exact_published_one_field_shift(self):
        control, trial = self.control, self.shift
        self.assertEqual(fixture_sha(control / TARGET_FILE), BASE_SHA)
        self.assertEqual(fixture_sha(trial / TARGET_FILE), SHIFT_SHA)

        expected = load_json(control / TARGET_FILE)
        item = next(p for p in expected["products"] if p["id"] == "p10")
        self.assertEqual(item["position"], [0.23, 0.98, 0.55])
        item["position"][0] = 0.33
        self.assertEqual(load_json(trial / TARGET_FILE), expected)
        files = sorted(control.glob("level_*.json"))
        self.assertEqual(len(files), 20)
        self.assertEqual({p.name for p in files}, {p.name for p in trial.glob("level_*.json")})
        for path in files:
            if path.name != TARGET_FILE:
                self.assertEqual((trial / path.name).read_bytes(), path.read_bytes(), path.name)

        recipes = runpy.run_path(str(trial / "chapter_03.py"))["LEVELS"]
        selected = next(recipe for recipe in recipes if recipe["id"] == UID)
        layers = "\n".join(selected["layers"])
        reverted, count = re.subn(r"wood_crate_small@0\.330*,0\.55\b",
                                  "wood_crate_small@0.230,0.55", layers)
        self.assertEqual(count, 1)
        selected["layers"] = reverted.split("\n")
        self.assertEqual(runpy.run_path(str(control / "chapter_03.py"))["LEVELS"], recipes)

        self.assertNotIn("shift_target_x", load_json(control / "generation.json"))
        receipt = load_json(trial / "generation.json")["shift_target_x"]
        self.assertEqual((receipt["id"], receipt["item"], receipt["offset_tenths_mm"]), (UID, "p10", 1000))
        self.assertIs(receipt["accepted"], True)
        self.assertEqual(receipt["fixture_sha256"], SHIFT_SHA)

    def test_rejected_valid_request_retains_layout_and_charges_one_attempt(self):
        trial = self.root / "rejected"
        cli(trial, "--grammar", "spread", "--shift-target-x", str(UID), "p10", "1000")
        reference = load_json(self.control / "generation.json")
        actual = load_json(trial / "generation.json")
        receipt = actual["shift_target_x"]
        self.assertEqual((receipt["id"], receipt["item"], receipt["offset_tenths_mm"]),
                         (UID, "p10", 10000))
        self.assertIs(receipt["accepted"], False)
        self.assertEqual(receipt["reason"], "gate_1")
        self.assertEqual(receipt["fixture_sha256"], BASE_SHA)

        control_attempts = {m["id"]: m["attempts"] for m in reference["mutations"]}
        control_attempts[UID] += 1
        self.assertEqual({m["id"]: m["attempts"] for m in actual["mutations"]}, control_attempts)
        for baseline in [self.control / "chapter_03.py", *self.control.glob("level_*.json")]:
            self.assertEqual((trial / baseline.name).read_bytes(), baseline.read_bytes(), baseline.name)

    def test_shot_cap_combines_with_a_tenth_millimeter_shift(self):
        trial = self.root / "shift-and-cap"
        cli(trial, "--grammar", "spread", "--shift-target-x", str(UID), "p10", "0.1",
            "--cap-shots", str(UID), "9")
        generation = load_json(trial / "generation.json")
        self.assertIs(generation["shift_target_x"]["accepted"], True)
        self.assertEqual(generation["shift_target_x"]["offset_tenths_mm"], 1)
        self.assertEqual(generation["cap_shots"], {"id": UID, "original": 12, "shots": 9})
        expected = load_json(self.control / TARGET_FILE)
        next(p for p in expected["products"] if p["id"] == "p10")["position"][0] = 0.2301
        expected["base_shots"] = 9
        self.assertEqual(load_json(trial / TARGET_FILE), expected)

    def test_invalid_cli_arguments_do_not_start_generation(self):
        trial = self.root / "invalid"
        for grammar, selection in (
            ("v0", (str(UID), "p10", "100")),
            ("spread", ("9099", "p10", "100")),
            ("spread", (str(UID), "wood_crate_small", "100")),
            ("spread", (str(UID), "p10", "0")),
            ("spread", (str(UID), "p10", "0.01")),
            ("spread", (str(UID), "p10", "NaN")),
            ("spread", (str(UID), "p10", "Infinity")),
        ):
            with self.subTest(grammar=grammar, selection=selection), patch.object(lab, "generate") as generate:
                with self.assertRaises(SystemExit) as exited:
                    cli(trial, "--grammar", grammar, "--shift-target-x", *selection)
                self.assertEqual(exited.exception.code, 2)
                generate.assert_not_called()

    def test_resume_inherits_or_matches_normalized_request(self):
        out = self.root / "resume"
        out.mkdir()
        (out / "run.json").write_text("{}")
        path = out / "generation.json"
        entry = {"id": UID}
        metadata = {"seed": 123, "grammar": "spread", "levels": [entry],
                    "shift_target_x": {"id": UID, "item": "p10", "offset_tenths_mm": 1,
                                       "accepted": False, "fixture_sha256": BASE_SHA}}
        path.write_text(json.dumps(metadata))
        resume = ("--benchmark", "--resume", "--level", str(UID))
        with (
            patch.object(benchmark, "benchmark_output", side_effect=lambda *args: nullcontext()),
            patch.object(benchmark, "run_benchmark") as runner,
            patch.object(lab, "generate") as generate,
        ):
            cli(out, *resume)
            cli(out, *resume, "--shift-target-x", str(UID), "p10", "+0.1")
            self.assertEqual(runner.call_count, 2)
            for level, item, offset in (("9106", "p10", "0.1"), (str(UID), "p11", "0.1"),
                                       (str(UID), "p10", "-0.1")):
                with self.subTest(level=level, item=item, offset=offset), self.assertRaises(SystemExit) as exited:
                    cli(out, *resume, "--shift-target-x", level, item, offset)
                self.assertEqual(exited.exception.code, 2)
            del metadata["shift_target_x"]
            path.write_text(json.dumps(metadata))
            cli(out, *resume)
            with self.assertRaises(SystemExit) as exited:
                cli(out, *resume, "--shift-target-x", str(UID), "p10", "0.1")
            self.assertEqual(exited.exception.code, 2)
            self.assertEqual(runner.call_count, 3)
            generate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
