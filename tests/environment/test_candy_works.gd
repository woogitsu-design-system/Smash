extends SceneTree
## Contract test for scenes/world/candy_works/CandyWorks.tscn (CONTRACTS.md sections 2, 3, 5, 6, 8). Headless, no rendering.
## Same checks as the boardwalk / harbor / alpine tests plus the Candy Works content (levels 61-80, indoor hall):
## no water metadata, the stricter play volume, and the three kinds of background motion (belt, gears, lamps).
##   tools/sandbox.sh environment run -s res://tests/environment/test_candy_works.gd
const SCENE := "res://scenes/world/candy_works/CandyWorks.tscn"
const PREVIEW := "res://scenes/world/candy_works/CandyWorksPreview.tscn"
const WORLDS := "res://data/worlds.json"
const LANE_TABLE_HALF := 1.6          # Arena.LANE_TABLE_HALF_WIDTH   (|x| <, z in [-2.2, 2.2])
const LANE_TABLE_Z := Vector2(-2.2, 2.2)
const LANE_CANNON_HALF := 0.85        # Arena.LANE_CANNON_HALF_WIDTH  (|x| <, z in [2.2, 7.5])
const LANE_CANNON_Z := Vector2(2.2, 7.5)
const FOREGROUND_MAX_Y := 1.3         # Arena.FOREGROUND_PROP_MAX_Y
const FOREGROUND_HALF_WIDTH := 4.0    # "beside the cannon lane" = what a 3:4 tablet can still see there
const EPS_Y := 0.02                   # deck surface / contact decals are allowed in the lane
const PLAY_HALF := 2.3                # the brief's play volume: |x| < 2.3, z in [-2.5, 5.5] (stricter than the lane boxes)
const PLAY_Z := Vector2(-2.5, 5.5)

var _fail := 0

func _check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_fail += 1

func _collect(n: Node, out: Array) -> void:
	out.append(n)
	for c in n.get_children():
		_collect(c, out)

## env_swing meshes: UV.x = drop below the hook, UV.y = phase (integer part = direction index). Counts the vertices
## that the widest swing (0.08 rad) carries into the play volume or into the contract lane boxes.
func _swing_into_lane(gi: MeshInstance3D) -> int:
	var arr := gi.mesh.surface_get_arrays(0)
	var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV]
	var hits := 0
	for i in verts.size():
		var v := gi.global_transform * verts[i]
		var h := floorf(uv[i].y) * 0.3927
		for sgn: float in [-1.0, 0.0, 1.0]:
			var p := v + Vector3(cos(h), 0.0, sin(h)) * (sgn * 0.08 * uv[i].x)
			if absf(p.x) < PLAY_HALF and p.z > PLAY_Z.x and p.z < PLAY_Z.y:
				hits += 1
	return hits

## env_spin meshes: UV = pivot (world x, y), the wheel turns about world Z. Counts the vertices whose circle
## reaches into the play volume.
func _spin_into_lane(gi: MeshInstance3D) -> int:
	var arr := gi.mesh.surface_get_arrays(0)
	var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV]
	var hits := 0
	for i in verts.size():
		var v := gi.global_transform * verts[i]
		var r := Vector2(v.x, v.y).distance_to(uv[i])
		if absf(uv[i].x) - r < PLAY_HALF and v.z > PLAY_Z.x and v.z < PLAY_Z.y:
			hits += 1
	return hits

## env_convey meshes: every vertex runs from its modelled place along the material's `travel` vector and wraps.
## Counts the vertices that are inside the play volume anywhere along the run (5 cm steps).
func _convey_into_lane(gi: MeshInstance3D, travel: Vector3) -> int:
	var verts: PackedVector3Array = gi.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var steps := maxi(2, int(ceil(travel.length() / 0.05)))
	var hits := 0
	for v0 in verts:
		var v := gi.global_transform * v0
		for k in steps + 1:
			var p := v + travel * (float(k) / steps)
			if absf(p.x) < PLAY_HALF and p.z > PLAY_Z.x and p.z < PLAY_Z.y:
				hits += 1
				break
	return hits

func _shader_of(gi: GeometryInstance3D) -> ShaderMaterial:
	var mesh: Mesh = (gi as MeshInstance3D).mesh if gi is MeshInstance3D else (gi as MultiMeshInstance3D).multimesh.mesh
	return mesh.surface_get_material(0) as ShaderMaterial

func _initialize() -> void:
	if not ResourceLoader.exists(SCENE):
		print("SKIP candy works scene missing: " + SCENE)
		quit(0)
		return
	var packed := load(SCENE) as PackedScene
	_check(packed != null, "CandyWorks.tscn loads")
	if packed == null:
		quit(1)
		return
	var scene := packed.instantiate()
	root.add_child(scene)
	await process_frame   # nodes must be inside the tree before global transforms are valid
	_check(scene is Node3D, "root is Node3D")
	var nodes: Array = []
	_collect(scene, nodes)

	var suns: Array = nodes.filter(func(n: Node) -> bool: return n is DirectionalLight3D)
	_check(suns.size() == 1, "exactly one DirectionalLight3D (found %d)" % suns.size())
	if suns.size() == 1:
		_check((suns[0] as DirectionalLight3D).shadow_enabled, "the sun casts shadows")
	var lights: Array = nodes.filter(func(n: Node) -> bool: return n is Light3D)
	_check(lights.size() == 1, "no other lights (found %d Light3D)" % lights.size())
	var wes: Array = nodes.filter(func(n: Node) -> bool: return n is WorldEnvironment)
	_check(wes.size() == 1, "exactly one WorldEnvironment (found %d)" % wes.size())
	if wes.size() == 1:
		var env := (wes[0] as WorldEnvironment).environment
		_check(env != null and env.sky != null and env.background_mode == Environment.BG_SKY, "environment has a sky")
		_check(env != null and env.tonemap_mode == Environment.TONE_MAPPER_FILMIC, "filmic tonemap")
		_check(env != null and not env.ssr_enabled and not env.ssao_enabled and not env.ssil_enabled and not env.sdfgi_enabled
				and not env.volumetric_fog_enabled, "no SSR/SSAO/SSIL/SDFGI/volumetric fog (mobile budget)")
	_check(nodes.filter(func(n: Node) -> bool: return n is Camera3D).is_empty(), "no Camera3D")

	# --- physics: one static deck collider, top at y = 0, layer 1
	var bodies: Array = nodes.filter(func(n: Node) -> bool: return n is CollisionObject3D)
	_check(bodies.size() == 1 and bodies[0] is StaticBody3D, "exactly one physics body, a StaticBody3D (found %d)" % bodies.size())
	if bodies.size() == 1 and bodies[0] is StaticBody3D:
		var body := bodies[0] as StaticBody3D
		_check(body.collision_layer == 1, "deck collision layer == 1")
		var shapes: Array = []
		for c in body.get_children():
			if c is CollisionShape3D:
				shapes.append(c)
		_check(shapes.size() == 1 and (shapes[0] as CollisionShape3D).shape is BoxShape3D, "deck has one BoxShape3D")
		if shapes.size() == 1 and (shapes[0] as CollisionShape3D).shape is BoxShape3D:
			var cs := shapes[0] as CollisionShape3D
			var box := cs.shape as BoxShape3D
			var top := cs.global_position.y + box.size.y * 0.5
			_check(absf(top) < 0.001, "deck top at y = 0 (got %.4f)" % top)
			var c2 := cs.global_position
			_check(c2.x - box.size.x * 0.5 <= -3.0 and c2.x + box.size.x * 0.5 >= 3.0
					and c2.z - box.size.z * 0.5 <= -3.0 and c2.z + box.size.z * 0.5 >= 8.0, "deck collider covers the arena")

	# --- play lane v2: triangle-level check of every visible mesh
	var tri_total := 0
	var lane_hits := {}
	var tall_hits := {}
	var volume_hits := {}
	var instances := 0
	for n in nodes:
		var gi := n as GeometryInstance3D
		if gi == null or not gi.visible:
			continue
		if gi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue   # invisible shadow casters (leaf dapple) are not props
		var mesh: Mesh = null
		var xforms: Array[Transform3D] = []
		if gi is MeshInstance3D:
			mesh = (gi as MeshInstance3D).mesh
			xforms.append(gi.global_transform)
		elif gi is MultiMeshInstance3D:
			var mm := (gi as MultiMeshInstance3D).multimesh
			if mm != null:
				mesh = mm.mesh
				# The headless (dummy) RenderingServer does not keep MultiMesh buffers, so the builder also stores
				# the instance transforms as node metadata; prefer that when present.
				var stored: Array = gi.get_meta("instance_transforms", [])
				for i in mm.instance_count:
					var it: Transform3D = stored[i] if i < stored.size() else mm.get_instance_transform(i)
					xforms.append(gi.global_transform * it)
		if mesh == null:
			continue
		instances += 1
		for s in mesh.get_surface_count():
			var arr := mesh.surface_get_arrays(s)
			var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
			var uv2: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV2] if arr[Mesh.ARRAY_TEX_UV2] != null else PackedVector2Array()
			for xf in xforms:
				var w := PackedVector3Array()
				w.resize(verts.size())
				for i in verts.size():
					w[i] = xf * verts[i]
				var ntri := idx.size() / 3
				tri_total += ntri
				for t in ntri:
					var a := w[idx[t * 3]]
					var b := w[idx[t * 3 + 1]]
					var c := w[idx[t * 3 + 2]]
					var hi_y := maxf(a.y, maxf(b.y, c.y))
					if hi_y <= EPS_Y:
						continue
					var lo_x := minf(a.x, minf(b.x, c.x)); var hi_x := maxf(a.x, maxf(b.x, c.x))
					var lo_z := minf(a.z, minf(b.z, c.z)); var hi_z := maxf(a.z, maxf(b.z, c.z))
					if hi_x > -LANE_TABLE_HALF and lo_x < LANE_TABLE_HALF and hi_z > LANE_TABLE_Z.x and lo_z < LANE_TABLE_Z.y:
						lane_hits[gi.name] = int(lane_hits.get(gi.name, 0)) + 1
					elif hi_x > -LANE_CANNON_HALF and lo_x < LANE_CANNON_HALF and hi_z > LANE_CANNON_Z.x and lo_z < LANE_CANNON_Z.y:
						lane_hits[gi.name] = int(lane_hits.get(gi.name, 0)) + 1
					elif hi_y > FOREGROUND_MAX_Y and hi_z > LANE_CANNON_Z.x and lo_z < LANE_CANNON_Z.y \
							and hi_x > -FOREGROUND_HALF_WIDTH and lo_x < FOREGROUND_HALF_WIDTH:
						tall_hits[gi.name] = int(tall_hits.get(gi.name, 0)) + 1
					elif hi_x > -PLAY_HALF and lo_x < PLAY_HALF and hi_z > PLAY_Z.x and lo_z < LANE_CANNON_Z.x:
						volume_hits[gi.name] = int(volume_hits.get(gi.name, 0)) + 1   # behind / beside the table: nothing at all
	_check(lane_hits.is_empty(), "no visible geometry inside the play lane (offenders: %s)" % str(lane_hits))
	_check(tall_hits.is_empty(), "foreground props beside the cannon lane stay below y = 1.3 (offenders: %s)" % str(tall_hits))
	_check(volume_hits.is_empty(), "nothing above the floor in |x| < 2.3, z in [-2.5, 2.2] (offenders: %s)" % str(volume_hits))
	_check(instances <= 150, "environment mesh instances within budget (%d <= 150)" % instances)
	_check(tri_total <= 200000, "environment triangles within budget (%d <= 200000)" % tri_total)
	print("INFO visible mesh instances=%d triangles=%d" % [instances, tri_total])

	# --- indoors: no sea, so no water contract metadata (gameplay treats "no water_y" as "no water")
	_check(not scene.has_meta(&"water_y") and not scene.has_meta(&"deck_rect"), "no water metadata on the root (indoor floor all round)")

	# --- background motion: vertex shaders only (belt sweets, lift trays, gears / lollipops, pendant lamps)
	for spec: Array in [["Scenery/Swing", "env_swing.gdshader"], ["Scenery/Spin", "env_spin.gdshader"],
			["Scenery/Convey", "env_convey.gdshader"], ["Scenery/ConveyUp", "env_convey.gdshader"]]:
		var gi := scene.get_node_or_null(NodePath(String(spec[0]))) as MeshInstance3D
		_check(gi != null, "animated scenery %s exists" % spec[0])
		if gi == null:
			continue
		var mat := _shader_of(gi)
		_check(mat != null and mat.shader != null and mat.shader.resource_path.ends_with(String(spec[1])),
				"%s is animated by %s (vertex shader, no script)" % [spec[0], spec[1]])
		_check(gi.global_transform.is_equal_approx(Transform3D.IDENTITY), "%s sits at the world origin (its shader works in world space)" % spec[0])
		var hits := 0
		if String(spec[1]) == "env_swing.gdshader":
			hits = _swing_into_lane(gi)
		elif String(spec[1]) == "env_spin.gdshader":
			hits = _spin_into_lane(gi)
		elif mat != null:
			var travel: Vector3 = mat.get_shader_parameter("travel")
			var rate: float = mat.get_shader_parameter("rate")
			var speed := rate * travel.length()
			_check(travel.length() > 1.0 and speed > 0.1 and speed < 0.8, "%s: run %.2f m at %.2f m/s (calm)" % [spec[0], travel.length(), speed])
			hits = _convey_into_lane(gi, travel)
		_check(hits == 0, "%s: its whole motion stays out of the play volume (%d vertices inside)" % [spec[0], hits])
	var glow_m := scene.get_node_or_null(^"Scenery/Glow") as MultiMeshInstance3D
	_check(glow_m != null and glow_m.multimesh.use_custom_data, "glow sprites carry sway data (they follow their lamp)")
	# the belt runs sideways (world X) behind the table, the lift straight up: nothing travels towards the camera
	var cv := scene.get_node_or_null(^"Scenery/Convey") as MeshInstance3D
	var cu := scene.get_node_or_null(^"Scenery/ConveyUp") as MeshInstance3D
	if cv != null and cu != null and _shader_of(cv) != null and _shader_of(cu) != null:
		var t1: Vector3 = _shader_of(cv).get_shader_parameter("travel")
		var t2: Vector3 = _shader_of(cu).get_shader_parameter("travel")
		_check(absf(t1.z) < 0.01 and absf(t1.y) < 0.01 and absf(t2.x) < 0.01 and absf(t2.z) < 0.01, "belt runs along X, lift along Y")

	# --- candy works content: the pieces the layout promises must be in the scene
	for path: String in ["Scenery/Deck", "Scenery/Props", "Scenery/PropsNs", "Scenery/Far", "Scenery/Clouds", "Scenery/Glass",
			"Scenery/Cloth", "Scenery/Glow", "Scenery/Decals"]:
		_check(scene.get_node_or_null(NodePath(path)) is GeometryInstance3D, "has %s" % path)
	_check(glow_m != null and glow_m.multimesh != null and glow_m.multimesh.instance_count >= 3,
			"pendant lamp glow sprites present (%d)" % (glow_m.multimesh.instance_count if glow_m != null and glow_m.multimesh != null else 0))
	var deck_mi := scene.get_node_or_null(^"Scenery/Deck") as MeshInstance3D
	var deck_mat: ShaderMaterial = null
	if deck_mi != null and deck_mi.mesh != null:
		deck_mat = deck_mi.mesh.surface_get_material(0) as ShaderMaterial
	_check(deck_mat != null and deck_mat.shader != null and deck_mat.shader.resource_path.ends_with("deck_gloss.gdshader"),
			"tiled floor uses the glossy deck shader")
	# the visible floor is flat and continuous (the collider is one flat box): no pits, no steps
	if deck_mi != null and deck_mi.mesh != null:
		var lo_y := 1e9; var hi_y := -1e9
		for v: Vector3 in deck_mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			lo_y = minf(lo_y, v.y); hi_y = maxf(hi_y, v.y)
		_check(hi_y <= 0.001 and lo_y >= -0.05, "floor is flat (y %.3f .. %.3f)" % [lo_y, hi_y])
	# materials are shared: a handful of distinct materials for the whole world, textures <= 1024
	var mats := {}
	var max_tex := 0
	for n in nodes:
		var m: Material = null
		if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
			m = (n as MeshInstance3D).mesh.surface_get_material(0)
		elif n is MultiMeshInstance3D and (n as MultiMeshInstance3D).multimesh != null and (n as MultiMeshInstance3D).multimesh.mesh != null:
			m = (n as MultiMeshInstance3D).multimesh.mesh.surface_get_material(0)
		if m == null:
			continue
		mats[m] = true
		if m is ShaderMaterial:
			for u in (m as ShaderMaterial).shader.get_shader_uniform_list():
				var pv: Variant = (m as ShaderMaterial).get_shader_parameter(u["name"])
				if pv is Texture2D:
					max_tex = maxi(max_tex, maxi((pv as Texture2D).get_width(), (pv as Texture2D).get_height()))
	_check(mats.size() <= 12, "shared materials (%d distinct <= 12)" % mats.size())
	_check(max_tex <= 1024, "textures <= 1024 px (largest %d)" % max_tex)
	var scripted := 0
	for n in nodes:
		if (n as Node).get_script() != null:
			scripted += 1
	_check(scripted == 0, "no scripted decoration nodes: all motion is in vertex shaders (%d)" % scripted)

	# --- preview scene: contract camera + dummies, for screenshots only
	if ResourceLoader.exists(PREVIEW):
		var pv := (load(PREVIEW) as PackedScene).instantiate()
		root.add_child(pv)
		await process_frame
		var cams := pv.find_children("*", "Camera3D", true, false)
		_check(cams.size() == 1, "CandyWorksPreview has exactly one Camera3D")
		if cams.size() == 1:
			var cam := cams[0] as Camera3D
			_check(cam.global_position.distance_to(Vector3(0, 2.25, 6.6)) < 0.01 and absf(cam.fov - 46.0) < 0.01, "preview camera = contract camera")
		pv.queue_free()
	else:
		_check(false, "CandyWorksPreview.tscn exists")

	# --- data/worlds.json (ui agent): once it lists the candy_works world it must point at this scene
	if FileAccess.file_exists(WORLDS):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(WORLDS))
		var found := ""
		var listed := false
		if parsed is Dictionary:
			for w: Variant in (parsed as Dictionary).get("worlds", []):
				if w is Dictionary and str((w as Dictionary).get("id", "")) == "candy_works":
					listed = true
					found = str((w as Dictionary).get("environment_scene", ""))
		if listed:
			_check(found == SCENE, "data/worlds.json candy_works.environment_scene == %s (got '%s')" % [SCENE, found])
		else:
			print("SKIP data/worlds.json has no candy_works entry yet (gameplay falls back to scenes/world/<id>/<Id>.tscn)")
	else:
		print("SKIP data/worlds.json missing")

	scene.queue_free()
	print("RESULT %s (%d failed)" % ["PASS" if _fail == 0 else "FAIL", _fail])
	quit(1 if _fail > 0 else 0)
