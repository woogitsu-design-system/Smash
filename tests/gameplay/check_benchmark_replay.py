"""Exercise the benchmark replay protocol against an imported Godot sandbox.

Usage: python3 tests/gameplay/check_benchmark_replay.py /tmp/ssbox/NAME
"""

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def replay(box, proof, level, shots):
    proof.write_text(json.dumps({"shots": shots}))
    proc = subprocess.run(
        [
            "godot", "--headless", "--path", str(box), "--fixed-fps", "60",
            "-s", "res://tools/gameplay/gen/replay_progress.gd",
            "--", str(level), str(proof),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=90,
    )
    records = [json.loads(s[7:]) for s in proc.stdout.splitlines() if s.startswith("REPLAY ")]
    return proc.returncode, records, proc.stdout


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
    print("PASS benchmark replay: winning route, terminal prefix, and load failure")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
