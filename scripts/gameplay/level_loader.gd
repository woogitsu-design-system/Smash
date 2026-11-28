class_name LevelLoader
## Reads `data/levels/level_XX.json`, validates it against the product catalogue and
## produces an immutable LevelDefinition. Invalid data never reaches the scene.

const LEVEL_DIR := "res://data/levels"
const LEGACY_LEVEL_DIR := "res://data"


static func level_path(level_id: int) -> String:
	var p := "%s/level_%02d.json" % [LEVEL_DIR, level_id]
	if FileAccess.file_exists(p):
		return p
	var legacy := "%s/level_%02d.json" % [LEGACY_LEVEL_DIR, level_id]
	if FileAccess.file_exists(legacy):
		return legacy
	return p


static func level_exists(level_id: int) -> bool:
	return FileAccess.file_exists(level_path(level_id))


## Returns {ok: bool, level: LevelDefinition|null, errors: PackedStringArray}
static func load_level(level_id: int, catalog: ProductCatalog) -> Dictionary:
	return load_path(level_path(level_id), catalog)


static func load_path(path: String, catalog: ProductCatalog) -> Dictionary:
	var errors := PackedStringArray()
	if not FileAccess.file_exists(path):
		errors.append("level file missing: %s" % path)
		return {"ok": false, "level": null, "errors": errors}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not (parsed is Dictionary):
		errors.append("level file is not a JSON object: %s" % path)
		return {"ok": false, "level": null, "errors": errors}
	var res := from_dict(parsed as Dictionary, catalog)
	if res["level"] != null:
		(res["level"] as LevelDefinition).source_path = path
	return res


static func from_dict(d: Dictionary, catalog: ProductCatalog) -> Dictionary:
	var errors := PackedStringArray()
	var lv := LevelDefinition.new()
	lv.id = int(d.get("id", 0))
	if lv.id <= 0:
		errors.append("id must be a positive integer")
	lv.world = str(d.get("world", "boardwalk"))
	lv.title = str(d.get("title", ""))
	var platform: Variant = d.get("platform", {})
	if platform is Dictionary:
		lv.platform_radius = float((platform as Dictionary).get("radius", Arena.PLATFORM_RADIUS))
		lv.platform_top_y = float((platform as Dictionary).get("top_y", Arena.PLATFORM_TOP_Y))
	if lv.platform_radius <= 0.1:
		errors.append("platform.radius too small")

	# --- goal ---
	var goal: Variant = d.get("goal", null)
	if not (goal is Dictionary):
		errors.append("goal missing")
		goal = {}
	var g := goal as Dictionary
	lv.goal_type = str(g.get("type", "remove_count"))
	if lv.goal_type not in LevelDefinition.GOAL_TYPES:
		errors.append("unknown goal type '%s'" % lv.goal_type)
	for t: Variant in _as_array(g.get("tags", [])):
		lv.goal_tags.append(str(t))
	if g.has("tag"):
		lv.goal_tags.append(str(g["tag"]))
	for t: Variant in _as_array(g.get("product_ids", [])):
		lv.goal_product_ids.append(str(t))

	# --- shots / stars ---
	lv.base_shots = int(d.get("base_shots", 0))
	if lv.base_shots <= 0:
		errors.append("base_shots must be > 0")
	var stars: Variant = d.get("stars", {})
	if not (stars is Dictionary):
		errors.append("stars missing")
		stars = {}
	lv.three_star_max_shots = int((stars as Dictionary).get("three_star_max_shots", 0))
	lv.two_star_max_shots = int((stars as Dictionary).get("two_star_max_shots", 0))
	if lv.three_star_max_shots < 1:
		errors.append("three_star_max_shots must be >= 1")
	if lv.two_star_max_shots < lv.three_star_max_shots:
		errors.append("two_star_max_shots must be >= three_star_max_shots")
	if lv.base_shots > 0 and lv.two_star_max_shots > lv.base_shots:
		errors.append("two_star_max_shots must be <= base_shots")

	# --- products ---
	var list: Variant = d.get("products", null)
	if not (list is Array) or (list as Array).is_empty():
		errors.append("products missing or empty")
		list = []
	var seen := {}
	var top := lv.platform_top_y
	for raw: Variant in list:
		if not (raw is Dictionary):
			errors.append("product entry is not an object")
			continue
		var r := raw as Dictionary
		var it := LevelDefinition.LevelItem.new()
		it.id = str(r.get("id", ""))
		if it.id.is_empty():
			errors.append("product entry without id")
			continue
		if seen.has(it.id):
			errors.append("duplicate item id '%s'" % it.id)
			continue
		seen[it.id] = true
		it.product_id = str(r.get("product_id", ""))
		if catalog == null or not catalog.has(it.product_id):
			errors.append("%s: unknown product_id '%s'" % [it.id, it.product_id])
			continue
		var pos: Variant = r.get("position", null)
		if not _is_vec3(pos):
			errors.append("%s: position must be [x, y, z] numbers" % it.id)
			continue
		it.position = Vector3(float(pos[0]), float(pos[1]), float(pos[2]))
		var rot: Variant = r.get("rotation_degrees", [0, 0, 0])
		if not _is_vec3(rot):
			errors.append("%s: rotation_degrees must be [x, y, z] numbers" % it.id)
			continue
		it.rotation_degrees = Vector3(float(rot[0]), float(rot[1]), float(rot[2]))
		it.counts_for_goal = bool(r.get("counts_for_goal", true))
		it.protected = bool(r.get("protected", false))
		it.break_impulse_scale = clampf(float(r.get("break_impulse_scale", 1.0)), 0.05, 20.0)
		it.cracked = bool(r.get("cracked", false))
		if it.position.y < lv.platform_top_y - 0.01:
			errors.append("%s: placed below the platform top" % it.id)
		var profile := catalog.get_profile(it.product_id)
		var dims: Vector3 = profile["dimensions"]
		top = maxf(top, it.position.y + _half_height(dims, it.rotation_degrees))
		# goal filtering
		if it.protected:
			it.counts_for_goal = false
		elif it.counts_for_goal:
			it.counts_for_goal = _matches_goal(lv, profile)
		lv.items.append(it)
	lv.tower_top_y = top

	var counting := lv.counting_item_count()
	if g.has("percent") and lv.goal_type == "remove_percent":
		lv.goal_required = int(ceil(counting * clampf(float(g["percent"]), 0.0, 100.0) / 100.0))
	else:
		lv.goal_required = int(g.get("required", 0))
	if lv.goal_required <= 0:
		errors.append("goal.required must be > 0")
	elif lv.goal_required > counting:
		errors.append("goal.required (%d) exceeds the number of counting items (%d)" % [lv.goal_required, counting])

	if errors.is_empty():
		return {"ok": true, "level": lv, "errors": errors}
	return {"ok": false, "level": null, "errors": errors}


static func _matches_goal(lv: LevelDefinition, profile: Dictionary) -> bool:
	match lv.goal_type:
		"remove_tagged":
			if not lv.goal_product_ids.is_empty() and not lv.goal_product_ids.has(str(profile["id"])):
				return false
			var tags: Array = profile["tags"]
			for t in lv.goal_tags:
				if not tags.has(t):
					return false
			return not (lv.goal_product_ids.is_empty() and lv.goal_tags.is_empty())
		"break_ice":
			if not lv.goal_product_ids.is_empty():
				return lv.goal_product_ids.has(str(profile["id"]))
			return str(profile["material"]) == "ice"
	return true


## Half extent along world Y of a box of `dims` rotated by Euler degrees (YXZ, like Node3D).
static func _half_height(dims: Vector3, rot_deg: Vector3) -> float:
	var b := Basis.from_euler(Vector3(deg_to_rad(rot_deg.x), deg_to_rad(rot_deg.y), deg_to_rad(rot_deg.z)))
	return 0.5 * (absf(b.x.y) * dims.x + absf(b.y.y) * dims.y + absf(b.z.y) * dims.z)


static func _is_vec3(v: Variant) -> bool:
	if not (v is Array) or (v as Array).size() != 3:
		return false
	for c: Variant in v:
		if not (c is float or c is int):
			return false
	return true


static func _as_array(v: Variant) -> Array:
	return v if v is Array else []
