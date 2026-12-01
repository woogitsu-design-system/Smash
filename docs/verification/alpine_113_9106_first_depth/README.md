# Verify or reproduce the 113/9106 first-depth profile capture

The [independent readback](audit.stdout.json) found 102 generated aims. Exact attempts at ranks 1 and 2 removed three and four targets, filling the two-slot beam before rank 3. The archived five-removal fresh-sweep aim appeared at ordinal 92, at predicted rank 9 with four predicted removals. The stock exact traversal did not reach it. This capture has one fixture and one native profile depth.

The [separate post-run comparison](comparison.json) checks exact ordered binary32 XYZ bytes across all 102 #109 and #110 generated aims and all 22 printed first-depth roster tokens against the historical profile. Both comparisons match. Full candidate order remains unavailable for #108 and historical stock. The separate comparison leaves the original [frozen method](method.md), [native terminal](run/terminal.json) and [raw profile log](run/profile.log) intact.

## Offline verification

Use Python 3.11+, Git, GNU patch and a clone containing the exact main #109 revision and its history.

```bash
repo=/absolute/path/to/Snack-smash
archive="$repo/docs/verification/alpine_113_9106_first_depth"
(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/verify.py" --repo "$repo"
```

The verifier checks frozen inputs against Git, applies the inverse patch to the observed solver with zero fuzz and compares the output with the exact stock solver. The observed profile adapter is the pinned one-depth entry point. The verifier checks the eight terminal-listed file hashes and recomputes both the complete analysis and the separate comparisons. Add `--godot "$godot"` to hash the pinned engine binary offline. The original host launcher's identity is retained in [launcher.sha256](launcher.sha256).

## Optional native reproduction

Use official Linux x86-64 Godot 4.6 build `89cea1439` with the executable SHA in [the plan](plan.json). Choose a temporary filesystem with room for an exact private project and import. Keep other Godot workloads idle throughout the procedure. The original capture verified a warm import of the exact source. This version imports a new copy. Keep `$work` to retain the new raw log and analysis.

```bash
set -euo pipefail
godot=/absolute/path/to/Godot_v4.6-stable_linux.x86_64
revision=ecda0d640072ab95a45cdf6b59129015d32a3ea7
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
target="$box/tests/gameplay/levels/level_9106.json"
shadow="$box/data/levels/level_9106.json"
index="$box/data/levels/index.json"
overlay="$box/opening_profile_trace"
check_campaign() {
  [[ ! -e "$shadow" && ! -L "$shadow" ]]
  echo "67abbc08da0c414b91268c120ec89ed3761c23dfaeb8ee391b4ff3a8fcf3fefe  $index" | sha256sum --quiet -c
}
check_campaign
[[ ! -e "$target" && ! -L "$target" && ! -e "$overlay" && ! -L "$overlay" ]]
mkdir "$overlay"
cp -- "$fixture" "$target"
cp -- "$archive/run/observer/profile_observer.gd" "$archive/run/observer/solver_observer.gd" "$overlay/"
check_inputs() {
  cmp -s -- "$fixture" "$target"
  cmp -s -- "$archive/run/observer/profile_observer.gd" "$overlay/profile_observer.gd"
  cmp -s -- "$archive/run/observer/solver_observer.gd" "$overlay/solver_observer.gd"
}
check_inputs
quiet_window
status=0
native profile timeout 600 "$godot" --headless --path "$box" --fixed-fps 60 \
  -s res://opening_profile_trace/profile_observer.gd -- 9106 9106 6 >"$work/profile.log" 2>&1 || status=$?
printf '%s\n' "$status" >"$work/profile.exit"
quiet_window
check_campaign
check_inputs
python3 -B "$archive/verify.py" --repo "$repo" --log "$work/profile.log" \
  --native-exit "$status" >"$work/analysis.json"
cat "$work/analysis.json"
```

The procedure runs one first-depth profile pass at the frozen default settings and with no supplied aim. The recorded world-space point serves as a lookup key. A native error, timeout, malformed output or input change ends the procedure with available logs. Keep any result difference from the archived capture. The temporary project and private XDG directories are removed on exit.
