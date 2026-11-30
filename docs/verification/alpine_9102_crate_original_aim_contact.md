# Alpine 9102 original aim, first reported full-scene contact after the crate move

With the same exact aim, the projectile first reported `p14` (`wood_crate_small`) on the selected fixture and `p02` (`ice_cube`) in the archived original-fixture trace. Both are full-scene observations for seed 41, level 9102. The selected fixture changes only the authored X and Z of `p14`. Its trace recorded one normal shot, zero counted removals and a return to `READY`, matching the archived stock replay. [New verification](alpine_9102_crate_original_aim_contact/verification.json) · [Archived original contact](alpine_9102_opener_contact.md) · [Stock selected-fixture replay](alpine_9102_crate_fixed/replay.json)

| Observation | Original fixture, archived | Selected fixture, new |
| --- | --- | --- |
| Shot callback, physics / process frame | 32 / 31 | 32 / 31 |
| First reported collider | `p02` ice cube | `p14` small wooden crate |
| Contact callback, physics / process frame | 44 / 43 | 41 / 40 |
| Frames after shot, physics / process | 12 / 12 | 9 / 9 |
| Reported world point (m) | `[0.543841, 1.083144, 0.100114]` | `[0.434443, 1.054064, 0.780000]` |
| Counted IDs in terminal tracker | `p01`, `p02`, `p10` | Empty |
| Full-scene outcome | Three-star win | No win, `READY` |

The reported points were 0.689245 m apart. The selected observer logged the shot, a `p14` dent, and first reported contact with `p14` in that delivery order. The dent and contact callbacks shared a frame and reported point. The terminal gone mask was empty. Stock reports contact index zero from the first sampled integration step with contacts and defers delivery. The comparison uses those reports for the two fixed-aim runs. [Selected raw trace](alpine_9102_crate_original_aim_contact/trace.json) · [Original raw trace](alpine_9102_opener_contact/trace.json)

The aim file retains the original fixture digest as its provenance. The native run verified the installed selected fixture before and after the trace. Both full scenes used the HUD off, ordinary goal three, base ammo 11, and a five-shot cap for three stars. The selected process and independent checker exited zero. Cleanup verified the lab overlay, campaign shadow and temporary user data were absent. [Evidence ledger](alpine_9102_crate_original_aim_contact/ledger.json) · [Native log](alpine_9102_crate_original_aim_contact/trace.log) · [No-shot READY comparison](alpine_9102_original_ready.md) · [F5 benchmark](alpine_9102_crate_downstream.md)

A follow-up measured the fourth combination and linked all four full-scene reports. [Contact matrix](alpine_9102_crate_contact_matrix.md)

## Reproduction

The measurement ran at `725b6bcb649526ba109ccb9491c9cdc7f938b229`, matching pinned source `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with Godot `4.6.stable.official.89cea1439` on `PATH` and no other Godot process running. The command stages the exact selected fixture in a private imported sandbox and runs the read-only observer once on Linux/Jolt at fixed 60 FPS. The readback compares semantic events and frame offsets, while the archive retains global frame counters and process-local IDs. [Frozen plan](alpine_9102_crate_original_aim_contact/plan.json) · [Archive checksums](alpine_9102_crate_original_aim_contact/SHA256SUMS) · [Selected fixture](alpine_9102_crate_fixed/seed_41_level_9102_crate.json) · [Exact aim](alpine_9102_opener/one-aim.json)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_crate_original_aim_contact"
fixture="$docs/alpine_9102_crate_fixed/seed_41_level_9102_crate.json"
proof="$docs/alpine_9102_opener/one-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/crate-original-contact-9102-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' \
  9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 "$engine" \
  bc37ebca20c83935e0a351780c6e3b7bc44ffa307b0e50c47ea97258367fdbb4 "$fixture" \
  98845c5a226267ed0415d39a0f5725506ea90fac41957d9326a8cbc18beb01f5 "$proof" |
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

def vacant(path):
    return not path.exists() and not path.is_symlink()

def read(path):
    return json.loads(path.read_bytes())

fixture_bytes, proof_bytes = fixture.read_bytes(), proof.read_bytes()
output = study / "trace.json"
assert vacant(installed) and vacant(shadow)
try:
    installed.write_bytes(fixture_bytes)
    with tempfile.TemporaryDirectory(prefix=".contact-userdata-", dir=study) as tmp:
        for key, name in (("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"),
                          ("XDG_CACHE_HOME", "cache")):
            path = Path(tmp) / name
            path.mkdir()
            environment[key] = str(path)
        with (study / "trace.log").open("x") as log:
            subprocess.run(
                [str(engine), "--headless", "--path", str(box), "--fixed-fps", "60",
                 "-s", str(archive / "trace.gd"), "--", "9102", str(proof), str(output)],
                env=environment, stdout=log, stderr=subprocess.STDOUT, timeout=1200, check=True,
            )
    assert installed.read_bytes() == fixture_bytes and proof.read_bytes() == proof_bytes
finally:
    installed.unlink(missing_ok=True)
assert vacant(installed) and vacant(shadow)

trace, reference = read(output), read(archive / "trace.json")
assert trace["status"] == "complete" and trace["errors"] == [] and all(trace["listeners"].values())
assert trace["fixture_sha256"] == sha256(fixture_bytes).hexdigest()
assert trace["proof_sha256"] == sha256(proof_bytes).hexdigest()
assert trace["fixture_sha256"] == reference["fixture_sha256"]
assert read(proof)["fixture_sha256"] == "0914c4307392b7def6bd902e7deea66184588b9c430a206b164e8f6a8744f368"
assert read(proof)["fixture_sha256"] != trace["fixture_sha256"]
assert trace["aim_m"] == read(proof)["shots"][0]
assert trace["first_contact_callbacks"] == trace["resolved_first_contacts"] == 1
assert trace["shot_fired_callbacks"] == 1
terminal = trace["terminal"]
assert (terminal["flow_state"], terminal["shots_used"], terminal["removed"], terminal["stars"]) == (
    "READY", 1, 0, 0
)
for key in ("removed_ids", "gone_ids", "item_removed_signal_ids"):
    assert terminal[key] == reference["terminal"][key], key
assert terminal["signal_mask_matches"]
events = trace["events"]
assert [event["seq"] for event in events] == list(range(1, len(events) + 1))
shot, dent, contact = events[:3]
assert (shot["kind"], dent["kind"], contact["kind"]) == ("shot_fired", "product_dented", "first_contact")
assert contact["projectile_id"] == shot["projectile_id"]
assert contact["collider"]["status"] == "resolved"
assert (contact["collider"]["item_id"], contact["collider"]["product_id"]) == ("p14", "wood_crate_small")
for frame in ("physics_frame", "process_frame"):
    assert contact[frame] - shot[frame] == 9
assert not terminal["lite"] and not terminal["hud_enabled"]
assert (terminal["required"], terminal["base_shots"], terminal["three_star_cap"]) == (3, 11, 5)
assert all(dent[key] == contact[key] for key in ("physics_frame", "process_frame", "position_m"))
def subjects(tape):
    return [
        (event["kind"], event.get("collider", event.get("body", event)).get("item_id"),
         event.get("destroyed"))
        for event in tape
    ]

assert subjects(events) == subjects(reference["events"])
log = (study / "trace.log").read_text().splitlines()
assert log[0].startswith("Godot Engine v4.6.stable.official.89cea1439 ")
shutdown = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")
errors = [line.lstrip() for line in log
          if line.lstrip().startswith(("ERROR", "SCRIPT ERROR", "Parse Error", "FATAL"))]
assert all(shutdown.fullmatch(line) for line in errors)
assert [line for line in log if line.startswith("CONTACT_TRACE ")] == [
    "CONTACT_TRACE level 9102 status=complete"
]
print(study)
PY
```
