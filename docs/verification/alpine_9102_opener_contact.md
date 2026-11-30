# Alpine 9102 first reported contact

In one instrumented full-scene replay of the exact −2 mm fixture for seed 41, level 9102, the projectile first reported contact with `p02` (`ice_cube`). The reported world point was approximately `[0.543841, 1.083144, 0.100114]` m. The instrumented run matched the archived stock full replay on the aggregate outcome of one fired shot, three counted removals, and a three-star victory. Both used the same exact aim and fixture bytes, ordinary goal three, 11 base shots, and a five-shot three-star cap. The body IDs below come from the instrumented run. [Verified trace](alpine_9102_opener_contact/verification.json) · [Stock full replay](alpine_9102_opener_full.md) · [Exact aim](alpine_9102_opener/one-aim.json)

A follow-up moved the existing floor crate `p14`, measured the same stability endpoints, and replayed the fixed aim on the selected fixture. [Crate relocation diagnostic](alpine_9102_crate_fixed.md)

## Callback delivery

| Delivery | Physics / process frame | Event |
| --- | --- | --- |
| 1 | 32 / 31 | Normal projectile fired with both observer groups attached |
| 2 | 44 / 43 | `p02` dent callback at the same reported point |
| 3 | 44 / 43 | First-contact callback reported `p02` |
| 4 | 79 / 78 | `p18` cola-glass destruction callback |
| 5 | 91 / 90 | Counted removal callback for `p02` |
| 6 | 115 / 114 | `p07` destruction callback |
| 7 | 123 / 122 | `p09` dent callback |
| 8 | 140 / 139 | Counted removal callback for `p01` |
| 9 | 178 / 177 | Counted removal callback for `p10` |

The terminal tracker counted `p01`, `p02` and `p10`, agreeing with the three removal callbacks. Each of those callbacks carried `destroyed=false`. The separate terminal gone mask held 10 bodies, including all three counted targets. The native process exited zero and emitted one complete trace marker. Godot reported object and resource diagnostics at shutdown. The fixture and aim digests matched before and after the trace, and cleanup verified the lab overlay and campaign shadow were absent. [Raw trace](alpine_9102_opener_contact/trace.json) · [Native log](alpine_9102_opener_contact/trace.log) · [Evidence ledger](alpine_9102_opener_contact/ledger.json)

The standalone observer adds read-only listeners at level startup in a stock `LevelSim` full world. It queues the aim immediately and uses the stock simulation loop. The projectile defers its `first_contact` signal for contact index zero of the first integration sample containing contacts. Sequence numbers and frame counters capture callback delivery, including deferred and nested callbacks in a single frame. The measurement covers one headless Linux/Jolt trace with the HUD off at fixed 60 fps. [Observer](alpine_9102_opener_contact/trace.gd) · [Frozen plan](alpine_9102_opener_contact/plan.json)

## Reproduction

The measurement ran at `6d25d7306ee76b1f686ba14492b78427942e7f78`. That revision and the archived stock full replay revision `fcd1ba6e2c25cebbaf9c6a3c5d38f6133e0058ff` match the source pin `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with the pinned Linux Godot binary on `PATH` and no other Godot process running. The check compares the reported collider, ordered callback subjects, and terminal masks. The archived trace retains the measured global frame counters, coordinates, and process-local IDs. [Archive checksums](alpine_9102_opener_contact/SHA256SUMS) · [Raw fixture](alpine_9102_column_offset/seed_41_level_9102_minus.json)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_opener_contact"
fixture="$docs/alpine_9102_column_offset/seed_41_level_9102_minus.json"
proof="$docs/alpine_9102_opener/one-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/opener-contact-9102-XXXXXXXX)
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
assert trace["aim_m"] == read(proof)["shots"][0]
assert trace["first_contact_callbacks"] == trace["resolved_first_contacts"] == 1
assert trace["shot_fired_callbacks"] == 1
terminal = trace["terminal"]
assert (terminal["flow_state"], terminal["shots_used"], terminal["removed"], terminal["stars"]) == (
    "VICTORY", 1, 3, 3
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
assert (contact["collider"]["item_id"], contact["collider"]["product_id"]) == ("p02", "ice_cube")
assert all(dent[key] == contact[key] for key in ("physics_frame", "process_frame", "position_m"))
def subjects(tape):
    return [
        (event["kind"], event.get("collider", event.get("body", event)).get("item_id"),
         event.get("destroyed"))
        for event in tape
    ]

assert subjects(events) == subjects(reference["events"])
log = (study / "trace.log").read_text().splitlines()
assert not any("SCRIPT ERROR:" in line or "Parse Error" in line for line in log)
assert [line for line in log if line.startswith("CONTACT_TRACE ")] == [
    "CONTACT_TRACE level 9102 status=complete"
]
print(study)
PY
```
