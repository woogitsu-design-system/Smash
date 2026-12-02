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
