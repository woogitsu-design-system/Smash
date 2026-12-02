# Candy Works 136–140 · Mobile opening portraits

![The five Candy Works opening views](../screenshots/gameplay/candy_second_shift_136_140_openings.png)

All five landed campaign boards were captured once at no-shot READY tick 70. Each uncropped frame is 540 × 960 from the stock root window, using Godot 4.6 stable with Vulkan Forward Mobile on llvmpipe. The stock camera and HUD were active. The observer verified matching pre- and post-draw state and recorded zero clipped HUD bounds in all five frames.

| Opening | HUD | Visible 3D draws | What is visible in the frame |
| --- | --- | ---: | --- |
| 136 Sample Counter | 0/3, 6 ordinary | 24 | The foreground cupcake tray and green tub are distinct. The raised macaron stack stands apart on the right, and the foreground tub partly covers its base. |
| 137 Drop Shutter | 0/4, 8 ordinary | 24 | The macaron rises above a purple box. The box hides most of the rear jar, with only a sliver of red cap and glass visible on the left. The cupcake shelf is distinct on the right. |
| 138 Quality Hold | 0/3, 7 ordinary | 25 | The shield and “Keep it on the table!” hint are visible. The floating marker points to the gold sample, which is partly hidden by the green tin. Both raised chocolate stacks show above their weights. |
| 139 Split Spread | 0/4 tagged, 8 with Burst next | 26 | Pink macarons group on the left and green tubs on the right. The purple box and candy-apple tray are visible in front. The top counter uses a pink tagged-goal icon, and the ammo pill shows the orange Burst icon. |
| 140 Closing Bell | 0/14, 12 ordinary | 35 | The foreground jar, cupcakes and chocolate remain distinct. The raised macarons and purple box mark the two low iron gates. The gold sample at left and the green tub at right are partly concealed behind the taller goods. |

The five frames establish opening appearance at this stock viewpoint. Shot access, physical touch behavior, and hardware or private APK rendering remain unmeasured.

## Custody and reproduction

The capture used merged main `61f8dcc6b95e8a26c7cb2154aba1accd48444b3f`, tree `585f2c99f5d729fc2e2587b3556fea538ed774af`. One isolated import and five serial render processes completed. The runner verified all 1,189 pinned paths and released the private runtime. The seal retains exact fixture bytes, process settings, raw PNGs and logs, pre- and post-draw receipts, and the cleanup terminal. The reduced contact sheet is derived from these same uncropped PNGs.

The capture tape's first offline reader selected Xvfb's `-s` flag while locating the observer. The independent reader checks the full argv against the sealed command and verifies Godot's `-s` immediately before its user-argument separator. The original input seal and raw capture receipts are preserved.

With the merged Git object and the sealed local toolchain available, extract the archive to a private directory and run:

```sh
sha256sum -c CONTENTS.sha256
python3 -B verify_receipts.py --repo "$REPO" --inputs inputs --evidence evidence | cmp - readback.json
```

Generate the reduced five-column contact sheet from extracted raw evidence:

```sh
python3 -B contact_sheet.py evidence candy-works-136-140-openings.png
```

[Raw PNGs and sealed capture receipts](candy_second_shift_136_140_openings/receipts.tar.gz) · [Full chapter replays](candy_second_shift_136_140.md)

The original five-frame sheet shows the opening layout at the chapter’s launch. The later level 137 pair records the widened jar edge in the same camera. [Drop Shutter comparison](candy_137_jar_readability.md)
