# Alpine 9102 first-shot witness

One exact first-depth aim from the removal profile transferred to a three-star win in one shot under ordinary lite rules. This was the same −2 mm fixture for seed 41, level 9102, that the stock benchmark rejected at F5. The replay reached the ordinary goal of three removals on the opening shot. The separate benchmark applied its 65% opening limit to a provisional goal of three. [Downstream benchmark](alpine_9102_offset_downstream.md) · [Raw fixture](alpine_9102_column_offset/seed_41_level_9102_minus.json) · [Exact aim](alpine_9102_opener/one-aim.json)

A separate replay tested the same aim and fixture in the full Alpine scene. [Full-scene result](alpine_9102_opener_full.md)

## Results

| Step | Goal and base ammo | Observed result |
| --- | --- | --- |
| Instrumented stock profile | Active goal 4, ammo and search budget 5 | `[3, 3, 4]`, 189 search simulations, and all three per-depth in-play rosters matched the earlier stock profile |
| Fresh stock ordinary replay | Authored goal 3, ammo 11 | One fired aim, `{"removed":[3],"won":true}`, with no unfired prefix. The stock replay requires three stars for this victory flag. |

The profiler supplies `goal_required=999`, which gameplay clamps to the four counting targets, and `base_shots_override=5`. It keeps stock candidate selection and reads the removal tracker immediately after the exact recheck. The observer stores the full-precision aim from the recheck that first supplies or strictly increases the depth-one result. Ties retain the first witness. Stock console output prints two-decimal aims for the returned final route. [Observer patch](alpine_9102_opener/observer.patch) · [Profile parity receipt](alpine_9102_opener/profile-verification.json)

The profile witness fired at `[0.6870537400245667, 1.1099960803985596, -0.6699391603469849]`. Its counted removals were `p01`, `p02`, and `p10`. The tracker marked 12 bodies gone, and the stock in-play roster had 10 bodies, including the remaining counting target `p03`. The profile receipt retains both lists. The ordinary replay reports the aggregate removal count and victory flag. [Profile receipt](alpine_9102_opener/profile.json) · [Ordinary replay receipt](alpine_9102_opener/replay.json)

Both native processes exited zero and used separate user-data directories. The profile log reports a Jolt job-limit warning, and the replay log reports Godot object and resource diagnostics at exit. Cleanup verified the lab overlay, campaign shadow, and observer paths were absent. The measurement covers one opening on one lite fixture. [Frozen plan](alpine_9102_opener/plan.json) · [Evidence ledger](alpine_9102_opener/ledger.json)

## Reproduction

The measurement ran headless on Linux with Jolt, fixed 60 FPS, and Godot `4.6.stable.official.89cea1439`. The measured checkout `5214d77a5b4e51b9211c2c69bf8c1fedba8995f7` matched the source pin `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with the pinned Godot binary on `PATH` and no concurrent Godot processes. These commands use the archived observer scripts, confirm the new profile against the measured receipt before launching replay, and replay the archived full-precision aim. Each native process has a 1,200-second limit. [Archive checksums](alpine_9102_opener/SHA256SUMS)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
archive="$repo/docs/verification/alpine_9102_opener"
fixture="$repo/docs/verification/alpine_9102_column_offset/seed_41_level_9102_minus.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/opener-9102-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' 9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 \
  "$engine" | sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" 0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42
"$study/source/tools/sandbox.sh" "${box##*/}" import

env -u PYTHONOPTIMIZE python3 -B - "$archive" "$fixture" "$study" "$box" "$engine" <<'PY'
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

archive, fixture, study, box, engine = map(Path, sys.argv[1:])
installed = box / "tests/gameplay/levels/level_9102.json"
shadow = box / "data/levels/level_9102.json"
observer = box / "opener_trace"
prefixes = ("SOLVE_", "LAB_", "SS_", "UI_", "SNACK_", "GODOT_")
environment = {
    key: value for key, value in os.environ.items()
    if key != "PROFILE_LEFT" and not key.startswith(prefixes)
}

def read(path):
    return json.loads(path.read_bytes())

def vacant(path):
    return not path.exists() and not path.is_symlink()

def native(stage, script, *args):
    with tempfile.TemporaryDirectory(prefix=f".{stage}-userdata-", dir=study) as tmp:
        isolated = {}
        for key, name in (("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"),
                          ("XDG_CACHE_HOME", "cache")):
            path = Path(tmp) / name
            path.mkdir()
            isolated[key] = str(path)
        log_path = study / f"{stage}.log"
        with log_path.open("x") as log:
            subprocess.run(
                [str(engine), "--headless", "--path", str(box), "--fixed-fps", "60",
                 "-s", script, "--", *args],
                env=environment | isolated, stdout=log, stderr=subprocess.STDOUT,
                timeout=1200, check=True,
            )
        assert not any(line.startswith(("SCRIPT ERROR:", "Parse Error"))
                       for line in log_path.read_text().splitlines())

proof = archive / "one-aim.json"
fixture_bytes = fixture.read_bytes()
assert hashlib.sha256(fixture_bytes).hexdigest() == read(proof)["fixture_sha256"]
assert all(vacant(path) for path in (installed, shadow, observer))
try:
    installed.write_bytes(fixture_bytes)
    observer.mkdir()
    for name in ("profile_observer.gd", "solver_observer.gd"):
        shutil.copyfile(archive / name, observer / name)
    measured = study / "profile.json"
    native("profile", "res://opener_trace/profile_observer.gd",
           "9102", "9102", "5", str(measured))
    assert read(measured) == read(archive / "profile.json")
    assert read(measured)["shots"] == read(proof)["shots"]
    assert installed.read_bytes() == fixture_bytes and vacant(shadow)
    shutil.rmtree(observer)
    native("replay", "res://tools/gameplay/gen/replay_progress.gd", "9102", str(proof))
    markers = [
        json.loads(line.removeprefix("REPLAY "))
        for line in (study / "replay.log").read_text().splitlines() if line.startswith("REPLAY ")
    ]
    assert markers == [read(archive / "replay.json")["replay"]] == [{"removed": [3], "won": True}]
finally:
    if observer.exists():
        shutil.rmtree(observer)
    installed.unlink(missing_ok=True)
assert all(vacant(path) for path in (installed, shadow, observer))
print(study)
PY
```
