extends SceneTree
## Product catalogue test (headless, no rendering):
##   godot --headless --path . -s res://tests/products/test_catalog.gd
## Checks data/products.json (schema v2) and, for every product, its visual scene (Intact / Damaged, AABB vs the
## collider dimensions, triangle budget, shared material) and its debris scene (3-8 pieces, <= 300 tris each).
## Hero products must be built; any other product without a visual scene prints SKIP.

const CATALOG := "res://data/products.json"
const MAT_STEM := "res://assets/products/product_material"
const HERO: PackedStringArray = ["cola_glass", "soda_blue", "chips_tube", "cookie_pack", "jam_red", "jam_blue",
		"cereal_box", "milk_carton", "ice_beam"]
const DEVKIT: PackedStringArray = ["cola_glass", "orange_bottle", "soda_blue", "soda_lime", "jam_red", "jam_orange",
		"chips_tube", "cookie_pack", "cereal_box", "milk_carton", "cracker_box", "shipping_box", "ice_beam", "wood_crate"]
const KEYS: PackedStringArray = ["id", "visual_scene", "dimensions", "collider", "material", "mass", "friction", "bounce",
		"break_impulse", "damage_mode", "debris_scene", "tint", "tags"]
const COLLIDERS: PackedStringArray = ["box", "cylinder", "capsule", "sphere"]
const MATERIALS: PackedStringArray = ["cardboard", "plastic", "glass", "metal", "ice", "wood", "rubber", "special"]
const MODES: PackedStringArray = ["shatter", "dent", "crumble", "none"]
const TOL := 0.01            # contract: mesh fits the declared dimensions +-1 cm
const TRIS_MIN := 500
const TRIS_MAX := 2000
const DEBRIS_TRIS_MAX := 300

var _fails := 0
var _passes := 0
var _skips := 0


func _initialize() -> void:
	_run()
	await process_frame
	_check_ice_slab_appearance()
	print("\nproducts catalogue: %d passed, %d failed, %d skipped" % [_passes, _fails, _skips])
	quit(1 if _fails > 0 else 0)


func _ok(cond: bool, what: String) -> bool:
	if cond:
		_passes += 1
	else:
		_fails += 1
		print("FAIL " + what)
	return cond


func _run() -> void:
	if not _ok(FileAccess.file_exists(CATALOG), "products.json exists"):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(CATALOG))
	if not _ok(parsed is Dictionary, "products.json parses to a dictionary"):
		return
	var data: Dictionary = parsed
	_ok(int(data.get("schema_version", 0)) == 2, "schema_version == 2")
	var products: Array = data.get("products", [])
	_ok(products.size() >= 16, "at least 16 products (got %d)" % products.size())
	var seen := {}
	for p: Dictionary in products:
		var id := str(p.get("id", "?"))
		_ok(not seen.has(id), "%s: unique id" % id)
		seen[id] = true
	for id in DEVKIT:
		_ok(seen.has(id), "DevKit id present: " + id)
	print("PASS catalogue header (%d products)" % products.size())
	for p: Dictionary in products:
		_check_product(p)


func _check_ice_slab_appearance() -> void:
	var before := _fails
	var catalog := ProductCatalog.load_default()
	var loaded := LevelLoader.from_dict({
		"id": 9112,
		"goal": {"type": "break_ice", "required": 1},
		"base_shots": 2,
		"stars": {"three_star_max_shots": 1, "two_star_max_shots": 2},
		"products": [
			{"id": "p04", "product_id": "ice_slab", "position": [-0.45, 0.9, 0.0]},
			{"id": "p05", "product_id": "ice_slab", "position": [0.45, 0.9, 0.0], "cracked": true},
		],
	}, catalog)
	if not _ok(loaded["ok"], "ice_slab: appearance level loads (%s)" % [loaded["errors"]]):
		return

	var holder := Node3D.new()
	root.add_child(holder)
	var level: LevelDefinition = loaded["level"]
	var slabs := TowerBuilder.build(level, catalog, holder)
	if not _ok(slabs.size() == 2, "ice_slab: both authored slabs spawn"):
		holder.free()
		return
	for i in slabs.size():
		var slab := slabs[i]
		var cracked := i == 1
		var label := "ice_slab %s at spawn" % slab.item_id
		_ok(slab.is_damaged == cracked, label + ": matches authored damage state")
		var intact := slab.visual.get_node_or_null("Intact") as Node3D
		var damaged := slab.visual.get_node_or_null("Damaged") as Node3D
		if _ok(intact != null and damaged != null, label + ": has both visual branches"):
			_ok(intact.is_visible_in_tree() == (not cracked), label + ": Intact visibility")
			_ok(damaged.is_visible_in_tree() == cracked, label + ": Damaged visibility")
	holder.free()
	if _fails == before:
		print("PASS ice_slab authored appearance (fresh p04 and cracked p05)")


func _check_product(p: Dictionary) -> void:
	var id := str(p.get("id", "?"))
	var before := _fails
	for k in KEYS:
		_ok(p.has(k), "%s: has key '%s'" % [id, k])
	if _fails > before:
		return
	var dims_a: Array = p["dimensions"]
	_ok(dims_a.size() == 3, "%s: dimensions has 3 numbers" % id)
	var dims := Vector3(dims_a[0], dims_a[1], dims_a[2])
	_ok(dims.x > 0.02 and dims.y > 0.02 and dims.z > 0.02, "%s: dimensions positive" % id)
	_ok(COLLIDERS.has(str(p["collider"])), "%s: collider type '%s'" % [id, p["collider"]])
	_ok(MATERIALS.has(str(p["material"])), "%s: material '%s'" % [id, p["material"]])
	_ok(MODES.has(str(p["damage_mode"])), "%s: damage_mode '%s'" % [id, p["damage_mode"]])
	_ok(float(p["mass"]) > 0.0, "%s: mass > 0" % id)
	_ok(Color.html_is_valid(str(p["tint"])), "%s: tint is a colour" % id)
	_ok(p["tags"] is Array and not (p["tags"] as Array).is_empty(), "%s: has tags" % id)
	if str(p["collider"]) == "cylinder" or str(p["collider"]) == "capsule":
		_ok(p.has("collider_radius") and p.has("collider_height"), "%s: cylinder has radius/height" % id)
		if p.has("collider_radius") and p.has("collider_height"):
			_ok(absf(float(p["collider_radius"]) * 2.0 - dims.x) < 0.002 and absf(float(p["collider_height"]) - dims.y) < 0.002,
					"%s: cylinder radius/height match dimensions" % id)
	if str(p["damage_mode"]) == "none":
		_ok(p["break_impulse"] == null, "%s: unbreakable has null break_impulse" % id)
	else:
		_ok(p["break_impulse"] != null and float(p["break_impulse"]) > 0.0, "%s: break_impulse > 0" % id)

	# ---- visual scene ----
	var vis := str(p["visual_scene"])
	_ok(vis == "res://scenes/products/visual/%s.tscn" % id, "%s: visual_scene path convention" % id)
	if not ResourceLoader.exists(vis):
		if HERO.has(id):
			_ok(false, "%s: hero product visual scene missing (%s)" % [id, vis])
		else:
			_skips += 1
			print("SKIP %s: visual scene not built yet" % id)
		return
	var packed := load(vis) as PackedScene
	if not _ok(packed != null, "%s: visual scene loads" % id):
		return
	var root := packed.instantiate()
	if not _ok(root is Node3D, "%s: visual root is Node3D" % id):
		root.free()
		return
	_ok(root.get_script() == null, "%s: visual root has no script" % id)
	_ok(_count_physics(root) == 0, "%s: visual scene has no physics nodes" % id)
	_ok((root as Node3D).transform.is_equal_approx(Transform3D.IDENTITY), "%s: root at collider centre (identity)" % id)
	var intact := root.get_node_or_null("Intact") as Node3D
	var tris_i := 0
	if _ok(intact != null, "%s: has Intact (Node3D)" % id):
		_ok(intact.visible, "%s: Intact is visible" % id)
		var bb := _aabb(intact, (root as Node3D))
		var ext_err := (bb.size - dims).abs()
		var off := bb.get_center().abs()
		_ok(maxf(ext_err.x, maxf(ext_err.y, ext_err.z)) <= TOL,
				"%s: Intact AABB %s matches dimensions %s (+-1 cm)" % [id, bb.size, dims])
		_ok(maxf(off.x, maxf(off.y, off.z)) <= TOL, "%s: Intact centred on the collider (offset %s)" % [id, off])
		tris_i = _tris(intact)
		_ok(tris_i >= TRIS_MIN and tris_i <= TRIS_MAX, "%s: Intact triangles %d in [%d, %d]" % [id, tris_i, TRIS_MIN, TRIS_MAX])
		_check_meshes(intact, id + " Intact")
	var damaged := root.get_node_or_null("Damaged") as Node3D
	var tris_d := 0
	if damaged != null:
		_ok(not damaged.visible, "%s: Damaged starts hidden" % id)
		var bd := _aabb(damaged, (root as Node3D))
		var half := dims * 0.5 + Vector3(TOL, TOL, TOL)
		_ok(bd.position.x >= -half.x and bd.position.y >= -half.y and bd.position.z >= -half.z
				and bd.end.x <= half.x and bd.end.y <= half.y and bd.end.z <= half.z,
				"%s: Damaged stays inside the collider (+1 cm): %s" % [id, bd])
		_ok(bd.size.x >= dims.x * 0.7 and bd.size.y >= dims.y * 0.7 and bd.size.z >= dims.z * 0.7,
				"%s: Damaged still fills the collider" % id)
		tris_d = _tris(damaged)
		_ok(tris_d >= 100 and tris_d <= TRIS_MAX, "%s: Damaged triangles %d <= %d" % [id, tris_d, TRIS_MAX])
		_check_meshes(damaged, id + " Damaged")
	elif str(p["damage_mode"]) == "dent":
		_ok(false, "%s: damage_mode 'dent' needs a Damaged node" % id)
	root.free()

	# ---- debris scene ----
	var n_pieces := 0
	if p["debris_scene"] != null:
		var deb := str(p["debris_scene"])
		_ok(deb == "res://scenes/products/debris/%s_debris.tscn" % id, "%s: debris_scene path convention" % id)
		if _ok(ResourceLoader.exists(deb), "%s: debris scene exists" % id):
			var droot := (load(deb) as PackedScene).instantiate()
			_ok(droot is Node3D, "%s: debris root is Node3D" % id)
			var reach := dims * 0.5 + Vector3(0.06, 0.06, 0.06)
			for c in droot.get_children():
				if not _ok(c is MeshInstance3D, "%s: debris child %s is MeshInstance3D" % [id, c.name]):
					continue
				n_pieces += 1
				var mi := c as MeshInstance3D
				var t := _tris(mi)
				_ok(t >= 4 and t <= DEBRIS_TRIS_MAX, "%s: debris piece %s has %d tris (<= %d)" % [id, mi.name, t, DEBRIS_TRIS_MAX])
				var pos := mi.position.abs()
				_ok(pos.x <= reach.x and pos.y <= reach.y and pos.z <= reach.z,
						"%s: debris piece %s starts inside the product (%s)" % [id, mi.name, mi.position])
				var a := mi.get_aabb()
				_ok(a.get_center().length() < 0.02, "%s: debris piece %s mesh is centred on its node" % [id, mi.name])
				_check_meshes(mi, "%s debris %s" % [id, mi.name])
			_ok(n_pieces >= 3 and n_pieces <= 8, "%s: debris has %d pieces (3-8)" % [id, n_pieces])
			droot.free()
	elif str(p["damage_mode"]) == "shatter" or str(p["damage_mode"]) == "crumble":
		_ok(false, "%s: '%s' products need a debris scene" % [id, p["damage_mode"]])
	if _fails == before:
		print("PASS %s  (intact %d tris, damaged %d tris, debris %d pieces)" % [id, tris_i, tris_d, n_pieces])


func _mesh_instances(n: Node, out: Array[MeshInstance3D]) -> void:
	if n is MeshInstance3D:
		out.append(n as MeshInstance3D)
	for c in n.get_children():
		_mesh_instances(c, out)


func _rel_xform(n: Node3D, root: Node3D) -> Transform3D:
	var x := Transform3D.IDENTITY
	var cur: Node = n
	while cur != null and cur != root:
		if cur is Node3D:
			x = (cur as Node3D).transform * x
		cur = cur.get_parent()
	return x


func _aabb(n: Node3D, root: Node3D) -> AABB:
	var list: Array[MeshInstance3D] = []
	_mesh_instances(n, list)
	var out := AABB()
	var first := true
	for mi in list:
		if mi.mesh == null:
			continue
		var a := _rel_xform(mi, root) * mi.mesh.get_aabb()
		out = a if first else out.merge(a)
		first = false
	return out


func _tris(n: Node3D) -> int:
	var list: Array[MeshInstance3D] = []
	_mesh_instances(n, list)
	var total := 0
	for mi in list:
		var m := mi.mesh as ArrayMesh
		if m == null:
			continue
		for s in m.get_surface_count():
			var il := m.surface_get_array_index_len(s)
			total += (il if il > 0 else m.surface_get_array_len(s)) / 3
	return total


func _check_meshes(n: Node3D, label: String) -> void:
	var list: Array[MeshInstance3D] = []
	_mesh_instances(n, list)
	_ok(not list.is_empty(), "%s: has a mesh" % label)
	for mi in list:
		var m := mi.mesh as ArrayMesh
		if not _ok(m != null, "%s: mesh is an ArrayMesh" % label):
			continue
		_ok(m.get_surface_count() == 1, "%s: one surface = one draw call (got %d)" % [label, m.get_surface_count()])
		for s in m.get_surface_count():
			var fmt := m.surface_get_format(s)
			_ok((fmt & Mesh.ARRAY_FORMAT_NORMAL) != 0 and (fmt & Mesh.ARRAY_FORMAT_TEX_UV) != 0,
					"%s: surface has normals + UVs" % label)
			var mat := mi.get_active_material(s)
			_ok(_shared_material(mat), "%s: uses the shared product material" % label)


func _shared_material(mat: Material) -> bool:
	if not mat is ShaderMaterial:
		return false
	var suffix := mat.resource_path.trim_prefix(MAT_STEM).trim_suffix(".tres")
	if mat.resource_path != MAT_STEM + suffix + ".tres":
		return false
	if not suffix.is_empty():
		var number := suffix.trim_prefix("_").to_int()
		if number < 2 or suffix != "_%d" % number:
			return false
	for kind: String in ["albedo", "mask"]:
		var tex := (mat as ShaderMaterial).get_shader_parameter(kind + "_tex") as Texture2D
		if tex == null or tex.resource_path != "res://assets/products/products_" + kind + suffix + ".res":
			return false
	return true


func _count_physics(n: Node) -> int:
	var c := 1 if (n is CollisionObject3D or n is CollisionShape3D) else 0
	for ch in n.get_children():
		c += _count_physics(ch)
	return c
