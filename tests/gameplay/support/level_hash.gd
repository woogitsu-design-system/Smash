extends RefCounted
## Content hash of "everything a recorded solution of one level depends on" - the incremental-validation key
## and the physics-freeze guard (docs/research/levels_1000.md, 4.5).
##
##   hash(level) = sha256( level part | products part | physics part ) -> first 16 hex digits
##
##   level part     the level file without the cosmetic keys `title`, `design`, `layout_status`
##                  (poses, goal, shots, star thresholds, ball_sequence, world ...)
##   products part  for every product id the level uses: the physics / goal keys of its data/products.json entry
##                  (PRODUCT_KEYS). Adding a product, or editing one the level does not use, changes nothing.
##   physics part   shared by all levels, see physics_parts():
##                    projectile  data/projectile.json (ball, variants, aim limits, launch)
##                    project     physics/3d/*, physics/jolt_physics_3d/* and the tick rate of project.godot
##                    cannon      launch pivot, barrel length, launch speed, gravity as a lite Gameplay really uses them
##                    platform    collision shapes of the toy table that is really in the scene
##                    engine      Godot version (Jolt is deterministic per build only)
##                    code        the gameplay scripts that decide a simulation (CODE_FILES)
##
## Stepped turntable levels also hash gameplay.gd, which carries the surviving products between shots.
## `lower_height` levels also hash gameplay.gd and height_goal.gd, which judge the rope at each verdict.
## Fixed tables exclude gameplay.gd (it changes for UI / flow reasons all the time). Other exclusions are the Jolt build inside the
## engine binary beyond its version string, and the CPU family (cross-machine determinism is a separate question).
##
## There is exactly ONE implementation (this file). Python tools never recompute a hash: the solver writes it into
## `solution_XX.json`, `merge_solutions.py` copies it, `tools/gameplay/level_hashes.gd` prints / stamps it.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const SOLUTIONS := "res://tests/gameplay/solutions.json"
const PRODUCTS_PATH := "res://data/products.json"
const PROJECTILE_PATH := "res://data/projectile.json"
const LEVEL_SKIP: Array[String] = ["title", "design", "layout_status"]
const PRODUCT_KEYS: Array[String] = ["dimensions", "collider", "collider_radius", "collider_height", "material", "mass",
	"friction", "bounce", "break_impulse", "damage_mode", "tags"]
const CODE_FILES: Array[String] = [
	"res://scripts/gameplay/product_body.gd", "res://scripts/gameplay/projectile.gd",
	"res://scripts/gameplay/projectile_factory.gd", "res://scripts/gameplay/tower_builder.gd",
	"res://scripts/gameplay/ballistics.gd", "res://scripts/gameplay/aim_controller.gd",
	"res://scripts/gameplay/goal_tracker.gd", "res://scripts/gameplay/game_flow.gd",
	"res://scripts/gameplay/destruction_service.gd",
]

var tree: SceneTree
var _products: Dictionary = {}       ## product id -> canonical text of its physics keys
var _physics: Dictionary = {}        ## part name -> short hash / text
var _physics_text: String = ""


func _init(p_tree: SceneTree) -> void:
	tree = p_tree
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PRODUCTS_PATH))
	if parsed is Dictionary:
		for p: Variant in (parsed as Dictionary).get("products", []):
			if p is Dictionary:
				var keep := {}
				for k in PRODUCT_KEYS:
					keep[k] = (p as Dictionary).get(k, null)
				_products[str((p as Dictionary).get("id", ""))] = canonical(keep)


## Deterministic text of a JSON value: sorted keys, every number as %.6f.
static func canonical(v: Variant) -> String:
	if v is Dictionary:
		var keys: Array = (v as Dictionary).keys()
		var names := PackedStringArray()
		for k: Variant in keys:
			names.append(str(k))
		names.sort()
		var by_name := {}
		for k: Variant in keys:
			by_name[str(k)] = (v as Dictionary)[k]
		var parts := PackedStringArray()
		for n in names:
			parts.append("%s:%s" % [JSON.stringify(n), canonical(by_name[n])])
		return "{" + ",".join(parts) + "}"
	if v is Array:
		var parts := PackedStringArray()
		for e: Variant in v:
			parts.append(canonical(e))
		return "[" + ",".join(parts) + "]"
	if v is float or v is int:
		return "%.6f" % float(v)
	if v is bool:
		return "true" if v else "false"
	if v == null:
		return "null"
	return JSON.stringify(str(v))


static func short(text: String) -> String:
	return text.sha256_text().substr(0, 16)


## 0.1 mm grid, and never "-0.0000" (the sign of a rounded zero must not leak into a hash).
static func _num(x: float) -> String:
	return "%.4f" % (snappedf(x, 0.0001) + 0.0)


static func _vec(v: Vector3) -> String:
	return "%s,%s,%s" % [_num(v.x), _num(v.y), _num(v.z)]


## Must be awaited once before level_hash(): builds one lite Gameplay to measure the real launch geometry.
func prepare() -> void:
	if not _physics.is_empty():
		return
	var parts := {}
	parts["projectile"] = short(canonical(JSON.parse_string(FileAccess.get_file_as_string(PROJECTILE_PATH))))
	var settings := PackedStringArray()
	for prop: Dictionary in ProjectSettings.get_property_list():
		var n := str(prop["name"])
		if n.begins_with("physics/3d/") or n.begins_with("physics/jolt_physics_3d/") or n == "physics/common/physics_ticks_per_second":
			settings.append("%s=%s" % [n, var_to_str(ProjectSettings.get_setting(n))])
	settings.sort()
	parts["project"] = short("\n".join(settings))
	var info := Engine.get_version_info()
	parts["engine"] = "%d.%d.%d.%s" % [info["major"], info["minor"], info["patch"], info["status"]]
	var code := PackedStringArray()
	for path in CODE_FILES:
		code.append(path.get_file() + "=" + FileAccess.get_file_as_string(path).replace("\r", "").sha256_text())
	parts["code"] = short("\n".join(code))
	parts["cannon"] = "?"
	parts["platform"] = "?"
	var ids := LevelLoader.level_ids()
	if not ids.is_empty():
		var s := LevelSim.new(tree).create(ids[0])
		await tree.physics_frame
		var g := s.game
		if not g.load_failed:
			parts["cannon"] = "pivot %s barrel %s speed %s gravity %s" % [_vec(g.aim.pivot), _num(g.aim.barrel_length), _num(g.aim.speed), _num(g.gravity)]
			var shapes := PackedStringArray()
			_collect_shapes(g.platform, shapes)
			shapes.sort()
			parts["platform"] = short("\n".join(shapes))
		s.free_sim()
	_physics = parts
	var names: Array = parts.keys()
	names.sort()
	var lines := PackedStringArray()
	for n: String in names:
		lines.append("%s=%s" % [n, parts[n]])
	_physics_text = "\n".join(lines)


func _collect_shapes(node: Node, out: PackedStringArray) -> void:
	if node is CollisionShape3D and (node as CollisionShape3D).shape != null and not (node as CollisionShape3D).disabled:
		var cs := node as CollisionShape3D
		var sh := cs.shape
		var dims := ""
		if sh is BoxShape3D:
			dims = _vec((sh as BoxShape3D).size)
		elif sh is CylinderShape3D:
			dims = "%s,%s" % [_num((sh as CylinderShape3D).radius), _num((sh as CylinderShape3D).height)]
		elif sh is SphereShape3D:
			dims = _num((sh as SphereShape3D).radius)
		elif sh is CapsuleShape3D:
			dims = "%s,%s" % [_num((sh as CapsuleShape3D).radius), _num((sh as CapsuleShape3D).height)]
		elif sh is ConvexPolygonShape3D:
			dims = short(var_to_str((sh as ConvexPolygonShape3D).points))
		elif sh is ConcavePolygonShape3D:
			dims = short(var_to_str((sh as ConcavePolygonShape3D).get_faces()))
		var xf := cs.global_transform
		out.append("%s %s @ %s / %s %s %s" % [sh.get_class(), dims, _vec(xf.origin), _vec(xf.basis.x), _vec(xf.basis.y), _vec(xf.basis.z)])
	var pb := node as PhysicsBody3D
	if pb != null and pb.physics_material_override != null:
		out.append("material %s %s" % [_num(pb.physics_material_override.friction), _num(pb.physics_material_override.bounce)])
	for c in node.get_children():
		_collect_shapes(c, out)


## {"hash": short hash of the physics part, "parts": {name: value}} - stored once at the top of solutions.json
## so a mismatch report can say which part moved.
func physics_parts() -> Dictionary:
	return {"hash": short(_physics_text), "parts": _physics.duplicate()}


## "" when the level file is missing / unreadable.
func level_hash(level_id: int) -> String:
	var path := LevelLoader.level_path(level_id)
	if not FileAccess.file_exists(path):
		return ""
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not (parsed is Dictionary):
		return ""
	var d := (parsed as Dictionary).duplicate()
	for k in LEVEL_SKIP:
		d.erase(k)
	var used := {}
	for it: Variant in d.get("products", []):
		if it is Dictionary:
			used[str((it as Dictionary).get("product_id", ""))] = true
	var ids: Array = used.keys()
	ids.sort()
	var prod := PackedStringArray()
	for id: String in ids:
		prod.append("%s=%s" % [id, _products.get(id, "missing")])
	var physics_text := _physics_text
	if d.get("platform", {}).has("turn_step_degrees"):
		var flow_code := FileAccess.get_file_as_string("res://scripts/gameplay/gameplay.gd")
		physics_text += "\nturntable=" + short(flow_code.replace("\r", ""))
	var goal: Variant = d.get("goal", {})
	if goal is Dictionary and str((goal as Dictionary).get("type", "")) == "lower_height":
		var goal_code := FileAccess.get_file_as_string("res://scripts/gameplay/gameplay.gd") + "\n" + \
			FileAccess.get_file_as_string("res://scripts/gameplay/height_goal.gd")
		physics_text += "\nlower_height=" + short(goal_code.replace("\r", ""))
	return short("%s\n--\n%s\n--\n%s" % [canonical(d), "\n".join(prod), physics_text])


## Recorded solutions: {level id (int) -> entry Dictionary}, plus the header under the key "__header".
static func load_solutions(path: String = SOLUTIONS) -> Dictionary:
	var out := {}
	if not FileAccess.file_exists(path):
		return out
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not (parsed is Dictionary):
		return out
	out["__header"] = {"physics": (parsed as Dictionary).get("physics", {})}
	for e: Variant in (parsed as Dictionary).get("solutions", []):
		if e is Dictionary and (e as Dictionary).has("level"):
			out[int((e as Dictionary)["level"])] = e
	return out


## Which physics parts differ from the header recorded in solutions.json (for a readable mismatch report).
func changed_physics_parts(solutions: Dictionary) -> PackedStringArray:
	var out := PackedStringArray()
	var header: Dictionary = (solutions.get("__header", {}) as Dictionary).get("physics", {})
	var old: Dictionary = header.get("parts", {})
	for n: String in _physics:
		if str(old.get(n, "")) != str(_physics[n]):
			out.append(n)
	return out
