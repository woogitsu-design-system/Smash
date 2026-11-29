# Environment agent — status

**Status: Boardwalk (concept 01), Harbor (concept 02), Alpine (concept 03) and Candy Works (levels 61-80, no concept image, waits
for the owner's approval) are built, rendered and contract-tested.** Last update: "Candy Works" (section near the bottom). The
"Motion + lamp" section supersedes the older "does not move / does not sway / glide only" remarks. Nothing is in progress.

## What exists
- `scenes/world/boardwalk/Boardwalk.tscn` — generated. Root `Node3D` `Boardwalk` with `WorldEnvironment` (procedural sky
  shader, filmic tonemap, depth fog/haze, saturation 1.2), `Sun` (the only light, 2-split shadows, 17 m), `Deck`
  (`StaticBody3D`, box 11.75 x 2 x 15.7 = the visible deck only, top y = 0, layer 1 — the only physics body) and `Scenery/*` (15 mesh instances).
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
  (`StaticBody3D`, box 17 x 2 x 15.55 = the visible deck only, top y = 0, layer 1 — the only physics body) and `Scenery/*`. No camera/platform/cannon.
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

## Alpine world (concept 03) — what exists
- `scenes/world/alpine/Alpine.tscn` — generated. Root `Node3D` `Alpine` with `WorldEnvironment` (same procedural sky / filmic
  tonemap setup, deep blue zenith, crisp sun, light blue haze from 60 m, saturation 1.25), `Sun` (the only light, 2-split
  shadows, 19 m, elevation ~38 deg from behind the camera and a little from the left), `Deck` (`StaticBody3D`, box 60 x 2 x 60,
  top y = 0, layer 1 — the only physics body) and `Scenery/*` (12 mesh instances + 3 MultiMeshes). No camera/platform/cannon,
  no scripts.
- `scenes/world/alpine/AlpinePreview.tscn` — Alpine + contract camera + dummy table (yellow/red) / tower / cannon.
- `tools/environment/gen_alpine.py` — **the layout** (edit positions here, never in the `.tscn`). Prints `lane check: OK`
  (same triangle test as the Godot test, plus flower instances and glow sprites). `SCREEN=1 python3 tools/environment/gen_alpine.py`
  prints where every key prop lands on a 9:16 phone and a 3:4 tablet for the gameplay rig (% from the left / top) — the
  whole layout was found with that table before the first render, use it for any change.
- `tools/environment/props_alpine.py` — alpine props, usable from other worlds: `station` (long wing with a canopy on posts:
  rafters with carved tails, red fascia + scalloped trim, purlin, arched braces, tie beams), `station_house` (gable front, stone
  base, timber walls, red panels, bargeboard with scallops, open carved truss, purlin ends on brackets, finial), `window` (lit,
  lattice, shutters), `door`, `stone_wall` / `stone_block`, `planks`, `arc_brace`, `bench`, `station_clock` (ticks + hands, no
  numerals), `scroll_bracket`, `street_lamp`, `hanging_basket`, `flower_box`, `daisy_mesh` + `flower_xf` (flowers are MultiMesh
  instances), `suitcase`, `milk_churn`, `track`, `carriage`, `viaduct`, `peak` (faceted, baked sun shading), `chalet`,
  `pine_mesh` (MultiMesh source), `terrain`. Props may return `'halos'` and `'flowers'`; `gen_alpine.put()` collects them.
- `shaders/world/deck_gloss.gdshader` — polished plank deck (env_vcol conventions + grain-modulated roughness + a warm
  view-dependent sheen broken into broad streaks; no screen/depth textures). `shaders/world/glow_decal.gdshader` — additive
  pools of lamp light on the deck.
- `tools/environment/build_world.gd` got a generic branch: `W.extra[<material name>] = dict(shader='<file in shaders/world>',
  use_grain=True, <uniforms>)` creates `assets/environment/<world>/materials/<name>.tres` (used for `deck_gloss`, `glow_decal`).
- `tests/environment/test_alpine.gd` — same contract checks as `test_harbor.gd` + alpine content (MultiMesh pines / flowers,
  deck shader, <= 10 shared materials, textures <= 1024, Preview camera, `data/worlds.json -> environment_scene`).
- `tools/environment/shot_cam.gd`: `SHOT_WORLD=alpine` selects that world's rig tweak for the `game` camera.

Content (priority order of the brief): polished warm plank deck (planks along X, glossy sheen band in the mid distance, dappled
leaf shadows at the bottom corners from an invisible shadow-only branch); **left** the L-shaped station: a long wing whose
canopy runs along the platform (posts on stone plinths, arched braces, carved pendants, rafters, red fascia with a cream
scalloped trim) and, at its far end, the gable-fronted station house facing the camera (stone base with quoins, honey timber,
red panels, red bargeboard descending to the right exactly like the concept's roof edge, open carved truss); under the canopy
two warm lit lattice windows with red shutters and flower boxes, a hanging lantern (glow sprite + light baked into the vertex
emission of the wall around it), three hanging baskets of pink flowers, the round station clock, two benches, milk churns,
suitcases, a flower barrel; **right** the platform edge runs 6 deg to the view axis: stone kerb, wooden railing with five
flower boxes (pink / red / white daisies), two ornate street lamps with warm glass, the red train (four carriages, cream
window frames, lit windows, gold lines, grey roofs) on a ballasted track with sleepers; **foreground** (beside the cannon
lane, below y = 1.3) two flower planters on the right, suitcases + a milk churn + a flower barrel on the left;
**background** faceted meadows and hills, the stone arch viaduct (16 arches) across the valley, six chalets with lit windows,
201 pines (one MultiMesh: near the station, in the valley, forests on the hills), seven snowy peaks with blue shadow facets,
12 mesh clouds.

### Alpine measurements (540x960, Mobile renderer, lavapipe)
- Contract camera, `Alpine.tscn` alone: **15 draw calls, 15 objects** (`measure.gd`); scene total **163 k triangles** (props 50 k,
  pines 36 k, foliage 17 k, props_ns 14 k (train, track, kerb), flowers 13 k, clouds 13 k, far 9 k, deck 7 k, shadow-only
  dapple 4 k). 7 distinct materials, no new textures (the shared 512 grain + 256 noise).
- Test output: 40 checks PASS (`RESULT PASS (0 failed)`), 11 visible mesh instances, 159 539 visible triangles (the shadow-only branch is not counted), runs in ~6 s.

### Alpine layout rules that matter
- The phone lens is narrow: a wall parallel to the view axis 4 m to the side is outside the frustum until 16 m away. So the
  station is L-shaped: the house front (z = -8.6) faces the camera and carries everything that must read on a phone (window,
  flower box, bench, basket, lantern, clock all sit between 5 % and 25 % of the screen width, see the `SCREEN=1` table), the
  wing only contributes its canopy posts (5 % and 16 %) and the eave line that runs from the top-left corner to (24 %, 22 %).
- The house roof's right eave ends at (37 %, 15 %): that is the concept's red roof edge. Do not move the house right of
  x = -1.5 or the roof covers the tower.
- Everything long near the lane must be split: the lane test uses triangle bounding boxes (railing = pieces of two spans,
  the wing's long beams are legal only because their whole bounding box stays left of x = -1.6). Glow sprites count too:
  the near lantern's halo is clamped so it stays out of the table lane.
- Right strip, top to bottom on a phone: sky + clouds, peak, forest hills + chalets (20-24 %), viaduct (23-31 %, raised until
  its arches cleared the train roof), train (30-48 %), railing + flower boxes (45-57 %); the street lamp crosses all of it at
  82 %. The train runs away 6 deg to the view axis and passes behind the tower.
- Sun: travel direction (0.24, -0.62, -0.75). More from the left puts the whole deck behind the table into the station's
  shadow; more frontal leaves the train side unlit (it already carries a little emission to stay red).
- Camera far plane in the game is 400 m: peaks sit at z = -280..-322, clouds no further than z = -352.

### Alpine screenshots (`docs/screenshots/environment/`)
- `alpine_game_41.png`, `alpine_game_52.png` — the real `Gameplay.tscn` on alpine levels (540x960).
- `alpine_game_41_tall_540x1170.png`, `alpine_game_41_tablet_768x1024.png` — same on 19.5:9 and 3:4.
- `alpine_vs_concept.png` (concept | tablet game), `alpine_vs_concept_phone.png` (concept centre crop | phone game).
- `alpine_preview.png`, `alpine_preview_tall_540x1170.png`, `alpine_preview_tablet_768x1024.png` — contract camera + dummies.
- `alpine_world.png`, `alpine_world_tablet_768x1024.png` — the bare world from the gameplay rig's camera;
  `alpine_closeup_{station,canopy,train,valley}.png`.

### Alpine known gaps
- The deck is satin, not mirror-glossy: no real reflections of the table / lamps (no SSR on Mobile); the sheen is a fresnel
  term with streaks. Shadowed planks far away go slightly lilac (sky ambient).
- On phones the station details are small and partly behind the two canopy posts; the big foreground lantern and the wing's
  wall, bench and door are tablet-only (they are left of the phone frustum). The clock hangs on the house wall, not on a
  bracket as in the concept (the bracket prop exists but is unused).
- Products that fly over the railing rest on the invisible deck collider above the track bed / inside the train (alpine
  only: boardwalk and harbor no longer have a floor over the sea, see "Water contract").
- The train does not move, the lanterns and baskets do not swing (only their leaves sway), no steam, no people.
- Pines are simple 4-tier cones; the forest on the hills is ~120 instances + a dark green ground tone, not a closed canopy.
- Compatibility renderer and 1080x1920 not rendered. Camera envelope (+-0.5 m, +-3 deg) checked on two extreme corners only.
- The menu's alpine page loads the scene through `data/worlds.json`; I did not render the menu itself.

## Water contract (deck collider = visible deck)

Phone playtest: products knocked off the back rolled on an invisible floor above the sea. Fixed at the source:

- The `Deck` collider of **boardwalk** and **harbor** is now exactly the visible plank rectangle from the generator
  constants (`DX0, DX1, DZ0, DZ1`): boardwalk x -9.0..2.75, z -7.1..8.6; harbor x -8.5..8.5, z -6.95..8.6. Still one
  `StaticBody3D`, one `BoxShape3D`, top at y = 0, layer 1. Beyond it there is nothing to stand on.
- The scene root carries metadata for gameplay: `water_y` (float, = `SEA_Y` = -1.1) and `deck_rect` (`Rect2` in x/z,
  identical to the collider). Written by `build_world.gd` when the generator's `deck` dict has `water_y`.
- **Alpine has no water** (flat ground at y ~ -0.95 and the track bed at -0.42 all round, buildings on the left), so it keeps
  the 60 x 2 x 60 floor and declares no metadata; gameplay treats "no `water_y`" as "no water".
- `tests/environment/test_boardwalk.gd` / `test_harbor.gd` assert the collider is the deck only, still covers the play
  arena, and that `deck_rect` matches it. Draw calls / triangles unchanged (boardwalk 15 instances, 109 202 tris).

## How to rebuild / check
```
tools/environment/build.sh boardwalk     # gen_textures + gen_boardwalk + Godot builder (render mode) + copy back (~15 s)
tools/sandbox.sh environment shot res://scenes/world/boardwalk/BoardwalkPreview.tscn \
    /home/user/Snack-smash/docs/screenshots/environment/preview.png 40 540x960
tools/sandbox.sh environment run -s res://tests/environment/test_boardwalk.gd
tools/sandbox.sh environment render --resolution 540x960 --quit-after 400 -s res://tools/environment/measure.gd -- \
    res://scenes/world/boardwalk/Boardwalk.tscn
```
Alpine:
```
tools/environment/build.sh alpine        # AO=0 tools/environment/build.sh alpine  for quick layout iterations
SCREEN=1 python3 tools/environment/gen_alpine.py      # where the props land on a phone / tablet (no Godot needed)
tools/sandbox.sh environment run -s res://tests/environment/test_alpine.gd
SS_BOX=environment FRAMES=30 tools/gameplay/render_level.sh 41 /abs/out.png 540x960
SHOT_WORLD=alpine SHOT_HIDE=Dummies tools/sandbox.sh environment render --resolution 540x960 -s res://tools/environment/shot_cam.gd -- \
    res://scenes/world/alpine/AlpinePreview.tscn /abs/world.png 6 game 3.6 /abs/closeup.png -0.4 2.3 -2.6 -3.3 2.5 -8.6 52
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
- Alpine world: done, see its own section.

**Harbor (concept 02)** — done, see the Harbor sections above.

**Alpine (concept 03)** — done, see the Alpine sections above.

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
4. Real game rendered on levels 41 / 44 / 47 / 52 (the gameplay agent's alpine levels exist): oversized lamp halos read as haze ->
   shrunk; train body less glossy + a little emission so it stays red; sun moved behind the camera so the deck behind the
   table is sunlit; darker, browner deck with broad sheen streaks; shadow-only branch for the dappled corners; second bench.
5. Triangle trim (single-sided daisies, lighter clouds / dapple): 183 k -> 163 k. 15 draw calls measured.
6. Final screenshots (540x960, 540x1170, 768x1024, comparisons, closeups), camera-envelope spot check on two extreme corners
   (looked fine), full CI run, this document.


### Motion + lamp log (2026-11-29, third environment agent)
1. **Alpine street lamp (level 42)**: the near lamp moved 0.46 m outward onto the railing line (`gen_alpine.py`, `RZ + 0.06`); on a
   9:16 phone its head now spans 84-97 % of the width (was 76-90 %; a full-width tower hides up to 80.5 %), tablet 76-86 %. The second
   lamp (61 % of the width = always behind the tower, visible through gaps) was removed. `alpine_game_42_before.png` / `_after.png`.
2. **Alpine train moves**: the four carriages are one 4-instance MultiMesh (`Scenery/Train/Carriages`, 3.2 k tris each) under the
   scripted node `Scenery/Train` (`scripts/world/train.gd`): 14 s parked at the old pose (level start = concept composition), 20 s
   pulling out along +X (away from the camera, never towards the lane) into a new tunnel portal in a small pine hill at the end of
   the track (`props_alpine.tunnel_hill`, bucket `tunnel`), 6 s away, 20 s rolling back in. A carriage is hidden once it is entirely
   behind the portal wall. `train.gd.offset_at()` is a pure function (tests sample the loop).
3. **Sway** (`shaders/world/env_sway.gdshaderinc`, shared by `env_swing.gdshader` and `halo.gdshader`): a hanging thing is tagged with
   `drop` (metres below its hook) and `phase` (integer part = swing direction in 22.5 deg steps, fraction = tempo / time offset); the
   vertex shader shears it by <= 0.075 rad (about 4 deg). Meshes carry it in UV (`props.hang`, `props.hang_string`), MultiMesh instances
   (bulbs, glow sprites) in `INSTANCE_CUSTOM` (`build_world.gd`: multimesh key `custom`), so lantern, bulb and glow move as one.
   Harbor: the 5 awning lanterns (`fish_stall` now returns them under `'hung'`; they swing along the awning = world X only).
   Alpine: the far canopy lantern (the near one hangs at x = -2.2, beside the play volume, and stays still). Boardwalk: both strings of
   lights swing square to their own line, bulbs + halos ride along. New bucket `swing` per world (+1 draw call).
4. **Boats** (`shaders/world/env_float.gdshader`, bucket `floaters`, `props.afloat`): harbor's 4 sailboats + 2 buoys and boardwalk's
   sailboat bob, roll (mast tip leans 2 deg) and drift to and fro along their heading (4-8 m, one way in ~40 s; buoys 0.3 m) in the
   vertex shader: no script, one draw call per world. The harbor fishing boat keeps `bob.gd` and stays moored (stacking rule).
5. **Gulls** (`shaders/world/env_flap.gdshader`, `props.flap`): wings flap in ~3 s bursts about every 15 s and glide in between; the
   orbit stays `orbit.gd`. Boardwalk got two gulls too (`Scenery/GullA`, `GullB`).
6. Tools: `tools/environment/seq_shot.gd` (N frames in one Godot run; `--fixed-fps 10` = 0.1 s of scene/shader time per frame) and
   `tools/environment/contact_sheet.py` (frames + zoomed crops + difference row). Tests: every `test_<world>.gd` got a "background
   motion" block (animated nodes exist, use the right shader, stay out of |x| < 2.3, z in [-2.5, 5.5] incl. their travel; the train
   loop is sampled through `offset_at`).

### Motion: rules that matter
- **Gameplay / solver**: lite mode never instantiates the environment scene (`gameplay.gd`), so none of this exists in the solver. In
  the full scene the motion is vertex shaders (`TIME`) and three kinds of `_process` scripts on plain `Node3D`s (train, orbit, bob,
  wheel); no physics nodes, no colliders, no `_physics_process`. Scripted nodes stop with the tree when the game pauses; shader motion
  keeps running (cosmetic).
- **Play volume**: nothing animated comes inside |x| < 2.3, z in [-2.5, 5.5]. The train only moves away from the camera (local +X of
  `Scenery/Train`). Pre-existing: the harbor lantern at x = -2.2 statically reaches z = -2.45 (5 cm inside that box, outside the
  contract lane z < -2.2); it swings along X only, so the motion adds nothing towards the lane.
- **Compatibility renderer**: only `TIME`, sines and `INSTANCE_CUSTOM` in vertex shaders; no instance uniforms, no screen/depth
  textures. Rendered with `--rendering-driver opengl3 --rendering-method gl_compatibility` for all three worlds: no shader errors,
  same motion (`motion_compat.png`).
- New animated mesh under `env_swing`: UV is (drop, phase), so there is **no wood grain** on it (fine for iron / glass / wire).
- The alpine `deck` collider still covers the track bed: a product that lands on the track is passed through by the train (cosmetic).

### Motion: measurements (540x960, Mobile renderer, lavapipe, contract camera, world scene alone)
| world | draw calls before -> after | triangles before -> after | scripted nodes |
|---|---|---|---|
| boardwalk | 19 -> 22 (swing, floaters, 2 gulls; `far` lost nothing) | 113 k -> 113.2 k | 1 -> 3 (wheel + 2 gull orbits) |
| harbor | 16 -> 19 (swing, floaters; props_ns emptied into them) | 112 k -> 112.2 k | 3 (unchanged) |
| alpine | 15 -> 19 (swing, tunnel, carriages MultiMesh; the 4th was not identified) | 163.3 k -> 166.2 k | 0 -> 1 (train) |
Budget: <= 150 draw calls, <= 200 k triangles (tests). No new textures; new materials per world: `swing`, `flap`, `float` (`.tres`).

### Motion: screenshots (`docs/screenshots/environment/`)
- `alpine_game_42_before.png` / `alpine_game_42_after.png` (level 42), `alpine_game_47_lamp.png`, `alpine_game_55_lamp.png`.
- `motion_boardwalk.png`, `motion_harbor.png`, `motion_alpine.png`: 6 frames 0.5 s apart + zoomed crops + difference row.
- `motion_alpine_train_loop.png`: the 60 s train loop, 8 frames 7.5 s apart. `motion_compat.png`: Compatibility renderer.
```
SHOT_WORLD=harbor SHOT_HIDE=Dummies tools/sandbox.sh env render --fixed-fps 10 --resolution 540x960 \
    -s res://tools/environment/seq_shot.gd -- res://scenes/world/harbor/HarborPreview.tscn /abs/prefix 10 6 5 game 3.6
python3 tools/environment/contact_sheet.py out.png "label" 0.5 --crop 0,310,130,430@2 --diff /abs/prefix_[0-5].png
```

### Motion: known gaps
- Sailboats drift to and fro (they sail backwards half the time; not noticeable at 50-100 m). The carriage end that leads into the
  tunnel is a plain red wall with a dark door panel; there is no locomotive. Wheels do not turn, no steam.
- Hanging baskets (alpine) and bunting keep their leaf/flag sway only. The street lamp and the near alpine lantern are rigid.
- Motion sheets were rendered on the bare worlds; the real game was rendered as stills only (levels 21, 42, 47, 55).
- The older Alpine sections above are stale in these points: there is **one** street lamp (at 91 % of a phone's width, not two /
  82 %), the scene has one script (`train.gd`), 19 draw calls, 166 k triangles, and a tunnel hill at the end of the track. The older
  stills (`alpine_world*`, `alpine_vs_concept*`, `alpine_game_41/52`, `alpine_preview*`, `alpine_closeup_*`, and the harbor /
  boardwalk stills) predate the lamp, tunnel, gull and lantern changes.
- Level scan (read-only): all alpine levels 41-60 use platform radius 1.08 and product centres within |x| <= 0.95, so the table rim
  is the widest thing on screen in every one of them; 42 / 47 / 55 (phone) and 42 (3:4 tablet) were rendered, the lamp is clear.
- Long sequences `motion_harbor_drift.png`, `motion_boardwalk_drift.png` (8 frames 10 s apart): no boat runs into the headland,
  the island, the fishing boat or another boat over a full drift cycle.

## Candy Works world (levels 61-80) — what exists
Owner decision 2026-11-29: levels 61-80 are a new world. There is no concept image; it is designed in the style of the three
paintings and waits for the owner's approval of real screenshots.

- `scenes/world/candy_works/CandyWorks.tscn` — generated. Root `Node3D` `CandyWorks`, same contract as the other worlds:
  `WorldEnvironment` (the shared sky shader, seen through the windows; filmic, light warm depth fog, saturation 1.22), `Sun` (the only
  light, from behind the camera and a little from the left), `Deck` (`StaticBody3D`, box 60 x 2 x 60, top y = 0, layer 1 — the only
  physics body; indoors, so **no `water_y` / `deck_rect` metadata**) and `Scenery/*`. No camera, platform, cannon or script.
- `scenes/world/candy_works/CandyWorksPreview.tscn` — contract camera + dummy table (cream / pink), tower, cannon.
- `tools/environment/gen_candy_works.py` — **the layout** (prints `lane check: OK`; `SCREEN=1` prints where the key props land on a
  phone / tablet). `tools/environment/props_candy.py` — the props: `tile_floor`, `window_wall` (real arched openings), `wainscot`,
  `lollipop_disc` / `lollipop_stick`, `gear`, `candy_pipe`, sweets (`sw_donut`, `sw_cupcake`, `sw_candy`, `sw_macaron`, `sw_choc`,
  `sw_swirl`, `sweet(i)`), `conveyor`, `cleat`, `gauge` (ticks only), `gumball_dome`, `candy_machine`, `icing_drips`, `glaze_tunnel`,
  `candy_lift` / `lift_tray`, `pendant_lamp`, `gift_box`, `big_jar`, `cart`, and the motion tags `spin()` / `convey()`.
- `shaders/world/env_spin.gdshader` (turns about world Z: UV = pivot x/y, UV2.x = rad/s) and `env_convey.gdshader` (straight run that
  wraps: UV.x = phase, material `travel` + `rate`). `build_world.gd` was not changed (generic `extra[<name>] = dict(shader=...)`).
- `tests/environment/test_candy_works.gd` — the contract checks of the other worlds + no water metadata, flat floor, the stricter
  play volume, and the motion checks. `tools/ci/run_tests.sh` finds it by itself (`find tests -name 'test_*.gd'`).
- `tools/environment/game_in_world.gd` — dev render: the real `Gameplay.tscn` of any existing level with its environment swapped for
  another world scene (no level data touched). Used for the in-game shots because no level 61+ exists yet.

Content: glazed caramel / cream checker floor (`deck_gloss`), aqua walls with cream pilasters, a pink / cream striped dado and five
tall arched windows (real holes: blue sky + drifting clouds). Along the back (z = -8.9): **left** the mint sweet-making machine (dial
without numerals, buttons, porthole, a meshing pair of turning gears, gumball globe on top, pink / white pipe up into the wall),
a belt that carries nine sweets through the cream **glazing tunnel** with pink icing (it sits exactly behind the tower and hides the
motion there), **right** the blue bucket lift: trays with sweets ride up behind a striped awning, a gear turns on its top housing.
Giant swirl lollipops (heads turn slowly), gift boxes, jars of sweets, a cart; five pendant lamps that sway, pastel bunting.
Foreground beside the cannon lane (below y = 1.3): gift boxes, jars, a small lollipop.

### Candy Works measurements (540x960, Mobile renderer, lavapipe, world scene alone)
- **18 draw calls, 18 objects** (`measure.gd`, measured before the last tile / intake tweak, same buckets); **63.9 k triangles**
  (props 33.6 k, clouds 7.6 k, far 4.1 k, convey 3.7 k, convey_up 3.6 k, spin 3.4 k, deck 2.3 k, swing 2.3 k, props_ns 1.6 k,
  glass 1.6 k, cloth 0.2 k). Test: 13 visible mesh instances (12 meshes + the glow MultiMesh), 11 materials, no new textures, 0 scripts.
- Budgets: <= 150 draw calls, <= 200 k triangles.

### Candy Works rules that matter
- Phone strips are ~105 px wide, so each side is a VERTICAL stack: left = window, lamp, globe + pipe, machine front with gears,
  lollipop; right = window, lamp, lift, gift boxes. The belt itself is mostly a tablet thing (phones see one sweet enter the lift).
- Walls, ceiling, bunting and the lift trays are in no-shadow buckets (one sun, indoors). The ceiling stops at z = -2.6: the lane test
  has no upper bound, a ceiling over the table would count as "geometry in the lane".
- Play volume: besides CONTRACTS section 8, nothing above the floor in |x| < 2.3, z in [-2.5, 2.2]; in front of that only the low
  foreground props beside the cannon lane. All motion is at z < -4 and the belt runs sideways, the lift straight up.
- `env_convey` wraps where the item is hidden: the belt run starts inside the machine and ends inside the lift's intake, the lift
  run starts inside the intake and ends inside the top housing. Keep both ends inside a hood when moving things.
- `env_spin` / `env_convey` / `env_swing` work in world space: their mesh instances must stay at the origin (tested).
- Meshing gears: `gear_pair()` in the layout sets phases and speeds (speed ~ 1 / teeth, opposite sign).

### Candy Works screenshots (`docs/screenshots/environment/`)
- `candy_works_game_01_phone_540x960.png`, `candy_works_game_14_phone_540x960.png` (tall tower), `candy_works_game_01_tall_540x1200.png`
  (9:20), `candy_works_game_01_tablet_768x1024.png` — the real game with an existing level's tower (`game_in_world.gd`).
- `candy_works_motion.png` — 6 in-game frames 0.5 s apart + crops + difference row. `candy_works_motion_compat.png` — Compatibility
  renderer (opengl3), no shader errors, same motion. `candy_works_closeup_line.png`, `candy_works_closeup_machine.png`.
```
tools/environment/build.sh candy_works            # AO=0 for quick layout iterations
SS_LEVEL=1 tools/sandbox.sh environment render --fixed-fps 60 --resolution 540x960 -s res://tools/environment/game_in_world.gd -- \
    res://scenes/world/candy_works/CandyWorks.tscn /abs/prefix 40 [count step_frames]
```

### Candy Works known gaps
- Not approved by the owner yet. Compared with the paintings it is flatter and more pastel: no painted light, simple wall, and the
  floor is still lighter than the concepts' decks (the sunlit cream tiles are close to white).
- The shots use boardwalk / other levels' towers, the default table skin and no camera tweak (`WORLD_TWEAKS` has no `candy_works`
  entry; `Platform.set_skin("candy_works")` is the cannon agent's). The game's own Compatibility tuning was not rendered, only the
  bare world. 1080x1920 and the camera envelope were not rendered.
- Sweets wrap by teleporting inside the hoods; after an hour `TIME` rolls over and the gears / belt jump once.
- Products that fly behind the table land on the flat collider and visually pass through the machines (no colliders, as in alpine).
- No steam, no workers, the belt surface itself does not scroll (cleats ride on it instead).

### Candy Works log (fourth environment agent, 2026-11-29)
1. Thin slice: props, layout, two shaders, test, first build (no builder changes).
2. Colour pass after the first renders (too pale / foggy): saturated palette, fog 0.1, warm caramel tiles, deeper aqua wall, pilasters.
3. `SCREEN=1` layout pass: machine and lift moved into the phone strips, lollipop lowered so it does not cover the gears, lift
   shortened so the lamp sits above it, cart moved to the tablet zone.
4. `game_in_world.gd`; in-game shots (phone, 9:20, tablet, tall tower); motion sheet; bunting and lift trays stop casting shadows;
   sweets enlarged; Compatibility render; draw calls measured; full CI run.
5. Review pass: lift intake raised to 1.62 m and the tray run shortened so the tallest sweet wraps out of sight (the generator now
   asserts this), darker tiles (the floor sampled near white in game); all in-game shots and the motion sheet re-rendered. The
   Compatibility sheet predates this tweak (shaders unchanged).

## Rooftop Fair world (levels 81-100) — what exists
Owner decision 2026-11-29: levels 81-100 are a new world. There is no concept image; it is designed in the style of the three
paintings and waits for the owner's approval of real screenshots. `data/worlds.json` already listed `rooftop_fair` with a
harbor fallback; now that the scene exists the fallback is no longer used.

- `scenes/world/rooftop_fair/RooftopFair.tscn` — generated. Root `Node3D` `RooftopFair`, same contract as the other worlds:
  `WorldEnvironment` (shared sky shader: gold horizon into dusty rose, blue only at the zenith, filmic, warm depth fog, saturation 1.2), `Sun` (the only light: low,
  warm, from behind the camera and a little from the left, so the tower is front-lit), `Deck` (`StaticBody3D`, box 60 x 2 x 60,
  top y = 0, layer 1 — the only physics body; a flat roof, **no sea, no `water_y` / `deck_rect` metadata**, the alpine / candy
  choice: no new gameplay behaviour at the roof edge) and `Scenery/*`. No camera, platform or cannon.
- `scenes/world/rooftop_fair/RooftopFairPreview.tscn` — contract camera + dummy table, tower, cannon.
- `tools/environment/gen_rooftop_fair.py` — **the layout** (prints `lane check: OK`; `SCREEN=1` prints where the key props land on
  a phone / tablet). `tools/environment/props_rooftop.py` — the props: `paver_floor`, `parapet` (with a painted rail), `chimney`,
  `water_tank`, `stair_hut`, `carousel` + `horse`, `game_stall` (tin pyramids, ring targets, hanging balls and stars), `can_pyramid`,
  `bullseye`, `balloon` / `balloon_bunch`, `weight_drum`, `ball_crate`, `flag_pole`, `umbrella`, `toy_building`, `mini_tank`,
  `mini_chimney`, `star`, and the motion tags `turn()` / `tether()`.
- `shaders/world/env_turn.gdshader` — **new**, the Y-axis twin of `env_spin` (which only turns about world Z, so it cannot turn a
  carousel): UV = pivot (world x, z), UV2.x = bob phase (0 = rigid, else the horse also rides up and down), speed is a material
  uniform. Everything else uses existing shaders / scripts. `build_world.gd` was not changed.
- `tests/environment/test_rooftop_fair.gd` — the contract checks of the other worlds + no sea / no water metadata, flat roof, the
  stricter play volume, the skyline, and the motion checks. CI finds it by itself.

Content: slate-blue pavers in running bond (`deck_gloss`, a painted cream / orange ring round the table), a rendered parapet with a
teal rail all round. **Left**: a red / white carousel that turns (six horses bob on gold poles, bulbs under the rim). **Right**: a
tin-can game stall with a red / white striped awning, bulbs under the eave, balls and stars hanging; behind it the classic wooden
water tank on legs. Back: stair hut (teal door, striped canopy), brick chimneys with pots, flower planters, two potted trees, a
second (yellow / teal) stall for tablets. Overhead: four strings of warm bulbs fan out from a tall mast behind the table, two lines
of bunting, pennants on the poles. Bunches of balloons on striped drums, the stall and the parapet. Beyond the parapet: three rows
of toy buildings (lit and dark windows, tanks, chimneys, parasol terraces, tile roofs), a hazy ground plane and hills, pink-gold
clouds, a teal Ferris wheel on a far roof. Foreground beside the cannon lane (below y = 1.3): ball crate, striped drums, a flower pot.
No text, numerals, logos or brand shapes (targets are plain rings, tins have a plain band).

### Rooftop Fair motion
| what | how | notes |
|---|---|---|
| carousel (deck, drum, canopy, poles, horses, rim bulbs) | `env_turn`, bucket `turn` | 0.34 rad/s (one turn in ~18 s), horses bob 7 cm |
| 4 strings of bulbs + their glow sprites | `env_swing` (`hang_string`, bulb `INSTANCE_CUSTOM`) | as on the boardwalk |
| 5 balloon bunches | `env_swing` upside down (`tether()`: drop = height above the knot) | lean about 4 deg about the knot |
| 8 loose balloons far away | `env_convey`, bucket `rise`, travel (0, 36, 0) at 0.42 m/s | start below the near roofs (y < -6), wrap at y > 24, z < -22 |
| bunting, pennants, flowers, tree crowns | `env_wind` | |
| Ferris wheel on a far roof (z = -40) | `scripts/world/ferris_wheel.gd` (the one scripted node) | 6 deg/s, gondola MultiMesh |
Nothing animated comes inside |x| < 2.3, z in [-2.5, 5.5] (tested incl. the swing and the carousel's circle). Lite mode never
instantiates the environment, so none of this exists in the solver.

### Rooftop Fair measurements (540x960, Mobile renderer, lavapipe, world scene alone, contract camera)
- **22 draw calls, 22 objects** (`measure.gd`); **126.4 k triangles** (props 45.4 k, far 12.6 k, clouds 10.9 k, wheel 9.1 k,
  foliage 8.6 k, turn 7.3 k, props_ns 6.7 k, swing 4.8 k, deck 2.2 k, rise 1.4 k, bulbs 56 x 174, gondolas 8 x 264). Test: 17
  visible mesh instances, <= 12 materials, no new textures, 1 script.
- Budgets: <= 150 draw calls, <= 200 k triangles.

### Rooftop Fair rules that matter
- Phone strips are ~20 % of the width each side: left = lights, Ferris wheel, carousel, balloons; right = lights, skyline, water
  tank, stall, balloons. The centre (mast, stair hut, chimneys, bunting) shows when the tower is low or narrow.
- The eye is only 2.7 m above the roof, so neighbouring roofs cannot be seen from above: the skyline is kept LOW (row A peeks 0.7-
  2.2 m over the parapet line, row B 2.6-5.4 m, row C 5.5-12 m) so that plenty of sky stays free and it reads as "up on a roof".
- Golden hour is sold by the sky gradient, pink-gold clouds, warm fog, long shadows, lit windows and bulbs; the sun's energy (2.1)
  and the cool-neutral ambient stay close to the other worlds so the products keep their colours. No glow, no purple.
- `env_turn` / `env_swing` / `env_convey` work in world space: their mesh instances must stay at the origin (tested).
- Pitched roofs on the skyline never take the blue / teal roof colours (a big teal gable read as a flat cut-out).

### Rooftop Fair screenshots (`docs/screenshots/environment/`)
- `rooftop_fair_game_01_phone_540x960.png`, `rooftop_fair_game_14_phone_540x960.png` (tall tower), `rooftop_fair_game_01_tall_540x1200.png`
  (9:20), `rooftop_fair_game_01_tablet_768x1024.png` — the real game with an existing level's tower (`game_in_world.gd`).
- `rooftop_fair_motion.png` — 6 in-game frames 1 s apart + crops (carousel, sky band) + difference row.
  `rooftop_fair_motion_compat.png` — Compatibility renderer (opengl3), 4 frames 1.5 s apart: no shader errors, same motion.
```
tools/environment/build.sh rooftop_fair            # AO=0 for quick layout iterations
SS_LEVEL=1 tools/sandbox.sh environment render --fixed-fps 60 --resolution 540x960 -s res://tools/environment/game_in_world.gd -- \
    res://scenes/world/rooftop_fair/RooftopFair.tscn /abs/prefix 40 [count step_frames]
```

### Rooftop Fair known gaps
- Not approved by the owner yet. It reads as golden hour / early evening (rose-gold sky, lit windows), not a deep sunset: kept
  bright on purpose for product readability. Compared with the paintings it is flatter: no painted light, plain skyline facades, matte bulbs.
- The shots use boardwalk towers, the default table skin and the boardwalk camera framing: `WORLD_TWEAKS` (gameplay) has no
  `rooftop_fair` entry, `Platform.set_skin("rooftop_fair")` is the cannon agent's, music `rooftop_fair` the audio lane's
  (see `docs/requests/environment-to-lead.md`). 1080x1920 and the camera envelope were not rendered.
- The carousel's rim bulbs have no glow sprites (the sprites could not turn with it). After an hour `TIME` rolls over and the
  carousel / loose balloons jump once. Carousel horses face along the turn but the legs do not move.
- Products that fly behind the table land on the flat collider and visually pass through the carousel / stall / parapet (no
  colliders, as in alpine and candy works); the collider continues beyond the parapet (invisible roof there).
- GDD "colourful terraces, moving bases": the terraces are scenery on the neighbouring roofs (parasols); moving bases are gameplay.

### Rooftop Fair log (fifth environment agent, 2026-11-29)
1. Thin slice in one go: `env_turn`, props, layout; first build worked without builder changes. `SCREEN=1` pass moved the
   carousel, stall, tank and wheel into the phone strips.
2. First in-game shots: the skyline was a tall orange wall (looked like a town square) -> rows lowered, lighter walls, less and
   paler fog, darker unlit windows, parapet rail, teal Ferris wheel moved further away so it no longer sits on the carousel,
   smaller water tank, calmer chimney brickwork, tile-coloured pitched roofs.
3. Test written (62 checks pass), motion sheet, Compatibility render, draw calls measured, full AO build, CI run.
4. Review pass: the stall's balloon bunch poked through the stall roof -> now tied to a drum beside the stall. Golden-hour pass
   that leaves the tower's light alone: visible sky band gold -> dusty rose (was pale blue), richer clouds, sun 3 deg lower and a
   touch warmer, more and brighter lit windows. Judged on level 14 (blue / orange products still read). All six images re-rendered,
   CI re-run.
