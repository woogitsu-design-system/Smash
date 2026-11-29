class_name GameCameraRig
extends Node3D
## Owns the gameplay camera. Fixed "from behind the cannon" framing derived from the
## Arena contract, adapted to the screen aspect (9:16, tall phones, tablets) and to the
## height of the current tower so the whole tower + table are visible and the cannon
## sits at the bottom. Adds small, decaying juice offsets (recoil, impact shake,
## final-hit nudge) — never a loss of control.

const REF_ASPECT := 9.0 / 16.0
const WORLD_TWEAKS := {
	"boardwalk": {"height": 0.0, "fov": 0.0},
	"harbor": {"height": 0.03, "fov": 0.0},
	"alpine": {"height": 0.05, "fov": 0.0},
}

var camera: Camera3D
var tower_top_y: float = 3.2
var world_id: String = "boardwalk"
var effects_enabled: bool = true

var base_position: Vector3 = Arena.CAMERA_POS
var base_target: Vector3 = Arena.CAMERA_TARGET
var base_fov: float = Arena.CAMERA_FOV

var _recoil: float = 0.0
var _trauma: float = 0.0
var _nudge: float = 0.0
var _nudge_target: float = 0.0
var _nudge_hold: float = 0.0
var _last_usec: int = 0
var _noise_t: float = 0.0
var _last_size: Vector2 = Vector2.ZERO


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	camera = Camera3D.new()
	camera.name = "Camera"
	camera.keep_aspect = Camera3D.KEEP_HEIGHT
	camera.near = 0.1
	camera.far = 400.0
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(camera)
	camera.current = true
	_last_usec = Time.get_ticks_usec()
	refit()


func configure(p_world: String, p_tower_top_y: float) -> void:
	world_id = p_world
	tower_top_y = p_tower_top_y
	refit()


## Concept framing ("from behind and above the toy cannon"): the camera sits a little higher and
## further back than the Arena default (still inside its +-0.5 m envelope) and looks down ~9 deg, so
## that on 9:16 the table is ~60 % of the screen width, the cannon carriage ~42 % (clear of the
## ammo pill) with its top at ~3/4 of the screen height, and the tallest allowed tower ends just
## below the HUD pills.
const CAMERA_OFFSET := Vector3(0.0, 0.45, 0.5)
const TAN_HALF_FOV_REF := 0.45          ## 48.5 deg vertical on 9:16
const FRAME_TOP_Y := 4.10               ## tallest tower the layout tool allows
const TOP_FRACTION := 0.11              ## screen fraction (from the top) where FRAME_TOP_Y lands
const TOP_FRACTION_TALL := 0.15         ## tall phones: notch / status bar + HUD sit lower


## Framing for a given aspect (width / height) and tower top. Pure function (tests use it).
static func compute_framing(aspect: float, top_y: float, world: String = "boardwalk") -> Dictionary:
	var pos := Arena.CAMERA_POS + CAMERA_OFFSET
	var tw: Dictionary = WORLD_TWEAKS.get(world, WORLD_TWEAKS["boardwalk"])
	pos.y += float(tw["height"])
	var t := TAN_HALF_FOV_REF
	var top_fraction := TOP_FRACTION
	if aspect < REF_ASPECT:
		# tall phones: widen the lens so the table keeps (almost) its share of the width; the
		# extra height shows more sky above and more of the cannon below.
		var k := REF_ASPECT / maxf(aspect, 0.3)
		t *= pow(k, 0.7)
		top_fraction = lerpf(TOP_FRACTION, TOP_FRACTION_TALL, clampf((k - 1.0) / 0.22, 0.0, 1.0))
	elif aspect > REF_ASPECT:
		# tablets: plenty of width, come in a touch
		t *= 1.0 - 0.04 * clampf((aspect - REF_ASPECT) / 0.19, 0.0, 1.0)
	# short towers: a slightly tighter lens and a lower frame top, so they do not look lost
	var s := clampf((4.0 - top_y) / 1.5, 0.0, 1.0)
	t *= 1.0 - 0.05 * s
	var frame_top := FRAME_TOP_Y - 0.2 * s
	# pitch (down positive) that puts `frame_top` (at the tower plane z = 0) on `top_fraction`
	var a_top := atan2(pos.y - frame_top, pos.z - Arena.PLATFORM_CENTER.z)
	var pitch := a_top + atan((1.0 - 2.0 * top_fraction) * t)
	var target := Vector3(0.0, pos.y - (pos.z - Arena.PLATFORM_CENTER.z) * tan(pitch), Arena.PLATFORM_CENTER.z)
	var fov := rad_to_deg(2.0 * atan(t)) + float(tw["fov"])
	return {"position": pos, "target": target, "fov": clampf(fov, 36.0, 62.0)}


## Normalised screen position (0..1, origin top-left) of a world point for a framing.
static func project_point(framing: Dictionary, aspect: float, world_point: Vector3) -> Vector2:
	var pos: Vector3 = framing["position"]
	var target: Vector3 = framing["target"]
	var xf := Transform3D(Basis.IDENTITY, pos).looking_at(target, Vector3.UP)
	var local := xf.affine_inverse() * world_point
	if local.z >= -0.001:
		return Vector2(-10.0, -10.0)
	var tan_half := tan(deg_to_rad(float(framing["fov"]) * 0.5))
	var ndc_y := (local.y / -local.z) / tan_half
	var ndc_x := (local.x / -local.z) / (tan_half * aspect)
	return Vector2(ndc_x * 0.5 + 0.5, 0.5 - ndc_y * 0.5)


func refit() -> void:
	if camera == null:
		return
	var size := Vector2(540, 960)
	var vp := get_viewport()
	if vp != null:
		size = vp.get_visible_rect().size
	if size.x < 1.0 or size.y < 1.0:
		size = Vector2(540, 960)
	_last_size = size
	var f := compute_framing(size.x / size.y, tower_top_y, world_id)
	base_position = f["position"]
	base_target = f["target"]
	base_fov = f["fov"]
	_apply(0.0)


func kick_recoil(strength: float = 1.0) -> void:
	if effects_enabled:
		_recoil = minf(_recoil + strength, 1.5)


func add_trauma(amount: float) -> void:
	if effects_enabled:
		_trauma = minf(_trauma + amount, 1.0)


## Gentle push-in used with the slow-motion on the winning hit.
func nudge(hold_seconds: float = 0.9) -> void:
	if effects_enabled:
		_nudge_target = 1.0
		_nudge_hold = hold_seconds


func _process(_delta: float) -> void:
	# real time: the camera must stay smooth during slow motion
	var now := Time.get_ticks_usec()
	var dt := clampf(float(now - _last_usec) / 1000000.0, 0.0, 0.1)
	_last_usec = now
	var vp := get_viewport()
	if vp != null and vp.get_visible_rect().size != _last_size:
		refit()
	_recoil = move_toward(_recoil, 0.0, dt * 4.5)
	_trauma = move_toward(_trauma, 0.0, dt * 2.2)
	if _nudge_hold > 0.0:
		_nudge_hold -= dt
		if _nudge_hold <= 0.0:
			_nudge_target = 0.0
	_nudge = lerpf(_nudge, _nudge_target, 1.0 - exp(-dt * (5.0 if _nudge_target > 0.5 else 2.5)))
	_noise_t += dt
	_apply(dt)


func _apply(_dt: float) -> void:
	var pos := base_position
	var target := base_target
	var fov := base_fov
	if effects_enabled:
		var r := _recoil * _recoil
		pos += Vector3(0.0, 0.012, 0.05) * r
		var shake := _trauma * _trauma
		if shake > 0.0001:
			pos.x += sin(_noise_t * 61.0) * 0.018 * shake
			pos.y += sin(_noise_t * 47.0 + 1.3) * 0.014 * shake
		if _nudge > 0.001:
			pos = pos.lerp(pos + (target - pos).normalized() * 0.35, _nudge)
			fov -= 1.2 * _nudge
	global_position = Vector3.ZERO
	camera.global_position = pos
	camera.look_at(target, Vector3.UP)
	camera.fov = fov
