# Alpine seed 137 · ice fall credit and a surviving cracked crate

Stock Spread yielded 20 static survivors from 4,547 base draws and 374 added proposals, 4,921 combined. The first rejection counts were F1 layout 3,365/4,547, F2 visibility 729/1,182 and F3 novelty 433/453. Spread changed four slots. All 32 proposals for 9106 were rejected, leaving the base fixture unchanged. The selected 31-body lab has an authored two-of-three ice goal and twelve Normal rounds. The effective scoring pieces are p02, p09 and p21. The static collider model puts p21’s full corner 11.10 mm past the physical deck edge. Its stock footprint validation passed.

## No-shot stability and Full openings

Both strict no-shot windows passed on all 31 bodies with 0.95 mm maximum displacement, 0.05° maximum tilt and no damage or removals. The long strict observer also measured p21 in the same 1,200-tick world. All samples were intact and within the 10 mm gate. The independently calculated peak was about 0.0000662 mm at frame 2.

A separate Full observer used two fresh worlds with matching opening poses. All five stock rays and the early swept-ball guard qualified each exact Normal. The first projectile report identified the intended object at +9 physics ticks in both arms.

| Fresh arm | Exact Normal aim, big-endian float32 XYZ | Measured target events | First READY |
| --- | --- | --- | --- |
| Ice p21 | `3f28f5c33f8000003f0ccccd` | First report and applied dent f33. First off-platform sample f76, tracker credit f91 with `destroyed=false`, first sampled gone f92. | f178, 1/2, eleven rounds |
| Wood p23 | `bf2b851f3f7ae1483f0ccccd` | First report and applied crack f211. P23 stayed live with no tracker loss or credit. | f284, 0/2, eleven rounds |

Neither intended target had an applied destruction callback. The other eligible ice bodies p02 and p09 remained live, undamaged and uncredited in both arms. P09 moved up to 25.282 mm in the wood arm. The wood survival prevented the planned comparison of two target losses under the same goal. These observations describe the exact stock shots and their reported outcomes. The intervening collision paths, isolated material effects and F5/F6 remain unmeasured. [Exact inputs, raw events, same-world drift and replay receipts](alpine_seed_137/9106-ice-wood-receipts.tar.gz)

## Offline readback

From a fresh outer extraction, verify the archive members and unpack the embedded tape. Use a checkout containing pinned source `670294adc917263b6487bddbe6a6edbd2f3a7b45`.

```sh
sha256sum -c SHA256SUMS
mkdir -p frozen
tar -xzf frozen-tape.tar.gz -C frozen --strip-components=1
ss_checkout=/path/to/checkout
python3 -B frozen/run.py readback --repo "$ss_checkout" \
  --manifest-sha256 34efec813cf03e825a9d0859c131460bda20ac74133ffff72180292241bad7ba \
  --receipts receipts | cmp - READBACK.json
```
