# Body motion after settling on Alpine 9102 and 9116

Every recorded body position matched its sample-210 position through sample 1,200 on both fixtures. Seed-41 level 9102 still exceeded the strict 10 mm endpoint limit because its farthest body remained 10.09 mm from its authored position. The passing control, seed-41 level 9116, remained at 9.00 mm. Both instrumented traces matched the separate stock endpoint checks at their printed precision. [Stock endpoint comparison](alpine_late_settle.md)

A follow-up moved the left column on 9102 by ±2 mm along Z and repeated the stock stability checks. [Column offset comparison](alpine_9102_column_offset.md)

## Two body traces

The frozen cases were the closest stock reject, 9102, and the same-seed passing control, 9116. Each trace ran in a fresh unshot lite Gameplay world with Godot `4.6.stable.official.89cea1439`, Jolt and fixed 60 fps on Linux. The source pin was `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42`. The actual launch revision was `53e92cef3aee121998ca5bb3509e0aa36f5185ba`, with identical tracked files outside documentation. Both runs recorded all 1,200 SceneTree physics-frame signals after world creation and the authored roster at sample 1. [Frozen plan](alpine_late_settle_body_trace/plan.json) · [Evidence ledger](alpine_late_settle_body_trace/ledger.json)

| Seed / level and raw trace | Bodies | Largest 3D displacement from authored position at 210 / 1,200 | Body at the 3D maximum | Max motion from sample 210, through 1,200 | Max motion from sample 1,140, through 1,200 |
|---|---:|---|---|---:|---:|
| [41 / 9102](alpine_late_settle_body_trace/seed_41_level_9102_trace.json.gz) | 22 | 10.093612 / 10.093612 mm · fail / fail | `p12`, red jam jar | 0 mm | 0 mm |
| [41 / 9116](alpine_late_settle_body_trace/seed_41_level_9116_trace.json.gz) | 29 | 8.998999 / 8.998999 mm · pass / pass | `p13`, ice cube | 0 mm | 0 mm |

The 3D maximum uses the Euclidean distance from the authored position. Its body ID is recomputed separately from the stock-style horizontal/vertical component witness, which identified the same body in each fixture at both endpoints. At both endpoints the signed offsets of the two maximum bodies were about (−0.414, −1.163, +10.018) mm for 9102 and (−4.770, −2.103, +7.335) mm for 9116.

Each motion window uses every body’s observed position at its own anchor sample. All bodies were present for the 990 comparisons after sample 210 and the 60 comparisons after sample 1,140. Every resulting position distance was exactly zero in the serialized trace. At the recorded samples from 210 through 1,200, all bodies were asleep and their reported linear and angular velocities were zero. The result covers the sampled positions on these two lite fixtures. Earlier transient peaks, contact-level causes and results on physical Android hardware are outside this comparison. [Earlier peak measurement](settle_trajectory.md)

## Capture and readback

The first observer stopped before sample 1 because it accessed the roster before Gameplay had initialized. The process was stopped before the second fixture and produced zero samples and no trace. The corrected observer reads the roster at the first already-counted signal and samples that same signal. Both corrected native captures completed. The first offline validator included the anchor in its comparison tally and marked both traces incomplete. A separate offline validator counted only samples after each anchor and validated the unchanged raw traces. Both verification receipts are identified by their hashes in the ledger. The offline correction used the two existing captures. [Observer driver](alpine_late_settle_body_trace/trace.gd)

## Reproduce the capture

Run from the root of a checkout containing the archive. Use the pinned Linux Godot binary on `PATH`. The commands use a separate imported sandbox and produce fresh raw traces. Each level runs with its exact archived fixture in a new Godot process. [Archived driver and trace checksums](alpine_late_settle_body_trace/SHA256SUMS)

```bash
set -euo pipefail
for flag in "${!SOLVE_@}" "${!LAB_@}"; do unset "$flag"; done
archive="$PWD/docs/verification/alpine_late_settle_body_trace"
fixtures="$PWD/docs/verification/alpine_late_settle"
study=$(mktemp -d)
test "$(godot --version)" = 4.6.stable.official.89cea1439
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' "$(command -v godot)" | sha256sum -c -
(cd "$archive" && sha256sum -c SHA256SUMS)
(cd "$fixtures" && sha256sum -c SHA256SUMS)
git worktree add --detach "$study/source" 0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42
cd "$study/source"
name="settle-body-$$"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
mkdir "$study/fixtures"
for level in 9102 9116; do
  target="$box/tests/gameplay/levels/level_$level.json"
  campaign="$box/data/levels/level_$level.json"
  test ! -e "$target"
  test ! -L "$target"
  test ! -e "$campaign"
  test ! -L "$campaign"
  cp "$fixtures/seed_41_level_$level.json" "$target"
  timeout 120 godot --headless --path "$box" --fixed-fps 60 \
    -s "$archive/trace.gd" -- "$level" "$study/$level.json" > "$study/$level.log" 2>&1
  if grep -Eq 'SCRIPT ERROR:|Parse Error' "$study/$level.log"; then exit 1; fi
  grep -Fx "TRACE level $level samples=1200" "$study/$level.log"
  mv "$target" "$study/fixtures/seed_41_level_$level.json"
done
python3 - "$study" <<'PY_CHECK'
import json
from math import dist
import sys
from pathlib import Path

study = Path(sys.argv[1])
for level, count, worst, mm, verdict in (
    (9102, 22, "p12(jam_red)", "10.09", "fail"),
    (9116, 29, "p13(ice_cube)", "9.00", "pass"),
):
    trace = json.loads((study / f"{level}.json").read_bytes())
    frames = trace["frames"]
    assert [frame["tick"] for frame in frames] == list(range(1, 1201))
    authored = {item["id"]: item for item in trace["authored"]}
    assert len(authored) == count
    for sample in ("210", "1200"):
        bodies = frames[int(sample) - 1]["bodies"]
        assert [body[0] for body in bodies] == list(authored)
        assert all(body[1] for body in bodies)
        millimetres, item_id = max(
            (1000 * dist(body[2], authored[body[0]]["position_m"]), body[0])
            for body in bodies
        )
        assert f"{item_id}({authored[item_id]['product']})" == worst
        assert f"{millimetres:.2f}" == mm
        endpoint = trace["endpoints"][sample]
        assert endpoint["status"] == verdict and endpoint["max_3d_item"] == worst
        assert f'{1000 * endpoint["displacement_m"]:.2f}' == mm
    for anchor in (210, 1140):
        positions = [body[2] for body in frames[anchor - 1]["bodies"]]
        assert len(positions) == count
        for frame in frames[anchor:]:
            assert [body[0] for body in frame["bodies"]] == list(authored)
            assert all(body[1] for body in frame["bodies"])
            assert [body[2] for body in frame["bodies"]] == positions
PY_CHECK
printf 'Fresh traces and logs in %s\n' "$study"
```

The two linked gzip files contain the original JSON captures and can be unpacked with `gzip -dc` for direct readback. The ledger records the raw trace digests and complete endpoint and window summaries.
