# Alpine 9102 first reported contacts across two fixed aims

The new full-scene trace applied the selected-placement alternate aim to the original crate fixture. The projectile first reported the small wooden crate `p14` nine frames after the shot callback. The trace counted zero removals and ended in `READY`. This completes the contact observations for two exact aims on two fixtures of seed 41, level 9102. The selected fixture moves only the authored X and Z of `p14` on the same −2 mm column layout. [New verification](alpine_9102_crate_contact_matrix/verification.json) · [Evidence ledger](alpine_9102_crate_contact_matrix/ledger.json) · [Fixed replay matrix](alpine_9102_crate_reciprocal.md)

| Exact aim | Original fixture | Selected fixture |
| --- | --- | --- |
| Original-placement aim | `p02` ice cube, +12 frames, 3 counted, three-star win | `p14` crate, +9 frames, 0 counted, no win |
| Selected-placement alternate aim | `p14` crate, +9 frames, 0 counted, no win | `p01` ice cube, +12 frames, 2 counted, no win |

The shot callback was at physics/process frame 32/31 in all four traces. The physics and process offsets in the table agree in these runs, with contact at 41/40 in both cross-fixture cells and 44/43 in both cells that used the aim on its source fixture. The two cross-fixture cells had empty counted and gone masks. The original aim on its source fixture counted `p01`, `p02` and `p10`; the alternate aim on its source fixture counted `p01` and `p02`. [Original aim on original fixture](alpine_9102_opener_contact/verification.json) · [Original aim on selected fixture](alpine_9102_crate_original_aim_contact/verification.json) · [Alternate aim on selected fixture](alpine_9102_crate_mode_trace/full/verification.json)

For the alternate aim, the first reported world point was `[−0.303200, 0.976032, 0.730000]` m on the original fixture and `[−0.372628, 0.984818, 0.100275]` m on the selected fixture, 0.633602 m apart. In the new trace, the `p14` dent callback arrived before the first-contact callback at the same reported point and frame. The comparison uses shot, first-contact and counted-removal fields recorded by both observers. The selected fixture’s alternate-aim trace also records flow transitions. The contact observer records dent and destruction callbacks. Stock defers the first-contact callback for contact index zero of the first integration sample containing contacts. The table gives those sampled reports and the terminal counts. [New raw trace](alpine_9102_crate_contact_matrix/trace.json) · [Selected alternate trace](alpine_9102_crate_mode_trace/full/trace.json)

This follow-up ran the alternate aim on the original placement. It completed with one actual normal shot, ordinary goal three, base ammo 11, HUD off and a five-shot cap for three stars. The native process and independent checker both exited zero. The trace matched the stock zero-count result, and cleanup verified the lab overlay, campaign shadow and temporary user data were absent. The untouched alternate proof retains its selected-fixture and profile provenance. The native run pinned and verified the original fixture separately. Its native log was byte-identical to the other cross-fixture contact log. [Original fixture](alpine_9102_column_offset/seed_41_level_9102_minus.json) · [Exact alternate proof](alpine_9102_crate_opener/one-aim.json) · [Byte-identical native log](alpine_9102_crate_original_aim_contact/trace.log) · [Frozen plan](alpine_9102_crate_contact_matrix/plan.json)

## Reproduction

The measurement ran at `2c5562463db559aee28767955b07b3cd2b2b702f`, matching the pinned source `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with Godot `4.6.stable.official.89cea1439` on `PATH` and no other Godot process running. The command stages the original fixture in a private imported sandbox and runs the one new full contact observation on Linux/Jolt at fixed 60 FPS. The readback compares semantic events and frame offsets. The archive retains absolute counters and process-local IDs. [Observer](alpine_9102_crate_contact_matrix/trace.gd) · [Archive checksums](alpine_9102_crate_contact_matrix/SHA256SUMS)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_crate_contact_matrix"
fixture="$docs/alpine_9102_column_offset/seed_41_level_9102_minus.json"
proof="$docs/alpine_9102_crate_opener/one-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/crate-contact-matrix-9102-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' \
  9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 "$engine" \
  0914c4307392b7def6bd902e7deea66184588b9c430a206b164e8f6a8744f368 "$fixture" \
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
assert read(proof)["fixture_sha256"] == "bc37ebca20c83935e0a351780c6e3b7bc44ffa307b0e50c47ea97258367fdbb4"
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
