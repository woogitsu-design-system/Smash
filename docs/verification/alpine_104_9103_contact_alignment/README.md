# Alpine 104/9103 symmetric p32 alignment

This archive records the neutral fixture and the two predeclared ±10 mm shifts of `p32` along X. Each variant keeps all other decoded fields, all 36 authored support lists, the eight effective counting targets and exact stock minimum visibility. The arms use the archived target depth five and fixed goal seven. See `ledger.json` for the native endpoints and profile gates and each arm's receipt for timing, input hashes, command, digest and cleanup. The scope ends at F4 and the stock bounded lite profile.

Each arm passed both F4 endpoints at 2.15 mm and produced `[3,5,7,8]`. Goal seven was first reached on shot three in all three arms, leaving the same early F6 rejection. The neutral, minus and plus profiles used 437, 500 and 441 simulations, respectively. Relative to the fixed goal, the measured depth-three margin was zero for both signs. The signed offsets changed neither the observed crossing nor the gate outcome on this fixture.

## Offline verification

Run from this directory. The optional Git checkout verifies equality of relevant runtime trees and the exact stock source blobs. The original host launcher and its helper files had workspace-specific paths. The normalized receipts record their identities and keep full raw process logs alongside the exact fixtures.

```bash
sha256sum -c SHA256SUMS
python3 -B check.py --repo /path/to/Snack-smash
```

The exact prospectively frozen files are `proposal.md`, `plan.json`, `static_check.py`, `static-freeze.sha256`, `static-result.json`, `static-results.sha256` and `native-plan.json`. In the unchanged static manifests, `input/level_9103.json` maps to `neutral/level_9103.json`, and `level_9103_{minus,plus}.json` map to `{minus,plus}/level_9103.json`. Other `input/` files are in the earlier `alpine_104_9103_support_feasibility/evidence/input/` archive. The `source/` paths refer to blobs at the static source revision in `plan.json`. The native launch revision in `preflight.json` equals the measured main baseline on all non-doc paths. The separately listed historical runtime paths also match the earlier neutral source.

## Reproduce the native endpoints

Use a checkout containing the pinned source commits and the archived evidence. Run from this directory with the exact Godot 4.6 build on `PATH` and no other Godot process running. The check compares rounded F4 geometry records and exact profile totals. Reported run time and simulation counts are preserved from the original logs and are printed by each new profile process.

```bash
set -euo pipefail
archive=$PWD
repo=/path/to/Snack-smash
source=$(python3 -B -c 'import json; print(json.load(open("preflight.json"))["source_revision"])')
sha256sum -c SHA256SUMS
python3 -B check.py --repo "$repo"
engine=$(readlink -f "$(command -v godot)")
printf '%s  %s\n' 9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 "$engine" | sha256sum -c -
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/contact-alignment-XXXXXXXX)
git -C "$repo" worktree add --detach "$study/source" "$source"
"$study/source/tools/sandbox.sh" "${box##*/}" import
python3 -B - "$archive" "$study" "$box" "$engine" <<'PY'
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

archive, study, box, engine = map(Path, sys.argv[1:])
sys.path.insert(0, str(archive))
from check import F4, PROFILE

installed = box / "tests/gameplay/levels/level_9103.json"
shadow = box / "data/levels/level_9103.json"
prefixes = ("SOLVE_", "LAB_", "SS_", "UI_", "SNACK_", "GODOT_")
ambient = {k: v for k, v in os.environ.items() if k != "PROFILE_LEFT" and not k.startswith(prefixes)}
assert 9103 not in {row["id"] for row in json.loads((box / "data/levels/index.json").read_bytes())["levels"]}

for arm in ("neutral", "minus", "plus"):
    source_arm = archive / arm
    target_arm = study / arm
    target_arm.mkdir()
    receipt = json.loads((source_arm / "receipt.json").read_bytes())
    fixture = (source_arm / "level_9103.json").read_bytes()
    assert all(not path.exists() and not path.is_symlink() for path in (installed, shadow))
    installed.write_bytes(fixture)
    results = {}
    try:
        for part in ("short", "long", "profile"):
            if part == "profile" and any(results[x] != 0 for x in ("short", "long")):
                assert "profile" not in receipt["stages"]
                break
            row = receipt["stages"][part]
            command = [str(engine) if item == "godot" else str(box) if item == "<private-project>" else item
                       for item in row["command"]]
            with tempfile.TemporaryDirectory(dir=target_arm) as data:
                fresh = {f"XDG_{key}_HOME": str(Path(data) / key.lower()) for key in ("DATA", "CONFIG", "CACHE")}
                for path in fresh.values():
                    Path(path).mkdir()
                logfile = target_arm / f"{part}.log"
                with logfile.open("x") as output:
                    run = subprocess.run(command, env=ambient | fresh | row["environment"], timeout=1200,
                                         stdout=output, stderr=subprocess.STDOUT)
            results[part] = run.returncode
            assert run.returncode == row["exit"] and installed.read_bytes() == fixture and not shadow.exists()
            measured = logfile.read_text()
            reference = (source_arm / f"{part}.log").read_text()
            if part == "profile":
                found, = PROFILE.findall(measured)
                assert json.loads(found[0]) == row["metrics"]["counts"]
            else:
                assert F4.findall(measured) == F4.findall(reference)
                assert measured.split("max displacement ", 1)[1].split(" mm", 1)[0] == row["metrics"]["displacement_mm"]
    finally:
        installed.unlink(missing_ok=True)
    assert all(not path.exists() and not path.is_symlink() for path in (installed, shadow))
print(study)
PY
```
