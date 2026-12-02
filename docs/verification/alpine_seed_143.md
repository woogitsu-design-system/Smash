# Seed 143 / 9103 · paired Full opening contacts

The fixed Spread fixture used the stock Alpine scene, 26 physical products, a tagged quota of ten from eleven, and 12 base rounds. Both strict checks, 210 and 1,200 ticks, returned READY with no credits or damage, 2.07 mm maximum displacement and 0.08° maximum tilt. The same observer passed the native parse-only gate before the two independent Full worlds ran on Linux Godot 4.6 build `89cea1439` at source `057f1654d92828440f7850ad1c7c8ae7a3dba17e`. [Exact inputs, native logs and offline readback](alpine_seed_143/9103-paired-full-receipts.tar.gz)

| Fixed aim, binary32 XYZ | Actual five-ray target | First live sphere sample | Actual first projectile report | Settled result |
| --- | --- | --- | --- | --- |
| p23 `bf000000402de354bf2b851f` | p23 ×5 | p07 at 214 ms, with a possible p23 entry at 264 ms if the incoming arc continued | p07 at f37, +13 ticks | READY f123, p23 and p24 credited, 11 rounds |
| p25 `3f000000403820c5bf2b851f` | p25 ×5 | p25 at 270 ms | p25 at f164, +17 ticks | READY f226, p25 credited, 11 rounds |

The p23 shot later entered p23 at f42, p24 at f45 and p21 at f59. The tracker credited p23 at f89 and p24 at f100 with destruction flags. The destruction service separately reported ineligible p20 at f90 and p07 at f97. Neither earned credit. A non-product entry followed at f104. For the p25 shot, p25 body entry, destruction credit, destruction service and first report all arrived at f164 in that order. The projectile later entered p22 at f166. Neither arm reached a terminal verdict or earned stars.

The two opening sights each found the intended jam jar. Their first reported physical contacts and settled credit masks differed. The tests used different aims in the same authored fixture, so they do not isolate the effect of removing p07 or establish a scoring advantage across routes.

Both runs matched the sealed scope before and after the private fixture overlay, covering 1,194 stock paths. Import, the strict stages, the stock `--check-only` stage and the observer exited zero. Raw logs retain the observed ObjectDB and ten-resource exit diagnostics. Archive SHA-256 `40dfeaac4a6c9dbe9d995bbdf01ae24838002bd3c9bf7585c065f7eb671c70dd`. Terminal SHA-256 `b79543eb3a4db26fbbfb2da0982f18f18ffeadd70f7c26736763eb8c730dbc5e`.

```sh
sha256sum -c SHA256SUMS
tar -xzf tape.tar.gz
runner=spread-143-9103-paired-full-tape.N4iK07U6
(cd "$runner" && sha256sum -c SHA256SUMS)
python3 -B "$runner/run.py" readback --manifest-sha256 \
  27de751441c269b5ab88c4468b491c88a5224389296826de4fa44f3a99755ff7 \
  --receipts receipts | cmp - READBACK.json
```
