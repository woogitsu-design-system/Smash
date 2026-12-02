# The seed 132 percentage-goal deck crossed calibrated quota in three shots

The untouched percentage-goal deck passed both F4 stability windows. Its one stock profile reached `[8,11,13,14]` in 269 simulations. The authored 75% goal corresponds to 11 of 14 and first crossed on shot two. The calibration sampled depth four, the deepest available row, and computed quota 13 after leaving one target of slack. Its first crossing was shot three. The first-shot maximum of eight passed F5 at 61.54% of 13. The calibrated crossing failed the 6–8-shot F6 window.

The static selection used the lowest qualifying stock `spread` slot in seed 132. It has 26 products and 14 effective targets in authored groups of six, six, one and one. F1–F3 passed with 54.67% minimum projected target visibility. The archive retains the exact recipe, preselection, opening geometry and deduplication against 80 stock fixtures from seeds 128–131. The percentage goal distinguishes this study from the [seed 131 tagged pyramid](alpine_131_9103_tagged_pyramid.md).

| Strict window | Max displacement | Horizontal / vertical move | Max tilt | Condition |
| --- | ---: | ---: | ---: | --- |
| 210 ticks | 6.61 mm | 6.5 / 1.1 mm | 0.18° | READY, 26 objects, none removed or damaged |
| 1,200 ticks | 6.61 mm | 6.5 / 1.1 mm | 0.18° | READY, 26 objects, none removed or damaged |

| Stock depth | Actual fired | Credits | Complete exact big-endian XYZ witness |
| --- | ---: | ---: | --- |
| 1 | 1 | 8 | `bf199d133f8e1340bf0f5d8e` |
| 2 | 2 | 11 | `bf199d133f8e1340bf0f5d8e`, `3ef329623f9920a9be75309b` |
| 3 | 3 | 13 | `bf199d133f8e1340bf0f5d8e`, `3ef329623f9920a9be75309b`, `be9c5e6a3f8e12efbf660d8b` |
| 4 | 4 | 14 | `bf199d133f8e1340bf0f5d8e`, `3ef329623f9920a9be75309b`, `3e55281a3f8e11c6bf20d847`, `3e0abd453f7ff93bbe7ca255` |

The depth-two and depth-three rows share their first two exact aims. The four-shot winner uses a different third aim. The stock override required all 14 targets. The authored-crossing row leaves p01, p02 and p07 on the table. The calibrated-crossing row leaves p02. The eight absent targets in the one-shot row span three authored support groups. The stock opening aim matches neither modeled p11 nor p12 center aim. The result falsifies the proposed crossing at depths 6–8. The survivor rows and totals describe this profile.

The exact fixture SHA-256 is `4210e3ced35fea05f466601c8613227c6f5429f43bf1b70f9959f58d8657760c`. The terminal `05473d997904337783b0dffaa20b707ba188c7e87adf9ecb6aad222c95361c8f` records all four sealed processes and raw hashes. Stock log SHA-256 `f874774c3b9179a2ff46ebf8e75d10bc5ec5c02d456fecc28411e684db965c4c`. Cleanup reverified 1,179 paths, removed the overlay, and released all private state and the native lock. The tape performed one import, two strict checks and one profile. No retry, fallback, full solve or phone run occurred.

The 50,714-byte archive SHA-256 is `644ea9008af83f76cfda9dcc9bb4e72166565e9f33ba31817b0bb9e4906104bf`. The 210- and 1,200-tick raw settle SHA-256 digests are `43553cbc55019f34e2a8ecbcf2dee50d470b331f87d29645665e5f5747c61312` and `70f53a194de2da57b38a0646aa8cb105d6ce325e222720ee45da336058c5c1cd`.

## Fixed replay of the exact calibrated crossing row

One fresh Lite replay of the exact depth-three words reproduced `[8,11,13]` and all three stock masks. All three shots fired Normal. The run ended READY at frame 593 with five rounds left and p02 alive as the sole uncredited product under the 14-target override.

| Shot | Launch | First reported product | Tracker credits in order | Next READY | Credits by authored group L/R/p13/p14 |
| --- | ---: | --- | --- | ---: | --- |
| 1 | f24 | p13 apple can, f34 | p13 f74, p04 f89, p09 f127, p03 f131, p11 f142, p12 f211, p10 f214, p08 f270 | f276 | `(3,4,1,0)` |
| 2 | f276 | p14 red jam, f285 | p14 f384, p05 f414, p06 f414 | f429 | `(1,1,0,1)` |
| 3 | f429 | p07 milk carton, f437 | p01 f485, p07 f501 | f593 | `(2,0,0,0)` |

Shot two crossed authored quota 11 at the p06 event, 138 frames after launch. p05 and p06 credited in the same frame and their order comes from the tracker callbacks. Shot three crossed calibrated quota 13 at the p07 event, 72 frames after launch. All 13 credit events marked destruction false.

The first aim was near authored uncounted p15. The first reported projectile contact was foreground p13, and the same shot reported further contacts in both tower groups. The second shot reported p14 followed by p06 and credited p05 without a projectile report for that ID. The third shot credited only the left group. These batches reproduce the proposed group pattern. They leave the body-to-body contacts and force transfer unresolved.

The separate tape reused both exact strict receipts and performed one private import and one fixed replay. Cleanup removed the overlays, reverified all 1,179 pinned paths and released the isolated project and native lock. The fixed terminal SHA-256 is `cf930d7f14393ec6e0d0110b2f3418f207e6ffe3422ca00ce89ab3091a3c7ff0`. Raw replay SHA-256 is `688bf2e622a6100bbb44174ceffd079bd8b8daf102e127eba0af3f7ad9626e7e`. The 300,923-byte archive SHA-256 is `403b5bddad29f86b89c98482ae227f1f82f007b69d7202da49011dd9f18c6a12`.

Extract the archive and use `sha256sum -c SHA256SUMS`. Extract `freeze.tar.gz` into `tape` and run `sha256sum -c SHA256SUMS` there as well. Then run offline readback from the outer extraction.

```sh
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 69913af2ff5f5a6653e8dd4ac449fc4c43b597c98d2e9226f6019a7ca7e61e64
```

[Fixed three-shot replay and raw receipts](alpine_132_9109_percent_deck/fixed-three-receipts.tar.gz)

## Fixed opening after shifting p13 left

Shifting only p13 by −37 mm in X changed the fixed first shot from eight credits to four. p13 remained the first reported product. The shifted run retained the same three left-group credits and p13 itself. None of the four right-group credits from baseline repeated. Left/right/p13/p14 group totals were `(3,4,1,0)` and `(3,0,1,0)`.

The single Normal aim was `bf199d133f8e1340bf0f5d8e` in big-endian float32 XYZ. Both worlds fired at frame 24 with the original 14-target, eight-round Lite override. The fresh baseline repeated the prior measured first-shot score, mask, READY frame and exact reported first-contact position. Both arms stopped READY with seven rounds left.

| Fixed observation | Baseline | Shifted p13 |
| --- | --- | --- |
| Observed p13 X at launch | −0.670000 m | −0.707000 m |
| First reported product | p13 f34 | p13 f35 |
| First-contact position XYZ (m) | −0.533314, 1.065860, 0.611745 | −0.557000, 1.071208, 0.549799 |
| Tracker credits in order | p13 f74, p04 f89, p09 f127, p03 f131, p11 f142, p12 f211, p10 f214, p08 f270 | p13 f93, p03 f113, p09 f119, p11 f145 |
| Final READY | f276, eight credits | f177, four credits |

The baseline projectile also reported contacts with p01, p03, p04, p06, p18 and p02. The shifted projectile reported p01, p03, p05 and p07 after the p13 body-entered event, including p01 in the same frame as the first-contact report. The shifted trace did not report a projectile contact with a right-group body. These logs record event order and opening sensitivity. They leave body-to-body contacts and force transfer unresolved. Later shots on this fixed literal route remain unmeasured.

Both candidate strict windows passed with 26 products, 6.61 mm maximum displacement, 0.18° maximum tilt, zero removal or damage, and READY. Candidate fixture SHA-256 `5ac4e3e4cd863aba8f01b427d20908477fed9b072482d41e23f03fbc49a672d9`. The sequence was one import, two candidate settles, one fresh baseline opening and one fresh candidate opening. Cleanup removed the observer and fixture, reverified all 1,179 paths, and released private state and the native lock. The terminal SHA-256 is `a7f0e3cf1077a7f01bf45e173cea3736fe173664835f12b7008f739891a195bf`. Shifted raw replay SHA-256 is `6b225f0b52815927a0ceaced9dbb5190fcaa785f5d2dc42180f50b1981020c37`. No retry or additional shot ran.

The 574,402-byte archive SHA-256 is `7ccbfb6fb4bca7c6916028fe1f744fa1dc650d728d7cb62f28dfc43079f083f3`. It retains the static sweep and canonical fixture alongside both measured raw arms.

### Opening replay readback

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 65e6c61864496046916d9eb0f67e7495e8087564fb57e86336827daef4301053
```

[Fixed opening comparison and raw receipts](alpine_132_9109_percent_deck/p13-opening-receipts.tar.gz)

## Independent stock profile after shifting p13 left

The shifted candidate’s one stock profile reached `[7,10,12,14]` in 311 simulations. The authored 75% goal of 11 first crossed at depth three with 12 credits. Calibrated quota stayed at 13, using the deepest available row at depth four. It first crossed at depth four with all 14 credits. The seven-credit opening passed F5 and the four-shot calibrated crossing failed the 6–8-shot F6 window.

| Independent stock input | Credits by sampled depth | Simulations | Authored 11 crossing | Calibrated 13 crossing | F5 / F6 |
| --- | --- | ---: | ---: | ---: | --- |
| Original | `[8,11,13,14]` | 269 | 2 | 3 | Pass / reject |
| p13 X−37 mm | `[7,10,12,14]` | 311 | 3 | 4 | Pass / reject |

The earlier identical-aim comparison measured eight first-shot credits on baseline and four on the shifted fixture. The shifted stock run found an opening with seven credits using a different exact X aim, about 90.02 mm left of the earlier word, with identical Y and Z. The shifted depth-one survivor row had absent counted targets p04, p06, p07, p09, p11, p12 and p13. The sampled crossing was one shot later under each threshold. The fixed replay below records the first product contact for that aim.

| Shifted threshold | Actual shots fired | Credits | Complete exact big-endian XYZ witness | Remaining counted products |
| --- | ---: | ---: | --- | --- |
| Authored 11 | 3 | 12 | `bf30a8823f8e1340bf0f5d8e`, `3d8a7dd43f8e11a7bf3cf2c2`, `3d0ee8f83f92b9dcbe8fdf61` | p02, p10 |
| Calibrated 13 | 4 | 14 | `bf30a8823f8e1340bf0f5d8e`, `3d8a7dd43f8e11a7bf3cf2c2`, `3d0ee8f83f92b9dcbe8fdf61`, `3f3663d03f70a2a53f2859c7` | None |

All four shifted witness rows share the corresponding exact prefixes. The four-shot row wins the 14-target runtime override. The fixed replay verified the same route independently.

The shifted fixture SHA-256 is `5ac4e3e4cd863aba8f01b427d20908477fed9b072482d41e23f03fbc49a672d9`. The tape authenticated the two prior measured candidate strict settles and both fixed openings. Its native stages were one private import and one independent fixed-60-FPS stock profile, with horizon eight, beam two and three offsets. Cleanup verified all 1,179 pinned paths, removed the overlay and released the isolated project and shared lock. Terminal SHA-256 `ce436347f94c4ab614af3bdbeced349679921f73c51eaeef82fc0b4c54573dbe`. Raw profile log SHA-256 `bd5fe4346e1e4de6efe17cfcc6b755478125f24d1b47402bd4d4e3e014eccc77`. Both stock profile logs recorded a Jolt job-capacity warning before reporting the profile, followed by separate ObjectDB and resource diagnostics at shutdown. Both runs exited 0 with complete witnesses. No repeat, fixed replay, full benchmark or phone run occurred.

The 601,412-byte archive SHA-256 is `39142b8b7723fe6b66fb6ba6726e0581f34585a4f4699ada6ce84f5538d5013e`. It includes the earlier fixed opening and strict evidence as well as the new independent stock receipt.

### Shifted stock profile readback

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 d012f7cce092ddaac72d87640dcf23b26ed7d223429ee41705c68bfe2024fcb5
python3 -B check_pr40.py "$REPO" | cmp - pr40.json
```

[Independent shifted profile and raw receipts](alpine_132_9109_percent_deck/p13-stock-profile-receipts.tar.gz)

## Fixed replay of the shifted stock route

One independent fixed Lite replay used the shifted fixture’s own exact four Normal aims from the stock witness above. It reproduced every credited mask at the recorded boundaries, `[7,10,12,14]`, followed by victory at 14 and four rounds left from the eight-round override. The first shot’s seven credits included three from each main group and p13. The earlier shifted opening at the original aim credited three left-group products and p13. That earlier opening used a different aim on the same shifted fixture.

| Actual launch | First reported product | Newly credited products in event order | New credits (left, right, p13, p14) | Settled cumulative |
| ---: | --- | --- | --- | ---: |
| 1 | p13 apple can | p13, p04, p06, p12, p09, p11, p07 | (3, 3, 1, 0) | 7 |
| 2 | p14 red jam | p14, p05, p03 | (2, 0, 0, 1) | 10 |
| 3 | p25 ice cube | p08, p01 | (1, 1, 0, 0) | 12 |
| 4 | p10 juice carton | p10, p02 | (0, 2, 0, 0) | 14 |

Tracker event p08 on shot three (observer frame 581) crossed the authored 75% quota of 11. Tracker event p10 on shot four (observer frame 708) crossed the calibrated quota of 13. The replay used a runtime threshold of 14 to retain both crossings and the complete route. It recorded one private import and one fixed replay, reusing the prior strict 210/1,200-tick receipts. The exact shifted input continued to reject at F6 in its independent stock profile. The observation records first reported contacts and tracker event order.

The raw terminal SHA-256 is `1001b6ee5df056385ba460616101901ec8ab3c56d333dc7e00a7a4d51c12e2df` and the replay log SHA-256 is `4a7a74d0515402d1407230c96272c628a937a71c0245357e4526151f3658003c`. The runner verified 1,179 pinned paths before and after the isolated run, removed both overlays and released the private runtime and shared lock. Both processes exited 0. The replay log retains the ObjectDB warning and two resources still in use at shutdown.

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 0b8fc6d221079020db6a0d3b061bcdc8bef25926f6f1bf935ebf7906eed461e3
```

Archive SHA-256 `fc6c38cec312ec33a6a9805f24c7514d0a1455ad6c89d8f5302f07b02a83dce9`. [Fixed four-shot replay and raw receipts](alpine_132_9109_percent_deck/p13-fixed-four-receipts.tar.gz)

## Offline readback

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 f620fbccb7ba101e6b5bdc0abe2d1f2aad354fb5fd40303805cd9fc1b54b8d0e
python3 -B check_pr40.py "$REPO" | cmp - pr40.json
```

[Exact stock profile and raw receipts](alpine_132_9109_percent_deck/receipts.tar.gz)
