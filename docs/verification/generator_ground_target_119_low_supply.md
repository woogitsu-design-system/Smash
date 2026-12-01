# A single ground target on low-supply Alpine 119/9115

Adding one counting item raised the computed goal from two to three. Both lite profiles still removed two on the opening shot and failed F5, the first-shot share check.

Seed 119, level 9115 was chosen for its three-item counting supply before any native measurement of this slot. The ordinary spread amendment had failed as a generation step. The earlier prospective seed-119 comparison measured level 9105. Both of its chapter arms emitted identical 9115 bytes. This study covers one deliberately selected low-supply board. [Earlier seed-119 comparison](generator_ground_target_118_119.md) · [Archived goal limits](generator_goal_limits.md)

## Frozen low-supply pair

The control has 26 products, three counting items and a draft goal of two. The amendment adds one counting red jam jar, `p27`, at world position (−0.8, 0.97, 0.4) m on the deck. The platform, tagged product list and all 26 original product records are identical. The ground fixture has 27 products, four counting items and a draft goal of three. Both fixtures allow 14 base shots and seven for three stars. Both target depth six, with an allowed first crossing at shots five through seven.

The canonical ground generator accepted ranked position 141 of 365. The first 140 placements comprised 111 F1 rejections, 17 that failed the ground/count check and 12 F2 rejections. The selected slot used 161 original draws and 64 spread attempts in each arm, for 225 proposals on spread and 366 on ground. The other 19 level files matched byte for byte. The placement and both raw fixture digests were frozen before the lite benchmark.

| Raw input | SHA-256 |
|---|---|
| Spread | `6f90432ab027f4df56a0d37fd6ba55572f4fa5744bbe8fdbe9c33d19d0e9ce1d` |
| Ground | `1cefb6a56644fe9056abe3956ac762764bc455c0b8e035d50cec9a11f300b241` |
| Preregistered plan | `0cab607838a72cde142c5fb56928af71d30417ca01b41760ed8cf24ba2187436` |

The source pin was `81b3f981232e8953fc6069794c5b0763a9503a8b`. The measured invocation used `d2f0aaefdc320beb8b1f6adbc4bdfcdbef734d05`, with identical tracked files outside documentation. Both arms used Godot `4.6.stable.official.89cea1439`, Linux, Jolt and fixed 60 fps. [Evidence ledger](generator_ground_target_119_low_supply/ledger.json)

## Lite benchmark

The pipeline first checks 210- and 1,200-tick no-shot stability. It then profiles up to seven shots using beam width two and three aim offsets per product. The goal is the smaller of the target-depth count and the counting supply minus one. A short profile supplies its final available count. The opening can remove at most 65% of the computed goal to pass F5. F6 checks the first crossing only after F5 passes. A rejection at either stage occurs before the benchmark writes a calibrated fixture or starts the solver.

The extra item raises the one-spare ceiling from two to three. An opening that removes two still exceeds 65% of either ceiling. The measured opening and the computed goal must come from each arm’s own profile.

| Arm | No-shot stability, 210 / 1,200 ticks | Cumulative profile | Profile coverage | Computed goal | Opening fraction | First reaching shot | Terminal stock result |
|---|---|---|---|---:|---|---:|---|
| Spread | Pass / pass | 2, 3 | Saturated after shot 2 | 2 | 2/2 (100%) | 1 | F5 |
| Ground | Pass / pass | 2, 4 | Saturated after shot 2 | 3 | 2/3 (66⅔%) | 2 | F5 |

The independent profile runs used 202 simulations on spread and 211 on ground. The first-reaching shots in the table are derived from those profiles. F5 ended both runs before the depth check, the calibrated numbered fixture, the solver and exact replay. This one lite pair leaves fixed-aim transfer and full-scene outcomes open.

A follow-up recorded the exact lite depth-one aim for the ground fixture and replayed it once in each ordinary mode. [Exact opener and replays](alpine_119_9115_ground_opener.md)

## Reproduce the pair

Run from the repository root with the pinned Linux engine on `PATH`. The two commands use the stock lite benchmark at the frozen source, in fresh output directories and private sandbox labels. The launcher can exit 0 for a completed rejection. Read the one-level terminal receipt and the logs for the reached stages. [Archived evidence checksums](generator_ground_target_119_low_supply/SHA256SUMS)

```bash
set -euo pipefail
study=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
git worktree add --detach "$study/source" 81b3f981232e8953fc6069794c5b0763a9503a8b
cd "$study/source"
for arm in spread ground; do
  amendment=()
  expected=6f90432ab027f4df56a0d37fd6ba55572f4fa5744bbe8fdbe9c33d19d0e9ce1d
  profile=3
  if [ "$arm" = ground ]; then
    amendment=(--ground-target 9115)
    expected=1cefb6a56644fe9056abe3956ac762764bc455c0b8e035d50cec9a11f300b241
    profile=4
  fi
  name="low119-9115-$arm-$$"
  out="$study/$arm"
  python3 -B tools/gameplay/gen/alpine_lab.py --seed 119 --grammar spread \
    "${amendment[@]}" --benchmark --level 9115 --stage-timeout 600 --sandbox "$name" --out "$out"
  printf '%s  %s\n' "$expected" "$out/level_9115.json" | sha256sum -c -
  python3 -B - "$out/9115" "$profile" <<'PY_CHECK'
import json
from pathlib import Path
import sys

stages = Path(sys.argv[1])
expected_profile = [2, int(sys.argv[2])]
result = json.loads((stages / "result.json").read_text())
assert result == {"id": 9115, "long_settle_passed": True,
                  "profile": expected_profile, "failed_filter": 5}
assert {path.name for path in stages.iterdir()} == {
    "profile.log", "result.json", "settle.log", "settle20.log",
}
print(result)
PY_CHECK
done
```
