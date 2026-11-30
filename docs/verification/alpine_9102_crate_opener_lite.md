# Alpine 9102 alternate opener in ordinary lite mode

The selected crate’s exact alternate aim won in one shot for three stars in ordinary lite mode. The same aim and fixture produced two counted removals and no win in the earlier ordinary full replay. Both ordinary runs used a goal of three, 11 base shots and a five-shot cap for three stars. [Ordinary lite log](alpine_9102_crate_opener_lite/replay.log) · [Matched full replay](alpine_9102_crate_opener/replay.json)

| Recorded run | Active goal | Base ammo | Observed opener |
| --- | ---: | ---: | --- |
| Instrumented lite profile recheck | 4 | 5 | Three counted removals |
| Ordinary lite stock replay | 3 | 11 | `[3]`, three-star win |
| Ordinary full stock replay | 3 | 11 | `[2]`, no win |

The first row records the exact recheck within the profile search, which overrides the goal and ammo. The other rows are independent ordinary replays. The new lite process used `SOLVE_REAL=0`, exited zero and emitted one `REPLAY {"removed":[3],"won":true}` record without an unfired-prefix flag. Godot reported object and resource diagnostics at shutdown. The fixture and proof digests matched before and after the replay, and the cleanup receipt verified the lab overlay, campaign shadow and temporary user data were absent. [Instrumented profile](alpine_9102_crate_opener/profile.json) · [Evidence ledger](alpine_9102_crate_opener_lite/ledger.json)

The two ordinary replays report aggregate counts for one aim on one fixture. The separate stock benchmark rejected the fixture at F5 using the lite profile’s first-shot count. The reciprocal full replay used the original crate placement. [Selected fixture](alpine_9102_crate_fixed/seed_41_level_9102_crate.json) · [Exact alternate aim](alpine_9102_crate_opener/one-aim.json) · [F5 benchmark](alpine_9102_crate_downstream.md) · [Reciprocal comparison](alpine_9102_crate_reciprocal.md)

A paired trace recorded the first reported contact and counted body IDs while reproducing both ordinary results. [Paired trace](alpine_9102_crate_mode_trace.md)

## Reproduction

The measurement ran headless on Linux with Jolt, fixed 60 FPS and Godot `4.6.stable.official.89cea1439`. The measured checkout `c2aa9e04ec81bf3552feacd030d962f959352375` matches pinned source `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Run from the report checkout with the pinned Linux Godot binary on `PATH` and no other Godot process running. The command stages exact inputs in a private imported sandbox and runs the stock lite replay once. [Frozen plan](alpine_9102_crate_opener_lite/plan.json) · [Archive checksums](alpine_9102_crate_opener_lite/SHA256SUMS)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_crate_opener_lite"
fixture="$docs/alpine_9102_crate_fixed/seed_41_level_9102_crate.json"
proof="$docs/alpine_9102_crate_opener/one-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/crate-opener-lite-9102-XXXXXXXX)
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

overlay="$box/tests/gameplay/levels/level_9102.json"
shadow="$box/data/levels/level_9102.json"
test ! -e "$overlay"
test ! -L "$overlay"
test ! -e "$shadow"
test ! -L "$shadow"
trap 'if [[ -f "$overlay" ]]; then mv -- "$overlay" "$study/fixture.after.json"; fi' EXIT
cp "$fixture" "$overlay"
(
    while IFS= read -r name; do
        case "$name" in
            SOLVE_*|LAB_*|SS_*|UI_*|SNACK_*|GODOT_*|PROFILE_LEFT) unset "$name" ;;
        esac
    done < <(compgen -e)
    userdata=$(mktemp -d "$study/lite-userdata-XXXXXXXX")
    trap 'rm -rf -- "$userdata"' EXIT
    export XDG_DATA_HOME="$userdata/data" XDG_CONFIG_HOME="$userdata/config" \
        XDG_CACHE_HOME="$userdata/cache"
    mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
    SOLVE_REAL=0 timeout 1200 "$engine" --headless --path "$box" --fixed-fps 60 \
        -s res://tools/gameplay/gen/replay_progress.gd -- 9102 "$proof"
) > "$study/replay.log" 2>&1
cmp "$fixture" "$overlay"
printf '%s  %s\n' 3c6721de4726f3bb85aa7d36a18511d0357666a34baef8169b835be2264439dd \
  "$proof" | sha256sum -c -
mv -- "$overlay" "$study/fixture.after.json"
trap - EXIT
test ! -e "$overlay"
test ! -L "$overlay"
test ! -e "$shadow"
test ! -L "$shadow"

env -u PYTHONOPTIMIZE python3 -B - "$study/replay.log" "$archive/ledger.json" <<'PY'
import json
from pathlib import Path
import re
import sys

log, ledger = map(Path, sys.argv[1:])
lines = log.read_text().splitlines()
records = [json.loads(line[7:]) for line in lines if line.startswith("REPLAY ")]
assert records == [json.loads(ledger.read_bytes())["result"]] == [{"removed": [3], "won": True}]
assert lines[0].startswith("Godot Engine v4.6.stable.official.89cea1439 ")
shutdown = re.compile(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.")
errors = [line.lstrip() for line in lines
          if line.lstrip().startswith(("ERROR", "SCRIPT ERROR", "Parse Error", "FATAL"))]
assert all(shutdown.fullmatch(line) for line in errors)
print(log)
PY
```
