# Split Spread 139 · matched Burst and ordinary opening

Burst added one counted removal on the opening aim from the verified full-scene route. Both shots first contacted the right candy-apple tray p02 at the same position, `[0.2289216965, 0.9684219360, 0.6500000358]` m, on physics frame 33. Both launched on frame 23. The two launch snapshots showed zero position or rotation differences across the eight bodies. Both runs settled at READY after one shot with seven rounds left.

| First shot | Counted products | Additional bodies gone |
| --- | --- | --- |
| Authored Burst | p06, p07, p08 | p01 and p02 |
| Ordinary | p07, p08 | p02 |

Both arms scored exclusively on the right. The Burst arm reproduced the earlier full-scene route's three opening credits. The ordinary arm used the same exact fixture except for removal of the opening Burst grant. The difference is one additional right-side gummy tub, p06, and one additional uncredited package, p01. The comparison measures the result of this specific stock first shot. Follow-up play, downstream collision order, and device behavior remain unmeasured.

The big-endian XYZ aim words were `3eb333333f7851ebbf3d70a4`. The point lies at p08's authored center. The first actual contact was the tray ahead of it. The comparison ran stock Godot 4.6 stable on Linux at fixed 60 FPS in separate fresh full-scene processes. It used the merged source `5a9ae5f125e99f480771f3a78411e23d6c3b7acb`, tree `96a64375d9ec18d9544015f41f705324a7261bf7`. All 1,179 pinned paths were verified before and after the import and two arms. The project and both overlays were released.

## Custody and offline readback

The archive carries the exact sealed freeze files, tape, raw native logs, process receipts, per-shot traces and cleanup terminal. The freeze files came from outer archive SHA-256 `62f0d14c67c34816c8b89a8a323b79418f8c9abb8458c72a63a7cba7f3e2c74e`. The exact nested bound archive occurs at both expected paths and is stored once. The historical full replay in the freeze is separate from the new comparator's two one-shot traces.

With the pinned Git object available, extract the archive to a private directory and run:

```sh
sha256sum -c SHA256SUMS
python3 -B freeze/run.py readback --repo "$REPO" --receipts "$PWD/receipts" | cmp - readback.json
```

[Sealed matched-opening evidence](candy_139_matched_burst/receipts.tar.gz) · [Full chapter replays and map integration](candy_second_shift_136_140.md)
