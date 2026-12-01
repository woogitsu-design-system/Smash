# Verify or reproduce the 113/9106 opening sweep

The paired stock probe measured a maximum of five removals on the ordinary board and three on the exhaustively relocated board. Each run evaluated 102 generated aims. One ordinary aim and 12 relocated aims reached their respective maxima. The frozen F5 threshold of three separates these two finite sweeps. See the [frozen method](method.md), [native terminal](run/terminal.json) and [independent readback](audit.stdout.json) for the controls and receipts.

## Offline verification

Use Python 3.11+ and a clone containing the exact main #107 revision and its history.

```bash
repo=/absolute/path/to/Snack-smash
archive="$repo/docs/verification/alpine_113_9106_opening_sweep"
(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/verify.py" --repo "$repo"
```

The verifier checks both frozen raw fixtures and historical logs, the exact merged source scopes and preserved runtime, all nine terminal-listed file hashes, the scoped process receipts and the predeclared two-arm gate. It reruns the original checker over the sealed stock logs. Add `--godot "$godot"` to hash the pinned engine binary offline. The original host launcher's identity is retained in [launcher.sha256](launcher.sha256). The optional procedure below uses the unchanged stock probe.

## Optional native reproduction

Use official Linux x86-64 Godot 4.6 build `89cea1439` with the executable SHA in [the plan](plan.json). Choose a temporary filesystem with room for an exact private project and import. Keep other Godot workloads idle throughout the procedure. The original capture verified a warm import of the exact source. This version imports a new copy. Keep `$work` to retain the new raw logs and per-arm classifications.

```bash
set -euo pipefail
godot=/absolute/path/to/Godot_v4.6-stable_linux.x86_64
revision=f2dcdbbe78d27f37d02a8764a4d258c64473bc83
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
index="$box/data/levels/index.json"
target="$box/tests/gameplay/levels/level_9106.json"
shadow="$box/data/levels/level_9106.json"
check_campaign() {
  [[ ! -e "$shadow" && ! -L "$shadow" ]]
  echo "67abbc08da0c414b91268c120ec89ed3761c23dfaeb8ee391b4ff3a8fcf3fefe  $index" | sha256sum --quiet -c
}

probe() {
  local arm=$1 status=0 fixture="$archive/inputs/$1/level_9106.json"
  quiet_window
  check_campaign
  [[ ! -e "$target" && ! -L "$target" ]]
  cp -- "$fixture" "$target"
  cmp -s -- "$fixture" "$target"
  native "$arm" timeout 600 "$godot" --headless --path "$box" --fixed-fps 60 \
    -s res://tools/gameplay/probe_first_shot.gd -- 9106 6 >"$work/$arm.log" 2>&1 || status=$?
  printf '%s\n' "$status" >"$work/$arm.exit"
  quiet_window
  check_campaign
  cmp -s -- "$fixture" "$target"
  rm -- "$target"
  python3 -B "$archive/verify.py" --repo "$repo" --probe-log "$work/$arm.log" \
    --arm "$arm" --native-exit "$status" >"$work/$arm.json"
}

probe ordinary
ordinary=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["native"]["generated"]["best_removed"])' "$work/ordinary.json")
if (( ordinary < 4 )); then
  printf '%s\n' 'control_not_confirmed, exhaustive blocked' | tee "$work/verdict.txt"
  exit 1
fi
probe exhaustive
maximum=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["native"]["generated"]["best_removed"])' "$work/exhaustive.json")
if (( maximum <= 3 )); then
  printf '%s\n' threshold_separation_retained | tee "$work/verdict.txt"
else
  printf '%s\n' threshold_separation_lost | tee "$work/verdict.txt"
fi
```

The direct probe uses the default generated aim list, one shot per candidate and no supplied aim file. The ordinary arm runs once. Only a complete ordinary maximum of at least four starts the exhaustive arm. A timeout, malformed output or failed preflight ends the procedure with the available logs. Keep any result difference from the archived maxima and tie counts. This procedure issues no solver or additional probe calls.
