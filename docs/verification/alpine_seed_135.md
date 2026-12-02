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
