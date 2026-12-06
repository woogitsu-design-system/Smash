class_name LevelLoader
## Reads `data/levels/level_XX.json`, validates it against the product catalogue and
## produces an immutable LevelDefinition. Invalid data never reaches the scene.
##
## Which levels exist (single source for gameplay, UI, tests and tools):
##  * `data/levels/index.json` (written by `tools/gameplay/layout_tool.py build`) lists every campaign
##    level: `{"schema_version": 1, "levels": [{"id": 1, "file": "level_01.json", "world": "boardwalk"}, ...]}`.
##  * File names: `level_%02d.json` - at least two digits, so 1-60 keep their names and 100 / 1000 become
##    `level_100.json` / `level_1000.json`. The index is authoritative; the name rule is the fallback.
##  * Lab / fixture levels have ids >= LAB_ID_MIN (9000). They are never in the index and never shipped:
##    they are looked up by file name in `data/levels/` (scratch levels written into a sandbox) and then in
##    `tests/gameplay/levels/` (test fixtures in the repo).

const LEVEL_DIR := "res://data/levels"
const LEGACY_LEVEL_DIR := "res://data"
const FIXTURE_DIR := "res://tests/gameplay/levels"
const INDEX_PATH := "res://data/levels/index.json"
const LAB_ID_MIN := 9000

static var _index: Dictionary = {}       ## id -> {"file": String, "world": String}
static var _index_ids: Array[int] = []
static var _index_loaded: bool = false


static func is_lab_id(level_id: int) -> bool:
	return level_id >= LAB_ID_MIN


static func file_name(level_id: int) -> String:
	return "level_%02d.json" % level_id


## Forget the cached index (tests / tools that rewrite it).
static func reload_index() -> void:
	_index_loaded = false


static func _ensure_index() -> void:
	if _index_loaded:
		return
	_index_loaded = true
	_index = {}
	_index_ids = []
	if FileAccess.file_exists(INDEX_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(INDEX_PATH))
		if parsed is Dictionary and (parsed as Dictionary).get("levels", null) is Array:
			for e: Variant in (parsed as Dictionary)["levels"]:
				if e is Dictionary and int((e as Dictionary).get("id", 0)) > 0:
					var id := int((e as Dictionary)["id"])
					_index[id] = {"file": str((e as Dictionary).get("file", file_name(id))), "world": str((e as Dictionary).get("world", ""))}
	if _index.is_empty():
		# no index (old checkout, stripped test project): scan the folder
		for id in scan_level_dir():
			if not is_lab_id(id):
				_index[id] = {"file": file_name(id), "world": ""}
	for id: int in _index:
		_index_ids.append(id)
	_index_ids.sort()


## Ids of the `level_<n>.json` files that are really in `data/levels/` (numeric order, lab ids included).
static func scan_level_dir() -> Array[int]:
	var out: Array[int] = []
	for f in DirAccess.get_files_at(LEVEL_DIR):
		if f.begins_with("level_") and f.ends_with(".json"):
			var num := f.substr(6, f.length() - 11)
			if num.is_valid_int() and int(num) > 0:
				out.append(int(num))
	out.sort()
	return out


## Campaign level ids in ascending order (never lab ids).
static func level_ids() -> Array[int]:
	_ensure_index()
	return _index_ids.duplicate()


## Ids for a test / tool run: `args` = [] -> every campaign level; [first] -> that level; [first, last] ->
## the existing levels in that range (campaign levels from the index, lab levels by file).
static func ids_from_args(args: PackedStringArray) -> Array[int]:
	if args.is_empty() or not args[0].is_valid_int():
		return level_ids()
	var first := int(args[0])
	var last := int(args[1]) if args.size() > 1 and args[1].is_valid_int() else first
	var out: Array[int] = []
	if last - first > 20000:
		return out
	for id in range(first, last + 1):
		if level_exists(id):
			out.append(id)
	return out


static func max_level_id() -> int:
	_ensure_index()
	return 0 if _index_ids.is_empty() else _index_ids[_index_ids.size() - 1]


## World id of a campaign level according to the index ("" when unknown).
static func world_of(level_id: int) -> String:
	_ensure_index()
	return str((_index.get(level_id, {}) as Dictionary).get("world", ""))


static func level_path(level_id: int) -> String:
	_ensure_index()
	if _index.has(level_id):
		return "%s/%s" % [LEVEL_DIR, _index[level_id]["file"]]
	var p := "%s/%s" % [LEVEL_DIR, file_name(level_id)]
	if FileAccess.file_exists(p):
		return p
	if is_lab_id(level_id):
		var fixture := "%s/%s" % [FIXTURE_DIR, file_name(level_id)]
		if FileAccess.file_exists(fixture):
			return fixture
		return p
	var legacy := "%s/%s" % [LEGACY_LEVEL_DIR, file_name(level_id)]
	if FileAccess.file_exists(legacy):
		return legacy
	return p


## True when the level can be loaded. Indexed levels answer without touching the file system.
static func level_exists(level_id: int) -> bool:
	_ensure_index()
	if _index.has(level_id):
		return true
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
		if platform.has("turn_step_degrees"):
			var step: Variant = platform["turn_step_degrees"]
			if (step is float or step is int) and (step == 45 or step == 90):
				lv.turn_step_degrees = int(step)
			else:
				errors.append("platform.turn_step_degrees must be 45 or 90")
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
	if lv.goal_type == "lower_height":
		var ly: Variant = g.get("line_y", null)
		if ly is float or ly is int:
			lv.goal_line_y = float(ly)
		else:
			errors.append("goal.line_y (a number) is required for lower_height")
	elif g.has("line_y"):
		errors.append("goal.line_y is only used by lower_height")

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

	# --- level-granted special balls (optional) ---
	if d.has("ball_sequence"):
		_read_ball_sequence(d["ball_sequence"], lv, errors)

	# --- products ---
	var list: Variant = d.get("products", null)
	if not (list is Array) or (list as Array).is_empty():
		errors.append("products missing or empty")
		list = []
	var seen := {}
	var top := lv.platform_top_y
	var low_items := PackedStringArray()   ## lower_height: counting items that start with their top at or below the rope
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
		var item_top := it.position.y + _half_height(dims, it.rotation_degrees)
		top = maxf(top, item_top)
		# goal filtering
		if it.protected:
			it.counts_for_goal = false
		elif it.counts_for_goal:
			it.counts_for_goal = _matches_goal(lv, profile)
		if lv.goal_type == "lower_height" and it.counts_for_goal and item_top <= lv.goal_line_y:
			low_items.append(it.id)
		lv.items.append(it)
	lv.tower_top_y = top
	if lv.goal_type == "lower_height" and g.has("line_y"):
		if not (lv.goal_line_y > lv.platform_top_y + 0.05 and lv.goal_line_y < lv.tower_top_y):
			errors.append("goal.line_y %.3f must be above the table top + 0.05 (%.3f) and below the top of the layout (%.3f)" % [
				lv.goal_line_y, lv.platform_top_y + 0.05, lv.tower_top_y])
		elif not low_items.is_empty():
			errors.append("lower_height: counting item(s) %s already start below goal.line_y %.3f" % [", ".join(low_items), lv.goal_line_y])

	var counting := lv.counting_item_count()
	if g.has("percent") and lv.goal_type == "remove_percent":
		lv.goal_required = int(ceil(counting * clampf(float(g["percent"]), 0.0, 100.0) / 100.0))
	elif lv.goal_type == "lower_height" and not g.has("required"):
		lv.goal_required = counting   # default: every counting item below the rope
	else:
		lv.goal_required = int(g.get("required", 0))
	if lv.goal_required <= 0:
		errors.append("goal.required must be > 0")
	elif lv.goal_required > counting:
		errors.append("goal.required (%d) exceeds the number of counting items (%d)" % [lv.goal_required, counting])

	if errors.is_empty():
		return {"ok": true, "level": lv, "errors": errors}
	return {"ok": false, "level": null, "errors": errors}


## `ball_sequence`: free special balls handed out by the level for fixed shots.
##   object form (canonical, written by the layout tool): {"3": "heavy", "5": "burst"} - key = shot number, 1-based
##   list form: ["normal", "normal", "heavy"] - entry i is shot i + 1; "normal" / "" / null = ordinary ball
## Shot numbers are absolute (1 = the first shot of the attempt) and must be <= base_shots, so workshop bonus
## shots (always appended after the base shots) never shift the sequence. Variants: ProjectileFactory.VARIANTS.
static func _read_ball_sequence(raw: Variant, lv: LevelDefinition, errors: PackedStringArray) -> void:
	var pairs: Array = []   # [shot_number, variant]
	if raw is Dictionary:
		for k: Variant in raw:
			if not str(k).is_valid_int():
				errors.append("ball_sequence: key '%s' is not a shot number" % str(k))
				continue
			pairs.append([int(str(k)), (raw as Dictionary)[k]])
	elif raw is Array:
		for i in (raw as Array).size():
			pairs.append([i + 1, (raw as Array)[i]])
	else:
		errors.append("ball_sequence must be an object {shot: variant} or a list of variants")
		return
	for pair: Array in pairs:
		var shot: int = pair[0]
		var variant := "" if pair[1] == null else str(pair[1])
		if variant == "" or variant == "normal":
			continue
		if not (pair[1] is String) or not ProjectileFactory.VARIANTS.has(variant):
			errors.append("ball_sequence: unknown ball '%s' for shot %d" % [variant, shot])
			continue
		if shot < 1 or (lv.base_shots > 0 and shot > lv.base_shots):
			errors.append("ball_sequence: shot %d is outside 1..base_shots (%d)" % [shot, lv.base_shots])
			continue
		lv.ball_sequence[shot] = variant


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
		"lower_height":
			return true   # every unprotected item (`counts_for_goal: false` marks supports)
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
