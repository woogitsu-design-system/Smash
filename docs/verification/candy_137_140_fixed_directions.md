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
