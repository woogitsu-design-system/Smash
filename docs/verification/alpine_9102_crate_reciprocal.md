# Alpine 9102 reciprocal one-aim full replays

The selected crate’s alternate aim recorded zero counted removals when replayed on the original crate placement. This fills the fourth cell for two exact aims on two fixtures of seed 41, level 9102. The original-placement aim gave the only three-star win among these four observations. The selected fixture moves only the authored X and Z of the crate `p14` on the same −2 mm column fixture. [Reciprocal log](alpine_9102_crate_reciprocal/replay.log) · [Evidence ledger](alpine_9102_crate_reciprocal/ledger.json) · [Fixture comparison](alpine_9102_crate_fixed.md)

| Exact aim | Original crate placement | Selected crate placement |
| --- | --- | --- |
| Original-placement aim | `[3]`, three-star win | `[0]`, no win |
| Selected-placement alternate aim | `[0]`, no win | `[2]`, no win |

The table gives the stock aggregate count and win verdict for each single-aim replay. Moving the crate reduced the count for the original aim by three and increased the count for the alternate aim by two. This follow-up measured the alternate aim on the original fixture. It exited zero and emitted one `REPLAY {"removed":[0],"won":false}` record. The other three cells link to their prior runs. [Original aim](alpine_9102_opener/one-aim.json) · [Alternate aim](alpine_9102_crate_opener/one-aim.json) · [Original aim on original fixture](alpine_9102_opener_full/result.json) · [Original aim on selected fixture](alpine_9102_crate_fixed/replay.json) · [Alternate aim on selected fixture](alpine_9102_crate_opener/replay.json)

## Reciprocal fixture and proof

The alternate one-aim file has SHA-256 `3c6721de4726f3bb85aa7d36a18511d0357666a34baef8169b835be2264439dd`. Its embedded fixture checksum records its selected-crate origin. This replay independently pinned the installed original fixture to `0914c4307392b7def6bd902e7deea66184588b9c430a206b164e8f6a8744f368` and verified both digests before and after the stock replay. Cleanup verified the lab overlay, campaign shadow and temporary user data were absent. [Original fixture](alpine_9102_column_offset/seed_41_level_9102_minus.json) · [Selected fixture](alpine_9102_crate_fixed/seed_41_level_9102_crate.json) · [Frozen plan](alpine_9102_crate_reciprocal/plan.json)

## Reproduction

The reciprocal replay ran at `3384f867641d6855ecca2cdd8e844e4050a3f1d1`, which matches the alternate measurement revision and the pinned source `0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42` outside `docs/`. Use the pinned Linux Godot binary on `PATH` and run from the report checkout with no other Godot process running. The command creates a private imported sandbox and runs the stock full scene once at fixed 60 FPS with Jolt, HUD off, ordinary goal three, base ammo 11, and a five-shot cap for three stars. [Archive checksums](alpine_9102_crate_reciprocal/SHA256SUMS)

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
docs="$repo/docs/verification"
archive="$docs/alpine_9102_crate_reciprocal"
fixture="$docs/alpine_9102_column_offset/seed_41_level_9102_minus.json"
proof="$docs/alpine_9102_crate_opener/one-aim.json"
study=$(mktemp -d)
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/crate-reciprocal-9102-XXXXXXXX)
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
    userdata=$(mktemp -d "$study/reciprocal-userdata-XXXXXXXX")
    trap 'rm -rf -- "$userdata"' EXIT
    export XDG_DATA_HOME="$userdata/data" XDG_CONFIG_HOME="$userdata/config" \
        XDG_CACHE_HOME="$userdata/cache"
    mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
    SOLVE_REAL=1 timeout 1200 "$engine" --headless --path "$box" --fixed-fps 60 \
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
import sys

log, ledger = map(Path, sys.argv[1:])
lines = log.read_text().splitlines()
records = [json.loads(line[7:]) for line in lines if line.startswith("REPLAY ")]
assert records == [json.loads(ledger.read_bytes())["result"]] == [{"removed": [0], "won": False}]
assert lines[0].startswith("Godot Engine v4.6.stable.official.89cea1439 ")
assert not any(line.lstrip().startswith(("ERROR", "SCRIPT ERROR", "Parse Error", "FATAL")) for line in lines)
print(log)
PY
```
