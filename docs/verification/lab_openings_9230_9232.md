# Inventory and shared-opening prototypes

These unindexed fixtures are separate tests of opening choices. Native measurements used Godot 4.6 stable on Linux.

## Load or Lanes 9230

The board has six grounded counting products and a five-credit objective. Both strict windows returned READY with no damage or removals, 0.00 mm maximum displacement and 0.00° maximum tilt. Stock saved profiles began each fresh run with one owned Heavy. The Heavy and ordinary shots at the fixed crate aim reproduced the same launch ray and exact first contact point.

| Opening | First product | First READY |
| --- | --- | --- |
| Crate with Heavy | p01 | p01 destroyed and credited. The Heavy charge was spent. All five remaining products kept their opening positions. |
| Crate with Normal | p01 | No credit. p01 remained live and damaged, 340.829 mm from its opening position. One Heavy remained. |
| Front tin with Normal | p06 | p06 and p03 credited as falls after additional reported entries on p02 and p03. p01 stayed live and undamaged. One Heavy remained. |

Each arm used one shot and returned with six rounds. The tin shot gave two credits and exceeded the planned sole-p06 mask. The matched crate comparison established a difference in charge consumption and scoring at the tested aim. The arms stopped at the first READY, with no suffix shots. [Exact inputs, inventory, positions and raw receipts](lab_openings_9230_9232/heavy-openings-receipts.tar.gz)

### Both three-shot finishes

Two fresh Full worlds repeated the tested opening masks, poses and inventory. Both followed with the same exact left and right Normal aims and reached 5/6 and three stars with four rounds left.

| Opening | New credits on each shot | Final spare | Heavy charges left |
| --- | --- | --- | --- |
| Heavy toward the crate | p01, then p02 and p03, then p05 and p04 | p06 live and undamaged | 0 |
| Normal toward the front tin | p06 and p03, then p02, then p05 and p04 | p01 live and undamaged | 1 |

Both left shots first reported p02. The Heavy route also needed p03 from that shot. The Normal route had already credited p03 at the opening. The last shot reported p04 first in both worlds, with p05 credited before p04. The live geometry checks included the credited departing bodies whenever they still had collision. [Exact inputs, inventory, credit timing and raw finish receipts](lab_openings_9230_9232/two-finish-receipts.tar.gz)

### Both 9230 routes in Lite

Each of the three exact shot words, launch origins and velocity vectors matched Full. Both fresh Lite runs reproduced every cumulative credit mask, first reported product ID and the 3★ victory with four rounds left. The Heavy route spent its charge and left p06 live and undamaged. The Normal route kept its charge in memory and on disk and left p01 live and undamaged.

Both verdicts arrived 98 ticks after the final launch in Lite and 144 ticks after the final launch in Full. The headless comparison covers the fixed shots and saved stock inventory. [Exact inputs, inventory readback and raw Lite receipts](lab_openings_9230_9232/heavy-lite-transfer-receipts.tar.gz)

## Shared Islands 9231 and 9232

The first draft placed two left tubs 18.240 mm into each other's footprint. The stock layout builder lifted p06 onto a narrow part of p05, outside the support region for p06's center. The validator rejected the draft.

The follow-up moved only p05 by 130 mm in Z. The builder grounded p06 and the left tubs gained a 46.08 mm seam. The closest two different islands retained a 170 mm footprint gap. Both side approaches remained visible in the static model. The exact p01 ray was already exposed at startup, so the common sequence tests scoring order. The late side paths depend on the actual 3/6 board state.

### The measured common opening

Both strict windows passed on 9232 with all nine bodies and no damage or removals. The first fixed Normal reported and destroyed p03. The second reported p01 and credited p02 before p01. At frame 155 the board returned to READY at exactly 3/6 with six rounds. Both whole side groups remained live, undamaged and uncredited. The maximum measured side displacement was 0.000467 mm and the peak sampled angular change was 0.0°. The two Normal shots reached the agreed handoff before the third center word was needed. [Static rejection, corrected fixture and raw common-opening receipts](lab_openings_9230_9232/shared-islands-center-receipts.tar.gz)

### Both side finishes after the same opening

Two fresh Full worlds matched the measured 3/6 center handoff, including the credit order, first reports and all body poses within the prescribed tolerances. The next two Normal shots scored the chosen whole island. Each run reached 6/6 and three stars with four rounds left.

| Side | First products on the two side shots | New credits on those shots | Whole opposite group left live, undamaged and uncredited |
| --- | --- | --- | --- |
| Left | p04, p05 | p04 and p06, then p05 | p07, p08, p09 |
| Right | p09, p07 | p09, then p08 and p07 | p04, p05, p06 |

The left sequence skipped the fixed p06 aim because p06 already scored from the p04 shot. The right world reached victory before its p08 aim. Maximum sampled opposite-side displacement was 0.000467 mm on the left route and zero at recorded precision on the right route. Both recorded 0.0° peak angular change. [Exact shot words, whole-group survival and raw finish receipts](lab_openings_9230_9232/shared-islands-finish-receipts.tar.gz)

### Both 9232 side finishes in Lite

The four exact Normal shots in each route reproduced every Full credit mask, first reported product and ordered credit callback. Both won 3★ with four rounds left, and each left its full opposite island alive, undamaged and uncredited. The left route reached 1, 3, 5 and 6 credits. The right route reached 1, 3, 4 and 6.

The first three shot-to-boundary offsets matched Full. After the fourth launch, Lite reached its terminal boundary at 63 ticks on the left and 75 on the right, compared with 73 and 113 ticks in Full. The exact launch vectors and relative credit and first-contact frames matched. [Exact inputs, whole-group survival and raw Lite receipts](lab_openings_9230_9232/shared-islands-lite-receipts.tar.gz)

## Mobile opening portraits on Linux

Both stock openings reached READY before any shots in a single Linux Forward Mobile run. The two uncropped 540×960 frames show the level, goal, ammo and Pause. No checked HUD control overlapped another control or was clipped.

| Board | Visible draw calls | Opening HUD | Adjacent projected collider-envelope gaps |
| --- | ---: | --- | --- |
| 9230 | 25 | 0/5, seven Normal rounds, separate badge for one owned Heavy | 10.19 px, 26.59 px |
| 9232 | 27 | 0/6, eight Normal rounds, Booster button hidden | 10.44 px, 21.46 px |

The crate and front tin on 9230 are distinct. The rear cans remain recognizable with part of each body covered. On 9232 the left tubs, tall center stack and smaller right stack read as three groups. The rear center tub lacks a clear separate silhouette behind the front carton and stack.

An earlier observer stopped during setup because the stock save omits zero-count booster keys. The successful observer treated absent save keys as zero and checked the result against the live stock inventory. The archive retains the exact fixture and observer, original PNGs, raw logs with texture conversion and shutdown diagnostics, and offline readback. The run sampled Linux Xvfb with software Vulkan. Physical-device rendering, performance and touch remain unmeasured. [Original portraits and raw Mobile receipts](lab_openings_9230_9232/mobile-portraits-receipts.tar.gz)
