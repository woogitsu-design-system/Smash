# Alpine 104/9103 static support feasibility

The frozen search found **no eligible placement** for counting leaf `p32`. It inspected the first 24 clearance-improving positions in the stock rank order, from a pool of 113. Nineteen failed G1 and one failed G2. Four passed stock G1–G3, put `p32` on the deck, preserved the rest of the board and removed exactly the authored dependency `p16 → p32`. All four missed the prespecified visibility matching limit of 0.05 absolute. The control's minimum projected target visibility was 0.966076.

| Rank | X / Z in m | Minimum visibility | Absolute difference |
| --- | --- | ---: | ---: |
| 5 | −0.900 / −0.200 | 0.587787 | 0.378289 |
| 10 | −0.800 / −0.300 | 0.321633 | 0.644443 |
| 12 | −0.900 / −0.100 | 0.590321 | 0.375755 |
| 18 | +0.900 / −0.100 | 0.614390 | 0.351686 |

The archived control had supply 8, goal 7, target depth 5 and a stock profile of `[3,5,7,8]`. The static result did not produce a fixture for a new native run, so no change in stability, removal profile or F6 was measured. The visibility limit belongs to this comparison. The conclusion covers only the fixed donor and the inspected ranks. [Original proposal](proposal.md) · [Frozen criteria](evidence/preselection.json) · [Ordered result](evidence/result.json)

## Check the archive

Run from this package directory. The optional Git checkout supplies the pinned source blobs for the integrity check. Neither command executes the selector.

```sh
sha256sum -c SHA256SUMS
python3 -B check.py --repo /path/to/Snack-smash
```

The package includes the exact control, prior native profile and stability receipts, full archived chapter recipe and generation metadata. These establish the historical control and the complete chapter context used for G3. The frozen manifest pins these bytes, the selection code and eight stock source blobs. The result and frozen manifest retain their original SHA-256 digests.

## Reproduce the static selection

Use Python 3.12 and a Git checkout containing `fb4063b16d571966dc9ba88a9320e677f2e24bd8`. Run from this package directory. This uses a fresh temporary copy, extracts the eight pinned source blobs without changing the checkout, and compares the new ordered result byte for byte with the saved outcome. It runs only the same frozen 24 ranks and invokes no engine.

```sh
set -eu
repo=/path/to/Snack-smash
revision=fb4063b16d571966dc9ba88a9320e677f2e24bd8
study=$(mktemp -d)
sha256sum -c SHA256SUMS
python3 -B check.py --repo "$repo"
cp -R evidence "$study/"
cp proposal.md "$study/"
mv "$study/evidence/result.json" "$study/expected-result.json"
while read -r digest name; do
  case "$name" in
    source/*)
      mkdir -p "$study/evidence/${name%/*}"
      git -C "$repo" show "$revision:${name#source/}" > "$study/evidence/$name"
      ;;
  esac
done < evidence/preselection.sha256
(
  cd "$study/evidence"
  sha256sum -c preselection.sha256
  python3 -B select.py
  cmp result.json ../expected-result.json
)
```
