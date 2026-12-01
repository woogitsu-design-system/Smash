# Freight Dividend — optional Heavy trial

The six-body draft passed both stock strict settles at 0.01 mm. The fixed route experiment reached three first-shot outcomes. Normal damaged the long crate, Heavy spent one owned charge and destroyed it, and an independent ordinary shot knocked out two cans in the right lane. Neither proposed route advanced past its preregistered opening.

The previous [Overweight Freight trial](alpine_9119_overweight_freight.md) reached the same four-shot credit profile with its timed Heavy grant present or removed. Freight Dividend instead used a single optional Heavy bought through the stock Profile API inside each fresh private scene. The exact 9119 fixture had no authored grant. The test compared the same aim at the uncounted crate, then tried one separate ordinary right-lane opening. It used current stock physics and exact source `0a742e38d78b93f310c56a761770eb4d6f1df682`.

| Fixed arm | First report | First resolved observation |
| --- | --- | --- |
| Normal at crate | p01, frame 38 | Crate remained live, changed to damaged and moved 239.94 mm. Zero credited cans. The single Heavy remained available. READY at frame 107. |
| Heavy at crate | p01, frame 38, same reported point | Stock destruction signal for p01 at frame 38. The two loaded cans p05 and p06 remained uncredited and live within 0.002 mm of their initial positions at the frame-98 READY. Zero credits and Heavy inventory 1→0. |
| Normal along right lane | p02, frame 34 | p04 and p02 fell and were credited at frames 78 and 93. At frame 164 READY, quota progress was 2/3, Heavy was still available, and the uncredited intended next target p03 had its exact opening pose. |

All three scenes shared exact starting poses, masks, ammo and inventory at frame 24 and fired at frame 25. The Heavy suffix required both loaded cans to be credited on shot one. The ordinary suffix required only p02 to be credited on shot one. Each arm fired once and no win or star tier was measured. The elevated cargo result records the first READY poses and credit state. The observer did not record sleeping flags or later unsupported motion. The right-lane result identifies credit order without attributing a collision chain.

All five gameplay/stability processes and the private import exited zero. The three gameplay logs include Godot's shutdown notices about ObjectDB and resources. All 1,149 tracked runtime files were verified before/after, and the temporary fixture, project and private XDG trees were removed.

[Portable evidence](alpine_9119_freight_dividend/receipts.tar.gz) includes exact fixture and aim words, private launcher/observer, both stock settles, all three raw traces and profile receipts, import and cleanup receipts, and the regenerated `measured_checkpoint_miss` terminal. After extraction, verify `ARCHIVE-SHA256SUMS` and run `python3 -B run.py readback --repo /path/to/Snack-Smash --out native` without launching Godot.

Archive SHA-256 `857c597491aeb728b2a6c1e7f4cd6e275a6b96f422ad0a60b2e3df76718a594a`.

Two follow-ups reproduced the exact Heavy opening. The first observed sleeping cans for 240 ticks after READY. The second woke the two cans once at the same READY and observed them settle on the deck. [Passive observation](alpine_9119_freight_dividend_passive.md) · [Lab wake comparison](alpine_9119_freight_dividend_wake.md)
