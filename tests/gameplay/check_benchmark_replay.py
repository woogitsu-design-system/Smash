"""Exercise the benchmark replay and opening-audit protocols against an imported Godot sandbox.

Usage: python3 tests/gameplay/check_benchmark_replay.py /tmp/ssbox/NAME
"""

import json
import math
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def run_tool(box, script, args, prefix, *, env=None):
    proc = subprocess.run(
        [
            "godot", "--headless", "--path", str(box), "--fixed-fps", "60",
            "-s", script, "--", *args,
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=90,
        env=env,
    )
    records = [json.loads(s[len(prefix):]) for s in proc.stdout.splitlines() if s.startswith(prefix)]
    return proc.returncode, records, proc.stdout


def replay(box, proof, level, shots, *, full_scene=False):
    proof.write_text(json.dumps({"shots": shots}))
    return run_tool(box, "res://tools/gameplay/gen/replay_progress.gd",
                    [str(level), str(proof)], "REPLAY ",
                    env={**os.environ, "SOLVE_REAL": "1" if full_scene else "0"})


def check_full_prefix_teardown(box, proof):
    archive = Path(__file__).resolve().parent / "alpine_9119_depth_trace" / "v0"
    target = box / "tests/gameplay/levels/level_9119.json"
    existing = target.read_bytes() if target.exists() else None
    shots = json.loads((archive / "aims.json").read_text())["shots"]
    try:
        target.write_bytes((archive / target.name).read_bytes())
        code, records, log = replay(box, proof, 9119, shots + [shots[0]], full_scene=True)
        # The third aim must stay unfired after the first two have won the full scene.
        assert "SCRIPT ERROR:" not in log, log
        assert code == 0 and records == [{"won": False, "removed": [2, 4], "unfired_prefix": 3}], log
    finally:
        if existing is None:
            target.unlink(missing_ok=True)
        else:
            target.write_bytes(existing)


def check_first_shot(box, points):
    script = "res://tools/gameplay/probe_first_shot.gd"
    args = ["9200", "1", str(points)]
    hit = [-0.625, 1.125, 0.1875]
    miss = [0, 3, 0]
    points.write_text(json.dumps([hit, miss, hit]))
    code, records, log = run_tool(box, script, args, "FIRST_SHOT ")
    assert code == 0 and len(records) == 1 and "SCRIPT ERROR:" not in log, log
    report = records[0]
    assert report["level"] == 9200 and report["profile_max_shots"] == 1, log
    # Each bottle contributes three generated aims. All six tie on a single removal.
    generated = report["generated"]
    assert (generated["count"], generated["tie_count"], generated["best_removed"]) == (6, 6, 1), log
    assert math.dist(generated["best_aim"], [-0.66, 1.11, 0.18]) < 0.001, log
    # The repeated hit starts from the same fresh state after the intervening miss.
    assert report["known"] == [
        {"aim": hit, "removed": 1}, {"aim": miss, "removed": 0}, {"aim": hit, "removed": 1},
    ], log

    points.write_text(json.dumps([[0, True, 0]]))
    code, records, log = run_tool(box, script, args, "FIRST_SHOT ")
    assert code != 0 and not records and "Expected three numeric coordinates" in log, log


def main(box):
    # Exact two-shot solution for the Alpine turntable fixture.
    shots = [[-0.66, 1.11, 0.18], [-0.22, 1.11, -0.61]]
    with TemporaryDirectory() as temp:
        proof = Path(temp) / "proof.json"
        code, records, log = replay(box, proof, 9200, shots)
        assert "SCRIPT ERROR:" not in log, log
        assert code == 0 and records == [{"won": True, "removed": [1, 2]}], log
        code, records, log = replay(box, proof, 9200, shots + [shots[0]])
        rejected = {"won": False, "removed": [1, 2], "unfired_prefix": 3}
        assert "SCRIPT ERROR:" not in log, log
        assert code == 0 and records == [rejected], log
        code, records, log = replay(box, proof, 999999, shots)
        assert code != 0 and not records and "Replay failed:" in log, log
        check_full_prefix_teardown(box, proof)
        check_first_shot(box, Path(temp) / "points.json")
    print("PASS benchmark replay and first-shot audit")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
