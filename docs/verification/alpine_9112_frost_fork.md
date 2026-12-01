# Frost Fork opened both lanes and missed the fracture gate

Frost Fork passed both strict settles. Both exact normal-ball openings returned READY and cleared ice in their intended lane. The cookie arm met its opening gate. The slab arm credited two pieces, but its cracked slab had fallen off the table without being destroyed. The frozen test stopped after those two shots. [Raw receipts](alpine_9112_frost_fork/receipts.tar.gz)

A separate trial used the same opening aims with an authored crack on the slab. Both arms qualified and earned three stars in two and three shots. [Precracked slab and complete routes](alpine_9112_frost_fork_cracked.md)

## Fixture and gate

The scratch 9112 layout has five ice targets and a four-piece quota. A cookie box stands in front of one pillar and two cubes on the left. A wide, exposed slab and a separate cube sit on the right. All six bodies start on the deck. This exact pristine fixture has SHA-256 `10ccb5d41308976b3f56964ad8e39162fa151b70c860cec5fea7f657531d3519`. Both opening processes used the stock full scene, HUD off, base energy, and ordinary balls. The test used Godot 4.6 at fixed 60 FPS and source `06f11f393c52a7192d43b225d9988f8f8087807a`, tree `417e507e0ca3d7bcc270db3361b6206a7c0f5614`. [Fixture and runtime receipts](alpine_9112_frost_fork/receipts.tar.gz)

The gate asked the left shot to first report the cookie, score left-side ice, and leave the slab intact. It asked the right shot to first report the slab and destroy it or leave it cracked on the deck, while preserving all three left ice pieces. Stock goal credit includes pieces that fall, so removal credit alone cannot establish the desired fracture. Both independent gates had to pass before any follow-up route. [Frozen aims and method](alpine_9112_frost_fork/receipts.tar.gz)

## Measured results

Both stock 210- and 1,200-tick strict settles reported **0.00 mm** displacement, **0.00°** tilt, and zero removals or damage. Each ended READY. Each opening launched at its local physics frame 23 and produced the first contact report at frame 33 (+10). [Raw receipts](alpine_9112_frost_fork/receipts.tar.gz)

| Opening | Exact aim, float32 words in x/y/z order | First reported contact | New credits in recorded order | Resolved gate |
| --- | --- | --- | --- | --- |
| Cookie lane | `bf0f5c293f8666663f0a3d71` | Cookie box `p01` | Left cubes `p04`, `p03`, then pillar `p02` | READY at frame 104, right slab intact, PASS |
| Slab upper lip | `3f23d70a3f7851ec3e800000` | Ice slab `p05` | Right cube `p06`, then slab `p05` | READY at frame 89, left ice intact, fracture gate MISS |

- All five credited removal events carried `destroyed=false`. The three left-side events were recorded at +60, +68, and +76 frames. The two right-side events were recorded at +57 and +61. These are event timestamps and first-signal reports. They leave the intervening body-contact sequence unmeasured. [Exact traces](alpine_9112_frost_fork/receipts.tar.gz)
- At the right READY boundary, the slab's damage flag was set and its destruction flag was clear. It was already marked gone and credited, with center about `(1.1052, 0.0897, −2.4362)` m, below and beyond the 1.08 m deck at Y 0.8 m. The observed outcome was a damaged slab leaving the deck. [Exact traces](alpine_9112_frost_fork/receipts.tar.gz)
- The quota remained four. The cookie arm ended at 3/4 and the slab arm at 2/4, each after one shot. Both route processes were skipped. No recovery sequence or victory was measured. [Terminal receipt](alpine_9112_frost_fork/receipts.tar.gz)

## Offline verification

All four native test stages exited zero. The opening logs retain stock shutdown resource diagnostics. The launcher verified 1,146 scoped blobs before and after the trial, removed the fixture, and released the private project and transient state. After extraction, run `sha256sum -c SHA256SUMS` and `python3 -B frozen/run.py readback --out evidence/native`. The terminal SHA-256 is `99b30bad5e3dbec686937c89f4ebc7414f2b286b4a44f1dcd63e8388f043d9ba`. The archive SHA-256 is `a2f657e0c2fed89f1927ac5af65a43643e421ebc952d0b9b12777613f15757ee`. [Receipt bundle](alpine_9112_frost_fork/receipts.tar.gz)
