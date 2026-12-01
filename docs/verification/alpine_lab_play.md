# Play the Alpine lab prototypes in desktop Godot

Open the existing `Gameplay.tscn` directly with `SS_LEVEL` set to the lab ID. `Gameplay._resolve_level_id()` reads that environment variable in a debug build. The scene uses full gameplay and the normal HUD by default and stays open for mouse input. The prototypes use their lab IDs outside the campaign map. [Gameplay entry and debug selector](../../scripts/gameplay/gameplay.gd#L140) · [9114 proof](alpine_9114_quarter_turn_completion.md) · [9117 proof](alpine_9117_customs_marker.md)

Run from the repository root on a Linux desktop with Godot 4.6 stable. The command uses `GODOT_BIN` when set, otherwise `godot` on `PATH`. The verified runs used Linux build `4.6.stable.official.89cea1439`, SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. Set `TMPDIR` to put the private project on another filesystem. These commands import revision `363168943a6dd57b77c6522ed099ffb427f30f97`, whose runtime files match the tested 9114 and 9117 revisions.

```bash
set -euo pipefail
godot=${GODOT_BIN:-$(command -v godot)}
repo=$PWD
runtime=363168943a6dd57b77c6522ed099ffb427f30f97
scratch=$(mktemp -d "${TMPDIR:-/tmp}/snack-lab-play.XXXXXXXX")
box="$scratch/project"
mkdir "$box"
git -C "$repo" archive "$runtime" assets data i18n scenes scripts shaders tests tools project.godot \
  | tar -xf - -C "$box"

fixtures="$box/tests/gameplay/levels"
for id in 9114 9117; do
  test ! -e "$fixtures/level_$id.json"
  test ! -e "$box/data/levels/level_$id.json"
done
a="$repo/docs/verification/alpine_9114_quarter_turn_completion/receipts.tar.gz"
b="$repo/docs/verification/alpine_9117_customs_marker/receipts.tar.gz"
printf '%s  %s\n' \
  fb3f104cbd64ca1ee090e34694053a10a3d19243e7f94b8844df61ac0a50821e "$a" \
  334a913c1639bfe202d18d765963bd902d96306623d99fcc0759abf23102e0fb "$b" | sha256sum -c -
(tar -xOzf "$a" ./level_9114.json > "$fixtures/level_9114.json")
(tar -xOzf "$b" level_9117.json > "$fixtures/level_9117.json")
printf '%s  %s\n' \
  ac00f63fffb10baafcd48c473ff7e6c852ceaa7cd83d6868e8c24b3f80ccf779 "$fixtures/level_9114.json" \
  a7c6451c270638d907ff4a619baf740b78f0275b3ac83e68a46f10ae063a8a84 "$fixtures/level_9117.json" | sha256sum -c -

with_lab_userdata() {
  local state
  state=$(mktemp -d "$scratch/userdata.XXXXXXXX")
  mkdir "$state/data" "$state/config" "$state/cache"
  XDG_DATA_HOME="$state/data" XDG_CONFIG_HOME="$state/config" XDG_CACHE_HOME="$state/cache" "$@"
}

with_lab_userdata "$godot" --headless --path "$box" --import

play_lab() {
  with_lab_userdata env SS_LEVEL="$1" "$godot" --path "$box" res://scenes/gameplay/Gameplay.tscn
}

play_lab 9114
# After closing the first window, open the other board.
play_lab 9117
```

Press and drag on the play field, then release to fire. On **9114 Quarter-turn Customs**, look for five orange jars required, eight rounds and a 90° step after a settled nonterminal shot. On **9117 Customs Marker**, look for six orange jars required, ten rounds and a protected-bottle shield marker. Retry restarts the selected lab. To switch boards, close the window and use the other `play_lab` command. Each launch keeps progress in its own scratch user-data directories.

The entry point, fixture bytes and sandbox commands were checked offline against the repository. This note adds a desktop inspection path. The documented native verification used automated world-space aims.
