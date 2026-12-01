# Fixed 20 mm aim offsets on Customs Marker

The archived three-shot route kept its three-star win under **two of four** fixed 20 mm shifts. The −X and −Z shifts won. The +X and +Z replays fired all three shots and came up short with protection intact.

A follow-up tested one changed coordinate at a time for the two short routes. [Isolated aim shifts](alpine_9117_isolated_aim.md)

## Fixed full-scene replays

The unshifted control uses the exact lite proof that previously transferred to the full scene. Each shifted arm added the same world-space vector to all three aim points and rounded only the changed coordinate to binary32. All five replays used the same fixture, quota of six orange jars, ten rounds and 5/8 star limits. They ran sequentially in independent full-scene stock prefix processes with HUD off, fixed 60 FPS and the base cannon. The control reproduced the archived win before the four shifted arms began. [Original exact route](alpine_9117_customs_marker.md)

| Fixed offset | Cumulative counted jars | Stock result |
| --- | --- | --- |
| None | `[3, 5, 6]` | 3★ in three shots |
| −20 mm X | `[2, 5, 6]` | 3★ in three shots |
| +20 mm X | `[1, 2, 3]` | Below quota |
| −20 mm Z | `[3, 5, 6]` | 3★ in three shots |
| +20 mm Z | `[3, 4, 5]` | Below quota |

Every prescribed aim fired. The two measured misses retain their place in the four-shift denominator. Separately, a passive replay of each miss matched every stock removal count and ended READY with seven rounds. Neither emitted `protected_lost`. In both traces the tracker marked the bottle present and the protection latch was clear. This measures a fixed directional bias in world coordinates on one headless route. Touch input and physical-device behavior remain unmeasured.

## Evidence and repeat

The native source was `3e59135fe985b07cb18780bb51e80a33143b1529`, tree `e401616fb928e408be6363415a525c50b2ac4066`. Its 1,145 scoped runtime files matched the original transfer source. The runs used Godot `4.6.stable.official.89cea1439`, binary SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. The fixture SHA-256 is `a7c6451c270638d907ff4a619baf740b78f0275b3ac83e68a46f10ae063a8a84`. The unshifted proof SHA-256 is `cee97a5978b177a107c2a0b6e4cbd4ed437249e0926be3f02a5066294c997bbe`. Every stock and passive native process exited zero. The outer execution monitor reported status 1 after delivering the primary launcher output. The archive retains that transport note alongside the launcher’s zero exit and complete five-arm receipt. Both runtime postflights passed and the private import was released. [Evidence archive](alpine_9117_aim_offsets/receipts.tar.gz)

```bash
bundle=docs/verification/alpine_9117_aim_offsets/receipts.tar.gz
printf '%s  %s\n' 113d3a3f09f3ed786283e458d337df0cedc2fd87d96eb803aadb9c8b30b28dda "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c native.SHA256SUMS)
python3 -B "$archive/replay.py" --verify-only
```

To repeat the stock set, use the pinned engine and a private imported source project in `/dev/shm`. Run `replay.py` with `--repo`, `--box`, `--godot` and a fresh `--out` in `/dev/shm`. `manifest.json` stores the ordered binary32 aims and their per-arm digests. The separate `reason_run.py` accepts the stock `terminal.json` via `--stock` and a fresh `--out`. It runs only for measured stock misses, with its own raw traces and summary. `reason_readback.py` can verify an archived reason trace offline by taking the stock terminal path, the arm name and the trace path.
