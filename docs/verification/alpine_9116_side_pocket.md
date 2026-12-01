# Side Pocket stopped before the bank shot

Both Side Pocket lab fixtures passed strict stability. The two exact normal-shot openings matched across the arms, but both missed the preregistered staging gate. The first shot credited the orange jam too early and moved the iron screen outside tolerance. The second added no credit. Neither arm attempted the third shot.

A separate follow-up moved the Bounce grant to shot two and aimed at the measured iron pose after the first shot. It verified an earlier red-jar contact and a scoring difference on that exact route. [Second-shot comparison](alpine_9116_side_pocket_shot_two.md)

## Frozen comparison

Side Pocket is a separate scratch 9116 layout with an angled iron screen (`p01`), red jam catcher (`p02`), blue reference (`p03`), low sandbag guard (`p04`), orange jam (`p05`), and blue opening soda (`p06`). Its goal requires both jam targets. The Bounce-grant fixture adds `ball_sequence {"3":"bounce"}` to the ordinary fixture. All remaining decoded fields match. The run used full scenes with the HUD disabled, stock gameplay and physics, Godot 4.6, and the runtime files from `76913258d49058143c9f46d661bab81727d5d896` (tree `728b275a71182d05bed4a635f2948d4e77b08a2c`). [Receipts](alpine_9116_side_pocket/receipts.tar.gz)

| Input | SHA-256 or exact float32 words in big-endian x/y/z |
| --- | --- |
| Bounce grant on shot three | `9afaf5300170c3ed09381215fd8167c2ee883591c20b4ca65fcce62208db25e0` |
| Ordinary throughout | `3101791a8562bb9cba88da358998df4f0683646d8a7a79a04f4706e5b30d062b` |
| Exact aim JSON | `b19a5d22738fe34ddd2cbec10a10b2253387521e1e3a180d51c040d9236bd227` |
| First aim at the blue soda | `3f0000003f846a7f3f47ae14` |
| Second aim at the orange jam | `3f3333333f7851ec3efae148` |
| Conditional iron-screen aim | `3e23d70a3f7ae148be5b4113` |

## Native readback

| Arm | 210-tick strict settle | 1,200-tick strict settle | After shot one | After shot two |
| --- | --- | --- | --- | --- |
| Bounce grant on shot three | PASS, 0.16 mm | PASS, 0.16 mm | READY, `p05` credited | READY, still only `p05` |
| Ordinary throughout | PASS, 0.16 mm | PASS, 0.16 mm | READY, `p05` credited | READY, still only `p05` |

- All four stock settles reported 0.00° maximum tilt with zero damage or removals. Both replays fired two normal balls with identical first-contact projections, credited and gone rosters, and settled bank poses. [Receipts](alpine_9116_side_pocket/receipts.tar.gz)
- `p06` was the first reported contact at frame 32 (+9 from launch). The first shot credited `p05` at frame 87 (+64), with its destruction flag false. At its first READY boundary, both arms had `p05`, `p06`, `p07`, and `p09` gone, with only `p05` credited. The gate required `p06` gone and zero credit at that boundary, followed by the first credit for `p05` at the next boundary. [Receipts](alpine_9116_side_pocket/receipts.tar.gz)
- After shot one the undamaged iron screen `p01` was at `(0.236361, 0.979999, −0.402553)` m, 35.295 mm and 2.139° from its authored pose. The allowed differences were 10 mm and 2°. Its recorded pose was identical after shot two. The other three bank actors stayed within tolerance. [Receipts](alpine_9116_side_pocket/receipts.tar.gz)
- The second shot first reported Platform at frame 212 (+15). The next READY boundary had the same gone and credited rosters. The count sequence stayed `[1,1]` on both arms. The test ended at that gate. The planned screen-to-catcher contact sequence and Bounce scoring contrast remain hypotheses for this layout. [Receipts](alpine_9116_side_pocket/receipts.tar.gz)

The extracted archive verifies offline with `python3 -B readback.py`. It includes frozen fixtures, exact aims, the static sketch and verifier, the observer and launcher, the import and source receipts, six native logs, two exact traces, and cleanup. The terminal digest is `eebf748c9901b33946c8aa4a95310f2912d9f05d29656e0f7766f0040fbd74ba`. Archive SHA-256 is `4bdfc6cb1e534316a8e6836bce045ad086d5f12fb2e1fe0e3210b1f33015ea48`. [Receipts](alpine_9116_side_pocket/receipts.tar.gz)
