# Why seed 104 level 9119 reached its removal goal early

Both layouts reached the tagged-product goal earlier than gate 6's acceptable depth of seven to nine shots. On v0, the same two shots also won in the full Alpine scene. On spread, three shots won in lite and removed only five of the required eight in full scenery. This retrospective follows one rejected slot from the [whole-chapter seed-104 study](generator_seed104.md).

| Layout | Required / counting | Lite profile, best removals at each depth | Exact route prefixes in lite | Same route prefixes in full scenery |
|---|---:|---|---|---|
| [v0 route](../../tests/gameplay/alpine_9119_depth_trace/v0/aims.json) | 4 / 5 | 2, 4, 5 | 2, 4 · 3★ | 2, 4 · 3★ |
| [Spread route](../../tests/gameplay/alpine_9119_depth_trace/spread/aims.json) | 8 / 9 | 2, 6, 8, 9 | 1, 6, 8 · 3★ | 2, 2, 5 · goal unmet |

Each layout has its own world-space aim sequence. The bounded profiler used beam width 2, three offsets per body and a nine-shot budget (target depth eight plus one). It raised the goal to all counting products. Each profile entry records the strongest exact replay observed at that depth. Different depths can select different branches. For example, the best spread opener removed two, while the opener on the qualifying three-shot line removed one in lite. The v0 coordinates were recovered from the profiler's final line and truncated after two shots. The spread coordinates came from the earliest qualifying depth's exact replay.

Independent replays started each prefix from rest with the authored goal, 16 base shots and no boosters. The limit is nine shots for three stars and twelve for two. The profile and replay used Godot 4.6 stable with Jolt at 60 fixed ticks per second. The full-scene spread measurement transferred one fixed route. Whether another route wins there remains open.

## What the shots removed

A separate continuous replay listened to the projectile's first-contact signal and the goal tracker's item-removal signal. The following are counting item IDs, grouped by the shot on which they left play. Each column replays its own layout's archived line.

| Shot | v0, both modes | Spread, lite | Spread, full scene |
|---|---|---|---|
| 1 | p02, p03 | p01 | p01, p28 |
| 2 | p07, p01 | p28, p27, p25, p06, p26 | none |
| 3 | route complete | p02, p03 | p02, p03, p27 |

On spread, both modes registered first contact with p08 (small wooden crate), then p04 (juice carton), then p02 (orange jam). The second shot in lite dislodged all four elevated blue soda cans, p25–p28, plus the deck-level apple can p06. In full scenery p28 had already fallen on the opening shot and the second shot removed no counting product. On v0 the second shot first contacted p08 and sent both p07 (red jam) and p01 (apple can) off the table in both modes. The tracker recorded p02 as destroyed on each route and the other counted removals as falls.

## Reproduce the prefix counts

Run from the repository root with Godot on PATH. The fixtures are the raw generated boards from the original rejected arms. Their SHA-256 hashes are listed in v0, spread order.

```text
ddaacc9ee399b754112a81fec80dfe454e331903c49927fda038ae6583cc8bab
0e9df39b6e8f18ae1dc97e2f94d9083ec26891195b15e3dae4facebfe87b7bee
```

```sh
box_name="depth-9119-$$"
tools/sandbox.sh "$box_name" import
box="/tmp/ssbox/$box_name"
trace="$PWD/tests/gameplay/alpine_9119_depth_trace"
for arm in v0 spread; do
  sha256sum "$trace/$arm/level_9119.json"
  cp "$trace/$arm/level_9119.json" "$box/tests/gameplay/levels/"
  for full_scene in 0 1; do
    SOLVE_REAL="$full_scene" godot --headless --fixed-fps 60 --path "$box" \
      -s res://tools/gameplay/gen/replay_progress.gd -- 9119 "$trace/$arm/aims.json"
  done
done
```
