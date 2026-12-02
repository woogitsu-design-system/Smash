# Both Three Heights routes worked with synthetic portrait touch

Both fresh stock full-scene runs on authored Three Heights 9115 won in three shots with three stars. The real HUD in the 540×960 headless viewport started at READY with 0/4 and eight rounds. Both runs reached READY at 2/4 with seven rounds, then at 3/4 with six rounds. Each ended at 4/4 with five rounds.

| Route | Named targets | Newly credited by shot | Opposite pair spared |
| --- | --- | --- | --- |
| Left then center | p01, p08, p03 | p01 and p07 / p08 / p03 | p05 and p06 |
| Right then center | p05, p08, p03 | p06 and p05 / p08 / p03 | p01 and p07 |

The spared cans remained live and undamaged within 3 mm and 1° of their starting poses. Each gesture used a press, a 12 px horizontal drag to the projected live can center, and an uncanceled release on successive physics frames. Each release cleared touch ownership, spent one ordinary round and reported contact with the named can first. All credits recorded `destroyed=false`. [Raw inputs and process receipts](alpine_9115_three_heights_portrait_touch/receipts.tar.gz)

| Route and shot | Release canvas px | Emitted aim, big-endian XYZ binary32 | First reported contact |
| --- | --- | --- | --- |
| Left 1 | (141.987, 575.446) | `bf4855493f8934863ed68280` | p01, +11 ticks |
| Left 2 | (274.460, 463.337) | `3cf0786f3fd69ceabe3852c0` | p08, +13 ticks |
| Left 3 | (273.273, 584.252) | `3ca01e5f3f896ec03f2b8398` | p03, +9 ticks |
| Right 1 | (374.484, 585.583) | `3f1d9ea83f89663c3f2b5940` | p05, +10 ticks |
| Right 2 | (274.458, 463.348) | `3cf082d13fd69d63be384e20` | p08, +13 ticks |
| Right 3 | (273.271, 584.182) | `3ca01eb23f896e973f2b8390` | p03, +9 ticks |

The stock screen-ray hit and public aim solution passed at each release. All six emitted aims were 151.6–155.0 mm from the published world-space center aims, consistent with the viewport ray meeting the front of each can. The same side and center credit sequences held at the measured canvas points. Physical phone input, rendered readability and tolerance to other touch points remain unmeasured. [Published world-space proof](alpine_9115_three_heights.md) · [HUD startup guide](alpine_lab_play.md)

The one stock import and one observer process exited zero on `cda6aee926a670b0e9ef343f2d9a0935334559ec`, with Godot 4.6 stable and fixed 60 FPS for the observer. The exact fixture SHA-256 is `4cd572bc4910a4472bd8d8706a060b4e185be231e8666f0537762bc2339aea8d`. The two scenes and private project were released, the fixture overlay was removed, and 1,189 pinned paths were verified before and after the probe. The observer logged an ObjectDB leak warning and 20 resources still in use at shutdown. The archived receipt includes those messages and both process exits.

Verify the archive SHA-256 `949b6f1b191f322e06d2f0ad091e721d34168986a41c2bbb1fe5b15d04870b0e`, then extract it and follow `REPORT.md` for offline readback. The terminal SHA-256 is `8df103d0e24b01e3ab24317725b7c58010f2ea8495ad8ced822281ca084dc7f1`. [Portable receipts](alpine_9115_three_heights_portrait_touch/receipts.tar.gz)
