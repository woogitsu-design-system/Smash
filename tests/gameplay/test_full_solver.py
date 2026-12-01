"""Exercise staged full-scene search through its CLI with a synthetic Godot process."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "tools/verification/staged_full_solver.py"
LEVEL = 9103
AIMS = [[0.11999999731779099, 1.059999942779541, -0.5],
        [-0.3499999940395355, 1.25, 0.4000000059604645]]

# Keep the native argument and output boundaries so search and replay are separate invocations.
ENGINE = """
import json
import os
import sys
from pathlib import Path

root = Path(__file__).parent
plan = json.loads((root / 'plan.json').read_text())
archive = Path(plan['out'])
args = sys.argv[1:]
if args == ['--version']:
    print('4.6.stable.official.89cea1439')
    sys.exit(0)

box = root / 'sandbox'
assert args[:6] == ['--headless', '--path', str(box), '--fixed-fps', '60', '-s'], args
assert args[7] == '--', args
level = plan['level']
assert args[8] == str(level), args
fixture = (root / 'board.json').read_bytes()
assert (box / f'tests/gameplay/levels/level_{level}.json').read_bytes() == fixture
shot_cap = json.loads(fixture)['stars']['three_star_max_shots']
assert os.environ['SOLVE_REAL'] == '1'
assert 'LAB_POISON' not in os.environ and 'SOLVE_POISON' not in os.environ

def trace(kind, stage):
    with (root / 'events.jsonl').open('a') as log:
        log.write(json.dumps([kind, stage]) + '\\n')

if args[6] == 'res://tests/gameplay/slow_solvability.gd':
    assert args[9] == str(level), args
    out = Path(args[10])
    beam, offsets = os.environ['SOLVE_BEAM'], os.environ['SOLVE_OFFSETS']
    stage = f'beam{beam}-offset{offsets}'
    assert out == archive / stage, (out, stage)
    for key, value in [('SOLVE_EXTRA', '0'), ('SOLVE_JITTER', '0'), ('SOLVE_SEED', '1')]:
        assert os.environ[key] == value, key
    trace('search', stage)
    behavior = plan['stages'][stage]
    if behavior.get('search_error'):
        print(behavior['search_error'], file=sys.stderr)
        sys.exit(37)
    solved = 'replay' in behavior or 'replay_error' in behavior
    aim_count = behavior.get('aim_count', len(plan['aims']))
    aims = (plan['aims'] * aim_count)[:aim_count] if solved else plan['aims'][:1]
    used = behavior.get('shots_used', len(aims))
    proof = dict(level=level, solved=solved, stars=3 if solved else 0, shots_used=used,
                 three_star_max_shots=shot_cap, removed=7 if solved else 3, required=behavior.get('required', 7),
                 sims=behavior['sims'], seconds=0.1, hash='', physics={}, shots=aims)
    (out / f'solution_{level}.json').write_text(json.dumps(proof))
    if solved:
        print(f'PASS level {level} 3★ in {used} shot(s) (limit {shot_cap}, 7/{proof["required"]} removed, {proof["sims"]} sims, 0.1s):')
        print('solvability: 1 level(s), 0 failure(s)')
        sys.exit(0)
    print(f'FAIL level {level} no solution within {shot_cap} shots (best 3/{proof["required"]} removed, {proof["sims"]} sims, 0.1s)')
    print('solvability: 1 level(s), 1 failure(s)')
    sys.exit(1)

assert args[6] == 'res://tools/gameplay/gen/replay_progress.gd', args
proof = Path(args[9])
stage = proof.parent.name
assert proof == archive / stage / f'solution_{level}.json', proof
behavior = plan['stages'][stage]
aim_count = behavior.get('aim_count', len(plan['aims']))
assert json.loads(proof.read_text())['shots'] == (plan['aims'] * aim_count)[:aim_count]
trace('replay', stage)
if behavior.get('replay_error'):
    print(behavior['replay_error'], file=sys.stderr)
    sys.exit(1)
print('REPLAY ' + json.dumps(behavior['replay']))
"""


class FullSolverTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.out = self.root / "out"
        self.sandbox = self.root / "sandbox"
        self.fixture = self.root / "board.json"
        self.installed = self.sandbox / "tests/gameplay/levels" / f"level_{LEVEL}.json"
        self.installed.parent.mkdir(parents=True)
        self.install_fixture(6)
        for path in ("project.godot", "tests/gameplay/slow_solvability.gd", "tools/gameplay/gen/replay_progress.gd"):
            file = self.sandbox / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.touch()
        (self.sandbox / ".godot/imported").mkdir(parents=True)
        engine = self.root / "godot"
        engine.write_text(f"#!{sys.executable}\n{ENGINE}", encoding="utf-8")
        engine.chmod(0o755)

    def write(self, path, value):
        path.write_text(json.dumps(value) + "\n", encoding="utf-8")

    def install_fixture(self, shot_cap):
        self.write(self.fixture, {"id": LEVEL, "goal": {"required": 7}, "base_shots": 12,
                                  "stars": {"three_star_max_shots": shot_cap, "two_star_max_shots": 9}})
        self.installed.write_bytes(self.fixture.read_bytes())

    def run_solver(self, strategy, stages, exit_code, *options):
        self.write(self.root / "plan.json", dict(level=LEVEL, stages=stages, aims=AIMS, out=str(self.out)))
        command = [sys.executable, str(SCRIPT), "--fixture", str(self.fixture), "--sandbox",
                   str(self.sandbox), "--out", str(self.out), "--strategy", strategy, *options]
        env = dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ["PATH"],
                   SOLVE_REAL="0", SOLVE_EXTRA="8", SOLVE_JITTER="1", SOLVE_SEED="999",
                   SOLVE_POISON="1", LAB_POISON="1")
        process = subprocess.run(command, env=env, capture_output=True, text=True, timeout=15)
        if process.returncode != exit_code:
            summary = self.out / "summary.json"
            diagnostic = summary.read_text() if summary.is_file() else ""
            self.fail(f"Expected exit {exit_code}, got {process.returncode}\n"
                      + process.stdout + process.stderr + diagnostic)
        return process

    def verify_summary(self, status, reported_sims, stages, events, *, complete=True):
        summary = json.loads((self.out / "summary.json").read_text())
        self.assertEqual(summary["status"], status)
        self.assertEqual(summary["search_simulations"], reported_sims)
        self.assertIs(summary["search_simulations_complete"], complete)
        self.assertEqual([stage["status"] for stage in summary["stages"]], list(stages.values()))
        self.assertEqual((self.out / f"level_{LEVEL}.json").read_bytes(), self.fixture.read_bytes())
        self.assertEqual({path.name for path in self.out.iterdir() if path.is_dir()}, set(stages))
        trace = (self.root / "events.jsonl").read_text().splitlines()
        self.assertEqual([json.loads(line) for line in trace], events)
        for name, expected in stages.items():
            result = json.loads((self.out / name / "result.json").read_text())
            self.assertEqual(result["status"], expected)
        return summary

    def test_offsets_first_charges_miss_and_unverified_route_before_a_verified_win(self):
        self.run_solver("offsets-first", {
            "beam1-offset1": {"sims": 3},
            "beam1-offset5": {"sims": 7, "replay": {"won": False, "removed": [3, 6]}},
            "beam3-offset5": {"sims": 11, "replay": {"won": True, "removed": [4, 7]}},
        }, 0)
        self.verify_summary("verified_win", 21,
                            {"beam1-offset1": "completed_miss", "beam1-offset5": "unverified_route",
                             "beam3-offset5": "verified_win"},
                            [["search", "beam1-offset1"], ["search", "beam1-offset5"],
                             ["replay", "beam1-offset5"], ["search", "beam3-offset5"],
                             ["replay", "beam3-offset5"]])

    def test_width_first_advances_after_early_terminal_and_stops_at_verified_win(self):
        self.install_fixture(2)
        self.run_solver("width-first", {
            "beam1-offset1": {"sims": 3, "shots_used": 1,
                             "replay": {"won": False, "removed": [7], "unfired_prefix": 2}},
            "beam3-offset1": {"sims": 7, "replay": {"won": True, "removed": [4, 7]}},
        }, 0)
        self.verify_summary("verified_win", 10,
                            {"beam1-offset1": "early_terminal", "beam3-offset1": "verified_win"},
                            [["search", "beam1-offset1"], ["replay", "beam1-offset1"],
                             ["search", "beam3-offset1"], ["replay", "beam3-offset1"]])

    def test_all_completed_misses_exhaust_the_strategy(self):
        self.run_solver("offsets-first", {name: {"sims": 3} for name in
                        ("beam1-offset1", "beam1-offset5", "beam3-offset5")}, 1)
        self.verify_summary("exhausted", 9,
                            {"beam1-offset1": "completed_miss", "beam1-offset5": "completed_miss",
                             "beam3-offset5": "completed_miss"},
                            [["search", "beam1-offset1"], ["search", "beam1-offset5"],
                             ["search", "beam3-offset5"]])

    def test_target_depth_widens_after_an_exact_win_outside_the_window(self):
        self.run_solver("width-first", {
            "beam1-offset1": {"sims": 3, "replay": {"won": True, "removed": [4, 7]}},
            "beam3-offset1": {"sims": 7, "aim_count": 3, "replay": {"won": True, "removed": [4, 5, 7]}},
        }, 0, "--target-depth", "4")
        summary = self.verify_summary("verified_win", 10,
                                      {"beam1-offset1": "verified_win", "beam3-offset1": "verified_win"},
                                      [["search", "beam1-offset1"], ["replay", "beam1-offset1"],
                                       ["search", "beam3-offset1"], ["replay", "beam3-offset1"]])
        self.assertEqual(summary["route_criteria"], dict(target_depth=4, window=[3, 5],
                                                        opening_share_limit=0.65, max_consecutive_stalls=1))
        first, second = summary["stages"]
        for stage, depth, within in ((first, 2, False), (second, 3, True)):
            checks = dict(depth=depth, first_shot_removals=4, opening_pass=True,
                          within_window=within, progress_pass=True, qualified=within)
            self.assertEqual(stage["route_checks"], checks)
            path = self.out / f'beam{stage["beam"]}-offset{stage["offsets"]}' / "result.json"
            self.assertEqual(json.loads(path.read_text())["route_checks"], checks)

    def test_target_depth_exhausts_verified_wins_for_opening_progress_and_window(self):
        stages = {
            "beam1-offset1": {"sims": 3, "aim_count": 3, "replay": {"won": True, "removed": [5, 6, 7]}},
            "beam1-offset5": {"sims": 7, "aim_count": 4, "replay": {"won": True, "removed": [0, 0, 2, 7]}},
            "beam3-offset5": {"sims": 11, "aim_count": 6, "replay": {"won": True, "removed": [2, 3, 4, 5, 6, 7]}},
        }
        self.run_solver("offsets-first", stages, 1, "--target-depth", "4")
        summary = self.verify_summary("exhausted", 21, dict.fromkeys(stages, "verified_win"),
                                      [[kind, name] for name in stages for kind in ("search", "replay")])
        checks = [stage["route_checks"] for stage in summary["stages"]]
        self.assertEqual(
            [(row["opening_pass"], row["progress_pass"], row["within_window"], row["qualified"]) for row in checks],
            [(False, True, True, False), (True, False, True, False), (True, True, False, False)],
        )

    def test_target_depth_invalid_replay_and_wrong_goal_stop_incomplete(self):
        for case, behavior, expected_replay in (
            ("decreasing", {"aim_count": 3, "replay": {"won": True, "removed": [4, 3, 7]}}, True),
            ("decreasing nonwin", {"aim_count": 3, "replay": {"won": False, "removed": [4, 3, 6]}}, True),
            ("early crossing", {"aim_count": 3, "replay": {"won": True, "removed": [4, 7, 7]}}, True),
            ("wrong goal", {"required": 6, "replay": {"won": True, "removed": [4, 7]}}, False),
            ("wrong goal miss", {"required": 6}, False),
        ):
            with self.subTest(case=case):
                self.out = self.root / case
                (self.root / "events.jsonl").unlink(missing_ok=True)
                self.run_solver("width-first", {"beam1-offset1": {"sims": 7, **behavior}}, 2, "--target-depth", "4")
                events = [["search", "beam1-offset1"]]
                if expected_replay:
                    events.append(["replay", "beam1-offset1"])
                summary = self.verify_summary("incomplete", 7, {"beam1-offset1": "incomplete"}, events)
                stage, = summary["stages"]
                self.assertNotIn("route_checks", stage)
                self.assertTrue(stage["error"])

    def test_target_depth_widens_after_losing_early_terminal_at_requirement(self):
        self.run_solver("width-first", {
            "beam1-offset1": {"sims": 3, "shots_used": 1,
                             "replay": {"won": False, "removed": [7], "unfired_prefix": 2}},
            "beam3-offset1": {"sims": 7, "aim_count": 3, "replay": {"won": True, "removed": [3, 5, 7]}},
        }, 0, "--target-depth", "4")
        summary = self.verify_summary("verified_win", 10,
                                      {"beam1-offset1": "early_terminal", "beam3-offset1": "verified_win"},
                                      [["search", "beam1-offset1"], ["replay", "beam1-offset1"],
                                       ["search", "beam3-offset1"], ["replay", "beam3-offset1"]])
        first, second = summary["stages"]
        self.assertNotIn("route_checks", first)
        self.assertTrue(second["route_checks"]["qualified"])

    def test_default_first_win_does_not_read_route_criteria_or_change_artifacts(self):
        # Before the opt-in diagnostic, the default accepted this coherent native win marker.
        # Its prefix counts would fail the new monotonicity check.
        self.run_solver("width-first", {
            "beam1-offset1": {"sims": 3, "aim_count": 3, "replay": {"won": True, "removed": [4, 3, 7]}},
        }, 0)
        summary = self.verify_summary("verified_win", 3, {"beam1-offset1": "verified_win"},
                                      [["search", "beam1-offset1"], ["replay", "beam1-offset1"]])
        stage, = summary["stages"]
        self.assertNotIn("route_checks", stage)
        self.assertNotIn("route_criteria", summary)
        self.assertNotIn("route_checks", json.loads((self.out / "beam1-offset1/result.json").read_text()))

    def test_invalid_target_depth_or_missing_fixture_goal_never_starts_native(self):
        for value in ("0", "-1", "abc"):
            with self.subTest(value=value):
                self.run_solver("width-first", {}, 2, "--target-depth", value)
                self.assertFalse(self.out.exists())
                self.assertFalse((self.root / "events.jsonl").exists())
        board = json.loads(self.fixture.read_text())
        for goal in ({}, {"required": True}, {"required": 7.0}):
            with self.subTest(goal=goal):
                self.write(self.fixture, dict(board, goal=goal))
                self.installed.write_bytes(self.fixture.read_bytes())
                self.run_solver("width-first", {}, 2, "--target-depth", "4")
                self.assertFalse(self.out.exists())
                self.assertFalse((self.root / "events.jsonl").exists())

    def test_search_engine_error_aborts_and_preserves_stderr(self):
        error = "SCRIPT ERROR: synthetic search crash"
        self.run_solver("offsets-first", {"beam1-offset1": {"sims": 3},
                                         "beam1-offset5": {"search_error": error}}, 2)
        self.verify_summary("incomplete", 3,
                            {"beam1-offset1": "completed_miss", "beam1-offset5": "incomplete"},
                            [["search", "beam1-offset1"], ["search", "beam1-offset5"]], complete=False)
        self.assertIn(error, (self.out / "beam1-offset5/solve.log").read_text())

    def test_replay_engine_error_preserves_charged_search_and_stderr(self):
        error = "Replay failed: synthetic engine load failure"
        self.run_solver("width-first", {"beam1-offset1": {"sims": 3, "replay_error": error}}, 2)
        self.verify_summary("incomplete", 3, {"beam1-offset1": "incomplete"},
                            [["search", "beam1-offset1"], ["replay", "beam1-offset1"]])
        self.assertIn(error, (self.out / "beam1-offset1/replay.log").read_text())

    def test_nonempty_output_is_rejected_without_touching_the_archive(self):
        self.out.mkdir()
        sentinel = self.out / "summary.json"
        sentinel.write_bytes(b"existing staged run\n")
        process = self.run_solver("width-first", {}, 2)
        self.assertIn("empty", process.stderr)
        self.assertEqual(sentinel.read_bytes(), b"existing staged run\n")
        self.assertFalse((self.root / "events.jsonl").exists())

    def test_campaign_index_cannot_shadow_the_lab_fixture_with_a_coerced_id(self):
        data = self.sandbox / "data/levels"
        data.mkdir(parents=True)
        self.write(data / "indexed.json", {"id": LEVEL, "goal": {"required": 2}})
        for indexed_id in ("09103", "9_103", 9103.5):
            with self.subTest(indexed_id=indexed_id):
                self.write(data / "index.json", {"levels": [{"id": indexed_id, "file": "indexed.json"}]})
                self.out = self.root / f"out-{indexed_id}"
                process = self.run_solver("width-first", {}, 2)
                self.assertIn("campaign index", process.stderr)
                self.assertFalse(self.out.exists())
                self.assertFalse((self.root / "events.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
