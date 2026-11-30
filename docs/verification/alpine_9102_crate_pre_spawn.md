# Alpine 9102 pre-spawn body origins in lite and full scenes

The first sampled `p10` body-origin gap of at least 1.0 mm was at `LOADING → READY`, before either mode had used a shot or spawned a projectile. The two loaded captures matched the authored positions exactly after float32 conversion. By `READY`, the lite and full `p10` origins were 6.908 mm apart. The gap was the same at the inline `READY → AIMING` checkpoint before projectile creation. [Paired verification](alpine_9102_crate_pre_spawn/full/verification.json) · [Evidence ledger](alpine_9102_crate_pre_spawn/ledger.json)

Testing used the selected crate fixture and exact alternate aim for seed 41, level 9102. The passive observer added three checkpoints to the prior mode trace using existing stock callbacks and no added waits. The loaded sample came from the end of the `level_started` attachment while flow was still `LOADING`. All three checkpoints in both modes had zero shots used, no projectile and time scale 1.0. Distances below compare stored world-space body origins. [Frozen plan](alpine_9102_crate_pre_spawn/plan.json) · [Observer](alpine_9102_crate_pre_spawn/trace.gd)

| Sampled boundary | Physics / process frame, both modes | `p08` separation (mm) | `p10` separation (mm) | `p12` separation (mm) |
| --- | --- | ---: | ---: | ---: |
| Loaded, still `LOADING` | 0 / 0 | 0.000 | 0.000 | 0.000 |
| `LOADING → READY` | 31 / 30 | 4.200 | 6.908 | 9.060 |
| `READY → AIMING`, before spawn | 32 / 31 | 4.200 | 6.908 | 9.060 |

At both later checkpoints the signed lite-minus-full `p10` origin difference in world XYZ was `[5.866, 0.058, 3.648]` mm. Subtracting the same-mode `p08` origin gives a `p10−p08` vector of `[−0.070, 544.449, 2.300]` mm in lite and `[−2.354, 544.475, 0.845]` mm in full. Their signed difference was `[2.285, −0.026, 1.455]` mm. At `READY`, all three sampled bodies were asleep with zero linear and angular velocity in both modes. The captures place the observed change between load and `READY` at the resolution of the sampled boundaries. [Lite raw trace](alpine_9102_crate_pre_spawn/lite/trace.json) · [Full raw trace](alpine_9102_crate_pre_spawn/full/trace.json)

Both native stages and independent gates exited zero. Lite passed its gate and restored the overlay before full started. The traces reproduced the one-shot stock outcomes, first reported collider `p01`, and exact per-mode `p10` shot-checkpoint origins. Lite won with three stars and counted `p01`, `p02`, and `p10`. Full counted `p01` and `p02` and returned to `READY`. The logs matched the archived mode trace byte for byte, including the Godot shutdown diagnostics. Cleanup confirmed the lab fixture, campaign shadow and temporary user data were absent. [Lite verification](alpine_9102_crate_pre_spawn/lite/verification.json) · [Lite log](alpine_9102_crate_mode_trace/lite/trace.log) · [Full log](alpine_9102_crate_mode_trace/full/trace.log) · [Prior mode trace](alpine_9102_crate_mode_trace.md)

A no-shot control measured the original crate placement at load and first `READY`. [Original-placement control](alpine_9102_original_ready.md)

## Reproduction

The measurement ran at `262244efe88f003904372d868ab27af135277c71`, matching pinned source `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with Godot `4.6.stable.official.89cea1439` on `PATH` and no other Godot process running. The command keeps separate user data and overlay lifetimes and starts full only after validating the reproduced lite trace. Both use a fixed 60 FPS and a 1,200-second deadline per process. Absolute global frame bases remain in the native archive. [Archive checksums](alpine_9102_crate_pre_spawn/SHA256SUMS) · [Selected fixture](alpine_9102_crate_fixed/seed_41_level_9102_crate.json) · [Exact alternate aim](alpine_9102_crate_opener/one-aim.json)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_crate_pre_spawn"
fixture="$docs/alpine_9102_crate_fixed/seed_41_level_9102_crate.json"
proof="$docs/alpine_9102_crate_opener/one-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/crate-pre-spawn-9102-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' \
  9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 "$engine" \
  bc37ebca20c83935e0a351780c6e3b7bc44ffa307b0e50c47ea97258367fdbb4 "$fixture" \
  3c6721de4726f3bb85aa7d36a18511d0357666a34baef8169b835be2264439dd "$proof" |
  sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" 0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42
"$study/source/tools/sandbox.sh" "${box##*/}" import

env -u PYTHONOPTIMIZE python3 -B - "$archive" "$fixture" "$proof" "$study" "$box" "$engine" <<'PY'
from hashlib import sha256
import json
from math import dist
import os
from pathlib import Path
import re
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
                     "-s", str(archive / "trace.gd"), "--", "9102", mode, str(proof), str(trace)],
                    env=environment | isolated, stdout=stream, stderr=subprocess.STDOUT,
                    timeout=1200, check=True,
                )
        assert installed.read_bytes() == fixture_bytes and proof.read_bytes() == proof_bytes
    finally:
        installed.unlink(missing_ok=True)
    assert vacant(installed) and vacant(shadow)
    doc = read(trace)
    reference = read(archive / mode / "verification.json")
    assert doc["status"] == "complete" and doc["errors"] == [] and doc["mode"] == mode
    assert doc["fixture_sha256"] == sha256(fixture_bytes).hexdigest()
    assert doc["proof_sha256"] == sha256(proof_bytes).hexdigest()
    assert (doc["aim_m"], doc["shot_fired_callbacks"], doc["first_contact_callbacks"]) == (aim, 1, 1)
    terminal = doc["terminal"]
    assert terminal["load_ok"] and terminal["signal_mask_matches"]
    assert terminal["queued_aims_fired"] == terminal["shots_used"] == 1
    for key in ("replay", "removed_ids", "gone_ids", "item_removed_signal_ids", "stars"):
        assert terminal[key] == reference[key], (mode, key)
    assert (terminal["required"], terminal["base_shots"], terminal["three_star_cap"]) == (3, 11, 5)
    assert terminal["lite"] == (mode == "lite") and not terminal["hud_enabled"]
    shots = [e for e in doc["events"] if e["kind"] == "shot_fired"]
    contacts = [e for e in doc["events"] if e["kind"] == "first_contact"]
    shot, = shots
    contact, = contacts
    assert contact["projectile_id"] == shot["projectile_id"]
    assert (contact["collider"]["status"], contact["collider"]["item_id"]) == ("resolved", "p01")
    for clock in ("physics", "process"):
        frame = f"{clock}_frame"
        assert contact[frame] - shot[frame] == reference[f"shot_to_reported_contact_{clock}_frames"]
    lines = log.read_text().splitlines()
    assert lines[0].startswith("Godot Engine v4.6.stable.official.89cea1439 ")
    shutdown = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")
    errors = [line.lstrip() for line in lines
              if line.lstrip().startswith(("ERROR", "SCRIPT ERROR", "Parse Error", "FATAL"))]
    assert all(shutdown.fullmatch(line) for line in errors)
    assert [json.loads(line[7:]) for line in lines if line.startswith("REPLAY ")] == [reference["replay"]]
    assert [line for line in lines if line.startswith("MODE_TRACE ")] == [
        f"MODE_TRACE level 9102 mode={mode} status=complete"
    ]
    phases = ("loaded_while_loading", "loading_to_ready", "ready_to_aiming_pre_spawn")
    assert set(doc["pre_spawn"]) == set(phases)
    for phase, flow in zip(phases, ("LOADING", "READY", "AIMING")):
        checkpoint = doc["pre_spawn"][phase]
        assert checkpoint["flow_state"] == flow and checkpoint["shots_used"] == 0
        assert checkpoint["projectile_present"] is False and checkpoint["time_scale"] == 1.0
        reference_checkpoint = reference["pre_spawn"][phase]["checkpoint"]
        assert set(checkpoint["bodies"]) == {"p08", "p10", "p12"}
        assert checkpoint["bodies"] == reference_checkpoint["bodies"]
    return doc

fixture_bytes, proof_bytes = fixture.read_bytes(), proof.read_bytes()
aim, = read(proof)["shots"]
lite = native("lite")
full = native("full")
expected = read(archive / "full/verification.json")["pre_spawn_comparison"]
threshold_m = expected["threshold_mm"] / 1000
first = None
for row in expected["checkpoints"]:
    phase = row["phase"]
    a = lite["pre_spawn"][phase]["bodies"]
    b = full["pre_spawn"][phase]["bodies"]
    gap_m = dist(a["p10"]["origin_m"], b["p10"]["origin_m"])
    assert gap_m * 1000 == row["bodies"]["p10"]["separation_mm"]
    if first is None and gap_m >= threshold_m:
        first = phase
assert first == expected["first_sampled_p10_at_or_above_threshold"] == "loading_to_ready"
print(study)
PY
```
