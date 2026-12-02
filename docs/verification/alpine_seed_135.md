# Alpine seed 135 · camera sight and the projectile path

Stock Spread produced 20 static survivors from 3,982 base draws plus 214 proposals. The first rejection counts were F1 layout 2,956/3,982, F2 visibility 658/1,026 and F3 novelty 348/368. Eight layouts changed. The 135/9109 fixture was selected from that run. It has 25 bodies, 13 eligible products, a 10-credit goal and a target depth of seven. [Frozen stock generation, denominators and geometry](alpine_seed_135/static-receipts.tar.gz)

## The fixed lane test on 9109

Both stock strict windows passed with all 25 products undamaged and unremoved. Maximum displacement and tilt were 1.64 mm and 0.05°.

| Fresh Full arm | Aim, big-endian float32 XYZ | Measured camera target and first projectile report | Measured boundary |
| --- | --- | --- | --- |
| Rear aim on the intact board | `be29fbe73f8e147b3d23d70a` | All five camera rays selected p02. The projectile first reported p25 at +9 ticks. | p25 destroyed, then p01 fall credit. READY 2/10 with fourteen rounds. |
| Dedicated clearing shot | `bc23d70a3f7851ec3f0ccccd` | All five camera rays selected p25. The projectile first reported p25 at +9 ticks. | Only p25 scored and its collider became inactive. READY 1/10 with fourteen rounds. |

On the intact board, the live swept-sphere calculation put p25 at 146.615 ms and p02 at 181.510 ms along the same planned flight. The separate first-contact report confirms that visible p02 and first-hit p25 were different in this test.

The clearing shot left the remaining products intact. P02, p03, p05 and p06 moved beyond the 5 mm or 1° preservation limits. The largest measured change was p02 at 50.865 mm and 5.727°. The guard stopped the second arm before repeating the rear aim. The recorded pair establishes the first test's camera and projectile distinction and the clearing shot's collateral motion. The post-clear rear contact remains unmeasured. [Both exact inputs, live rays, movement and raw receipts](alpine_seed_135/9109-lane-receipts.tar.gz)

A single modeled 10 mm lowering of the clearing aim kept all five rays on p25. The unimpeded path still overlapped p02 and p03 at essentially the same times and depths. The modeled change failed the screen for a new clearing shot. [Exact rejected aim and numerical comparison](alpine_seed_135/9109-alternate-screen-rejection.tar.gz)

## The opening cue in the Mobile renderer on Linux

The uncropped 540×960 Forward Mobile frame shows p25's foreground strawberry jar covering part of p02's lower-right outline. The cola bottle's neck, shoulder and left label remain visible. The stock HUD shows 0/10 and fifteen Normal rounds at READY. No shot was fired, and the checked HUD controls stayed within their bounds. The single frame recorded 44 visible draw calls.

Projected collider footprints overlap across 25.65% of p02's area, with p25 about 0.482 m closer to the camera. The two values describe the stock collider projection, separately from the visible outline in the PNG. The capture used software Vulkan under Linux Xvfb. [Uncropped stock PNG, camera and raw renderer receipts](alpine_seed_135/9109-mobile-opening-receipts.tar.gz)

## Matched clearing test with p25 210 mm forward

The unindexed 9242 fixture moves p25 210 mm toward the camera. The two fresh strict 210/1200 checks passed at 1.64 mm maximum displacement and 0.05° maximum tilt, with zero credits or damage. The matched Full run used fresh intact and clearing worlds for each fixture. After accounting for the authored move, the largest opening pose residual across the 25 bodies was under 0.001 mm and 0.001°. [Frozen inputs, measured comparison and raw receipts](alpine_seed_135/9242-forward-p25-receipts.tar.gz)

| Fixed stock Normal aim (big-endian float32 XYZ) | Original 9109 | Forward p25 9242 |
| --- | --- | --- |
| Intact B `be29fbe73f8e147b3d23d70a` | Five optical rays on p02, projectile first reported p25 at +9 ticks. READY 2/10 with `[p01, p25]`. | Five optical rays on p02, projectile first reported p25 at +9 ticks. READY 2/10 with `[p08, p25]`. |
| Clear A `bc23d70a3f7851ec3f0ccccd` | Projectile first reported p25 at +9 ticks. READY 1/10 with only p25 credited and its collider absent. | Projectile first reported p25 at +8 ticks. READY 1/10 with only p25 credited and its collider absent. |

Each aim produced the same measured launch origin and velocity across fixtures. The survivor gate closed in both A arms. The same four surviving products exceeded the 5 mm or 1° limits.

| Body | 9109 peak displacement / tilt | 9242 peak displacement / tilt |
| --- | ---: | ---: |
| p02 | 50.865 mm / 5.727° | 41.662 mm / 2.616° |
| p03 | 35.748 mm / 2.026° | 75.287 mm / 3.229° |
| p05 | 17.182 mm / 3.721° | 15.371 mm / 2.480° |
| p06 | 18.528 mm / 2.263° | 40.916 mm / 5.512° |

The original control reproduced its archived pattern. Both A arms stopped before the guarded B shot. The forward move changed the intact B credit mask, and the post-clear contact remains unmeasured.

## Later contacts during the clearing shot

Two fresh Full worlds replayed only the exact A word `bc23d70a3f7851ec3f0ccccd` at fixed 60 FPS. Both reproduced p25 as the first product and sole credit, plus the same four preservation failures. The source and authenticated strict windows match the forward-jar comparison. [Projectile and product contact trace](alpine_seed_135/9242-clearing-contact-trace.tar.gz)

| Relative event | Original 9109 | Forward p25 9242 |
| --- | ---: | ---: |
| p25 first report and sole destruction credit | +9 | +8 |
| Projectile reported entering the platform | +13 | +12 |
| Reciprocal ball and p02 entry callbacks, and p02’s first preservation crossing | +24 | +28 |
| Reciprocal ball and p03 entry callbacks, and p03’s first preservation crossing | +25 | +28 |
| First preservation crossings for p05 and p06 | +25 and +26 | +29 and +28 |

Nearby projectile positions and impact reports corroborated the p02 and p03 entries. Both forward entries share a physics tick. P05 and p06 crossed their limits with no recorded projectile entry. Their motion path remains unresolved. The stock monitor caps stayed at 4 and 24, and none of the sampled frames reached its cap. The import and observer both exited zero. The archive preserves the observer, native stdout, typed readback and cleanup.

## Offline readback from a checkout

From a fresh outer lane archive extraction, verify `sha256sum -c SHA256SUMS` and unpack the embedded `frozen-tape.tar.gz` so its runner is available at `frozen/run.py`. The frozen runner records the original machine's checkout path. This verified readback supplies a local checkout containing the pinned Git object without editing the sealed runner.

```sh
sha256sum -c SHA256SUMS
mkdir -p frozen
tar -xzf frozen-tape.tar.gz -C frozen
ss_checkout=/path/to/checkout
python3 -B - frozen/run.py "$ss_checkout" readback \
  --manifest-sha256 c21773b6c9abf93411bf17eda1e63f4e9821bdc4c2ebaf77c18715c61e24de0a \
  --receipts receipts > reproduced.json <<'PY'
from pathlib import Path
import runpy
import sys

entry, repo, *argv = sys.argv[1:]
sys.path.insert(0, str(Path(entry).resolve().parent))
reader = runpy.run_path(entry)['main']
reader.__globals__['REPO'] = Path(repo).resolve()
sys.argv = [entry, *argv]
raise SystemExit(reader())
PY
cmp READBACK.json reproduced.json
```

### Mobile portrait readback

The portable helper supplies a local Git checkout to both the portrait reader and its nested Full replay reader. It uses the frozen toolchain's recorded paths. Run it from a fresh outer portrait archive extraction. [Portable portrait helper](alpine_seed_135/read_mobile_portrait.py)

```sh
sha256sum -c SHA256SUMS
mkdir -p frozen
tar -xzf frozen-tape.tar.gz -C frozen --strip-components=1
ss_checkout=/path/to/checkout
ss_reader=/path/to/read_mobile_portrait.py
python3 -B "$ss_reader" frozen/run.py "$ss_checkout" \
  --manifest-sha256 a2ad921677b51e0d5ffdc1c0a3f7fbeb238052cdfaf3c50c52d7fab0ccdea2a0 \
  --receipts receipts > reproduced.json
cmp READBACK.json reproduced.json
```

### Matched 9242 readback

The matched archive contains `tape/run.py`, raw receipts and `readback.json`. Run from its extraction root with the pinned stock source `670294adc917263b6487bddbe6a6edbd2f3a7b45` available in the checkout.

```sh
sha256sum -c SHA256SUMS
ss_checkout=/path/to/checkout
python3 -B tape/run.py readback --repo "$ss_checkout" --receipts receipts \
  --manifest-sha256 ef117b4a911bb9a77a5c6cb464a69c2b2215abe9452af0723d8b0caf1ca32d71 \
  > reproduced.json
cmp readback.json reproduced.json
```

### Clearing contact trace readback

Run from the trace archive’s extraction with the pinned stock source `670294adc917263b6487bddbe6a6edbd2f3a7b45` available.

```sh
sha256sum -c SHA256SUMS
ss_checkout=/path/to/checkout
python3 -B tape/run.py readback --repo "$ss_checkout" --receipts receipts \
  --manifest-sha256 87f5eb44feb2e39e877a015efd4c328792851471519690472000078be8dacb55 \
  > reproduced.json
cmp readback.json reproduced.json
```
