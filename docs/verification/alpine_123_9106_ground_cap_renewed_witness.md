# The renewed 9106 route credited the grounded cap on shot one

The exact two-shot B witness reproduced all six credits with a measured prefix of `[2, 6]`. The first shot credited p25 and p01 before returning READY at frame 330. The stock profile’s `[3, 6]` depth maxima use different openings. Its separate three-credit depth-one route stays distinct from this two-shot replay. B’s earlier fixed A-aim route reached `[1, 3]`, and B’s independent stock profile computed quota five and failed F6 after reaching that quota on shot two.

| Shot | Exact big-endian float32 XYZ words | Launch and first reported contact | Tracker credits in order |
| --- | --- | --- | --- |
| 1 | `be8a3d703f7fffff3f28f5c3` | Launch f24, p25 f33 | p25 f103, p01 f119 |
| 2 | `be34c2d23f7ff875bdf4b3af` | Launch f330, p02 f342 | p02 f403, p04 f460, p03 f470, p05 f536 |

Every counted event marked destruction false. The opening projectile reported p25 first and later reported contacts with p03, p02 and p25. The grounded cube p25 first crossed the 50 mm downward threshold at frame 76 with a 60.11 mm drop. Lintel p05 remained present and uncredited at the first READY callback. It stayed below its predeclared 30 mm motion and 3° tilt thresholds on that shot.

The second shot fired on the same READY callback. It first reported p02, and p05 reached 3.155° of tilt at frame 366, 36 sampled frames after launch. p25 was already marked gone at the second launch. The run ended in victory at frame 605. These data identify the sampled order and credited products. The trace covers sampled timing, credits and reported projectile contacts.

The run used exact B SHA-256 `fe5e99e5499624dbba5ad5e6bccf75d9bc3f9c210563d9e05d76fc8936949323`, source `fa4aa09d4d235b2117c5f95274aa715723d46b7e`, and Godot 4.6.stable.official.89cea1439 at fixed 60 FPS. Both shots used normal balls in one fresh lite world with the stock six-target, six-shot profile override. One private import and one replay exited zero. Cleanup removed the observer and fixture overlays, released the private runtime and stage folders, and reverified all 1,179 pinned paths. The raw replay preserves 604 sampled pose frames and the reported events.

Extract this archive and verify `sha256sum -c RECEIPT_SHA256SUMS`. Extract `9106-renewed-B-freeze.tar.gz` into a separate directory and run `sha256sum -c SHA256SUMS` there. From that directory run `python -B run.py readback --repo "$REPO" --receipts "$EVIDENCE" --manifest-sha256 e5d2ee63e2b0253cb21f5656344f1354c462fb9a7a05d215e09cd93836346517` with the pinned Git object available and `EVIDENCE` set to the absolute path of this archive’s `evidence` directory.

[Sealed two-shot replay and timing receipts](alpine_123_9106_ground_cap_renewed_witness/receipts.tar.gz) · [Grounded-cap comparison and stock profile](alpine_123_9106_ground_cap.md)

A later static sweep tested 1,257 small planar changes to p02 around the measured second-shot lane. The tested placements failed to screen that lane or add an independent support. [Bounded p02 sweep](alpine_123_9106_ground_cap_p02_sweep.md)
