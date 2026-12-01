# Sundial Scatter's two Burst openings lead to three-star wins

The left Burst route won in two shots and the right Burst route won in three. Each fresh full-scene process reproduced its archived opening exactly before any follow-up. The two routes used normal balls after the opening Burst and finished with the same four credited bodies. [Route receipts](alpine_9108_sundial_scatter_completion/receipts.tar.gz)

The exact 9108 fixture has SHA-256 `9486ef2dc7dcda0dbdba9d124310fb1ab61562de59944700489d0f03a69f7212`. It grants Burst on shot one and requires four of five counted pieces. Both prior Burst and ordinary fixtures passed the 210- and 1,200-tick strict settles. The earlier matched one-shot trial measured two red credits versus zero on the left and one lime credit versus zero on the right. Its four openings ended READY with zero follow-ups. The continuation retained that evidence and used the unchanged Burst fixture and source. [Opening comparison](alpine_9108_sundial_scatter.md) · [Frozen continuation](alpine_9108_sundial_scatter_completion/receipts.tar.gz)

## Exact route readback

| Route and shot | Ball | Aim recipient | First reported contact | New credited pieces | Cumulative result |
| --- | --- | --- | --- | --- | --- |
| Left 1 | Burst | Sandbag `p01` | `p01`, +11 ticks | `p04` destroyed, `p03` fell | 2, READY |
| Left 2 | Normal | Lime can `p06` | `p06`, +13 ticks | `p07`, then `p06` fell | 4, three stars |
| Right 1 | Burst | Sandbag `p02` | `p02`, +10 ticks | `p06` fell | 1, READY |
| Right 2 | Normal | Lime can `p07` | `p07`, +14 ticks | `p07` fell | 2, READY |
| Right 3 | Normal | Red jar `p04` | `p04`, +11 ticks | `p04` destroyed, `p03` fell | 4, three stars |

The fresh opening matched its sealed launch and READY projection on both routes, including actual variant, first contact, poses, credits and frame numbers. The first follow-up then matched the aim words derived from the archived READY pose. Each later target came from the same predeclared order and current-center offset policy. Both routes left the far red jar `p05` live, undamaged and uncredited. The reported first contacts and later credits leave intervening body collisions unobserved. [Checkpoints and traces](alpine_9108_sundial_scatter_completion/receipts.tar.gz)

| Route | Fired aim words in big-endian float32 x/y/z order |
| --- | --- |
| Left | `bed1eb853f7a1cac3e2e147b` → `3f47ae123f9b74bcbe051ec3` |
| Right | `3f11eb853f79db233e99999a` → `3f0d38833f9b74bcbf186729` → `bf428f5c3f9000003e6b851f` |

## Runtime and scope

The two serial stock LevelSim full-scene processes ran at fixed 60 FPS on Godot 4.6 with the HUD off and default cannon energy. The source was `ec56f6908f27e8db91ddd49a9ce0fc4738c66b66`, tree `bc829290e2d028700eda8298f91e46787be56ec0`. The run fired five shots total, under the five-per-arm cap. Both processes exited zero and retained the engine's shutdown resource diagnostics. The launcher removed the fixture and private project and rechecked 1,148 source blobs. Manual touch and device play remain unmeasured. [Raw logs and cleanup](alpine_9108_sundial_scatter_completion/receipts.tar.gz)

An independent stock fixed-aim replay reproduced `[2,4]` and `[1,2,4]` with three stars on both routes. [Guide and replay receipts](alpine_lab_play/receipts.tar.gz)

The archive contains the playable fixture at `frozen/burst.json` and both word-exact executed routes in `observed-aims.json`. The extracted bundle verifies with `sha256sum -c SHA256SUMS` and `python3 -B frozen/continuation-runner/run.py readback --out evidence/native`. The terminal SHA-256 is `83fd08412429249da4efe053272e7b366b1ac0262459d60590e69680436de348`. The archive SHA-256 is `d4a494b1b47a28d59147b0ee70cb8f103f716b5f3c95558e855af097cbeea0c7`. [Verified archive](alpine_9108_sundial_scatter_completion/receipts.tar.gz)
