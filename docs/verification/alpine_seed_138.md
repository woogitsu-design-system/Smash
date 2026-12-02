# Alpine seed 138 · two tagged finishes after a shared opening

Stock Spread retained 20 boards from 3,234 base draws and 280 Spread proposals. Unchanged 138/9107 has 25 products, fourteen Normal rounds, and a two-credit tagged goal with three eligible products. The freestanding right can p09 opens both routes. The two finish targets are the same red jam product. The raised p03 jar stands on p01 and the foreground p08 jar stands directly on the deck. [Static generation, rejection counts and exact layout](alpine_seed_138/static-receipts.tar.gz)

## Fixed Full routes on 9107

The headless Linux test used stock Godot 4.6 `89cea1439`. Both stock no-shot strict windows passed at 210 and 1,200 ticks with all 25 products undamaged and unremoved. Maximum displacement and tilt were 5.17 mm and 0.15°. The separate fixed-60 Full observer ran two fresh worlds with HUD disabled and fired four direct stock Normal shots. [Exact inputs, native event order and raw receipts](alpine_seed_138/9107-tagged-choice-receipts.tar.gz)

| Full arm and shot | Exact big-endian float32 XYZ | First reported contact | New tracker credit | Stock boundary |
| --- | --- | --- | --- | --- |
| Raised, shot 1 | `3e6b851f3f846a7f3f0ccccd` | p09 at +9 ticks | p09 fell at +54 | READY 1/2 at +141, 13 rounds |
| Raised, shot 2 | `bf0624dd3fbc28f63d23d70a` | p03 at +12 ticks | p03 destroyed at +12 | 3★ at +202, mask `[p03, p09]`, 12 rounds |
| Ground, shot 1 | `3e6b851f3f846a7f3f0ccccd` | p09 at +9 ticks | p09 fell at +54 | READY 1/2 at +141, 13 rounds |
| Ground, shot 2 | `bf2b851f3f7851ec3f0ccccd` | p08 at +9 ticks | p08 destroyed at +9 | 3★ at +128, mask `[p08, p09]`, 12 rounds |

Both opening launches matched the exact origin and velocity words, first-contact point and relative event order. All 25 first READY body records were identical. P09 was tracker-gone and credited while its physical collider remained active. Both continuation clearance guards still included that collider.

At the raised verdict, p08 remained live, collidable, undamaged and uncredited. At the ground verdict, the spare p03 and its support p01 remained live, collidable and undamaged, and p03 was uncredited. The ground shot reported later contact with p01 at +47 ticks. At that verdict p03 and p01 were 6.03 mm and 19.54 mm from their shared READY poses. The spare observations are bounded to the respective first stock verdicts.

## Exact Full to Lite transfer

Two fresh Lite fallback worlds reused the same three literal words across the two routes. All four mode-paired shots produced identical launch vectors, first reported products and first-contact and credit ticks. Both Lite routes earned 3★ in two shots with the same credit masks and intact opposite spares at verdict. [Exact Lite receipts and paired readback](alpine_seed_138/9107-lite-transfer-receipts.tar.gz)

| Stock boundary | Lite ticks from launch | Full ticks from launch |
| --- | ---: | ---: |
| Common p09 opening, 1/2 READY | 162 | 141 |
| Raised p03 finish, 2/2 3★ | 79 | 202 |
| Ground p08 finish, 2/2 3★ | 57 | 128 |

P09 stayed physical after tracker credit in Lite as well. Its shared-opening READY position differed between the modes by 410.14 mm. On the ground route a later p01 entry came at +24 in Lite and +47 in Full. Both native Lite stages exited zero. The measured spare state belongs to the respective first verdict.

## Offline readback from a checkout

The observed archive includes the frozen runner and the original native logs. Run from a fresh extraction with stock Git commit `2bc2d64bafcff3ac5a3d1953a85fb448ad765891` available in the checkout.

```sh
sha256sum -c SHA256SUMS
mkdir frozen
tar -xf frozen-tape.tar.gz -C frozen --strip-components=1
python3 -B frozen/run.py readback --repo /path/to/checkout \
  --manifest-sha256 7cbb7abfb81c1f681f667b7c2f1261426c22af79c6f2ceeba023cd2e6571b5e5 \
  --receipts receipts > reproduced.json
cmp READBACK.json reproduced.json
```

For the Lite archive, use the same command from a separate extraction with source `47db7a4175e182a2829adb7236b97710be83f07c` available and manifest `510a62690e621f85f82265cac68e56ba85bf811e4448049be5321a6c89cf13ab`.
