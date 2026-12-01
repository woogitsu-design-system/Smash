# Three Heights 9115 verifies two ways to leave a pair

Two exact ordinary-ball routes reached three stars after three shots on the same authored fixture. Both scored the prefix [2,3,4]. The left opening left both right cans in place, and the right opening left both left cans in place. All four spared bodies had the same recorded position, rotation and undamaged state at the beginning and end of their respective runs. [Raw receipts](alpine_9115_three_heights/receipts.tar.gz)

## Fixture and method

Three Heights has six counted blue cans in three separate pairs. One uncounted wooden crate supports the left upper can, and one uncounted ice post supports the tall center can. The right pair is grounded. The quota is four, with eight ordinary rounds and four- and six-shot star thresholds. The stock strict 210- and 1,200-tick checks both ended READY with 0.03 mm maximum displacement, 0.00° tilt and zero removals or damage. The separate full-scene arms recorded identical untouched starts. [Exact fixture and preflight](alpine_9115_three_heights/receipts.tar.gz)

This scratch 9115 fixture has SHA-256 `4cd572bc4910a4472bd8d8706a060b4e185be231e8666f0537762bc2339aea8d`. The earlier Ice Switchbacks archive uses the same lab ID for a separate fixture. That board contains ten counted ice bodies and has quota nine. Its profile result remains separate. [Ice Switchbacks archive](alpine_9115_ice_switchbacks.md)

## Measured courses

| Course | Opening and recorded credit order | Shared follow-ups | Stock finish |
| --- | --- | --- | --- |
| Left then center | p01 aim `bf4ccccd3f846a7f3e8a3d71`, first reported p01, credited p01 then p07 | First reported and credited p08, then first reported and credited p03 | 4/4, three stars, five rounds left, p05 and p06 live and uncredited |
| Right then center | p05 aim `3f2147ae3f846a7f3f051eb8`, first reported p05, credited p06 then p05 | First reported and credited p08, then first reported and credited p03 | 4/4, three stars, five rounds left, p01 and p07 live and uncredited |

The stock observer recorded the same exact binary32 center aims in both worlds, `3cf5c28f3fd3c6a8bea8f5c3` for the upper can p08 and `3ca3d70a3f846a7f3f051eb8` for floor can p03. Each course skipped the second side aim after its can earned credit in the opening. The traces retain first-contact and credit event order. The uncounted center post p04 went out in both worlds, and left crate p02 went out in the left course. Each counted event recorded `destroyed=false`. These signals describe the courses and their outcomes. The intermediate body-contact sequence and manual phone input remain unmeasured. [Native traces](alpine_9115_three_heights/receipts.tar.gz)

## Evidence and cleanup

The run used stock full scenes with HUD off, ordinary ammunition and fixed 60 FPS in Godot 4.6. Source was `0a742e38d78b93f310c56a761770eb4d6f1df682` and its scoped tree contained 1,149 verified blobs. The one private import and all four native stages exited zero. The launcher removed the fixture and released the project and private process state after postflight. [Process and cleanup receipts](alpine_9115_three_heights/receipts.tar.gz)

After extracting the receipts, run `sha256sum -c SHA256SUMS` and `python3 -B readback.py | cmp - verified-readback.json`. The terminal SHA-256 is `dfe412385533d97be3e13365385658e6b94e52b9fa51207bf56fbdf4dc1b6e39`. The archive SHA-256 is `1641010a9739c3fe73abf1fe7fe87fb44ecf7798a90e92f1c5343b8e6bd328f3`. [Portable exact evidence](alpine_9115_three_heights/receipts.tar.gz)

The public desktop guide also reached READY with the normal HUD. Both exact routes won on an independent stock full-scene replay using the guide’s extracted fixture and runtime. [Desktop guide](alpine_lab_play.md) · [Startup and stock replay receipts](alpine_9115_three_heights/guide-receipts.tar.gz)
