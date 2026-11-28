class_name FallbackCannon
extends Node3D
## Primitive stand-in for `scenes/cannon/Cannon.tscn` with the same public API.
## Used only when the real cannon scene is missing.

signal fired

var _yaw: Node3D
var _pitch: Node3D
var _muzzle: Marker3D
var _target_dir: Vector3 = Vector3.FORWARD
var _recoil: float = 0.0
var _barrel: Node3D
var visuals: bool = true


func _ready() -> void:
	var base := Node3D.new()
	base.name = "Base"
	add_child(base)
	_yaw = Node3D.new()
	_yaw.name = "Yaw"
	base.add_child(_yaw)
	_pitch = Node3D.new()
	_pitch.name = "Pitch"
	_pitch.position = Vector3(0.0, 1.05, 0.0)
	_yaw.add_child(_pitch)
	_barrel = Node3D.new()
	_barrel.name = "Barrel"
	_pitch.add_child(_barrel)
	_muzzle = Marker3D.new()
	_muzzle.name = "Muzzle"
	_muzzle.position = Vector3(0.0, 0.0, -0.8)
	_barrel.add_child(_muzzle)
	if visuals:
		_add_cyl(base, 0.62, 0.14, Vector3(0.0, 0.07, 0.0), Vector3.ZERO, Color("#e76a51"))
		_add_cyl(_yaw, 0.46, 0.5, Vector3(0.0, 0.4, 0.0), Vector3.ZERO, Color("#f3d5a1"))
		_add_cyl(_yaw, 0.22, 0.9, Vector3(0.0, 1.05, 0.0), Vector3(0.0, 0.0, 90.0), Color("#e76a51"))
		_add_cyl(_barrel, 0.27, 1.15, Vector3(0.0, 0.0, -0.2), Vector3(90.0, 0.0, 0.0), Color("#14a4af"))
		_add_cyl(_barrel, 0.31, 0.16, Vector3(0.0, 0.0, -0.72), Vector3(90.0, 0.0, 0.0), Color("#f3d5a1"))


func _add_cyl(parent: Node3D, radius: float, height: float, pos: Vector3, rot: Vector3, color: Color) -> void:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = radius
	cm.bottom_radius = radius
	cm.height = height
	cm.radial_segments = 28
	mi.mesh = cm
	mi.position = pos
	mi.rotation_degrees = rot
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.4
	mi.material_override = mat
	parent.add_child(mi)


func aim_at_direction(world_dir: Vector3, instant: bool = false) -> void:
	if world_dir.length_squared() < 0.0001:
		return
	_target_dir = world_dir.normalized()
	if instant:
		_apply_dir(_target_dir)


func _apply_dir(dir: Vector3) -> void:
	if _yaw == null:
		return
	_yaw.rotation.y = atan2(-dir.x, -dir.z)
	_pitch.rotation.x = asin(clampf(dir.y, -1.0, 1.0))


func _process(delta: float) -> void:
	if _yaw == null:
		return
	var cur := get_muzzle_forward()
	var next := cur.slerp(_target_dir, clampf(delta * 14.0, 0.0, 1.0)) if cur.dot(_target_dir) < 0.99999 else _target_dir
	_apply_dir(next)
	_recoil = move_toward(_recoil, 0.0, delta * 5.0)
	_barrel.position.z = 0.12 * _recoil


func get_muzzle_position() -> Vector3:
	return _muzzle.global_position if _muzzle != null else global_position + Vector3(0.0, 1.05, -0.8)


func get_muzzle_forward() -> Vector3:
	return -_muzzle.global_transform.basis.z if _muzzle != null else Vector3.FORWARD


func fire() -> void:
	_recoil = 1.0
	fired.emit()


func set_skin(_id: String) -> void:
	pass
