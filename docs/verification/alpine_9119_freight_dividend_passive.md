# Freight Dividend — post-destruction idle observation

In one exact 9119 lab replay, a Heavy shot destroyed the loaded crate. The original crate instance was gone by the next sampled physics frame. Both cans remained elevated and asleep through 240 input-free physics ticks after READY. Neither can earned credit during that window.

This replays the Heavy opener from [Freight Dividend](alpine_9119_freight_dividend.md) with the same fixture, one Heavy bought through the stock Profile API, and stock source `0a742e38d78b93f310c56a761770eb4d6f1df682`. The external observer matched the exact frame-24 start, frame-25 launch, frame-38 first p01 contact and destruction, and frame-98 READY. No subsequent input, shot, or physics write was issued. Cycle samples came from the pre-integration physics-frame signal. Destruction, tree exit, and READY were sampled in their respective callbacks.

| Observation | Measured result |
| --- | --- |
| Frames 25–30, 31–38 | Both cargo cans were awake in the first group of samples and asleep in the second. |
| Frame 38, destruction signal | The same p01 instance was marked destroyed while still valid and in the tree, with collision layer 2 and mask 7. |
| Frame 38, tree exit | The same p01 instance was queued for deletion and remained valid during the callback. Its layer and mask were both 0. |
| Frame 39, next cycle sample | The original p01 instance ID was invalid. It remained invalid at all later samples. |
| Frame 98 READY, then +30/+120/+240 | Both cans were alive and asleep at every saved sample, with `freeze=false`, `gravity_scale=1`, zero linear and angular velocity, and Y approximately 1.4545 m. Across all 240 post-READY ticks the observer measured zero vertical drift, no awake sample and no gone flag. Quota remained 0/3. |

The test measures a suspended state on this exact lab fixture and stock replay. A separate lab follow-up measured the result of one explicit wake. Campaign occurrence remains unmeasured. [Wake follow-up](alpine_9119_freight_dividend_wake.md)

The import and passive process exited zero. Godot logged ObjectDB and resource notices during shutdown. All 1,149 tracked runtime files matched before and after the experiment. The private fixture, project and XDG cache trees were removed.

[Portable receipts](alpine_9119_freight_dividend_passive/receipts.tar.gz) include the original sealed Heavy trace, the exact new observer and native samples, both profile files, the import and cleanup receipts, and the offline reader. After extraction verify `ARCHIVE-SHA256SUMS` and run `python3 -B run.py readback --repo /path/to/Snack-Smash --out native`.

Archive SHA-256 `943d5457d91cbcbe55b594bf40ea15e49252f3120367a886602b2ff179c265d9`.
