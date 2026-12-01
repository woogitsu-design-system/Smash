# Freight left-bay opening reached p10 and missed the pallet gate

Moving the two-can stand to the left bay produced the intended first reported contact with `p10` on shot two. Both exact full-scene replays counted `[2,6,7]` and returned to READY after three normal shots. The pallet cracked and lost a load on shot one, ending the comparison before shot four. [Original pallet staging trial](alpine_9119_freight_weigh_station.md)

## Matched observations

| Shot | First reported product in both arms | Newly credited in both arms | Cumulative |
| --- | --- | --- | ---: |
| 1 | p05, apple can | p03 and p09 | 2 |
| 2 | p10, soda can | p07, p10, p11 and p12 | 6 |
| 3 | p02, orange jam | p02 | 7 |

The two successor fixtures differ only in the shot-four heavy grant. Compared with the first Freight Weigh Station layout, only the p10 and p12 positions moved. The pallet p01 and loads p03/p04 kept their authored poses. Only the shot-two aim changed. The relocated fixture starts with a 0.0443 projected visibility fraction for p07, below the prior all-target criterion of 0.30. Both traces nevertheless credited p07 on shot two. They supply no all-target visibility pass.

The left-bay traces match in credited and gone sets, pallet state and reported first contacts. The first shot had already cracked the counted wooden pallet p01 and knocked the counted apple can p03 off the assembly. At the second READY boundary, p01 and the remaining load p04 had the same observed pallet-state records as after shot one. p04 remained aboard after shot three. The earlier layout had matched counts [2,2,3], with pallet damage and one displaced load first recorded after shot two. The first-contact callback identifies the reported product. The recorded states cannot identify the intervening collision chain.

Stock strict no-shot settling ran separately at 210 and 1,200 ticks on each exact fixture. All four checks passed at 0.12 mm endpoint displacement, 0.00° maximum tilt, zero damage and removals, and READY. The full-scene observer fired three normal balls per arm with no boosts or physics changes. The stock source, renderer configuration and protected inputs outside the private lab fixture stayed fixed. These traces provide no heavy comparison, solver result, or calibrated board.

## Evidence

The run used commit 4c4654980b149cb610eabd3a9b7200b6b0debf0e, tree 8d7be0dcfc00d705b9373236026b755b0fba51e5, and Godot 4.6.stable.official.89cea1439 at fixed 60 FPS. The engine SHA-256 is 9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898. All 1,146 scoped Git blobs verified before and after the measuring sequence. Import and all six measurement processes exited zero. The terminal receipt and independent readback confirm that no fourth-shot process ran and the private fixture, project and stage caches were removed.

After archive extraction, verify the inputs and raw stages offline with the following commands. `README.md` records the static visibility limitation and staging criterion. `staging/REPRODUCE.md` describes a repeat using a fresh import. Paths in the stored launch receipts refer to the original scratch run. The archive SHA-256 is `d7f5688fe507b13ca9ac1e5cda9147a9dfe70bff647db05f3501d5ef4f4f3e7f`. [Evidence archive](alpine_9119_freight_left_bay/receipts.tar.gz)

    sha256sum -c RECEIPT_SHA256SUMS
    python3 -B staging/run.py verify
    python3 -B verify-native.py
