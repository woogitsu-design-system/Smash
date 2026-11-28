class_name TrajectoryGuide
extends Node3D
## Short dotted preview of the shot + a reticle at the target point.
## Uses exactly the same Ballistics math and launch data as the real shot.

var dot_count: int = 12
var guide_time: float = 0.2
var _mm: MultiMesh
var _mmi: MultiMeshInstance3D
var _reticle: MeshInstance3D
var _reticle_mat: StandardMaterial3D
var _dot_mat: StandardMaterial3D


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_dot_mat = StandardMaterial3D.new()
	_dot_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_dot_mat.albedo_color = Color(1.0, 0.98, 0.92)
	var sphere := SphereMesh.new()
	sphere.radius = 0.035
	sphere.height = 0.07
	sphere.radial_segments = 10
	sphere.rings = 5
	sphere.material = _dot_mat
	_mm = MultiMesh.new()
	_mm.transform_format = MultiMesh.TRANSFORM_3D
	_mm.mesh = sphere
	_mm.instance_count = dot_count
	_mm.visible_instance_count = 0
	_mmi = MultiMeshInstance3D.new()
	_mmi.multimesh = _mm
	_mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mmi.custom_aabb = AABB(Vector3(-6, -2, -6), Vector3(12, 10, 14))
	add_child(_mmi)

	_reticle_mat = StandardMaterial3D.new()
	_reticle_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_reticle_mat.albedo_color = Color(1.0, 0.98, 0.92)
	_reticle_mat.no_depth_test = true
	_reticle_mat.render_priority = 2
	var ring := TorusMesh.new()
	ring.inner_radius = 0.085
	ring.outer_radius = 0.11
	ring.rings = 24
	ring.ring_segments = 6
	ring.material = _reticle_mat
	_reticle = MeshInstance3D.new()
	_reticle.mesh = ring
	_reticle.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_reticle)
	hide_guide()


func show_solution(origin: Vector3, velocity: Vector3, gravity: float, target: Vector3, flight_time: float, camera_pos: Vector3, cancel_armed: bool) -> void:
	visible = true
	var col := Color(1.0, 0.98, 0.92) if not cancel_armed else Color(0.75, 0.78, 0.82)
	_dot_mat.albedo_color = col
	_reticle_mat.albedo_color = col
	var span := minf(guide_time, flight_time * 0.72)
	var n := dot_count
	_mm.visible_instance_count = n
	for i in n:
		var t := span * (float(i) + 1.0) / float(n)
		var p := Ballistics.point_at(origin, velocity, gravity, t)
		var s := lerpf(1.0, 0.55, float(i) / float(maxi(n - 1, 1)))
		_mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(s, s, s)), p))
	_reticle.visible = not cancel_armed
	var to_cam := (camera_pos - target)
	if to_cam.length_squared() > 0.001:
		# torus axis is +Y: point it at the camera so the ring is seen face-on
		var y := to_cam.normalized()
		var x := y.cross(Vector3.UP)
		if x.length_squared() < 0.0001:
			x = Vector3.RIGHT
		x = x.normalized()
		var z := x.cross(y).normalized()
		_reticle.global_transform = Transform3D(Basis(x, y, z), target + y * 0.02)


func hide_guide() -> void:
	visible = false
	if _mm != null:
		_mm.visible_instance_count = 0
