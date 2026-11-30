# Alpine 9102 alternate opener traced in lite and full scenes

The paired traces reproduced the stock scene-mode difference on the selected crate fixture. Lite counted `p01`, `p02`, and `p10` and won with three stars. Full counted `p01` and `p02` and returned to `READY` after the one shot. At that full readout, `p10` was alive and on-platform under the stock tracker’s criterion. Both traces used the same exact fixture and aim, with the HUD off, ordinary goal three, 11 base shots, and a five-shot cap for three stars. [Evidence ledger](alpine_9102_crate_mode_trace/ledger.json) · [Stock lite replay](alpine_9102_crate_opener_lite.md) · [Stock full replay](alpine_9102_crate_opener/replay.json)

| Observation | Lite | Full |
| --- | --- | --- |
| Shot delivery, physics / process frame | 32 / 31 | 32 / 31 |
| First reported collider, physics / process frame | `p01` ice cube, 44 / 43 | `p01` ice cube, 44 / 43 |
| Counted removals in delivery order, physics frame | `p01` at 99, `p02` at 139, `p10` at 199 | `p01` at 99, `p02` at 136 |
| `p10` at terminal readout | Alive, off-platform, counted | Alive, on-platform, uncounted |
| Stock aggregate and terminal state | `[3]`, three-star win, `VICTORY` | `[2]`, no win, `READY` |

The recorded projectile launch position and velocity matched exactly. The reported first-contact points were 0.144 mm apart in 3D. At the shot callback, the stored `p10` body origins were already 6.908 mm apart. At each mode’s own terminal readout, the lite `p10` body origin was 1.144 m beyond the platform radius and the full origin was 0.366 m inside it. The listed removals carried `destroyed=false` and their ID sets agreed with each terminal tracker’s counted subset. The deferred first-contact callback reports contact index zero from the first sampled integration step with contacts. This pair records callback delivery and positions at the shot, first reported contact and terminal checkpoints. [Lite raw trace](alpine_9102_crate_mode_trace/lite/trace.json) · [Full raw trace](alpine_9102_crate_mode_trace/full/trace.json) · [Independent pair verification](alpine_9102_crate_mode_trace/full/verification.json)

A follow-up recorded three checkpoints before projectile creation. [Pre-spawn trace](alpine_9102_crate_pre_spawn.md)

## Attempt history

The first observer produced a lite aggregate of `[3]` with a win and exited zero. The independent gate rejected its contradictory `load_ok:false` metadata and blocked the full stage. The valid-readout branch had merged into a dictionary with an existing false value without enabling overwrite. The frozen V2 correction assigned `load_ok=true` explicitly after building a valid readout. The corrected attempt ran fresh lite, then full after independent lite parity and cleanup. Both V2 processes exited zero, reproduced the archived stock aggregates, and passed the independent gates. The fixture and proof digests checked out before and after the processes. Cleanup receipts confirm the lab overlay and campaign shadow were absent and user data were removed. Both logs retain Godot shutdown diagnostics. [V1 rejection](alpine_9102_crate_mode_trace/v1-rejected.json) · [V2 amendment](alpine_9102_crate_mode_trace/amendment.json) · [Lite verification](alpine_9102_crate_mode_trace/lite/verification.json) · [Lite log](alpine_9102_crate_mode_trace/lite/trace.log) · [Full log](alpine_9102_crate_mode_trace/full/trace.log)

## Reproduction

The measurement ran at `41c78f7a2b7136656e7bf17d273a2d7421ed1acb`, matching pinned source `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with the pinned Linux Godot binary on `PATH` and no other Godot process running. The archived V2 observer uses the existing LevelSim setup, immediate exact aim queue and stock simulation loop, without a pre-shot delay. The commands check the new semantic outcomes against the archived pair and start full only after the lite checks and overlay cleanup. They leave native logs and traces in the printed temporary directory. [Frozen plan](alpine_9102_crate_mode_trace/plan.json) · [V2 observer](alpine_9102_crate_mode_trace/trace.gd) · [Archive checksums](alpine_9102_crate_mode_trace/SHA256SUMS)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_crate_mode_trace"
fixture="$docs/alpine_9102_crate_fixed/seed_41_level_9102_crate.json"
proof="$docs/alpine_9102_crate_opener/one-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/crate-mode-trace-9102-XXXXXXXX)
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
    return doc

fixture_bytes, proof_bytes = fixture.read_bytes(), proof.read_bytes()
aim, = read(proof)["shots"]
lite = native("lite")
full = native("full")
for key in ("position_m", "linear_velocity_mps"):
    assert lite["checkpoints"]["shot"]["projectile"][key] == full["checkpoints"]["shot"]["projectile"][key]
for doc, off_platform in ((lite, True), (full, False)):
    p10 = doc["checkpoints"]["terminal"]["bodies"]["p10"]
    assert p10["alive"] and p10["off_platform"] is off_platform and p10["counted_removed"] is off_platform
print(study)
PY
```
