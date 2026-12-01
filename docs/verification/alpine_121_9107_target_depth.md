# Alpine 121/9107 full-scene route qualification

The depth-qualified width-first search verified three full-scene three-star wins on the archived Alpine 121/9107 fixture. None met all three qualification checks. The six-shot route stalled twice in a row, and the other routes won in four and three shots, below the five-to-seven-shot window. The launcher reached all three stages and returned `exhausted` with exit 1. [Run ledger](alpine_121_9107_target_depth/ledger.json)

The fixture comes from the earlier held-out F6 continuation. Both stock stability checks and the F5 opening gate passed. The stock lite profile `[4,6,8,9]` reached the computed requirement of eight at depth three, outside the intended window of five to seven, so stock rejected it at F6. The separately calibrated fixture matched the raw bytes. The earlier full width-first run stopped at its first verified three-star route, at 1×1. The replay `[2,2,2,4,5,8]` fell within the depth window and opened at 2/8, but shots two and three made no progress. That route is the historical comparison. [Held-out F6 continuation](alpine_heldout_f6_shadow.md) · [Historical full verification](alpine_heldout_f6_shadow/121/full/verification.json)

## Fixed policy

The frozen plan specified a single width-first attempt on the same fixture bytes. The schedule is beam × aims per product `1×1`, `3×1`, `3×5`, stopping at the first qualifying verified route or at an incomplete stage. Each candidate three-star solve gets an independent full replay of its exact aims. The launcher retains verified routes that miss a requirement and advances to the next scheduled stage. A route qualifies if all stored aims fire, the winning depth is five to seven, its opening counts at most five removals (65% of eight is 5.2) and it has no two consecutive shots without an increase in counted removals. The progress calculation starts at zero before shot one. The fixture has 37 bodies, nine counting targets, 14 ordinary shots and a seven-shot three-star cap. The run starts with a fresh 1×1 search. [Frozen plan](alpine_121_9107_target_depth/plan.json)

## Native results

Each route won at 8/8 in exact replay, with every stored aim fired. The opening cap was five removals in every stage.

| Beam × aims | Exact replay totals | Shots | Opening | Depth 5–7 | Progress | Qualified | Search simulations |
| --- | --- | ---: | ---: | --- | --- | --- | ---: |
| [1×1](alpine_121_9107_target_depth/beam1-offset1/result.json) | `[2,2,2,4,5,8]` | 6 | 2/8, pass | Pass | Fail, stalls at shots 2 and 3 | No | 163 |
| [3×1](alpine_121_9107_target_depth/beam3-offset1/result.json) | `[2,5,7,8]` | 4 | 2/8, pass | Fail | Pass | No | 240 |
| [3×5](alpine_121_9107_target_depth/beam3-offset5/result.json) | `[4,6,8]` | 3 | 4/8, pass | Fail | Pass | No | 833 |

The new 1×1 search reproduced the historical route's exact ordered aims, replay totals and 163 search simulations. The full proof documents differed only in recorded search seconds. The new launcher retained that verified win and continued to both wider stages. The attempt used 1,236 search simulations and separately checked 13 independent replay prefixes. [Historical proof](alpine_heldout_f6_shadow/121/full/beam1-offset1/solution_9107.json) · [Native readback](alpine_121_9107_target_depth/readback.json)

All six solve and replay processes exited zero. The 3×5 search logged a Jolt job-limit warning. Two searches and all three replays emitted ObjectDB and resource diagnostics at shutdown. The run recorded clean fixture and private user-data teardown. [Native evidence](alpine_121_9107_target_depth/README.md) · [Run ledger](alpine_121_9107_target_depth/ledger.json)

This result covers one width-first attempt and the routes its three stages returned. It leaves other routes, minimum winning depth, generator acceptance and device behavior outside the comparison.

A follow-up applied the qualification rules while building the beam and independently replayed a five-shot route on the same fixture. [Prefix-search follow-up](alpine_121_9107_prefix_search.md)

## Reproduction

The launch used source `1cc1d575b152d5b72479d5d0b25480912b0e83ca`, Linux/Jolt and Godot 4.6 stable (`89cea1439`) at fixed 60 FPS. The merged commit `b1acc3bbbad68a83967ac8c9626dc86a7131d1b5` has the same Git tree and can serve as the source in a fresh clone. The command starts from a checkout containing the archive and one of those commits. It imports a private sandbox, checks the exact fixture and engine bytes, and saves the measured launcher output in a fresh directory. Keep other Godot workloads idle during the run. [Archive verification](alpine_121_9107_target_depth/README.md) · [Archive checksums](alpine_121_9107_target_depth/SHA256SUMS)

```bash
set -euo pipefail
for flag in "${!SOLVE_@}" "${!LAB_@}" "${!SS_@}" "${!UI_@}" \
            "${!SNACK_@}" "${!GODOT_@}" PROFILE_LEFT; do unset "$flag"; done
repo=$(git rev-parse --show-toplevel)
archive="$repo/docs/verification/alpine_121_9107_target_depth"
fixture="$archive/level_9107.json"
(cd "$archive" && sha256sum -c SHA256SUMS)
source=1cc1d575b152d5b72479d5d0b25480912b0e83ca
if git -C "$repo" cat-file -e "$source^{commit}" 2>/dev/null; then
  python3 -B "$archive/check.py" --repo "$repo"
else
  source=b1acc3bbbad68a83967ac8c9626dc86a7131d1b5
  python3 -B "$archive/check.py"
fi
test "$(git -C "$repo" rev-parse "$source^{tree}")" = 58963cc671bc5f992f2b7a1a953400021e03fc90
printf 'e478262f9331926a8f26b66ebb1fa97e120bcb19b3063280ca87b79cf7468e62  %s\n' \
  "$fixture" | sha256sum -c -
engine=$(readlink -f "$(command -v godot)")
printf '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898  %s\n' \
  "$engine" | sha256sum -c -
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
work=$(mktemp -d)
git -C "$repo" worktree add --detach "$work/source" "$source"
test -z "$(git -C "$work/source" status --porcelain)"
box="$work/project"
mkdir "$box" "$work/import-data" "$work/import-config" "$work/import-cache" \
  "$work/xdg-data" "$work/xdg-config" "$work/xdg-cache"
rsync -a --exclude .git --exclude .godot --exclude '*.import' "$work/source/" "$box/"
XDG_DATA_HOME="$work/import-data" XDG_CONFIG_HOME="$work/import-config" XDG_CACHE_HOME="$work/import-cache" \
  timeout 600 "$engine" --headless --path "$box" --import > "$work/import.log" 2>&1
export XDG_DATA_HOME="$work/xdg-data" XDG_CONFIG_HOME="$work/xdg-config" XDG_CACHE_HOME="$work/xdg-cache"

installed="$box/tests/gameplay/levels/level_9107.json"
shadow="$box/data/levels/level_9107.json"
vacant() { test ! -e "$1" && test ! -L "$1"; }
vacant "$installed"
vacant "$shadow"
cp "$fixture" "$installed"
trap 'if ! vacant "$installed"; then mv "$installed" "$work/fixture-after-run.json"; fi' EXIT
status=0
timeout 4260 python3 -I -B "$work/source/tools/verification/staged_full_solver.py" \
  --fixture "$fixture" --sandbox "$box" --out "$work/width-first" \
  --strategy width-first --target-depth 6 --stage-timeout 600 \
  > "$work/staged.log" 2>&1 || status=$?
cmp "$fixture" "$installed"
vacant "$shadow"
printf '%s\n' "$status" > "$work/staged.exit"
printf 'Exit %s. Results in %s\n' "$status" "$work/width-first"
cat "$work/width-first/summary.json"
(( status == 0 || status == 1 ))
```
