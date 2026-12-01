# Return Bay at first READY after shot three

The left panel shows Bounce with blue soda `p03` still on the deck after red jar `p02` was credited. The right panel shows Normal with the red jar still on the deck after the blue soda was credited. Normal contacted the red jar at tick 250 and the jar remained uncredited. Both panels show **5/7** and seven rounds. The images use the original count goal. The separate two-jar goal has its own scoring and direct-route trials. [Original quota-seven comparison](alpine_9116_return_bay.md) · [Two-jar scoring comparison](alpine_9116_return_bay_jam_goal.md) · [Direct ordinary-ball route](alpine_9116_return_bay_direct.md)

![Bounce and Normal at first settled READY after shot three in Return Bay](../screenshots/gameplay/alpine_9116_third_ready.png)

| Arm | READY / pre-draw / post-draw physics tick | Third-shot reported product contacts | New credited product |
| --- | --- | --- | --- |
| Bounce | 283 / 283 / 283 | p01 at 243, p02 at 245 | Red jar p02 |
| Normal | 342 / 342 / 342 | p01 at 243, p03 at 248, p02 at 250 | Blue soda p03 |

The stock camera position, orientation and field of view matched across the draws. Both were captured on the first settled READY tick after the third identical aim. The replays matched their headless records for launch cadence, ordered product contacts, credited and gone sets, settled Float32 poses, and queue waits. The exact draw ticks were measured during capture. The original headless study records the phase and queue waits. Its proposed Normal catcher-exclusion gate failed. These frames show the resulting difference in which product was credited. [Original native trace](alpine_9116_return_bay.md)

## Capture scope

Both uncropped 540 × 960 frames used Vulkan Forward Mobile on llvmpipe at fixed 60 FPS. The contact sheet uses 270 × 480 tiles. The full-scene simulation viewport draws a larger HUD and clips the top row at the right edge. The quota and ammunition remain readable. The visible ammo icon refers to the ordinary ball for the next shot. The observer separately confirmed the shot-three Bounce cue after the second shot. [Earlier exact READY and HUD comparison](alpine_9114_first_ready.md)

The first capture attempt stopped before saving a frame when the observer assigned the freed jar to a typed product body before checking validity. The corrected observer holds the lookup as a Variant until the validity check and gives the rotation readback an explicit Quaternion type inside that guard. Both corrected arms exited zero on their first launch. The launcher removed the lab fixtures and rechecked all 1,146 scoped Git blobs. [Capture receipt](alpine_9116_third_ready/capture-receipt.json)
