"""Compare the uninterrupted and paused measurements from the 9100 probe."""

import json
import math
from pathlib import Path
import sys


archive = Path(__file__).resolve().parent
root = Path(sys.argv[1]) if len(sys.argv) > 1 else archive
control = json.loads((root / "control.json").read_text())
paused = json.loads((root / "paused.json").read_text())
survivors = {f"p{i:02d}" for i in range(1, 29)} - {"p02", "p06", "p15", "p19"}

for mode, report in (("control", control), ("paused", paused)):
    assert (report["mode"], report["level"], report["step_degrees"]) == (mode, 9100, 45)
    assert report["failures"] == []
    assert report["outcome"] == {"fired": 3, "removals": [2, 3, 7], "stars": 3, "turns": 2, "won": True}

assert paused["held_exactly"] == {"background_60": True, "foreground_5": True}
for phase in ("turn_entry", "midturn", "first_ready"):
    before, after = control[phase], paused[phase]
    assert before["bodies"].keys() == after["bodies"].keys() == survivors
    pairs = [(before["bodies"][key], after["bodies"][key]) for key in sorted(survivors)]
    pairs.append((before["ring"], after["ring"]))
    position_mm = 1000 * max(math.dist(left[:3], right[:3]) for left, right in pairs)
    basis = max(
        math.dist(left[offset:offset + 3], right[offset:offset + 3])
        for left, right in pairs
        for offset in (3, 6, 9)
    )
    assert position_mm < 3 and basis < 0.003
    print(f"{phase}: max origin delta {position_mm:.9f} mm, max basis-axis delta {basis:.12f}")
