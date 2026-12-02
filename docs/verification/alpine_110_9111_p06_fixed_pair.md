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
