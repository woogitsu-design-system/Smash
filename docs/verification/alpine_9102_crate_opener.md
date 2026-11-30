# Alpine 9102 alternate opener on the selected crate fixture

The exact first-depth aim recovered from the selected crate’s lite profile removed two counting targets in an ordinary full-scene replay and fell one short of the goal. The stock driver recorded `REPLAY {"removed":[2],"won":false}` with one prefix and no unfired-prefix flag. The previously archived original-placement aim recorded zero counted removals when it was applied to the same selected fixture. [Alternate replay](alpine_9102_crate_opener/replay.json) · [Earlier fixed-aim replay](alpine_9102_crate_fixed/replay.json) · [Evidence ledger](alpine_9102_crate_opener/ledger.json)

A follow-up applied this same alternate aim to the original crate placement and recorded the fourth comparison result. Another replay used ordinary lite mode on the selected placement. [Reciprocal replay](alpine_9102_crate_reciprocal.md) · [Ordinary lite replay](alpine_9102_crate_opener_lite.md)

## Exact witness and transfer

The instrumented stock lite profile reproduced `[3, 3, 3, 4]` in 263 search simulations and matched all four ordered in-play rosters from the archived profile. The observer retains the exact recheck that first supplies or strictly increases the depth-one result and preserves the earlier witness on a tie. Its five-shot profile uses a goal override of 999 that gameplay clamps to the four counting targets. The exact witness fired once and counted `p01`, `p02`, and `p10`; the tracker marked 10 bodies gone. These IDs and masks come from the lite profile. [Profile receipt](alpine_9102_crate_opener/profile.json) · [Parity receipt](alpine_9102_crate_opener/profile-verification.json) · [Stock profile](alpine_9102_crate_downstream/profile.log)

The selected aim was `[-0.40791788697242737, 0.9997453689575195, -0.09978555887937546]` and differed component by component from the prior aim `[0.6870537400245667, 1.1099960803985596, -0.6699391603469849]`. The proof stores full-precision values and binds the selected raw fixture and instrumented receipt. The stock profile log rounds the returned route to two decimal places. [Alternate proof](alpine_9102_crate_opener/one-aim.json) · [Prior proof](alpine_9102_opener/one-aim.json)

The validated distinct aim advanced to one fresh stock full replay with the HUD disabled, base cannon, ordinary goal three, 11 base shots and a five-shot cap for three stars. Both processes exited zero and used separate user data. The profile log was byte-identical to the stock profile log, including a Jolt job-limit warning, and both logs include Godot exit diagnostics. Cleanup receipts confirm the fixture, campaign shadow and observer paths were absent. The full replay reports the aggregate for the saved aim. The F5 rejection came from the separate stock lite benchmark. [Byte-identical profile log](alpine_9102_crate_downstream/profile.log) · [Full replay log](alpine_9102_crate_opener/replay.log) · [F5 benchmark](alpine_9102_crate_downstream.md)

## Reproduction

The measurement ran headless on Linux with Jolt, fixed 60 FPS, and Godot `4.6.stable.official.89cea1439`. The measured checkout `301423230f40849977d954285997ff435f08094f` and stock comparison checkout `30b1187aa7b243b25420c8440e219c1c27c7b35c` match the source pin `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with the pinned Godot binary on `PATH` and no other Godot process running. The check regenerates the exact profile observer by changing one fixture SHA in the prior archived observer and verifies both script digests. The archive checker verifies the exact receipts, then independently checks the new profile against the stock comparator before writing the fresh one-aim proof. The full-scene command uses that proof and keeps both checker outputs alongside the new native logs. Each native process has a 1,200-second limit. [Frozen plan](alpine_9102_crate_opener/plan.json) · [Archive checksums](alpine_9102_crate_opener/SHA256SUMS) · [Archive checker](alpine_9102_crate_opener/check.py) · [Selected fixture](alpine_9102_crate_fixed/seed_41_level_9102_crate.json)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_crate_opener"
fixture="$docs/alpine_9102_crate_fixed/seed_41_level_9102_crate.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/crate-opener-9102-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/check.py" archive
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
prior = archive.parent / "alpine_9102_opener"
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

def sha(data):
    return hashlib.sha256(data).hexdigest()

def vacant(path):
    return not path.exists() and not path.is_symlink()

def native(stage, script, args, overrides):
    with tempfile.TemporaryDirectory(prefix=f".{stage}-userdata-", dir=study) as tmp:
        isolated = {}
        for key, name in (("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"),
                          ("XDG_CACHE_HOME", "cache")):
            path = Path(tmp) / name
            path.mkdir()
            isolated[key] = str(path)
        with (study / f"{stage}.log").open("x") as log:
            subprocess.run(
                [str(engine), "--headless", "--path", str(box), "--fixed-fps", "60",
                 "-s", script, "--", *args],
                env=environment | isolated | overrides,
                stdout=log, stderr=subprocess.STDOUT, timeout=1200, check=True,
            )

def checker(mode, *args):
    with (study / f"{mode}-verification.json").open("x") as receipt:
        subprocess.run(
            [sys.executable, "-B", str(archive / "check.py"), mode, *args],
            stdout=receipt, check=True,
        )

archived_proof = archive / "one-aim.json"
fixture_bytes = fixture.read_bytes()
assert sha(fixture_bytes) == read(archived_proof)["fixture_sha256"]
solver = (prior / "solver_observer.gd").read_bytes()
assert sha(solver) == "550b912d4548ba81a44a768f79827b17b45e840e44a2968668c7745d8601f79c"

assert all(vacant(path) for path in (installed, shadow, observer))
try:
    installed.write_bytes(fixture_bytes)
    observer.mkdir()
    profiler = observer / "profile_observer.gd"
    checker("observer", "--out", str(profiler))
    assert sha(profiler.read_bytes()) == "c311172b423c52125c618f1baa29cf50d4bf0d8df6203ef42673a2253b288627"
    (observer / "solver_observer.gd").write_bytes(solver)
    measured = study / "profile.json"
    native("profile", "res://opener_trace/profile_observer.gd",
           ["9102", "9102", "5", str(measured)], {})
    assert read(measured) == read(archive / "profile.json")
    assert installed.read_bytes() == fixture_bytes and vacant(shadow)
finally:
    if observer.exists():
        shutil.rmtree(observer)
    installed.unlink(missing_ok=True)

assert all(vacant(path) for path in (installed, shadow, observer))
proof = study / "one-aim.json"
checker("profile", "--profile", str(measured), "--profile-log", str(study / "profile.log"),
        "--out", str(proof))
proof_bytes = proof.read_bytes()
assert proof_bytes == archived_proof.read_bytes()
assert read(proof)["shots"] != read(prior / "one-aim.json")["shots"]
try:
    installed.write_bytes(fixture_bytes)
    native("replay", "res://tools/gameplay/gen/replay_progress.gd",
           ["9102", str(proof)], {"SOLVE_REAL": "1"})
    assert installed.read_bytes() == fixture_bytes and proof.read_bytes() == proof_bytes
finally:
    installed.unlink(missing_ok=True)

checker("replay", "--profile", str(measured), "--profile-log", str(study / "profile.log"),
        "--proof", str(proof), "--replay-log", str(study / "replay.log"))
markers = [json.loads(line[7:]) for line in (study / "replay.log").read_text().splitlines()
           if line.startswith("REPLAY ")]
assert markers == [read(archive / "replay.json")["replay"]] == [{"removed": [2], "won": False}]
assert all(vacant(path) for path in (installed, shadow, observer))
print(study)
PY
```
