# Alpine 115/9103 first prefix in lite and full scenes

Full counted one additional target on the first aim for the accepted ordinary fixture, seed 115, level 9103. Both modes counted `p04`, `p06` and `p23`. Full also counted `p21`. The two traces first reported the same collider, red jam jar `p06`, at the same stored world point and frame offset. Both runs ended in `READY` after one shot, below the ordinary goal of seven. [Paired verification](alpine_115_9103_first_prefix/full/verification.json) · [Evidence ledger](alpine_115_9103_first_prefix/ledger.json)

The study used the exact archived ordinary fixture and the first aim shared by the tracked lite proof and the native measured proof. The earlier harness replayed each route prefix in a fresh scene. Its first counts were three in lite and four in full. Those archived counts provided parity targets for the new independent one-aim runs. Both ran with the HUD disabled, a goal of seven, 12 base shots and a six-shot cap for three stars. [Historical replay comparison](alpine_relocation_cap24.md) · [Tracked source proof](../../tests/gameplay/alpine_relocation_cap24/seed_115_level_9103_ordinary_lite.json) · [Exact first aim](alpine_115_9103_first_prefix/one-aim.json)

| Observation | Lite | Full |
| --- | --- | --- |
| Shot callback, physics / process frame | 23 / 22 | 23 / 22 |
| First reported collider and callback frame | `p06`, 33 / 32 | `p06`, 33 / 32 |
| Counted removals in callback order, physics frame | `p23` at 85, `p06` at 122, `p04` at 182 | `p23` at 85, `p21` at 88, `p06` at 120, `p04` at 157 |
| Stock aggregate and terminal state | `[3]`, no win, `READY` | `[4]`, no win, `READY` |

The exact aim was `[-0.5000500679016113, 1.207768201828003, -0.6698859930038452]`. The initial projectile position and velocity matched exactly in the stored traces. The callback arrived ten physics and process frames after the shot in both modes and reported the world point `[-0.270663, 1.124117, 0.699684]` m. The full tracker’s gone mask likewise contained only one additional item, `p21`. Full marked `p21` and `p06` with `destroyed=true`. Each lite removal callback carried `destroyed=false`. [Lite raw trace](alpine_115_9103_first_prefix/lite/trace.json) · [Full raw trace](alpine_115_9103_first_prefix/full/trace.json)

Both native stages and independent gates exited zero. Full started after the lite gate passed and its overlay was restored. The logs retain Godot shutdown diagnostics. The stock projectile defers the contact at index zero from the first integration sample containing contacts. The matching callbacks establish that sampled contact. The cause of the extra removal remains undetermined. [Lite verification](alpine_115_9103_first_prefix/lite/verification.json) · [Lite log](alpine_115_9103_first_prefix/lite/trace.log) · [Full log](alpine_115_9103_first_prefix/full/trace.log)

The earlier three-aim replay of the same proof progressed through `[3, 6, 7]` in lite with a three-star win and `[4, 5, 6]` in full without a win. The new traces cover the first aim of that route. [Historical replay comparison](alpine_relocation_cap24.md)

The two-aim follow-up recorded both removal sets before the second spawn and at the end of the run. [Two-aim trace](alpine_115_9103_two_prefix.md)

## Reproduction

The measurement ran at `684a1dcf915fa4d42b458cc565dd855339be6238`. The gameplay and replay paths matched the historical `26984ab9a4a0255c7db2e80ab6e21c56e8824b47` source. Run from the report checkout with Godot `4.6.stable.official.89cea1439` on `PATH` and no other Godot process running. The command keeps separate overlay and user-data lifetimes and starts full only after validating the reproduced lite stage. Both run headless on Linux with Jolt at fixed 60 FPS and a 1,200-second deadline. [Frozen plan](alpine_115_9103_first_prefix/plan.json) · [Archive checksums](alpine_115_9103_first_prefix/SHA256SUMS) · [Exact fixture](alpine_115_9103_first_prefix/level_9103.json)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_115_9103_first_prefix"
fixture="$archive/level_9103.json"
proof="$archive/one-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/first-prefix-9103-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' \
  9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 "$engine" \
  86600482f3e9013c84130ec6278c7fdc5caf36bf9d934acb9490887c9e0597e5 "$fixture" \
  e773f0f44c76d00c9a996a176457b906fcbfc1b54293cefe545306790114d2a7 "$proof" |
  sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" 684a1dcf915fa4d42b458cc565dd855339be6238
"$study/source/tools/sandbox.sh" "${box##*/}" import

env -u PYTHONOPTIMIZE python3 -B - "$archive" "$fixture" "$proof" "$study" "$box" "$engine" <<'PY'
import json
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
    assert (doc["aim_m"], doc["shot_fired_callbacks"], doc["first_contact_callbacks"]) == (aim, 1, 1)
    terminal = doc["terminal"]
    assert terminal["load_ok"] and terminal["signal_mask_matches"]
    assert terminal["flow_state"] == "READY" and not terminal["replay"]["won"]
    assert terminal["queued_aims_fired"] == terminal["shots_used"] == 1
    for key in ("replay", "removed_ids", "gone_ids", "item_removed_signal_ids", "stars"):
        assert terminal[key] == reference[key], (mode, key)
    assert (terminal["required"], terminal["base_shots"], terminal["three_star_cap"]) == (7, 12, 6)
    assert terminal["lite"] == (mode == "lite") and not terminal["hud_enabled"]
    shots = [e for e in doc["events"] if e["kind"] == "shot_fired"]
    contacts = [e for e in doc["events"] if e["kind"] == "first_contact"]
    shot, = shots
    contact, = contacts
    assert contact["projectile_id"] == shot["projectile_id"]
    assert (contact["collider"]["status"], contact["collider"]["item_id"]) == ("resolved", "p06")
    for clock in ("physics", "process"):
        frame = f"{clock}_frame"
        assert contact[frame] - shot[frame] == reference[f"shot_to_reported_contact_{clock}_frames"]
    lines = log.read_text().splitlines()
    assert lines[0].startswith("Godot Engine v4.6.stable.official.89cea1439 ")
    shutdown = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")
    unexpected = [line for line in map(str.lstrip, lines)
                  if line.startswith(("ERROR", "SCRIPT ERROR", "Parse Error", "FATAL"))
                  and not shutdown.fullmatch(line)]
    assert not unexpected, unexpected
    assert [json.loads(line[7:]) for line in lines if line.startswith("REPLAY ")] == [reference["replay"]]
    assert [line for line in lines if line.startswith("MODE_TRACE ")] == [
        f"MODE_TRACE level 9103 mode={mode} status=complete"
    ]
    return doc

fixture_bytes, proof_bytes = fixture.read_bytes(), proof.read_bytes()
aim, = read(proof)["shots"]
lite = native("lite")
full = native("full")
for key in ("position_m", "linear_velocity_mps"):
    assert lite["checkpoints"]["shot"]["projectile"][key] == full["checkpoints"]["shot"]["projectile"][key]
def first_point(doc):
    return next(event["position_m"] for event in doc["events"] if event["kind"] == "first_contact")

assert first_point(lite) == first_point(full)
lite_ids = set(lite["terminal"]["removed_ids"])
full_ids = set(full["terminal"]["removed_ids"])
assert lite_ids == {"p04", "p06", "p23"} and full_ids == lite_ids | {"p21"}
print(study)
PY
```
