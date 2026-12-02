# Split Ice Mast 9217 · matched opening

Both layouts passed the stock 210- and 1,200-tick stability checks. Coupled A recorded 0.95 mm maximum displacement and 0.04° maximum tilt. Split B recorded 0.07 mm and 0.00°. All four windows ended READY with no removals or damage.

| Arm | Normal aim and first reported product | Settled result |
| --- | --- | --- |
| Coupled A | `3f0106253f7851ec3d23d70a`, p02 at frame 35 | READY at frame 102, zero ice credits, p02 gone, four rounds left |
| Split B | Same aim, p02 at frame 35 | READY at frame 102, zero ice credits, p02 gone, four rounds left |

Both arms dispatched the right-base aim at frame 24. The only reported projectile–product entry was p02. All four counted ice bodies remained live at the first READY sample. Their launch-to-READY translations were below 1 mm in both arms. In Split B the detached p06 and p07 recorded zero translation and tilt at the gate’s precision. The sole failed split condition was the expected `{p04,p05}` credit mask. Its conditional left aim remained unmeasured.

The split fixture requires three ice credits from two groups of two. This placement makes both groups necessary for a win. The fixed right-base opening removed the unscored jar p02 and left all four ice bodies on the board.

All seven native stages exited zero. The wrapper removed both fixture overlays, released the private scope and reverified 1,189 pinned paths. Terminal SHA-256 `6c9877c2adac0540693fdb3ad0753a4132d10854abf5222c7de7b215713ad06c`.

## Offline readback

Verify archive SHA-256 `56c61277d7c5fe244aebe3cb2e2c5984e9f110e5e34613ea84cd541da431c1b0`, then set `REPO` to a Git checkout containing the pinned source object. [Exact fixtures, poses and native receipts](alpine_9217_split_ice_mast/receipts.tar.gz)

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" --manifest-sha256 33b0ffc1953ec6e2ff37572696dc349747415d52f50f8c5a1e0f19274445a33b
```
