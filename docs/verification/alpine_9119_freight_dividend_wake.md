# Freight Dividend — lab wake probe

After the exact lab Heavy replay, a debug wake at READY made both elevated cans drop about 420 mm and settle on the deck. The archived passive control stayed elevated at the same observation frames. The drop earned zero goal credits, and the stock scene remained READY.

The test replays the [Freight Dividend Heavy opener](alpine_9119_freight_dividend.md) on stock source `0a742e38d78b93f310c56a761770eb4d6f1df682`. The isolated observer matched the [archived passive trial](alpine_9119_freight_dividend_passive.md) at the frame-24 setup, frame-25 Heavy launch, frame-38 p01 impact, destruction and tree exit, the surrounding frames 25–42, and frame-98 READY. It checked both original can handles were alive, asleep and unfrozen before assigning `sleeping=false` once each at the synchronous frame-98 READY callback. Pose, velocity and other sampled state were unchanged immediately after the assignments. There were no further inputs, shots, or writes to physics.

| Boundary | Treatment | Archived passive control |
| --- | --- | --- |
| f98 READY | Both asleep at Y ≈1.4545 m before the intervention. Both awake immediately afterward. | Both asleep at the same positions. |
| f99 (+1) | Both at Y ≈1.4518 m with vertical velocity −0.1633 m/s. | The passive full-window bounds recorded no wake or vertical movement. |
| f128 (+30) | Both at Y ≈1.0485 m, still descending. | Both still asleep at Y ≈1.4545 m. |
| f218 (+120) | Both original cans live, asleep, unfrozen, and at rest at Y ≈1.0345 m. | Both still asleep at Y ≈1.4545 m. |

The scene recorded no stock flow transition after the intervention, no gone flag on either can, and 0/3 credit at the endpoint. The response establishes what waking these two bodies did at this particular READY checkpoint. It leaves natural wake behavior, changes during an active shot, campaign prevalence, and any production remedy untested.

The private import and wake process exited zero. Godot printed ObjectDB and resource notices during shutdown. All 1,149 tracked runtime files matched before and after. The private fixture, project, and XDG trees were removed.

[Portable receipts](alpine_9119_freight_dividend_wake/receipts.tar.gz) contain both archived comparators, the debug observer and its exact derivative, new raw trace and profile, all provenance and cleanup logs, and host readback. After extraction verify `ARCHIVE-SHA256SUMS` and run `python3 -B run.py readback --repo /path/to/Snack-Smash --out native`.

Archive SHA-256 `113dd5960308d17dd2b2f2c54c24c8fe5c7630e87d62dbf4fe54329b3a053b72`.
