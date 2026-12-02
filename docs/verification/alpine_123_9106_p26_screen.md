# Fixed 9106 replay after moving the p26 crate

The exact renewed B pair credited `[2,3]` on C and `[2,6]` in the earlier B replay. C moves only the authored X and Z coordinates of the noncounting deck crate p26, from `(0.66, 0.98, 0.55)` to `(0.09, 0.98, 0.81)` m. The 34-object roster, six counted targets and authored support graph match B. [Earlier B replay](alpine_123_9106_ground_cap_renewed_witness.md) · [Preceding p02 sweep](alpine_123_9106_ground_cap_p02_sweep.md)

One private import and both stock strict settles passed on source `fa4aa09d4d235b2117c5f95274aa715723d46b7e` and Godot `4.6.stable.official.89cea1439`. At 210 and 1,200 ticks the board was READY with 34 objects, no removal or damage, 4.12 mm maximum displacement and 0.13° maximum tilt. The replay used normal balls at fixed 60 FPS with the six-target, six-shot lite profile override.

| Shot | Exact big-endian float32 XYZ words | Launch and first reported product contact | Tracker credits in order |
| --- | --- | --- | --- |
| 1 | `be8a3d703f7fffff3f28f5c3` | Launch f24, p25 f33 | p25 f96, p01 f114 |
| 2 | `be34c2d23f7ff875bdf4b3af` | Launch f285, p26 f293 | p04 f425 |

Shot two queued on the first READY callback. The opening met both gates, first reported p25 and exact credits `{p01,p25}`. p26 had a later `body_entered` event on shot one at frame 37. By READY it had moved 43.0 mm from launch to `(0.130721, 0.980000, 0.796049)` m. The observer measured that settled configuration before the second launch. By the same boundary, p02 was about 144 mm apart between B and C. The B second aim equals the observed B p02 center there.

The second shot reported p26 as its first product and recorded a matching `body_entered` event. p26 remained live and uncredited. p02 and p05 moved without a reported projectile contact on shot two. p02 crossed 30 mm after 122 sampled frames. p05 crossed 3° tilt after 63 frames at 3.084°, compared with 36 frames at 3.155° on B. p25 was already gone at first READY. The replay stopped READY at frame 655 with `{p01,p04,p25}` and neither victory nor defeat. All recorded credit events marked destruction false. These observations compare the fixed inputs across the two layouts. The opening produced the same credits with different contact events and different settled positions, so the two second shots started from different physical states. The logs record reported projectile contacts and credited targets.

## Independent stock search

A separate C run used the same Godot build, source and stock controls as B. The tape verified the two earlier C strict windows, performed one fresh import and ran one profile. The target depth was five, with six shots in the horizon, beam width two and three offsets per body.

| Fixture | Stock removals by depth | Simulations | Computed quota and crossing depth | F5 and F6 |
| --- | --- | ---: | --- | --- |
| B | `[3,6]` | 286 | 5 at depth 2 | Pass, reject |
| C | `[2,6]` | 289 | 5 at depth 2 | Pass, reject |

C's first-depth count was within the F5 limit of 3.25. It crossed both the authored and computed quota of five at depth two, before the inclusive F6 window of 4–6. C's depth-two row extended the first-depth aim, fired both queued shots and removed all six effective targets. Its exact big-endian float32 XYZ words were `bea669cf3f7ffe8b3d241c4a` and `beb9caed3f7ff755be8429c8`. The first-depth survivor list has neither p01 nor p25. The native stock profile records a fresh search on the screened layout. The earlier `[2,3]` replay used B's different pair.

The stock archive preserves both freezes, four raw process and log files, and the terminal. The released private scope restored all 1,179 pinned paths and removed the fixture overlay. The stock terminal SHA-256 is `823dce873c88ea829a6792d97b045663af4062ebe5cc61516638d4f9fbef9c38`. [Stock profile with offline readback](alpine_123_9106_p26_screen/stock-receipts.tar.gz) · [Fixed replay of C’s own stock pair](alpine_123_9106_p26_screen_stock_pair.md)

## Evidence and readback

| File | SHA-256 |
| --- | --- |
| C fixture, nested `freeze.tar.gz` → `level_9106.json` | `6dafd7dc57519c8411b050541bf5163b80026748d7caf1c70ae4fbe8cf64ca83` |
| 210-tick strict `receipts/strict-210/native.log` | `f7c6cf8c09938ea57a6566745205ee9f830234cb40b332811962f92dbd4d7056` |
| 1,200-tick strict `receipts/strict-1200/native.log` | `264ff0ca8379a68b91660c1b8f3e3a88dcc58667c4068e50f847b7753a789719` |
| Raw `receipts/replay/native.log` | `ebd1aaf0faad3fdc72bdf56a68686ee0ddedec2db0dda556da172c32a0def3e9` |
| `receipts/terminal.json` | `c4baf8082da451694f7c093ded4a99243897acdcfa3993b29bbcc6018acce500` |
| `receipts.tar.gz` (615,633 bytes) | `d33d8ae86844d64ba40220bf4c2376e697f33c083eb4a2d4acfd6acf48fe6945` |
| `stock-receipts.tar.gz` (352,363 bytes) | `4412aede83bc7935eca656b18ce95125621652b6eee482e4738130a39a5d3abd` |

The terminal verifies all eight raw process and log hashes, overlay removal, private scope release and 1,179 pinned paths before and after the run. The raw trace retains sampled positions, quaternions, and events. From a fresh extraction, verify both manifests and run offline readback with `$REPO` set to the Git checkout containing the pinned source object.

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 9b6a5c3a2f9951014ed9de118bdd45e2e6de4448b445a5489bce66da857b8b7d
```

From a separate fresh extraction of the stock archive, use the same `$REPO` checkout.

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze/C-stock-v2.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 9a85e564c3701fc5b7df30aea62dc1f138306eab5dd44edf06a11948aeee5c6c
```

[Sealed C replay and raw receipts](alpine_123_9106_p26_screen/receipts.tar.gz) · [Measured B witness](alpine_123_9106_ground_cap_renewed_witness.md)
