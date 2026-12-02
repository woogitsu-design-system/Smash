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

## Same-word access after the apron intercept

A separate Full run replayed the low-right opening and reproduced its zero-credit READY, exact tracker-gone mask and all 23 poses within 3 mm and 1°. P11 received the first projectile report at launch +9 ticks. P02 and p11 remained live and ten rounds remained. The observer then used the same fixed p02 aim in this staged world and on a fresh intact control. [Follow-up inputs, raw stages and offline readback](alpine_seed_140/9104-apron-follow-up-receipts.tar.gz)

| Fixed aim | Actual optical rays | First live sphere overlap | Native first report | Score and boundary |
| --- | --- | --- | --- | --- |
| A · low-right opening, `3f028f5c3f8ccccdbdcccccd` | p02 ×5 | p11 at 145 ms | p11 at launch +9 ticks | READY 0/10, ten rounds |
| B · after A, `3f1593e93f8ccc87be69a64b` | p02 ×5 | p02 at 200 ms | p02 at launch +13 ticks | p02 then p04 credited, READY 2/10, nine rounds |
| Identical B · fresh intact | p02 ×5 | p11 at 145 ms | Clearance gate held the shot | No scoring observation |

The continuous and fixed-60 overlap checks agreed on the body and sample time in each attempt. Opening A later entered p02 at frame 41. Staged B later entered p22 at frame 211 and credited p02 and p04 at frames 244 and 277. The two fired shots demonstrate access and two right-column credits after the intercept. The intact control shows that the identical aim still sees p02 while its first physical overlap is p11. The intact control never fired, so its contact and score remain unmeasured.

The first native attempt, V2, imported successfully and stopped at a GDScript parse error before any shot. The separate [parser stop receipts](alpine_seed_140/9104-apron-v2-parser-stop.tar.gz) have SHA-256 `484ae58a7a34c3c427a7df494685840e7c9090acfcf17fe64186cd72e357037a`. The narrow V3 correction passed its separate stock `--check-only` stage before the observer ran. Import, parse and observer all exited zero. The exact runtime was `48687089a7f895e2fb26b3007a647e3bf8b50a71`, with all 1,189 scoped stock paths identical to the earlier strict and one-shot run. The two strict results are inherited. Raw diagnostics retain the import's ignored ambient-light OBJ warnings and the observer's post-marker ObjectDB and 14-resource exit diagnostics. The private overlay and runtime were removed.

V3 archive SHA-256 `c2a767b9761d854e88fbe0862d865d3d89e5d125b6b47b27c5a065414db1cc2f`. V3 native terminal SHA-256 `68a761c998f45e4a9f33843e86e63d13860ca61a711984b2152aad96f881c161`. Reproduce the offline readback from a fresh extraction of V3.

```sh
sha256sum -c SHA256SUMS
mkdir frozen
tar -xzf tape.tar.gz -C frozen
(cd frozen && sha256sum -c SHA256SUMS)
python3 -B frozen/run.py readback \
  --manifest-sha256 627d6345c8ef055e50627c8c17289bde888638db70e62a5b5aa70a33c9fb1617 \
  --receipts "$PWD/receipts" > reproduced.json
cmp READBACK.json reproduced.json
```
