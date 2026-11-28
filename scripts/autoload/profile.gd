extends Node
## STUB — owned by UI/Meta agent. Player save + economy + progression + inventory.
## Public API (keep stable; gameplay depends on it):
signal coins_changed(coins: int)
signal reward_committed(result: Dictionary)
signal purchase_committed(upgrade: String, new_level: int)

func get_coins() -> int: return 250
func get_power_level() -> int: return 0
func get_ammo_level() -> int: return 0
## Energy multiplier of the last bought power tier (1.0 if none). Velocity mult = sqrt(this).
func get_energy_multiplier() -> float: return 1.0
func get_bonus_shots() -> int: return 0
func get_best_stars(_level_id: int) -> int: return 0
func is_level_completed(_level_id: int) -> bool: return false
func is_level_unlocked(level_id: int) -> bool: return level_id == 1
func get_highest_unlocked_level() -> int: return 1
func get_equipped_skin() -> String: return "default"

## Commit a won attempt. Idempotent per attempt_id: calling twice returns the same
## breakdown and never pays twice. Returns:
## { level_id, stars, shots_used, previous_best, first_clear: bool,
##   coins: { base, stars, milestone, total }, balance, unlocked_level }
func commit_level_result(attempt_id: String, level_id: int, stars: int, shots_used: int) -> Dictionary:
	var r := {"level_id": level_id, "stars": stars, "shots_used": shots_used, "previous_best": 0,
		"first_clear": true, "coins": {"base": 100, "stars": 25 * stars, "milestone": 0, "total": 100 + 25 * stars},
		"balance": 250, "unlocked_level": level_id + 1}
	reward_committed.emit(r)
	return r

## Upgrades: "power" | "ammo". Returns {ok: bool, reason: String ("insufficient"|"max"|""), level, cost}
func buy_upgrade(_upgrade: String) -> Dictionary: return {"ok": false, "reason": "stub"}
