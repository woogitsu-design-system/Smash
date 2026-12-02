# Seed 123 / 9105 static shielding sweeps

The two static sweeps found zero qualifying placements. Both retain H’s 22-body roster, ten counted targets, goal, ammunition and mechanics. The verifier generates positions in memory.

| Hypothesis | Stock-checked sweep | Result |
| --- | --- | --- |
| Move only p08 across the floor | 36,625 deck positions at 10 mm spacing | The generous screen envelope covered all three cap lanes at 2,917 points. Stock layout rejected 2,358 and the remaining 559 changed support links. Two plausible one-lane edge cases left p08’s right flank as a direct first entry. |
| Move only the surviving p13/p16 column pair in X/Z | 8,899 deck centers at 20 mm spacing | Every broad screen lost p19’s authored support. Of 151 exact pair-only placements that retained stock layout, support and visibility, none provided a screen. |

Only p13 and p16 were noncounting survivors after H’s observed two-shot prefix. Their authored column is far back on the deck. To screen a relocated p08, the cap would need to fit beside or behind the p13 floor footprint. Keeping the stock support graph forces the cap to one side. The center ray misses the expanded screen on the left, while the right-flank ray misses it on the right. The two edge cases instead put the counted p10 crate first for the cap’s left and center lanes. Their right-side p10 and p13 aim arcs can geometrically reach p08 behind an earlier body. Actual deflection and secondary contact remain unmeasured.

Moving the decoys alone faces an opening support constraint. The chain is `deck → p13 → p16 → p19 → p22`. Preserving p19 on p16 limits the pair’s forward center to Z −0.52 m. The floor cube’s front edge, expanded by the ball radius, reaches Z −0.20 m. That stays 560 mm behind H’s authored cap aim depth. The continuous bounds apply to the authored transforms.

The archival H stock run independently measured `[5,8,9,10]` across 212 simulations and rejected F6 at computed quota nine, first crossed on shot three. The exact third aim used the right flank of the settled cap. A separate controlled H run stopped after two shots at 22.203 mm of cap displacement, above its sealed 20 mm limit. These measurements anchor the inputs. The static sweep uses conservative authored collision envelopes and a hybrid comparison for measured p08/p10 centers. The p13/p16 settled poses and post-impact trajectories remain unmeasured. A free-flight entry behind another body indicates geometric access only.

## Reproduction

Run `python3 -B verify.py` from the extracted archive with Python 3.10 or later. It checks the complete manifest and regenerates both JSON results byte for byte. The archive includes the exact H layout inputs, a copy of the H controlled terminal, the raw H stock profile log, and the stock Python and catalog inputs pinned at `a91689550c82dc328067a5d3e74663abe9dabf15`. The readback runs with Python and the bundled inputs. To additionally verify embedded stock blobs against a repository containing that commit, pass `--repo /path/to/repository`.

[Reproducible sweep archive](alpine_123_9105_shielding_sweeps/receipts.tar.gz) · [Independent H stock profile](alpine_123_9105_H_stock_profile.md)
