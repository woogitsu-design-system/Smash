# Alpine 9102 fixed opener in the full scene

The exact aim that won the ordinary lite replay of seed 41, level 9102, also won in the full Alpine scene. One shot fired, removed three counting targets, and earned three stars. Both ordinary replays used the same −2 mm fixture, the same full-precision aim, a goal of three out of four counting targets, and 11 base shots with a five-shot cap for three stars. [Prior lite replay](alpine_9102_opener.md) · [Full replay record](alpine_9102_opener_full/result.json)

A follow-up recorded the first contact reported by the projectile and the counted-removal callbacks for that aim. [Contact trace](alpine_9102_opener_contact.md)

The fresh full-scene process used the stock replay driver with `SOLVE_REAL=1`, the HUD disabled, base cannon energy, and no profiling overrides. It exited zero and emitted one `REPLAY {"removed":[3],"won":true}` record without an unfired prefix. The stock driver requires a fully fired sequence and three stars for this verdict. Godot reported object and resource diagnostics at shutdown. Checks confirmed the fixture and proof bytes stayed unchanged during replay and that the lab overlay and campaign shadow were absent after cleanup. [Native log](alpine_9102_opener_full/replay.log) · [Evidence ledger](alpine_9102_opener_full/ledger.json)

The stock lite and full replays report aggregate counts and victory flags. The three IDs came from the separate instrumented profile. This result measures transfer of one fixed aim on one fixture under headless Linux with Jolt at a fixed 60 fps. The earlier benchmark rejected the opening at F5 because its share exceeded the 65% limit. [Frozen plan](alpine_9102_opener_full/plan.json) · [F5 benchmark](alpine_9102_offset_downstream.md)

## Reproduction

The full replay ran at `fcd1ba6e2c25cebbaf9c6a3c5d38f6133e0058ff`. That revision and the earlier lite checkout match the frozen source `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with the pinned Linux Godot binary on `PATH` and no other Godot process running. The commands verify the exact inputs, run one stock replay with a 1,200-second timeout in a fresh private sandbox, and check its outcome. [Checksums](alpine_9102_opener_full/SHA256SUMS) · [Raw fixture](alpine_9102_column_offset/seed_41_level_9102_minus.json) · [Exact aim](alpine_9102_opener/one-aim.json)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_opener_full"
fixture="$docs/alpine_9102_column_offset/seed_41_level_9102_minus.json"
proof="$docs/alpine_9102_opener/one-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/opener-full-9102-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' \
  9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 "$engine" \
  0914c4307392b7def6bd902e7deea66184588b9c430a206b164e8f6a8744f368 "$fixture" \
  98845c5a226267ed0415d39a0f5725506ea90fac41957d9326a8cbc18beb01f5 "$proof" |
  sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" 0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42
"$study/source/tools/sandbox.sh" "${box##*/}" import

env -u PYTHONOPTIMIZE python3 -B - "$archive" "$fixture" "$proof" "$study" "$box" "$engine" <<'PY'
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

archive, fixture, proof, study, box, engine = map(Path, sys.argv[1:])
installed = box / "tests/gameplay/levels/level_9102.json"
shadow = box / "data/levels/level_9102.json"
prefixes = ("SOLVE_", "LAB_", "SS_", "UI_", "SNACK_", "GODOT_")
environment = {
    key: value for key, value in os.environ.items()
    if key != "PROFILE_LEFT" and not key.startswith(prefixes)
}
environment["SOLVE_REAL"] = "1"

def vacant(path):
    return not path.exists() and not path.is_symlink()

fixture_bytes, proof_bytes = fixture.read_bytes(), proof.read_bytes()
assert vacant(installed) and vacant(shadow)
try:
    installed.write_bytes(fixture_bytes)
    with tempfile.TemporaryDirectory(prefix=".full-replay-userdata-", dir=study) as tmp:
        for key, name in (("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"),
                          ("XDG_CACHE_HOME", "cache")):
            path = Path(tmp) / name
            path.mkdir()
            environment[key] = str(path)
        with (study / "replay.log").open("x") as log:
            subprocess.run(
                [str(engine), "--headless", "--path", str(box), "--fixed-fps", "60",
                 "-s", "res://tools/gameplay/gen/replay_progress.gd", "--", "9102", str(proof)],
                env=environment, stdout=log, stderr=subprocess.STDOUT, timeout=1200, check=True,
            )
    assert installed.read_bytes() == fixture_bytes and proof.read_bytes() == proof_bytes
finally:
    installed.unlink(missing_ok=True)
assert vacant(installed) and vacant(shadow)
lines = (study / "replay.log").read_text().splitlines()
markers = [json.loads(line.removeprefix("REPLAY ")) for line in lines if line.startswith("REPLAY ")]
assert markers == [json.loads((archive / "result.json").read_bytes())] == [{"removed": [3], "won": True}]
assert any(line.startswith("Godot Engine v4.6.stable.official.89cea1439 ") for line in lines)
assert not any("SCRIPT ERROR:" in line or "Parse Error" in line for line in lines)
print(study)
PY
```
