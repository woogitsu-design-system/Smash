class_name ProgressionService
extends RefCounted
## Level / star / world progression on top of the save dictionary. Rules (GDD section 4):
## the next level unlocks after clearing the current one, stars never decrease, a world unlocks
## after finishing the previous world.

const DEFAULT_WORLDS_PATH := "res://data/worlds.json"

## Previews / tests only: keep worlds that have no authored level yet (see playable_worlds()).
static var include_unbuilt_worlds: bool = false

var worlds: Array = []      ## Array of world dictionaries (data/worlds.json, without trailing unbuilt worlds)
var max_level: int = 60     ## last level of the last world; recomputed in _init()

func _init(world_list: Array = []) -> void:
	worlds = world_list if not world_list.is_empty() else default_worlds()
	max_level = 1
	for w: Dictionary in worlds:
		max_level = maxi(max_level, last_level(w))

static func default_worlds() -> Array:
	return [
		{"id": "boardwalk", "name_key": "WORLD_BOARDWALK", "levels": [1, 20]},
		{"id": "harbor", "name_key": "WORLD_HARBOR", "levels": [21, 40]},
		{"id": "alpine", "name_key": "WORLD_ALPINE", "levels": [41, 60]},
	]

static func load_worlds(path: String = DEFAULT_WORLDS_PATH) -> Array:
	var res := JsonStore.read(path)
	if res.ok and typeof(res.data.get("worlds")) == TYPE_ARRAY:
		var out: Array = []
		for w: Variant in res.data["worlds"]:
			if typeof(w) == TYPE_DICTIONARY and (w as Dictionary).has("id") \
					and typeof((w as Dictionary).get("levels")) == TYPE_ARRAY and (w["levels"] as Array).size() == 2:
				out.append(w)
		if not out.is_empty():
			return playable_worlds(out)
	push_warning("ProgressionService: cannot read %s, using built-in worlds" % path)
	return default_worlds()

## data/worlds.json may declare worlds whose levels are not authored yet (e.g. candy_works 61-80 before
## level 61 exists). The map, the star totals and the unlock chain only see worlds up to the last one that
## has at least one authored level (LevelLoader / data/levels/index.json), so a declared-but-empty world
## changes nothing for the player and appears by itself with its first level. If no level exists at all
## (stripped test project) every declared world is kept.
static func playable_worlds(all_worlds: Array) -> Array:
	if include_unbuilt_worlds:
		return all_worlds
	var keep := 0
	for i in all_worlds.size():
		var w: Dictionary = all_worlds[i]
		for id in range(first_level(w), last_level(w) + 1):
			if LevelLoader.level_exists(id):
				keep = i + 1
				break
	return all_worlds if keep == 0 else all_worlds.slice(0, keep)

static func first_level(world: Dictionary) -> int:
	return int((world["levels"] as Array)[0])

static func last_level(world: Dictionary) -> int:
	return int((world["levels"] as Array)[1])

func world_ids() -> Array[String]:
	var out: Array[String] = []
	for w: Dictionary in worlds:
		out.append(str(w["id"]))
	return out

func get_world(world_id: String) -> Dictionary:
	for w: Dictionary in worlds:
		if str(w["id"]) == world_id:
			return w
	return {}

func world_index(world_id: String) -> int:
	for i in worlds.size():
		if str((worlds[i] as Dictionary)["id"]) == world_id:
			return i
	return -1

func world_of_level(level_id: int) -> String:
	for w: Dictionary in worlds:
		if level_id >= first_level(w) and level_id <= last_level(w):
			return str(w["id"])
	return ""

func is_valid_level(level_id: int) -> bool:
	return level_id >= 1 and level_id <= max_level

# ---- queries -----------------------------------------------------------------------------------
static func _entry(data: Dictionary, level_id: int) -> Dictionary:
	var levels: Dictionary = data.get("levels", {})
	var e: Variant = levels.get(str(level_id), {})
	return e if typeof(e) == TYPE_DICTIONARY else {}

func best_stars(data: Dictionary, level_id: int) -> int:
	return clampi(int(_entry(data, level_id).get("best_stars", 0)), 0, 3)

func best_shots(data: Dictionary, level_id: int) -> int:
	return maxi(0, int(_entry(data, level_id).get("best_shots", 0)))

func is_completed(data: Dictionary, level_id: int) -> bool:
	return bool(_entry(data, level_id).get("completed", false))

## The stored value is clamped to `max_level` when it is written. If the game later grows (a new world gets
## its first level), a save that had finished the old last level must find the new level open, so a completed
## "highest unlocked" level always unlocks its successor.
func highest_unlocked(data: Dictionary) -> int:
	var h := clampi(int(data.get("highest_unlocked_level", 1)), 1, max_level)
	if h < max_level and is_completed(data, h):
		h += 1
	return h

func is_unlocked(data: Dictionary, level_id: int) -> bool:
	return is_valid_level(level_id) and level_id <= highest_unlocked(data)

func total_stars(data: Dictionary) -> int:
	var total := 0
	var levels: Dictionary = data.get("levels", {})
	for key: Variant in levels:
		var e: Variant = levels[key]
		if typeof(e) == TYPE_DICTIONARY:
			total += clampi(int((e as Dictionary).get("best_stars", 0)), 0, 3)
	return total

func is_world_completed(data: Dictionary, world_id: String) -> bool:
	var w := get_world(world_id)
	if w.is_empty():
		return false
	for id in range(first_level(w), last_level(w) + 1):
		if not is_completed(data, id):
			return false
	return true

func is_world_unlocked(data: Dictionary, world_id: String) -> bool:
	var w := get_world(world_id)
	if w.is_empty():
		return false
	return first_level(w) <= highest_unlocked(data)

## { id, unlocked, completed, first_level, last_level, levels_total, levels_completed, stars,
##   stars_max, current_level (first not-yet-completed unlocked level, 0 if none),
##   unlock_world (id of the world that must be finished first, "" if none) }
func world_progress(data: Dictionary, world_id: String) -> Dictionary:
	var w := get_world(world_id)
	if w.is_empty():
		return {}
	var first := first_level(w)
	var last := last_level(w)
	var done := 0
	var stars := 0
	var current := 0
	for id in range(first, last + 1):
		if is_completed(data, id):
			done += 1
		elif current == 0 and is_unlocked(data, id):
			current = id
		stars += best_stars(data, id)
	var idx := world_index(world_id)
	var prev_world := ""
	if idx > 0:
		prev_world = str((worlds[idx - 1] as Dictionary)["id"])
	return {
		"id": world_id,
		"unlocked": is_world_unlocked(data, world_id),
		"completed": done == last - first + 1,
		"first_level": first, "last_level": last,
		"levels_total": last - first + 1, "levels_completed": done,
		"stars": stars, "stars_max": 3 * (last - first + 1),
		"current_level": current,
		"unlock_world": prev_world,
	}

## The level the big "Play" button should start: first unlocked level that is not completed yet,
## or the last level when everything is done.
func current_level(data: Dictionary) -> int:
	for id in range(1, max_level + 1):
		if not is_completed(data, id):
			return mini(id, highest_unlocked(data))
	return max_level

# ---- mutation ----------------------------------------------------------------------------------
## Records a won attempt in `data` (mutates it). Stars never decrease. Returns
## { previous_best, was_completed, new_stars, best_stars, unlocked_level (0 if nothing new),
##   world_completed ("" or id finished by this clear), world_unlocked ("" or id) }
func apply_win(data: Dictionary, level_id: int, stars: int, shots_used: int) -> Dictionary:
	var s := clampi(stars, 1, 3)
	var previous := best_stars(data, level_id)
	var was_completed := is_completed(data, level_id)
	var best := maxi(previous, s)
	var prev_shots := best_shots(data, level_id)
	var shots := maxi(0, shots_used)
	if prev_shots > 0 and (shots == 0 or prev_shots < shots):
		shots = prev_shots
	var world_id := world_of_level(level_id)
	var world_was_done := is_world_completed(data, world_id)
	var before := highest_unlocked(data)      # before the level is marked completed (see highest_unlocked)
	if typeof(data.get("levels")) != TYPE_DICTIONARY:
		data["levels"] = {}
	(data["levels"] as Dictionary)[str(level_id)] = {"best_stars": best, "completed": true, "best_shots": shots}
	var after := clampi(maxi(before, level_id + 1), 1, max_level)
	data["highest_unlocked_level"] = after
	var world_completed := ""
	var world_unlocked := ""
	if not world_was_done and is_world_completed(data, world_id):
		world_completed = world_id
	if after > before:
		var new_world := world_of_level(after)
		if new_world != world_of_level(before) and new_world != "":
			world_unlocked = new_world
	return {
		"previous_best": previous, "was_completed": was_completed,
		"new_stars": maxi(0, best - previous), "best_stars": best,
		"unlocked_level": after if after > before else 0,
		"world_completed": world_completed, "world_unlocked": world_unlocked,
	}
