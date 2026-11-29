extends SceneTree
## Contract test for scenes/world/alpine/Alpine.tscn (CONTRACTS.md sections 2, 3, 5, 6, 8). Headless, no rendering.
## Same checks as the boardwalk / harbor tests plus the alpine-specific content (concept 03).
##   tools/sandbox.sh environment run -s res://tests/environment/test_alpine.gd
const SCENE := "res://scenes/world/alpine/Alpine.tscn"
const PREVIEW := "res://scenes/world/alpine/AlpinePreview.tscn"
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
		print("SKIP alpine scene missing: " + SCENE)
		quit(0)
		return
	var packed := load(SCENE) as PackedScene
	_check(packed != null, "Alpine.tscn loads")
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

	# --- background motion: the train (script) and the far canopy lantern (shader)
	_check_motion(scene, [["Scenery/Swing", "env_swing.gdshader", 0.2], ["Scenery/Train/Carriages", "", 0.1]])
	var train := scene.get_node_or_null(^"Scenery/Train") as Node3D
	_check(train != null and train.get_script() != null and train.has_method("offset_now"), "the train is driven by scripts/world/train.gd")
	if train != null and train.get_script() != null:
		# local +X = along the track; it must point away from the camera so the train never comes towards the lane
		_check(train.global_transform.basis.x.z < -0.9, "the train's travel axis points away from the camera")
		var travel: float = train.get("travel")
		var cyc: float = float(train.get("dwell")) + float(train.get("depart")) + float(train.get("away")) + float(train.get("arrive"))
		var sc: GDScript = train.get_script()
		var lo := 1e9; var hi := -1e9; var jump := 0.0; var prev := 0.0
		for i in 1201:
			var o: float = sc.call("offset_at", cyc * i / 1200.0, travel, train.get("dwell"), train.get("depart"), train.get("away"), train.get("arrive"))
			lo = minf(lo, o); hi = maxf(hi, o)
			if i > 0:
				jump = maxf(jump, absf(o - prev))
			prev = o
		_check(lo >= 0.0 and hi <= travel + 0.001 and hi > travel - 0.01, "train loop stays between the platform and the tunnel (%.2f .. %.2f of %.2f m)" % [lo, hi, travel])
		_check(jump < 0.6, "train loop has no jumps (largest step %.2f m per 1/1200 loop)" % jump)
		_check(is_zero_approx(sc.call("offset_at", 0.0, travel, train.get("dwell"), train.get("depart"), train.get("away"), train.get("arrive"))),
				"the train is parked at the platform when a level starts")
		_check(float(train.get("hide_beyond")) < float(train.get_child(0).get_meta("instance_transforms")[0].origin.x) + travel,
				"every carriage is hidden inside the tunnel at the far end")
	_check(scene.get_node_or_null(^"Scenery/Tunnel") is MeshInstance3D, "tunnel portal at the end of the track")
	var glow_m := scene.get_node_or_null(^"Scenery/Glow") as MultiMeshInstance3D
	_check(glow_m != null and glow_m.multimesh.use_custom_data, "glow sprites carry sway data (they follow their lantern)")

	# --- alpine content (concept 03): the pieces the layout promises must be in the scene
	for path: String in ["Scenery/Deck", "Scenery/Props", "Scenery/PropsNs", "Scenery/Foliage", "Scenery/Far", "Scenery/Clouds",
			"Scenery/Flowers", "Scenery/Pines", "Scenery/Glow", "Scenery/Glowpools", "Scenery/Decals"]:
		_check(scene.get_node_or_null(NodePath(path)) is GeometryInstance3D, "has %s" % path)
	var glow := scene.get_node_or_null(^"Scenery/Glow") as MultiMeshInstance3D
	_check(glow != null and glow.multimesh != null and glow.multimesh.instance_count >= 3,
			"lantern + street lamp glow sprites present (%d)" % (glow.multimesh.instance_count if glow != null and glow.multimesh != null else 0))
	var pines := scene.get_node_or_null(^"Scenery/Pines") as MultiMeshInstance3D
	_check(pines != null and pines.multimesh != null and pines.multimesh.instance_count >= 100,
			"pine forest is one MultiMesh (%d instances)" % (pines.multimesh.instance_count if pines != null and pines.multimesh != null else 0))
	var flowers := scene.get_node_or_null(^"Scenery/Flowers") as MultiMeshInstance3D
	_check(flowers != null and flowers.multimesh != null and flowers.multimesh.instance_count >= 200,
			"flowers are one MultiMesh (%d instances)" % (flowers.multimesh.instance_count if flowers != null and flowers.multimesh != null else 0))
	var deck_mi := scene.get_node_or_null(^"Scenery/Deck") as MeshInstance3D
	var deck_mat: ShaderMaterial = null
	if deck_mi != null and deck_mi.mesh != null:
		deck_mat = deck_mi.mesh.surface_get_material(0) as ShaderMaterial
	_check(deck_mat != null and deck_mat.shader != null and deck_mat.shader.resource_path.ends_with("deck_gloss.gdshader"),
			"platform deck uses the polished plank shader")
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
	_check(mats.size() <= 10, "shared materials (%d distinct <= 10)" % mats.size())
	_check(max_tex <= 1024, "textures <= 1024 px (largest %d)" % max_tex)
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
		_check(cams.size() == 1, "AlpinePreview has exactly one Camera3D")
		if cams.size() == 1:
			var cam := cams[0] as Camera3D
			_check(cam.global_position.distance_to(Vector3(0, 2.25, 6.6)) < 0.01 and absf(cam.fov - 46.0) < 0.01, "preview camera = contract camera")
		pv.queue_free()
	else:
		_check(false, "AlpinePreview.tscn exists")

	# --- data/worlds.json (ui agent) points the alpine world at this scene
	if FileAccess.file_exists(WORLDS):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(WORLDS))
		var found := ""
		if parsed is Dictionary:
			for w: Variant in (parsed as Dictionary).get("worlds", []):
				if w is Dictionary and str((w as Dictionary).get("id", "")) == "alpine":
					found = str((w as Dictionary).get("environment_scene", ""))
		_check(found == SCENE, "data/worlds.json alpine.environment_scene == %s (got '%s')" % [SCENE, found])
	else:
		print("SKIP data/worlds.json missing")

	scene.queue_free()
	print("RESULT %s (%d failed)" % ["PASS" if _fail == 0 else "FAIL", _fail])
	quit(1 if _fail > 0 else 0)
