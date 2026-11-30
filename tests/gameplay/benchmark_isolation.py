"""Run with python3 tests/gameplay/benchmark_isolation.py on Linux."""

import fcntl
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from unittest.mock import patch

GEN = Path(__file__).resolve().parents[2] / "tools/gameplay/gen"
sys.path[:0] = [str(GEN), str(GEN.parent)]
from benchmark import benchmark_output, run_benchmark, sandbox_path


class BenchmarkIsolation(unittest.TestCase):
    def test_private_cache_names(self):
        default = sandbox_path()
        self.assertEqual(default, Path(f"/tmp/ssbox/alpine-generator-v0-{os.getuid()}"))
        self.assertNotEqual(default, sandbox_path("worker-a"))
        self.assertNotEqual(sandbox_path("worker-a"), sandbox_path("worker-b"))
        for name in ("", "..", "../elsewhere", "/tmp/another", "a.lock", "a" * 65):
            with self.subTest(name=name), self.assertRaises(ValueError):
                sandbox_path(name)

    def test_waits_for_its_own_import_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "generation.json").write_text('{"seed": 41}')
            first, second = root / "first", root / "second"
            waiting = Event()
            real_flock = fcntl.flock

            def watch_flock(fd, mode):
                waiting.set()
                return real_flock(fd, mode)

            with (
                ThreadPoolExecutor(max_workers=2) as pool,
                (root / "first.lock").open("a") as held,
                patch("benchmark.fcntl.flock", side_effect=watch_flock),
                patch("benchmark.run_fingerprint", side_effect=RuntimeError("entered")),
            ):
                real_flock(held, fcntl.LOCK_EX)
                blocked = pool.submit(run_benchmark, root, [], 1, False, first)
                self.assertTrue(waiting.wait(5))
                independent = pool.submit(run_benchmark, root, [], 1, False, second)
                with self.assertRaisesRegex(RuntimeError, "entered"):
                    independent.result(timeout=5)
                self.assertFalse(blocked.done())
                real_flock(held, fcntl.LOCK_UN)
                with self.assertRaisesRegex(RuntimeError, "entered"):
                    blocked.result(timeout=5)

    def test_output_collision_across_workers(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            out = parent / "current"
            other = sandbox_path("other")
            with benchmark_output(out, sandbox_path()):
                with benchmark_output(parent / "sibling", other):
                    pass
                (parent / "alias").symlink_to(out, target_is_directory=True)
                for target in (out, out / "nested", parent, parent / "alias"):
                    with self.subTest(target=target):
                        proc = subprocess.run(
                            [sys.executable, str(GEN / "alpine_lab.py"), "--benchmark",
                             "--sandbox", "other", "--out", str(target)],
                            capture_output=True, text=True, timeout=10,
                        )
                        self.assertEqual(proc.returncode, 2, proc.stderr)
                        self.assertIn("overlaps an active run", proc.stderr)
                self.assertFalse((out / "nested").exists())
            with benchmark_output(out, other):
                self.assertEqual(list(out.iterdir()), [])

    def test_output_cannot_overwrite_a_sandbox(self):
        box = sandbox_path("worker")
        for out in (box, box / "results", sandbox_path("other"), box.parent.parent):
            with self.subTest(out=out), self.assertRaisesRegex(ValueError, "sandbox"):
                with benchmark_output(out, box):
                    self.fail("overlapping path was accepted")

    def test_sibling_output_and_invalid_files(self):
        box = sandbox_path("worker")
        box.parent.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=box.parent) as tmp:
            root = Path(tmp)
            with benchmark_output(root, box):
                pass
            file = root / "regular-file"
            file.touch()
            alias = root / "alias"
            alias.symlink_to(root, target_is_directory=True)
            for out, cache in ((file, box), (root / "results", file), (root / "results", alias)):
                with self.subTest(out=out, cache=cache), self.assertRaises(ValueError):
                    with benchmark_output(out, cache):
                        self.fail("invalid path accepted")

    def test_rejects_checkout_parent(self):
        proc = subprocess.run(
            [sys.executable, str(GEN / "alpine_lab.py"), "--benchmark",
             "--out", str(GEN.parents[3])],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("outside the checkout", proc.stderr)


if __name__ == "__main__":
    unittest.main()
