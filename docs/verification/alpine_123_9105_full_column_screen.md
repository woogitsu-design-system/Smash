# The seed 123 / 9105 full-column screen failed visibility

Moving H’s complete noncounting column p13 → p16 → p19 → p22 from X/Z `(+0.50, −0.67)` to `(−0.31, +0.75)` m screened all three modeled approaches to p08. It also hid p08 in the stock visibility model. The only candidate failed F2 and stopped before native testing. The earlier sweeps covered moves of p08 alone or the p13/p16 pair. [Earlier shielding sweeps](alpine_123_9105_shielding_sweeps.md)

This comparison used stock source `dee4cf80f5825d652eb1d823db8b8b6f0f8b03ed`. The translation preserved all 22 support lists, the ten counted IDs, authored 75% quota of eight, 12 Normal rounds and 6/9 star limits. Stock layout and the separately evaluated novelty thresholds passed. Three counted products failed the stock 0.30 visibility minimum.

| Counted product | Exact H | Moved column |
| --- | ---: | ---: |
| p08 blue can | 1.000000 | 0.000000 |
| p01 ice pillar | 0.417095 | 0.278694 |
| p04 jam jar | 0.410550 | 0.201368 |

The static comparison used the measured H checkpoint centers of p08 and p10 and authored screen poses. A continuous sweep of the stock ball against product colliders put p08 first in the three H cap lanes and p13 first in all three moved-column lanes. The exact H third-shot right-flank word `9c258dbed269843ff488be3e` (little-endian float32 XYZ) changed from p08 at 160.197 ms to p13 at 129.591 ms in that model. All three sampled p10 lanes still put p10 first. Those are modeled entries at fixed poses. The moved column’s settling, survivor set and collision sequence are unmeasured.

H’s independent stock profile measured `[5, 8, 9, 10]` and failed F6 when it first reached computed quota nine on shot three. H’s separate fixed replay recorded p08 as the sole ninth credit. The authored quota of eight was reached on shot two. The moved column’s F6 outcome is unmeasured. [H stock profile and fixed replay](alpine_123_9105_H_stock_profile.md)

## Reproduce from frozen inputs

The archive contains both fixtures, pinned stock tooling, the H checkpoint and profile log, regenerated seed-123 chapter references and the modeled comparison. [Frozen comparison archive](alpine_123_9105_full_column_screen/receipts.tar.gz)

From the repository root, verify and reproduce the static comparison.

```bash
bash -euo pipefail <<'SH'
archive="$PWD/docs/verification/alpine_123_9105_full_column_screen/receipts.tar.gz"
printf '%s  %s\n' 4644649b6abbf060f6bcb2e808af6ca8a561518777ec70993130bbd468a05f55 "$archive" | sha256sum -c -
out=$(mktemp -d)
tar -xzf "$archive" -C "$out"
cd "$out"
sha256sum -c SHA256SUMS
python3 -B full_column.py | cmp - comparison.json
sha256sum -c SHA256SUMS
SH
```
