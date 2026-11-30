"""Check the selected Alpine relocation against its frozen seed-105 control."""

import hashlib
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

GENERATOR = Path(__file__).resolve().parents[2] / "tools/gameplay/gen"
sys.path.insert(0, str(GENERATOR))

import alpine_lab as lab
import benchmark
from relocate_target import moved_layers


CONTROL_HASH = "a728293bac4ce97a214a27c4ca2d0091a2be5e6b1ac9cd83bb95d68d2380bc2b"
MOVED_HASH = "54371fe23c38fea087a5bbaaa44d4f173d26b4e8d00bf29b238b9acd160c2689"


def cli(out, *args):
    with patch.object(sys, "argv", ["alpine_lab", "--seed", "105", "--out", str(out), *args]), \
         redirect_stdout(StringIO()), redirect_stderr(StringIO()):
        lab.main()


def read_json(path):
    return json.loads(path.read_bytes())


class RelocateTargetTest(unittest.TestCase):
    def test_signed_coordinates_and_exponents_preserve_orientation_yaw_and_flags(self):
        catalog = lab.layout.load_products()
        for position in ("+0.40,+0.25", "4e+0,2.5e+0"):
            with self.subTest(position=position):
                token = f"jam_red:sx@{position}/+15~+="
                layers = ["ice_cube", f"soda_blue {token}"]
                donor = lab.layout.build_layout(layers, catalog)[2]
                moved = moved_layers(layers, donor, 2, -0.75, 0.50)
                self.assertEqual(moved, ["ice_cube", "soda_blue jam_red:sx@-0.75,0.50/+15~+="])
                self.assertEqual(layers[1], f"soda_blue {token}")

    def test_outside_deck_footprint_respects_earlier_support(self):
        catalog = lab.layout.load_products()
        unsupported, = lab.layout.build_layout(["ice_cube@0.95"], catalog)
        support, supported = lab.layout.build_layout(
            ["ice_cube@0.82", "ice_cube@0.95"], catalog,
        )

        self.assertTrue(lab.layout.footprint_leaves_table(unsupported))
        self.assertIn("footprint leaves the table", unsupported.warnings)
        self.assertFalse(lab.layout.footprint_leaves_table(supported, [support]))
        self.assertEqual(supported.supports, [support.item_id])
        self.assertEqual(supported.warnings, [])

    def test_only_donor_moves_and_only_measured_slot_pays(self):
        with tempfile.TemporaryDirectory() as directory:
            control, trial = Path(directory) / "spread", Path(directory) / "moved"
            cli(control, "--grammar", "spread")
            cli(trial, "--grammar", "spread", "--relocate-target", "9103")
            control_meta = read_json(control / "generation.json")
            meta = read_json(trial / "generation.json")
            self.assertNotIn("relocate_target", control_meta)
            move = meta["relocate_target"]
            self.assertTrue(move["accepted"])
            self.assertEqual(move["donor"], "p04")

            name = "level_9103.json"
            self.assertEqual(hashlib.sha256((control / name).read_bytes()).hexdigest(), CONTROL_HASH)
            self.assertEqual(hashlib.sha256((trial / name).read_bytes()).hexdigest(), MOVED_HASH)
            original = read_json(control / name)
            donor = next(p for p in original["products"] if p["id"] == move["donor"])
            self.assertEqual(donor["position"], move["old_position"])
            self.assertNotEqual(donor["position"], move["new_position"])
            donor["position"] = move["new_position"]
            # Includes all product IDs, counting flags, orientations, goal and shot budgets.
            self.assertEqual(read_json(trial / name), original)
            for path in control.glob("level_*.json"):
                if path.name != name:
                    self.assertEqual(path.read_bytes(), (trial / path.name).read_bytes(), path.name)

            self.assertEqual(move["attempts"], 1 + sum(move["rejected"].values()))
            self.assertEqual((move["original_draws"], move["spread_attempts"], move["attempts"]), (49, 7, 6))
            for uid, source in [(9103, meta), (9100, meta), (9103, control_meta)]:
                with self.subTest(uid=uid, relocation="relocate_target" in source):
                    entries = source["levels"]
                    record = {"id": uid, "failed_filter": 5}
                    benchmark.write_summary(trial, entries, source, [record])
                    summary = read_json(trial / "benchmark.json")
                    draws = next(e["draw"] for e in entries if e["id"] == uid)
                    spread = next(m["attempts"] for m in control_meta["mutations"] if m["id"] == uid)
                    relocation = 6 if uid == 9103 and source is meta else 0
                    self.assertEqual(summary.get("relocation_attempts", 0), relocation)
                    self.assertEqual(summary["mutation_attempts"], spread + relocation)
                    self.assertEqual(summary["total_proposals"], draws + spread + relocation)
                    if source is control_meta:
                        self.assertNotIn("relocation_attempts", summary)

    def test_rejected_destinations_keep_control_and_charge_attempts(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            with patch("relocate_target.nearest_if_novel", return_value=None):
                cli(out, "--grammar", "spread", "--relocate-target", "9103")
            meta = read_json(out / "generation.json")
            move = meta["relocate_target"]
            self.assertFalse(move["accepted"])
            self.assertGreater(move["attempts"], 0)
            self.assertEqual(move["attempts"], move["eligible_points"])
            self.assertEqual(move["attempts"], sum(move["rejected"].values()))
            self.assertEqual(move["fixture_sha256"], CONTROL_HASH)
            self.assertEqual(hashlib.sha256((out / "level_9103.json").read_bytes()).hexdigest(), CONTROL_HASH)
            benchmark.write_summary(out, meta["levels"], meta, [{"id": 9103, "failed_filter": 6}])
            summary = read_json(out / "benchmark.json")
            self.assertEqual(summary["relocation_attempts"], move["attempts"])
            self.assertEqual(summary["total_proposals"], 49 + 7 + move["attempts"])

    def test_cli_rejects_incompatible_flags_and_resume(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            for flags in [
                ["--relocate-target", "9103"],
                ["--grammar", "spread", "--relocate-target", "9120"],
                ["--grammar", "spread", "--relocate-target", "9103", "--ground-target", "9103"],
            ]:
                with self.subTest(flags=flags), self.assertRaises(SystemExit) as err:
                    cli(out, *flags)
                self.assertEqual(err.exception.code, 2)

            (out / "run.json").write_text("{}")
            meta = {"seed": 105, "grammar": "spread", "levels": [{"id": 9103}], "relocate_target": {"id": 9103}}
            (out / "generation.json").write_text(json.dumps(meta))
            resume = ("--benchmark", "--resume", "--level", "9103")
            with patch.object(benchmark, "run_benchmark") as run:
                cli(out, *resume)
                cli(out, *resume, "--relocate-target", "9103")
                self.assertEqual(run.call_count, 2)
                for flags in [("--relocate-target", "9104"), ("--ground-target", "9103")]:
                    with self.subTest(flags=flags), self.assertRaises(SystemExit):
                        cli(out, *resume, *flags)
                del meta["relocate_target"]
                (out / "generation.json").write_text(json.dumps(meta))
                with self.assertRaises(SystemExit):
                    cli(out, *resume, "--relocate-target", "9103")
                self.assertEqual(run.call_count, 2)


if __name__ == "__main__":
    unittest.main()
