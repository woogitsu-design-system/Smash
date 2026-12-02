# Candy Works 137–140 fixed directional replays

All four exact full-scene controls reproduced at three stars. Of 16 translated routes, 10 earned three stars and six stopped READY below quota with spare shots. Every run fired all prescribed aims, so the three-star count is the same when restricted to runs that fired the full route. There were no early wins, protected losses, defeats, or operational gaps.

Each translated route moved every prescribed aim by the same 30 mm along one world axis. The other coordinates and aim order stayed fixed. Each arm started in a fresh full scene at fixed 60 FPS with the base cannon, authored shot budget and HUD disabled. A successful exact control gated its board’s four translations. The test measures these four coherent offsets on the published routes.

| Board | Quota | Exact credit prefix, 3★ | X −30 mm | X +30 mm | Y −30 mm | Y +30 mm | Translated 3★ |
| --- | ---: | --- | --- | --- | --- | --- | ---: |
| 137 Drop Shutter | 4 | `[1,3,4]` | `[1,3,4]` 3★ | `[1,3,4]` 3★ | `[1,2,2]` READY | `[1,2,3]` READY | 2/4 |
| 138 Quality Hold | 3 | `[1,2,3]` | `[1,2,3]` 3★ | `[1,2,3]` 3★ | `[1,2,3]` 3★ | `[1,2,3]` 3★ | 4/4 |
| 139 Split Spread | 4 | `[3,5]` | `[3,5]` 3★ | `[3,4]` 3★ | `[3,5]` 3★ | `[3,5]` 3★ | 4/4 |
| 140 Closing Bell | 14 | `[4,9,12,13,14]` | `[4,8,11,12,12]` READY | `[3,6,8,9,9]` READY | `[5,7,10,11,11]` READY | `[2,5,9,10,11]` READY | 0/4 |

Quality Hold recorded no loss of protected p03 in the exact run or any translation. Split Spread opened with the authored Burst and fired an ordinary second shot in all five arms. Its +X run earned exactly the four credits required for victory. The two translated Drop Shutter READY stops fired three shots and had five rounds left. Closing Bell’s four translated runs fired all five aims and finished with 12, 9, 11, and 11 credits against quota 14. They were ready for another shot with seven rounds still available.

The observations describe the sealed aim points and stock outcomes. They leave player accuracy, the wider range of aim offsets, and the causes of the differences unmeasured.

## Closing Bell recovery from the original −30 mm X route

The highest-scoring translated Closing Bell arm had stopped at 12 of 14 credits after five shots. A separate bounded continuation re-fired the same five Normal aims and reproduced every settled credit mask. Closing Bell starts with 12 rounds and allows seven shots for three stars, leaving two shots inside that cap.

| Shot | Stock centre predictions | Fresh exact outcome |
| --- | --- | --- |
| 6 | Five candidates, two predicted 13 credits | Aim `3f1caa6a3f6b260f3e9d274b` credited p02 and stopped READY at 13 |
| 7 | Four candidates, all predicted READY at 13 | Aim `3e5f95d43f7ae122be02fd36` added no credit and stopped READY at 13 |

Beam 1 and one centre per eligible body retained the first eligible exact continuation at each depth. The search replayed one candidate at each depth. The seven-shot line finished with five rounds left, and the bounded search produced no provisional three-star finish. The observed exhaustion applies to this retained branch and its tested centres. The later exact transfer from a different Lite route is a separate full-scene line.

All actual launches, settled masks, prediction scores and private cleanup are in the archive. Offline readback checked all 1,189 pinned paths and the complete receipts. It reproduces terminal SHA-256 `38c70ad55e1b18156d7f72e3bc1577793286bac1cd4a8e7bd58a80e9ab94e548`. [Recovery search and raw receipts](candy_137_140_fixed_directions/closing-bell-minus-x-recovery.tar.gz)

### Runner-up sixth aim

A separate exact replay preserved the five −30 mm X aim words and all five settled masks, then fired the previously untested second-ranked sixth aim `3ed7a69d3f6e0af4bf469382` (big-endian float32 XYZ). The Normal shot launched at frame 581 and credited p02 at frame 627. The board returned to READY at frame 665 with 13 of 14 credits and six rounds left.

The sixth shot produced the same credited IDs as the first-ranked sixth aim. The predeclared gate required a new p09 or p10 credit at this boundary. It closed, so there were zero seventh-shot predictions or exact attempts.

The first branch allowed two depths, with at most five centre predictions and three exact checks per depth. This branch pinned the runner-up sixth aim and allowed at most one further depth, with up to four centre predictions and three exact checks. The experiment compared the settled credit masks for these two measured sixth aims.

Both native stages exited zero. Offline readback checked all 1,189 pinned paths and confirmed private scope release. The terminal SHA-256 is `e2212b932666b6eefc088ce09b8784149e29b13bd177ff0a887f8a4d4032dec2`. [Runner-up replay and raw receipts](candy_137_140_fixed_directions/closing-bell-minus-x-runner-up.tar.gz)

## Source and receipts

The exact routes are the tracked full-scene proofs below. The control for 137 uses the [integrated wider jar fixture](candy_137_jar_readability.md). The other controls reproduce the published chapter results. [Chapter integration and raw control replays](candy_second_shift_136_140.md)

- [137](../../tests/gameplay/candy_second_shift_real/solution_137.json) · [138](../../tests/gameplay/candy_second_shift_real/solution_138.json) · [139](../../tests/gameplay/candy_second_shift_real/solution_139.json) · [140](../../tests/gameplay/candy_second_shift_real/solution_140.json)

One private import and four serial board calls completed on source `cda6aee926a670b0e9ef343f2d9a0935334559ec` using Godot `4.6.stable.official.89cea1439`. The observer and its matrix were removed and all 1,189 pinned paths matched before and after the run. The temporary runtime, per-stage state, and shared native lock were released. The raw receipts retain every exact aim word, credited ID, variant, protected-loss list, tick boundary, and final stock state. The terminal SHA-256 is `296c9745b6151e1a68beac1689e3fd5b19f9cc9a630aa0b2c1f4eb44b50e8506`. The 41,118-byte archive SHA-256 is `f7551f2ecbb1bc1322bcc0cd9c75fd0fa2378828902cc1427d476ec21f909f21`.

From a fresh extraction, verify both manifests and use `$REPO` with the pinned Git object available.

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 eaedb5eff31b05cc50d161b7142f138feaa91ba9af663bf4883682185133ee38
python3 -B summarize.py receipts/terminal.json | cmp - summary.json
```

[Sealed routes and raw native receipts](candy_137_140_fixed_directions/receipts.tar.gz)
