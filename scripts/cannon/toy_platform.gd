class_name ToyPlatform
extends StaticBody3D
## The round toy table the tower stands on. Top surface y = 0.80, playable radius 1.08 (see Arena).
## set_skin(world_id) recolours it per world: "boardwalk" (cream/coral), "harbor" (red/gold/navy),
## "alpine" (yellow/red/blue), "candy_works" (cream/pink candy-stripe/mint), "rooftop_fair"
## (cream/orange/sky blue). Any other id falls back to "boardwalk". Geometry and colliders never change.

const SKINS: PackedStringArray = ["boardwalk", "harbor", "alpine", "candy_works", "rooftop_fair"]

@export var skin: String = "boardwalk"

var _template: Material
var _turntable: MeshInstance3D
var _turntable_direction := 1.0


func _ready() -> void:
	_template = ($Mesh as MeshInstance3D).get_surface_override_material(0)
	if skin != "boardwalk":
		set_skin(skin)


func set_skin(world_id: String) -> void:
	if not ToyPalette.has_skin("platform", world_id):
		world_id = "boardwalk"
	skin = world_id
	if not is_node_ready():
		return
	ToyPalette.apply($Mesh, ToyPalette.get_material("platform", world_id, _template))


func get_skin() -> String:
	return skin


## Lab-only visual. The flow supplies the same absolute yaw as the carried products.
func set_turntable(enabled: bool, step_degrees: float) -> void:
	if not enabled:
		if _turntable:
			_turntable.hide()
		return
	if not _turntable:
		_turntable = MeshInstance3D.new()
		_turntable.name = "TurntableRing"
		_turntable.mesh = _make_turntable_mesh()
		_turntable.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_turntable)
	_turntable.visible = true
	_turntable_direction = signf(step_degrees) if step_degrees != 0.0 else 1.0
	set_turntable_angle(0.0)


func set_turntable_angle(angle_degrees: float) -> void:
	if _turntable:
		_turntable.basis = Basis(Vector3.UP, deg_to_rad(angle_degrees)).scaled_local(
				Vector3(_turntable_direction, 1.0, 1.0))


## A slip-on enamel band around the vertical rim. The edge bevels and direction
## arrows share a single vertex-coloured surface, including the amber home mark.
func _make_turntable_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.38
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	st.set_material(mat)
	const EDGE := Color("#51b6ba")
	const BAND := Color("#225563")
	const IVORY := Color("#fff2cb")
	const GOLD := Color("#ffc142")
	const SEGS := 64
	var profile := [Vector2(1.125, 0.643), Vector2(1.151, 0.655),
			Vector2(1.151, 0.75), Vector2(1.126, 0.759)]
	for i in SEGS:
		var a := TAU * i / SEGS
		var b := TAU * (i + 1) / SEGS
		for j in 3:
			var low: Vector2 = profile[j]
			var high: Vector2 = profile[j + 1]
			st.set_color(BAND if j == 1 else EDGE)
			for corner: Vector3 in [_ring_point(a, low), _ring_point(a, high), _ring_point(b, high),
					_ring_point(a, low), _ring_point(b, high), _ring_point(b, low)]:
				st.add_vertex(corner)
	# Paired ivory chevrons and an amber home mark give visible travel
	# even for a quarter turn. Markings face the player across the front arc.
	for i in 8:
		var centre := TAU * i / 8.0
		st.set_color(GOLD if i == 0 else IVORY)
		for offset: float in [-0.065, 0.045]:
			var points := [Vector2(-0.055, .739), Vector2(.005, .739), Vector2(.058, .703),
					Vector2(.005, .667), Vector2(-.055, .667), Vector2(-.003, .703)]
			for index: int in [0, 1, 2, 0, 2, 5, 5, 2, 3, 5, 3, 4]:
				var p: Vector2 = points[index]
				st.add_vertex(_ring_point(centre + offset + p.x, Vector2(1.157, p.y)))
	st.generate_normals()
	st.index()
	return st.commit()


func _ring_point(angle: float, profile: Vector2) -> Vector3:
	return Vector3(sin(angle) * profile.x, profile.y, cos(angle) * profile.x)
