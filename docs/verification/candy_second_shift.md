# Second Shift levels 121–125

The five layouts add a campaign page using the existing Candy Works scene. The published range is contiguous from 1 to 125. Second Shift is locked until the player completes Alpine Return. A save that had already cleared 120 resumes on 121.

## Stability and exact routes

The candidate batch ran Godot `4.6.stable.official.89cea1439` on Linux at fixed 60 FPS. Both stock strict settlement windows left each layout undamaged and READY with no removals. Lite used beam 3 and five aim points per product. Full used the stock full scene with beam 1 and one aim point per product, with the HUD disabled for solver runs. Separate exact replays in both modes reproduced the search counts and earned three stars with the base cannon.

| Level | Maximum displacement over 210 and 1,200 ticks | Lite credits after each shot | Full-scene credits after each shot |
|---|---:|---|---|
| 121 Pastry Counter | 0.00 mm | 4, 8 | 4, 6, 8 |
| 122 Counter Check | 0.06 mm | 2, 3 | 2, 3 |
| 123 Cooling Loop | 0.07 mm | 4, 7 | 3, 5, 6, 7 |
| 124 Tray Service | 2.30 mm | 4, 9 | 3, 7, 9 |
| 125 Gold Sieve | 0.42 mm | 2, 3, 5 | 1, 3, 5 |

Pastry Counter's recorded full route opens at the central rear stack and finishes on the two sides. Counter Check opens in the raised right lane and finishes in the left aisle. Cooling Loop wins in four shots with the 90° table step between nonterminal shots. Tray Service keeps the protected tray and clears all nine counted sweets. Gold Sieve reaches the third-shot Burst grant and gains its final two credits on that shot. These prefixes measure recorded wins. Alternate opening choices, impact order and a no-Burst control are separate experiments. [Lite solutions](../../tests/gameplay/solutions.json) · [Exact full-scene aims](../../tests/gameplay/candy_second_shift_real)

[Candidate batch receipts](candy_second_shift/receipts.tar.gz) preserve the sealed inputs, exact proof values, all 31 native process results and the cleanup receipt. Both the before and after manifests verified 1,149 stock files. Archive SHA-256 `b33fea871c97da89cd74370fc59cd58d9514188dea509fc7f6519dee538f56c2`.

## Campaign integration

The integrated project passed all 16 standard headless suites, including 125 stability checks and verification of every recorded hash against physics `78fe3be32d234165`. All 125 saved routes replayed at three stars with zero stale hashes and no failures. The five new full-scene routes reproduced the same credit prefixes on the generated campaign data.

The old-save smoke loaded a private save completed through 120, opened the real map and clicked its Play button. Router opened Candy Works level 121 at READY with zero shots. All 475 coins and the save and settings bytes were preserved. The initial external test driver hit an early autoload compilation error. Its corrected runtime-bound driver passed with the same integrated game files. [Suite, campaign replay and navigation receipts](candy_second_shift/integration.tar.gz)
