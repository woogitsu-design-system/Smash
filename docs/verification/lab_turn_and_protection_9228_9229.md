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
## 9240 rear-spacing follow-up

Moving only p06 rearward by 230 mm passed both stock strict checks with all nine bodies undamaged and unremoved. Two fresh Full worlds repeated the exact two-shot prefix at READY 4/6 with six rounds. All five pre-finish poses matched between the arms. The p06 pose was within 0.001 mm of the translated 9229 reference. The five stock rays in each arm still selected the original safe p05 or risky p07 target.

| Third shot | Ordered measured events | Result |
| --- | --- | --- |
| Safe | p05 first and destroyed, then p06 fall credit | 6/6, 3★, five rounds left, protected p09 unchanged |
| Risky | p07 first and destroyed, then protected p09 lost | Defeat at 5/6 with five rounds left, p06 live and uncredited |

The risky p06 ended 266.953 mm from its pre-finish position, compared with 677.345 mm in the original risky route. Its sampled maximum horizontal radius was 0.775 m. Applying the authored shift to the old path would have put it beyond the physical rim. The measured result rules out that fixed translation for the tested shot. The safe win and protection loss repeated, and the proposed equal six-credit result failed. [Exact inputs, watched poses and raw protection verdicts](lab_turn_and_protection_9228_9229/9240-rear-relief-receipts.tar.gz)

### The same 9240 protection contrast in Lite

Both fresh Lite arms matched the Full READY 4/6 prefix, the five live poses and the safe and risky stock aim rays. All six exact launch vectors, first reports, relative first-contact ticks, ordered tracker event identities, credit masks and final verdicts matched.

The safe route won 6/6 with 3★ and kept p09 intact. In both modes p06's final credit arrived 56 ticks after launch. The boundary followed at +62 in Lite and +72 in Full. The risky route lost p09 at +65 in both modes and ended at 5/6. That boundary arrived at +77 in Lite and +80 in Full. The live uncredited p06 ended 8.253 mm and 1.424° apart between the risky worlds. The safe departed p06 endpoints were 460.753 mm apart. [Exact mode comparison, pose differences and raw verdicts](lab_turn_and_protection_9228_9229/9240-lite-transfer-receipts.tar.gz)

### Offline readback of the 9240 receipts

From either outer extraction, verify the checksums and unpack the embedded runner. The reader uses the archived evidence. This example uses the Lite manifest digest.

```sh
sha256sum -c SHA256SUMS
mkdir -p runner
tar -xzf runner.tar.gz -C runner
python3 -B runner/run.py readback \
  --manifest-sha256 c42c60b3167bd10601e14e55ba6e7af1c23ac1d4423c75da66a0e04d91da3712 \
  --receipts receipts > reproduced.json
cmp READBACK.json reproduced.json
```

For the Full archive, use digest `6c7822341bb1e8a6c818f65ce1ef2478f696b6fbb3efac8e966a1f626b2b2ad1` in the same command.
