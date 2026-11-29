# Environment agent — status

**IN PROGRESS (Harbor, concept 02):** `scenes/world/harbor/Harbor.tscn` + `HarborPreview.tscn` are built by
`tools/environment/build.sh harbor` (`gen_harbor.py` layout + `props_harbor.py` props), the contract test
`tests/environment/test_harbor.gd` passes, 16 draw calls / 108 k triangles, and the real game renders levels 21/24 on it.
Still polishing (deck sheen, prop details) and the final screenshots/doc section below are not written yet.
If you take over: run `tools/environment/build.sh harbor`, then `tools/sandbox.sh environment run -s res://tests/environment/test_harbor.gd`,
then `SS_BOX=environment FRAMES=20 tools/gameplay/render_level.sh 21 /abs/out.png 540x960` and compare with the concept.


**Status: Boardwalk world is built, rendered, contract-tested and shows up in the real game.**
Last update: step 4 "light AO bake, final placement, final screenshots" (see log at the bottom). Nothing is in progress.

## What exists
- `scenes/world/boardwalk/Boardwalk.tscn` — generated. Root `Node3D` `Boardwalk` with `WorldEnvironment` (procedural sky
  shader, filmic tonemap, depth fog/haze, saturation 1.2), `Sun` (the only light, 2-split shadows, 17 m), `Deck`
  (`StaticBody3D`, box 60 x 2 x 60, top y = 0, layer 1 — the only physics body) and `Scenery/*` (15 mesh instances).
  No camera, no platform, no cannon.
- `scenes/world/boardwalk/BoardwalkPreview.tscn` — Boardwalk + contract camera (0, 2.25, 6.6) -> (0, 1.85, 0), FOV 46,
  dummy table/tower/cannon. Screenshots only.
- `assets/environment/boardwalk/**`, `assets/environment/shared/**` — baked `ArrayMesh` `.res`, materials, textures (generated).
- `tools/environment/gen_boardwalk.py` — **the layout**. Edit positions here, never in the `.tscn`.
- `tests/environment/test_boardwalk.gd` — CI-style contract test (PASS/FAIL lines, `quit(1)`/`quit(0)`, headless).
- `tools/environment/measure.gd` — draw-call / primitive measurement (needs a rendering context).

Scene content: plank deck (planks along X), railing across the back (z = -6.95) and down the right side (x = 2.6) with a
life ring, rope wrap and rope coil; pink/white striped ice-cream stall on the left with a giant soft-serve cone, candy
jars, chalkboard (drawn cone, no text) and bunting; hydrangea planter, crates, fruit crate, purple star-flower planter and
barrel at the sides; two palms + broad-leaf plant top-left; two runs of string lights with warm bulbs + additive halos;
an invisible shadow-only palm crown that dapples the foreground deck; ocean shader; island + pink ferris wheel
(10 coloured gondolas, rotating via `scripts/world/ferris_wheel.gd`) and a sailboat on the right; 8 mesh clouds; hill ring.

## How to rebuild / check
```
tools/environment/build.sh boardwalk     # gen_textures + gen_boardwalk + Godot builder (render mode) + copy back (~15 s)
tools/sandbox.sh environment shot res://scenes/world/boardwalk/BoardwalkPreview.tscn \
    /home/user/Snack-smash/docs/screenshots/environment/preview.png 40 540x960
tools/sandbox.sh environment run -s res://tests/environment/test_boardwalk.gd
tools/sandbox.sh environment render --resolution 540x960 --quit-after 400 -s res://tools/environment/measure.gd -- \
    res://scenes/world/boardwalk/Boardwalk.tscn
```
The builder **must run with a rendering context** (`sandbox.sh ... render`, already wired into `build.sh`): the headless
dummy RenderingServer silently drops MultiMesh buffers (first build had invisible bulbs/flowers and black gondolas).
For the same reason the builder stores every MultiMesh's instance transforms as node metadata `instance_transforms`,
which the headless test reads.

## Measurements (540x960, Mobile renderer, lavapipe)
- Contract camera, `Boardwalk.tscn` alone: **19 draw calls, 19 objects**, 240 k primitives per frame as reported by
  `RenderingServer.get_rendering_info` (scene total 113 k triangles: props 43 k, foliage 18 k, clouds 12 k, wheel 11 k, deck 7 k).
- Test output: all 19 checks PASS (`RESULT PASS (0 failed)`), 15 visible mesh instances, 109 202 triangles.

## Layout rules that matter (lane v2, CONTRACTS section 8)
Visible half-width at depth d is only 0.239*d on 9:16 (0.318*d on 3:4), and a typical tower hides the middle ~60 % of
the screen, so scenery reads only in the outer ~17-20 % strips and above the tower. The stall is placed so that strip shows
the cone, chalkboard, jars and awning; the wheel/island/sailboat sit on the right. Foreground props beside the cannon
lane (pots/crates at z ~ 2.8, |x| >= 0.9) are slivers on phones and fully visible on tablets — that is what the lane
allows. The test checks triangles (not AABBs) against both lane boxes and the y <= 1.3 foreground rule; the shadow-only
leaf crown is excluded on purpose (it is invisible and has no collider).

## Toolkit (unchanged from the first agent, now exercised)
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


## Screenshots (`docs/screenshots/environment/`)
- `preview_07.png` — contract camera, 540x960, dummy tower (final).
- `preview_07_tablet_768x1024.png`, `preview_07_tall_540x1170.png` — same scene on 3:4 and 19.5:9.
- `game_07.png` — the real `Gameplay.tscn` (level 1) with the Boardwalk instanced by gameplay.
- `preview_01.png` — first run of the pipeline, for comparison (MultiMesh bug visible: black gondolas, no bulbs).

## Known gaps / next
- `bake_ao` runs on the `props` bucket only, at a light setting (strength 0.28, floor 0.74; 0.6/0.5 looked muddy).
  Deck and foliage are not AO-baked (deck vertices are too sparse); contact shadows there are decal quads.
  `AO=0 tools/environment/build.sh boardwalk` skips the bake.
- Looked at 540x960, 540x1170 and 768x1024 with the contract camera, plus gameplay's own (narrower) level-1 camera.
  Not rendered: 1080x1920 and the systematic camera +-0.5 m / +-3 deg sweep. On a raw 19.5:9 crop of the contract
  camera the cone is half off-screen (gameplay widens the FOV on tall screens, see `scripts/gameplay/camera_rig.gd`).
- Compatibility renderer not tried.
- Concept details still missing: second (yellow/teal) stall, more clouds near the horizon, sea sparkle tuning, hills are
  barely visible, no seagulls; the stall's left half is off-screen on phones by design.
- Textures are uncompressed `ImageTexture` `.res` (grain 512 L8, noise 256 RGB) rather than VRAM-compressed imports.
- Harbor and Alpine worlds: not started.

**Harbor (concept 02)** — new `gen_harbor.py` reusing `plank_deck`, `railing`, `stall`, `awning`, `bunting`,
`crate`, `fruit_crate`, `barrel`, `life_ring`, `rope_*`, `sailboat`, `island`, `cloud`. New props needed: fish
stall with an emissive fish-outline sign (tube shape, no text) and an ice display of fish, hanging lanterns
(`lamp_post` head + `halo`), ivy (leaf cards on a wall), lighthouse on a hill, fishing boat, vegetable stand,
net, rope posts, seagulls (`orbit.gd`). Red/white and blue/white awnings, red/white/navy bunting.

**Alpine (concept 03)** — new `gen_alpine.py`. New props needed: station building with carved beams and a stone
wall, hanging flower baskets, wall clock (no numerals), bench, red train on rails, stone viaduct, snowy peaks,
meadows. Reuse `pine`, `lamp_post`, `railing` + `flower_planter`, `plank_deck`, `cloud`. No ocean bucket.

**Each world also needs** its own Preview scene, test, screenshots and a line in this file.


## Log
1. Wrote `gen_boardwalk.py`; first full pipeline run worked (no shader/builder errors). `preview_01.png`.
2. Builder switched to render mode (MultiMesh buffers); stall/cone/dapple placement; colours. The real game shows the world
   (intermediate screenshots removed).
3. Lane-v2-compliant prop positions, railing height 0.94 (foreground rule), warm ambient, contract test, draw calls.
4. Light AO bake on props, stronger stall pink, warm bulbs + brighter halos, string lights now end on a pole at the
   pier corner, cone/wheel/island nudged toward the centre so they survive gameplay's narrower FOV. Test re-run: PASS.
   `preview_07*.png`, `game_07.png`.
