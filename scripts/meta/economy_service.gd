class_name EconomyService
extends RefCounted
## Pure reward / price maths driven by data/economy.json (GDD section 5). No state, no I/O
## besides loading the config. All amounts are whole coins and never negative.

const DEFAULT_PATH := "res://data/economy.json"
const UPGRADE_KINDS: Array[String] = ["power", "ammo"]

var config: Dictionary = {}

func _init(cfg: Dictionary = {}) -> void:
	config = cfg if not cfg.is_empty() else default_config()

static func default_config() -> Dictionary:
	return {
		"schema_version": 2,
		"initial_coins": 250,
		"level_reward": {"base": 100, "increment_per_10_levels": 10, "maximum_base": 200,
			"per_new_star": 25, "milestone_interval": 10, "milestone_reward": 150, "repeat_base": 0},
		"upgrades": {
			"power": [
				{"level": 1, "cost": 300, "energy_multiplier": 1.06},
				{"level": 2, "cost": 600, "energy_multiplier": 1.12},
				{"level": 3, "cost": 1000, "energy_multiplier": 1.18},
				{"level": 4, "cost": 1600, "energy_multiplier": 1.24}],
			"ammo": [
				{"level": 1, "cost": 450, "bonus_shots": 1},
				{"level": 2, "cost": 1000, "bonus_shots": 2}]},
		"boosters": [
			{"id": "heavy", "cost": 100, "max_owned": 99},
			{"id": "burst", "cost": 150, "max_owned": 99},
			{"id": "bounce", "cost": 120, "max_owned": 99}],
		"skins": [
			{"id": "default", "cost": 0, "stars_required": 0},
			{"id": "sunset", "cost": 400, "stars_required": 0},
			{"id": "mint", "cost": 0, "stars_required": 25},
			{"id": "ocean", "cost": 900, "stars_required": 0},
			{"id": "festival", "cost": 0, "stars_required": 75},
			{"id": "midnight", "cost": 1800, "stars_required": 0}],
		"star_chest": {"stars_per_chest": 10, "base_reward": 75, "increment_per_chest": 5, "maximum_reward": 150},
		"daily_reward": {"cycle": [20, 30, 40, 50, 60, 80, 150]},
	}

## Loads the JSON config; falls back to the built-in defaults when the file is missing or broken
## (missing sections are filled in from the defaults).
static func load_config(path: String = DEFAULT_PATH) -> Dictionary:
	var defaults := default_config()
	var res := JsonStore.read(path)
	if not res.ok:
		push_warning("EconomyService: cannot read %s (%s), using built-in defaults" % [path, res.error])
		return defaults
	var cfg: Dictionary = res.data
	for key: String in defaults:
		if not cfg.has(key):
			cfg[key] = defaults[key]
	return cfg

func initial_coins() -> int:
	return maxi(0, int(config.get("initial_coins", 250)))

# ---- level rewards ---------------------------------------------------------------------------
func _lr(key: String, fallback: int) -> int:
	var lr: Dictionary = config.get("level_reward", {})
	return int(lr.get(key, fallback))

## First-clear base reward: 100 + 10 * min(floor((L - 1) / 10), 10)  →  100..200.
func base_reward(level_id: int) -> int:
	var level := maxi(1, level_id)
	var base := _lr("base", 100)
	var step := _lr("increment_per_10_levels", 10)
	var maximum := _lr("maximum_base", 200)
	var max_steps := 10
	if step > 0:
		max_steps = maxi(0, (maximum - base) / step)
	return base + step * mini((level - 1) / 10, max_steps)

func star_reward(new_stars: int) -> int:
	return maxi(0, new_stars) * _lr("per_new_star", 25)

func milestone_reward(level_id: int) -> int:
	var interval := _lr("milestone_interval", 10)
	if interval > 0 and level_id > 0 and level_id % interval == 0:
		return _lr("milestone_reward", 150)
	return 0

## Breakdown for one won attempt.
## previous_best: best stars before this attempt; was_completed: level already cleared before.
func level_reward(level_id: int, stars: int, previous_best: int, was_completed: bool) -> Dictionary:
	var s := clampi(stars, 0, 3)
	var prev := clampi(previous_best, 0, 3)
	var base := 0
	var milestone := 0
	if not was_completed:
		base = base_reward(level_id)
		milestone = milestone_reward(level_id)
	else:
		base = maxi(0, _lr("repeat_base", 0))
	var star_coins := star_reward(maxi(0, s - prev))
	return {"base": base, "stars": star_coins, "milestone": milestone, "total": base + star_coins + milestone}

# ---- upgrades ---------------------------------------------------------------------------------
func _tiers(kind: String) -> Array:
	var up: Dictionary = config.get("upgrades", {})
	var tiers: Variant = up.get(kind, [])
	return tiers if typeof(tiers) == TYPE_ARRAY else []

func is_upgrade(kind: String) -> bool:
	return UPGRADE_KINDS.has(kind) and not _tiers(kind).is_empty()

func max_upgrade_level(kind: String) -> int:
	return _tiers(kind).size()

## Cost of buying tier `target_level` (1-based). -1 when the tier does not exist.
func upgrade_cost(kind: String, target_level: int) -> int:
	var tiers := _tiers(kind)
	if target_level < 1 or target_level > tiers.size():
		return -1
	var tier: Dictionary = tiers[target_level - 1]
	return maxi(0, int(tier.get("cost", 0)))

## Energy multiplier of the last bought tier (not summed). Level 0 = 1.0.
func energy_multiplier(power_level: int) -> float:
	var tiers := _tiers("power")
	var lvl := clampi(power_level, 0, tiers.size())
	if lvl == 0:
		return 1.0
	var tier: Dictionary = tiers[lvl - 1]
	return float(tier.get("energy_multiplier", 1.0))

## Total bonus shots of the last bought ammo tier (not summed). Level 0 = 0.
func bonus_shots(ammo_level: int) -> int:
	var tiers := _tiers("ammo")
	var lvl := clampi(ammo_level, 0, tiers.size())
	if lvl == 0:
		return 0
	var tier: Dictionary = tiers[lvl - 1]
	return maxi(0, int(tier.get("bonus_shots", 0)))

# ---- boosters / skins -------------------------------------------------------------------------
func _find(list_key: String, id: String) -> Dictionary:
	var list: Variant = config.get(list_key, [])
	if typeof(list) != TYPE_ARRAY:
		return {}
	for entry: Variant in list:
		if typeof(entry) == TYPE_DICTIONARY and str((entry as Dictionary).get("id", "")) == id:
			return entry
	return {}

func booster_ids() -> Array[String]:
	var out: Array[String] = []
	for entry: Variant in config.get("boosters", []):
		if typeof(entry) == TYPE_DICTIONARY:
			out.append(str((entry as Dictionary).get("id", "")))
	return out

func has_booster(id: String) -> bool:
	return not _find("boosters", id).is_empty()

func booster_cost(id: String) -> int:
	return maxi(0, int(_find("boosters", id).get("cost", 0)))

func booster_max_owned(id: String) -> int:
	return maxi(1, int(_find("boosters", id).get("max_owned", 99)))

func skin_ids() -> Array[String]:
	var out: Array[String] = []
	for entry: Variant in config.get("skins", []):
		if typeof(entry) == TYPE_DICTIONARY:
			out.append(str((entry as Dictionary).get("id", "")))
	if not out.has("default"):
		out.push_front("default")
	return out

func has_skin(id: String) -> bool:
	return id == "default" or not _find("skins", id).is_empty()

func skin_info(id: String) -> Dictionary:
	var info := _find("skins", id)
	return {
		"id": id,
		"cost": maxi(0, int(info.get("cost", 0))),
		"stars_required": maxi(0, int(info.get("stars_required", 0))),
		"swatch": info.get("swatch", []),
	}

# ---- star chests / daily reward ----------------------------------------------------------------
func stars_per_chest() -> int:
	var sc: Dictionary = config.get("star_chest", {})
	return maxi(1, int(sc.get("stars_per_chest", 10)))

## Coins inside the n-th star chest (1-based).
func chest_reward(chest_number: int) -> int:
	var sc: Dictionary = config.get("star_chest", {})
	var base := int(sc.get("base_reward", 75))
	var inc := int(sc.get("increment_per_chest", 5))
	var maximum := int(sc.get("maximum_reward", 150))
	return clampi(base + inc * (maxi(1, chest_number) - 1), 0, maxi(base, maximum))

func daily_cycle() -> Array[int]:
	var dr: Dictionary = config.get("daily_reward", {})
	var out: Array[int] = []
	for v: Variant in dr.get("cycle", []):
		out.append(maxi(0, int(v)))
	if out.is_empty():
		out = [20, 30, 40, 50, 60, 80, 150]
	return out

## Reward for the given 1-based day of the cycle.
func daily_reward(day_in_cycle: int) -> int:
	var cycle := daily_cycle()
	return cycle[clampi(day_in_cycle, 1, cycle.size()) - 1]
