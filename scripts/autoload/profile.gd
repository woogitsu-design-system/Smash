extends Node
## Player profile: save + economy + progression + inventory + bonuses (autoload "Profile").
## Thin orchestration over the services in scripts/meta/. Every mutating call applies the whole
## transaction to the in-memory save and writes it atomically in ONE file write (progress and
## balance always land together). UI and gameplay only read state / call these methods.
##
## Tests create their own instance: `ProfileScript.new()` + `setup(temp_path)` (never added to the
## tree, so the real user://save.json is not touched).

signal coins_changed(coins: int)
signal reward_committed(result: Dictionary)
signal purchase_committed(upgrade: String, new_level: int)
## v2 additions
signal boosters_changed(counts: Dictionary)
signal skin_changed(skin_id: String)
signal chest_claimed(result: Dictionary)
signal daily_claimed(result: Dictionary)
signal profile_loaded(status: String)
signal save_failed

const BOOSTER_IDS: Array[String] = ["heavy", "burst", "bounce"]

var repository: SaveRepository
var economy: EconomyService
var progression: ProgressionService
var inventory: InventoryService
var bonus: BonusService

## Unix seconds in local time. Replace in tests for a deterministic clock.
var clock: Callable = _system_local_unix

var _data: Dictionary = {}
var _ready_done: bool = false
var _dirty: bool = false          ## an earlier write failed; retried on the next change / app pause

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not _ready_done:
		var path := OS.get_environment("SNACK_SAVE_PATH")
		setup(path if not path.is_empty() else SaveRepository.DEFAULT_PATH)
	var settings := get_node_or_null("/root/Settings")
	if settings != null and not repository.legacy_settings.is_empty() and settings.has_method("import_legacy"):
		settings.call("import_legacy", repository.legacy_settings)

func _notification(what: int) -> void:
	match what:
		NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_APPLICATION_FOCUS_OUT, \
		NOTIFICATION_WM_GO_BACK_REQUEST:
			flush()

## (Re)initialises the profile from the given files. Safe to call again (tests, "reload save").
func setup(save_path: String = SaveRepository.DEFAULT_PATH, economy_path: String = EconomyService.DEFAULT_PATH,
		worlds_path: String = ProgressionService.DEFAULT_WORLDS_PATH) -> String:
	economy = EconomyService.new(EconomyService.load_config(economy_path))
	progression = ProgressionService.new(ProgressionService.load_worlds(worlds_path))
	inventory = InventoryService.new(economy)
	bonus = BonusService.new(economy)
	repository = SaveRepository.new(save_path, economy.initial_coins())
	_data = repository.load_data()
	_clamp_to_config()
	if OS.has_feature("campaign_preview"):
		_data["highest_unlocked_level"] = progression.max_level
	_ready_done = true
	_dirty = false
	if repository.last_status != "ok":
		# Persist freshly created / migrated / recovered data right away.
		_persist()
	profile_loaded.emit(repository.last_status)
	return repository.last_status

func _clamp_to_config() -> void:
	var up: Dictionary = _data.get("upgrades", {})
	for kind: String in EconomyService.UPGRADE_KINDS:
		up[kind] = clampi(int(up.get(kind, 0)), 0, economy.max_upgrade_level(kind))
	_data["upgrades"] = up
	_data["highest_unlocked_level"] = clampi(int(_data.get("highest_unlocked_level", 1)), 1, progression.max_level)

func _system_local_unix() -> float:
	var bias_minutes := int(Time.get_time_zone_from_system().get("bias", 0))
	return Time.get_unix_time_from_system() + bias_minutes * 60.0

func _now() -> float:
	return float(clock.call())

func _persist() -> bool:
	_data["updated_at"] = int(Time.get_unix_time_from_system())
	var ok := repository.save_data(_data)
	_dirty = not ok
	if not ok:
		save_failed.emit()
	return ok

## Writes pending changes if an earlier write failed (called on app pause / close).
func flush() -> bool:
	if _ready_done and _dirty:
		return _persist()
	return true

## Read-only deep copy of the raw save (debug / tests).
func get_save_snapshot() -> Dictionary:
	return _data.duplicate(true)

func get_load_status() -> String:
	return repository.last_status if repository != null else ""

# ---- balance / upgrades ------------------------------------------------------------------------
func get_coins() -> int:
	return maxi(0, int(_data.get("coins", 0)))

func get_power_level() -> int:
	return inventory.upgrade_level(_data, "power")

func get_ammo_level() -> int:
	return inventory.upgrade_level(_data, "ammo")

## Energy multiplier of the last bought power tier (1.0 if none). Velocity mult = sqrt(this).
func get_energy_multiplier() -> float:
	return economy.energy_multiplier(get_power_level())

func get_bonus_shots() -> int:
	return economy.bonus_shots(get_ammo_level())

func get_upgrade_level(upgrade: String) -> int:
	return inventory.upgrade_level(_data, upgrade)

## { level, max_level, is_max, cost (next tier, 0 at max), affordable,
##   value (current effect), next_value (effect after buying; = value at max) }
func get_upgrade_info(upgrade: String) -> Dictionary:
	var level := inventory.upgrade_level(_data, upgrade)
	var max_level := economy.max_upgrade_level(upgrade)
	var is_max := level >= max_level
	var cost := 0 if is_max else economy.upgrade_cost(upgrade, level + 1)
	var value: Variant = 0
	var next_value: Variant = 0
	if upgrade == "power":
		value = economy.energy_multiplier(level)
		next_value = economy.energy_multiplier(mini(level + 1, max_level))
	else:
		value = economy.bonus_shots(level)
		next_value = economy.bonus_shots(mini(level + 1, max_level))
	return {"level": level, "max_level": max_level, "is_max": is_max, "cost": cost,
		"affordable": not is_max and get_coins() >= cost, "value": value, "next_value": next_value}

## Upgrades: "power" | "ammo". Returns {ok: bool, reason: String ("insufficient"|"max"|"unknown"|""), level, cost,
## missing, balance}
func buy_upgrade(upgrade: String) -> Dictionary:
	var res := inventory.buy_upgrade(_data, upgrade)
	if res.ok:
		_persist()
		coins_changed.emit(get_coins())
		purchase_committed.emit(upgrade, int(res.level))
	return res

# ---- progression -------------------------------------------------------------------------------
func get_best_stars(level_id: int) -> int:
	return progression.best_stars(_data, level_id)

func get_best_shots(level_id: int) -> int:
	return progression.best_shots(_data, level_id)

func is_level_completed(level_id: int) -> bool:
	return progression.is_completed(_data, level_id)

func is_level_unlocked(level_id: int) -> bool:
	return progression.is_unlocked(_data, level_id)

func get_highest_unlocked_level() -> int:
	return progression.highest_unlocked(_data)

## Level the "Play" button starts (first unlocked, not yet completed level).
func get_current_level() -> int:
	return progression.current_level(_data)

func get_max_level() -> int:
	return progression.max_level

func get_total_stars() -> int:
	return progression.total_stars(_data)

func get_worlds() -> Array:
	return progression.worlds

func get_world_of_level(level_id: int) -> String:
	return progression.world_of_level(level_id)

func get_world_progress(world_id: String) -> Dictionary:
	return progression.world_progress(_data, world_id)

func is_world_unlocked(world_id: String) -> bool:
	return progression.is_world_unlocked(_data, world_id)

## Commit a won attempt. Idempotent per attempt_id: calling twice returns the same
## breakdown and never pays twice. Progress and balance are saved together in one write.
## Returns:
## { ok, attempt_id, level_id, stars, shots_used, previous_best, first_clear: bool, new_stars,
##   coins: { base, stars, milestone, total }, balance, unlocked_level (level_id + 1, or level_id
##   when it was the last level), next_level (0 = none), highest_unlocked_level, total_stars,
##   chests_claimable, world_completed ("" | id), world_unlocked ("" | id) }
func commit_level_result(attempt_id: String, level_id: int, stars: int, shots_used: int) -> Dictionary:
	if not attempt_id.is_empty():
		for a: Dictionary in _data.get("attempts", []):
			if a.get("id") == attempt_id:
				return (a["result"] as Dictionary).duplicate(true)
	if not progression.is_valid_level(level_id) or stars < 1:
		# Not a win we can record: pay nothing, change nothing.
		return {"ok": false, "attempt_id": attempt_id, "level_id": level_id, "stars": clampi(stars, 0, 3),
			"shots_used": shots_used, "previous_best": get_best_stars(level_id), "first_clear": false, "new_stars": 0,
			"coins": {"base": 0, "stars": 0, "milestone": 0, "total": 0}, "balance": get_coins(),
			"unlocked_level": get_highest_unlocked_level(), "next_level": 0,
			"highest_unlocked_level": get_highest_unlocked_level(), "total_stars": get_total_stars(),
			"chests_claimable": get_claimable_chests(), "world_completed": "", "world_unlocked": ""}
	var s := clampi(stars, 1, 3)
	var work := _data.duplicate(true)
	var previous_best := progression.best_stars(work, level_id)
	var was_completed := progression.is_completed(work, level_id)
	var coins := economy.level_reward(level_id, s, previous_best, was_completed)
	var applied := progression.apply_win(work, level_id, s, shots_used)
	var balance := maxi(0, int(work.get("coins", 0))) + int(coins.total)
	work["coins"] = balance
	var total_stars := progression.total_stars(work)
	var next_level := level_id + 1 if level_id < progression.max_level else 0
	var result := {
		"ok": true, "attempt_id": attempt_id,
		"level_id": level_id, "stars": s, "shots_used": maxi(0, shots_used),
		"previous_best": previous_best, "first_clear": not was_completed, "new_stars": int(applied.new_stars),
		"coins": coins, "balance": balance,
		"unlocked_level": next_level if next_level > 0 else level_id,
		"next_level": next_level,
		"highest_unlocked_level": progression.highest_unlocked(work),
		"total_stars": total_stars,
		"chests_claimable": bonus.claimable_chests(work, total_stars),
		"world_completed": applied.world_completed, "world_unlocked": applied.world_unlocked,
	}
	if not attempt_id.is_empty():
		var attempts: Array = work.get("attempts", [])
		attempts.append({"id": attempt_id, "result": result.duplicate(true)})
		while attempts.size() > SaveRepository.MAX_ATTEMPT_HISTORY:
			attempts.pop_front()
		work["attempts"] = attempts
	_data = work
	_persist()
	if int(coins.total) != 0:
		coins_changed.emit(balance)
	reward_committed.emit(result.duplicate(true))
	return result

# ---- boosters ----------------------------------------------------------------------------------
func get_booster_ids() -> Array[String]:
	return economy.booster_ids()

func get_booster_count(id: String) -> int:
	return inventory.booster_count(_data, id)

func get_booster_counts() -> Dictionary:
	var out := {}
	for id: String in economy.booster_ids():
		out[id] = inventory.booster_count(_data, id)
	return out

func get_booster_cost(id: String) -> int:
	return economy.booster_cost(id)

## { ok, reason ("" | "insufficient" | "max" | "unknown"), id, count, cost, missing, balance }
func buy_booster(id: String) -> Dictionary:
	var res := inventory.buy_booster(_data, id)
	if res.ok:
		_persist()
		coins_changed.emit(get_coins())
		boosters_changed.emit(get_booster_counts())
	return res

## Gameplay calls this at the moment a booster ball is actually fired. false = none owned.
func consume_booster(id: String) -> bool:
	if not inventory.consume_booster(_data, id):
		return false
	_persist()
	boosters_changed.emit(get_booster_counts())
	return true

# ---- skins -------------------------------------------------------------------------------------
func get_skin_ids() -> Array[String]:
	return economy.skin_ids()

## { id, cost, stars_required, swatch, owned, equipped, affordable }
func get_skin_info(id: String) -> Dictionary:
	var info := economy.skin_info(id)
	var stars := get_total_stars()
	info["owned"] = inventory.is_skin_owned(_data, id, stars)
	info["equipped"] = get_equipped_skin() == id
	info["affordable"] = get_coins() >= int(info.cost)
	return info

func get_owned_skins() -> Array:
	return inventory.owned_skins(_data, get_total_stars())

func get_equipped_skin() -> String:
	return inventory.equipped_skin(_data, get_total_stars())

## { ok, reason ("" | "insufficient" | "owned" | "stars_required" | "unknown"), id, cost, missing,
##   stars_required, balance }
func buy_skin(id: String) -> Dictionary:
	var res := inventory.buy_skin(_data, id, get_total_stars())
	if res.ok:
		_persist()
		coins_changed.emit(get_coins())
	return res

func equip_skin(id: String) -> bool:
	if get_equipped_skin() == id:
		return true
	if not inventory.equip_skin(_data, id, get_total_stars()):
		return false
	_persist()
	skin_changed.emit(id)
	return true

# ---- star chests -------------------------------------------------------------------------------
func get_claimable_chests() -> int:
	return bonus.claimable_chests(_data, get_total_stars())

## { stars_per_chest, claimable, claimed, stars_into_next, next_reward }
func get_chest_state() -> Dictionary:
	return bonus.chest_state(_data, get_total_stars())

## { ok, reason ("" | "none"), chest_number, coins, balance, remaining }
func claim_star_chest() -> Dictionary:
	var res := bonus.claim_chest(_data, get_total_stars())
	if res.ok:
		_persist()
		coins_changed.emit(get_coins())
		chest_claimed.emit(res.duplicate(true))
	return res

# ---- daily reward ------------------------------------------------------------------------------
## { claimable, reason ("" | "claimed_today" | "clock_rollback"), day (1..7), streak, cycle: Array[int],
##   reward, seconds_until_next, streak_reset }
func get_daily_reward_state() -> Dictionary:
	return bonus.daily_state(_data, _now())

## { ok, reason, day, coins, balance, streak }
func claim_daily_reward() -> Dictionary:
	var res := bonus.claim_daily(_data, _now())
	if res.ok:
		_persist()
		coins_changed.emit(get_coins())
		daily_claimed.emit(res.duplicate(true))
	return res

# ---- debug -------------------------------------------------------------------------------------
## Replaces the in-memory save WITHOUT writing it (UI previews / screenshots only).
func debug_set_state(state: Dictionary) -> void:
	var merged := _data.duplicate(true)
	for key: String in state:
		merged[key] = state[key]
	_data = SaveRepository.sanitize(merged, economy.initial_coins())
	_clamp_to_config()
	coins_changed.emit(get_coins())
