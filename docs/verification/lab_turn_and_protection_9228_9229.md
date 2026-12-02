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

### Both two-shot prefixes in Lite

The same fixed shots returned READY at +45° after the sole p01 credit, and at +90° after either pair. The first projectile reports, credit IDs and order, and signed turn signals matched Full. Both runs spared the opposite pair intact. The angle comes from the stock turn signal and the carry check uses actual body poses. The Lite runs ended at 3/6. [Exact inputs and raw Full and Lite prefixes](lab_turn_and_protection_9228_9229/turn-choice-lite-receipts.tar.gz)

### Old-aim continuation stopped after the third shot

The Full run repeated the old-aim prefix and its third Normal reported and credited only p03. It returned READY at +135° with four of six credits and five rounds left. p05 was 40.294 mm and 8.309° from its predicted rotated pose. It remained live, undamaged and uncredited. The other four surviving poses passed the 10 mm and 2° limits. The p05 change closed the carry gate before any fourth ray sample or launch. [Exact continuation, carry comparison and raw receipts](lab_turn_and_protection_9228_9229/turn-choice-old-finish-receipts.tar.gz)

## Shoulder offset 9229

Moving p05 and p06 together 330 mm to the right kept the two fixed ordinary aims and their reported first contacts. The baseline p01 shot credited three outer targets and its p04 shot credited three more for victory. The shifted fixture credited the same first three and only p04 on shot two. Its measured endpoint was READY at exactly 4/6 with six rounds left, p05–p09 alive and undamaged, and the protection latch clear. [Baseline prefix and stock opening frame](lab_openings_9221_9225.md#shoulder-line-9224)

p05 moved 103.178 mm and rotated 41.516° at READY. p06 and p09 retained their exact sampled poses. Both headless sight rays to p09 still reported p09 first. The comparison ended after the two common shots. The final aim choice depends on the measured READY poses. [Exact prefix, movement samples and raw diagnostics](lab_turn_and_protection_9228_9229/shoulder-offset-prefix-receipts.tar.gz)

### Safe win and inside loss from matching starts

Both fixed finishes started from exactly matching 4/6 READY states, including all five survivor poses. All five live ray samples at each aim picked the intended first target. The safe third Normal hit p05 first, credited p05 and p06 and earned three stars at 6/6. The protected p09 jar remained unchanged in every sampled frame. The inside Normal hit and credited p07, then recorded the loss of p09 and defeat at 5/6. p08 moved and remained live and uncredited. The choices produced a safe victory and a protected-loss defeat from matching starts. The inside arm missed the planned six-credit outcome. [Exact aims, ordered events and raw receipts](lab_turn_and_protection_9228_9229/shoulder-matched-finish-receipts.tar.gz)

Each archive identifies the exact stock source and includes the frozen fixture, measurement gates, raw receipts, and an offline readback command.
