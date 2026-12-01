# Freight Weigh Station stopped before the heavy shot

Both full-scene replays used the same three normal aims and recorded cumulative removals of two, two and three at the successive READY boundaries. The second shot first reported the forward soda can `p10`. By that boundary the pallet `p01` was cracked and the red jam `p04` was off the pallet and still uncredited. The matched third boundary failed the intact-load condition, so the planned fourth-shot comparison was unreached.

A follow-up moved the two-can stand to the left. It reached `p10` on shot two and found the pallet already cracked after shot one. [Left-bay staging trial](alpine_9119_freight_left_bay.md)

## Fixture and sequence

Freight Weigh Station is a scratch Alpine layout at unindexed lab slot 9119. It has 12 bodies, 11 counted targets, quota 10, 11 rounds and 6/9-shot star limits. A low wooden pallet p01 carries apple can p03 and red jam p04, both counted. Lab arm A grants a heavy ball on absolute shot four. Lab arm B omits that grant. The two decoded fixtures differ only in ball_sequence. Their source, catalogue and physics settings are shared.

| Shot | First reported product in both arms | Newly credited in both arms | Cumulative |
| --- | --- | --- | ---: |
| 1 | p05, apple can | p06 and p12 | 2 |
| 2 | p10, soda can | None | 2 |
| 3 | p02, orange jam | p02 | 3 |

All six fired projectiles were normal, with measured mass approximately 0.45. No shot observer recorded a heavy projectile. The sequence identifies p10 as the first reported contact on shot two and records the changed pallet and load states at the following settled boundary. It does not identify which subsequent collision cracked the pallet or moved p04. The crate stayed live and uncredited. At the second boundary, p04's center was 0.041 m below the pallet center in pallet-local coordinates, compared with about 0.380 m above it before the shot. It remained below that center at the third boundary. The counted p03 center remained above the pallet top and within its local footprint.

Stock strict no-shot settling ran separately at 210 and 1,200 ticks on each exact fixture. All four checks passed with a 0.08 mm endpoint displacement, 0.00° maximum tilt, zero damage or removals and READY. These checks cover no-shot stability. The later shot-two displacement was recorded in the full-scene contact traces.

## Receipts and reproduction

The run used source 4c4654980b149cb610eabd3a9b7200b6b0debf0e, tree 8d7be0dcfc00d705b9373236026b755b0fba51e5 and Linux Godot 4.6.stable.official.89cea1439 at fixed 60 FPS. The engine SHA-256 is 9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898. The launcher verified 1,146 scoped Git blobs before and after the measuring sequence. Import, the four strict settles and both three-aim observer processes exited zero. The observer logs contain stock exit-time resource diagnostics after their results. The lab fixture, private project and writable stage caches were removed.

After archive extraction, run these offline checks. The snapshot `README.md` and `observer/REPRODUCE.md` retain the frozen input and original gate. For a native repeat, use the commands in `observer/REPRODUCE.md` with fresh paths. The setup and recorded commands under `evidence/` preserve the original scratch paths. The archive SHA-256 is `5230ca41cbe83bdb4924b4e59e21bd54091c434b9e3a7641c0b098d53dbedb28`. [Evidence archive](alpine_9119_freight_weigh_station/receipts.tar.gz)

    sha256sum -c RECEIPT_SHA256SUMS
    python3 -B observer/run.py verify
    python3 -B verify-native.py

## One possible recovery

Move only the two-can stand p10/p12 together into a left-side deck bay so the intended normal approach to its base does not point through the pallet. Keep the pallet, loads, quota and fourth-shot grant as authored. This addresses the observed state change after the opening contacted p10. It does not assume p10 physically struck the crate. A new static freeze would need to verify support, visibility and the revised intended lane. The next measurement would first test whether a newly frozen prefix ends with the pallet intact and loaded. No alternate aim, recovery fixture or native retest is part of this receipt.
