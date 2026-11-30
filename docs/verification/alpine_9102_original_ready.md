# Alpine 9102 no-shot READY control on the original crate fixture

The `p10` body-origin gap between lite and full was 6.90753766 mm at the first `READY` callback with either tested crate placement. In each mode, the original and selected fixtures produced identical stored origins, basis columns, linear and angular velocities, and sleeping states for `p08`, `p10`, and `p12` at that callback. All three bodies were asleep with zero recorded motion. [Paired verification](alpine_9102_original_ready/full/verification.json) · [Evidence ledger](alpine_9102_original_ready/ledger.json) · [Archived selected comparison](alpine_9102_crate_pre_spawn.md)

The two fixtures share the −2 mm column layout for seed 41, level 9102. The only decoded fixture change is the authored XZ of `p14`, from `[−0.180, +0.550]` m to `[+0.520, +0.600]` m. This follow-up ran the original placement once per mode with an empty aim queue. The passive observer captured the loaded state while still `LOADING`, then the first inline `LOADING → READY` callback. The loaded origins of all three tracked bodies matched the authored coordinates exactly after float32 conversion. The callback was at physics/process frame 31/30 in both modes and in the archived selected runs. [Original fixture](alpine_9102_column_offset/seed_41_level_9102_minus.json) · [Selected fixture](alpine_9102_crate_fixed/seed_41_level_9102_crate.json) · [Frozen plan](alpine_9102_original_ready/plan.json)

| Body | READY lite-minus-full XYZ, both layouts (mm) | Euclidean separation (mm) |
| --- | --- | ---: |
| `p08` | `[3.581, 0.085, 2.193]` | 4.200 |
| `p10` | `[5.866, 0.058, 3.648]` | 6.908 |
| `p12` | `[7.623, 0.063, 4.895]` | 9.060 |

The signed lite-minus-full difference of the `p10−p08` vector was `[2.285, −0.026, 1.455]` mm in world axes and `[−0.063, −0.027, 0.076]` mm after expressing each mode’s vector in its own `p08` basis. The verification also retains the `p12−p10` vectors. Both layouts exceeded the 1.0 mm reporting threshold for `p10` at the sampled READY boundary. [Lite raw trace](alpine_9102_original_ready/lite/trace.json) · [Full raw trace](alpine_9102_original_ready/full/trace.json)

Both native stages and independent gates exited zero. Full started after the lite gate and overlay restoration. At the stock empty-queue stop, both modes were in `READY` with zero shots and zero counted removals. All three sampled bodies were still valid. The full log retains Godot shutdown diagnostics. Cleanup receipts confirm that the lab overlay, campaign shadow and temporary user data were absent. [Lite verification](alpine_9102_original_ready/lite/verification.json) · [Lite log](alpine_9102_original_ready/lite/trace.log) · [Full log](alpine_9102_original_ready/full/trace.log)

## Reproduction

The measurement ran at `38e6a920e6c45e4c99c520fb6fb608d9aee5be64`, matching the pinned source `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with Godot `4.6.stable.official.89cea1439` on `PATH` and no other Godot process running. The command keeps separate overlay and user-data lifetimes and starts full only after validating the reproduced lite stage. Both stages use fixed 60 FPS and a 1,200-second deadline. [Observer](alpine_9102_original_ready/trace.gd) · [Archive checksums](alpine_9102_original_ready/SHA256SUMS)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_original_ready"
fixture="$docs/alpine_9102_column_offset/seed_41_level_9102_minus.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/original-ready-9102-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' \
  9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 "$engine" \
  0914c4307392b7def6bd902e7deea66184588b9c430a206b164e8f6a8744f368 "$fixture" |
  sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" 0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42
"$study/source/tools/sandbox.sh" "${box##*/}" import

env -u PYTHONOPTIMIZE python3 -B - "$archive" "$fixture" "$study" "$box" "$engine" <<'PY'
from hashlib import sha256
import json
from math import dist
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

archive, fixture, study, box, engine = map(Path, sys.argv[1:])
installed = box / "tests/gameplay/levels/level_9102.json"
shadow = box / "data/levels/level_9102.json"
prefixes = ("SOLVE_", "LAB_", "SS_", "UI_", "SNACK_", "GODOT_")
environment = {
    key: value for key, value in os.environ.items()
    if key != "PROFILE_LEFT" and not key.startswith(prefixes)
}

def read(path):
    return json.loads(path.read_bytes())

def vacant(path):
    return not path.exists() and not path.is_symlink()

def native(mode):
    folder = study / mode
    folder.mkdir()
    trace, log = folder / "trace.json", folder / "trace.log"
    assert vacant(installed) and vacant(shadow)
    try:
        installed.write_bytes(fixture_bytes)
        with tempfile.TemporaryDirectory(prefix=".userdata-", dir=folder) as tmp:
            isolated = {}
            for key, name in (("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"),
                              ("XDG_CACHE_HOME", "cache")):
                path = Path(tmp) / name
                path.mkdir()
                isolated[key] = str(path)
            with log.open("x") as stream:
                subprocess.run(
                    [str(engine), "--headless", "--path", str(box), "--fixed-fps", "60",
                     "-s", str(archive / "trace.gd"), "--", "9102", mode, str(trace)],
                    env=environment | isolated, stdout=stream, stderr=subprocess.STDOUT,
                    timeout=1200, check=True,
                )
        assert installed.read_bytes() == fixture_bytes
    finally:
        installed.unlink(missing_ok=True)
    assert vacant(installed) and vacant(shadow)
    doc = read(trace)
    reference = read(archive / mode / "verification.json")
    assert doc["status"] == "complete" and doc["errors"] == [] and doc["mode"] == mode
    assert doc["fixture_sha256"] == sha256(fixture_bytes).hexdigest()
    terminal = doc["terminal"]
    assert terminal["load_ok"] and terminal["tracked_bodies_valid"]
    assert terminal["flow_state"] == "READY" and terminal["projectile_present"] is False
    assert terminal["shots_used"] == terminal["queued_aims_count"] == terminal["queued_aims_fired"] == 0
    assert terminal["removed"] == doc["shot_fired_callbacks"] == 0
    assert terminal["removed_ids"] == terminal["gone_ids"] == []
    assert terminal["lite"] == (mode == "lite") and not terminal["hud_enabled"]
    assert (terminal["required"], terminal["base_shots"], terminal["three_star_cap"]) == (3, 11, 5)
    assert len(doc["events"]) == 1
    ready, = doc["events"]
    assert (ready["kind"], ready["previous"], ready["current"]) == ("flow_changed", "LOADING", "READY")
    phases = ("loaded_while_loading", "loading_to_ready")
    assert set(doc["pre_spawn"]) == set(phases)
    prior = read(archive.parent / "alpine_9102_crate_pre_spawn" / mode / "trace.json")
    for phase in phases:
        checkpoint = doc["pre_spawn"][phase]
        assert checkpoint["removed"] == checkpoint["shots_used"] == 0
        assert checkpoint["projectile_present"] is False and checkpoint["time_scale"] == 1.0
        assert checkpoint["bodies"] == prior["pre_spawn"][phase]["bodies"]
        assert checkpoint["bodies"] == reference["checkpoints"][phase]["bodies"]
    loaded = doc["pre_spawn"][phases[0]]
    for frame in ("physics_frame", "process_frame"):
        assert ready[frame] - loaded[frame] == reference["load_to_ready_callback_frame_delta"][frame]
    lines = log.read_text().splitlines()
    assert lines[0].startswith("Godot Engine v4.6.stable.official.89cea1439 ")
    shutdown = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")
    errors = [line.lstrip() for line in lines
              if line.lstrip().startswith(("ERROR", "SCRIPT ERROR", "Parse Error", "FATAL"))]
    assert all(shutdown.fullmatch(line) for line in errors)
    assert not any(line.startswith("REPLAY ") for line in lines)
    assert [line for line in lines if line.startswith("NO_SHOT_TRACE ")] == [
        f"NO_SHOT_TRACE level 9102 mode={mode} status=complete"
    ]
    return doc["pre_spawn"]["loading_to_ready"]["bodies"]

fixture_bytes = fixture.read_bytes()
lite = native("lite")
full = native("full")
pair = read(archive / "full/verification.json")["ready_comparison"]
assert pair["original"] == pair["archived_selected"]
for item in ("p08", "p10", "p12"):
    separation = dist(lite[item]["origin_m"], full[item]["origin_m"]) * 1000
    assert separation == pair["original"]["origins"][item]["separation_mm"]
print(study)
PY
```
