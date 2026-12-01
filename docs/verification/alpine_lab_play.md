# Play the Alpine lab prototypes in desktop Godot

Open the existing `Gameplay.tscn` directly with `SS_LEVEL` set to the lab ID. `Gameplay._resolve_level_id()` reads that environment variable in a debug build. The scene uses full gameplay and the normal HUD by default and stays open for mouse input. The prototypes use their lab IDs outside the campaign map. [Gameplay entry and debug selector](../../scripts/gameplay/gameplay.gd#L140) · [9112 proof](alpine_9112_frost_fork_cracked.md) · [9114 proof](alpine_9114_quarter_turn_completion.md) · [9116 proof](alpine_9116_side_pocket_shot_two.md) · [9117 proof](alpine_9117_customs_marker.md)

Run from the repository root on a Linux desktop with Godot 4.6 stable. The command uses `GODOT_BIN` when set, otherwise `godot` on `PATH`. The verified runs used Linux build `4.6.stable.official.89cea1439`, SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. Set `TMPDIR` to put the private project on another filesystem. These commands import revision `363168943a6dd57b77c6522ed099ffb427f30f97`, whose runtime files match the revisions used to test these four fixtures.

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
for id in 9112 9114 9116 9117; do
  test ! -e "$fixtures/level_$id.json"
  test ! -e "$box/data/levels/level_$id.json"
done
a="$repo/docs/verification/alpine_9114_quarter_turn_completion/receipts.tar.gz"
b="$repo/docs/verification/alpine_9117_customs_marker/receipts.tar.gz"
c="$repo/docs/verification/alpine_9116_side_pocket_shot_two/receipts.tar.gz"
d="$repo/docs/verification/alpine_9112_frost_fork_cracked/receipts.tar.gz"
printf '%s  %s\n' \
  fb3f104cbd64ca1ee090e34694053a10a3d19243e7f94b8844df61ac0a50821e "$a" \
  334a913c1639bfe202d18d765963bd902d96306623d99fcc0759abf23102e0fb "$b" \
  2c0fea8dd702c45151048001f8da93d9bbeecac1a92653e4800e6777d350b57b "$c" \
  9913e1fe8809ae895a79b492fdf286bffeda40afe88793cc3aebd306ed066507 "$d" | sha256sum -c -
(tar -xOzf "$a" ./level_9114.json > "$fixtures/level_9114.json")
(tar -xOzf "$b" level_9117.json > "$fixtures/level_9117.json")
(tar -xOzf "$c" ./inputs/bounce.json > "$fixtures/level_9116.json")
(tar -xOzf "$d" ./frozen/level_9112.json > "$fixtures/level_9112.json")
printf '%s  %s\n' \
  49289f27cd63726002c2b16401c6e2a53b4b7233a52ce07e979da3fa1dbaa603 "$fixtures/level_9112.json" \
  ac00f63fffb10baafcd48c473ff7e6c852ceaa7cd83d6868e8c24b3f80ccf779 "$fixtures/level_9114.json" \
  ee48a81c27eac837396f509ddbb26644809f7f11a32e1ae3d99f56a41553c0de "$fixtures/level_9116.json" \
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

play_lab 9112
# Close each game window before opening the next board.
play_lab 9114
play_lab 9116
play_lab 9117
```

Press and drag on the play field, then release to fire. On **9112 Frost Fork**, look for four ice pieces required and eight rounds. Open at the cookie box on the left to push ice over the edge, or at the lip of the already cracked slab on the right to break it. On **9114 Quarter-turn Customs**, look for five orange jars required, eight rounds and a 90° step after a settled nonterminal shot. On **9116 Side Pocket**, look for a two-jam goal, ten rounds and a Bounce ball granted on shot two. The tested route opens on the blue soda at the right, then aims at the iron screen where it settled. On **9117 Customs Marker**, look for six orange jars required, ten rounds and a protected-bottle shield marker. Retry restarts the selected lab. To switch boards, close the window and run `play_lab` with another ID. Each launch keeps progress in its own scratch user-data directories.

The sandbox commands and fixture hashes were checked on Linux. A headless Godot probe also loaded all four through `SS_LEVEL` and reached READY with the HUD present and the expected goal, ammunition and mechanic. The route proofs used automated world-space aims.
