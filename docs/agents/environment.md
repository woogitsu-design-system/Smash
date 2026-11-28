# Environment agent — handover (stopped early on the lead's STOP request)

**Status: pipeline and prop library exist; NO world scene has been generated yet.**
`scenes/world/boardwalk/Boardwalk.tscn` does **not** exist, so there is no screenshot, no headless test, and no
draw-call measurement. Nothing below has been rendered in Godot. Gameplay must keep its fallback for a missing
environment scene until the next agent finishes step 1 of the TODO.

## What is done (files, all inside environment-owned paths)

| File | State |
|---|---|
| `tools/environment/meshkit.py` | Done, smoke-tested in Python. numpy-only mesh toolkit: `rbox` (smooth-chamfered box), `lathe`, `cyl`, `sphere`, `torus`, `tube`, `surface` (param grid), `poly`, `prism`, `blob`, `catenary`, `helix`, vertex-colour helpers (`paint`, `grad_y`, `shade`, `wood`, `emit`, `sway`), `bake_ao` (voxel AO baked into vertex colours), `World` (buckets → one mesh/draw call each, MultiMesh entries, `export()` → `.bin` + `manifest.json`). |
| `tools/environment/props.py` | Written; every prop function was called once and returns geometry (triangle counts printed), but **none has been looked at in a render**. `Kit` (standard buckets + instance lists), `plank_deck`, `railing`, `life_ring`, `rope_wrap/coil`, `crate`, `fruit_crate`, `planter_box`, `flower_planter`, `flower_pot`, `hydrangea`, `star_flower_bush`, `leaf_clump`, `awning`, `bunting`, `string_lights`, `soft_serve`, `donut`, `candy_jar`, `chalkboard` (drawn ice-cream / fish, no text), `stall`, `palm`, `broad_leaf_plant`, `round_tree`, `pine`, `cloud`, `hills_ring`, `rock`, `island`, `sailboat`, `ferris_wheel`, `barrel`, `lamp_post`. |
| `tools/environment/gen_textures.py` | Done and run. Writes `_build/shared/grain.png` (512 L8 wood grain) and `noise.png` (256 RGB, water). |
| `tools/environment/build_world.gd` | Written, passes `--check-only`, **never executed**. Reads `_build/<world>/manifest.json`, bakes `ArrayMesh` `.res`, shared materials, `Environment`/`Sky`, sun, deck collider, and saves `scenes/world/<world>/<World>.tscn` + `<World>Preview.tscn` (contract camera, dummy table/tower/cannon). |
| `tools/environment/build.sh` | Written, never run. `python gen → sandbox builder → rsync results back into the repo`. |
| `shaders/world/env_vcol.gdshader`, `env_wind.gdshader`, `env_common.gdshaderinc` | Written, **not compiled yet**. One material for all opaque scenery: vertex colour = sRGB albedo with baked AO, alpha = roughness, UV = grain coords, UV2.x = grain strength, UV2.y = emission (vcol) or sway weight (wind). |
| `shaders/world/ocean.gdshader`, `sky.gdshader`, `cloud.gdshader`, `decal_shadow.gdshader`, `halo.gdshader` | Written, **not compiled yet**. No SSR, no depth/screen textures, so they should work on Mobile and Compatibility. |
| `scripts/world/ferris_wheel.gd`, `bob.gd`, `orbit.gd` | Written, pass `--check-only`. Wheel spins on local Z, gondola MultiMesh instances are re-placed upright each frame. |
| `tools/environment/_build/` | Intermediate output, git-ignored by its own `.gitignore`. |

Checks actually run: `tools/sandbox.sh environment import` succeeds (the only errors are the missing
`scenes/boot/Bootstrap.tscn`, owned by ui); the four GDScript files above pass `godot --check-only`.

## Not done
- `tools/environment/gen_boardwalk.py` (the layout script) — not in the repo. Layout plan is below.
- `Boardwalk.tscn`, `BoardwalkPreview.tscn`, `assets/environment/**` — not generated.
- `tests/environment/test_boardwalk.gd` — not written.
- Harbor and Alpine — not started.
- `docs/ASSET_LICENSES.md` — no entry needed so far: no external assets, everything is procedural.

## How to regenerate (once a `gen_<world>.py` exists)
```
tools/environment/build.sh boardwalk            # gen_textures + gen_boardwalk + builder + copy back
tools/sandbox.sh environment shot res://scenes/world/boardwalk/BoardwalkPreview.tscn \
    /home/user/Snack-smash/docs/screenshots/environment/preview.png 90 540x960
```
A generator builds a `Kit('<world>')`, places props with `K.put(prop, pos, ry)`, merges and AO-bakes the
`props`/`deck` buckets, calls `K.finish_instances()`, fills `W.extra` (`env`, `sky`, `sun`, `deck`, `ocean`,
`cloud`, `nodes`) and calls `W.export(tools/environment/_build/<world>)`. Bucket meta understood by the builder:
`material` (`vcol|wind|glass|decal|halo|ocean|cloud`), `shadow`, `shadow_only`, `parent` (node path), `no_uv`,
`cull_margin`, `pos`, `rot`.

## Key composition constraint (read before placing anything)
With the contract camera (0, 2.25, 6.6) → (0, 1.85, 0), FOV 46° vertical, the visible half-width at distance `d`
is `0.239·d` on 9:16, `0.196·d` on 19.5:9 and `0.318·d` on 3:4. The play lane (|x| < 2.3, z ∈ [−2.5, 5.5]) therefore
covers **everything visible in the foreground on phones**; side props only appear at z < −3. So the concept's
foreground crates/flowers cannot exist under the contract, and all scenery has to sit behind z = −2.6:
left 16–30 % of the screen = stall, right 16–30 % = railing/sea/wheel. The horizon lands at ≈ 43 % from the top,
the deck at z = −3.5 at ≈ 69 %.

## Planned boardwalk layout (not yet built)
- Deck: planks along X, main rect x ∈ [−9, 2.7], z ∈ [−6.6, 8.2]; rear-left extension x ∈ [−9, 0.3],
  z ∈ [−13, −6.6]. Sea level y = −1.1. Deck collider 60 × 2 × 60, top at y = 0, layer 1.
- Railings: along x = 2.6 (front → z = −6.5), across z = −6.5 (x 2.6 → 0.4), along x = 0.4 back to z = −13.
  Life ring on the back railing at (1.95, 0.56, −6.4); rope wrap on the corner post, rope coil nearby.
- Ice-cream stall 2.6 × 1.6 at (−2.25, 0, −4.35), yaw 28°, soft-serve topper 1.55 m, two candy jars and a
  chalkboard on the counter, second chalkboard on the deck at its right-front corner, bunting under the counter,
  hydrangea planters, a broad-leaf plant.
- Snack stall (teal base, yellow/white awning, donut topper) at (−1.6, 0, −10.2), yaw 12°; barrel, lemon crate.
- Right-back cluster: crate + fruit crates at (2.15, −3.25) and (1.55, −3.0), purple star-flower planter at
  (2.0, −4.4), pot at (1.35, −5.9).
- Tablet-only strip beside the lane at x ≈ −2.8, z ∈ [−1.6, 1.2] (hidden on phones).
- Palms at (−3.2, −5.9) h 6.3 and (−6.2, −3.8) h 5.2; a shadow-only palm crown at (−4.1, 5.6) to dapple the
  foreground deck (keep its leaves at x < −2.35).
- String lights from a pole at (−3.35, 5.3, −3.0) down to the snack stall roof and off to the left.
- Far: island r 7.5 at (11.5, −44) with the ferris wheel (R = 5, 10 gondolas, yaw 32°) at (10.5, 8.4, −44);
  sailboat at (4.6, −27) yaw −60°; pale hill rings at R 300–330; seven mesh clouds at z −190…−300.
- Sun travel direction (0.55, −0.70, −0.42), warm (#FFF1D6), energy ≈ 1.7, 2 splits, shadow distance ≈ 17 m.
  Filmic tonemap, sky ambient, depth fog 30 → 520 m, saturation ≈ 1.12, no glow (halo sprites on bulbs instead).

## Ordered TODO
**Boardwalk (do first, to full quality)**
1. Write `tools/environment/gen_boardwalk.py` from the layout above; run `tools/environment/build.sh boardwalk`;
   fix whatever the first real run of `build_world.gd` and the shaders turns up.
2. Screenshot the preview at 540x960 and compare side by side with `design/01_CONCEPT_ART/01_boardwalk_gameplay.png`.
   Expect several rounds on: deck colour/grain strength, AO strength (`bake_ao`), sun/ambient balance, stall
   proportions, awning scallops, soft-serve swirl, palm fronds, ocean colours, cloud shading, wheel size.
3. Check triangle winding everywhere (`fix_winding` assumes Godot's clockwise front faces — unverified), the
   sRGB→linear vertex colour conversion, and that `uv2.y` emission is not confused with sway in the wind material.
4. Write `tests/environment/test_boardwalk.gd` (extends `SceneTree`, prints `PASS`/`FAIL`, `quit(1)` on failure,
   no rendering): one `DirectionalLight3D` with shadows, one `WorldEnvironment`, no `Camera3D`, exactly one
   physics body (deck, top at y = 0, layer 1), and a **vertex-level** check that no geometry lies inside the
   lane for y > 0.02 (bucket AABBs span the lane, so an AABB test would fail).
5. Render 1080x1920, 540x1170, 768x1024 and cameras ±0.5 m / ±3° FOV; save finals in
   `docs/screenshots/environment/`.
6. Measure draw calls and primitives with `RenderingServer.get_rendering_info` in a render run. The design target
   is ~20–25 mesh instances per world (each bucket is one draw call; shadow passes add to that).
7. Try the Compatibility renderer once (`--rendering-method gl_compatibility`) and note any differences.

**Harbor (concept 02)** — new `gen_harbor.py` reusing `plank_deck`, `railing`, `stall`, `awning`, `bunting`,
`crate`, `fruit_crate`, `barrel`, `life_ring`, `rope_*`, `sailboat`, `island`, `cloud`. New props needed: fish
stall with an emissive fish-outline sign (tube shape, no text) and an ice display of fish, hanging lanterns
(`lamp_post` head + `halo`), ivy (leaf cards on a wall), lighthouse on a hill, fishing boat, vegetable stand,
net, rope posts, seagulls (`orbit.gd`). Red/white and blue/white awnings, red/white/navy bunting.

**Alpine (concept 03)** — new `gen_alpine.py`. New props needed: station building with carved beams and a stone
wall, hanging flower baskets, wall clock (no numerals), bench, red train on rails, stone viaduct, snowy peaks,
meadows. Reuse `pine`, `lamp_post`, `railing` + `flower_planter`, `plank_deck`, `cloud`. No ocean bucket.

**Each world also needs** its own Preview scene, test, screenshots and a line in this file.

## Known risks in the unrun code
- `build_world.gd`: `Environment.fog_mode`/depth-fog properties, `adjustment_*` and tonemap enum values are
  written from memory for 4.6 and unverified.
- The grain and noise textures are saved as uncompressed mip-mapped `ImageTexture` `.res` (≈ 350 KB + 260 KB),
  not VRAM-compressed — small, but it deviates from contract §6; switch to imported PNGs if the lead prefers.
- `props.py`: `chalkboard` frame side beams and the `stall` awning arms are likely mis-positioned; `lamp_post`
  returns a `bulbs_halo` list that `Kit.put` does not handle yet.
- `bake_ao` is uncalibrated; strength and floor values are guesses.
