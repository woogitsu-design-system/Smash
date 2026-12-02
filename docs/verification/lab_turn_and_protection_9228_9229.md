# Turn choice and protection prefixes

These unindexed prototypes each passed both 210- and 1,200-tick strict checks in Godot 4.6 stable on Linux. Each strict window reported nine bodies, zero maximum displacement and tilt, zero removals and damage, and READY.

## Turn Choice 9228

Two stock Full worlds used the same p01 aim. It reported p01 first, credited p01 alone and turned the table by +45° before READY at 1/6. All eight carried poses matched across worlds. At this boundary the center and four cardinal ray samples for each next aim named its intended pair head.

| Second aim | First report | Final credit mask at +90° READY | Spared pair |
| --- | --- | --- | --- |
| Follow the rotated position | p05, 14 ticks after launch | p01, p05, p06 | p07 and p08 |
| Reuse the preturn world point | p07, 14 ticks after launch | p01, p07, p08 | p05 and p06 |

The old world point selected p05 at startup and p07 after the +45° turn. Both arms ended at 3/6 and six rounds left. Each opposite pair stayed live, undamaged and uncredited. The maximum measured residual from the expected +90° carry was below 0.000090 mm and 0° in the spare pairs.

The unshot startup p07 diagnostic selected p04 for its rightward four-pixel offset, reproducing the static tolerance failure. The separate post-turn comparison preserved this result and required all five live samples at both actual branch aims. [Exact poses, rays and original static rejection](lab_turn_and_protection_9228_9229/turn-choice-receipts.tar.gz)

## Shoulder offset 9229

Moving p05 and p06 together 330 mm to the right kept the two fixed ordinary aims and their reported first contacts. The baseline p01 shot credited three outer targets and its p04 shot credited three more for victory. The shifted fixture credited the same first three and only p04 on shot two. Its measured endpoint was READY at exactly 4/6 with six rounds left, p05–p09 alive and undamaged, and the protection latch clear. [Baseline prefix and stock opening frame](lab_openings_9221_9225.md#shoulder-line-9224)

p05 moved 103.178 mm and rotated 41.516° at READY. p06 and p09 retained their exact sampled poses. Both headless sight rays to p09 still reported p09 first. The comparison ended after the two common shots. The final aim choice depends on the measured READY poses. [Exact prefix, movement samples and raw diagnostics](lab_turn_and_protection_9228_9229/shoulder-offset-prefix-receipts.tar.gz)

Each archive includes the exact stock runtime, frozen fixture, measurement gates, raw receipts, and an offline readback command.
