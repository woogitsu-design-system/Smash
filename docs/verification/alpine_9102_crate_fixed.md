# Alpine 9102 fixed-aim crate diagnostic

The selected placement of `p14` (`wood_crate_small`) passed both no-shot stability checks on the −2 mm fixture for seed 41, level 9102. Its full replay reported zero counted removals and `won:false` for the one fixed aim. The archived full replay on the control reported three counted removals and a win for that same aim. [Stock control replay](alpine_9102_opener_full.md) · [Selected replay](alpine_9102_crate_fixed/replay.json) · [Evidence ledger](alpine_9102_crate_fixed/ledger.json)

The later stock lite benchmark repeated the stability checks and tested the selected fixture with its own search. [Downstream benchmark](alpine_9102_crate_downstream.md)

A follow-up recorded first reported contact with the relocated crate for the original fixed aim. [Selected-fixture contact trace](alpine_9102_crate_original_aim_contact.md)

## Static selection

The control keeps the crate at XZ `[-0.180, 0.550]` m on the published −2 mm column fixture. The frozen sequence tested candidate X positions at Z `+0.600` m and stopped at its first eligible placement. In all three evaluated candidates, all 22 support lists and every non-crate placement matched the control. There was no projected crate-footprint overlap, the crate stayed within the deck, and the decoded fixture changed only the crate’s authored X and Z. The stock minimum target visibility was `0.703000` in the control. G2 requires at least `0.30`. [Static plan](alpine_9102_crate_fixed/static-plan.json) · [Selection receipt](alpine_9102_crate_fixed/selection.json)

| Crate X (m) | Minimum target visibility | Stock static outcome |
| --- | ---: | --- |
| +0.480 | 0.247373 | G1 passed, G2 rejected |
| +0.500 | 0.275939 | G1 passed, G2 rejected |
| +0.520 | 0.304817 | G1 and G2 passed, selected |
| +0.540 and +0.560 | — | Unreached after selection |

## Stability and fixed replay

Four stock no-shot stability runs (F4) used fresh serial processes. Each run passed with 22 objects, zero removed or damaged, and flow state `READY`. All four reported 9.95 mm max displacement, 9.9 mm horizontal, 1.2 mm vertical, and 0.25° max tilt. For each duration both arms produced a log byte-identical to the corresponding archived control log. The metric compares each fixture’s endpoint with its own authored poses. [Stability receipt](alpine_9102_crate_fixed/stability.json) · [Archived control endpoints](alpine_9102_column_offset.md)

| Run order | Fixture | Ticks | F4 result |
| ---: | --- | ---: | --- |
| 1 | Original crate placement | 210 | Pass, 9.95 mm |
| 2 | Original crate placement | 1,200 | Pass, 9.95 mm |
| 3 | Selected crate placement | 1,200 | Pass, 9.95 mm |
| 4 | Selected crate placement | 210 | Pass, 9.95 mm |

An independent check confirmed control parity and both selected passes, so the protocol ran one stock full-scene replay on the selected fixture. It used the ordinary goal of three, 11 base shots, the five-shot cap for three stars and the HUD disabled. The stock driver exited zero and emitted one complete prefix with `REPLAY {"removed":[0],"won":false}`. The replay's outputs are the prefix count and win flag. Godot reported object and resource diagnostics at shutdown, and cleanup verified the lab overlay and campaign shadow were absent. [Native replay log](alpine_9102_crate_fixed/replay.log) · [Replay receipt](alpine_9102_crate_fixed/replay.json)

The aim proof embeds the original fixture’s digest as aim provenance. The native receipt separately pins the selected fixture installed for the replay. The static check covers G1/G2 and supplementary placement checks. The native result covers F4 and the one fixed aim. [Control fixture](alpine_9102_column_offset/seed_41_level_9102_minus.json) · [Selected fixture](alpine_9102_crate_fixed/seed_41_level_9102_crate.json) · [Original aim](alpine_9102_opener/one-aim.json)

## Reproduction

The measurement ran headless on Linux with Jolt, fixed 60 FPS and Godot `4.6.stable.official.89cea1439`. The measured checkout `30b1187aa7b243b25420c8440e219c1c27c7b35c` matches the source pin `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with the pinned Linux Godot binary on `PATH` and no other Godot process running. The check verifies the four stock stability receipts before launching the selected replay and uses separate user data and a 1,200-second limit per native process. [Frozen native plan](alpine_9102_crate_fixed/plan.json) · [Archive checksums](alpine_9102_crate_fixed/SHA256SUMS)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_crate_fixed"
control="$docs/alpine_9102_column_offset/seed_41_level_9102_minus.json"
selected="$archive/seed_41_level_9102_crate.json"
proof="$docs/alpine_9102_opener/one-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/crate-fixed-9102-XXXXXXXX)
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/check.py"
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' \
  9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 "$engine" \
  0914c4307392b7def6bd902e7deea66184588b9c430a206b164e8f6a8744f368 "$control" \
  bc37ebca20c83935e0a351780c6e3b7bc44ffa307b0e50c47ea97258367fdbb4 "$selected" \
  98845c5a226267ed0415d39a0f5725506ea90fac41957d9326a8cbc18beb01f5 "$proof" |
  sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" 0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42
"$study/source/tools/sandbox.sh" "${box##*/}" import

env -u PYTHONOPTIMIZE python3 -B - "$archive" "$control" "$selected" "$proof" "$study" "$box" "$engine" <<'PY'
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

archive, control, selected, proof, study, box, engine = map(Path, sys.argv[1:])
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

def native(fixture, label, script, args, overrides):
    assert vacant(installed) and vacant(shadow)
    data = fixture.read_bytes()
    log = study / f"{label}.log"
    try:
        installed.write_bytes(data)
        with tempfile.TemporaryDirectory(prefix=f".{label}-userdata-", dir=study) as tmp:
            isolated = {}
            for key, name in (("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"),
                              ("XDG_CACHE_HOME", "cache")):
                path = Path(tmp) / name
                path.mkdir()
                isolated[key] = str(path)
            with log.open("x") as stream:
                subprocess.run(
                    [str(engine), "--headless", "--path", str(box), "--fixed-fps", "60",
                     "-s", script, "--", "9102", *args],
                    env=environment | isolated | overrides,
                    stdout=stream, stderr=subprocess.STDOUT, timeout=1200, check=True,
                )
        assert installed.read_bytes() == data and vacant(shadow)
    finally:
        installed.unlink(missing_ok=True)
    raw = log.read_bytes()
    assert b"SCRIPT ERROR:" not in raw and b"Parse Error" not in raw
    return raw

stability = read(archive / "stability.json")
assert stability["status"] == "eligible"
assert stability["baseline_matches_archived"] and stability["selected_passed_both"]
for arm, fixture, ticks_order in (("neutral", control, [210, 1200]),
                                  ("selected", selected, [1200, 210])):
    expected = stability["endpoints"][arm]
    assert [row["ticks"] for row in expected] == ticks_order
    for row in expected:
        ticks = row["ticks"]
        log = native(fixture, f"{arm}-{ticks}", "res://tests/gameplay/test_stability.gd", [],
                     {"LAB_STRICT_SETTLE": "1", "LAB_LONG_SETTLE": str(int(ticks == 1200))})
        assert row["status"] == "pass" and row["exit"] == 0
        duration = {210: "3.5", 1200: "20.0"}[ticks]
        lines = log.decode().splitlines()
        assert f'LAB level 9102 max displacement {row["displacement_mm"]} mm' in lines
        assert (
            f'PASS level 9102 stability: 22 objects, {duration} s, '
            f'max move h={row["horizontal_mm"]} mm v={row["vertical_mm"]} mm, '
            f'max tilt {row["tilt_degrees"]} deg, removed={row["removed_or_missing"]} '
            f'damaged={row["damaged"]} state={row["flow_state"]}'
        ) in lines
        assert "stability: 1 level(s), 0 failure(s)" in lines

proof_bytes = proof.read_bytes()
assert read(proof)["fixture_sha256"] == hashlib.sha256(control.read_bytes()).hexdigest()
log = native(selected, "replay", "res://tools/gameplay/gen/replay_progress.gd",
             [str(proof)], {"SOLVE_REAL": "1"})
assert proof.read_bytes() == proof_bytes
markers = [json.loads(line[7:]) for line in log.splitlines() if line.startswith(b"REPLAY ")]
assert markers == [read(archive / "replay.json")["replay"]] == [{"removed": [0], "won": False}]
assert vacant(installed) and vacant(shadow)
print(study)
PY
```
