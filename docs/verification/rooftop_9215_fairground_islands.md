# Fairground Islands 9215 · mirrored openings and two three-star routes

Both fresh stock full Rooftop Fair scenes started READY with identical positions and rotations for all nine bodies. The normal HUD showed 0/6 and nine ordinary rounds. Stock `remove_percent` used 66% of nine to set the six-credit quota. [Opening and HUD receipts](rooftop_9215_fairground_islands/receipts.tar.gz)

| Opening | Exact BE XYZ binary32 aim | First report | Left credits | Center credits | Right credits | End |
| --- | --- | --- | --- | --- | --- | --- |
| Left | `bf2666663f8147ae3f000000` | p01 at +10 ticks | p01, p02 | None | None | READY frame 121, 2/6 and eight rounds |
| Right | `3f2666663f8147ae3f000000` | p07 at +10 ticks | None | None | p07, p08 | READY frame 225, 2/6 and eight rounds |

The stock camera rays selected those same front cans at (162.379, 588.406) and (377.621, 588.406) px in the 540×960 viewport. Each opposite trio stayed live, undamaged and uncredited with exactly unchanged positions and quaternions. Every credit reported `destroyed=false`. The uncredited center moved up to 190.5 mm after the left opening and 180.2 mm after the right. The remaining selected-side tin moved 676.4 mm on the left and 739.2 mm on the right. The measurements ended at the first READY in each headless full-scene run. [Actual poses and credit order](rooftop_9215_fairground_islands/receipts.tar.gz)

The one stock import, both strict windows and one two-arm observer each exited zero on `c15cada7c4e8b05d602767a60e83d84529f16bf3`, tree `e372448cf2753976e4f54c0859847dd73e26928d`, using stock Godot 4.6 stable and fixed 60 FPS for scripted stages. At 210 and 1,200 ticks there were nine bodies, 0.00 mm maximum displacement, 0.00° tilt, no damage or removals and READY. The hand-authored unindexed fixture SHA-256 is `074c687b6345e4004eb3a7eced545552056f03d78cff3dd12a32d1a4580508af`. No generator seed was used. Both scenes and the private project released, the lab overlay was removed, and all 1,189 pinned paths were verified before and after the probe. The observer log retained `WARNING: ObjectDB instances leaked at exit (run with --verbose for details).` and `ERROR: 10 resources still in use at exit (run with --verbose for details).` [Unchanged process receipts](rooftop_9215_fairground_islands/receipts.tar.gz)

Verify archive SHA-256 `f14e2a82170b47f2f6dd5c98c657b5687fa91fd829ffc6b62ef1c56169277c16`, then follow its `REPORT.md` for offline readback. The terminal SHA-256 is `9588e50a3844f565035b00882a7cc4e39a4195dffe9b427ba5f4b909c12a24a9`. [Portable archive](rooftop_9215_fairground_islands/receipts.tar.gz)

## Continuing both openings to three stars

Both stock full Rooftop Fair routes reached VICTORY at 6/6 in three
ordinary shots with three stars and six rounds left. The left route
credited exactly p01–p06 and the right route exactly p04–p09. The
opposite trio in each arm stayed live, undamaged and uncredited.
Its positions and quaternions matched the start exactly. Both first
READY snapshots also matched the original opening experiment at all
seven surviving poses.

| Arm and shot | Emitted BE XYZ | Camera ray at canvas px | First reported contact | New credits in callback order | Settled state |
| --- | --- | --- | --- | --- | --- |
| Left 1 | `bf2666663f8147ae3f000000` | p01 (162.379, 588.406) | p01 +10 ticks | p01, p02 | READY frame 121, 2/6 |
| Left 2 | `bed5e1283f8147a2bf155433` | p03 (210.440, 549.570) | p03 +14 ticks | p03 | READY frame 188, 3/6 |
| Left 3 | `3e3a93483f8e147abe92f5ca` | p04 (296.781, 543.863) | p04 +13 ticks | p05, p06, p04 | VICTORY frame 282, 6/6 |
| Right 1 | `3f2666663f8147ae3f000000` | p07 (377.621, 588.406) | p07 +10 ticks | p07, p08 | READY frame 386, 2/6 |
| Right 2 | `3ec44ecc3f81451ebf23e63e` | p09 (324.195, 547.727) | p09 +14 ticks | p06, p09 | READY frame 452, 4/6 |
| Right 3 | `be386cd63f8e1475be923b1d` | p04 (243.521, 543.914) | p04 +13 ticks | p05, p04 | VICTORY frame 527, 6/6 |

The fixed second left shot credited the remaining red tin p03. The
fixed second right shot credited the remaining teal tin p09 and
center tub p06. Each third shot used the named live center tub p04
plus 50 mm Y. The left third shot credited all three center tubs.
The right third shot credited both remaining center tubs. Both
arms ended before any further aim or fallback.

The first reported points were 133.612, 135.219 and 182.128 mm
from the intended targets' respective prelaunch centers on the
left, and 133.612, 133.806 and 182.130 mm on the right. All credit
events recorded `destroyed=false`. The figures use each body's prelaunch pose as the reference. The observation records first
reports, credit order and settled states. It leaves the later
collision paths, other aims, rendered readability and physical
input unmeasured.

### Continuation readback

The historical strict 210- and 1,200-tick results were authenticated
with the same fixture and stock engine. This continuation ran one
private stock import and one two-arm observer, both once and both
exit zero. Source `c15cada7c4e8b05d602767a60e83d84529f16bf3`, tree
`e372448cf2753976e4f54c0859847dd73e26928d`, fixture
`074c687b6345e4004eb3a7eced545552056f03d78cff3dd12a32d1a4580508af`.
The observer used the real HUD in full stock scenes with a 540×960
virtual viewport and fixed 60 FPS. Both scenes and viewports were
freed, and stock time scale was restored before the next scene.
The overlay, shadows and private project were absent after cleanup.
All 1,189 pinned paths checked before and after the probe. The lock
was idle and no active Godot or Xvfb remained. The observer log
retains the ObjectDB leak warning and 18 resources in use at exit.

Terminal SHA-256 `bc390809ccfcb949f4d5842f6cc6f4645cbeb8132cc4e318acf0f018af8d359d`.
Original executable freeze SHA-256
`1ebe8d90f3e045325c09b715991cb79eaad9b6b2521f406549c7f48c238814c0`.

Verify archive SHA-256 `6d4bbcbd2acf3c94f4584a7e9867f4ae604f1a7a897a5b47b5a100ca82cb0fa5`, then run inside a fresh extraction.

```sh
sha256sum -c SHA256SUMS
mkdir freeze
tar -xzf freeze.tar.gz -C freeze
python3 -B freeze/run.py readback \
  --manifest-sha256 78820c6e72953c6ae533b1235c607e320991201604dc5751f5a0c5a6f5124499 \
  --receipts receipts
python3 -B metrics.py receipts/terminal.json --binding freeze/continuation.json | cmp - measured.json
```

[Fixed continuations and raw receipts](rooftop_9215_fairground_islands/continuation-receipts.tar.gz)
