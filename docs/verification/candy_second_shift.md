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

## Opening portraits

All five stock scenes reached READY at tick 70 with the full HUD and zero shots. The raw frames use 540 × 960 pixels under Vulkan Forward Mobile with llvmpipe on Linux. The capture used the exact characterized candidate layouts. Each run started with fresh private state and used the stock camera and lighting. [Portraits and native receipts](candy_second_shift/portraits.tar.gz)

| Level | What the opening shows | Visible 3D draws |
|---|---|---:|
| 121 | Separate foreground sweets and a raised central target above the packaging | 29 |
| 122 | A tall screen partially hides the left macaron, leaving the right jar clearly visible | 24 |
| 123 | Bright ice stations shelter a low slab, and rim arrows mark the turning table | 31 |
| 124 | The shield and hint mark the candy-apple tray. Only a shallow strip of chocolate shows behind it. | 28 |
| 125 | A raised gold sweet sits on the jelly stand, apart from the iron hub and low gold pieces. The HUD shows the current ordinary shot. | 27 |

The software render shows dark streaks across the foreground marshmallow on 123, plus smaller dark marks on several flat-color candy surfaces on 124 and 125. The historical marshmallow render shows a smooth pink surface with a cream band. Physical-device appearance is unmeasured. [Historical product render](../screenshots/products/candy_products_in_world.png)

![Five Second Shift openings from Pastry Counter through Gold Sieve](../screenshots/gameplay/candy_second_shift_openings.png)

## Product texture sampling

The archived Cooling Loop opening at tick 70 showed dark streaks on the front marshmallow. A fresh stock capture reproduced the archived PNG byte for byte. The treatment changed only the shared product albedo sampler from anisotropic mipmap filtering to linear mipmap filtering. Both captures used Godot 4.6 stable, Vulkan Forward Mobile on llvmpipe, and the same zero-shot READY state, camera, twelve bodies and 31 visible 3D draws.

The marshmallow crop contained 509 dark pixels out of 1,702 in the control and zero in the treatment. A pixel counted as dark when every RGB channel was below 45. The printed lollipop label crop changed in 2,293 of 2,496 pixels, with mean absolute RGB differences of 5.18, 3.35 and 3.72 on the 0–255 scale. Its printed shapes remain recognizable with slightly softer fine lines. Pixel behavior was measured on this Linux software renderer. [Exact frames and reproduction inputs](candy_second_shift/albedo-sampler-receipts.tar.gz)

A separate private import from the 130-level campaign tested the exact treatment shader. The product catalogue checks passed, and all 130 existing solution hashes matched the current physics.
