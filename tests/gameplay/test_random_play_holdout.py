"""Check the distinct F9 seed blocks using the archived seven-shot native tapes."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch


REPO = Path(__file__).resolve().parents[2]
GENERATOR = REPO / "tools/gameplay/gen"
sys.path.insert(0, str(GENERATOR))

import random_play


class RandomPlayHoldoutTest(unittest.TestCase):
    def setUp(self):
        evidence = REPO / "docs/verification/alpine_109_9105_seven_shot/receipts.tar.gz"
        catalog_evidence = REPO / "docs/verification/alpine_109_9105_random_play/receipts.tar.gz"
        with tarfile.open(evidence, "r:gz") as archive:
            self.fixture = archive.extractfile("variant.json").read()
            self.stock_tape = archive.extractfile("same-seed.log").read()
            self.holdout_tape = archive.extractfile("heldout.log").read()
        with tarfile.open(catalog_evidence, "r:gz") as archive:
            self.catalog = archive.extractfile("catalog.json").read()

        self.fixture_sha = hashlib.sha256(self.fixture).hexdigest()
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.logs = root / "output/9105"
        self.box = root / "box"
        self.installed = self.box / "tests/gameplay/levels/level_9105.json"
        driver = self.box / random_play.DRIVER
        for folder in (self.logs, self.installed.parent, driver.parent, self.box / "data/levels"):
            folder.mkdir(parents=True)
        driver.write_bytes((GENERATOR / driver.name).read_bytes())
        (self.box / "data/products.json").write_bytes(self.catalog)
        (self.box / "data/levels/index.json").write_text('{"levels":[]}')
        engine = root / "godot"
        engine.write_bytes(b"mocked engine")
        self.enterContext(patch.object(random_play.shutil, "which", return_value=engine))
        for folder in (self.logs, self.logs.parent):
            (folder / self.installed.name).write_bytes(self.fixture)
        (self.logs / "result.json").write_text(json.dumps({
            "id": 9105, "required": 12, "failed_filter": None, "three_star_replay": True,
        }))
        self.args = (self.logs, self.box, 9105, 12, {"engine": "test", "fingerprint": "fixed"}, 5)
        self.native = self.enterContext(patch.object(random_play.subprocess, "run"))

    def write_tape(self, tape):
        def run(command, **kwargs):
            self.assertEqual(self.installed.read_bytes(), self.fixture)
            kwargs["stdout"].write(tape)
            return subprocess.CompletedProcess(command, 0)
        self.native.side_effect = run

    def test_seed_controls_and_real_tapes_are_not_interchangeable(self):
        for holdout, first, tape, other_tape, expected in (
            (False, 1, self.stock_tape, self.holdout_tape, (4, 1, "pass")),
            (True, 21, self.holdout_tape, self.stock_tape, (6, 4, "fail")),
        ):
            with self.subTest(holdout=holdout):
                controls, roster = random_play._controls(
                    json.loads(self.fixture), json.loads(self.catalog), 9105, 12,
                    self.fixture_sha, holdout=holdout,
                )
                self.assertEqual((controls["first_seed"], controls["last_seed"]), (first, first + 19))
                record = random_play._validate(tape, controls, roster)
                self.assertEqual(record["completed"], 20)
                self.assertEqual((record["wins"], record["three_star_wins"], record["status"]), expected)
                with self.assertRaises(RuntimeError):
                    random_play._validate(other_tape, controls, roster)

    def test_runner_separates_receipts_and_reuses_both_completed_blocks(self):
        self.write_tape(self.stock_tape)
        stock = random_play.run_random_play(*self.args)
        stock_sidecar = self.logs / "random-play.json"
        stock_receipt = stock_sidecar.read_bytes()
        tail = [str(9105), self.fixture_sha, "12"]
        self.assertEqual(self.native.call_args.args[0][-4:], ["--", *tail])
        self.assertEqual(stock["key"]["seeds"], list(range(1, 21)))
        self.assertEqual(stock["status"], "pass")
        self.assertFalse((self.logs / "random-play-holdout.json").exists())

        self.write_tape(self.holdout_tape)
        holdout = random_play.run_random_play(*self.args, holdout=True)
        holdout_sidecar = self.logs / "random-play-holdout.json"
        holdout_receipt = holdout_sidecar.read_bytes()
        self.assertEqual(self.native.call_args.args[0][-5:], ["--", *tail, "holdout"])
        self.assertEqual(self.native.call_count, 2)
        self.assertEqual(holdout["key"]["seeds"], list(range(21, 41)))
        self.assertEqual(holdout["status"], "fail")
        for record, prefix, tape in (
            (stock, "random-play-attempt-", self.stock_tape),
            (holdout, "random-play-holdout-attempt-", self.holdout_tape),
        ):
            attempt = self.logs / record["attempt"]
            self.assertEqual(list(self.logs.glob(f"{prefix}*")), [attempt])
            self.assertEqual((attempt / "native.log").read_bytes(), tape)

        self.native.reset_mock()
        self.assertEqual(random_play.run_random_play(*self.args, holdout=True), holdout)
        self.assertEqual(random_play.run_random_play(*self.args, holdout=False), stock)
        self.native.assert_not_called()
        self.assertEqual(stock_sidecar.read_bytes(), stock_receipt)
        self.assertEqual(holdout_sidecar.read_bytes(), holdout_receipt)
        self.assertFalse(self.installed.exists())

    def test_wrong_seed_tape_is_retained_as_incomplete_for_holdout_only(self):
        self.write_tape(self.stock_tape)
        with self.assertRaisesRegex(RuntimeError, "F9 incomplete"):
            random_play.run_random_play(*self.args, holdout=True)
        receipt = json.loads((self.logs / "random-play-holdout.json").read_bytes())
        self.assertEqual(receipt["status"], "incomplete")
        self.assertNotIn("wins", receipt)
        self.assertEqual((self.logs / receipt["attempt"] / "native.log").read_bytes(), self.stock_tape)
        self.assertFalse((self.logs / "random-play.json").exists())
        self.assertFalse(self.installed.exists())
