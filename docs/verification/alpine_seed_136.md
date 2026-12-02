# Alpine seed 136 · mirrored support openings

Stock Spread produced 20 static survivors from 2,752 base draws. The first rejection counts were F1 layout 2,083/2,752, F2 visibility 403/669 and F3 novelty 246/266. Spread made 331 proposals across nine slots and changed three layouts. The selected 136/9115 fixture has a tagged six-credit goal with seven eligible products. Two mirrored unscored bottle supports carry a two-jar branch on the left and a one-jar branch on the right. [Stock generation, exact fixture and static lane calculations](alpine_seed_136/static-receipts.tar.gz)

## The measured Full openings

Both stock strict windows passed on all 23 bodies. The maximum measured displacement was 1.13 mm and the maximum tilt was 0.06°. All products remained undamaged and unremoved before either shot. Five stock rays and the live flight guard passed for each fixed word.

| Fresh arm | Exact Normal aim, big-endian float32 XYZ | First reported support | Later projectile entries on targeted jars | First READY and passive endpoint |
| --- | --- | --- | --- | --- |
| Left | `becccccd3fc147ae3d23d70a` | p03 at +12 ticks | p05 at +14 and +41 | 1/6 after p20 destruction at +123, still 1/6 after 240 ticks |
| Right | `3ecccccd3fc147ae3d23d70a` | p04 at +12 ticks | p06 at +14 and +49 | 0/6, still 0/6 after 240 ticks |

Each support registered a break request and was physically absent at the first READY. P05, p06 and p07 remained live and undamaged at both first READY boundaries. Both worlds had thirteen rounds left. The intended scoring masks were p05 and p07 on the left and p06 on the right. Both measured masks diverged. The observer waited 240 ticks after READY in each world without another shot or a forced wake, with no new credit. [Exact inputs, separate support and tracker events, and passive watches](alpine_seed_136/9115-mirrored-support-receipts.tar.gz)

## Lower resting positions after support removal

On the left, p05 and p07 fell 619.968 mm and 620.073 mm. On the right, p06 fell 619.955 mm. All three jars in both worlds were asleep at the first READY. Each jar's full recorded state remained identical through all 240 passive samples.

Reconstructing collider geometry from the measured poses puts the affected jar bottoms within 0.12 mm of their nearest candidate top surfaces. On the left those surfaces are p01 under p05 and p05 under p07. On the right p02 lies under p06. The geometry is consistent with the new resting arrangement. [Reproducible calculation from the native pose archive](alpine_seed_136/9115-passive-support-model.tar.gz)

## Stock contact monitor on the left route

A separate Full run used the same left aim and authenticated the original strict windows. The frame-24 launch reproduced the recorded opening poses, first contact, READY poses and passive endpoint. The shot reported p03 first at frame 36 and credited only p20 at frame 147. READY returned at frame 164 with 1/6 and thirteen rounds. The score remained 1/6 at frame 404.

| Queried body and peer | Before launch | Through READY | 240 passive ticks |
| --- | --- | --- | --- |
| p05 for p01 | p01 unlisted. p03 and p07 listed. | p01 first listed at frame 64 and remained listed through frame 164. | Listed on 240/240 available samples. |
| p07 for p05 | p05 listed. | p05 listed at every available sample, including READY. | Listed on 240/240 available samples. |

These peer identities corroborate the two left-side resting pairs calculated from the poses. The already-enabled stock `get_colliding_bodies()` monitor can retain associations while bodies sleep. Frame 64 marks the first sampled p01 return for p05. The observer made read-only queries through the passive watch. The import and observer both exited zero. The archive retains the shutdown diagnostics, observer log, exact tape and offline readback. [Left-side monitor evidence](alpine_seed_136/9115-left-support-associations.tar.gz)

## Offline readback of the measured pair

From a fresh outer extraction, use a checkout containing the pinned Git object and unpack the embedded tape.

```sh
sha256sum -c SHA256SUMS
mkdir -p frozen
tar -xzf frozen-tape.tar.gz -C frozen --strip-components=1
ss_checkout=/path/to/checkout
python3 -B frozen/run.py readback --repo "$ss_checkout" \
  --manifest-sha256 ab210991ffc56211647d0ece418807acf94aea8f54416724a5e8d8a9a665541d \
  --receipts receipts > reproduced.json
cmp READBACK.json reproduced.json
```
