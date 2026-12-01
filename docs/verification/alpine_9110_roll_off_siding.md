# Roll-off Siding moved the front tin and missed the staging gate

Both ordinary shots first reported the sideways tin `p06`. The direct low shot cleared it and the rear tin `p07`. The off-center staging shot left the front tin on the deck, cleared the rear tin and moved the shelf by 195 mm. The staging gate withheld the repeat low aim. The sideways tin met the preregistered motion threshold while it was still live. [Raw receipts](alpine_9110_roll_off_siding/receipts.tar.gz)

## Frozen comparison

The exact scratch fixture is an Alpine lab with four counted peanut tins and a four-piece quota. A sideways tin rests on a low ice shelf in front of a second tin on its own pallet. The test reused the authored layout and rebound only its ID to 9110. Its SHA-256 is `3b882ed4a8f33df7e259e7c33f200334b4757be560c77be74d4c06e89760c18e`. The full stock scenes used HUD off and base energy with ordinary balls in separate processes at fixed 60 FPS. The source was `984ef8fe91fcf4999f1dd8f1fa2221a94798ef96` and the engine was Godot 4.6. The initial READY snapshots matched exactly. Both strict settles reported 0.00 mm of displacement, 0.00° tilt, zero removal or damage and READY at 210 and 1,200 ticks. [Fixture, exact aims and stock receipts](alpine_9110_roll_off_siding/receipts.tar.gz)

The staging gate required a first report of `p06`, `p06` as the sole new credit and gone, intact live `p01` within 10 mm of its start, and intact live uncredited `p07` at the first settled READY. Only then would the staged process repeat the exact direct low aim. The higher shortcut remained outside the frozen pair. [Frozen plan and runner](alpine_9110_roll_off_siding/receipts.tar.gz)

## Measured shots

Both shots launched at local physics frame 24. The projectile emitted its first contact at frame 34 in both arms. The observer records the first reported collider and counted removal events. Later contact order remains unmeasured. [Native traces](alpine_9110_roll_off_siding/receipts.tar.gz)

| Arm | Exact aim, float32 words in x/y/z order | First report | Credits, in event order | Gone at READY |
| --- | --- | --- | --- | --- |
| Direct low | `bf11eb853fab851fbf1eb852` | `p06` | `p06` at 73, `p07` at 96 | `p02`, `p06`, `p07` at frame 103 |
| Off-center shoulder | `bf3333333f9ae1483ef0a3d7` | `p06` | `p07` at 83 | `p07` at frame 117 |

- The removal events all carried `destroyed=false`. The direct arm finished at 2/4 and also lost the uncounted rear pallet `p02`. The off-center arm finished at 1/4 with the damaged `p06` still live. Its shelf `p01` survived undamaged, with 194.973 mm center displacement. The rear target was already gone. The second staged shot never entered the queue, leaving the proposed first-contact access contrast unmeasured. [Native READY snapshots](alpine_9110_roll_off_siding/receipts.tar.gz)
- The shot produced 93 consecutive live `p06` pose samples. At physics frame 58, the body simultaneously reached 0.685227 m rearward from launch and +33.641° of net rotation about the initial world X axis. This is the first sampled pass of the 0.25 m and 30° thresholds. The sample shows translation and axial rotation while the tin is still live. It cannot establish continuous rolling contact with the shelf. [Live pose trace and derived readback](alpine_9110_roll_off_siding/receipts.tar.gz)

## Retained verification

All four native processes exited zero and the fixture and 1,146 scoped source blobs were verified on cleanup. The launcher itself exited 1 in its post-run Python assertion. Godot recorded 4.276395320892334 m for the gone rear tin's displacement. The original Python binary64 readback returned 4.276395035872166 m, a difference of 0.285 µm against a 0.100 µm readback tolerance. The archived offline reader reproduces Godot's binary32 result exactly for the shelf and rear tin and confirms the native gate outcome. The original exit, verifier, logs and traces are preserved. No native rerun was needed. [Original and derived receipts](alpine_9110_roll_off_siding/receipts.tar.gz)

After extracting the receipts, run `sha256sum -c SHA256SUMS` and `python3 -B readback.py | cmp - derived-readback.json`. The original terminal SHA-256 is `19e5601202bfc841aca0f1f5c847f0e060494386e46a82ee31402bc6ab1f4f7b`.

Receipt archive SHA-256 `91817d2bef8a190d4bec45b41e41f843203cf659f71b6e29820647d804c4c7fa`.
