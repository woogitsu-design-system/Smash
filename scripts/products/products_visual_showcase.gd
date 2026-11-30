extends Node3D
## Close-up product review scene (art iteration only, not shipped gameplay).
## Env: SHOWCASE_IDS=id,id,... (default: the 9 hero products; "all" = whole catalogue)
##      SHOWCASE_MODE=intact|damaged|debris|tower (tower = concept-like stack seen by the gameplay camera)   SHOWCASE_YAW=<deg>   SHOWCASE_ROW=<max row width m>   SHOWCASE_WORLD=<world scene, default Boardwalk>
##      SHOWCASE_TOWER=fair (tower mode: the Rooftop Fair products instead of the boardwalk stack)   SHOWCASE_SKIN=<platform skin / world id>

const HERO: PackedStringArray = ["cola_glass", "soda_blue", "chips_tube", "cookie_pack", "jam_red", "jam_blue",
		"cereal_box", "milk_carton", "ice_beam"]
const BOARDWALK := "res://scenes/world/boardwalk/Boardwalk.tscn"


func _ready() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/products.json"))
	var by_id := {}
	var all_ids := PackedStringArray()
	for p: Dictionary in data["products"]:
		by_id[p["id"]] = p
		all_ids.append(p["id"])
	var ids := HERO
	var env_ids := OS.get_environment("SHOWCASE_IDS")
	if env_ids == "all":
		ids = all_ids
	elif env_ids != "":
		ids = env_ids.split(",")
	var mode := OS.get_environment("SHOWCASE_MODE")
	var yaw := float(OS.get_environment("SHOWCASE_YAW")) if OS.get_environment("SHOWCASE_YAW") != "" else 24.0
	var row_w := float(OS.get_environment("SHOWCASE_ROW")) if OS.get_environment("SHOWCASE_ROW") != "" else 1.5

	var world := OS.get_environment("SHOWCASE_WORLD")   # e.g. res://scenes/world/candy_works/CandyWorks.tscn
	if world == "" or not ResourceLoader.exists(world):
		world = BOARDWALK
	if OS.get_environment("SHOWCASE_PLAIN") == "" and ResourceLoader.exists(world):
		add_child((load(world) as PackedScene).instantiate())
	else:
		_plain_light()

	if mode == "tower":
		_tower(by_id)
		return
	var base_y := 0.8
	var x := 0.0
	var row := 0
	var row_nodes: Array[Node3D] = []
	var lo := Vector3(INF, INF, INF)
	var hi := -lo
	var rows: Array = []
	for id in ids:
		if not by_id.has(id):
			continue
		var p: Dictionary = by_id[id]
		var d := Vector3(p["dimensions"][0], p["dimensions"][1], p["dimensions"][2])
		var path := str(p["visual_scene"])
		if mode == "debris":
			path = str(p.get("debris_scene", ""))
		if path == "" or path == "<null>" or not ResourceLoader.exists(path):
			continue
		var n := (load(path) as PackedScene).instantiate() as Node3D
		if mode == "damaged" and n.has_node("Damaged"):
			(n.get_node("Intact") as Node3D).visible = false
			(n.get_node("Damaged") as Node3D).visible = true
		var w := maxf(d.x, d.z) * 1.12 + 0.05
		if x + w > row_w and not row_nodes.is_empty():
			rows.append([row_nodes, x])
			row_nodes = []
			x = 0.0
			row += 1
		n.position = Vector3(x + w * 0.5, d.y * 0.5, 0.0)
		n.rotation_degrees.y = yaw
		n.set_meta("h", d.y)
		row_nodes.append(n)
		x += w
	if not row_nodes.is_empty():
		rows.append([row_nodes, x])
	var z := 0.0
	var step := 0.0
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color("#f3d5a1")
	floor_mat.roughness = 0.7
	for r in rows.size():
		var nodes: Array[Node3D] = rows[r][0]
		var width: float = rows[r][1]
		var shelf := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(row_w + 0.3, 0.06 + step, 0.5)
		shelf.mesh = bm
		shelf.material_override = floor_mat
		shelf.position = Vector3(0, base_y + (0.06 + step) * 0.5 - 0.06, z)
		add_child(shelf)
		for n in nodes:
			n.position += Vector3(-width * 0.5, base_y + step, z)
			add_child(n)
			var h: float = n.get_meta("h")
			lo = lo.min(n.position - Vector3(0.2, h * 0.5, 0.2))
			hi = hi.max(n.position + Vector3(0.2, h * 0.5, 0.2))
		z -= 0.5
		step += 0.42
	var cam := Camera3D.new()
	cam.fov = 40.0
	add_child(cam)
	var centre := (lo + hi) * 0.5
	var vp := get_viewport().get_visible_rect().size
	var aspect := vp.x / maxf(vp.y, 1.0)
	var half_v := tan(deg_to_rad(cam.fov * 0.5))
	var size := hi - lo
	var dist := maxf(size.y * 0.5 / half_v, size.x * 0.5 / (half_v * aspect)) * 1.12 + size.z * 0.5
	cam.position = centre + Vector3(0.12, 0.28, 1.0).normalized() * dist
	cam.look_at(centre)
	cam.current = true


func _plain_light() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -38, 0)
	sun.light_color = Color("#fff1d6")
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	add_child(sun)
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var psm := ProceduralSkyMaterial.new()
	psm.sky_top_color = Color("#2f8fe0")
	psm.sky_horizon_color = Color("#bfe4f7")
	psm.ground_bottom_color = Color("#c79a66")
	psm.ground_horizon_color = Color("#e6d2b0")
	sky.sky_material = psm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	we.environment = env
	add_child(we)


## Static stack arranged like the concept art, on the real platform, seen by the default gameplay camera.
func _tower(by_id: Dictionary) -> void:
	var platform := "res://scenes/platform/Platform.tscn"
	if ResourceLoader.exists(platform):
		var pl := (load(platform) as PackedScene).instantiate()
		add_child(pl)
		var skin := OS.get_environment("SHOWCASE_SKIN")
		if skin != "" and pl.has_method("set_skin"):
			pl.call("set_skin", skin)
	# [id, x, yaw_deg] per layer; every layer rests on the tallest item of the previous one
	var layers: Array = [
		[["ice_pillar", -0.72, 0], ["chips_tube", -0.36, 10], ["milk_carton", 0.02, -8], ["soda_blue", 0.36, 20], ["ice_pillar", 0.72, 0]],
		[["ice_beam", 0.0, 0]],
		[["cookie_pack", -0.44, 0], ["cereal_box", 0.12, 6], ["chips_tube", 0.56, -15]],
		[["ice_beam", 0.02, 0]],
		[["ice_cube", -0.5, 0], ["jam_red", -0.08, -10], ["jam_blue", 0.32, 12], ["soda_blue", 0.66, -30]],
		[["ice_beam", -0.02, 0]],
		[["cola_glass", -0.52, 30], ["cola_glass", -0.2, -20], ["chips_tube", 0.14, 5], ["cola_glass", 0.5, 160]],
	]
	if OS.get_environment("SHOWCASE_TOWER") == "fair":
		layers = [
			[["ring_toss_crate", -0.46, 0], ["sandbag", 0.02, 4], ["plush_box", 0.48, -6]],
			[["fair_plank", 0.0, 0]],
			[["lemonade_jug", -0.55, 20], ["cotton_candy_tub", -0.19, 0], ["popcorn_bucket", 0.19, 8], ["soda_cup", 0.54, -15]],
			[["fair_plank", 0.02, 0]],
			[["candy_apple_tray", -0.42, 0], ["pretzel_box", 0.13, 5], ["tin_can_teal", 0.56, 30]],
			[["fair_plank", -0.02, 0]],
			[["tin_can_red", -0.27, 10], ["tin_can_teal", 0.0, -20], ["tin_can_red", 0.27, 35]],
			[["tin_can_teal", -0.135, 40], ["tin_can_red", 0.135, -10]],
			[["tin_can_teal", 0.0, 15]],
		]
	var y := 0.8
	for layer: Array in layers:
		var top := 0.0
		for it: Array in layer:
			var p: Dictionary = by_id[it[0]]
			var h := float(p["dimensions"][1])
			var path := str(p["visual_scene"])
			if not ResourceLoader.exists(path):
				continue
			var n := (load(path) as PackedScene).instantiate() as Node3D
			n.position = Vector3(float(it[1]), y + h * 0.5, 0.0)
			n.rotation_degrees.y = float(it[2])
			add_child(n)
			top = maxf(top, h)
		y += top
	var cam := Camera3D.new()
	cam.fov = 46.0
	add_child(cam)
	cam.position = Vector3(0, 2.25, 6.6)
	cam.look_at(Vector3(0, 1.85, 0))
	cam.current = true
