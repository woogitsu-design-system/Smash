class_name SaveRepository
extends RefCounted
## Versioned JSON player save with atomic writes, a ".bak" backup, schema migration and
## corrupt-file recovery (main file → backup → fresh defaults).

const SCHEMA_VERSION := 2
const DEFAULT_PATH := "user://save.json"
const MAX_ATTEMPT_HISTORY := 24

## Result of the last load_data():
## "ok" | "created" (no save yet) | "migrated" | "recovered_backup" | "recovered_defaults"
var last_status: String = ""
## Settings block found in a schema-v1 save (settings now live in Settings' own file).
var legacy_settings: Dictionary = {}
var path: String = DEFAULT_PATH
var initial_coins: int = 250
## Number of successful writes (diagnostics / tests).
var write_count: int = 0

func _init(save_path: String = DEFAULT_PATH, start_coins: int = 250) -> void:
	path = save_path
	initial_coins = maxi(0, start_coins)

func backup_path() -> String:
	return path + JsonStore.BAK_SUFFIX

static func default_data(start_coins: int = 250) -> Dictionary:
	return {
		"schema_version": SCHEMA_VERSION,
		"coins": maxi(0, start_coins),
		"highest_unlocked_level": 1,
		"levels": {},
		"upgrades": {"power": 0, "ammo": 0},
		"inventory": {"boosters": {}, "skins": ["default"]},
		"equipped_skin": "default",
		"chests_claimed": 0,
		"daily": {"last_claim_day": -1, "streak": 0, "max_seen_day": -1},
		"attempts": [],
		"updated_at": 0,
	}

func load_data() -> Dictionary:
	legacy_settings = {}
	var main := JsonStore.read(path)
	if main.ok:
		var loaded := _accept(main.data)
		if not loaded.is_empty():
			return loaded
	var main_missing: bool = main.error == "missing"
	if not main_missing:
		# Keep the unreadable file for diagnostics instead of silently destroying it.
		DirAccess.copy_absolute(path, path + ".corrupt")
	var backup := JsonStore.read(backup_path())
	if backup.ok:
		var from_backup := _accept(backup.data)
		if not from_backup.is_empty():
			last_status = "recovered_backup"
			push_warning("SaveRepository: main save unusable (%s), restored from backup" % main.error)
			JsonStore.write_atomic(path, from_backup, false)
			return from_backup
	if main_missing:
		last_status = "created"
	else:
		last_status = "recovered_defaults"
		push_warning("SaveRepository: save and backup unusable, starting from defaults")
	return default_data(initial_coins)

func save_data(data: Dictionary) -> bool:
	var out := data.duplicate(true)
	out["schema_version"] = SCHEMA_VERSION
	var ok := JsonStore.write_atomic(path, out, true)
	if ok:
		write_count += 1
	else:
		push_error("SaveRepository: failed to write %s" % path)
	return ok

## Validates + migrates a parsed dictionary. Returns {} when it is not a usable save.
func _accept(raw: Dictionary) -> Dictionary:
	if not raw.has("schema_version") or not raw.has("coins"):
		return {}
	var version := int(raw.get("schema_version", 0))
	if version < 1 or version > SCHEMA_VERSION:
		# 0 / negative = garbage; newer than we know = refuse rather than destroy data we don't understand.
		return {}
	var data := raw.duplicate(true)
	var migrated := false
	while version < SCHEMA_VERSION:
		match version:
			1:
				data = _migrate_v1_to_v2(data)
		version += 1
		migrated = true
	data = sanitize(data, initial_coins)
	last_status = "migrated" if migrated else "ok"
	return data

## v1 (DevKit save_example.json): settings inside the save, flat/empty inventory, no chests / daily /
## attempt history.
func _migrate_v1_to_v2(v1: Dictionary) -> Dictionary:
	var data := v1.duplicate(true)
	var settings: Variant = data.get("settings", {})
	if typeof(settings) == TYPE_DICTIONARY:
		legacy_settings = (settings as Dictionary).duplicate(true)
	data.erase("settings")
	var old_inv: Variant = data.get("inventory", {})
	var boosters := {}
	var skins: Array = ["default"]
	if typeof(old_inv) == TYPE_DICTIONARY:
		var inv: Dictionary = old_inv
		if typeof(inv.get("boosters")) == TYPE_DICTIONARY:
			boosters = inv["boosters"]
		if typeof(inv.get("skins")) == TYPE_ARRAY:
			skins = inv["skins"]
		for key: Variant in inv:
			# v1 allowed a flat { "heavy": 2 } inventory.
			if typeof(inv[key]) in [TYPE_INT, TYPE_FLOAT] and str(key) not in ["boosters", "skins"]:
				boosters[str(key)] = int(inv[key])
	data["inventory"] = {"boosters": boosters, "skins": skins}
	data["chests_claimed"] = 0
	data["daily"] = {"last_claim_day": -1, "streak": 0, "max_seen_day": -1}
	data["attempts"] = []
	data["schema_version"] = 2
	return data

## Forces every field into a valid shape/range. Unknown keys are dropped, bad values replaced.
static func sanitize(data: Dictionary, start_coins: int = 250) -> Dictionary:
	var out := default_data(start_coins)
	out["coins"] = maxi(0, _to_int(data.get("coins"), start_coins))
	var levels := {}
	var raw_levels: Variant = data.get("levels", {})
	var highest_completed := 0
	if typeof(raw_levels) == TYPE_DICTIONARY:
		for key: Variant in raw_levels:
			var id := _to_int(key, 0)
			var entry: Variant = (raw_levels as Dictionary)[key]
			if id < 1 or typeof(entry) != TYPE_DICTIONARY:
				continue
			var e: Dictionary = entry
			var stars := clampi(_to_int(e.get("best_stars"), 0), 0, 3)
			var completed := bool(e.get("completed", false)) or stars > 0
			if completed and stars == 0:
				stars = 1
			levels[str(id)] = {"best_stars": stars, "completed": completed,
				"best_shots": maxi(0, _to_int(e.get("best_shots"), 0))}
			if completed:
				highest_completed = maxi(highest_completed, id)
	out["levels"] = levels
	out["highest_unlocked_level"] = maxi(1, maxi(_to_int(data.get("highest_unlocked_level"), 1), highest_completed + 1))
	var up: Variant = data.get("upgrades", {})
	if typeof(up) == TYPE_DICTIONARY:
		out["upgrades"] = {"power": maxi(0, _to_int((up as Dictionary).get("power"), 0)),
			"ammo": maxi(0, _to_int((up as Dictionary).get("ammo"), 0))}
	var inv: Variant = data.get("inventory", {})
	var boosters := {}
	var skins: Array = ["default"]
	if typeof(inv) == TYPE_DICTIONARY:
		var raw_b: Variant = (inv as Dictionary).get("boosters", {})
		if typeof(raw_b) == TYPE_DICTIONARY:
			for key: Variant in raw_b:
				var n := maxi(0, _to_int((raw_b as Dictionary)[key], 0))
				if n > 0:
					boosters[str(key)] = n
		var raw_s: Variant = (inv as Dictionary).get("skins", [])
		if typeof(raw_s) == TYPE_ARRAY:
			for s: Variant in raw_s:
				if typeof(s) == TYPE_STRING and not skins.has(s):
					skins.append(s)
	out["inventory"] = {"boosters": boosters, "skins": skins}
	var equipped := str(data.get("equipped_skin", "default"))
	out["equipped_skin"] = equipped if not equipped.is_empty() else "default"
	out["chests_claimed"] = maxi(0, _to_int(data.get("chests_claimed"), 0))
	var daily: Variant = data.get("daily", {})
	if typeof(daily) == TYPE_DICTIONARY:
		var d: Dictionary = daily
		out["daily"] = {"last_claim_day": maxi(-1, _to_int(d.get("last_claim_day"), -1)),
			"streak": maxi(0, _to_int(d.get("streak"), 0)),
			"max_seen_day": maxi(-1, _to_int(d.get("max_seen_day"), -1))}
	var attempts: Array = []
	var raw_a: Variant = data.get("attempts", [])
	if typeof(raw_a) == TYPE_ARRAY:
		for a: Variant in raw_a:
			if typeof(a) == TYPE_DICTIONARY and typeof((a as Dictionary).get("id")) == TYPE_STRING \
					and typeof((a as Dictionary).get("result")) == TYPE_DICTIONARY:
				attempts.append({"id": a["id"], "result": a["result"]})
	while attempts.size() > MAX_ATTEMPT_HISTORY:
		attempts.pop_front()
	out["attempts"] = attempts
	out["updated_at"] = maxi(0, _to_int(data.get("updated_at"), 0))
	return out

static func _to_int(value: Variant, fallback: int) -> int:
	match typeof(value):
		TYPE_INT:
			return value
		TYPE_FLOAT:
			return int(value) if is_finite(value) else fallback
		TYPE_STRING, TYPE_STRING_NAME:
			var s := str(value)
			return int(s) if s.is_valid_int() else fallback
		TYPE_BOOL:
			return 1 if value else 0
	return fallback
