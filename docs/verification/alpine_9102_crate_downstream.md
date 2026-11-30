# Alpine 9102 stock downstream benchmark for the selected crate

The selected crate fixture passed both stock stability checks at 9.95 mm and then failed the opener filter (F5). The lite removal profile was `[3, 3, 3, 4]` from 263 search simulations. Its opening count reached the entire provisional goal of three, above the 65% limit. The benchmark ended before F6, calibration, solving, or exact replay. [Stock result](alpine_9102_crate_downstream/result.json) · [Evidence ledger](alpine_9102_crate_downstream/ledger.json)

This follow-up used seed 41, level 9102, with `p14` at authored XZ `[+0.520, +0.600]` m on the −2 mm column fixture. The frozen selection passed G1/G2. An earlier full-scene replay of the saved control aim on this fixture scored zero removals. The stock lite benchmark searched for its own aims. [Prior crate diagnostic](alpine_9102_crate_fixed.md) · [Frozen plan](alpine_9102_crate_downstream/plan.json)

A follow-up recorded the exact first-depth aim from this profile and replayed it once in the full scene. [Alternate opener replay](alpine_9102_crate_opener.md)

## Stock outcome

| Stage | Observed result |
| --- | --- |
| Stability (F4), 210 ticks | Pass at 9.95 mm, 22 objects, zero removed or damaged |
| Stability (F4), 1,200 ticks | Pass at 9.95 mm, 22 objects, zero removed or damaged |
| Removal profile | `[3, 3, 3, 4]` cumulative counted removals, from 263 simulations in a five-shot search budget |
| Opener (F5) | Fail, 3 counted removals exceeded the allowed `0.65 × 3 = 1.95` |
| F6, calibration, F7 and F8 | Unreached |

Both stability logs were byte-identical to their archived counterparts for this selected fixture. The authored goal was three out of four counting targets and the metadata requested depth four. The fourth profile count was four, so the stock one-target slack rule computed provisional goal `min(4 − 1, 4) = 3`. The top-level raw fixture was unchanged. The numbered output contains the result and the three stage logs. The profile log reports a Jolt job-limit warning and Godot exit diagnostics. The benchmark summary records one validated case and zero infrastructure errors. [Short stability log](alpine_9102_crate_fixed/stability-short.log) · [Long stability log](alpine_9102_crate_fixed/stability-long.log) · [Profile log](alpine_9102_crate_downstream/profile.log) · [Benchmark summary](alpine_9102_crate_downstream/benchmark.json)

The earlier benchmark on the original crate placement also failed F5 at the same opening count and provisional goal. Its profile was `[3, 3, 4]` from 189 simulations. This comparison covers the two fixed fixtures under stock lite policy. [Original placement benchmark](alpine_9102_offset_downstream.md)

## Reproduction

The measurement ran headless on Linux with Jolt, fixed 60 FPS, and Godot `4.6.stable.official.89cea1439`. The measured checkout `30b1187aa7b243b25420c8440e219c1c27c7b35c` matches the source pin `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. The launcher used the existing private cache to fit the workspace disk limit. The reproduction uses a fresh named sandbox and output with the same stock invocation and fingerprint. The one-case metadata’s draw ordinal seven is historical provenance. [Archive checksums](alpine_9102_crate_downstream/SHA256SUMS) · [Launcher receipt](alpine_9102_crate_downstream/terminal.json) · [Raw fixture](alpine_9102_crate_fixed/seed_41_level_9102_crate.json)

Run from the report checkout with the pinned Godot binary on `PATH` and no other Godot process running. The check compares both F4 logs byte for byte with the archived selected-fixture logs and verifies the F5 result, profile counts and simulations. The temporary lab overlay is removed after the benchmark. Output logs remain under the printed temporary directory.

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_crate_downstream"
fixture="$docs/alpine_9102_crate_fixed/seed_41_level_9102_crate.json"
study=$(mktemp -d)
out="$study/out"
mkdir -p "$out"
engine=$(readlink -f "$(command -v godot)")

(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' 9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 \
  "$engine" | sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" 0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42
cp "$archive/chapter_03.py" "$archive/generation.json" "$out/"
cp "$fixture" "$out/level_9102.json"

cd "$study/source"
env -u PYTHONOPTIMIZE python3 -B - "$out" "$archive" "$$" <<'PY'
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

out, archive = map(Path, sys.argv[1:3])
root = Path.cwd()
sys.path[:0] = [str(root / "tools/gameplay/gen"), str(root / "tools/gameplay")]
import benchmark

def read(path):
    return json.loads(path.read_bytes())

def vacant(path):
    return not path.exists() and not path.is_symlink()

plan = read(archive / "plan.json")
for name, digest in plan["inputs_sha256"].items():
    assert hashlib.sha256((out / name).read_bytes()).hexdigest() == digest, name
entry = {"id": 9102, "target": 4, "draw": 7}
assert read(out / "generation.json") == {"seed": 41, "levels": [entry]}
box = benchmark.sandbox_path(f"settle-9102-crate-downstream-{sys.argv[3]}")
assert vacant(box)
installed = box / "tests/gameplay/levels/level_9102.json"
shadow = box / "data/levels/level_9102.json"
expected_run = {"engine": plan["engine_version"], "fingerprint": plan["benchmark_fingerprint"]}
for key in list(os.environ):
    if key.startswith(("SOLVE_", "LAB_", "SS_", "UI_", "SNACK_", "GODOT_", "PROFILE_LEFT")):
        del os.environ[key]
with tempfile.TemporaryDirectory(prefix=".userdata-", dir=out.parent) as tmp:
    for key, name in (("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"),
                      ("XDG_CACHE_HOME", "cache")):
        path = Path(tmp) / name
        path.mkdir()
        os.environ[key] = str(path)
    assert benchmark.run_fingerprint(root, out) == expected_run
    with benchmark.benchmark_output(out, box):
        assert vacant(installed) and vacant(shadow)
        try:
            benchmark.run_benchmark(out, [entry], 1200, False, box, targeted=True)
            assert installed.read_bytes() == (out / "level_9102.json").read_bytes()
        finally:
            installed.unlink(missing_ok=True)
assert vacant(installed) and vacant(shadow)
assert read(out / "run.json") == read(archive / "run.json") == expected_run
assert read(out / "benchmark.json") == read(archive / "benchmark.json")
folder = out / "9102"
assert read(folder / "result.json") == read(archive / "result.json")
fixed_archive = archive.parent / "alpine_9102_crate_fixed"
for name, archived in (("settle.log", "stability-short.log"),
                       ("settle20.log", "stability-long.log")):
    assert (folder / name).read_bytes() == (fixed_archive / archived).read_bytes(), name
profile = (folder / "profile.log").read_text()
assert "SCRIPT ERROR:" not in profile and "Parse Error" not in profile
assert "removed-after-shot=[3, 3, 3, 4]" in profile and "(263 sims," in profile
assert {p.name for p in folder.iterdir()} == {"result.json", "settle.log", "settle20.log", "profile.log"}
assert hashlib.sha256((out / "level_9102.json").read_bytes()).hexdigest() == plan["inputs_sha256"]["level_9102.json"]
print(out)
PY
```
