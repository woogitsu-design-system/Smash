"""Public CLI regression tests for the offline solver-depth report."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[2] / "tools/verification/solver_depth.py"
LEVEL = 9103


class SolverDepthTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.archive = Path(temporary.name)
        self.slot = self.archive / str(LEVEL)
        self.slot.mkdir()
        self.record = dict(id=LEVEL, profile=[2, 4, 6, 7], required=7,
                           removed_on_replay=[3, 7], three_star_replay=True, failed_filter=None)
        self.fixture = dict(id=LEVEL, goal={"required": 7}, stars={"three_star_max_shots": 6})
        self.proof = dict(level=LEVEL, solved=True, stars=3, required=7, removed=7,
                          shots_used=2, three_star_max_shots=6,
                          shots=[[0, 1, 0], [0.1, 1.2, 0]], hash="0123456789abcdef")
        self.write(self.archive / "generation.json", dict(seed=105, grammar="spread",
                   levels=[dict(id=9109, target=7), dict(id=LEVEL, target=5)]))
        self.write(self.archive / "run.json", dict(engine="4.6.stable.official.89cea1439",
                                                    fingerprint="a" * 64))
        for directory in (self.archive, self.slot):
            self.write(directory / f"level_{LEVEL}.json", self.fixture)
        self.write(self.slot / f"solution_{LEVEL}.json", self.proof)
        self.replay({"won": True, "removed": [3, 7]})

    def write(self, path, data):
        path.write_text(json.dumps(data) + "\n", encoding="utf-8")

    def replay(self, payload):
        (self.slot / "replay.log").write_text("REPLAY " + json.dumps(payload) + "\n", encoding="utf-8")

    def report(self):
        self.write(self.slot / "result.json", self.record)
        self.write(self.archive / "benchmark.json",
                   dict(seed=105, grammar="spread", levels=[self.record], validated=1,
                        passed=int(self.record.get("failed_filter") is None), errors=0))
        process = subprocess.run([sys.executable, str(SCRIPT), str(self.archive)],
                                 capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        report = json.loads(process.stdout)
        self.assertEqual(report["measured"], 1)
        return report

    def test_route_can_win_before_the_profile_window(self):
        report = self.report()
        row, = report["levels"]
        self.assertEqual((row["id"], row["target"], row["window"]), (LEVEL, 5, [4, 6]))
        self.assertEqual((row["profile_depth"], row["replay_depth"]), (4, 2))
        self.assertEqual(report["classifications"], {"below": 1, "within": 0, "above": 0})

    def test_missing_profile_does_not_erase_verified_route(self):
        del self.record["profile"]
        row, = self.report()["levels"]
        self.assertIsNone(row.get("profile_depth"))
        self.assertEqual((row["replay_depth"], row["classification"]), (2, "below"))

    def test_gate_six_has_no_verified_route(self):
        self.record = dict(id=LEVEL, failed_filter=6, profile=[3, 7])
        self.assertEqual(self.report()["unavailable"], 1)

    def test_unfired_or_conflicting_replay_cannot_be_counted(self):
        for log in ({"removed": [3, 7], "won": False, "unfired_prefix": 3},
                    {"removed": [5, 7], "won": True}):
            with self.subTest(log=log):
                self.replay(log)
                self.assertEqual(self.report()["compared"], 0)

    def test_proof_with_missing_or_nonfinite_aim_cannot_be_counted(self):
        for shots in ([[0, 1, 0]], [[0, 1, 0], [0, float("inf"), 0]]):
            with self.subTest(shots=shots):
                self.write(self.slot / f"solution_{LEVEL}.json", dict(self.proof, shots=shots))
                self.assertEqual(self.report()["compared"], 0)

    def test_verified_gate_eight_win_keeps_its_terminal_rejection(self):
        # Two consecutive stalled shots from the initial zero trigger gate eight.
        counts = [0, 0, 3, 7]
        self.record.update(failed_filter=8, removed_on_replay=counts)
        self.write(self.slot / f"solution_{LEVEL}.json",
                   dict(self.proof, shots=self.proof["shots"] * 2, shots_used=4))
        self.replay({"won": True, "removed": counts})
        row, = self.report()["levels"]
        self.assertEqual((row["failed_filter"], row["classification"], row["replay_depth"]),
                         (8, "within", 4))

    def test_summary_claiming_an_absent_result_is_an_archive_error(self):
        self.report()
        (self.slot / "result.json").unlink()
        process = subprocess.run([sys.executable, str(SCRIPT), str(self.archive)],
                                 capture_output=True, text=True)
        self.assertEqual(process.returncode, 2)
