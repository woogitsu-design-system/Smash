# Alpine seed 139 / 9109 · early upper credit stopped the fixed sequence

Stock Spread produced 20 final layouts from 2,714 base draws and 218 ordinary proposals. Rejections at F1, F2 and F3 were 2,072/2,714, 414/642 and 208/228 respectively. Spread changed seven of eleven tried slots. The selected slot’s single proposal expanded the scoring supply from five to ten. Six eligible products sit in the lower tier and four in the upper tier. The eight-credit quota therefore needs at least four lower-tier and two upper-tier credits. [Static inputs, strict checks and raw Full receipts](alpine_seed_139/9109-staged-receipts.tar.gz)

Both strict stock windows passed on all 26 bodies, with 3.35 mm maximum displacement, 0.11° maximum tilt and no damage or removals. The single fresh Full board used the exact unchanged 75% goal, eight of ten eligible products and fifteen rounds.

| Fixed point | Exact binary32 XYZ, big endian | First callback relative to launch | New credit events | Measured boundary |
| --- | --- | --- | --- | --- |
| Low p01 | `bf220c4a3f7851ecbdcccccd` | p01 +12 | p01 destroyed +12 | READY +52, 1/8, 14 rounds |
| Low p04 | `3f220c4a3fcb851fbdcccccd` | p04 +13 | p04 destroyed +13, upper p25 fell +136 | READY +142, 3/8, 13 rounds |
| Upper p24 | `3e4ccccd4041eb85bee66666` | p24 +16 | p24 destroyed +16 | READY +55, 4/8, 12 rounds |
| Upper p25 | `3f19999a40389ba6bee66666` | Undispatched | Earlier fall already credited | Target liveness gate stopped the tape |

The two-shot cut had two lower credits and one upper credit. The planned lower-only cut failed. The actual upper continuation added p24 as its sole credit. The final prefix therefore had two lower and two upper credits. It remained four credits short of the authored quota, with no stock victory or stars. The fourth aim was skipped because p25 was already credited. P25 remained physically present and collidable at both later READY boundaries.

Shot two reported entry into p04, the platform and the environment deck. The projectile body-entry recorder did not report p25 or p21. At the shot-two READY boundary p25 and its ineligible support p21 were tracker-gone and still physically present. Their positions moved 2.825 m and 3.558 m respectively since the prior READY. These endpoint observations and the p25 tracker fall event leave the intermediate collision sequence unmeasured.

One stock import, both direct strict endpoints and one Full observer ran in the sealed order. All four child processes exited 0. The private overlay and runtime were removed, all 1,189 scoped stock paths matched before and after, and the native lock was released. The observer log retains ObjectDB and ten-resource diagnostics after the result. Source `47db7a4175e182a2829adb7236b97710be83f07c`. Terminal SHA-256 `2031731a7d241151342d07a771abc44363487295fd491d2181decdc7fb3e94aa`. Native observer log SHA-256 `305bb3dd6269fb14e8dd73033f14750141c5254ca0b37af36c52a98f265cafdb`.

Offline reproduction from a fresh extraction uses the exact pinned Git object and raw receipts.

```sh
sha256sum -c SHA256SUMS
mkdir frozen
tar -xf frozen-tape.tar.gz -C frozen --strip-components=1
python3 -B frozen/run.py readback --repo /path/to/checkout \
  --manifest-sha256 2cb8b0440f7f63ad8ec1baa8d605b9461d65513b03d37aaba6b22a94890d4889 \
  --receipts receipts > reproduced.json
cmp READBACK.json reproduced.json
```
