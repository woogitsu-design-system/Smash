class_name ProductCatalog
extends RefCounted
## Loads and normalises `data/products.json` (schema v2; tolerant of the v1 DevKit file).
## Product profiles are plain dictionaries with guaranteed keys (see `_normalise`).

const DEFAULT_PATH := "res://data/products.json"
const MATERIAL_DEFAULTS := {
	"cardboard": {"break_impulse": 1.6, "damage_mode": "dent", "tint": "#d9b98a"},
	"plastic": {"break_impulse": 2.0, "damage_mode": "dent", "tint": "#f39832"},
	"glass": {"break_impulse": 3.2, "damage_mode": "shatter", "tint": "#b9603a"},
	"metal": {"break_impulse": 2.2, "damage_mode": "dent", "tint": "#3b86d9"},
	"ice": {"break_impulse": 4.5, "damage_mode": "crumble", "tint": "#40b6d9"},
	"wood": {"break_impulse": -1.0, "damage_mode": "none", "tint": "#b98552"},
	"rubber": {"break_impulse": -1.0, "damage_mode": "none", "tint": "#e54e42"},
	"special": {"break_impulse": -1.0, "damage_mode": "none", "tint": "#f7c34f"},
}

var products: Dictionary = {}       ## id -> profile Dictionary
var errors: PackedStringArray = []
var source_path: String = ""


static func load_default() -> ProductCatalog:
	var c := ProductCatalog.new()
	c.load_file(DEFAULT_PATH)
	return c


func load_file(path: String) -> bool:
	source_path = path
	products.clear()
	errors.clear()
	if not FileAccess.file_exists(path):
		errors.append("products file missing: %s" % path)
		return false
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not (parsed is Dictionary) or not (parsed as Dictionary).has("products"):
		errors.append("products file is not a valid catalogue: %s" % path)
		return false
	var list: Variant = (parsed as Dictionary)["products"]
	if not (list is Array):
		errors.append("'products' must be an array")
		return false
	for raw: Variant in list:
		if not (raw is Dictionary):
			errors.append("product entry is not an object")
			continue
		var p := _normalise(raw as Dictionary)
		if p.is_empty():
			continue
		products[p["id"]] = p
	return not products.is_empty()


func has(id: String) -> bool:
	return products.has(id)


func get_profile(id: String) -> Dictionary:
	return products.get(id, {})


func _normalise(raw: Dictionary) -> Dictionary:
	var id := str(raw.get("id", ""))
	if id.is_empty():
		errors.append("product without id")
		return {}
	var dims_raw: Variant = raw.get("dimensions", null)
	if not (dims_raw is Array) or (dims_raw as Array).size() != 3:
		errors.append("%s: dimensions must be [x, y, z]" % id)
		return {}
	var dims := Vector3(float(dims_raw[0]), float(dims_raw[1]), float(dims_raw[2]))
	if dims.x <= 0.0 or dims.y <= 0.0 or dims.z <= 0.0:
		errors.append("%s: dimensions must be positive" % id)
		return {}
	var material := str(raw.get("material", "cardboard"))
	var mat_def: Dictionary = MATERIAL_DEFAULTS.get(material, MATERIAL_DEFAULTS["cardboard"])
	var collider := str(raw.get("collider", "box"))
	if collider not in ["box", "cylinder", "capsule", "sphere"]:
		errors.append("%s: unknown collider '%s' (using box)" % [id, collider])
		collider = "box"
	var mass := float(raw.get("mass", 0.3))
	if mass <= 0.0:
		errors.append("%s: mass must be positive" % id)
		mass = 0.3
	# break impulse: explicit number, explicit null (unbreakable) or material default
	var break_impulse: float = float(mat_def["break_impulse"])
	if raw.has("break_impulse"):
		var bi: Variant = raw["break_impulse"]
		break_impulse = -1.0 if bi == null else float(bi)
	var damage_mode := str(mat_def["damage_mode"])
	if raw.has("damage_mode") and raw["damage_mode"] != null:
		damage_mode = str(raw["damage_mode"])
	elif raw.has("damage_profile"):
		match str(raw["damage_profile"]):
			"glass": damage_mode = "shatter"
			"ice": damage_mode = "crumble"
			"wood": damage_mode = "none"
			_: damage_mode = "dent"
	if damage_mode not in ["shatter", "dent", "crumble", "none"]:
		damage_mode = "none"
	if break_impulse <= 0.0:
		damage_mode = "none"
	var tags: Array[String] = []
	var tags_raw: Variant = raw.get("tags", [])
	if tags_raw is Array:
		for t: Variant in tags_raw:
			tags.append(str(t))
	var visual := ""
	if raw.get("visual_scene", null) != null:
		visual = str(raw["visual_scene"])
	elif raw.get("asset", null) != null:
		visual = str(raw["asset"])
	var debris := ""
	if raw.get("debris_scene", null) != null:
		debris = str(raw["debris_scene"])
	var tint := Color(str(mat_def["tint"]))
	if raw.get("tint", null) != null and Color.html_is_valid(str(raw["tint"])):
		tint = Color(str(raw["tint"]))
	return {
		"id": id,
		"dimensions": dims,
		"collider": collider,
		"collider_radius": float(raw.get("collider_radius", minf(dims.x, dims.z) * 0.5)) if raw.get("collider_radius", null) != null else minf(dims.x, dims.z) * 0.5,
		"collider_height": float(raw.get("collider_height", dims.y)) if raw.get("collider_height", null) != null else dims.y,
		"material": material,
		"mass": mass,
		"friction": clampf(float(raw.get("friction", 0.5)), 0.0, 2.0),
		"bounce": clampf(float(raw.get("bounce", 0.05)), 0.0, 1.0),
		"break_impulse": break_impulse,
		"damage_mode": damage_mode,
		"visual_scene": visual,
		"debris_scene": debris,
		"tint": tint,
		"tags": tags,
	}
