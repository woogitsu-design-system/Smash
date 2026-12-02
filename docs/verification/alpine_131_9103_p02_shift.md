# The 131/9103 can shift retained the fixed fifth credit

Moving tagged deck leaf p02 by +150 mm in X preserved `[3,5]` and the final five credited products on the exact pair. It changed the order of the second-shot credits. The original credited p01 then p02. The shifted fixture credited p02 then p01, moving the observed fifth credit 107 frames earlier. The qualified result, `measured_candidate_p02_credit_retained`, falsified the prediction that p02 would remain live and uncredited. [Original stock and fixed baseline, PR #45](alpine_131_9103_tagged_pyramid.md#fixed-replay-of-the-depth-two-stock-row)

The stock emitter moved p02 from `(0.50, 1.0345, −0.10)` to `(0.65, 1.0345, −0.10)` m. Its authored support graph and six effective tagged products matched baseline. Both candidate strict settles passed at 210 and 1,200 ticks with 29 objects, 2.23 mm maximum displacement, 0.07° maximum tilt, zero removal or damage, and READY. Both strict native logs and the fresh exact baseline raw replay matched their archived counterpart bytes.

| Fixed observation | Baseline | Shifted p02 |
| --- | --- | --- |
| Shot-one first reported product | p08 f33 | p08 f33 |
| Shot-one credits | p08 f33, p05 f184, p06 f185 | p08 f33, p05 f184, p06 f185 |
| First READY and shot-two launch | f227 | f227 |
| Shot-two first reported product | p03 f237 | p03 f237 |
| Shot-two credits | p01 f303, p02 f410 | p02 f293, p01 f303 |
| Initial sampled p02 motion threshold on shot two | f242, 51.0 mm, 7.060° tilt | f244, 35.3 mm, 0.391° tilt |
| Five-credit event | p02 f410 | p01 f303 |
| Final READY, four rounds left | f438, `[3,5]` | f402, `[3,5]` |

Both arms fired normal balls at the exact big-endian float32 XYZ words `3de17f973f846696bee65f17` and `bdd855163f7594c8bf644691` under the six-target Lite override. The reported first-contact coordinates matched on both shots. p02 held its respective authored X through the first READY and was marked gone at final READY. No projectile contact with p02 was reported, and its credit marked destruction false in both arms. These observations measure motion and tracker timing. They leave the contact and force path unmeasured. An independent stock profile for the shifted fixture remains unmeasured.

## Evidence and readback

The candidate fixture SHA-256 is `a111a1dce0c14ef77f74c80e21694c79631c87adcbac4e369af6f8b71a897521`. The final terminal SHA-256 is `8948d7be9013f6f0684b7c1d9a8faa2bc829a15bc3cc294da975791dc86a4cf0`. The shifted raw replay SHA-256 is `430bd17b37603ee793cc67758d2be231b940b619975ccaf3dc52052bdba05595`. The exact 517,643-byte receipt archive SHA-256 is `c2bdad60f08afa1a80dc15692f6bf18867dd265196dafdbc91315dccaff21f51`.

The archive folds in the original executable freeze with both exact fixtures, the canonical candidate recipe, the sealed plan and prior raw references. The only native sequence was one import, two candidate settles and two fresh fixed replays. The wrapper removed the overlays, reverified all 1,179 pinned paths and released the isolated project and native lock.

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 6a2bf357385713f0404aba5993572ddc90ec234d173a3ca6faf371784c2adb0c
```

[Sealed measurement and raw receipts](alpine_131_9103_p02_shift/receipts.tar.gz)
