extends Node3D
## Showcase / screenshot stage for the cannon agent's props (not used by the game).
## Env vars (all optional):
##   SHOWCASE_VIEW   game | closeup | table | side | front | ball | skins | platforms | balls | vfx
##   SHOWCASE_SKIN   cannon skin id            SHOWCASE_WORLD  boardwalk|harbor|alpine (platform skin)
##   SHOWCASE_AIM    "yaw,pitch" degrees        SHOWCASE_ENV    1 = use the real world scene if it exists
##   SHOWCASE_FX     impact|break_<material>|muzzle|dust|burst|celebration|all
## SHOT_CALL=shot_fire / shot_fx triggers the action right before the first capture.

const CAM_POS := Vector3(0.0, 2.25, 6.6)
const CAM_TARGET := Vector3(0.0, 1.85, 0.0)
const CANNON_POS := Vector3(0.0, 0.0, 3.6)

var cannon: Node3D
var platform: Node3D
var camera: Camera3D
var pool: Node3D
var view := "game"


func _env(key: String, def: String = "") -> String:
	var v := OS.get_environment(key)
	return v if v != "" else def


func _ready() -> void:
	view = _env("SHOWCASE_VIEW", "game")
	_build_environment()
	camera = Camera3D.new()
	camera.fov = 46.0
	add_child(camera)
	camera.look_at_from_position(CAM_POS, CAM_TARGET)
	camera.current = true
	if ResourceLoader.exists("res://scenes/vfx/VFXPool.tscn"):
		pool = (load("res://scenes/vfx/VFXPool.tscn") as PackedScene).instantiate()
		add_child(pool)
	match view:
		"skins": _build_skin_lineup()
		"platforms": _build_platform_lineup()
		"balls": _build_ball_lineup()
		_: _build_stage()


func _build_environment() -> void:
	var world := _env("SHOWCASE_WORLD", "boardwalk")
	var scene_path := "res://scenes/world/%s/%s.tscn" % [world, world.capitalize()]
	if _env("SHOWCASE_ENV") == "1" and ResourceLoader.exists(scene_path):
		add_child((load(scene_path) as PackedScene).instantiate())
		return
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color("2f86e0")
	sky_mat.sky_horizon_color = Color("a9dcf5")
	sky_mat.ground_bottom_color = Color("6f5136")
	sky_mat.ground_horizon_color = Color("b9d7e6")
	sky_mat.sun_angle_max = 12.0
	var sky := Sky.new()
	sky.sky_material = sky_mat
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 1.6
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48.0, -38.0, 0.0)
	sun.light_energy = 1.35
	sun.light_color = Color("fff1d6")
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 16.0
	sun.shadow_blur = 1.5
	add_child(sun)
	# simple planked deck (showcase only - the real deck belongs to the environment agent)
	var wood_a := StandardMaterial3D.new()
	wood_a.albedo_color = Color("c98a52")
	wood_a.roughness = 0.7
	var wood_b := StandardMaterial3D.new()
	wood_b.albedo_color = Color("b9763f")
	wood_b.roughness = 0.75
	for i in 24:
		var plank := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(14.0, 0.06, 0.585)
		plank.mesh = bm
		plank.material_override = wood_a if i % 2 == 0 else wood_b
		plank.position = Vector3(0.0, -0.03, -7.0 + i * 0.6)
		add_child(plank)


func _add_platform(world: String, pos: Vector3) -> Node3D:
	var p: Node3D = (load("res://scenes/platform/Platform.tscn") as PackedScene).instantiate()
	add_child(p)
	p.position = pos
	if p.has_method("set_skin"):
		p.call("set_skin", world)
	return p


func _add_cannon(skin: String, pos: Vector3) -> Node3D:
	var c: Node3D = (load("res://scenes/cannon/Cannon.tscn") as PackedScene).instantiate()
	add_child(c)
	c.position = pos
	c.call("set_skin", skin)
	return c


func _add_ball(variant: String, pos: Vector3) -> Node3D:
	var b: Node3D = (load("res://scenes/projectile/Ball.tscn") as PackedScene).instantiate()
	add_child(b)
	b.position = pos
	b.call("set_variant", variant)
	return b


func _box(size: Vector3, pos: Vector3, color: Color, rot_y_deg: float = 0.0) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.6
	mi.material_override = m
	mi.position = pos
	mi.rotation_degrees.y = rot_y_deg
	add_child(mi)


func _build_stage() -> void:
	var world := _env("SHOWCASE_WORLD", "boardwalk")
	platform = _add_platform(world, Vector3.ZERO)
	var default_skin := "default" if world == "boardwalk" else world
	cannon = _add_cannon(_env("SHOWCASE_SKIN", default_skin), CANNON_POS)
	var aim := _env("SHOWCASE_AIM", "")
	if aim != "":
		var parts := aim.split(",")
		var yaw := deg_to_rad(float(parts[0]))
		var pitch := deg_to_rad(float(parts[1]))
		var dir := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch) * Vector3.FORWARD
		cannon.call("aim_at_direction", dir, true)
	# a small dummy tower so the composition can be judged
	_box(Vector3(0.6, 0.3, 0.3), Vector3(-0.35, 0.95, 0.0), Color("2f9fe0"))
	_box(Vector3(0.6, 0.3, 0.3), Vector3(0.35, 0.95, 0.0), Color("2f9fe0"))
	_box(Vector3(0.36, 0.5, 0.2), Vector3(0.0, 1.35, 0.0), Color("f4c531"), 12.0)
	_box(Vector3(0.9, 0.22, 0.3), Vector3(0.0, 1.71, 0.0), Color("2f9fe0"))
	_box(Vector3(0.3, 0.55, 0.3), Vector3(-0.25, 2.1, 0.0), Color("f39832"))
	_box(Vector3(0.3, 0.55, 0.3), Vector3(0.25, 2.1, 0.0), Color("e54e42"))
	_add_ball("normal", Vector3(0.75, 0.92, 0.55))
	match view:
		"closeup":
			camera.fov = 40.0
			camera.look_at_from_position(CANNON_POS + Vector3(1.55, 1.75, 1.9), CANNON_POS + Vector3(0.0, 0.72, -0.1))
		"side":
			camera.fov = 40.0
			camera.look_at_from_position(CANNON_POS + Vector3(2.6, 1.0, 0.0), CANNON_POS + Vector3(0.0, 0.7, -0.1))
		"front":
			camera.fov = 40.0
			camera.look_at_from_position(CANNON_POS + Vector3(-1.3, 1.25, -2.3), CANNON_POS + Vector3(0.0, 0.75, 0.0))
		"table":
			camera.fov = 40.0
			camera.look_at_from_position(Vector3(1.9, 1.7, 2.9), Vector3(0.0, 0.62, 0.0))
		"ball":
			camera.fov = 30.0
			camera.look_at_from_position(Vector3(0.75, 1.15, 1.25), Vector3(0.75, 0.92, 0.55))
		"vfx":
			camera.fov = 40.0
			camera.look_at_from_position(Vector3(0.6, 1.9, 4.2), Vector3(0.0, 1.25, 0.6))


func _build_skin_lineup() -> void:
	var ids: PackedStringArray = ["default", "sunset", "mint", "ocean", "festival", "midnight", "harbor", "alpine"]
	for i in ids.size():
		var col := i % 2
		var row := i / 2
		var c := _add_cannon(ids[i], Vector3(-1.0 + col * 2.0, 0.0, -2.4 * row))
		c.rotation_degrees.y = 180.0 + (25.0 if col == 0 else -25.0)
	camera.fov = 44.0
	camera.look_at_from_position(Vector3(0.0, 7.4, 4.6), Vector3(0.0, 0.3, -3.3))


func _build_platform_lineup() -> void:
	var ids: PackedStringArray = ["boardwalk", "harbor", "alpine"]
	for i in ids.size():
		_add_platform(ids[i], Vector3(0.0, 0.0, -2.9 * i))
	camera.fov = 44.0
	camera.look_at_from_position(Vector3(2.4, 4.6, 3.6), Vector3(0.0, 0.2, -2.9))


func _build_ball_lineup() -> void:
	var ids: PackedStringArray = ["normal", "heavy", "burst", "bounce"]
	for i in ids.size():
		_add_ball(ids[i], Vector3(-0.21 + 0.28 * (i % 2), 0.12 + 0.0, -0.3 * (i / 2)))
	camera.fov = 30.0
	camera.look_at_from_position(Vector3(-0.05, 0.95, 1.15), Vector3(-0.07, 0.1, -0.15))


# ---------------------------------------------------------------- SHOT_CALL hooks

func shot_fire() -> void:
	if cannon != null:
		cannon.call("fire")


func shot_fx() -> void:
	if pool == null:
		return
	var fx := _env("SHOWCASE_FX", "all")
	var p := Vector3(0.0, 1.35, 0.35)
	if fx == "impact" or fx == "all":
		pool.call("spawn_impact", p + Vector3(-0.1, 0.1, 0.0), Vector3(0, 0, 1), 1.0)
	if fx.begins_with("break_"):
		pool.call("spawn_break", fx.trim_prefix("break_"), p, Color(_env("SHOWCASE_TINT", "e54e42")))
	if fx == "all":
		pool.call("spawn_break", "glass", p + Vector3(-0.75, 0.3, 0.0), Color("7a2a12"))
		pool.call("spawn_break", "ice", p + Vector3(0.75, 0.3, 0.0), Color("7fd0f5"))
		pool.call("spawn_break", "cardboard", p + Vector3(-0.75, -0.25, 0.3), Color("f4c531"))
		pool.call("spawn_break", "wood", p + Vector3(0.75, -0.25, 0.3), Color("c98a52"))
		pool.call("spawn_break", "plastic", p + Vector3(0.0, 0.75, 0.0), Color("f39832"))
		pool.call("spawn_break", "metal", p + Vector3(0.0, -0.35, 0.45), Color("2f6fe0"))
		pool.call("spawn_dust", Vector3(-1.3, 0.0, 1.6))
	if fx == "muzzle" and cannon != null:
		cannon.call("fire")
	if fx == "dust":
		pool.call("spawn_dust", Vector3(0.0, 0.0, 1.8))
	if fx == "burst":
		pool.call("spawn_burst", p, 0.9)
	if fx == "celebration":
		pool.call("spawn_celebration", Vector3(0.0, 1.6, 0.4))
