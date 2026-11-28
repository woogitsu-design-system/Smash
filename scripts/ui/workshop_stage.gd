class_name WorkshopStage
extends Node3D
## The 3D half of the workshop: the real `Cannon.tscn` on a turntable on a wooden workbench, in
## front of a pegboard wall with a shelf of paint cans, lit by one warm shadow-casting light.
## Orbit: horizontal drag spins the turntable (free), vertical drag tilts the camera between
## PITCH_MIN and PITCH_MAX. After a moment without input the turntable drifts on its own.
## Everything is real geometry (primitive meshes + two tiny procedural shaders), no images.

const CANNON_SCENE := "res://scenes/cannon/Cannon.tscn"
const BALL_SCENE := "res://scenes/projectile/Ball.tscn"
const PITCH_MIN := 4.0
const PITCH_MAX := 46.0
const IDLE_DELAY := 2.5
const TARGET := Vector3(0.0, 0.8, 0.0)

const WALL_SHADER := "
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform vec3 top_color : source_color = vec3(0.05, 0.60, 0.80);
uniform vec3 bottom_color : source_color = vec3(0.04, 0.36, 0.62);
void fragment() {
	vec2 uv = UV;
	vec3 col = mix(top_color, bottom_color, smoothstep(0.1, 0.95, uv.y));
	// pegboard holes
	vec2 g = fract(uv * vec2(34.0, 20.0)) - 0.5;
	float hole = 1.0 - smoothstep(0.10, 0.16, length(g));
	col = mix(col, col * 0.72, hole);
	// warm pool of light behind the cannon + soft vignette
	float d = distance(uv, vec2(0.5, 0.66));
	col += vec3(0.10, 0.12, 0.07) * (1.0 - smoothstep(0.0, 0.3, d));
	col *= mix(1.0, 0.7, smoothstep(0.25, 0.7, d));
	ALBEDO = col;
}
"

const BENCH_SHADER := "
shader_type spatial;
uniform vec3 wood : source_color = vec3(0.80, 0.50, 0.26);
uniform vec3 seam : source_color = vec3(0.45, 0.25, 0.10);
float hash(float n) { return fract(sin(n * 91.345) * 47453.5453); }
void fragment() {
	float planks = UV.y * 17.0;
	float id = floor(planks);
	float f = fract(planks);
	vec3 col = wood * mix(0.88, 1.08, hash(id));
	float along = UV.x * 3.5 + hash(id + 7.0);
	col *= mix(0.96, 1.03, hash(floor(along * 40.0) + id * 13.0));          // streaks
	float butt = 1.0 - smoothstep(0.0, 0.012, abs(fract(along) - 0.5));
	float groove = max(1.0 - smoothstep(0.0, 0.05, min(f, 1.0 - f)), butt);
	col = mix(col, seam, groove * 0.75);
	ALBEDO = col;
	ROUGHNESS = 0.58;
	SPECULAR = 0.35;
}
"

var cannon: Node3D
var camera: Camera3D
var turntable: Node3D
## Vertical position (0 = top, 1 = bottom of the screen) where the cannon should appear.
var focus_screen_y: float = 0.28
var distance: float = 6.9

var _yaw: float = deg_to_rad(148.0)
var _pitch: float = 16.0
var _yaw_velocity: float = 0.0
var _idle: float = IDLE_DELAY
var _dragging: bool = false
var _bounce: float = 0.0

func _ready() -> void:
	_build_environment()
	_build_room()
	_build_turntable()
	_build_props()
	camera = Camera3D.new()
	camera.name = "Camera"
	camera.fov = 33.0
	camera.near = 0.3
	camera.far = 60.0
	add_child(camera)
	camera.current = true
	_apply_camera()

func _build_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("0E5F80")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("DDEBFF")
	env.ambient_light_energy = 0.5
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.18
	env.adjustment_contrast = 1.05
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 1.25
	var we := WorldEnvironment.new()
	we.name = "Environment"
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.name = "KeyLight"
	sun.rotation_degrees = Vector3(-52.0, 32.0, 0.0)
	sun.light_color = Color("FFF0D2")
	sun.light_energy = 1.15
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 14.0
	sun.shadow_blur = 1.6
	add_child(sun)

static func _mat(color: Color, roughness: float = 0.4, metallic: float = 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = roughness
	m.metallic = metallic
	return m

func _mesh(mesh: Mesh, material: Material, pos: Vector3, parent: Node3D = null, rot_deg: Vector3 = Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = material
	mi.position = pos
	mi.rotation_degrees = rot_deg
	(parent if parent != null else self).add_child(mi)
	return mi

static func _box(size: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = size
	return b

static func _cyl(radius: float, height: float, segments: int = 32, top_radius: float = -1.0) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.bottom_radius = radius
	c.top_radius = radius if top_radius < 0.0 else top_radius
	c.height = height
	c.radial_segments = segments
	c.rings = 1
	return c

func _build_room() -> void:
	var wall_shader := Shader.new()
	wall_shader.code = WALL_SHADER
	var wall_mat := ShaderMaterial.new()
	wall_mat.shader = wall_shader
	var wall := QuadMesh.new()
	wall.size = Vector2(17.0, 10.0)
	var w := _mesh(wall, wall_mat, Vector3(0.0, 2.6, -2.7))
	w.name = "Wall"
	w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var bench_shader := Shader.new()
	bench_shader.code = BENCH_SHADER
	var bench_mat := ShaderMaterial.new()
	bench_mat.shader = bench_shader
	var top := PlaneMesh.new()
	top.size = Vector2(14.0, 16.0)
	var t := _mesh(top, bench_mat, Vector3(0.0, 0.0, 5.2))
	t.name = "BenchTop"
	# shelf with paint cans on the wall
	var shelf := Node3D.new()
	shelf.name = "Shelf"
	shelf.position = Vector3(0.0, 1.5, -2.45)
	add_child(shelf)
	_mesh(_box(Vector3(3.5, 0.09, 0.42)), _mat(Color("E9C48C"), 0.55), Vector3.ZERO, shelf)
	_mesh(_box(Vector3(0.09, 0.3, 0.36)), _mat(Color("C9965C"), 0.55), Vector3(-1.5, -0.18, 0.0), shelf)
	_mesh(_box(Vector3(0.09, 0.3, 0.36)), _mat(Color("C9965C"), 0.55), Vector3(1.5, -0.18, 0.0), shelf)
	var can_colors: Array[Color] = [Color("E76A51"), Color("F7C34F"), Color("14A4AF"), Color("7A5BD0"), Color("5DB843"), Color("F58A1F")]
	for i in can_colors.size():
		var x := -1.4 + i * 0.56
		var h := 0.36 + 0.07 * float(i % 3)
		_mesh(_cyl(0.19, h, 20), _mat(can_colors[i], 0.3), Vector3(x, 0.045 + h * 0.5, 0.0), shelf)
		_mesh(_cyl(0.2, 0.04, 20), _mat(Color("DDE5EC"), 0.25, 0.8), Vector3(x, 0.045 + h + 0.02, 0.0), shelf)

func _build_turntable() -> void:
	turntable = Node3D.new()
	turntable.name = "Turntable"
	add_child(turntable)
	_mesh(_cyl(1.0, 0.07, 48), _mat(UIKit.NAVY, 0.35), Vector3(0, 0.035, 0), turntable)
	_mesh(_cyl(0.93, 0.06, 48, 0.9), _mat(Color("F8E7C4"), 0.42), Vector3(0, 0.1, 0), turntable)
	# checker pegs around the rim so the spin is readable
	for i in 12:
		var a := TAU * i / 12.0
		_mesh(_cyl(0.04, 0.03, 12), _mat(UIKit.CORAL if i % 2 == 0 else UIKit.YELLOW, 0.3),
			Vector3(cos(a) * 0.955, 0.08, sin(a) * 0.955), turntable)
	if ResourceLoader.exists(CANNON_SCENE):
		var packed := load(CANNON_SCENE) as PackedScene
		if packed != null:
			cannon = packed.instantiate() as Node3D
	if cannon == null:
		cannon = _fallback_cannon()
	cannon.name = "Cannon"
	cannon.position = Vector3(0, 0.13, 0)
	if "aim_tick_deg" in cannon:
		cannon.set("aim_tick_deg", 0.0)          # no ratchet ticks on the show stand
	turntable.add_child(cannon)
	turntable.rotation.y = _yaw

func _fallback_cannon() -> Node3D:
	var root := Node3D.new()
	_mesh(_cyl(0.5, 0.5, 24), _mat(UIKit.CREAM, 0.4), Vector3(0, 0.25, 0), root)
	var barrel := _mesh(_cyl(0.3, 1.2, 24, 0.36), _mat(UIKit.TEAL, 0.3), Vector3(0, 0.95, -0.2), root, Vector3(-78, 0, 0))
	barrel.name = "Barrel"
	for sx: float in [-1.0, 1.0]:
		_mesh(_cyl(0.42, 0.16, 24), _mat(UIKit.CORAL, 0.35), Vector3(0.5 * sx, 0.5, 0.1), root, Vector3(0, 0, 90))
	return root

func _build_props() -> void:
	var props := Node3D.new()
	props.name = "Props"
	add_child(props)
	# toolbox + crate on the left
	_mesh(_box(Vector3(0.72, 0.36, 0.42)), _mat(UIKit.CORAL, 0.35), Vector3(-1.3, 0.18, -1.9), props, Vector3(0, 18, 0))
	_mesh(_box(Vector3(0.76, 0.07, 0.46)), _mat(UIKit.CORAL_DARK, 0.35), Vector3(-1.3, 0.39, -1.9), props, Vector3(0, 18, 0))
	_mesh(_cyl(0.035, 0.42, 10), _mat(Color("DDE5EC"), 0.25, 0.8), Vector3(-1.3, 0.48, -1.9), props, Vector3(0, 18, 90))
	# paint cans on the right
	_mesh(_cyl(0.24, 0.42, 24), _mat(UIKit.GREEN, 0.3), Vector3(1.2, 0.21, -1.95), props)
	_mesh(_cyl(0.25, 0.04, 24), _mat(Color("DDE5EC"), 0.25, 0.8), Vector3(1.2, 0.44, -1.95), props)
	_mesh(_cyl(0.2, 0.32, 24), _mat(UIKit.YELLOW, 0.3), Vector3(1.55, 0.16, -1.5), props)
	_mesh(_cyl(0.21, 0.04, 24), _mat(Color("DDE5EC"), 0.25, 0.8), Vector3(1.55, 0.34, -1.5), props)
	# a few real toy balls (the same ones the cannon shoots)
	if ResourceLoader.exists(BALL_SCENE):
		var packed := load(BALL_SCENE) as PackedScene
		var spots: Array = [[Vector3(-1.2, 0.12, 0.75), "normal"], [Vector3(-1.45, 0.12, 0.95), "bounce"],
			[Vector3(1.3, 0.12, 0.85), "heavy"], [Vector3(1.15, 0.12, -0.9), "burst"]]
		for s: Array in spots:
			var b := packed.instantiate() as Node3D
			if b == null:
				continue
			b.position = s[0]
			b.rotation = Vector3(0.4, randf() * TAU, 0.3)
			props.add_child(b)
			if b.has_method("set_variant"):
				b.call("set_variant", s[1])

# ---- interaction -------------------------------------------------------------------------------
func begin_drag() -> void:
	_dragging = true
	_yaw_velocity = 0.0
	_idle = 0.0

## `relative` in canvas pixels (1080-wide reference).
func drag(relative: Vector2) -> void:
	_yaw += relative.x * 0.0075
	_yaw_velocity = relative.x * 0.0075 * 60.0
	_pitch = clampf(_pitch + relative.y * 0.09, PITCH_MIN, PITCH_MAX)
	_idle = 0.0

func end_drag() -> void:
	_dragging = false
	_idle = 0.0

func get_pitch_deg() -> float:
	return _pitch

func get_yaw() -> float:
	return _yaw

func set_skin(id: String) -> void:
	if cannon != null and cannon.has_method("set_skin"):
		cannon.call("set_skin", id)

func get_skin() -> String:
	if cannon != null and cannon.has_method("get_skin"):
		return str(cannon.call("get_skin"))
	return ""

## Little hop of the cannon (purchase / equip feedback).
func celebrate(with_recoil: bool = false) -> void:
	_bounce = 1.0
	_yaw_velocity = 5.0
	_idle = 0.0
	if with_recoil and cannon != null and cannon.has_method("fire"):
		cannon.call("fire")

func _process(delta: float) -> void:
	if not _dragging:
		_idle += delta
		_yaw += _yaw_velocity * delta
		_yaw_velocity = lerpf(_yaw_velocity, 0.0, 1.0 - exp(-3.0 * delta))
		if _idle > IDLE_DELAY:
			_yaw += 0.22 * delta * smoothstep(IDLE_DELAY, IDLE_DELAY + 1.5, _idle)
	turntable.rotation.y = _yaw
	if _bounce > 0.0:
		_bounce = maxf(0.0, _bounce - delta * 1.8)
		var k := sin((1.0 - _bounce) * PI * 3.0) * _bounce
		turntable.position.y = absf(k) * 0.16
		turntable.scale = Vector3.ONE * (1.0 + k * 0.05)
	_apply_camera()

func _apply_camera() -> void:
	if camera == null:
		return
	var pitch := deg_to_rad(_pitch)
	var dir := Vector3(0.0, sin(pitch), cos(pitch))
	camera.position = TARGET + dir * distance
	camera.look_at(TARGET, Vector3.UP)
	# Shift the look direction so the target sits at focus_screen_y instead of the screen centre.
	var half := deg_to_rad(camera.fov * 0.5)
	var offset := atan(tan(half) * (1.0 - 2.0 * focus_screen_y))
	camera.rotate_object_local(Vector3.RIGHT, -offset)
