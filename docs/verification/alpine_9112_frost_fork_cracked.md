# Frost Fork's precracked slab supports two winning openings

On this exact 9112 lab fixture, two ordinary-ball routes reached three stars. The cookie opening sent three ice pieces off the deck and won in two shots. The slab opening destroyed the precracked slab on contact, preserved the left lane, and won in three shots. Both strict settles and both independent opening gates passed. [Raw receipts](alpine_9112_frost_fork_cracked/receipts.tar.gz)

## What changed

Both fixtures use the same six body poses and deck. The level requires four of five ice pieces, with eight normal rounds and star thresholds of five and seven shots. The new fixture gives slab `p05` an authored crack. The pristine fixture previously passed both settles and both arms returned READY. Its same slab opening credited two fallen bodies, with the slab damaged and undestroyed. That missed the pristine fracture gate and stopped before any follow-ups. The precracked fixture was evaluated separately with the same exact opening aim words. [Pristine trial](alpine_9112_frost_fork.md) · [Exact precracked fixture](alpine_9112_frost_fork_cracked/receipts.tar.gz)

The precracked fixture SHA-256 is `49289f27cd63726002c2b16401c6e2a53b4b7233a52ce07e979da3fa1dbaa603`. The pristine fixture SHA-256 is `10ccb5d41308976b3f56964ad8e39162fa151b70c860cec5fea7f657531d3519`. Both precracked stock strict settles at 210 and 1,200 ticks ended READY at **0.00 mm** maximum displacement, **0.00°** tilt, and zero removals or new damage. The opening launch snapshots recorded `p05` as the sole damaged product. [Input, source, and settle receipts](alpine_9112_frost_fork_cracked/receipts.tar.gz)

## Independent openings and completed routes

Each opening ran in its own full-scene process with the HUD off and a normal ball. Both launched at their local frame 23 and first reported contact at frame 33 (+10). Each fresh route reproduced its independent opening checkpoint exactly before any follow-up. The comparison includes the resolved poses, the first-contact and credited-event projections, and the aim. Each context uses a new projectile instance ID. [Independent and replayed traces](alpine_9112_frost_fork_cracked/receipts.tar.gz)

| Route and shot | Selected body | First reported body | New credited IDs, in recorded order | Total and outcome |
| --- | --- | --- | --- | --- |
| Cookie 1 | Cookie box `p01` | Cookie box `p01` | `p04,p03,p02`, all fell | 3/4, READY |
| Cookie 2 | Precracked slab `p05` | Slab `p05` | `p05` destroyed | 4/4, three stars |
| Slab 1 | Precracked slab `p05` | Slab `p05` | `p05` destroyed | 1/4, READY |
| Slab 2 | Right cube `p06` | Right cube `p06` | `p06` fell | 2/4, READY |
| Slab 3 | Left pillar `p02` | Cookie box `p01` | `p04,p03,p02`, all fell | 5 credited, three stars |

- After the cookie opening, the precracked slab remained uncredited, live and in its opening pose. The cookie route then destroyed it on shot two. The first contact with the slab and the destruction credit were both recorded at local frame 116 (+10). [Cookie route trace](alpine_9112_frost_fork_cracked/receipts.tar.gz)
- The slab opening recorded its first contact and `p05` destruction credit in the same local frame 33. All three left ice pieces remained alive and undamaged. The route next selected and hit the right cube. Its third aim selected the left pillar's current center, and the projectile first reported the cookie box. The contact signal and settled credits leave the intervening collision sequence open. [Slab route trace](alpine_9112_frost_fork_cracked/receipts.tar.gz)
- Each follow-up used the first live, uncredited target in that arm's frozen order, with an offset only on the slab. The retained bodies had identical positions at the preceding READY boundary and the later selection sample. The largest recorded differences, 29.757 mm and 106.035 mm, belonged to already-gone pieces. [Pose and policy receipts](alpine_9112_frost_fork_cracked/receipts.tar.gz)

| Executed route | Exact aim words, big-endian float32 x/y/z |
| --- | --- |
| Cookie | `bf0f5c293f8666663f0a3d71` → `3f23d70a3f7851eb3e800000` |
| Slab | `3f23d70a3f7851ec3e800000` → `3ed70a3d3f7fffffbee147ae` → `bf0a3d733f8e147a3e6b8529` |

A separate stock replay used the saved aim words and reproduced both credit sequences and three-star wins. [Independent fixed-aim proof](alpine_9112_frost_fork_fixed.md)

## Evidence and scope

The measured trial launched seven ordinary balls across four isolated opening and route processes. All six native stages exited zero. The shot-stage logs retain stock shutdown resource diagnostics. Source was `06f11f393c52a7192d43b225d9988f8f8087807a`, tree `417e507e0ca3d7bcc270db3361b6206a7c0f5614`, with Godot 4.6 at fixed 60 FPS. The runner verified 1,146 scoped blobs and removed the private fixture and project. These are headless world-space aiming and scoring observations. Manual touch, device play, visual readability and broad route robustness remain unmeasured. [Source, runtime and cleanup receipts](alpine_9112_frost_fork_cracked/receipts.tar.gz)

The archive contains `frozen/level_9112.json`, both exact observed aim lists in `observed-aims.json`, and each raw trace with its runtime and cleanup receipts. After extraction run `sha256sum -c SHA256SUMS` and `python3 -B frozen/run.py readback --out evidence/native`. Terminal SHA-256 is `38ef05674ea1d76f91e5de874bb3e33abbfc752058848073eeb48dd1d45cf9c0`. Archive SHA-256 is `9913e1fe8809ae895a79b492fdf286bffeda40afe88793cc3aebd306ed066507`. [Verified archive](alpine_9112_frost_fork_cracked/receipts.tar.gz)
