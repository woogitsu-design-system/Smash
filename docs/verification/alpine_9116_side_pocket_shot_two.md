# Side Pocket 9116 with Bounce on shot two

The stock full-scene replay earned three stars in two shots when the second ball was Bounce. The ordinary control fired the same two world-space aims, later contacted the red jar, and settled READY at 1/2 with the jar still alive.

## What changed

The prior Side Pocket trial stopped at its preregistered staging gate. Its first normal ball had already credited orange jam `p05` and moved iron screen `p01` by about 35.3 mm and 2.14°. Its planned second normal aim earned no credit, and its third-shot bank never ran. [Earlier staging trial](alpine_9116_side_pocket.md)

This trial preserved Side Pocket's geometry, jam quota of two, ten shots and five-shot three-star cap. It kept the original first aim and used one new face-center aim from the recorded READY position and quaternion of the iron screen. The capped static calculation supported that aim through the side of the pocket and predicted that the sandbag intercepts the red jar's center aim. Only the paired two-aim sequences were run. The direct center aim in the static calculation was outside the native test.

| Shot | Shared world X/Y/Z, m | Exact binary32 words, big-endian |
| --- | --- | --- |
| 1 | 0.5, 1.034500002861023, 0.7799999713897705 | `3f000000 3f846a7f 3f47ae14` |
| 2 | 0.1522340625524521, 0.9802581667900085, −0.24342265725135803 | `3e1be33f 3f7af233 be7943ca` |

The two fixtures differ only by `ball_sequence: {"2": "bounce"}`. Standalone first-shot checks in both arms had to match the old first READY before either fresh two-shot replay ran. All four processes reproduced frame 196, the single credit `p05`, the gone roster `p05,p06,p07,p09`, and the poses and states of `p01`–`p04`. Newly captured `p08` and `p10` poses matched between the arms and between the standalone and two-shot replays.

## Paired replay

Both second balls launched at physics frame 197 and first reported the same contact point on iron screen `p01` at frame 210. The next sampled horizontal velocity was about (−8.915,+7.254) m/s in X/Z for Bounce and (−5.097,−0.105) m/s for normal.

| Second projectile | Later reported product contacts | Cumulative credits | Result |
| --- | --- | --- | --- |
| Bounce | Red jam `p02` at frame 213 and sandbag `p04` at frame 215 | 1 → 2 | VICTORY, 3★. The red jar was destroyed. |
| Normal | Rear can `p03` at frame 217 and red jam `p02` at frames 220 and 240 | 1 → 1 | READY at 1/2. The red jar remained alive. |

The two bounded contact windows qualified. These are frame-tagged reports from the observed projectile, alongside sampled velocity and independently recorded scoring state. All four gameplay processes exited successfully with Godot's object/resource shutdown notices. The wrapper verified 1,146 scoped source blobs before and after, removed the fixture overlay and deleted the private project and import state.

## Reproduction

The evidence pins source `76913258d49058143c9f46d661bab81727d5d896`, Godot 4.6 binary SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898` and runner manifest SHA-256 `9d3aa0e1646d6ef02d2845a1183bcb0d2f186d15e56a20f093e49553eddbeba5`. The same full Gameplay scene ran with HUD off. The archive includes the exact fixtures, observer derivative, raw traces and logs, earlier strict idle receipts, and offline readback. The playable Bounce fixture is `./inputs/bounce.json`. [Receipts archive](alpine_9116_side_pocket_shot_two/receipts.tar.gz)

From the extracted archive, run `sha256sum -c SHA256SUMS` and `python3 -B readback.py | cmp - readback.json`. The archive SHA-256 is `2c0fea8dd702c45151048001f8da93d9bbeecac1a92653e4800e6777d350b57b`.

This establishes a scoring difference on these two fixed aims after a matched opening.
