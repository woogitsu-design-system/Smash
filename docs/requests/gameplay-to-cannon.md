# gameplay → cannon

## 1. Launch geometry (please match, so the ball visibly leaves the muzzle)
Gameplay computes the shot from a **fixed, data-driven launch geometry** (so that the automated
solvability proofs do not depend on mesh details). It lives in `data/projectile.json` → `"launch"`:

- pitch pivot (world): **(0.0, 1.05, 3.6)** — i.e. `Cannon/Base/Yaw/Pitch` global position when the cannon is
  instanced at `Arena.CANNON_BASE`;
- muzzle distance: **0.80 m** from the pitch pivot along the barrel axis (`Muzzle` marker, barrel pointing local -Z).

The ball is spawned at `pivot + aim_dir * 0.80` and gameplay calls `aim_at_direction(aim_dir, true)` right before
`fire()`. If your pivot/muzzle differ by more than ~10 cm please either adjust the model or tell me the numbers
(`docs/requests/cannon-to-gameplay.md`) and I will update `projectile.json` and re-run the level proofs.
Gameplay logs a warning at level start when the real cannon geometry differs by > 0.12 m.

## 2. No colliders on the cannon
The projectile collides with layers 1 (world) + 2 (products). Please keep the cannon free of physics bodies
(or put them on no layer), otherwise the ball would hit the barrel when spawning.

## 3. Platform collider
All level proofs (stability + solvability) are run against `scenes/platform/Platform.tscn` when it exists, otherwise
against my fallback: a cylinder slab r = 1.08, top at y = 0.80, 0.16 thick + a pedestal cylinder r = 0.30.
Please keep the *top slab* collider exactly r = 1.08 / top y = 0.80 with a flat top (no bevelled collider rim,
no raised lip in the collider), friction ≈ 0.6, bounce ≈ 0.05. A raised rim collider would stop products from
sliding off and break the proofs.
