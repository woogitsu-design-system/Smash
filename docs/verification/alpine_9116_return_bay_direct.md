# Two normal shots win Return Bay's jam goal

An exact two-aim full-scene replay won three stars on the unchanged Return Bay lab 9116 jam-goal fixture. The first normal shot reproduced the archived READY state and credited the orange jam. The second normal shot aimed directly at the red jam, first reported that product, and credited it. The authored bounce grant is still on shot three. The replay ended before using it.

This is the same bounce-grant fixture used in the tagged scoring comparison, SHA-256 `f01b6eeaaa4de701374e0e0f29022e220ffc8ac235ae0d17d4e1eecc7644dd37`. It counts only red jam `p02` and orange jam `p06`, with quota two, ten base rounds and 5/8-shot star limits. All fixture bytes, including the grant, are preserved. The prior comparison kept a three-aim route fixed and found a bounce win while the normal schedule earned one of two. This control preserves that route's first aim and uses a different second aim. [Tagged scoring comparison](alpine_9116_return_bay_jam_goal.md)

| Shot | Fixed guide | Exact binary32 XYZ, big endian | First reported product | Counted by the settled boundary |
| --- | --- | --- | --- | --- |
| 1 | Aim at the right milk carton | `3f0a3d713f89999a3f1c28f6` | `p04`, milk carton | `p06` |
| 2 | Aim directly at the red jar's measured READY center | `befae1483f7851eb3f147ae1` | `p02`, red jam | `p02`, `p06` |

The second aim is the exact archived READY center of `p02`, approximately (−0.49, 0.97, 0.58) m. It lies one Float32 Y step below the authored value. The second normal projectile reported `p02` nine physics frames after launch. The tracker recorded its destruction in the same physics frame. Both actual projectiles were normal with mass approximately 0.45 kg. The run reached VICTORY after two shots with eight rounds left and three stars. This proves an ordinary alternative on the bounce-grant fixture. It does not change the observed outcome of the original shared-aim comparison.

A separate lab layout placed a guard in front of the direct approach. Both measured openings reached one credited jam after two shots, and the planned Bounce comparison stopped at its staging gate. [Side Pocket staging trial](alpine_9116_side_pocket.md)

## Evidence

The replay used source `363168943a6dd57b77c6522ed099ffb427f30f97`, tree `4c322770e742a124f338a1d5f39dd722dff0b59b`, and Linux Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. The engine SHA-256 is `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. The runner verified all 1,146 scoped source blobs before and after the one native replay. The import and replay exited zero. The installed lab fixture, private project and writable process state were removed. The archive contains the original and new exact aim data, prior READY trace, native raw trace and logs, and cleanup readback. [Evidence archive](alpine_9116_return_bay_direct/receipts.tar.gz)

Archive SHA-256 is `9937b8d6bfafbf966160a8f464b7d9802b6fb9f2393ab88105b737dffc636c9b`. Verify and extract from the repository root, then run the offline readback.

```bash
bundle=docs/verification/alpine_9116_return_bay_direct/receipts.tar.gz
printf '%s  %s\n' 9937b8d6bfafbf966160a8f464b7d9802b6fb9f2393ab88105b737dffc636c9b "$bundle" | sha256sum -c -
out=$(mktemp -d)
tar -xzf "$bundle" -C "$out"
(cd "$out" && sha256sum -c RECEIPT_SHA256SUMS && python3 -B verify-native.py)
```
