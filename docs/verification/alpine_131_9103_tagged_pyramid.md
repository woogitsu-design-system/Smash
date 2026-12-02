# The tagged seed 131 pyramid crossed quota in two shots

Stock spread seed 131, level 9103 passed both F4 stability windows. Its one independent stock profile reached `[3,5,6]` in 294 simulations. The authored and calibrated quotas were both five. The stock run sampled its last available row at depth three for calibration. An opening maximum of three passed F5 at 60% of quota. The first quota crossing was on shot two, before the F6 window of 4–6.

## Authored separation hypothesis

This untouched `remove_tagged` fixture was the first qualifying slot under the static selection rule. It has 29 products and six effective tagged targets in four authored support groups, ignoring the shared deck. One group holds three targets `{p01,p05,p06}`. The other three hold one target each, `{p02}`, `{p07}`, `{p08}`. The prediction was that this separation would move the stock first crossing into depths 4–6. The observed crossing at two disproved that prediction. The authored support graph cannot establish live contacts, load transfer or per-shot credit events.

This prospect follows the earlier [128–130 contrast](alpine_129_9106_pyramid.md), which selected an ice-goal fixture using a different structural rule. It also differs from the [independent 123/9106 C profile](alpine_123_9106_p26_screen.md). C moved a noncounting crate and reached quota five in two shots with a new pair after the inherited fixed pair gave `[2,3]`. The seed 131 prospect uses a new generated layout and a tagged goal with no geometry amendment.

## Strict F4 settle receipts

Both stock windows finished READY with all 29 products and zero removal or damage. The native source was `fa4aa09d4d235b2117c5f95274aa715723d46b7e`, with Godot `4.6.stable.official.89cea1439` at fixed 60 FPS.

| Strict window | Max displacement | Max horizontal / vertical move | Max tilt | Native log SHA-256 |
| --- | ---: | ---: | ---: | --- |
| 210 ticks / 3.5 s | 2.23 mm | 2.2 / 0.4 mm | 0.07° | `2c73af0e42b7739ebd87da50ae57f05dcc4175889a65559036358295fb7f138a` |
| 1,200 ticks / 20.0 s | 2.23 mm | 2.2 / 0.4 mm | 0.07° | `0920414138bc9459f828cadc7e2a295eb02bf3c1bc9b3a27f59313e9d406624c` |

## Exact stock witnesses

Each row preserves the complete native witness in big-endian float32 XYZ words. The independent stock profile used a six-shot horizon, beam two and three offsets. The stock profile override required all six counted products.

| Stock depth | Score | Exact same-row float32 words | Effective targets absent from the survivor row |
| --- | ---: | --- | --- |
| 1 | 3 | `be9474623f846793bee66ab2` | p05, p06, p07 |
| 2 | 5 | `3de17f973f846696bee65f17`, `bdd855163f7594c8bf644691` | p01, p02, p05, p06, p08 |
| 3 | 6 | `3de17f973f846696bee65f17`, `bdd855163f7594c8bf644691`, `3f12625f3f846a7e3f0db06b` | All six |

The depth-one optimum uses a different opening from both deeper rows. Its absent targets span two authored groups. Depth two is the quota-five witness, with p07 remaining. Depth three appends one aim and wins the six-target override.

## Fixed replay of the depth-two stock row

The exact seed 131 pair reproduced `[3,5]` using two Normal shots in a fresh Lite scene. The authored quota of five was first reached on shot two when p02 received credit at frame 410. The run stopped READY at frame 438 with p01, p02, p05, p06 and p08 credited, p07 still live and four simulation rounds left. The stock replay override requires all six tagged products, so this endpoint corresponds to the five-credit stock row.

| Shot | Exact big-endian float32 XYZ words | Launch and first reported product | New credits in tracker order | Authored groups credited |
| --- | --- | --- | --- | --- |
| 1 | `3de17f973f846696bee65f17` | Launch f24, red jam jar p08 f33 | p08 f33, p05 f184, p06 f185 | Deck p08 and left tower |
| 2 | `bdd855163f7594c8bf644691` | Launch f227, ice pillar p03 f237 | p01 f303, p02 f410 | Left tower and deck p02 |

Shot one met the predeclared concentration threshold of at least three new credits across at least two authored support groups. Shot two spanned two groups with two new credits. The opening mask was `{p05,p06,p08}`, distinct from the independent depth-one maximizer’s `{p05,p06,p07}`.

On the first shot, the observer reported later projectile contacts with p01 at frame 41 and p09 at frame 53. Sampled movement thresholds on the left tower occurred at p01 f41, p06 f59, p05 f64, p04 f71 and p03 f86. On the second shot p03 first reported contact and met its motion threshold at f237, followed by p02’s motion threshold at f242 and p01’s at f245. The measured timings describe reported contacts and sampled poses for this exact route. The authored support groups serve as the grouping for credits.

The tape authenticated both prior strict windows and ran one private import and one fixed observer. Offline readback checked all raw receipt hashes, removed overlays, released scope and 1,179 pinned paths before and after the replay. The native log SHA-256 is `8174843c02c255af12d41911b486285cb802fbd340a72386332043f81fd75d06`, and the terminal SHA-256 is `89a8a1d81decbec08d466d3c4d5f65baeae82628bff07cdfcf0f277e24f158ad`. [Fixed replay archive and offline readback](alpine_131_9103_tagged_pyramid/stock-pair-receipts.tar.gz)

## Evidence and readback

The exact fixture SHA-256 is `cf71d69e696f44b38b954a90fdc8ab314b05af0c6442bd1d4069a320ff979210`. The native profile log SHA-256 is `d9bc9d1991e97349724fc711afaef63e8bfea4a3d2aaa8189d46c9d686d57449`. The terminal SHA-256 `fd4d6c06374127ca0498b7e371e752e8ab4db88767bd1363ddba36b7de7e2100` records the one import, two settles, one profile, all raw hashes and cleanup. The wrapper removed its overlay, reverified all 1,179 pinned paths and released the isolated project. The exact 43,209-byte archive SHA-256 is `99dc62b6d13ad002f23e5c95028963f72ad0c6a69705d17281ae32550615c1af`.

From a fresh extraction, verify both manifests and use `$REPO` with the pinned Git object and merged PR40 diagnostic available.

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 469e8e02f2c7d4b30e78fa5b77747bc7ac5836a40bfec840e4c2041dd9ce5277
python3 -B check_pr40.py "$REPO" | cmp - pr40.json
```

[Sealed profile and raw receipts](alpine_131_9103_tagged_pyramid/receipts.tar.gz)
