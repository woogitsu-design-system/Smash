# The same opening aim on two Alpine pyramids

Moving the right ice pillar `p03` outward by 180 mm changed which targets fell to one exact opening on seed 129/9106. The baseline lost six counted pieces. The shifted layout lost four and retained both `p03` and the rear-left cap `p20`. Both runs reported the same first projectile contact, with the foreground ice pillar `p23`.

The stock shift changed only `p03` X from 0.518 to 0.698 m. The 23 bodies, 13 authored support links and 11 counted targets remained fixed. The original seed-129 benchmark used a ten-removal `break_ice` goal, 12 base rounds and a six-shot three-star cap. The shifted fixture passed the static checks and both strict settling checks, at 210 and 1,200 ticks. Both checks measured 1.27 mm maximum displacement and 0.05° maximum tilt, with zero damage, zero removals and READY. These match the archived baseline endpoints. [Baseline benchmark](alpine_129_9106_pyramid.md)

The witness-enabled stock lite profile reproduced baseline maxima `[6,9,11]` in 201 simulations. The fixed aim came from the exact replay behind the depth-one maximum. It used the observer's binary32 encoding `a49b043f7a148e3f32d7233d` in little-endian X, Y, Z order, corresponding to `[0.5179998874664307,1.1099998950958252,0.04000014811754227]` m. Each fixture-bound proof carries the same aim words. Two fresh lite processes each launched one normal ball and ended READY, using the stock profile's override of six available shots and an effective goal of all 11 counted products.

| Fixture | New counted removals | Total | First reported projectile contact |
| --- | --- | ---: | --- |
| A · stock | `p03`, `p05`, `p06`, `p07`, `p20`, `p21` | 6 | `p23` foreground ice pillar |
| B · `p03` shifted | `p05`, `p06`, `p07`, `p21` | 4 | `p23` foreground ice pillar |

Both contact callbacks reported physics frame 32 at the same position. The counted pieces lost on A occupied four authored support components, while the B losses occupied two. The predeclared prediction was that `p20` or `p21` would survive on B after both fell on A. The replay confirmed survival of `p20`. The observer recorded contact and removal callbacks. The product-to-product sequence, B's best available opening, B's stock F5 and F6 outcomes and full-scene play remain unmeasured.

The measured source was the #7 witness commit `f307fb24240bc9064450231754d8109010788e0f`, tree `8d7be0dcfc00d705b9373236026b755b0fba51e5`. The private import, A profile, A replay, B settling checks and B replay all exited zero on Linux Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. The profile logged a Jolt job-limit warning, and the profile and both replays logged resource diagnostics at shutdown. The runner removed the private project and XDG directories. A's fixture SHA-256 is `c99f0d146e8be37e7cc71e88fc5266f930bd8e6a55a2e7d52662965cb5d8d8a5` and B's is `e8f957bce9eef27c3614197c59a5ca70656e34e7b47cc3f0a6356b2c5e1b46a4`. The archive contains the frozen inputs, full native logs, exact witnesses, proofs, traces, independent readback and reproduction commands. [Evidence archive](alpine_129_9106_same_aim/receipts.tar.gz)

Verify the archive from the repository root, then run `readback-native.py` from the extracted directory. The archive's `REPRODUCE.md` records the native commands and interstage checks.

```bash
bundle=docs/verification/alpine_129_9106_same_aim/receipts.tar.gz
printf '%s  %s\n' ab0bc8a768d4a3e2c55f353f29b13654abb59f28a6f6b430483ae94d828c6335 "$bundle" | sha256sum -c -
out=$(mktemp -d)
tar -xzf "$bundle" -C "$out"
(cd "$out" && sha256sum -c SHA256SUMS && python3 -B readback-native.py)
```
