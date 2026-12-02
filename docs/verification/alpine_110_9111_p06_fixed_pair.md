# Alpine 110/9111 · fixed-input comparison after relocating p06

One fixture keeps counting can p06 on top of p05 at (0, 2.3125, 0.04) m. The other moves only p06 to the deck at (0.20, 1.0345, 0.90) m. Both fresh Lite worlds used the authored nine-credit tagged goal and twelve rounds on Godot 4.6 stable on Linux. Both relocated strict windows passed with 28 products, 3.22 mm maximum displacement, 0.13° tilt and zero removals or damage.

| Shot | Exact shared aim word, big-endian float32 XYZ | Ordinary new credits in tracker order | Relocated new credits in tracker order |
| --- | --- | --- | --- |
| 1 | `befd65583f785142bf0f5b71` | p01 | p01, p25 |
| 2 | `bf02bc3d3fafe503bf105de8` | p28, p24, p26, p05, p04 | p28, p26, p05, p04 |
| 3 | `3f0a2cd03f84603dbf14c61c` | p25, p02, p06 | p24 |

The ordinary fixture reached 3★ victory with nine credits. The relocated fixture remained READY at 7/9 with nine rounds. Both runs reported p01, p12 and p06 as first products. They used identical launch origins and velocity words on all three launches. At the final sample both worlds still had a p06 collider. The tracker had credited p06 only in ordinary.

The relocation changed other credit events from the first shot. After shot two both had six credits, with p24 in the ordinary mask and p25 in the relocated mask. After shot three p24 and p25 were counted in both and p02 was credited only in ordinary. The fixed comparison establishes different credit sequences and final masks from the single authored geometry change. [Fixtures, raw observer, strict checks and offline readback](alpine_110_9111_p06_fixed_pair/fixed-pair-receipts.tar.gz)

## The stock profiles and fixed routes

The fresh ordinary stock profile reproduced its four archived removal counts [4, 7, 9, 10] and survivor rows. With its ten-credit simulator objective, the route at depth three supplied the exact three words for the fixed replay. The best depth-one and depth-two rows used different aims, so the four and seven counts describe separate search results. The historical relocated stock profile had independent counts [4, 7, 8, 10], reaching its computed nine-credit quota at depth four. [Fresh ordinary profile and strict receipts](alpine_110_9111_p06_fixed_pair/ordinary-stock-receipts.tar.gz) · [Archived matched dependency comparison](alpine_dependency_audit.md)

The fresh relocated stock profile reproduced [4, 7, 8, 10] and all four historical survivor sets over 362 simulations. Its opening was 4/9, which passed F5. It first crossed the computed quota of nine at depth four, inside the target-five F6 window. The depth-four row fired all four exact words and won the simulator's ten-credit goal. The separately selected depth-three row used a different aim sequence. [Current relocated stock profile and exact four-word witness](alpine_110_9111_p06_fixed_pair/relocated-stock-receipts.tar.gz)

The first fixed A/B run passed the relocated strict windows and stopped before the observer instanced either world because a Boolean needed an explicit type. A separate seal corrected that declaration and produced the measured result above. [Original setup receipt](alpine_110_9111_p06_fixed_pair/observer-typing-receipts.tar.gz)

## The relocated four-shot witness under the authored goal

Two fresh stock worlds replayed the same four Normal aim words from the relocated stock witness. The fixture kept quota nine and twelve rounds. Every launch origin and velocity word matched between modes.

| Mode | Credits at each shot boundary | First projectile report by shot | After shot four |
| --- | --- | --- | --- |
| Lite | 4, 7, 8, 9 | p02, p06, p20, p20 | 3★ victory, p25 uncredited |
| Full | 5, 6, 8, 8 | p02, p06, other body, other body | READY, eight rounds, p04 and p24 uncredited |

Every cumulative credit mask differed between modes. Full also recorded product entries on p09 and p06 after the third launch and no product-entry callback after the fourth. The first-contact reports on Full shots three and four did not name the collider. The relocation A/B above compares two placements with fixed inputs in Lite. This run compares modes on the same relocated placement. [Exact inputs, contact streams and raw Lite and Full receipts](alpine_110_9111_p06_fixed_pair/relocated-transfer-receipts.tar.gz)

### Measured Full poses after the four-shot prefix

A fresh Full run matched every published credit mask and first report. It reached the same READY 8/9 boundary with eight rounds at local tick 956. Both remaining targets had direct stock camera sight on all five sampled center and cardinal rays. This measured camera visibility leaves projectile clearance and scoring to a separate test.

| Product | Measured collider center in metres | Condition | Center ray hit in metres |
| --- | --- | --- | --- |
| p04 | (−0.559883, 1.034302, −0.224569) | Present and damaged | (−0.548499, 1.069342, −0.074995) |
| p24 | (−0.620063, 2.810721, −0.566948) | Present and undamaged | (−0.608020, 2.809690, −0.417425) |

Both uncredited products were sleeping. The damaged p04 collider lay 776.9 mm from its authored center, including a 469.2 mm drop. The undamaged p24 collider lay 21.3 mm from its authored center. The credit mask alone omits these differences. The capture includes all 28 product states, twenty still-present products marked gone with collision layers enabled, and both stock world collision bodies. [Exact poses, five live rays and portable receipt readback](alpine_110_9111_p06_fixed_pair/full-pose-receipts.tar.gz)

### Fifth-shot guard stop

The next Full run reproduced all four masks and first reports. The observer stopped at the same READY boundary before firing toward p24. Its native guard reported a shape or pose mismatch, while the independent readback found zero shape and velocity drift and five direct stock p24 rays.

The exact Godot 4.6 decimal decoder reproduced a one-bit difference in the loaded double values for two shape dimensions. Each value still matched the original engine shape after rounding to float32. The observer compared the dictionaries at double precision, which explains the false mismatch. The archive retains both guard decisions, the native logs and the standalone parser check. Fifth-shot contact, credit and verdict remain unmeasured in this run. [Operational receipts and decoder reproduction](alpine_110_9111_p06_fixed_pair/full-fifth-guard-receipts.tar.gz)

### Measured fifth-shot finish in Full

A separate run compared the stock float32 shape dimensions directly and kept the existing guard limits. It reproduced the four-shot prefix at 5, 6, 8 and 8 credits. The READY guard measured zero shape and velocity drift, a 0.247 mm center hit shift and a 1.268 px center shift. All five p24 camera rays agreed with stock. The observer then fired the fixed aim `bf1ba7334033d1f7bed5b8c0`.

The p24 body entry and first contact report both arrived 17 ticks after launch. The observer sampled the ball through the report tick. P24 was the sole new credit, recorded as a fall at +82. Full reached 9/9 and three stars at +98 with seven rounds left. At victory, p04 was the only uncredited counting product. The pre-shot capture showed it already damaged. [Exact inputs, fifth-shot contact, ordered credit and raw verdict](alpine_110_9111_p06_fixed_pair/full-fifth-finish-receipts.tar.gz)

### A different final credit after the same four shots

Another fresh Full world reproduced the four-shot prefix at 5, 6, 8 and 8 credits. Its fixed fifth shot used the archived p04 aim `bf0c6a6b3f88e035bd999700`. All five p04 camera rays agreed with stock. The guard measured zero shape and velocity drift, a 0.099 mm center hit shift and a 0.868 px center shift.

P04 was the first reported contact at +13 ticks. The projectile later entered p24 at +59. Only p04 scored, with a fall credit at +199. Full reached 9/9 and three stars with seven rounds left. This finish left p24 as the sole uncredited counting product, while the other finish left p04. The two measured endings share the exact four-shot prefix. [Exact alternative input, later p24 entry and raw verdict](alpine_110_9111_p06_fixed_pair/full-fifth-p04-receipts.tar.gz)
