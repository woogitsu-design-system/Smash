# Product order and the short stability endpoint on Alpine 41/9105

On seed 41, level 9105, reversing the first three product entries changed the stock short stability result in both pairs. The archived order failed at 10.36 mm. The reversed order passed at 4.71 mm, a 5.65 mm decrease at the printed precision in each pair.

The variant exchanges the first and third entries in the JSON `products` array, changing its prefix from `p01, p02, p03` to `p03, p02, p01`. The two inputs contain the same 32 product records by ID, including their authored poses, and the same level fields outside that array.

Each trial used a separate headless Godot process in the same private imported project with isolated user data. The stock strict check ran in lite mode with no shots at fixed 60 FPS on Linux with Jolt. It measured the maximum 3D displacement from authored position at the 210-tick endpoint, reported as 3.5 seconds, and applied the stock 10 mm limit alongside the other F4 checks. The measured source was `1697ad591a941a571a281c67863063f4c565f71a` with Godot `4.6.stable.official.89cea1439`.

| Pair | Run order | Archived order | Reversed order | Reversed minus archived |
| --- | --- | ---: | ---: | ---: |
| 1 | Archived, then reversed | 10.36 mm · fail | 4.71 mm · pass | −5.65 mm |
| 2 | Reversed, then archived | 10.36 mm · fail | 4.71 mm · pass | −5.65 mm |

All four trials ended at READY with zero damaged, missing or removed products. The archived-order runs flagged `p19(soda_blue)` as the stock worst-component witness.

The result covers one board, one array permutation and two short endpoint pairs. A separate pair using the same fixtures reported the same values at 1,200 ticks. The settling trajectory, contact mechanism and downstream generator gates remain unmeasured. [Extended settling follow-up](alpine_9105_product_order_long.md)

## Verify the archived results

Run these commands from the repository root to verify the checksums and recompute the pair differences from the raw logs.

```sh
(cd docs/verification/alpine_9105_product_order && sha256sum -c SHA256SUMS)
python3 -B docs/verification/alpine_9105_product_order/check.py
```

The archive records each native exit, its log, the fixed run order and the exact fixture hashes. The neutral fixture is shared with the earlier settling study. [Run ledger](alpine_9105_product_order/ledger.json) · [Frozen protocol](alpine_9105_product_order/plan.json) · [Neutral fixture](alpine_late_settle/seed_41_level_9105.json)
