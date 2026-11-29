# environment -> lead / other lanes (2026-11-29, Rooftop Fair)

`scenes/world/rooftop_fair/RooftopFair.tscn` now exists, so levels 81-100 stop borrowing the harbor look. Still missing in other lanes
(checked in code: the game runs without them - `ToyPlatform.set_skin` and `AudioService.play_music` fall back to the boardwalk
skin / track for an unknown id, the camera to the boardwalk framing - so until then levels 81-100 show the BOARDWALK table and music,
no longer harbor's):

- **gameplay** — `scripts/gameplay/camera_rig.gd` `WORLD_TWEAKS` has no `rooftop_fair` (nor `candy_works`) entry; it falls back to
  the boardwalk framing, which looks fine in the test renders. Add one only if the framing should differ.
- **cannon** — `Platform.set_skin("rooftop_fair")`: suggested cream / orange (#FFF1D8 / #F39832) with blue (#28A8DF) accents; the
  floor is slate blue, the fair props are red / white / gold.
- **audio** — music id `rooftop_fair` (worlds.json) does not exist yet.
- **ui** — map backdrop / strings for `WORLD_ROOFTOP_FAIR` if not done.
- The world keeps a large flat collider (no water metadata): products cannot fall off the roof; nothing new for gameplay.
