# Verify or reproduce the 113/9106 solo opening replay

The [independent readback](audit.stdout.json) confirms one fresh lite simulation and one actual fired shot. At READY the stock replay counted five removals, from p24, p30, p31, p32 and p33, with five of six shots remaining and an effective goal of seven. That count matches the archived fresh-batch result and differs from the earlier snapshot prediction of four. See the [frozen method](method.md), [exact one-aim record](inputs/one-aim.json), [native terminal](run/terminal.json) and [raw replay log](run/replay.log).

## Offline verification

Use Python 3.11+, Git and a clone containing the exact main #110 revision and its history.

```bash
repo=/absolute/path/to/Snack-smash
archive="$repo/docs/verification/alpine_113_9106_solo_opening"
(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/verify.py" --repo "$repo"
```

The verifier checks the frozen inputs and comparators against Git, binds the measured observer and its embedded binary32 aim to the exact stock replay source and archived one-aim record, and recomputes the original analysis. It checks all six terminal-listed artifact hashes. Add `--godot "$godot"` to hash the pinned engine binary offline. The original host launcher's identity is retained in [launcher.sha256](launcher.sha256).

## Optional native reproduction

Use official Linux x86-64 Godot 4.6 build `89cea1439` with the executable SHA in [the plan](plan.json). Choose a temporary filesystem with room for an exact private project and import. Keep other Godot workloads idle throughout the procedure. The original capture verified a warm import of the exact source. This version imports a new copy. Keep `$work` to retain the new raw log and analysis.

```bash
set -euo pipefail
godot=/absolute/path/to/Godot_v4.6-stable_linux.x86_64
revision=642753f8c70b3b4055d24f38968fa7fe71d01105
python3 -B "$archive/verify.py" --repo "$repo" --godot "$godot"
work=$(mktemp -d)
box="$work/project"
mkdir "$box"
trap 'rm -rf -- "$box" "$work/private-xdg"' EXIT
git -C "$repo" archive "$revision" | tar -xf - -C "$box"

quiet_window() {
  ps -eo stat=,comm= | awk 'tolower($2) ~ /^godot/ && $1 !~ /^[ZX]/ { active=1 } END { exit active }'
}
native() (
  phase=$1; shift
  while IFS= read -r name; do
    case "$name" in
      SOLVE_*|LAB_*|SS_*|UI_*|SNACK_*|GODOT_*|PROFILE_LEFT) unset "$name" ;;
    esac
  done < <(compgen -e)
  phase_xdg="$work/private-xdg/$phase"
  export XDG_DATA_HOME="$phase_xdg/data" XDG_CONFIG_HOME="$phase_xdg/config" XDG_CACHE_HOME="$phase_xdg/cache"
  mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
  "$@"
)
quiet_window
test "$(native version timeout 30 "$godot" --version)" = 4.6.stable.official.89cea1439
native import timeout 600 "$godot" --headless --path "$box" --import >"$work/import.log" 2>&1
test -d "$box/.godot/imported"
if grep -E 'SCRIPT ERROR|Parse Error' "$work/import.log"; then exit 2; fi

fixture="$archive/inputs/level_9106.json"
observer="$archive/run/observer/replay_opening_solo.gd"
target="$box/tests/gameplay/levels/level_9106.json"
driver="$box/tools/gameplay/replay_opening_solo.gd"
shadow="$box/data/levels/level_9106.json"
index="$box/data/levels/index.json"
check_campaign() {
  [[ ! -e "$shadow" && ! -L "$shadow" ]]
  echo "67abbc08da0c414b91268c120ec89ed3761c23dfaeb8ee391b4ff3a8fcf3fefe  $index" | sha256sum --quiet -c
}
check_campaign
for path in "$target" "$driver" "$driver.uid"; do
  [[ ! -e "$path" && ! -L "$path" ]]
done
cp -- "$fixture" "$target"
cp -- "$observer" "$driver"
cmp -s -- "$fixture" "$target"
cmp -s -- "$observer" "$driver"

quiet_window
status=0
native replay timeout 600 "$godot" --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/replay_opening_solo.gd -- 9106 6 >"$work/replay.log" 2>&1 || status=$?
printf '%s\n' "$status" >"$work/replay.exit"
quiet_window
check_campaign
cmp -s -- "$fixture" "$target"
cmp -s -- "$observer" "$driver"
python3 -B "$archive/verify.py" --repo "$repo" --log "$work/replay.log" \
  --native-exit "$status" >"$work/analysis.json"
cat "$work/analysis.json"
```

This procedure calls the unchanged stock `Solver.replay` once through the archived adapter. The shot uses the exact embedded aim and the frozen lite profile controls. A native error, timeout, malformed output or input change ends it with available logs. Keep any result difference from the archived capture. The temporary project and private XDG directories are removed on exit.
