# A quarter turn opens the rear lane on Alpine 9114

Both versions of Quarter-turn Customs removed only the exposed right jar `p01` on the same opening shot. The turning version completed one 90° step before READY and brought rear jar `p03` into the planned follow-up lane. The same second world-space aim first reported the timber screen on the fixed board and `p03` on the turning board. Counts after the two shots were `[1,1]` and `[1,2]`, respectively.

Matched Forward Mobile captures show both boards on the first settled READY tick. A separate continuation preserved both opening aims and earned three stars in five shots. [Fixed and rotated views](alpine_9114_first_ready.md) · [Full-scene winning route](alpine_9114_quarter_turn_completion.md)

## Matched first boundary and follow-up

The fixed and turned fixtures differ only in `platform.turn_step_degrees: 90`. Both have eight bodies, six tagged jars, quota five, eight ordinary rounds and five- and seven-shot star limits. All four strict 210- and 1,200-tick stability runs ended READY at **0.02 mm**, with zero damage and removals. [Earlier Alpine turntable verification](../agents/turntable_lab.md)

| Full-scene arm, HUD off | First READY phase | `p03` first READY position in metres | Second-shot first reported collider | Counted prefixes |
| --- | --- | --- | --- | --- |
| Fixed | Zero steps and zero angle events | `(−0.70, 0.97, −0.43)` | `p02`, timber screen, at launch +11 physics frames | `[1,1]` |
| Turned | One step and 31 angle events, ending at π/2 radians | `(−0.43, 0.97, 0.70)` | `p03`, orange jar, at launch +9 physics frames | `[1,2]` |

Each one-shot run reached first READY with `p01` alone in both the counted and gone masks. The two fresh two-shot runs reproduced those opening masks and phase observations. The actual `p03` position before the turn matched its fixed READY position. Its turned READY position differed from the rigid quarter-turn transform by about **0.00000003 m**. The first aim was `(0.60, 0.97, 0.57)` m and the common second aim was `(−0.43, 0.97, 0.70)` m, shown rounded. The archive records the binary32 words received by each native observer.

Contact timing is measured at the deferred first-collider callback. Additional bounded product callbacks record `p02` on the fixed follow-up and `p03`, `p05` on the turned follow-up. Those observations give no full collision sequence. Both routes were still READY after shot two, below the authored quota. The trial covers the matched opening and one follow-up. [Earlier comparison with stepped shot order](alpine_104_9113_shot_order.md)

## Evidence and repeat

The eight native runs used `3e59135fe985b07cb18780bb51e80a33143b1529`, tree `e401616fb928e408be6363415a525c50b2ac4066`, and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. Separate processes and fresh XDG paths kept each arm and prefix independent. All native runs exited zero. The observation logs contain ObjectDB and resource diagnostics after their results. Postflight verified all 1,145 scoped source blobs and removal of the temporary fixture and observer. The wrapper removed the private imported project.

The archive contains both fixtures, matched binary32 aims, frozen gate and observer, raw native logs, offline readback and portable run instructions. Verify and unpack from the repository root into a writable temporary directory. [Evidence archive](alpine_9114_quarter_turn_customs/receipts.tar.gz)

```bash
set -euo pipefail
bundle=docs/verification/alpine_9114_quarter_turn_customs/receipts.tar.gz
printf '%s  %s\n' 1788a15b02c4bc1089a620736fd5d86f4ccc2d00fd3fd6e362283e95c6ca3e46 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c frozen.SHA256SUMS && python3 -B verify.py)
```
