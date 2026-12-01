"""Exercise the benchmark replay, opening audit and profile witnesses in an imported Godot sandbox.

Usage: python3 tests/gameplay/check_benchmark_replay.py /tmp/ssbox/NAME
"""

import hashlib
import json
import math
import os
import re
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


def check_profile_witness(box, proof):
    script = "res://tools/gameplay/removal_profile.gd"
    env = {**os.environ, "SOLVE_BEAM": "2", "SOLVE_OFFSETS": "3"}
    env.pop("PROFILE_WITNESS", None)
    for opt_in in (False, True):
        code, records, log = run_tool(
            box, script, ["9200", "9200", "2"], "PROFILE_WITNESS ",
            env={**env, "PROFILE_WITNESS": "1"} if opt_in else env,
        )
        assert code == 0 and "SCRIPT ERROR:" not in log, log
        matches = re.findall(r"^PROFILE L9200 .*removed-after-shot=(\[[^\]]*\])", log, re.MULTILINE)
        assert len(matches) == 1, log
        counts = json.loads(matches[0])
        assert counts == [1, 2], log
        assert len(records) == int(opt_in), log

    report, = records
    fixture = box / "tests/gameplay/levels/level_9200.json"
    assert set(report) == {
        "level", "fixture_sha256", "profile_max_shots", "beam_width", "offsets_per_body", "depths",
    }, log
    assert report["fixture_sha256"] == hashlib.sha256(fixture.read_bytes()).hexdigest(), log
    assert (report["level"], report["profile_max_shots"],
            report["beam_width"], report["offsets_per_body"]) == (9200, 2, 2, 3), log
    assert len(report["depths"]) == 2, log
    for depth, (witness, removed) in enumerate(zip(report["depths"], counts), 1):
        assert set(witness) == {"depth", "removed", "required", "shots_used", "won", "shots"}, log
        assert (witness["depth"], witness["removed"], witness["required"],
                witness["shots_used"]) == (depth, removed, 2, depth), log
        assert witness["won"] is (depth == 2), log
        assert len(witness["shots"]) == depth, log
        for point in witness["shots"]:
            assert isinstance(point, list) and len(point) == 3, log
            assert all(type(value) in (int, float) and math.isfinite(value) for value in point), log

    # This fixture's authored goal and ammo match the profile's two-shot overrides.
    code, records, log = replay(box, proof, 9200, report["depths"][-1]["shots"])
    assert code == 0 and "SCRIPT ERROR:" not in log, log
    assert records == [{"won": True, "removed": [1, 2]}], log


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
        check_profile_witness(box, proof)
    print("PASS benchmark replay and first-shot audit")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
