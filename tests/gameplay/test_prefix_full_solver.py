"""Offline regression tests for the prefix-constrained full solver host CLI."""

from contextlib import redirect_stdout, redirect_stderr
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[2] / "tools/verification/prefix_full_solver.py"
LEVEL = 9109
TARGET = 7
AIMS = [[0.125, 1.0, -0.5], [-0.125, 1.5, 0.5]] * 3
PROVISIONAL = [2, 6, 8, 9, 9, 11]
FRESH = [3, 6, 8, 9, 9, 10]
REASONS = ("unfired", "loss", "decreasing", "opening", "stall", "early_win", "non_three_star", "invalid_native")
SEARCH_SCRIPT = "res://tools/verification/run_prefix_route_solver.gd"
SOLVER_SCRIPT = "tools/verification/prefix_route_solver.gd"
REPLAY_SCRIPT = "res://tools/gameplay/gen/replay_progress.gd"
VERSION = "4.6.stable.official.89cea1439"

# Retain the process boundary so replay must consume the exact file emitted by the host.
ENGINE = r"""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

root = Path(__file__).parent
sample = json.loads((root / 'plan.json').read_text())
box = root / 'sandbox'
out = Path(sample['out'])
args = sys.argv[1:]
assert args[:6] == ['--headless', '--path', str(box), '--fixed-fps', '60', '-s'], args
assert args[7:9] == ['--', str(sample['level'])], args
fixture = (root / 'board.json').read_bytes()
assert (box / f"tests/gameplay/levels/level_{sample['level']}.json").read_bytes() == fixture
assert 'LAB_POISON' not in os.environ and 'SOLVE_POISON' not in os.environ
body = json.loads(fixture)
assert body['goal']['required'] == 9 and body['goal']['percent'] == 90
print('Godot Engine v' + sample['version'] + ' - https://godotengine.org', flush=True)

if args[6] == sample['search_script']:
    assert args[9:12] == [str(sample['target']), sha256(fixture).hexdigest(),
                           str(out / 'search-report.json')]
    assert args[12:] == (['--trace-shortlist'] if sample.get('trace_shortlist') else []), args
    assert 'SOLVE_REAL' not in os.environ
    stage = 'search'
else:
    assert args[6] == sample['replay_script'], args
    assert os.environ['SOLVE_REAL'] == '1'
    proof = Path(args[9])
    assert proof == out / f"solution_{sample['level']}.json"
    assert json.loads(proof.read_bytes())['shots'] == sample['report']['shots']
    stage = 'replay'

with (root / 'events.jsonl').open('a') as log:
    log.write(json.dumps(stage) + '\n')
if stage == 'search':
    if 'search_error' in sample:
        print(sample['search_error'], file=sys.stderr)
        sys.exit(31)
    (out / 'search-report.json').write_text(json.dumps(sample['report']))
    print('PREFIX_SEARCH ' + sample['report']['status'])
    sys.exit(sample['native_search_exit'])
if 'replay_error' in sample:
    print(sample['replay_error'], file=sys.stderr)
    sys.exit(2)
print('REPLAY ' + json.dumps(sample['replay']))
"""


def search_report(fixture):
    depths = []
    for depth in range(1, 7):
        depths.append(dict(depth=depth, parents=1, candidate_simulations=1, predicted_eligible=1,
                           predicted_rejections=dict.fromkeys(REASONS, 0), exact_replays=1, exact_eligible=1,
                           exact_rejections=dict.fromkeys(REASONS, 0), retained=int(depth < 6)))
    return dict(status="provisional_win", level=LEVEL, fixture_sha256=sha256(fixture).hexdigest(),
                required=10, counting_supply=11, goal_type="remove_percent", three_star_max_shots=8, target_depth=TARGET,
                target_window=[6, 8], opening_share_limit=0.65, max_consecutive_stalls=1, beam=3,
                offsets=1, batch_size=40, mode="full", hud=False, depth_rows=depths, shots=AIMS,
                prefix_counts=PROVISIONAL, root_replays=1, candidate_simulations=6, exact_replays=6,
                search_simulations=13)



def traced_report(fixture):
    report = search_report(fixture)
    for index, row in enumerate(report["depth_rows"], 1):
        row["witnesses"] = {
            "first_predicted_early_win": None,
            "exact_attempts": [dict(shots=AIMS[:index], predicted_removed=PROVISIONAL[index - 1],
                                    exact_removed=PROVISIONAL[index - 1],
                                    outcome="retained" if index < len(AIMS) else "provisional_win")],
        }

    # The first third-depth predicted win is pruned without an exact recheck.
    early = report["depth_rows"][2]
    early["candidate_simulations"] += 1
    early["predicted_rejections"]["early_win"] = 1
    early["witnesses"]["first_predicted_early_win"] = {
        "shots": [*AIMS[:2], [0.25, 1.0, -0.5]], "prefix_counts": [*PROVISIONAL[:2], 10],
    }

    # All five charged fourth-depth exact attempts appear in traversal order.
    capped = report["depth_rows"][3]
    capped.update(candidate_simulations=5, predicted_eligible=5, exact_replays=5)
    capped["exact_rejections"]["decreasing"] = 4
    first = capped["witnesses"]["exact_attempts"]
    capped["witnesses"]["exact_attempts"] = [
        dict(shots=[*AIMS[:3], [step / 8, 1.0, -0.5]], predicted_removed=9, exact_removed=count,
             outcome="decreasing")
        for step, count in enumerate([7, 6, 7, 6], 1)
    ] + first
    report.update(candidate_simulations=11, exact_replays=10, search_simulations=22)
    return report


class PrefixFullSolverTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.out = self.root / "out"
        self.sandbox = self.root / "sandbox"
        self.fixture = self.root / "board.json"
        self.installed = self.sandbox / "tests/gameplay/levels" / f"level_{LEVEL}.json"
        self.installed.parent.mkdir(parents=True)
        self.write(self.fixture, dict(id=LEVEL, world="alpine", goal=dict(type="remove_percent", percent=90, required=9),
                                      base_shots=15, stars=dict(three_star_max_shots=8, two_star_max_shots=11),
                                      products=[dict(id=f"p{count:02d}", product_id="cola_glass",
                                                     counts_for_goal=count <= 11) for count in range(1, 28)]))
        self.installed.write_bytes(self.fixture.read_bytes())
        for relative in ("project.godot", SOLVER_SCRIPT, SEARCH_SCRIPT.removeprefix("res://"),
                         REPLAY_SCRIPT.removeprefix("res://"), "tests/gameplay/support/solver.gd",
                         "tests/gameplay/support/level_sim.gd", "scripts/gameplay/level_loader.gd"):
            path = self.sandbox / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            source = SCRIPT.parents[2] / relative
            path.write_bytes(source.read_bytes())
        index = self.sandbox / "data/levels/index.json"
        index.parent.mkdir(parents=True)
        self.write(index, {"levels": []})
        (self.sandbox / ".godot/imported").mkdir(parents=True)
        engine = self.root / "godot"
        engine.write_text(f"#!{sys.executable}\n{ENGINE}")
        engine.chmod(0o755)
        self.plan = dict(level=LEVEL, version=VERSION, target=TARGET, search_script=SEARCH_SCRIPT,
                         replay_script=REPLAY_SCRIPT, report=search_report(self.fixture.read_bytes()),
                         native_search_exit=0, replay=dict(won=True, removed=FRESH))

    def write(self, path, value):
        path.write_text(json.dumps(value) + "\n")

    def options(self, target=TARGET, *, trace_shortlist=False):
        self.write(self.root / "plan.json", self.plan | {"out": str(self.out), "trace_shortlist": trace_shortlist})
        options = ["--fixture", str(self.fixture), "--sandbox", str(self.sandbox), "--out", str(self.out),
                   "--target-depth", str(target)]
        if trace_shortlist:
            options.append("--trace-shortlist")
        environment = os.environ | {"PATH": str(self.root) + os.pathsep + os.environ["PATH"],
                                    "SOLVE_REAL": "0", "SOLVE_POISON": "1", "LAB_POISON": "1"}
        return options, environment

    def run_solver(self, expected, *, target=TARGET, trace_shortlist=False):
        options, environment = self.options(target, trace_shortlist=trace_shortlist)
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), *options], env=environment,
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def summary(self, status, events):
        result = json.loads((self.out / "summary.json").read_bytes())
        self.assertEqual(result["status"], status)
        self.assertEqual((self.out / f"level_{LEVEL}.json").read_bytes(), self.fixture.read_bytes())
        self.assertEqual(self.installed.read_bytes(), self.fixture.read_bytes())
        self.assertEqual(self.events(), events)
        return result

    def events(self):
        path = self.root / "events.jsonl"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.is_file() else []

    def test_native_percent_goal_and_ordered_proof_replay(self):
        self.run_solver(0)
        result = self.summary("verified_win", ["search", "replay"])
        proof_bytes = (self.out / f"solution_{LEVEL}.json").read_bytes()
        proof = json.loads(proof_bytes)
        self.assertEqual((result["required"], result["counting_supply"]), (10, 11))
        self.assertEqual(proof["shots"], AIMS)
        self.assertEqual(proof["required"], 10)
        self.assertEqual(result["search"]["prefix_counts"], PROVISIONAL)
        self.assertEqual(result["search"]["search_simulations"], 13)
        self.assertNotIn("trace_shortlist", result)
        self.assertNotIn("trace_shortlist", result["search"])
        report = json.loads((self.out / "search-report.json").read_bytes())
        self.assertNotIn("trace_shortlist", report)
        self.assertTrue(all("witnesses" not in depth for depth in report["depth_rows"]))
        self.assertNotIn("witnesses", proof)
        replay = result["replay"]
        self.assertEqual(replay["record"], {"won": True, "removed": FRESH})
        self.assertFalse(replay["prefix_counts_match_provisional"])
        self.assertEqual(replay["proof_sha256_before"], sha256(proof_bytes).hexdigest())
        self.assertEqual(replay["proof_sha256_before"], replay["proof_sha256_after"])

    def test_trace_shortlist_preserves_order_and_witnesses_in_native_report(self):
        expected = traced_report(self.fixture.read_bytes())
        self.plan["report"] = expected
        self.run_solver(0, trace_shortlist=True)
        result = self.summary("verified_win", ["search", "replay"])
        self.assertIs(result["trace_shortlist"], True)
        self.assertEqual(result["search"]["argv"][-1], "--trace-shortlist")
        self.assertNotIn("--trace-shortlist", result["replay"]["argv"])
        self.assertEqual(result["search"]["search_simulations"], 22)
        source = (self.out / "search-report.json").read_bytes()
        report = json.loads(source)
        self.assertEqual(report["depth_rows"], expected["depth_rows"])
        self.assertIsNone(report["depth_rows"][0]["witnesses"]["first_predicted_early_win"])
        self.assertEqual(report["depth_rows"][2]["witnesses"]["first_predicted_early_win"]["prefix_counts"], [2, 6, 10])
        attempts = report["depth_rows"][3]["witnesses"]["exact_attempts"]
        self.assertEqual([row["exact_removed"] for row in attempts], [7, 6, 7, 6, 9])
        self.assertEqual([row["outcome"] for row in attempts], ["decreasing"] * 4 + ["retained"])
        proof = json.loads((self.out / f"solution_{LEVEL}.json").read_bytes())
        self.assertEqual(proof["shots"], AIMS)
        self.assertEqual(proof["source_report_sha256"], sha256(source).hexdigest())

    def test_bad_trace_shortlist_never_reaches_replay(self):
        for fault in ("missing-row", "missing-early-win", "unreported-early-win", "late-crossing",
                      "too-many-attempts", "wrong-outcome-tally", "wrong-final-count", "wrong-final-aim",
                      "wrong-signed-zero"):
            with self.subTest(fault=fault):
                report = traced_report(self.fixture.read_bytes())
                first, _, early, capped, _, final = report["depth_rows"]
                early_win = early["witnesses"]["first_predicted_early_win"]
                attempts = capped["witnesses"]["exact_attempts"]
                winner = final["witnesses"]["exact_attempts"][0]
                if fault == "missing-row":
                    del first["witnesses"]
                elif fault == "missing-early-win":
                    early["witnesses"]["first_predicted_early_win"] = None
                elif fault == "unreported-early-win":
                    first["witnesses"]["first_predicted_early_win"] = {
                        "shots": AIMS[:1], "prefix_counts": [10],
                    }
                elif fault == "late-crossing":
                    early_win["prefix_counts"] = [2, 6, 9]
                elif fault == "too-many-attempts":
                    attempts.append(attempts[0])
                elif fault == "wrong-outcome-tally":
                    attempts[0]["outcome"] = "loss"
                elif fault == "wrong-final-count":
                    winner["exact_removed"] = 10
                elif fault == "wrong-final-aim":
                    winner["shots"] = [*AIMS[:-1], [0.25, 1.0, -0.5]]
                else:
                    report["shots"] = [*AIMS[:-1], [-0.125, 1.5, 0.0]]
                    winner["shots"] = [*AIMS[:-1], [-0.125, 1.5, -0.0]]
                self.out = self.root / fault
                (self.root / "events.jsonl").unlink(missing_ok=True)
                self.plan["report"] = report
                self.run_solver(2, trace_shortlist=True)
                self.summary("incomplete", ["search"])
                self.assertFalse((self.out / f"solution_{LEVEL}.json").exists())

    def test_exhaustion_emits_no_replay_or_proof(self):
        report = self.plan["report"]
        row = dict(report["depth_rows"][0], exact_eligible=0, retained=0,
                   exact_rejections=dict.fromkeys(REASONS, 0) | {"stall": 1})
        report.update(status="exhausted", depth_rows=[row], shots=[], prefix_counts=[],
                      candidate_simulations=1, exact_replays=1, search_simulations=3)
        self.plan["native_search_exit"] = 1
        self.run_solver(1)
        self.summary("exhausted", ["search"])
        self.assertFalse((self.out / "replay.log").exists())
        self.assertFalse((self.out / f"solution_{LEVEL}.json").exists())

    def test_numeric_goal_in_early_terminal_never_qualifies(self):
        self.plan["replay"] = dict(won=False, removed=[2, 10], unfired_prefix=3)
        self.run_solver(1)
        self.summary("nonqualifying", ["search", "replay"])

    def test_claimed_win_must_fire_each_aim_and_reach_effective_goal(self):
        for label, record in (("too few", dict(won=True, removed=FRESH[:-1])),
                              ("below q", dict(won=True, removed=[2, 4, 7, 8, 8, 9])),
                              ("contradictory", dict(won=True, removed=[2, 10], unfired_prefix=3))):
            with self.subTest(label=label):
                self.out = self.root / label
                (self.root / "events.jsonl").unlink(missing_ok=True)
                self.plan["replay"] = record
                self.run_solver(2)
                self.summary("incomplete", ["search", "replay"])

    def test_bad_native_goal_or_engine_error_never_replays(self):
        for label, fields in (("goal outside supply", {"required": 12}), ("bad denominator", {"counting_supply": True}),
                              ("rounded aim", {"shots": [[0.1, 1.0, 0.5]] * 6})):
            with self.subTest(label=label):
                self.out = self.root / label
                (self.root / "events.jsonl").unlink(missing_ok=True)
                self.plan["report"] = search_report(self.fixture.read_bytes()) | fields
                self.run_solver(2)
                self.summary("incomplete", ["search"])
        self.out = self.root / "search-error"
        (self.root / "events.jsonl").unlink(missing_ok=True)
        self.plan["search_error"] = "SCRIPT ERROR: synthetic adapter failure"
        self.run_solver(2)
        self.summary("incomplete", ["search"])
        self.assertIn(self.plan["search_error"], (self.out / "search.log").read_text())

    def test_replay_engine_error_preserves_provisional_proof_and_cost(self):
        self.plan["replay_error"] = "SCRIPT ERROR: synthetic replay failure"
        self.run_solver(2)
        result = self.summary("incomplete", ["search", "replay"])
        self.assertEqual(result["search"]["search_simulations"], 13)
        self.assertEqual(result["replay"]["exit"], 2)
        self.assertTrue((self.out / f"solution_{LEVEL}.json").is_file())
        self.assertIn(self.plan["replay_error"], (self.out / "replay.log").read_text())

    def test_winning_replay_with_a_decline_or_prior_crossing_does_not_qualify(self):
        for label, counts, failed in (("decline", [2, 6, 8, 7, 9, 10], "nondecreasing"),
                                      ("prior crossing", [2, 6, 8, 9, 10, 10], "goal_first_on_last")):
            with self.subTest(label=label):
                self.out = self.root / label
                (self.root / "events.jsonl").unlink(missing_ok=True)
                self.plan["replay"] = dict(won=True, removed=counts)
                self.run_solver(1)
                result = self.summary("nonqualifying", ["search", "replay"])
                self.assertFalse(result["replay"]["criteria"][failed])

    def test_native_timeouts_are_incomplete_with_distinct_stage_receipts(self):
        for phase in ("search", "replay"):
            with self.subTest(phase=phase):
                self.out = self.root / phase
                (self.root / "events.jsonl").unlink(missing_ok=True)
                self.assert_timeout(phase)

    def assert_timeout(self, phase):
        options, environment = self.options()
        real_run = subprocess.run
        command_script = SEARCH_SCRIPT if phase == "search" else REPLAY_SCRIPT
        expected_seconds = 900 if phase == "search" else 600

        def run_with_timeout(command, *args, **kwargs):
            if command_script in command:
                self.assertEqual(kwargs.get("timeout"), expected_seconds)
                raise subprocess.TimeoutExpired(command, expected_seconds)
            return real_run(command, *args, **kwargs)

        with patch.dict(os.environ, environment, clear=True), patch.object(sys, "argv", [str(SCRIPT), *options]), \
                patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]), \
                patch.object(subprocess, "run", side_effect=run_with_timeout), \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(runpy.run_path(str(SCRIPT))["main"](), 2)
        result = self.summary("incomplete", ["search"] if phase == "replay" else [])
        self.assertEqual(result[phase]["exit"], "timeout")
        proof = self.out / f"solution_{LEVEL}.json"
        self.assertEqual(proof.is_file(), phase == "replay")

    def test_missing_or_shadowed_fixture_rejected_before_native(self):
        self.installed.unlink()
        self.run_solver(2)
        self.assertFalse(self.out.exists())
        self.assertEqual(self.events(), [])
        self.installed.write_bytes(self.fixture.read_bytes())
        shadow = self.sandbox / "data/levels" / f"level_{LEVEL}.json"
        for contents in (b"{}", self.fixture.read_bytes()):
            with self.subTest(same_bytes=contents == self.fixture.read_bytes()):
                shadow.write_bytes(contents)
                self.run_solver(2)
                self.assertFalse(self.out.exists())
                self.assertEqual(self.events(), [])
        shadow.unlink()
        self.write(shadow.parent / "index.json", {"levels": [{"id": f"0{LEVEL}", "file": "other.json"}]})
        self.run_solver(2)
        self.assertFalse(self.out.exists())
        self.assertEqual(self.events(), [])

    def test_infeasible_target_or_different_native_script_stops_before_search(self):
        self.run_solver(2, target=10)
        self.assertFalse(self.out.exists())
        self.assertEqual(self.events(), [])
        for relative in (SOLVER_SCRIPT, "tests/gameplay/support/level_sim.gd"):
            with self.subTest(relative=relative):
                path = self.sandbox / relative
                original = path.read_bytes()
                path.write_text("changed sandbox solver input")
                self.run_solver(2)
                self.assertFalse(self.out.exists())
                self.assertEqual(self.events(), [])
                path.write_bytes(original)

    def test_changed_search_report_or_proof_stops_before_replay(self):
        for stage in ("search", "replay"):
            with self.subTest(stage=stage):
                self.out = self.root / stage
                options, environment = self.options()
                with patch.dict(os.environ, environment, clear=True), patch.object(sys, "argv", [str(SCRIPT), *options]), \
                        patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]), \
                        redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    tool = runpy.run_path(str(SCRIPT))
                    namespace = tool["run"].__globals__
                    original = namespace["native"]

                    def native_with_changed_evidence(phase, *args, **kwargs):
                        if phase == stage == "replay":
                            with kwargs["proof"].open("ab") as stream:
                                stream.write(b"\n")
                        result = original(phase, *args, **kwargs)
                        if phase == stage == "search":
                            with (self.out / "search-report.json").open("ab") as stream:
                                stream.write(b"\n")
                        return result

                    with patch.dict(namespace, native=native_with_changed_evidence):
                        self.assertEqual(tool["main"](), 2)
                result = self.summary("incomplete", ["search"])
                self.assertIn("changed before", result["error"])
                self.assertFalse((self.out / "replay.log").exists())
                (self.root / "events.jsonl").unlink()

    def test_nonempty_output_is_untouched(self):
        self.out.mkdir()
        sentinel = self.out / "summary.json"
        sentinel.write_bytes(b"existing run\n")
        self.run_solver(2)
        self.assertEqual(sentinel.read_bytes(), b"existing run\n")
        self.assertEqual(self.events(), [])


if __name__ == "__main__":
    unittest.main()
