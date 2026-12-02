# Freight Dividend 9119 — turntable and unsupported cargo

Destroying the shared crate with one owned Heavy left both red cans suspended in the zero-turn control. With the sole added level setting `platform.turn_step_degrees=45`, the stock turn carried the same unsupported cans and both began falling on the physics tick after READY. Both settled on the deck about 420 mm lower. The removal tracker stayed at `0/3` in both arms. One shot was fired per arm.

## Matched comparison

The private Alpine fixture used full Gameplay with the HUD disabled, matching the prior passive Heavy replay. Each fresh stock profile bought an owned Heavy and had 150 coins after purchase, no upgrades and no other boosters. Both arms launched the stock 1.35 kg Heavy through `fire_at` at the archived BE xyz words `be6b851f3f8147aebecccccd`. Both first reports named `p01` exactly 13 physics frames after launch at the identical world point `(-0.211600214, 0.996313930, -0.200002044)` m. Its destruction and tree exit occurred at the same reported contact frame in each arm. Heavy was consumed once in each arm. There was no authored grant. [Prior passive Heavy replay](alpine_9119_freight_dividend_passive.md) · [Prior Heavy comparison](alpine_9119_freight_dividend.md)

| Observation | Zero-turn control | +45° variant |
| --- | --- | --- |
| Launch, first p01 report, destruction, tree exit | f25, f38, f38, f38 | f362, f375, f375, f375 |
| Shot verdict | READY f98 | TURNING f435, READY f466 |
| Cargo at READY | p05/p06 asleep and unfrozen at Y≈1.4545 m | p05/p06 asleep and unfrozen at Y≈1.4545 m |
| READY +1 | Both asleep, Y unchanged | Both awake, downward velocity −0.163333 m/s, Y≈1.4518 m |
| READY +30 | Y≈1.4545 m | Y≈1.0485 m for both |
| READY +120 and +240 | Both asleep and suspended, zero measured vertical drift | Both asleep at rest, Y≈1.0345 m |
| Goal tracker and shots left at +240 | `0/3`, no credit IDs or callbacks, 6 left | `0/3`, no credit IDs or callbacks, 6 left |

The turn carried `p02`–`p06` and recorded frozen, collision-disabled cargo at +24.7467° on f451. It restored collision layer/mask at READY. The released cargo positions matched the predicted +45° rigid pose within the 3 mm and 1° gates. At release p05 was at `(-0.770748, 1.454498, +0.035353)` m and p06 at `(-0.332340, 1.454497, -0.445482)` m. Maximum downward delta was 419.998 mm for p05 and 419.997 mm for p06. The movement qualifies under the predeclared awake/downward and persistence gates. This experiment used the stock turn behavior as a separate comparator to the earlier debug wake. [Explicit debug wake](alpine_9119_freight_dividend_wake.md)

The exact +45° fixture passed strict 210 and 1,200 physics frames, each with six live products, `READY`, zero removed/damaged and reported maximum displacement 0.01 mm. The measurement supports this fixed opener and its stock turn/release outcome. The first awake sample records the released pose and velocity at that physics tick.

## Receipts

Runtime `a034312146cf6f7200a3046a23a3b41a0d59d1d1`, tree `77760346d8d725c52b4b918f03e849f17d6d0a03`. Variant fixture SHA-256 `751829c26e5c8853756787c600ed140aae744b68e71066befa347828d7e65fc7`. One import, two strict checks and the observer returned exit `0`. Import logged eight OBJ warnings `Ambient light for material 'toy' is ignored in PBR`. The observer emitted no warnings or errors. All 1,189 runtime entries verified before and after, all overlays were absent after cleanup, and the private runtime and native lock were released. Terminal SHA-256 `e7f31ee97ad904d676756cfdbb4f47241133c68db2881110c05d31899f9f593a`. [Portable raw receipts and runner](alpine_9119_freight_dividend_turn45/receipts.tar.gz)

Archive SHA-256 `0fd502d69edb8554fc9a8ce5e01abe51b99b191cfa3603ff75dfc2a493ee77ab`. After extraction check `sha256sum -c SHA256SUMS`, then run `python3 -B runner/run.py readback --manifest-sha256 080ad499679e2d1f27fb4c3d507301707b55dad366859f4548c3b6a3080e3fcd --repo /path/to/SnackSmash --receipt receipts`.
