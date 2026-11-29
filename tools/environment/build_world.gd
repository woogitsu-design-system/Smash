extends SceneTree
## Environment builder (run in the sandbox, headless):
##   tools/sandbox.sh environment run -s res://tools/environment/build_world.gd -- boardwalk [harbor alpine]
## Reads tools/environment/_build/<world>/manifest.json (written by gen_<world>.py), bakes ArrayMesh .res files,
## shared materials, the Environment/Sky, and writes scenes/world/<world>/<World>.tscn + <World>Preview.tscn.
## tools/environment/build.sh wraps the whole pipeline and copies the results back into the repo.

const BUILD := "res://tools/environment/_build/"
const SHARED := "res://assets/environment/shared/"

var _mats: Dictionary = {}
var _tex: Dictionary = {}

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var ok := true
	for w in args:
		ok = _build_world(String(w)) and ok
	quit(0 if ok else 1)

# ---------------------------------------------------------------- helpers
func _mkdir(res_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(res_dir))

func _save(res: Resource, path: String) -> void:
	_mkdir(path.get_base_dir())
	var err := ResourceSaver.save(res, path)
	if err != OK:
		push_error("save failed %s (%d)" % [path, err])
	res.take_over_path(path)

func _texture(name: String, format: Image.Format) -> Texture2D:
	if _tex.has(name):
		return _tex[name]
	var img := Image.load_from_file(ProjectSettings.globalize_path(BUILD + "shared/" + name + ".png"))
	img.convert(format)
	img.generate_mipmaps()
	var t := ImageTexture.create_from_image(img)
	_save(t, SHARED + "textures/" + name + ".res")
	_tex[name] = t
	return t

func _shader_mat(shader: String, params: Dictionary, save_path: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/world/" + shader + ".gdshader")
	for k in params:
		m.set_shader_parameter(k, params[k])
	_save(m, save_path)
	return m

func _col(a: Variant, def: Color = Color.WHITE) -> Color:
	if a == null:
		return def
	if a is String:
		return Color.html(a)
	var arr: Array = a
	return Color(arr[0], arr[1], arr[2], arr[3] if arr.size() > 3 else 1.0)

func _v3(a: Variant, def: Vector3 = Vector3.ZERO) -> Vector3:
	if a == null:
		return def
	var arr: Array = a
	return Vector3(arr[0], arr[1], arr[2])

func _shared_materials() -> void:
	if not _mats.is_empty():
		return
	var grain := _texture("grain", Image.FORMAT_L8)
	_mats["vcol"] = _shader_mat("env_vcol", {"grain_tex": grain}, SHARED + "materials/env_vcol.tres")
	_mats["wind"] = _shader_mat("env_wind", {"grain_tex": grain}, SHARED + "materials/env_wind.tres")
	_mats["decal"] = _shader_mat("decal_shadow", {}, SHARED + "materials/decal_shadow.tres")
	_mats["halo"] = _shader_mat("halo", {}, SHARED + "materials/halo.tres")
	var glass := StandardMaterial3D.new()
	glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glass.albedo_color = Color(0.86, 0.96, 1.0, 0.26)
	glass.roughness = 0.06
	glass.metallic_specular = 0.9
	glass.cull_mode = BaseMaterial3D.CULL_BACK
	_save(glass, SHARED + "materials/glass.tres")
	_mats["glass"] = glass

func _world_material(world: String, name: String, extra: Dictionary) -> Material:
	var key := world + ":" + name
	if _mats.has(key):
		return _mats[key]
	var dir := "res://assets/environment/%s/materials/" % world
	var m: Material = null
	var params: Dictionary = {}
	var src: Dictionary = extra.get(name, {})
	for k in src:
		var v: Variant = src[k]
		if v is String and String(v).begins_with("#"):
			params[k] = Color.html(v)
		elif v is Array and (v as Array).size() == 2:
			params[k] = Vector2(v[0], v[1])
		elif v is Array and (v as Array).size() == 3:
			params[k] = Vector3(v[0], v[1], v[2])
		elif v is Array and (v as Array).size() == 4:
			params[k] = Vector4(v[0], v[1], v[2], v[3])
		else:
			params[k] = v
	if name == "ocean":
		params["noise_tex"] = _texture("noise", Image.FORMAT_RGB8)
		m = _shader_mat("ocean", params, dir + "ocean.tres")
	elif name == "cloud":
		m = _shader_mat("cloud", params, dir + "cloud.tres")
	elif src.has("shader"):
		# generic world material: extra[<material name>] = {shader = "<file in shaders/world>", use_grain, use_noise, <uniforms>}
		var sh := String(params["shader"])
		params.erase("shader")
		if bool(params.get("use_grain", false)):
			params["grain_tex"] = _texture("grain", Image.FORMAT_L8)
		if bool(params.get("use_noise", false)):
			params["noise_tex"] = _texture("noise", Image.FORMAT_RGB8)
		params.erase("use_grain")
		params.erase("use_noise")
		m = _shader_mat(sh, params, dir + name + ".tres")
	_mats[key] = m
	return m

func _material(world: String, name: String, extra: Dictionary) -> Material:
	if _mats.has(name):
		return _mats[name]
	return _world_material(world, name, extra)

func _load_mesh(dir: String, e: Dictionary, mat: Material) -> ArrayMesh:
	var f := FileAccess.open(dir + String(e["file"]), FileAccess.READ)
	var nv: int = int(e["nv"])
	var nf: int = int(e["nf"])
	var fl := f.get_buffer(nv * 14 * 4).to_float32_array()
	var idx := f.get_buffer(nf * 3 * 4).to_int32_array()
	f.close()
	var pos := PackedVector3Array(); pos.resize(nv)
	var nrm := PackedVector3Array(); nrm.resize(nv)
	var colr := PackedColorArray(); colr.resize(nv)
	var uv := PackedVector2Array(); uv.resize(nv)
	var uv2 := PackedVector2Array(); uv2.resize(nv)
	for i in nv:
		var o := i * 14
		pos[i] = Vector3(fl[o], fl[o + 1], fl[o + 2])
		nrm[i] = Vector3(fl[o + 3], fl[o + 4], fl[o + 5])
		colr[i] = Color(fl[o + 6], fl[o + 7], fl[o + 8], fl[o + 9])
		uv[i] = Vector2(fl[o + 10], fl[o + 11])
		uv2[i] = Vector2(fl[o + 12], fl[o + 13])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = pos
	arrays[Mesh.ARRAY_NORMAL] = nrm
	arrays[Mesh.ARRAY_COLOR] = colr
	if not bool(e.get("no_uv", false)):
		arrays[Mesh.ARRAY_TEX_UV] = uv
		arrays[Mesh.ARRAY_TEX_UV2] = uv2
	arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	if mat != null:
		mesh.surface_set_material(0, mat)
	return mesh

func _node_at(root: Node3D, path: String) -> Node3D:
	var cur: Node3D = root
	for part in path.split("/", false):
		var nxt := cur.get_node_or_null(NodePath(part)) as Node3D
		if nxt == null:
			nxt = Node3D.new()
			nxt.name = part
			cur.add_child(nxt)
			nxt.owner = root
		cur = nxt
	return cur

# ---------------------------------------------------------------- world
func _build_world(world: String) -> bool:
	var dir := BUILD + world + "/"
	var txt := FileAccess.get_file_as_string(dir + "manifest.json")
	if txt == "":
		push_error("missing manifest for " + world)
		return false
	var man: Dictionary = JSON.parse_string(txt)
	var extra: Dictionary = man.get("extra", {})
	var cap := world.capitalize().replace(" ", "")
	_shared_materials()
	var out_dir := "res://assets/environment/%s/" % world

	var root := Node3D.new()
	root.name = cap

	# --- environment + sun
	var env_cfg: Dictionary = extra.get("env", {})
	var sky_cfg: Dictionary = extra.get("sky", {})
	var sky_mat := ShaderMaterial.new()
	sky_mat.shader = load("res://shaders/world/sky.gdshader")
	for k in sky_cfg:
		var v: Variant = sky_cfg[k]
		sky_mat.set_shader_parameter(k, Color.html(v) if v is String else v)
	var sky := Sky.new()
	sky.sky_material = sky_mat
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = float(env_cfg.get("sky_contribution", 0.7))
	env.ambient_light_color = _col(env_cfg.get("ambient_color"), Color(0.85, 0.9, 1.0))
	env.ambient_light_energy = float(env_cfg.get("ambient_energy", 1.0))
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = int(env_cfg.get("tonemap", Environment.TONE_MAPPER_FILMIC)) as Environment.ToneMapper
	env.tonemap_exposure = float(env_cfg.get("exposure", 1.0))
	env.tonemap_white = float(env_cfg.get("white", 6.0))
	env.fog_enabled = bool(env_cfg.get("fog", true))
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = _col(env_cfg.get("fog_color"), Color(0.7, 0.87, 0.98))
	env.fog_light_energy = float(env_cfg.get("fog_energy", 1.0))
	env.fog_density = float(env_cfg.get("fog_density", 0.7))
	env.fog_depth_begin = float(env_cfg.get("fog_begin", 25.0))
	env.fog_depth_end = float(env_cfg.get("fog_end", 400.0))
	env.fog_depth_curve = float(env_cfg.get("fog_curve", 1.0))
	env.fog_sky_affect = 0.0
	env.fog_sun_scatter = float(env_cfg.get("fog_sun_scatter", 0.0))
	env.glow_enabled = bool(env_cfg.get("glow", false))
	if env.glow_enabled:
		env.glow_intensity = float(env_cfg.get("glow_intensity", 0.25))
		env.glow_bloom = float(env_cfg.get("glow_bloom", 0.0))
		env.glow_hdr_threshold = float(env_cfg.get("glow_threshold", 1.1))
		env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	if env_cfg.has("saturation") or env_cfg.has("contrast") or env_cfg.has("brightness"):
		env.adjustment_enabled = true
		env.adjustment_saturation = float(env_cfg.get("saturation", 1.0))
		env.adjustment_contrast = float(env_cfg.get("contrast", 1.0))
		env.adjustment_brightness = float(env_cfg.get("brightness", 1.0))
	_save(env, out_dir + world + "_environment.tres")
	var we := WorldEnvironment.new()
	we.name = "WorldEnvironment"
	we.environment = env
	root.add_child(we); we.owner = root

	var sun_cfg: Dictionary = extra.get("sun", {})
	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	var travel := _v3(sun_cfg.get("dir"), Vector3(0.55, -0.7, -0.42)).normalized()
	sun.transform = Transform3D(Basis.looking_at(travel, Vector3.UP), Vector3(0, 10, 0))
	sun.light_color = _col(sun_cfg.get("color"), Color(1.0, 0.95, 0.84))
	sun.light_energy = float(sun_cfg.get("energy", 1.5))
	sun.light_specular = float(sun_cfg.get("specular", 0.6))
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = float(sun_cfg.get("shadow_distance", 18.0))
	sun.directional_shadow_split_1 = float(sun_cfg.get("split", 0.42))
	sun.directional_shadow_blend_splits = true
	sun.directional_shadow_fade_start = 0.85
	sun.shadow_bias = float(sun_cfg.get("bias", 0.04))
	sun.shadow_normal_bias = float(sun_cfg.get("normal_bias", 1.2))
	sun.shadow_blur = float(sun_cfg.get("blur", 1.4))
	sun.shadow_opacity = float(sun_cfg.get("shadow_opacity", 0.9))
	sun.light_bake_mode = Light3D.BAKE_DISABLED
	root.add_child(sun); sun.owner = root

	# --- deck collider (the only physics body)
	var deck_cfg: Dictionary = extra.get("deck", {})
	var body := StaticBody3D.new()
	body.name = "Deck"
	body.collision_layer = 1
	body.collision_mask = 0
	var size := _v3(deck_cfg.get("size"), Vector3(40, 2, 40))
	var centre := _v3(deck_cfg.get("center"), Vector3(0, 0, 0))
	body.position = Vector3(centre.x, -size.y * 0.5, centre.z)
	var pm := PhysicsMaterial.new()
	pm.friction = float(deck_cfg.get("friction", 0.8))
	pm.bounce = float(deck_cfg.get("bounce", 0.05))
	body.physics_material_override = pm
	var cs := CollisionShape3D.new()
	cs.name = "CollisionShape3D"
	var box := BoxShape3D.new()
	box.size = size
	cs.shape = box
	root.add_child(body); body.owner = root
	body.add_child(cs); cs.owner = root
	# water contract for gameplay: worlds whose deck stands in the sea declare the water level and the
	# deck rectangle (x/z) on the scene root; worlds without water (alpine) declare nothing.
	if deck_cfg.has("water_y"):
		root.set_meta("water_y", float(deck_cfg["water_y"]))
		root.set_meta("deck_rect", Rect2(centre.x - size.x * 0.5, centre.z - size.z * 0.5, size.x, size.z))

	# --- declared helper nodes (animated groups etc.)
	_node_at(root, "Scenery")
	for nd in extra.get("nodes", []):
		var n := _node_at(root, String(nd["path"]))
		n.position = _v3(nd.get("pos"))
		var r := _v3(nd.get("rot"))
		n.rotation_degrees = r
		if nd.has("script"):
			n.set_script(load(String(nd["script"])))
			var props: Dictionary = nd.get("props", {})
			for k in props:
				var pv: Variant = props[k]
				if pv is Array and (pv as Array).size() == 3:
					pv = Vector3(pv[0], pv[1], pv[2])
				n.set(k, pv)
		if bool(nd.get("no_interp", true)) and nd.has("script"):
			n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF

	# --- meshes
	var tri_total := 0
	for e in man["meshes"]:
		var mat := _material(world, String(e["material"]), extra)
		var mesh := _load_mesh(dir, e, mat)
		_save(mesh, out_dir + "meshes/" + String(e["name"]) + ".res")
		var mi := MeshInstance3D.new()
		mi.name = String(e["name"]).to_pascal_case()
		mi.mesh = mesh
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if bool(e.get("shadow", true)) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if bool(e.get("shadow_only", false)):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.extra_cull_margin = float(e.get("cull_margin", 0.0))
		mi.position = _v3(e.get("pos"))
		mi.rotation_degrees = _v3(e.get("rot"))
		var parent := _node_at(root, String(e.get("parent", "Scenery")))
		parent.add_child(mi); mi.owner = root
		tri_total += int(e["nf"])

	for e in man["multimeshes"]:
		var mat2 := _material(world, String(e["material"]), extra)
		var mesh2 := _load_mesh(dir, e, mat2)
		_save(mesh2, out_dir + "meshes/" + String(e["name"]) + ".res")
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		var cols: Variant = e.get("colors")
		mm.use_colors = cols != null
		# optional per-instance custom data (INSTANCE_CUSTOM in the shader), e.g. (drop, phase) of a swinging lantern's glow
		var custom: Variant = e.get("custom")
		mm.use_custom_data = custom != null
		mm.mesh = mesh2
		var xf: Array = e["transforms"]
		mm.instance_count = xf.size()
		var stored: Array[Transform3D] = []
		for i in xf.size():
			var t: Array = xf[i]
			var b := Basis(Vector3(t[0], t[4], t[8]), Vector3(t[1], t[5], t[9]), Vector3(t[2], t[6], t[10]))
			mm.set_instance_transform(i, Transform3D(b, Vector3(t[3], t[7], t[11])))
			stored.append(Transform3D(b, Vector3(t[3], t[7], t[11])))
			if cols != null:
				mm.set_instance_color(i, _col((cols as Array)[i]))
			if custom != null:
				var cd: Array = (custom as Array)[i]
				mm.set_instance_custom_data(i, Color(cd[0], cd[1], cd[2], cd[3]))
		if e.has("custom_aabb"):
			var a: Array = e["custom_aabb"]
			mm.custom_aabb = AABB(Vector3(a[0], a[1], a[2]), Vector3(a[3], a[4], a[5]))
		var mmi := MultiMeshInstance3D.new()
		mmi.name = String(e["name"]).trim_prefix("mm_").to_pascal_case()
		mmi.multimesh = mm
		mmi.set_meta("instance_transforms", stored)   # readable in headless tests (dummy RS drops the buffer)
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if bool(e.get("shadow", false)) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		var parent2 := _node_at(root, String(e.get("parent", "Scenery")))
		parent2.add_child(mmi); mmi.owner = root
		tri_total += int(e["nf"]) * xf.size()

	var scene := PackedScene.new()
	scene.pack(root)
	var scene_path := "res://scenes/world/%s/%s.tscn" % [world, cap]
	_mkdir(scene_path.get_base_dir())
	var err := ResourceSaver.save(scene, scene_path)
	print("saved ", scene_path, " err=", err, " tris=", tri_total)
	root.free()
	_build_preview(world, cap, scene_path, extra.get("preview", {}))
	return err == OK

# ---------------------------------------------------------------- preview scene
func _std(c: Color, rough: float = 0.55) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	return m

func _dummy(parent: Node3D, root: Node3D, mesh: Mesh, c: Color, pos: Vector3, rot_y: float = 0.0, rough: float = 0.5) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = _std(c, rough)
	mi.position = pos
	mi.rotation_degrees.y = rot_y
	parent.add_child(mi); mi.owner = root

func _box(s: Vector3) -> BoxMesh:
	var b := BoxMesh.new(); b.size = s; return b

func _cylm(r: float, h: float, rt: float = -1.0) -> CylinderMesh:
	var c := CylinderMesh.new(); c.bottom_radius = r; c.top_radius = r if rt < 0.0 else rt; c.height = h; c.radial_segments = 32; return c

func _build_preview(world: String, cap: String, scene_path: String, cfg: Dictionary) -> void:
	var root := Node3D.new()
	root.name = cap + "Preview"
	var inst: Node3D = (load(scene_path) as PackedScene).instantiate()
	root.add_child(inst); inst.owner = root
	var cam := Camera3D.new()
	cam.name = "Camera3D"
	cam.fov = 46.0
	cam.near = 0.1
	cam.far = 1200.0
	root.add_child(cam); cam.owner = root
	cam.look_at_from_position(Vector3(0, 2.25, 6.6), Vector3(0, 1.85, 0), Vector3.UP)
	cam.current = true
	var d := Node3D.new(); d.name = "Dummies"
	root.add_child(d); d.owner = root
	var c1 := _col(cfg.get("table_a"), Color.html("#f5e3c0"))
	var c2 := _col(cfg.get("table_b"), Color.html("#e76a51"))
	# toy table: top y = 0.8, r = 1.08
	_dummy(d, root, _cylm(1.08, 0.09), c1, Vector3(0, 0.755, 0))
	_dummy(d, root, _cylm(1.1, 0.07), c2, Vector3(0, 0.68, 0))
	_dummy(d, root, _cylm(0.34, 0.42, 0.3), c2, Vector3(0, 0.43, 0))
	_dummy(d, root, _cylm(0.5, 0.12, 0.42), c1, Vector3(0, 0.16, 0))
	_dummy(d, root, _cylm(0.62, 0.1, 0.56), c2, Vector3(0, 0.05, 0))
	# dummy tower
	var ice := Color.html("#2f9be3"); var orange := Color.html("#f08a1d"); var cola := Color.html("#3a1a10")
	var red := Color.html("#d93a2f"); var white := Color.html("#f4f1ea"); var navy := Color.html("#1f47b8"); var yellow := Color.html("#f6c231")
	var y := 0.8
	_dummy(d, root, _box(Vector3(0.3, 0.3, 0.3)), ice, Vector3(-0.62, y + 0.15, 0.1))
	_dummy(d, root, _cylm(0.13, 0.34), navy, Vector3(-0.3, y + 0.17, 0.25), 0, 0.3)
	_dummy(d, root, _box(Vector3(0.3, 0.3, 0.3)), ice, Vector3(0.0, y + 0.15, 0.0))
	_dummy(d, root, _box(Vector3(0.44, 0.14, 0.26)), navy, Vector3(0.36, y + 0.07, 0.3), 8)
	_dummy(d, root, _box(Vector3(0.3, 0.42, 0.3)), ice, Vector3(0.66, y + 0.21, 0.0))
	y = 1.1
	_dummy(d, root, _cylm(0.15, 0.56), orange, Vector3(-0.62, y + 0.28, 0.1))
	_dummy(d, root, _box(Vector3(0.34, 0.5, 0.3)), white, Vector3(-0.18, y + 0.25, 0.0))
	_dummy(d, root, _box(Vector3(0.62, 0.2, 0.3)), ice, Vector3(0.52, y + 0.22, 0.0))
	_dummy(d, root, _cylm(0.15, 0.3), Color.html("#5b2a86"), Vector3(0.5, y + 0.47, 0.05), 0, 0.2)
	y = 1.68
	_dummy(d, root, _box(Vector3(0.6, 0.18, 0.3)), ice, Vector3(-0.45, y + 0.09, 0.05))
	_dummy(d, root, _box(Vector3(0.4, 0.5, 0.3)), yellow, Vector3(0.05, y + 0.25 - 0.08, 0.0))
	_dummy(d, root, _cylm(0.15, 0.56), orange, Vector3(0.62, y + 0.28 + 0.06, 0.0))
	_dummy(d, root, _box(Vector3(0.44, 0.26, 0.26)), navy, Vector3(-0.45, y + 0.31, 0.05))
	_dummy(d, root, _cylm(0.13, 0.34), navy, Vector3(0.36, y + 0.17 + 0.42, 0.0), 0, 0.3)
	y = 2.3
	_dummy(d, root, _box(Vector3(0.3, 0.36, 0.3)), ice, Vector3(-0.5, y + 0.18 - 0.05, 0.0))
	_dummy(d, root, _cylm(0.15, 0.3), red, Vector3(-0.1, y + 0.3, 0.0), 0, 0.2)
	_dummy(d, root, _box(Vector3(0.66, 0.2, 0.3)), ice, Vector3(0.38, y + 0.38, 0.0))
	_dummy(d, root, _box(Vector3(0.7, 0.2, 0.3)), ice, Vector3(-0.35, y + 0.6, 0.0), 6)
	_dummy(d, root, _box(Vector3(0.5, 0.26, 0.26)), navy, Vector3(0.36, y + 0.62, 0.05))
	y = 3.0
	_dummy(d, root, _cylm(0.11, 0.62, 0.07), cola, Vector3(-0.55, y + 0.31, 0.0), 0, 0.15)
	_dummy(d, root, _cylm(0.11, 0.62, 0.07), cola, Vector3(-0.25, y + 0.36, 0.0), 0, 0.15)
	_dummy(d, root, _cylm(0.15, 0.56), orange, Vector3(0.12, y + 0.2, 0.0))
	_dummy(d, root, _cylm(0.11, 0.62, 0.07), cola, Vector3(0.5, y + 0.2, 0.0), 0, 0.15)
	# dummy cannon blob at (0, 0, 3.6)
	var teal := Color.html("#14a4af"); var coral := Color.html("#e76a51"); var cream := Color.html("#f3d5a1")
	_dummy(d, root, _cylm(0.75, 0.1), cream, Vector3(0, 0.05, 3.6))
	_dummy(d, root, _cylm(0.6, 0.08), coral, Vector3(0, 0.13, 3.6))
	var barrel := MeshInstance3D.new()
	var cm := CapsuleMesh.new(); cm.radius = 0.3; cm.height = 1.3
	barrel.mesh = cm
	barrel.material_override = _std(teal, 0.35)
	barrel.position = Vector3(0, 0.75, 3.5)
	barrel.rotation_degrees = Vector3(-78, 0, 0)
	d.add_child(barrel); barrel.owner = root
	_dummy(d, root, _cylm(0.34, 0.16), cream, Vector3(0, 0.95, 3.1), 0)
	var sc := PackedScene.new()
	sc.pack(root)
	var p := "res://scenes/world/%s/%sPreview.tscn" % [world, cap]
	print("saved ", p, " err=", ResourceSaver.save(sc, p))
	root.free()
