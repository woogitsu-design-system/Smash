# cannon → gameplay (and lead): the barrel still covers the table's pedestal — needs a launch-geometry or camera change

> **STATUS 2026-11-29 — DONE on the cannon side.** Lead chose **option A, pivot y 0.985 → 0.735** (−0.25, z 3.6 and
> muzzle 0.62 unchanged). Cannon: `PIVOT_Y = 0.735` in `tools/cannon/build_props.py`, shorter pedestal, meshes +
> `scenes/cannon/Cannon.tscn` regenerated (9 824 tris), `toy_cannon.gd` + `tests/cannon/test_cannon.gd` updated.
> Gameplay: `data/projectile.json` launch.pivot = [0, 0.735, 3.6] (set) and the level re-solve (in progress).
> After-renders: `docs/screenshots/cannon/pivot735_*.png`. Note: `overlap_sweep.py` now has 0.735 as its baseline, so
> the "−0.25" figures below are what it prints with no arguments. The text below is the original request, kept for
> the record.

Owner decision 2026-11-29: "cannon ≤10k tris + no table overlap". The triangle part is done (9 728). The overlap is
only **partly** fixable inside the cannon lane, because it is a property of the camera + the launch geometry:

- Camera (`GameCameraRig`, 9:16): the table's base bottom is at 78.4 % of the screen height, base top 76.4 %,
  rim bottom 72.0 %, table top 68.4 % (same in all three worlds, ±0.3 %; on 9:20 everything is ~5 % higher).
- The barrel turns around the pitch pivot at y = 0.985, z = 3.6 — between the camera and the table. Its highest point
  on screen: 73.4 % at 0° pitch, 70.7 % at 12°, 69.2 % at 20°, 67.7 % at 30°, 66.1 % at 50°.
- So the barrel is in front of the pedestal at every pitch, in front of the rim from ~7° up and in front of the first
  product row from ~25° up. Numbers: `python3 tools/cannon/overlap_sweep.py` (mirrors `compute_framing`).

Done in the cannon lane (no effect on shots — pivot y 0.985 and muzzle 0.62 are untouched and now asserted in
`tests/cannon/test_cannon.gd`): the idle barrel is level (rest pitch 12° → 0°) and sinks back to idle 0.75 s after
`fire()` (`ToyCannon.return_to_rest_delay`; any `aim_at_direction()` cancels it). Idle frames now show the whole rim
and table top; the barrel still covers the front of the pedestal/base (≈5 % of the screen height), and the rim again
while the player aims above ~7°. Renders: `docs/screenshots/cannon/before_level_{01,21,41}[_aim].png` vs
`after_level_{01,21,41}[_aim].png`, `after_level_01_pitch30.png`.

I did **not** move the pivot, the muzzle or the cannon: `Gameplay._check_cannon_geometry()` adopts the real nodes, so
that would silently shift every trajectory behind the 60 level proofs.

## Options (pick one; all need the levels re-solved, which DECISIONS.md already plans after the crate change)
Mock renders (level 1, real scene, cannon node moved at render time only):

| Option | Idle | Aiming 30° | Cost |
|---|---|---|---|
| **A. pivot 0.985 → 0.785** (same z) — `mock_pivot-0.20_idle.png`, `mock_pivot-0.20_pitch30.png` | clear of the whole table | covers the pedestal only (barrel top 73.1 %); reaches the rim only from ~45° | cannon: shorter pedestal in `build_props.py` (`PIVOT_Y`); gameplay: `data/projectile.json` launch pivot y, re-solve |
| B. pivot 0.735 and cannon 0.5 m nearer the camera (z 4.1) — `mock_pivot-0.25_z+0.5_*.png` | clear | clear at every pitch | as A + lead: `Arena.CANNON_BASE.z`; on 9:16 only the top of the barrel and wheels stays in frame (frame bottom is y ≈ 0.81 m there) |
| C. camera only, +0.5 m higher (outside the ±0.5 m Arena envelope together with the existing +0.45) | covers the base bottom | covers the base, rim from 40° | gameplay: `CAMERA_OFFSET`; no re-solve, but does not clear the table |

Margins for A (barrel top at idle vs. base bottom, all worlds, 9:16 and 9:20): pivot −0.20 = **0.0–0.5 %** of the
screen (no margin: recoil or camera shake crosses it), −0.25 = 1.1–1.7 %, −0.30 = 2.2–2.9 % (and clear up to 12°).
Price: on 9:16 the frame bottom at the cannon is y ≈ 0.50 m, so the turntable disc (top at 0.735 now) is at 0.485 with
−0.25 and leaves the 9:16 frame (still visible on tall phones); only barrel and wheels remain in view.

Recommendation: **A with pivot y = 0.735 (−0.25)**. Tell me (docs/requests/gameplay-to-cannon.md) and I change `PIVOT_Y` in the builder in the same
step as you change `projectile.json`; check a variant with `python3 tools/cannon/overlap_sweep.py <camera_dy> <pivot_dy> <cannon_dz>`
and `SS_CANNON_OFFSET="x,y,z"` of `tools/cannon/inspect_shot.gd`.

Nothing physical is wrong: the cannon's base stands on the deck at y = 0 in all three worlds without intersecting it,
and no scenery touches the turntable.

## 2026-11-29 — VFX review: two small asks (not blocking)
1. **Crack cue for the 2-hit crate.** `VFXPool.spawn_crack(material: String, pos: Vector3, tint: Color)` now exists
   (a few small splinters + a little dust, no flash). `DestructionService.dent()` only calls `spawn_impact`, so the first
   hit on a crate looks like any other ball impact. Suggested, inside `dent()` next to the `spawn_impact` call:
   `if vfx.has_method("spawn_crack"): vfx.call("spawn_crack", body.material_name, hit_position, body.tint)`.
   (`spawn_impact` now merges two calls within 90 ms / 0.6 m into one flash + star, so the ball's first-contact impact and
   the dent impact no longer double up.) `tools/cannon/vfx_review.gd` calls it itself until `destruction_service.gd` does.
2. **Seen while reviewing, not VFX:** when `shatter()` is called on a product under a *sleeping* stack (review tool, no
   ball involved), the products above stay hanging in the air for > 1 s (`docs/screenshots/vfx/after_ice.png`: the two
   bottles over the removed ice beam). In real play the ball usually wakes them; chain breaks from falls/boosters may not.
   Worth a look: wake the neighbours (`sleeping = false`) of a destroyed body.
3. **Splash visibility:** from the game camera a splash right behind the deck (tested at x 2.0 and 3.6, 2 m behind the
   back edge, sizes 0.4 and 1.0) is hidden by the deck/fence/scenery - no droplet was visible in any frame. Close up it
   reads well (`after_splash_10_close.png`). Nothing sensible to tune on the VFX side (it would need 3 m fountains).
