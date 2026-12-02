# Alpine seed 140 / 9104 · a visible support behind an apron intercept

Stock Spread generated 20 layouts from 7,475 base draws. The base search rejected 5,492 at F1, 1,270 at F2 and 693 at F3. The separate 371 Spread proposals produced 104 F1 rejections, 186 F2 rejections, 51 grounding rejections, 28 novelty rejections and two acceptances. No proposal stopped at target minimum and no midpoint was attempted. An offline rerun reproduced all 20 fixture files, the recipe and the generation manifest byte for byte. [Static cohort and analysis](alpine_seed_140/static-receipts.tar.gz)

Slot 9104 is the unchanged stock fixture from slot 5, base draw 715. It has 23 bodies, 11 eligible targets and a quota of 10. Two independently supported five-target columns flank the scoring apron cube p11. Every win needs at least four credits from each column. Clearing p11 permits one tower target to survive. The minimum projected target fraction in the geometry model is 0.708, on the right base p02. The shot budget is 11 Normal rounds, with a five-shot cap for three stars.

## Three measured Full openings

The 210- and 1,200-tick strict checks both passed for all 23 bodies at 3.57 mm maximum displacement and 0.12° maximum tilt. No product was removed or damaged. Three fresh, matched Full worlds used the stock HUD and fired one Normal each after the live optical and overlap checks passed. All returned to READY with ten rounds left. [Exact inputs, raw logs and offline regrade](alpine_seed_140/9104-apron-openings-receipts.tar.gz)

| Literal intent | Actual optical rays | First live sphere overlap | Native first report | Credits in callback order |
| --- | --- | --- | --- | --- |
| Low left p01 | p01 ×5 | p01 at 193 ms | p01 at launch +12 ticks | p01, p09, p07 |
| Low right p02 | p02 ×5 | p11 at 145 ms | p11 at launch +9 ticks | None |
| High right p04 | p04 ×5 | p04 at 201 ms | p04 at launch +13 ticks | p04, p10 |

The continuous and fixed-60 overlap checks agreed on the first body and sampled time in all three worlds. The low-right projectile also entered p02 at launch +17 ticks. At READY the p11 cube had moved 758.8 mm and remained undamaged and uncredited. The p02 base moved 148.1 mm, and the five left survivors moved at most 0.251 mm. The literal low-right shot confirmed the apron interception and failed the hypothesis that it would score the apron cube. The high-right shot earned two right-column credits with p02 still present. These one-shot Full results leave the later route and effective ammunition pressure unmeasured.

One stock import, both strict checks and the Full observer exited zero. All 1,189 scoped stock paths matched before and after the private fixture overlay, which was removed with the runtime. The raw logs retain eight import OBJ warnings and the ObjectDB and 14-resource exit diagnostics after the observer marker.

## Reproduction

The source is `0da66ba6d29b5ae2523e7e9f51770e89ad7ce2b2`. The unindexed fixture SHA-256 is `be5ea609aa6243fd6c6ef6b8a85f7c1802db785f6b6b9cd07199013ba4d4bc07`. Static archive SHA-256 is `834633a8a0d97629e217058ae53a42ef0eb4713526f9913a43777483a10e61e4`. Native archive SHA-256 is `189ffb581f563a226ecc1ee7958d01c32c004f3305cf38c678b0fb41a5b7b8e7`. Native terminal SHA-256 is `46731a308a8a64b719d36e6be1016111db772215907e55ed4c06e03603db15bd`.

From the extracted static archive, reproduce the stock chapter in an unused directory outside the exported source root.

```sh
sha256sum -c SHA256SUMS
python3 -B source/tools/gameplay/gen/alpine_lab.py --seed 140 --grammar spread \
  --out /path/to/empty/output
diff -rq spread /path/to/empty/output
python3 -B openings.py
```

From a separate extraction of the native evidence, verify and regrade the raw logs offline.

```sh
sha256sum -c SHA256SUMS
mkdir frozen
tar -xzf tape.tar.gz -C frozen
(cd frozen && sha256sum -c SHA256SUMS)
python3 -B frozen/run.py readback \
  --manifest-sha256 e2bb717b0c460b92a4d4c3cb8e889c48f839a4b2980f8a49698ca8e41a860517 \
  --receipts "$PWD/receipts" > reproduced.json
cmp READBACK.json reproduced.json
```
