class_name Arena
## Shared world-space contract for every scene in the boardwalk arena.
## Units: metres / kilograms. +Y up, camera looks toward -Z.
## Change only by agreement (see CONTRACTS.md).

const DECK_Y := 0.0                      ## top of the wooden boardwalk deck
const PLATFORM_CENTER := Vector3(0.0, 0.0, 0.0)
const PLATFORM_RADIUS := 1.08            ## playable radius of the toy table top
const PLATFORM_TOP_Y := 0.80             ## y of the table top surface (tower stands here)
const CANNON_BASE := Vector3(0.0, 0.0, 3.6)   ## cannon turntable centre on the deck
const CAMERA_POS := Vector3(0.0, 2.25, 6.6)   ## default gameplay camera (gameplay may tune ±0.4)
const CAMERA_TARGET := Vector3(0.0, 1.85, 0.0)
const CAMERA_FOV := 46.0                 ## vertical FOV, degrees (Camera3D.keep_aspect = KEEP_WIDTH is NOT used; keep height)
const KEEP_CLEAR_HALF_WIDTH := 2.3       ## DEPRECATED (v1, too wide: covered the whole visible foreground)
## Play lane v2 — environment keeps these boxes free of props above the deck:
const LANE_TABLE_HALF_WIDTH := 1.6       ## |x| < 1.6 for z in LANE_TABLE_Z (table + where products fall)
const LANE_TABLE_Z := Vector2(-2.2, 2.2)
const LANE_CANNON_HALF_WIDTH := 0.85     ## |x| < 0.85 for z in LANE_CANNON_Z (cannon turntable + shot line)
const LANE_CANNON_Z := Vector2(2.2, 7.5)
const FOREGROUND_PROP_MAX_Y := 1.3       ## props beside the cannon lane (z > 2.2) must stay below this height
const KILL_Y := -3.0                     ## bodies below this are removed
const BALL_RADIUS := 0.12
