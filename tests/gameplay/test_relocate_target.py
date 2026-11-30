"""Check Alpine relocation against frozen controls and candidate budgets."""

import hashlib
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import Mock, patch

GENERATOR = Path(__file__).resolve().parents[2] / "tools/gameplay/gen"
sys.path.insert(0, str(GENERATOR))

import alpine_lab as lab
import benchmark
from relocate_target import moved_layers, relocate_target


CONTROL_HASH = "a728293bac4ce97a214a27c4ca2d0091a2be5e6b1ac9cd83bb95d68d2380bc2b"
MOVED_HASH = "54371fe23c38fea087a5bbaaa44d4f173d26b4e8d00bf29b238b9acd160c2689"
LATE_CONTROL_HASH = "6e781a69097e5b650d36c01b4ee55220d496d218ab32be0d80f78894e9e8f2c1"
LATE_MOVED_HASH = "cfc1a74ce316574e6a8f98e5f1b255154d3144b26b3ed92ea1456b39929766f2"


def cli(out, *args, seed=105):
    with patch.object(sys, "argv", ["alpine_lab", "--seed", str(seed), "--out", str(out), *args]), \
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
            self.assertNotIn("budget", move)
            self.assertNotIn("budget_exhausted", move)
            self.assertGreater(move["attempts"], 0)
            self.assertEqual(move["attempts"], move["eligible_points"])
            self.assertEqual(move["attempts"], sum(move["rejected"].values()))
            self.assertEqual(move["fixture_sha256"], CONTROL_HASH)
            self.assertEqual(hashlib.sha256((out / "level_9103.json").read_bytes()).hexdigest(), CONTROL_HASH)
            benchmark.write_summary(out, meta["levels"], meta, [{"id": 9103, "failed_filter": 6}])
            summary = read_json(out / "benchmark.json")
            self.assertEqual(summary["relocation_attempts"], move["attempts"])
            self.assertEqual(summary["total_proposals"], 49 + 7 + move["attempts"])

    def test_budget_cuts_off_late_move_and_accepts_it_at_its_rank(self):
        # Frozen seed 113 has three footprint skips before its first legal move at rank 28.
        with tempfile.TemporaryDirectory() as directory:
            for cap, accepted, rejected, rebuilds, fixture_hash in (
                (24, False, {"gate_1": 20, "support": 4}, 21, LATE_CONTROL_HASH),
                (28, True, {"gate_1": 23, "support": 4}, 25, LATE_MOVED_HASH),
            ):
                with self.subTest(cap=cap):
                    out = Path(directory) / str(cap)
                    with patch("relocate_target.moved_layers", wraps=moved_layers) as rebuild:
                        cli(out, "--grammar", "spread", "--relocate-target", "9106",
                            "--relocation-budget", str(cap), seed=113)
                    meta = read_json(out / "generation.json")
                    move = meta["relocate_target"]
                    self.assertEqual(move["budget"], cap)
                    self.assertIs(move["budget_exhausted"], not accepted)
                    self.assertIs(move["accepted"], accepted)
                    self.assertEqual(move["attempts"], cap)
                    self.assertGreater(move["eligible_points"], cap)
                    self.assertEqual(move["rejected"], rejected)
                    self.assertEqual(rebuild.call_count, rebuilds)
                    self.assertEqual(move["spread_fixture_sha256"], LATE_CONTROL_HASH)
                    self.assertEqual(move["fixture_sha256"], fixture_hash)
                    digest = hashlib.sha256((out / "level_9106.json").read_bytes()).hexdigest()
                    self.assertEqual(digest, fixture_hash)
                    self.assertEqual(move["total_proposals"], 14 + cap)
                    benchmark.write_summary(out, meta["levels"], meta, [{"id": 9106, "failed_filter": 4}])
                    summary = read_json(out / "benchmark.json")
                    self.assertEqual(summary["relocation_attempts"], cap)
                    self.assertEqual(summary["total_proposals"], 14 + cap)

    def test_grid_exhaustion_at_the_budget_is_not_a_cutoff(self):
        catalog = lab.layout.load_products()
        spec = dict(id=9100, world="alpine", title="Two counting leaves",
                    layers=["ice_cube@-0.3 ice_cube@0.3"],
                    goal={"type": "remove_count", "required": 1}, shots=5, stars=[2, 4])
        recipes = [spec]
        entries = [{"draw": 2}]
        mutations = [{"attempts": 3, "accepted": False}]
        assess = Mock()
        with patch("relocate_target.ranked_positions", return_value=[(0.95, 0.95, 1.0)]):
            move = relocate_target(0, recipes, entries, mutations, [], [], catalog, assess,
                                   (0, 0, 0), budget=1)
        assess.assert_not_called()
        self.assertEqual(move["budget"], 1)
        self.assertIs(move["budget_exhausted"], False)
        self.assertIs(move["accepted"], False)
        self.assertEqual((move["attempts"], move["eligible_points"]), (1, 1))
        self.assertEqual(move["rejected"], {"gate_1": 1})
        self.assertEqual(move["fixture_sha256"], move["spread_fixture_sha256"])
        self.assertEqual(mutations[0]["attempts"], 4)

    def test_cli_rejects_incompatible_flags_and_resume(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            for flags in [
                ["--relocate-target", "9103"],
                ["--grammar", "spread", "--relocate-target", "9120"],
                ["--grammar", "spread", "--relocate-target", "9103", "--ground-target", "9103"],
                ["--grammar", "spread", "--relocation-budget", "24"],
                ["--grammar", "spread", "--ground-target", "9103", "--relocation-budget", "24"],
                ["--grammar", "spread", "--relocate-target", "9103", "--relocation-budget", "0"],
                ["--grammar", "spread", "--relocate-target", "9103", "--relocation-budget", "-1"],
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
                with self.assertRaises(SystemExit):
                    cli(out, *resume, "--relocate-target", "9103", "--relocation-budget", "24")

                meta["relocate_target"].update(budget=24, budget_exhausted=True)
                (out / "generation.json").write_text(json.dumps(meta))
                cli(out, *resume)
                cli(out, *resume, "--relocate-target", "9103")
                cli(out, *resume, "--relocate-target", "9103", "--relocation-budget", "24")
                cli(out, *resume, "--relocation-budget", "24")
                self.assertEqual(run.call_count, 6)
                for flags in [
                    ("--relocation-budget", "25"),
                    ("--relocate-target", "9103", "--relocation-budget", "25"),
                    ("--relocate-target", "9104", "--relocation-budget", "24"),
                    ("--ground-target", "9103", "--relocation-budget", "24"),
                    ("--grammar", "v0", "--relocation-budget", "24"),
                ]:
                    with self.subTest(flags=flags), self.assertRaises(SystemExit) as err:
                        cli(out, *resume, *flags)
                    self.assertEqual(err.exception.code, 2)

                del meta["relocate_target"]
                (out / "generation.json").write_text(json.dumps(meta))
                for flags in [("--relocate-target", "9103"), ("--relocation-budget", "24")]:
                    with self.subTest(flags=flags), self.assertRaises(SystemExit):
                        cli(out, *resume, *flags)
                self.assertEqual(run.call_count, 6)


if __name__ == "__main__":
    unittest.main()
