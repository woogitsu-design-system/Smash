extends SceneTree
## Contract test for scenes/world/harbor/Harbor.tscn (CONTRACTS.md sections 2, 3, 5, 8). Headless, no rendering.
## Same checks as test_boardwalk.gd plus the harbor-specific content (concept 02).
##   tools/sandbox.sh environment run -s res://tests/environment/test_harbor.gd
const SCENE := "res://scenes/world/harbor/Harbor.tscn"
const PREVIEW := "res://scenes/world/harbor/HarborPreview.tscn"
const WORLDS := "res://data/worlds.json"
const LANE_TABLE_HALF := 1.6          # Arena.LANE_TABLE_HALF_WIDTH   (|x| <, z in [-2.2, 2.2])
const LANE_TABLE_Z := Vector2(-2.2, 2.2)
const LANE_CANNON_HALF := 0.85        # Arena.LANE_CANNON_HALF_WIDTH  (|x| <, z in [2.2, 7.5])
const LANE_CANNON_Z := Vector2(2.2, 7.5)
const FOREGROUND_MAX_Y := 1.3         # Arena.FOREGROUND_PROP_MAX_Y
const FOREGROUND_HALF_WIDTH := 4.0    # "beside the cannon lane" = what a 3:4 tablet can still see there
const EPS_Y := 0.02                   # deck surface / contact decals are allowed in the lane

var _fail := 0

func _check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_fail += 1

func _collect(n: Node, out: Array) -> void:
	out.append(n)
	for c in n.get_children():
		_collect(c, out)

## Background motion must stay clear of the play volume (|x| < 2.3, z in [-2.5, 5.5]) even at the end of its travel.
## Counts the vertices (instance origins for a MultiMesh) of `gi` that come within `margin` metres of that box.
func _in_play_volume(gi: GeometryInstance3D, margin: float) -> int:
	var pts := PackedVector3Array()
	if gi is MeshInstance3D and (gi as MeshInstance3D).mesh != null:
		var m := (gi as MeshInstance3D).mesh
		for s in m.get_surface_count():
			for v: Vector3 in m.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
				pts.append(gi.global_transform * v)
	elif gi is MultiMeshInstance3D:
		var mm_mesh := (gi as MultiMeshInstance3D).multimesh.mesh
		var mv: PackedVector3Array = mm_mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for it: Transform3D in gi.get_meta("instance_transforms", []):
			for v in mv:
				pts.append(gi.global_transform * (it * v))
	var hits := 0
	for p in pts:
		if absf(p.x) < 2.3 + margin and p.z > -2.5 - margin and p.z < 5.5 + margin:
			hits += 1
	return hits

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
		var inside0 := absf(v.x) < 2.3 and v.z > -2.5 and v.z < 5.5
		for sgn: float in [-1.0, 1.0]:
			var p := v + Vector3(cos(h), 0.0, sin(h)) * (sgn * 0.08 * uv[i].x)
			if (absf(p.x) < 2.3 and p.z > -2.5 and p.z < 5.5 and not inside0) or (absf(p.x) < 1.6 and p.z > -2.2 and p.z < 2.2) \
					or (absf(p.x) < 0.85 and p.z >= 2.2 and p.z < 7.5):
				hits += 1
	return hits

func _check_motion(scene: Node, specs: Array) -> void:
	for spec: Array in specs:   # [node path, shader file ("" = scripted parent), margin in metres]
		var gi := scene.get_node_or_null(NodePath(String(spec[0]))) as GeometryInstance3D
		_check(gi != null, "animated scenery %s exists" % spec[0])
		if gi == null:
			continue
		if String(spec[1]) != "":
			var mesh: Mesh = (gi as MeshInstance3D).mesh if gi is MeshInstance3D else (gi as MultiMeshInstance3D).multimesh.mesh
			var mat := mesh.surface_get_material(0) as ShaderMaterial
			_check(mat != null and mat.shader != null and mat.shader.resource_path.ends_with(String(spec[1])),
					"%s is animated by %s (vertex shader, no script)" % [spec[0], spec[1]])
		if String(spec[1]) == "env_swing.gdshader" and gi is MeshInstance3D:
			var sh := _swing_into_lane(gi as MeshInstance3D)
			_check(sh == 0, "%s: the widest swing carries nothing into the play volume / lane (%d vertices)" % [spec[0], sh])
			continue
		var hits := _in_play_volume(gi, float(spec[2]))
		_check(hits == 0, "%s stays out of the play volume incl. %.1f m of motion (%d points inside)" % [spec[0], float(spec[2]), hits])

func _initialize() -> void:
	if not ResourceLoader.exists(SCENE):
		print("SKIP harbor scene missing: " + SCENE)
		quit(0)
		return
	var packed := load(SCENE) as PackedScene
	_check(packed != null, "Harbor.tscn loads")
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
			# water contract: the collider is exactly the visible deck (no invisible floor over the sea) and the
			# root declares the water level + deck rectangle for gameplay
			_check(box.size.x < 20.0 and box.size.z < 20.0, "deck collider is the visible deck only (%.2f x %.2f)" % [box.size.x, box.size.z])
			_check(scene.has_meta("water_y") and scene.has_meta("deck_rect"), "root has water_y / deck_rect metadata")
			if scene.has_meta("water_y") and scene.has_meta("deck_rect"):
				var wy: float = scene.get_meta("water_y")
				var dr: Rect2 = scene.get_meta("deck_rect")
				_check(wy < -0.5 and wy > -2.5, "water_y below the deck (%.2f)" % wy)
				_check(absf(dr.position.x - (c2.x - box.size.x * 0.5)) < 0.01 and absf(dr.position.y - (c2.z - box.size.z * 0.5)) < 0.01
						and absf(dr.size.x - box.size.x) < 0.01 and absf(dr.size.y - box.size.z) < 0.01, "deck_rect matches the collider")

	# --- play lane v2: triangle-level check of every visible mesh
	var tri_total := 0
	var lane_hits := {}
	var tall_hits := {}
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
	_check(lane_hits.is_empty(), "no visible geometry inside the play lane (offenders: %s)" % str(lane_hits))
	_check(tall_hits.is_empty(), "foreground props beside the cannon lane stay below y = 1.3 (offenders: %s)" % str(tall_hits))
	_check(instances <= 150, "environment mesh instances within budget (%d <= 150)" % instances)
	_check(tri_total <= 200000, "environment triangles within budget (%d <= 200000)" % tri_total)
	print("INFO visible mesh instances=%d triangles=%d" % [instances, tri_total])

	# --- background motion: lanterns sway, sailboats / buoys float, gulls flap (all vertex shaders)
	_check_motion(scene, [["Scenery/Swing", "env_swing.gdshader", 0.2], ["Scenery/Floaters", "env_float.gdshader", 9.0],
			["Scenery/GullA/GullA", "env_flap.gdshader", 4.5], ["Scenery/GullB/GullB", "env_flap.gdshader", 7.0],
			["Scenery/FishingBoat/Boat", "", 0.5]])
	var glow_m := scene.get_node_or_null(^"Scenery/Glow") as MultiMeshInstance3D
	_check(glow_m != null and glow_m.multimesh.use_custom_data, "glow sprites carry sway data (they follow their lantern)")

	# --- harbor content (concept 02): the pieces the layout promises must be in the scene
	for path: String in ["Scenery/Deck", "Scenery/Props", "Scenery/Foliage", "Scenery/Ocean", "Scenery/Far", "Scenery/Clouds",
			"Scenery/FishingBoat/Boat", "Scenery/GullA/GullA", "Scenery/GullB/GullB", "Scenery/Glow"]:
		_check(scene.get_node_or_null(NodePath(path)) is GeometryInstance3D, "has %s" % path)
	var glow := scene.get_node_or_null(^"Scenery/Glow") as MultiMeshInstance3D
	_check(glow != null and glow.multimesh != null and glow.multimesh.instance_count >= 8,
			"neon sign + lantern glow sprites present (%d)" % (glow.multimesh.instance_count if glow != null and glow.multimesh != null else 0))
	var boat := scene.get_node_or_null(^"Scenery/FishingBoat") as Node3D
	_check(boat != null and boat.get_script() != null, "fishing boat bobs (script attached)")
	_check(scene.get_node_or_null(^"Scenery/GullA") != null and (scene.get_node(^"Scenery/GullA") as Node).get_script() != null, "seagull circles (script attached)")
	var scripted := 0
	for n in nodes:
		if (n as Node).get_script() != null:
			scripted += 1
	_check(scripted <= 6, "only a handful of scripted decoration nodes (%d)" % scripted)

	# --- preview scene: contract camera + dummies, for screenshots only
	if ResourceLoader.exists(PREVIEW):
		var pv := (load(PREVIEW) as PackedScene).instantiate()
		root.add_child(pv)
		await process_frame
		var cams := pv.find_children("*", "Camera3D", true, false)
		_check(cams.size() == 1, "HarborPreview has exactly one Camera3D")
		if cams.size() == 1:
			var cam := cams[0] as Camera3D
			_check(cam.global_position.distance_to(Vector3(0, 2.25, 6.6)) < 0.01 and absf(cam.fov - 46.0) < 0.01, "preview camera = contract camera")
		pv.queue_free()
	else:
		_check(false, "HarborPreview.tscn exists")

	# --- data/worlds.json (ui agent) points the harbor world at this scene
	if FileAccess.file_exists(WORLDS):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(WORLDS))
		var found := ""
		if parsed is Dictionary:
			for w: Variant in (parsed as Dictionary).get("worlds", []):
				if w is Dictionary and str((w as Dictionary).get("id", "")) == "harbor":
					found = str((w as Dictionary).get("environment_scene", ""))
		_check(found == SCENE, "data/worlds.json harbor.environment_scene == %s (got '%s')" % [SCENE, found])
	else:
		print("SKIP data/worlds.json missing")

	scene.queue_free()
	print("RESULT %s (%d failed)" % ["PASS" if _fail == 0 else "FAIL", _fail])
	quit(1 if _fail > 0 else 0)
