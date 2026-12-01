"""Exercise the Alpine benchmark's opt-in F9 integration without Godot."""

from contextlib import ExitStack, nullcontext, redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
from types import ModuleType
import unittest
from unittest.mock import Mock, call, patch

GENERATOR = Path(__file__).resolve().parents[2] / "tools/gameplay/gen"
sys.path.insert(0, str(GENERATOR))

import alpine_lab as lab
import benchmark


class RandomPlayBenchmarkTest(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.box = self.root / "sandbox"
        (self.box / "tests/gameplay/levels").mkdir(parents=True)
        self.entries = [{"id": uid, "draw": 1, "target": 5} for uid in range(9100, 9104)]
        self.fingerprint = {"engine": "test", "fingerprint": "a" * 64}
        self.stages = []
        stack.enter_context(redirect_stdout(StringIO()))
        stack.enter_context(patch.object(benchmark, "run_fingerprint", return_value=self.fingerprint))
        stack.enter_context(patch.object(benchmark.layout, "load_products", return_value={}))
        stack.enter_context(patch.object(benchmark.layout, "build_layout", return_value=[]))
        stack.enter_context(patch.object(benchmark.layout, "counting_items", return_value=7))
        stack.enter_context(patch.object(benchmark.layout, "to_level_json",
                                         side_effect=self.calibrated))
        stack.enter_context(patch.object(benchmark.subprocess, "run", side_effect=self.native))

    def make_output(self, name):
        out = self.root / name
        out.mkdir()
        (out / "generation.json").write_text(json.dumps({"seed": 41, "levels": self.entries}))
        recipes = [
            {"id": entry["id"], "layers": [], "goal": {"type": "remove_count", "required": 5}}
            for entry in self.entries
        ]
        (out / "chapter_03.py").write_text(f"LEVELS = {recipes!r}\n")
        for spec in recipes:
            (out / f"level_{spec['id']}.json").write_text(json.dumps(self.calibrated(spec, [], {})))
        return out

    @staticmethod
    def calibrated(spec, _items, _catalog):
        return {"id": spec["id"], "goal": spec["goal"], "stars": {"three_star_max_shots": 6}}

    def native(self, command, **kwargs):
        if "-s" not in command:
            self.assertEqual(command[-1], "import")
            return subprocess.CompletedProcess(command, 0)
        script, separator, uid = command[command.index("-s") + 1 : command.index("-s") + 4]
        self.assertEqual(separator, "--")
        script = Path(script).name
        level = int(uid)
        self.stages.append((level, script))
        if script == "test_stability.gd":
            duration = "20.0" if kwargs["env"]["LAB_LONG_SETTLE"] == "1" else "3.5"
            text = (
                f"LAB level {level} max displacement 1.07 mm\n"
                f"PASS level {level} stability: 24 objects, {duration} s, "
                "max move h=1.0 mm v=0.4 mm, max tilt 0.04 deg, removed=0 damaged=0 state=READY\n"
                "stability: 1 level(s), 0 failure(s)"
            )
        elif script == "removal_profile.gd":
            text = (f"PROFILE L{level} objects=24 counting=7 required=5 stars=6/9  "
                    "removed-after-shot=[2, 3, 4, 5, 6, 7]  (300 sims, 1s)")
        elif script == "slow_solvability.gd":
            shots = [[1, 1, 1], [1, 2, 1], [1, 3, 1], [1, 4, 1]]
            proof = {"level": level, "shots": shots, "shots_used": 4, "stars": 3,
                     "solved": True, "required": 6, "removed": 6, "three_star_max_shots": 6, "sims": 121}
            (Path(command[-1]) / f"solution_{level}.json").write_text(json.dumps(proof))
            points = " -> ".join(f"({x:.2f}, {y:.2f}, {z:.2f})" for x, y, z in shots)
            text = (f"PASS level {level} 3★ in 4 shot(s) (limit 6, 6/6 removed, 121 sims, 0.1s): {points}"
                    "\nsolvability: 1 level(s), 0 failure(s)")
        elif script == "replay_progress.gd":
            removed = [2, 2, 2, 6] if level == 9101 else [2, 3, 5, 6]
            text = "REPLAY " + json.dumps({"removed": removed, "won": True})
        else:
            self.fail(f"Unexpected native stage: {script}")
        kwargs["stdout"].write(text + "\n")
        return subprocess.CompletedProcess(command, 0)

    def stock_files(self, out):
        paths = ["benchmark.json", "run.json"] + [f"{e['id']}/result.json" for e in self.entries]
        return {name: (out / name).read_bytes() for name in paths}

    def random_runner(self, effects=None, *, holdout_effects=None):
        def run(logs, box, uid, required, fingerprint, timeout, *, holdout=False):
            self.assertEqual(type(uid), int)
            self.assertEqual(type(required), int)
            name = f"level_{uid}.json"
            calibrated = json.loads((logs / name).read_bytes())
            self.assertEqual(calibrated["goal"]["required"], 6)
            self.assertEqual(json.loads((logs.parent / name).read_bytes())["goal"]["required"], 5)
            outcomes = holdout_effects if holdout else effects
            if outcomes is not None:
                outcome = outcomes[uid]
                if isinstance(outcome, RuntimeError):
                    raise outcome
                return outcome
            return {"status": "pass"}

        module = ModuleType("random_play")
        module.run_random_play = Mock(side_effect=run)
        return module

    def assert_random_calls(self, module, out, ids):
        self.assertEqual(module.run_random_play.call_args_list, [
            call(out / str(uid), self.box, uid, 6, self.fingerprint, 5) for uid in ids
        ])

    def test_fresh_f9_failures_are_separate_and_do_not_stop_later_slots(self):
        control = self.make_output("stock")
        trial = self.make_output("opt-in")
        with patch.dict(sys.modules, {"random_play": None}):
            benchmark.run_benchmark(control, self.entries, 5, False, self.box, targeted=True)
        before = self.stock_files(control)
        stock = json.loads(before["benchmark.json"])
        self.assertEqual([row["failed_filter"] for row in stock["levels"]], [None, 8, None, None])

        module = self.random_runner({
            9100: RuntimeError("native F9 missing terminal marker"),
            9102: {"status": "fail"},
            9103: {"status": "pass"},
        })
        with patch.dict(sys.modules, {"random_play": module}):
            with self.assertRaisesRegex(RuntimeError, r"(?i)incomplete"):
                benchmark.run_benchmark(trial, self.entries, 5, False, self.box,
                                        targeted=True, random_play=True)
        self.assert_random_calls(module, trial, [9100, 9102, 9103])
        self.assertEqual(self.stock_files(trial), before)

    def test_targeted_resume_checks_cached_calibrated_pass_only(self):
        out = self.make_output("resume")
        benchmark.run_benchmark(out, self.entries, 5, False, self.box, targeted=True)
        before = self.stock_files(out)
        self.stages.clear()
        module = self.random_runner({9100: {"status": "fail"}})
        with patch.dict(sys.modules, {"random_play": module}):
            benchmark.run_benchmark(out, self.entries[:2], 5, True, self.box,
                                    targeted=True, random_play=True)
        self.assert_random_calls(module, out, [9100])
        self.assertEqual(self.stages, [])
        self.assertEqual(self.stock_files(out), before)

    def test_holdout_only_runs_after_a_primary_pass(self):
        out = self.make_output("holdout")
        module = self.random_runner(
            {9100: {"status": "pass"}, 9102: {"status": "fail"}, 9103: RuntimeError("primary timeout")},
            holdout_effects={9100: {"status": "fail"}},
        )
        with patch.dict(sys.modules, {"random_play": module}):
            with self.assertRaisesRegex(RuntimeError, r"(?i)incomplete"):
                benchmark.run_benchmark(out, self.entries, 5, False, self.box,
                                        targeted=True, random_play_holdout=True)
        args = (self.box, 9100, 6, self.fingerprint, 5)
        self.assertEqual(module.run_random_play.call_args_list, [
            call(out / "9100", *args),
            call(out / "9100", *args, holdout=True),
            call(out / "9102", self.box, 9102, 6, self.fingerprint, 5),
            call(out / "9103", self.box, 9103, 6, self.fingerprint, 5),
        ])

    def test_holdout_incomplete_propagates_after_primary_pass(self):
        out = self.make_output("holdout-incomplete")
        module = self.random_runner(holdout_effects={9100: RuntimeError("holdout timeout")})
        with patch.dict(sys.modules, {"random_play": module}):
            with self.assertRaisesRegex(RuntimeError, r"(?i)incomplete"):
                benchmark.run_benchmark(out, self.entries[:1], 5, False, self.box,
                                        targeted=True, random_play_holdout=True)
        args = (out / "9100", self.box, 9100, 6, self.fingerprint, 5)
        self.assertEqual(module.run_random_play.call_args_list, [call(*args), call(*args, holdout=True)])
        summary = json.loads((out / "benchmark.json").read_bytes())
        self.assertEqual((summary["passed"], summary["errors"]), (1, 0))

    def test_cli_requires_benchmark_and_forwards_opt_in(self):
        for flag, holdout in (("--random-play", False), ("--random-play-holdout", True)):
            with self.subTest(flag=flag):
                out = self.root / ("cli-output-" + flag[2:])
                argv = ["alpine_lab", "--out", str(out), flag]
                with patch.object(sys, "argv", argv), redirect_stderr(StringIO()) as stderr:
                    with self.assertRaises(SystemExit) as exited:
                        lab.main()
                self.assertEqual(exited.exception.code, 2)
                self.assertIn(f"{flag} requires --benchmark", stderr.getvalue())
                self.assertFalse(out.exists())

                out.mkdir()
                argv += ["--benchmark", "--level", "9100", "--stage-timeout", "5"]
                with (
                    patch.object(sys, "argv", argv),
                    patch.object(lab, "generate", return_value=self.entries),
                    patch.object(benchmark, "sandbox_path", return_value=self.box),
                    patch.object(benchmark, "benchmark_output", side_effect=lambda *args: nullcontext()),
                    patch.object(benchmark, "run_benchmark") as run,
                ):
                    lab.main()
                run.assert_called_once()
                self.assertEqual(run.call_args.args, (out, self.entries[:1], 5, False, self.box))
                self.assertTrue(run.call_args.kwargs["targeted"])
                if not holdout:
                    self.assertTrue(run.call_args.kwargs["random_play"])
                self.assertIs(run.call_args.kwargs.get("random_play_holdout", False), holdout)


class RandomPlayRunnerTest(unittest.TestCase):
    def test_completed_fail_is_cached_and_fixture_drift_fails_before_native(self):
        import random_play

        archive = GENERATOR.parents[2] / "docs/verification/alpine_111_9105_random_play/receipt.tar.gz"
        name = "level_9105.json"
        with tarfile.open(archive, "r:gz") as receipt:
            fixture, catalog, raw = (
                receipt.extractfile(f"./{member}").read() for member in (name, "products.json", "f9.log")
            )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            logs, box = root / "output/9105", root / "box"
            installed = box / "tests/gameplay/levels" / name
            driver = box / random_play.DRIVER
            for folder in (logs, installed.parent, driver.parent, box / "data/levels"):
                folder.mkdir(parents=True)
            engine = root / "godot"
            engine.write_bytes(b"mocked engine")
            driver.write_bytes((GENERATOR / random_play.DRIVER.name).read_bytes())
            (box / "data/products.json").write_bytes(catalog)
            (box / "data/levels/index.json").write_text('{"levels":[]}')
            (logs.parent / name).write_bytes(fixture)
            calibrated = logs / name
            calibrated.write_bytes(fixture)
            stock = logs / "result.json"
            stock_record = json.dumps({"id": 9105, "required": 10, "failed_filter": None,
                                       "three_star_replay": True}).encode()
            stock.write_bytes(stock_record)
            installed.write_bytes(b"previous installed fixture")

            def native(command, **kwargs):
                self.assertEqual(installed.read_bytes(), fixture)
                kwargs["stdout"].write(raw)
                return subprocess.CompletedProcess(command, 0)

            args = (logs, box, 9105, 10, {"engine": "test", "fingerprint": "fixed"}, 5)
            with (
                patch.object(random_play.shutil, "which", return_value=engine),
                patch.object(random_play.subprocess, "run", side_effect=native) as process,
            ):
                measured = random_play.run_random_play(*args)
                self.assertEqual((measured["status"], measured["completed"], measured["wins"],
                                  measured["three_star_wins"]), ("fail", 20, 20, 8))
                process.assert_called_once()
                process.reset_mock()
                self.assertEqual(random_play.run_random_play(*args), measured)
                process.assert_not_called()
                altered = json.loads(fixture)
                altered["products"][0]["position"][0] += 0.01
                calibrated.write_text(json.dumps(altered))
                with self.assertRaisesRegex(RuntimeError, "differs from generated layout"):
                    random_play.run_random_play(*args)
                process.assert_not_called()
            self.assertEqual(json.loads((logs / "random-play.json").read_bytes())["status"], "incomplete")
            self.assertEqual(installed.read_bytes(), b"previous installed fixture")
            self.assertEqual(stock.read_bytes(), stock_record)


if __name__ == "__main__":
    unittest.main()
