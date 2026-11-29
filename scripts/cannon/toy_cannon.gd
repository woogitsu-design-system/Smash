class_name ToyCannon
extends Node3D
## Articulated toy cannon: Base / Yaw / Pitch / Barrel / Muzzle.
## Instanced at Arena.CANNON_BASE, pointing -Z. Visual only (no colliders, never spawns the projectile).
##
##   aim_at_direction(world_dir, instant)  smooth yaw/pitch toward a world-space direction (clamped to limits)
##   get_muzzle_position() / get_muzzle_forward()  recoil-independent muzzle pose (world space)
##   fire()                                recoil + squash/stretch + muzzle VFX + "cannon_fire" sound, emits `fired`
##   set_skin(id)                          cosmetic skins - materials only

signal fired

const SKINS: PackedStringArray = ["default", "sunset", "mint", "ocean", "festival", "midnight", "harbor", "alpine"]

@export var skin: String = "default"
@export_group("Aim")
@export_range(0.0, 90.0) var yaw_limit_deg: float = 60.0
@export_range(-30.0, 0.0) var pitch_min_deg: float = -6.0
@export_range(10.0, 89.0) var pitch_max_deg: float = 78.0
## Exponential smoothing rate of the aim (1/s). ~63 % of the remaining angle is covered every 1/rate seconds.
@export var aim_rate: float = 16.0
## Idle pose. Level: with the gameplay camera a raised barrel covers the rim of the toy table (the old 12 deg
## did); at 0 deg only the table's pedestal is behind the barrel (see tools/cannon/overlap_sweep.py).
@export var rest_pitch_deg: float = 0.0
## Seconds after fire() until the barrel sinks back to the idle pose, so the table and the falling tower are
## not covered while the shot resolves. Any aim_at_direction() call cancels it. <= 0 keeps the last aim.
@export var return_to_rest_delay: float = 0.75
## Smoothing rate (1/s) of that return - slower than the aim.
@export var rest_return_rate: float = 5.0
@export_group("Recoil")
@export var recoil_distance: float = 0.12
@export var recoil_kick_deg: float = 5.0
## Play a soft ratchet tick every N degrees of barrel travel (0 = off).
@export var aim_tick_deg: float = 6.0

@onready var _base: Node3D = $Base
@onready var _yaw: Node3D = $Base/Yaw
@onready var _pitch: Node3D = $Base/Yaw/Pitch
@onready var _barrel: Node3D = $Base/Yaw/Pitch/Barrel
@onready var _muzzle: Marker3D = $Base/Yaw/Pitch/Barrel/Muzzle

var _yaw_target: float = 0.0
var _pitch_target: float = 0.0
var _yaw_cur: float = 0.0
var _pitch_cur: float = 0.0
var _muzzle_rest: Vector3 = Vector3(0.0, 0.0, -0.62)
var _yaw_rest: Vector3 = Vector3.ZERO
var _pitch_rest: Vector3 = Vector3(0.0, 0.735, 0.0)
var _template: Material
var _emblems: Dictionary = {}
var _tick_accum: float = 0.0
var _tick_cooldown: float = 0.0
# recoil state (driven analytically in _process: no tweens, no allocations)
var _recoil_t: float = -1.0
var _rest_timer: float = -1.0      # > 0: counting down to the automatic return to the idle pose
var _returning: bool = false       # the idle pose is being approached at rest_return_rate
const _RECOIL_TIME := 0.62


func _ready() -> void:
	_muzzle_rest = _muzzle.position
	_yaw_rest = _base.position + _yaw.position
	_pitch_rest = _pitch.position
	_template = ($Base/BaseMesh as MeshInstance3D).get_surface_override_material(0)
	_emblems = {
		"studs": $Base/Yaw/Pitch/Barrel/EmblemStuds,
		"compass": $Base/Yaw/Pitch/Barrel/EmblemCompass,
		"zigzag": $Base/Yaw/Pitch/Barrel/EmblemZigzag,
	}
	_pitch_target = deg_to_rad(rest_pitch_deg)
	_pitch_cur = _pitch_target
	_apply_pose()
	set_skin(skin)


# ------------------------------------------------------------------ aiming

## Smoothly (or instantly) turns the barrel so that the muzzle looks along `world_dir`.
## Angles are clamped to the yaw/pitch limits.
func aim_at_direction(world_dir: Vector3, instant: bool = false) -> void:
	if world_dir.length_squared() < 1e-10:
		return
	_rest_timer = -1.0
	_returning = false
	var local := global_transform.basis.orthonormalized().inverse() * world_dir.normalized()
	var yaw := atan2(-local.x, -local.z)
	var pitch := asin(clampf(local.y, -1.0, 1.0))
	var yl := deg_to_rad(yaw_limit_deg)
	_yaw_target = clampf(yaw, -yl, yl)
	_pitch_target = clampf(pitch, deg_to_rad(pitch_min_deg), deg_to_rad(pitch_max_deg))
	if instant or not is_inside_tree():
		_yaw_cur = _yaw_target
		_pitch_cur = _pitch_target
		_apply_pose()


## Returns to the idle pose (straight ahead, level barrel).
func aim_rest(instant: bool = false) -> void:
	_rest_timer = -1.0
	_returning = false
	_yaw_target = 0.0
	_pitch_target = deg_to_rad(rest_pitch_deg)
	if instant:
		_yaw_cur = _yaw_target
		_pitch_cur = _pitch_target
		_apply_pose()


func get_muzzle_position() -> Vector3:
	return global_transform * (_yaw_rest + _aim_basis_yaw() * (_pitch_rest + Basis(Vector3.RIGHT, _pitch_cur) * _muzzle_rest))


func get_muzzle_forward() -> Vector3:
	return (global_transform.basis.orthonormalized() * (_aim_basis() * Vector3.FORWARD)).normalized()


## Muzzle pose with -Z forward (handy for VFX / spawning). Independent of the recoil animation.
func get_muzzle_transform() -> Transform3D:
	return Transform3D(global_transform.basis.orthonormalized() * _aim_basis(), get_muzzle_position())


func _aim_basis_yaw() -> Basis:
	return Basis(Vector3.UP, _yaw_cur)


func _aim_basis() -> Basis:
	return Basis(Vector3.UP, _yaw_cur) * Basis(Vector3.RIGHT, _pitch_cur)


func get_aim_yaw_deg() -> float:
	return rad_to_deg(_yaw_cur)


func get_aim_pitch_deg() -> float:
	return rad_to_deg(_pitch_cur)


func is_aim_settled(tolerance_deg: float = 0.5) -> bool:
	var tol := deg_to_rad(tolerance_deg)
	return absf(_yaw_cur - _yaw_target) < tol and absf(_pitch_cur - _pitch_target) < tol


# ------------------------------------------------------------------ firing

## Recoil + barrel squash/stretch + muzzle VFX + "cannon_fire" sound. Does NOT spawn the projectile.
func fire() -> void:
	# the shot always leaves along the requested aim
	_yaw_cur = _yaw_target
	_pitch_cur = _pitch_target
	_apply_pose()
	_recoil_t = 0.0
	_returning = false
	_rest_timer = return_to_rest_delay if return_to_rest_delay > 0.0 else -1.0
	set_process(true)
	var pool := get_tree().get_first_node_in_group(&"vfx_pool") if is_inside_tree() else null
	if pool != null and pool.has_method(&"spawn_muzzle"):
		pool.call(&"spawn_muzzle", get_muzzle_transform())
	var audio := get_node_or_null(^"/root/AudioService")
	if audio != null and audio.has_method(&"play_sfx_3d"):
		audio.call(&"play_sfx_3d", "cannon_fire", get_muzzle_position(), 0.0)
	fired.emit()


func is_recoiling() -> bool:
	return _recoil_t >= 0.0


# ------------------------------------------------------------------ skins

func set_skin(id: String) -> void:
	if not ToyPalette.has_skin("cannon", id):
		id = "default"
	skin = id
	if not is_node_ready():
		return
	ToyPalette.apply(self, ToyPalette.get_material("cannon", id, _template))
	var shape: String = ToyPalettes.CANNON[id].get("emblem", "studs")
	for key: String in _emblems:
		(_emblems[key] as Node3D).visible = key == shape


func get_skin() -> String:
	return skin


# ------------------------------------------------------------------ internals

func _process(delta: float) -> void:
	if _rest_timer > 0.0:
		_rest_timer -= delta
		if _rest_timer <= 0.0:
			_rest_timer = -1.0
			_returning = true
			_yaw_target = 0.0
			_pitch_target = deg_to_rad(rest_pitch_deg)
	var k := 1.0 - exp(-(rest_return_rate if _returning else aim_rate) * delta)
	var prev_yaw := _yaw_cur
	var prev_pitch := _pitch_cur
	_yaw_cur = lerp_angle(_yaw_cur, _yaw_target, k)
	_pitch_cur = lerpf(_pitch_cur, _pitch_target, k)
	if absf(_yaw_cur - _yaw_target) < 1e-4:
		_yaw_cur = _yaw_target
	if absf(_pitch_cur - _pitch_target) < 1e-4:
		_pitch_cur = _pitch_target
	_apply_pose()
	if _returning:
		_returning = not is_aim_settled(0.05)      # no ratchet ticks while sinking back
	else:
		_update_tick(absf(_yaw_cur - prev_yaw) + absf(_pitch_cur - prev_pitch), delta)
	if _recoil_t >= 0.0:
		_recoil_t += delta
		_apply_recoil(_recoil_t / _RECOIL_TIME)
		if _recoil_t >= _RECOIL_TIME:
			_recoil_t = -1.0
			_apply_recoil(1.0)


func _apply_pose() -> void:
	if _yaw == null:
		return
	_yaw.rotation.y = _yaw_cur
	_pitch.rotation.x = _pitch_cur


func _update_tick(moved: float, delta: float) -> void:
	_tick_cooldown = maxf(0.0, _tick_cooldown - delta)
	if aim_tick_deg <= 0.0:
		return
	_tick_accum += rad_to_deg(moved)
	if _tick_accum >= aim_tick_deg:
		_tick_accum = fmod(_tick_accum, aim_tick_deg)
		if _tick_cooldown <= 0.0 and _recoil_t < 0.0:
			_tick_cooldown = 0.06
			var audio := get_node_or_null(^"/root/AudioService")
			if audio != null and audio.has_method(&"play_sfx"):
				audio.call(&"play_sfx", "cannon_aim_tick", -8.0, 1.0)


## t in 0..1 over the whole recoil. Fast kick back, springy overshooting return.
func _apply_recoil(t: float) -> void:
	t = clampf(t, 0.0, 1.0)
	var kick: float
	var squash: float
	if t < 0.12:
		var a := t / 0.12
		kick = 1.0 - (1.0 - a) * (1.0 - a)          # ease-out to full recoil
		squash = sin(a * PI) * 1.0                    # muzzle bulge while the ball leaves
	else:
		var b := (t - 0.12) / 0.88
		kick = exp(-5.5 * b) * cos(b * TAU * 1.6)     # damped spring back to rest
		squash = -0.55 * exp(-6.0 * b) * sin(b * TAU * 1.9)
	if t >= 1.0:
		kick = 0.0
		squash = 0.0
	_barrel.position = Vector3(0.0, 0.0, recoil_distance * kick)
	_barrel.rotation.x = deg_to_rad(recoil_kick_deg) * kick
	# squash > 0: short and fat, squash < 0: long and thin (volume roughly preserved)
	var sz := 1.0 - 0.14 * squash
	var sr := 1.0 + 0.09 * squash
	_barrel.scale = Vector3(sr, sr, sz)
	# the carriage rocks back a little on its turntable
	_yaw.position = (_yaw_rest - _base.position) + _yaw.basis.z * (0.018 * kick)
	_yaw.rotation.x = deg_to_rad(-1.2) * kick
