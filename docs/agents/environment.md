# Environment agent — status

**Status: Boardwalk (concept 01) and Harbor (concept 02) are built, rendered, contract-tested and show up in the real game.
Alpine (concept 03) is IN PROGRESS** — see "Alpine world" below and the Alpine log at the bottom for the last finished step.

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

## Harbor world (concept 02) — what exists
- `scenes/world/harbor/Harbor.tscn` — generated. Root `Node3D` `Harbor` with `WorldEnvironment` (same sky/tonemap setup as
  Boardwalk, warm late-morning light, haze, saturation 1.22), `Sun` (the only light, 2-split shadows, 18 m, elevation ~35 deg
  from behind-left of the camera so the stall fronts are lit and the lanterns hang in the awning's shade), `Deck`
  (`StaticBody3D`, box 60 x 2 x 60, top y = 0, layer 1 — the only physics body) and `Scenery/*`. No camera/platform/cannon.
- `scenes/world/harbor/HarborPreview.tscn` — Harbor + contract camera + dummy table (gold/red) / tower / cannon.
- `tools/environment/gen_harbor.py` — **the layout** (edit positions here, never in the `.tscn`). It prints a
  `lane check: OK` line (same triangle test as the Godot test) so lane mistakes show up before the build.
- `tools/environment/props_harbor.py` — harbor props, usable from other worlds too: `rope_fence`/`bollard`, `lantern`,
  `neon_fish` (tube outline, no text), `fish`, `ice_display`, `ivy`, `produce_pile`/`produce_crate`/`light_crate`,
  `veg_rack`, `fish_stall`, `veg_stall`, `half_barrel`/`flower_barrel`, `net_drape`, `fishing_boat`, `piling`, `buoy`,
  `lighthouse`, `house`, `headland`, `seagull`. Props may return `'halos'` (additive glow sprites); `gen_harbor.put()`
  collects them into the `Glow` MultiMesh (`halo.gdshader`).
- `tests/environment/test_harbor.gd` — same contract checks as `test_boardwalk.gd` + harbor content, the Preview camera
  and `data/worlds.json -> environment_scene`.
- `tools/environment/shot_cam.gd` — screenshots from any camera (close-ups, the gameplay rig's framing via `game <top_y>`).
- `shaders/world/ocean.gdshader` got three optional uniforms (`sparkle_scale`, `sparkle_threshold`, `patch_contrast`);
  the defaults reproduce the Boardwalk look exactly (re-rendered and compared).

Content (priority order of the brief): reddish weathered plank deck; rope fence (round bollards + sagging twisted rope) along
the back edge with a life ring and a sitting gull; **left** fish-market stall — timber frame, purple sign gable with the
glowing neon fish (+ pink oval), red/white scalloped awning, 5 hanging lanterns with glow sprites, blue-grey counter with a
slanted ice display of fish behind a glass guard, shelves with lemon/veg boxes and jars, ivy over the roof and gable, two
half-barrels of pink flowers; **right** blue/white awning stall with a two-tier slanted rack of tomato / lemon / pepper /
greens crates, three more produce crates on the floor in the gap next to the table, ivy on the post; red/white/navy bunting
from the fish stall's roof to the veg stall's pole and on to both sides; **foreground** (beside the cannon lane, below
y = 1.3) teal fishing net draped over a crate, a big life ring, a second crate, a flower barrel and a rope coil;
**background** calm blue sea with fine sparkles, a moored white/red/blue fishing boat (bobs, `bob.gd`), four sailboats,
two buoys, mooring pilings, a green faceted headland with pale cliffs, woods, five small houses and the red/white
lighthouse, a hazy hill ring, two circling gulls (`orbit.gd`), 10 mesh clouds.

### Harbor measurements (540x960, Mobile renderer, lavapipe)
- Contract camera, `Harbor.tscn` alone: **16 draw calls, 16 objects** (`measure.gd`); scene total **112 k triangles**
  (props 58 k, foliage 14 k, clouds 15 k, far 9 k, deck 8 k, boat 3.5 k, ocean 3 k). 13 visible mesh instances, 3 scripted nodes.
- No new textures (the shared 512 grain + 256 noise), no new materials except `assets/environment/harbor/materials/{ocean,cloud}.tres`.

### Harbor layout rules that matter
- Phone 9:16: visible half-width is ~0.25 x distance and the toy table hides |ndc_x| < 0.61, so each side has a strip
  ~20 % of the screen wide. Left strip = sign (top), awning, two lanterns, right end of the ice display, flower barrel.
  Right strip = lighthouse (top), fishing boat, fence post with life ring, produce crates, blue awning corner; the
  foreground life ring/net is a sliver at the bottom-right. 3:4 tablets see the whole stall fronts — that view is the
  one that matches the concept's framing 1:1 (`harbor_vs_concept.png`).
- The stalls are ~1.4x real scale (counter 1.3 m, awning edge ~3 m, sign gable to 5 m): that is what puts the sign at the
  concept's screen height from the gameplay camera. Everything tall sits at z < -2.2 (outside the lane boxes); the awnings'
  inner corners reach x = -1.05 / +1.5 there, i.e. just beside a full-width tower.
- Screen stacking in the right strip, top to bottom: bunting, lighthouse, awning corner, boat (its waterline must stay above
  the veg rack's top), rope fence, floor crates. Moving the boat closer than z ~ -26 hides it behind the rack.
- Awning rails / long thin triangles must be segmented: the lane test uses triangle bounding boxes.

### Harbor screenshots (`docs/screenshots/environment/`)
- `harbor_game_21.png`, `harbor_game_33.png` — the real `Gameplay.tscn` on harbor levels (540x960).
- `harbor_game_21_tall_540x1170.png`, `harbor_game_21_tablet_768x1024.png` — same on 19.5:9 and 3:4.
- `harbor_vs_concept.png` (concept | tablet game), `harbor_vs_concept_phone.png` (concept centre crop | phone game).
- `harbor_preview.png`, `harbor_preview_tall_540x1170.png`, `harbor_preview_tablet_768x1024.png` — contract camera + dummies.
- `harbor_world.png` — the bare world from the gameplay rig's camera; `harbor_closeup_{fish_stall,veg_stall,sea}.png`.

### Harbor known gaps
- Deck is matte: the concept's wet specular streaks would need the sun in front of the camera (ours is behind it so the
  stall fronts are lit) or a dedicated deck shader. Colours are a little less saturated/contrasty than the painting.
- Stall is seen frontally (8 deg), the concept shows it at a stronger angle; the awning's left 2/3 is off-screen on phones.
- On phones the fishing net and the big foreground life ring are only slivers (lane rule); the mooring pilings are tablet-only.
- Gulls glide without wing flaps; lanterns do not sway; the lighthouse lamp is a static emissive band.
- Headland is a simple faceted dome; no harbour town / masts cluster as in the concept's far left.
- Compatibility renderer and 1080x1920 not rendered (same as Boardwalk). Camera envelope (+-0.5 m, +-3 deg) checked on four
  extreme corners only (looked fine).
- The menu's harbor page loads the scene through `data/worlds.json`; I did not render the menu itself.
- `shot_cam.gd` quirk: a camera created at runtime in a bare world scene renders with a wrong aspect under Xvfb — always
  shoot the *Preview* scene (`SHOT_HIDE=Dummies` hides the dummies).

## How to rebuild / check
```
tools/environment/build.sh boardwalk     # gen_textures + gen_boardwalk + Godot builder (render mode) + copy back (~15 s)
tools/sandbox.sh environment shot res://scenes/world/boardwalk/BoardwalkPreview.tscn \
    /home/user/Snack-smash/docs/screenshots/environment/preview.png 40 540x960
tools/sandbox.sh environment run -s res://tests/environment/test_boardwalk.gd
tools/sandbox.sh environment render --resolution 540x960 --quit-after 400 -s res://tools/environment/measure.gd -- \
    res://scenes/world/boardwalk/Boardwalk.tscn
```
Harbor:
```
tools/environment/build.sh harbor        # AO=0 tools/environment/build.sh harbor  for quick layout iterations
tools/sandbox.sh environment run -s res://tests/environment/test_harbor.gd
tools/sandbox.sh environment shot res://scenes/world/harbor/HarborPreview.tscn /abs/out.png 12 540x960
SS_BOX=environment FRAMES=30 tools/gameplay/render_level.sh 21 /abs/out.png 540x960      # the real game on a harbor level
SHOT_HIDE=Dummies tools/sandbox.sh environment render --resolution 540x960 -s res://tools/environment/shot_cam.gd -- \
    res://scenes/world/harbor/HarborPreview.tscn /abs/world.png 6 game 3.6 /abs/closeup.png -1.2 2.6 1.6 -2.7 2.7 -4 50
```
lavapipe is slow when the other agents' solvers use all cores: keep frame counts small (6-30) and never start two renders in
the same sandbox at once.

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
- Alpine world: not started.

**Harbor (concept 02)** — done, see the Harbor sections above.

**Alpine (concept 03)** — new `gen_alpine.py`. New props needed: station building with carved beams and a stone
wall, hanging flower baskets, wall clock (no numerals), bench, red train on rails, stone viaduct, snowy peaks,
meadows. Reuse `pine`, `lamp_post`, `railing` + `flower_planter`, `plank_deck`, `cloud`. No ocean bucket.

**Each world also needs** its own Preview scene, test, screenshots and a section in this file. Alpine can reuse from
`props_harbor.py`: `lantern` (street lamps / station lamps), `ivy`, `flower_barrel`, `house`, `rope_fence`, `light_crate`.


## Log
1. Wrote `gen_boardwalk.py`; first full pipeline run worked (no shader/builder errors). `preview_01.png`.
2. Builder switched to render mode (MultiMesh buffers); stall/cone/dapple placement; colours. The real game shows the world
   (intermediate screenshots removed).
3. Lane-v2-compliant prop positions, railing height 0.94 (foreground rule), warm ambient, contract test, draw calls.
4. Light AO bake on props, stronger stall pink, warm bulbs + brighter halos, string lights now end on a pole at the
   pier corner, cone/wheel/island nudged toward the centre so they survive gameplay's narrower FOV. Test re-run: PASS.
   `preview_07*.png`, `game_07.png`.

### Harbor log
1. `props_harbor.py` + `gen_harbor.py`; first build worked, composition already readable (stall left, sea view right).
2. Fixed inside-out lantern caps (lathe profiles must run bottom -> top), crisp hull bands on the boat, fuller produce
   crates, darker stall interior so the lanterns glow, bigger/bluer fish, thicker neon tube.
3. Ocean: optional finer/sparser sparkle uniforms (the default pattern was white blotches at this sun angle); headland
   rebuilt (faceted dome, cliffs, woods, houses), lighthouse 11 m.
4. Contract test `test_harbor.gd` (found a lane false-positive from an unsegmented awning rail -> segmented); python lane
   check in the layout script; 16 draw calls measured; real game rendered on levels 21 / 24 / 27 / 33.
5. Deck palette (reddish brown, less stripy), lighter sea, greener headland, buoys instead of centre pilings, life ring on
   the fence post in the phone's right strip, boat closer, bigger clouds; contrast (ambient 0.86, sun 2.05).
6. Final screenshots (540x960, 540x1170, 768x1024, comparisons), camera-envelope spot check, full CI run, this document.



### Alpine log
1. `props_alpine.py` (station wing with canopy, gable station house, window/door, stone wall, bench, clock, bracket, street lamp,
   hanging basket, flower box + daisy MultiMesh, suitcase, milk churn, track, carriage, viaduct, peak, chalet, pine MultiMesh,
   terrain) + `gen_alpine.py`; `build_world.gd` got a generic "world material from a shader" branch; new shaders
   `deck_gloss.gdshader` (polished planks) and `glow_decal.gdshader`. First build worked.
2. Layout found with the `SCREEN=1` screen-position report: L-shaped station (canopy wing along the left + gable house facing
   the camera at z = -8.6), track/railing 6 deg to the view axis on the right, viaduct raised so its arches clear the train roof.
3. Colour pass (deeper deck, richer wood/red, baked sun shading on the peaks, warm windows), `tests/environment/test_alpine.gd`
   written and passing (lane check caught an oversized lantern glow sprite).
