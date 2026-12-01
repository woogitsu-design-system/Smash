# Alpine 119/9115 exact opener on the low-supply ground fixture

The exact opener recovered from the ground fixture’s lite profile counted two removals in both ordinary replays, one short of the goal. The replays used the same aim, fixture, goal of three, 14 base shots and a seven-shot cap for three stars. [Lite replay](alpine_119_9115_ground_opener/lite/replay.json) · [Full replay](alpine_119_9115_ground_opener/full/replay.json) · [Evidence ledger](alpine_119_9115_ground_opener/ledger.json)

The earlier benchmark on this ground fixture passed both stability endpoints and rejected it at F5. Its lite profile counted `[2, 4]` in 211 simulations. With four counting targets and a provisional goal of three, the F5 threshold was `0.65 × 3 = 1.95` opening removals. The count of two exceeded that limit. The benchmark ended at F5. In each new ordinary replay the count corresponds to 66.7% of the goal. [Earlier ground benchmark](generator_ground_target_119_low_supply.md)

| Stage | Active goal | Base ammo | Observed opener |
| --- | ---: | ---: | --- |
| Instrumented lite profile recheck | 4 | 7 | One shot, two counted removals |
| Ordinary lite stock replay | 3 | 14 | `[2]`, no win |
| Ordinary full stock replay | 3 | 14 | `[2]`, no win |

The instrumented profile matched `[2, 4]`, 211 simulations and both ordered stock in-play rosters. It kept the exact depth-one recheck supplying or strictly increasing the opening count and kept the earlier witness on ties. The retained aim `[0.5539998412132263, 1.0999999046325684, 0.04000018537044525]` fired once and counted `p03` and `p13`; six bodies were in the tracker’s separate gone mask. The profiler’s goal override of 999 was clamped to the four counting targets. The rounded final route starts at `[0.60, 1.10, −0.67]`. Use the archived proof for the exact depth-one aim. [Exact proof](alpine_119_9115_ground_opener/one-aim.json) · [Profile verification](alpine_119_9115_ground_opener/profile-verification.json)

The verified profile gated the ordinary lite replay. A complete lite prefix and cleanup gated full. Each stock replay emitted one `REPLAY {"removed":[2],"won":false}` record. The ordinary stock replay records aggregate counts and strict verdicts. The two counted IDs above come from the instrumented profile. All three native processes and their checkers exited zero. Cleanup verified the lab overlay, campaign shadow and temporary user data were absent. The profile log includes a Jolt job-limit warning, and all three logs retain Godot shutdown diagnostics. [Profile log](alpine_119_9115_ground_opener/profile.log) · [Lite native log](alpine_119_9115_ground_opener/lite/replay.log) · [Full native log](alpine_119_9115_ground_opener/full/replay.log)

## Reproduction

The measurement ran at `29d4447bad89092c75a343e6ff1e9dc964751095`, matching runtime source `81b3f981232e8953fc6069794c5b0763a9503a8b` outside `docs/`. Run from the report checkout with Godot `4.6.stable.official.89cea1439` on `PATH` and no other Godot process running. The commands use a fresh imported sandbox and reproduce the profile, then the ordinary lite and full replays after their respective checks. Each headless Linux/Jolt process runs at fixed 60 FPS with a 1,200-second limit. [Frozen plan](alpine_119_9115_ground_opener/plan.json) · [Archive checksums](alpine_119_9115_ground_opener/SHA256SUMS) · [Exact raw fixture](generator_ground_target_119_low_supply/seed_119_ground_level_9115.json)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_119_9115_ground_opener"
fixture="$docs/generator_ground_target_119_low_supply/seed_119_ground_level_9115.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/ground-opener-9115-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' 9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 \
  "$engine" | sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" 81b3f981232e8953fc6069794c5b0763a9503a8b
"$study/source/tools/sandbox.sh" "${box##*/}" import

env -u PYTHONOPTIMIZE python3 -B - "$archive" "$fixture" "$study" "$box" "$engine" <<'PY'
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

archive, fixture, study, box, engine = map(Path, sys.argv[1:])
installed = box / "tests/gameplay/levels/level_9115.json"
shadow = box / "data/levels/level_9115.json"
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

def native(stage, script, args, overrides):
    log = study / f"{stage}.log"
    with tempfile.TemporaryDirectory(prefix=f".{stage}-userdata-", dir=study) as tmp:
        isolated = {}
        for key, name in (("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"),
                          ("XDG_CACHE_HOME", "cache")):
            path = Path(tmp) / name
            path.mkdir()
            isolated[key] = str(path)
        with log.open("x") as stream:
            subprocess.run(
                [str(engine), "--headless", "--path", str(box), "--fixed-fps", "60",
                 "-s", script, "--", *args],
                env=environment | isolated | overrides,
                stdout=stream, stderr=subprocess.STDOUT, timeout=1200, check=True,
            )
    lines = log.read_text().splitlines()
    assert lines[0].startswith("Godot Engine v4.6.stable.official.89cea1439 ")
    shutdown = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")
    errors = [line.lstrip() for line in lines
              if line.lstrip().startswith(("ERROR", "SCRIPT ERROR", "Parse Error", "FATAL"))]
    assert all(shutdown.fullmatch(line) for line in errors)
    return lines

proof = archive / "one-aim.json"
proof_bytes = proof.read_bytes()
fixture_bytes = fixture.read_bytes()
assert sha256(fixture_bytes).hexdigest() == read(proof)["fixture_sha256"]
solver = archive.parent / "alpine_9102_opener/solver_observer.gd"
assert sha256(solver.read_bytes()).hexdigest() == "550b912d4548ba81a44a768f79827b17b45e840e44a2968668c7745d8601f79c"

assert all(vacant(path) for path in (installed, shadow, observer))
try:
    installed.write_bytes(fixture_bytes)
    observer.mkdir()
    shutil.copyfile(archive / "profile_observer.gd", observer / "profile_observer.gd")
    shutil.copyfile(solver, observer / "solver_observer.gd")
    profile = study / "profile.json"
    lines = native("profile", "res://opener_trace/profile_observer.gd",
                   ["9115", "9115", "7", str(profile)], {})
    assert read(profile) == read(archive / "profile.json")
    assert sha256(profile.read_bytes()).hexdigest() == read(proof)["profile_sha256"]
    assert read(profile)["shots"] == read(proof)["shots"]
    assert any("removed-after-shot=[2, 4]" in line and "(211 sims," in line for line in lines)
    rosters = [line.split("left on the table: ", 1)[1]
               for line in lines if "left on the table: " in line]
    assert rosters == [" ".join(row) for row in read(archive / "profile-verification.json")["profile_left"]]
    assert installed.read_bytes() == fixture_bytes
finally:
    if observer.exists():
        shutil.rmtree(observer)
    installed.unlink(missing_ok=True)

for mode, real in (("lite", "0"), ("full", "1")):
    assert all(vacant(path) for path in (installed, shadow, observer))
    try:
        installed.write_bytes(fixture_bytes)
        lines = native(mode, "res://tools/gameplay/gen/replay_progress.gd",
                       ["9115", str(proof)], {"SOLVE_REAL": real})
        assert installed.read_bytes() == fixture_bytes and proof.read_bytes() == proof_bytes
    finally:
        installed.unlink(missing_ok=True)
    records = [json.loads(line[7:]) for line in lines if line.startswith("REPLAY ")]
    assert records == [read(archive / mode / "replay.json")["replay"]] == [{"removed": [2], "won": False}]
    assert vacant(installed) and vacant(shadow)
print(study)
PY
```
