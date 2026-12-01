# Extended settling on the Alpine 41/9105 product-order pair

The reordered 41/9105 fixture passed the stock strict stability check at 1,200 ticks. It measured 4.71 mm of maximum 3D displacement from authored position. The original fixture failed at 10.36 mm, giving a difference of −5.65 mm at the printed precision. The new original-order log matched its historical 1,200-tick log byte for byte.

This follow-up used the exact 32-product files from the earlier short trial. The reordered array exchanges `p01` and `p03` and preserves the product records by ID, including their authored poses. The long trial ran one pair in fixed order, original then reordered, with separate no-shot lite processes and fresh user data. The stock 10 mm rule and its other guards applied at the 20.0-second endpoint, using Linux/Jolt and Godot `4.6.stable.official.89cea1439` at fixed 60 FPS. The measured source revision was `128dea156f8db2a4bb1b3c5a25e62d11c542a608`.

| Stock endpoint | Pairs | Original order | Reordered | Reordered minus original |
| --- | ---: | ---: | ---: | ---: |
| 210 ticks · earlier study | 2 | 10.36 mm · fail | 4.71 mm · pass | −5.65 mm in each pair |
| 1,200 ticks · this follow-up | 1 | 10.36 mm · fail | 4.71 mm · pass | −5.65 mm |

All printed endpoint metrics matched those of the corresponding 210-tick arm, apart from the duration label. Both long runs reported READY with zero damaged, missing or removed products. The original order reported `p19(soda_blue)` as the stock worst-component witness.

The two durations were sampled in separate processes. Agreement at the printed endpoints leaves the settling trajectory and contact mechanism unresolved. This follow-up covers one exact fixture pair at the long endpoint. A separate stock removal profile measures the reordered fixture against F5. [Removal profile](alpine_9105_product_order_profile.md)

## Verify the archived results

Run these commands from the repository root to verify the checksums and recompute the comparison from the raw logs.

```sh
(cd docs/verification/alpine_9105_product_order_long && sha256sum -c SHA256SUMS)
python3 -B docs/verification/alpine_9105_product_order_long/check.py
```

The verifier uses the fixture hashes and raw evidence from the short study and the earlier 1,200-tick control. [Long run receipts](alpine_9105_product_order_long/terminal.json) · [Frozen protocol](alpine_9105_product_order_long/plan.json) · [Short study](alpine_9105_product_order.md) · [Earlier settling study](alpine_late_settle.md)
