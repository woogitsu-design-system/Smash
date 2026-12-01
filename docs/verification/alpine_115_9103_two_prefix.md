# Alpine 115/9103 two-aim prefix in lite and full scenes

Full counted four targets after the first shot and lite counted three, matching the isolated first-prefix traces. That lead persisted across the sampled `READY` handoff. After the second projectile spawned, lite added `p07`, `p21` and `p22`, and full added `p22`. The two-aim terminal counts were six in lite and five in full, both below the ordinary goal of seven. [New pair verification](alpine_115_9103_two_prefix/full/verification.json) · [Evidence ledger](alpine_115_9103_two_prefix/ledger.json) · [Isolated first prefix](alpine_115_9103_first_prefix.md)

The two aims are the first two exact points shared by the tracked lite proof and the native measured proof on the same calibrated fixture. Each mode ran them in sequence in one fresh scene, with HUD off, ordinary goal seven, 12 base shots and a six-shot cap for three stars. The historical harness gave lite cumulative counts `[3, 6, 7]` with a win and full `[4, 5, 6]` with no win on that exact three-aim list. The new terminal values match the historical depth-two readbacks. This experiment ran only the two-aim prefix. [Historical replay comparison](alpine_relocation_cap24.md) · [Tracked source proof](../../tests/gameplay/alpine_relocation_cap24/seed_115_level_9103_ordinary_lite.json) · [Exact two-aim proof](alpine_115_9103_two_prefix/two-aim.json)

## Boundary readout

| Observation, physics / process frame where shown | Lite | Full |
| --- | --- | --- |
| First resolving-to-READY callback | 394 / 393 | 162 / 161 |
| Pre-spawn second AIMING callback | 395 / 394 | 163 / 162 |
| Counted IDs at both boundaries | `p04`, `p06`, `p23` | `p04`, `p06`, `p21`, `p23` |
| New counted callbacks after second shot, physics frame | `p07` at 405, `p21` at 465, `p22` at 479 | `p22` at 313 |
| Terminal readout | `[6]`, no win, `READY` | `[5]`, no win, `READY` |

Counted and gone masks matched each mode’s isolated first-prefix readout at the first return to `READY` and at the pre-spawn callback. The removal-callback ID lists also matched and recorded no addition during that handoff. Both sampled boundaries had one shot used and no projectile. The second shot callback was one physics and process frame after the first return to `READY` in each mode. [Lite raw trace](alpine_115_9103_two_prefix/lite/trace.json) · [Full raw trace](alpine_115_9103_two_prefix/full/trace.json)

The sampler recorded survivor poses immediately before second spawn. The four goals still uncounted in both modes were asleep and on-platform under the stock predicate. Lite/full origin separations were 0 mm for `p02`, 24.433 mm for `p07`, 4.084 mm for `p20` and 2.301 mm for `p22`. Only `p02` had equal stored basis columns. Both traces recorded zero linear and angular velocities for these four bodies. Lite still had `p21` awake and on-platform, moving at 0.183 m/s before the second spawn. Full had already counted `p21` with `destroyed=true` after the first shot. The earlier READY sample contains masks and clocks, so this pose comparison is between modes at the pre-spawn sample. [Paired survivor verification](alpine_115_9103_two_prefix/full/verification.json)

## Launch and first reported contact

Each shot’s stored launch position and velocity matched across modes. Shot one again reported `p06` at the same world point ten physics and process frames after launch. Shot two reported the red jam jar `p07` in both modes nine frames after launch. The lite reported point at 404/403 and full reported point at 172/171 were 24.533 mm apart. The lite trace counted `p07` with `destroyed=true` one physics frame after its reported contact. Full did not count `p07`. Lite’s `p21` callback had `destroyed=false`, and the `p22` callbacks carried `destroyed=true` in both modes. The terminal full counted set was a strict subset of lite. At terminal, `p07` was the only lite-exclusive counted or gone ID. [Lite verification](alpine_115_9103_two_prefix/lite/verification.json) · [Full verification](alpine_115_9103_two_prefix/full/verification.json)

Stock defers the first-contact report for contact index zero of the first integration sample containing contacts. The compared points and callback order describe that reported boundary. The pose and event samples give no complete contact chronology or cause for the different removals. Both native processes and independent gates exited zero, with the full stage starting after lite parity and overlay restoration. The logs retain Godot shutdown diagnostics. [Lite log](alpine_115_9103_two_prefix/lite/trace.log) · [Full log](alpine_115_9103_two_prefix/full/trace.log)

## Reproduction

The measurement ran at `fb4063b16d571966dc9ba88a9320e677f2e24bd8` with gameplay and replay paths matched to the historical `26984ab9a4a0255c7db2e80ab6e21c56e8824b47` source. Run from the report checkout with Godot `4.6.stable.official.89cea1439` on `PATH` and no other Godot process running. The command keeps separate overlay and user-data lifetimes and starts full only after validating the reproduced lite stage. Both stages run headless on Linux with Jolt at a fixed 60 FPS and a 1,200-second deadline. [Frozen plan](alpine_115_9103_two_prefix/plan.json) · [Archive checksums](alpine_115_9103_two_prefix/SHA256SUMS) · [Exact fixture](alpine_115_9103_first_prefix/level_9103.json)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_115_9103_two_prefix"
fixture="$docs/alpine_115_9103_first_prefix/level_9103.json"
proof="$archive/two-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/two-prefix-9103-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' \
  9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 "$engine" \
  86600482f3e9013c84130ec6278c7fdc5caf36bf9d934acb9490887c9e0597e5 "$fixture" \
  1cec7a7b6b417290c73d58263fa865e8e7bd5920d789fdf69df69ebe432fd4fb "$proof" |
  sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" fb4063b16d571966dc9ba88a9320e677f2e24bd8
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
installed = box / "tests/gameplay/levels/level_9103.json"
shadow = box / "data/levels/level_9103.json"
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
                     "-s", str(archive / "trace.gd"), "--", "9103", mode, str(proof), str(trace)],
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
    assert (doc["aims_m"], doc["shot_fired_callbacks"], doc["first_contact_callbacks"]) == (aims, 2, 2)
    terminal = doc["terminal"]
    assert terminal["load_ok"] and terminal["flow_state"] == "READY"
    assert terminal["queued_aims_fired"] == terminal["shots_used"] == 2
    assert terminal["lite"] == (mode == "lite") and not terminal["hud_enabled"]
    assert (terminal["required"], terminal["base_shots"], terminal["three_star_cap"]) == (7, 12, 6)
    assert terminal["depth_two_result"] == reference["depth_two_result"]
    for key in ("removed_ids", "gone_ids", "item_removed_signal_ids", "stars"):
        assert terminal[key] == reference["terminal"][key], (mode, key)

    isolated = read(archive.parent / "alpine_115_9103_first_prefix" / mode / "trace.json")
    ready = doc["checkpoints"]["after_first_ready"]
    pre = doc["checkpoints"]["before_second_spawn"]
    for key in ("removed_ids", "gone_ids", "item_removed_signal_ids"):
        assert ready[key] == pre[key] == isolated["terminal"][key], (mode, key)
    assert ready["flow_state"] == "READY" and pre["flow_state"] == "AIMING"
    assert ready["shots_used"] == pre["shots_used"] == 1
    assert ready["projectile_present"] is pre["projectile_present"] is False
    assert pre["surviving_counted_bodies"] == reference["checkpoints"]["before_second_spawn"]["surviving_counted_bodies"]
    callbacks = [event for event in doc["events"]
                 if event["kind"] == "item_removed" and event["seq"] > pre["event_seq"]]
    assert {event["item_id"]: event["destroyed"] for event in callbacks} == reference["newly_counted_flags_after_boundary"]
    shots = [event for event in doc["events"] if event["kind"] == "shot_fired"]
    contacts = [event for event in doc["events"] if event["kind"] == "first_contact"]
    assert len(shots) == len(contacts) == 2
    assert all(event["seq"] > shots[1]["seq"] for event in callbacks)
    for frame in ("physics_frame", "process_frame"):
        assert pre[frame] - ready[frame] == 1
    for ordinal, (shot, contact, collider, frames) in enumerate(
            zip(shots, contacts, ("p06", "p07"), (10, 9)), 1):
        assert shot["ordinal"] == contact["ordinal"] == ordinal
        assert contact["projectile_id"] == shot["projectile_id"]
        assert (contact["collider"]["status"], contact["collider"]["item_id"]) == ("resolved", collider)
        for frame in ("physics_frame", "process_frame"):
            assert contact[frame] - shot[frame] == frames

    lines = log.read_text().splitlines()
    assert lines[0].startswith("Godot Engine v4.6.stable.official.89cea1439 ")
    shutdown = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")
    marker = f"TWO_AIM_TRACE level 9103 mode={mode} status=complete"
    assert [line for line in lines if line.startswith("TWO_AIM_TRACE ")] == [marker]
    finished = lines.index(marker)
    for index, line in enumerate(lines):
        if line.lstrip().startswith(("ERROR", "SCRIPT ERROR", "Parse Error", "FATAL")):
            assert index > finished and shutdown.fullmatch(line.lstrip())
    return shots, contacts

fixture_bytes, proof_bytes = fixture.read_bytes(), proof.read_bytes()
aims = read(proof)["shots"]
expected = read(archive / "full/verification.json")["paired_observations"]
lite_shots, lite_contacts = native("lite")
full_shots, full_contacts = native("full")
for lite, full in zip(lite_shots, full_shots, strict=True):
    for key in ("position_m", "linear_velocity_mps"):
        assert lite["launch"][key] == full["launch"][key]
for lite, full, row in zip(lite_contacts, full_contacts, expected["shots"], strict=True):
    assert dist(lite["position_m"], full["position_m"]) == row["first_reported_world_point_separation_m"]
print(study)
PY
```
