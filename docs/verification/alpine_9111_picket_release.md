# Picket Release 9111 stopped at its staging gate

Both frozen ordinary shots first reported the front can `p02`. The direct pedestal aim B removed `p02` and `p06`. The separate opener A removed the two rear cans, `p07` and `p08`, while `p02` stayed on the deck with damage. The protected red jar stayed on the deck in both worlds. After A it had moved 157.78 mm and rotated 41.54°, so the runner stopped before the paired B.

The authored board requires five of six blue cans and protects jar `p01`. It uses nine ordinary rounds and five/seven-shot star limits. Both full-scene worlds started at the same READY state with HUD off, ordinary energy and no extras. The observer confirmed that each scene and viewport were freed at teardown and that the engine time scale was 1.0 before each fresh arm and after teardown.

| Fired aim | Exact binary32 XYZ, big endian | First reported product | New credits at READY |
| --- | --- | --- | --- |
| B · direct pedestal aim | `3ea8f5c3 3f7ae148 be75c28f` | `p02`, at launch +10 physics frames | `p02`, `p06` |
| A · off-center front-can aim | `3f0f5c29 3f846a7f 3efcda20` | `p02`, at launch +10 physics frames | `p07`, `p08` |

All four credits were falls. Both arms settled READY with two credits, eight rounds left and the protection latch clear. The post-A gate required only `p02` gone and the remaining bodies undamaged and within 10 mm and 2° of the fresh start. A also moved the pedestal `p03` by 349.50 mm and rotated it 48.42°. The two one-shot observations establish different credit rosters. The planned paired B and the later choice between the outer can and the guard-side can remain unmeasured.

A separate grounded layout tested a left-side route and a guarded spare. The left aim earned three credits and left the two right products in place. [Picket Bypass opening comparison](alpine_9111_picket_bypass.md)

## Evidence

The fixture SHA-256 is `2412fa10fa534ec95f9b94697ad9b7921dbc79eb3a896ad9b906a6a07c7cab54`. The source is `06f11f393c52a7192d43b225d9988f8f8087807a`, tree `417e507e0ca3d7bcc270db3361b6206a7c0f5614`. The runner verified all 1,145 scoped Git blobs before and after the trial. The Godot build was `4.6.stable.official.89cea1439` at fixed 60 FPS. Both stock strict no-shot windows passed at 0.06 mm endpoint displacement, zero tilt, zero damage and zero removals. Import, both settles and the contrast process exited zero. The observer and fixture overlays were removed, and the private project and import state were released. [Evidence archive](alpine_9111_picket_release/receipts.tar.gz)

The archive SHA-256 is `c997ecc5150f59f60422e7a1563dd99c70ced7a7d80fa57b5e078c4abf5b0b12`. Verify the outer archive before extracting it, then verify and read the raw evidence offline.

```sh
bundle=docs/verification/alpine_9111_picket_release/receipts.tar.gz
printf '%s  %s\n' c997ecc5150f59f60422e7a1563dd99c70ced7a7d80fa57b5e078c4abf5b0b12 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c RECEIPT_SHA256SUMS && python3 -B readback.py)
```
