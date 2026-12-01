# Play the Alpine lab prototypes in desktop Godot

Open the existing `Gameplay.tscn` directly with `SS_LEVEL` set to the lab ID. `Gameplay._resolve_level_id()` reads that environment variable in a debug build. The scene uses full gameplay and the normal HUD by default and stays open for mouse input. The prototypes use their lab IDs outside the campaign map. [Gameplay entry and debug selector](../../scripts/gameplay/gameplay.gd#L140) · [9108 proof](alpine_9108_sundial_scatter_completion.md) · [9111 proof](alpine_9111_picket_bypass_finish.md) · [9112 proof](alpine_9112_frost_fork_cracked.md) · [9114 proof](alpine_9114_quarter_turn_completion.md) · [9115 proof](alpine_9115_three_heights.md) · [9116 proof](alpine_9116_side_pocket_shot_two.md) · [9117 proof](alpine_9117_customs_marker.md)

Run from the repository root on a Linux desktop with the Godot 4.6 stable editor binary. The command uses `GODOT_BIN` when set, otherwise `godot` on `PATH`. The verified runs used Linux build `4.6.stable.official.89cea1439`, SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. Set `TMPDIR` to put the private project on another filesystem. These commands use gameplay revision `ec56f6908f27e8db91ddd49a9ce0fc4738c66b66` with the verified slab visuals from this checkout. [Ice slab visual comparison](alpine_9112_ice_slab_crack.md)

```bash
set -euo pipefail
godot=${GODOT_BIN:-$(command -v godot)}
repo=$PWD
runtime=ec56f6908f27e8db91ddd49a9ce0fc4738c66b66
scratch=$(mktemp -d "${TMPDIR:-/tmp}/snack-lab-play.XXXXXXXX")
box="$scratch/project"
mkdir "$box"
git -C "$repo" archive "$runtime" assets data i18n scenes scripts shaders tests tools project.godot \
  | tar -xf - -C "$box"

slab_mesh=assets/products/meshes/ice_slab_damaged.res
slab_scene=scenes/products/visual/ice_slab.tscn
printf '%s  %s\n' \
  d8d94fcd23fb54b1104a2715bbb6780c40a18d46b7fdec4c16b242838aa35eea "$repo/$slab_mesh" \
  e4d12b6c764e19d3cb3c112b16e3be3d87eef74a5012f7d1a17c7b1981eba649 "$repo/$slab_scene" | sha256sum -c -
install -m 0644 "$repo/$slab_mesh" "$box/$slab_mesh"
install -m 0644 "$repo/$slab_scene" "$box/$slab_scene"

fixtures="$box/tests/gameplay/levels"
for id in 9108 9111 9112 9114 9115 9116 9117; do
  test ! -e "$fixtures/level_$id.json"
  test ! -e "$box/data/levels/level_$id.json"
done
a="$repo/docs/verification/alpine_9114_quarter_turn_completion/receipts.tar.gz"
b="$repo/docs/verification/alpine_9117_customs_marker/receipts.tar.gz"
c="$repo/docs/verification/alpine_9116_side_pocket_shot_two/receipts.tar.gz"
d="$repo/docs/verification/alpine_9112_frost_fork_cracked/receipts.tar.gz"
e="$repo/docs/verification/alpine_9111_picket_bypass_finish/receipts.tar.gz"
f="$repo/docs/verification/alpine_9108_sundial_scatter_completion/receipts.tar.gz"
g="$repo/docs/verification/alpine_9115_three_heights/receipts.tar.gz"
printf '%s  %s\n' \
  fb3f104cbd64ca1ee090e34694053a10a3d19243e7f94b8844df61ac0a50821e "$a" \
  334a913c1639bfe202d18d765963bd902d96306623d99fcc0759abf23102e0fb "$b" \
  2c0fea8dd702c45151048001f8da93d9bbeecac1a92653e4800e6777d350b57b "$c" \
  9913e1fe8809ae895a79b492fdf286bffeda40afe88793cc3aebd306ed066507 "$d" \
  83df01e66f2db9893d313debfd7f6c17f6edf573f467a2a8e0ca46940174fac8 "$e" \
  d4a494b1b47a28d59147b0ee70cb8f103f716b5f3c95558e855af097cbeea0c7 "$f" \
  1641010a9739c3fe73abf1fe7fe87fb44ecf7798a90e92f1c5343b8e6bd328f3 "$g" | sha256sum -c -
(tar -xOzf "$a" ./level_9114.json > "$fixtures/level_9114.json")
(tar -xOzf "$b" level_9117.json > "$fixtures/level_9117.json")
(tar -xOzf "$c" ./inputs/bounce.json > "$fixtures/level_9116.json")
(tar -xOzf "$d" ./frozen/level_9112.json > "$fixtures/level_9112.json")
(tar -xOzf "$e" ./frozen/level_9111.json > "$fixtures/level_9111.json")
(tar -xOzf "$f" ./frozen/burst.json > "$fixtures/level_9108.json")
(tar -xOzf "$g" ./frozen/level_9115.json > "$fixtures/level_9115.json")
printf '%s  %s\n' \
  9486ef2dc7dcda0dbdba9d124310fb1ab61562de59944700489d0f03a69f7212 "$fixtures/level_9108.json" \
  3f058bdf0a69034e0777c096f84b808a5a0e92cdd572e975dfa0509897531383 "$fixtures/level_9111.json" \
  49289f27cd63726002c2b16401c6e2a53b4b7233a52ce07e979da3fa1dbaa603 "$fixtures/level_9112.json" \
  ac00f63fffb10baafcd48c473ff7e6c852ceaa7cd83d6868e8c24b3f80ccf779 "$fixtures/level_9114.json" \
  4cd572bc4910a4472bd8d8706a060b4e185be231e8666f0537762bc2339aea8d "$fixtures/level_9115.json" \
  ee48a81c27eac837396f509ddbb26644809f7f11a32e1ae3d99f56a41553c0de "$fixtures/level_9116.json" \
  a7c6451c270638d907ff4a619baf740b78f0275b3ac83e68a46f10ae063a8a84 "$fixtures/level_9117.json" | sha256sum -c -

with_lab_userdata() {
  local state
  state=$(mktemp -d "$scratch/userdata.XXXXXXXX")
  mkdir "$state/data" "$state/config" "$state/cache"
  env -u SNACK_SAVE_PATH -u SNACK_SETTINGS_PATH \
    XDG_DATA_HOME="$state/data" XDG_CONFIG_HOME="$state/config" XDG_CACHE_HOME="$state/cache" "$@"
}

with_lab_userdata "$godot" --headless --path "$box" --import

play_lab() {
  with_lab_userdata env SS_LEVEL="$1" "$godot" --path "$box" res://scenes/gameplay/Gameplay.tscn
}

```

In the same shell, open any board by its ID. This example opens Three Heights.

```bash
play_lab 9115
```

Press and drag on the play field, then release to fire. On **9108 Sundial Scatter**, look for four products required and a Burst ball at the start of eight rounds. Aim the opening at the left sandbag to scatter the red jars or at the right sandbag to open the lime-can lane. On **9111 Picket Bypass**, look for five blue cans required, nine rounds and a shield marking the protected red jar. The recorded route clears the cans in the left lane and leaves the spare beside the jar. On **9112 Frost Fork**, look for four ice pieces required and eight rounds. Open at the cookie box on the left to push ice over the edge, or at the lip of the already cracked slab on the right to break it. On **9114 Quarter-turn Customs**, look for five orange jars required, eight rounds and a 90° step after a settled nonterminal shot. On **9115 Three Heights**, look for four of six blue cans and eight ordinary rounds. Start at the front can on either side, then aim at the tall center can and the center floor can. The two verified routes each leave the opposite pair in place. On **9116 Side Pocket**, look for a two-jam goal, ten rounds and a Bounce ball granted on shot two. The tested route opens on the blue soda at the right, then aims at the iron screen where it settled. On **9117 Customs Marker**, look for six orange jars required, ten rounds and a protected-bottle shield marker. Retry restarts the selected lab. To switch boards, close the window and run `play_lab` with another ID. Each launch keeps progress in its own scratch user-data directories.

The desktop guide checks reached READY with the expected HUD, goals, ammunition and mechanics on all seven boards. Stock full-scene replays reproduced both Three Heights routes, each scoring 2, 3 and 4 in three shots and winning three stars. The earlier guide run reproduced both Sundial routes and the Picket route with three stars. The route checks used automated world-space aims. [Seven-board startup and Three Heights replays](alpine_9115_three_heights/guide-receipts.tar.gz) · [Sundial and Picket replays](alpine_lab_play/receipts.tar.gz)
