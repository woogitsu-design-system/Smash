# Alpine 9102 downstream validation after a −2 mm column shift

The exact −2 mm variant of seed 41, level 9102, passed both stock stability checks at 9.95 mm and then failed the opener filter (F5). Its first profiled shot removed all three targets needed for the computed goal. The benchmark ended before applying the depth filter (F6), writing a calibrated fixture, or running the solver. [Stock result](alpine_9102_offset_downstream/result.json) · [Evidence ledger](alpine_9102_offset_downstream/ledger.json)

A follow-up recorded the exact first-depth aim and replayed it under the ordinary goal. [Independent one-shot replay](alpine_9102_opener.md)

The −2 mm variant was selected for this follow-up because it passed both stability endpoints in the previous comparison. The matched three-fixture comparison ends at F4. This run measures one selected lab fixture on headless Linux with Jolt at a fixed 60 fps. [Column-offset comparison](alpine_9102_column_offset.md) · [Frozen plan](alpine_9102_offset_downstream/plan.json)

## Stock benchmark outcome

| Stage | Observed result |
| --- | --- |
| Stability (F4), 210 ticks | Pass at 9.95 mm, 22 objects, zero removed or damaged |
| Stability (F4), 1,200 ticks | Pass at 9.95 mm, 22 objects, zero removed or damaged |
| Removal profile | 3, 3, 4 cumulative counting targets after shots 1–3, from 189 simulations |
| Opener (F5) | Fail, 3 removals exceeded the allowed 65% of the computed goal |
| Depth (F6), calibration and solving | Unreached |

The raw fixture had four counting targets and a draft goal of three. The one-case benchmark metadata requested depth four and carried over historical draw ordinal seven. The profile searched up to five shots with beam width two and three aim offsets per product. It reached all four counting targets by shot three. Stock policy used the last available count for depth four and reserved one target as slack, yielding a provisional goal of `min(4 − 1, 4) = 3`. The first shot’s three removals exceeded `0.65 × 3 = 1.95`. The profile log reports a Jolt job-limit warning and Godot exit diagnostics. The stock run recorded one validated case and zero infrastructure errors. [Raw fixture](alpine_9102_column_offset/seed_41_level_9102_minus.json) · [One-case metadata](alpine_9102_offset_downstream/generation.json) · [Evidence ledger](alpine_9102_offset_downstream/ledger.json)

## Reproduction

The measurement ran at `226e3b0dfb81336441636783b43c51ff1cfb73a1`, byte-identical outside `docs/` to the frozen source `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42`. Use the pinned Godot Linux binary on `PATH` and run from the report checkout. The command stages the exact inputs in fresh output and calls the stock benchmark with one entry, a 1,200-second per-process timeout, resume disabled, and targeted long stability enabled. The installed lab overlay is checked and cleaned up in the private sandbox, and the raw inputs and output logs stay in the temporary output directory. [Input checksums](alpine_9102_offset_downstream/SHA256SUMS) · [Frozen plan](alpine_9102_offset_downstream/plan.json)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
archive="$repo/docs/verification/alpine_9102_offset_downstream"
fixture="$repo/docs/verification/alpine_9102_column_offset/seed_41_level_9102_minus.json"
study=$(mktemp -d)
out="$study/out"
mkdir -p "$out" /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/downstream-9102-XXXXXXXX)

(cd "$archive" && sha256sum -c SHA256SUMS)
engine=$(readlink -f "$(command -v godot)")
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' 9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 \
  "$engine" | sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" 0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42
cp "$archive/chapter_03.py" "$archive/generation.json" "$out/"
cp "$fixture" "$out/level_9102.json"

cd "$study/source"
env -u PYTHONOPTIMIZE python3 -B - "$out" "$box" "$archive" <<'PY'
import hashlib
import json
from pathlib import Path
import sys

out, box, archive = map(Path, sys.argv[1:])
root = Path.cwd()
sys.path[:0] = [str(root / "tools/gameplay/gen"), str(root / "tools/gameplay")]
from benchmark import benchmark_output, run_benchmark, run_fingerprint

def read(path):
    return json.loads(path.read_bytes())

def vacant(path):
    return not path.exists() and not path.is_symlink()

plan = read(archive / "plan.json")
for name, digest in plan["inputs_sha256"].items():
    assert hashlib.sha256((out / name).read_bytes()).hexdigest() == digest, name
generation = read(out / "generation.json")
assert generation == {"seed": 41, "levels": [{"id": 9102, "target": 4, "draw": 7}]}
expected_run = {"engine": plan["engine_version"], "fingerprint": plan["benchmark_fingerprint"]}
installed = box / "tests/gameplay/levels/level_9102.json"
shadow = box / "data/levels/level_9102.json"
assert vacant(installed) and vacant(shadow)
assert run_fingerprint(root, out) == expected_run
with benchmark_output(out, box):
    try:
        run_benchmark(out, generation["levels"], 1200, False, box, targeted=True)
        assert not installed.is_symlink()
        assert installed.read_bytes() == (out / "level_9102.json").read_bytes()
    finally:
        if not vacant(installed):
            installed.unlink()
assert vacant(installed) and vacant(shadow)

result = read(out / "9102/result.json")
assert result == read(archive / "result.json")
assert read(out / "run.json") == expected_run
summary = read(out / "benchmark.json")
assert (summary["validated"], summary["passed"], summary["errors"]) == (1, 0, 0)
assert summary["levels"] == [result]
for name in ("settle.log", "settle20.log"):
    log = (out / "9102" / name).read_text()
    assert "max displacement 9.95 mm" in log and "PASS level 9102 stability" in log
profile = (out / "9102/profile.log").read_text()
assert "removed-after-shot=[3, 3, 4]" in profile and "(189 sims," in profile
assert {p.name for p in (out / "9102").iterdir()} == {
    "result.json", "settle.log", "settle20.log", "profile.log"
}
print(out)
PY
```
