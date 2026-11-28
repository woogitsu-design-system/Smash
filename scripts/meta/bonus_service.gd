class_name BonusService
extends RefCounted
## Star chests (one per N total stars) and the 7-day consecutive daily reward.
## Time is always passed in (unix seconds, already shifted to local time) so the logic is
## deterministic and testable; the Profile autoload supplies the real clock.

const SECONDS_PER_DAY := 86400

var economy: EconomyService

func _init(economy_service: EconomyService) -> void:
	economy = economy_service

static func day_of(local_unix: float) -> int:
	return int(floorf(local_unix / float(SECONDS_PER_DAY)))

# ---- star chests -------------------------------------------------------------------------------
func chests_earned(total_stars: int) -> int:
	return maxi(0, total_stars) / economy.stars_per_chest()

func chests_claimed(data: Dictionary) -> int:
	return maxi(0, int(data.get("chests_claimed", 0)))

func claimable_chests(data: Dictionary, total_stars: int) -> int:
	return maxi(0, chests_earned(total_stars) - chests_claimed(data))

## { stars_per_chest, claimable, claimed, stars_into_next (0..N-1), next_reward }
func chest_state(data: Dictionary, total_stars: int) -> Dictionary:
	var per := economy.stars_per_chest()
	var claimed := chests_claimed(data)
	return {
		"stars_per_chest": per,
		"claimable": claimable_chests(data, total_stars),
		"claimed": claimed,
		"stars_into_next": maxi(0, total_stars) % per,
		"next_reward": economy.chest_reward(claimed + 1),
	}

## Opens one chest (mutates data). { ok, reason ("" | "none"), chest_number, coins, balance, remaining }
func claim_chest(data: Dictionary, total_stars: int) -> Dictionary:
	var coins := maxi(0, int(data.get("coins", 0)))
	if claimable_chests(data, total_stars) <= 0:
		return {"ok": false, "reason": "none", "chest_number": 0, "coins": 0, "balance": coins, "remaining": 0}
	var number := chests_claimed(data) + 1
	var reward := economy.chest_reward(number)
	data["chests_claimed"] = number
	data["coins"] = coins + reward
	return {"ok": true, "reason": "", "chest_number": number, "coins": reward, "balance": coins + reward,
		"remaining": claimable_chests(data, total_stars)}

# ---- daily reward ------------------------------------------------------------------------------
static func _daily(data: Dictionary) -> Dictionary:
	if typeof(data.get("daily")) != TYPE_DICTIONARY:
		data["daily"] = {"last_claim_day": -1, "streak": 0, "max_seen_day": -1}
	return data["daily"]

## { claimable, reason ("" | "claimed_today" | "clock_rollback"), day (1..cycle: the day that is or
##   will be claimed next), streak (consecutive days already claimed, counting towards `day`),
##   cycle: Array[int], reward (coins for `day`), seconds_until_next, streak_reset (true when a
##   missed day sent the player back to day 1) }
func daily_state(data: Dictionary, local_unix: float) -> Dictionary:
	var d := _daily(data)
	var today := day_of(local_unix)
	var last := int(d.get("last_claim_day", -1))
	var streak := maxi(0, int(d.get("streak", 0)))
	var max_seen := int(d.get("max_seen_day", -1))
	var cycle := economy.daily_cycle()
	var until_midnight := int(float((today + 1) * SECONDS_PER_DAY) - local_unix)
	var state := {"claimable": false, "reason": "", "day": 1, "streak": streak, "cycle": cycle,
		"reward": 0, "seconds_until_next": 0, "streak_reset": false}
	if last >= 0 and (today < last or today < max_seen):
		# The device clock went backwards past a day we already saw: wait until real time catches up.
		state["reason"] = "clock_rollback"
		state["day"] = (streak % cycle.size()) + 1
		state["seconds_until_next"] = maxi(0, int(float((maxi(last, max_seen) + 1) * SECONDS_PER_DAY) - local_unix))
	elif last >= 0 and today == last:
		state["reason"] = "claimed_today"
		state["day"] = (streak % cycle.size()) + 1
		state["seconds_until_next"] = until_midnight
	elif last >= 0 and today == last + 1:
		state["claimable"] = true
		state["day"] = (streak % cycle.size()) + 1
	else:
		# First ever claim, or at least one day was missed: the cycle restarts.
		state["claimable"] = true
		state["day"] = 1
		state["streak_reset"] = last >= 0 and streak > 0
		state["streak"] = 0
	state["reward"] = economy.daily_reward(int(state["day"]))
	return state

## Claims today's reward (mutates data). { ok, reason, day, coins, balance, streak }
func claim_daily(data: Dictionary, local_unix: float) -> Dictionary:
	var state := daily_state(data, local_unix)
	var coins := maxi(0, int(data.get("coins", 0)))
	if not bool(state["claimable"]):
		return {"ok": false, "reason": state["reason"], "day": state["day"], "coins": 0, "balance": coins,
			"streak": state["streak"]}
	var d := _daily(data)
	var today := day_of(local_unix)
	var reward: int = state["reward"]
	d["streak"] = int(state["streak"]) + 1
	d["last_claim_day"] = today
	d["max_seen_day"] = maxi(int(d.get("max_seen_day", -1)), today)
	data["coins"] = coins + reward
	return {"ok": true, "reason": "", "day": state["day"], "coins": reward, "balance": coins + reward,
		"streak": d["streak"]}

## Remembers the latest day the game was opened (rollback guard). Returns true if data changed.
func note_day_seen(data: Dictionary, local_unix: float) -> bool:
	var d := _daily(data)
	var today := day_of(local_unix)
	if today > int(d.get("max_seen_day", -1)):
		d["max_seen_day"] = today
		return true
	return false
