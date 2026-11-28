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


## Framing for a given aspect (width / height) and tower top. Pure function (tests use it).
static func compute_framing(aspect: float, top_y: float, world: String = "boardwalk") -> Dictionary:
	var pos := Arena.CAMERA_POS
	var target := Arena.CAMERA_TARGET
	var fov := Arena.CAMERA_FOV
	# Shorter towers: come a little closer and look a little lower so the tower still
	# fills the play area (stays inside the ±0.5 m / ±3° envelope of the contract).
	var s := clampf((4.0 - top_y) / 1.5, 0.0, 1.0)
	pos.z -= 0.5 * s
	pos.y -= 0.06 * s      # stay high: looking down a little keeps the cannon below the table rim
	target.y -= 0.42 * s
	fov -= 3.0 * s
	# Tall phones: keep the table inside the frame horizontally by widening the lens
	# (and stepping back a touch); tablets get a slightly tighter lens.
	if aspect < REF_ASPECT:
		var k := REF_ASPECT / maxf(aspect, 0.3)
		var half := deg_to_rad(fov * 0.5)
		fov = rad_to_deg(2.0 * atan(tan(half) * pow(k, 0.8)))
		pos.z += 0.25 * clampf((k - 1.0) / 0.25, 0.0, 1.0)
	elif aspect > 0.7:
		fov -= 1.0
	var tw: Dictionary = WORLD_TWEAKS.get(world, WORLD_TWEAKS["boardwalk"])
	pos.y += float(tw["height"])
	fov += float(tw["fov"])
	return {"position": pos, "target": target, "fov": clampf(fov, 36.0, 58.0)}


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
