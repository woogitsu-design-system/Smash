extends "res://tests/unit/unit_case.gd"
## Star chests and the 7-day daily reward (deterministic clock).

const DAY := 86400.0
const T0 := 20000.0 * 86400.0 + 3600.0     # 01:00 local time on day 20000

func test_no_chest_without_stars() -> void:
	var p := new_profile()
	eq(p.get_claimable_chests(), 0, "no chests")
	var r: Dictionary = p.claim_star_chest()
	eq(r.ok, false, "nothing to claim")
	eq(r.reason, "none", "reason")
	eq(p.get_coins(), 250, "balance untouched")

func test_one_chest_per_ten_stars() -> void:
	var p := new_profile()
	for level in range(1, 4):
		p.commit_level_result("c%d" % level, level, 3, 2)     # 9 stars
	eq(p.get_claimable_chests(), 0, "9 stars: no chest")
	eq(p.get_chest_state().stars_into_next, 9, "progress towards the chest")
	var r4: Dictionary = p.commit_level_result("c4", 4, 1, 8)   # 10 stars
	eq(r4.chests_claimable, 1, "level result announces the chest")
	eq(p.get_claimable_chests(), 1, "10 stars: one chest")
	var before: int = p.get_coins()
	var r: Dictionary = p.claim_star_chest()
	eq(r.ok, true, "chest opened")
	eq(r.chest_number, 1, "first chest")
	eq(r.coins, 75, "first chest reward")
	eq(p.get_coins(), before + 75, "coins added")
	eq(p.get_claimable_chests(), 0, "chest is gone")
	eq(p.claim_star_chest().ok, false, "cannot claim the same chest twice")
	eq(p.get_coins(), before + 75, "no double payout")

func test_chest_rewards_grow_and_cap() -> void:
	var e := EconomyService.new(EconomyService.load_config())
	eq(e.chest_reward(1), 75, "chest 1")
	eq(e.chest_reward(2), 80, "chest 2")
	eq(e.chest_reward(16), 150, "chest 16")
	eq(e.chest_reward(18), 150, "chest 18 capped")
	eq(e.chest_reward(0), 75, "invalid index treated as first")

func test_multiple_chests_and_persistence() -> void:
	var dir := tmp_dir()
	var p := new_profile(dir + "/save.json")
	for level in range(1, 8):
		p.commit_level_result("c%d" % level, level, 3, 2)     # 21 stars
	eq(p.get_claimable_chests(), 2, "two chests waiting")
	eq(p.claim_star_chest().coins, 75, "first")
	var q := new_profile(dir + "/save.json")
	eq(q.get_claimable_chests(), 1, "claimed chest is remembered after restart")
	eq(q.claim_star_chest().coins, 80, "second chest pays more")
	eq(q.get_claimable_chests(), 0, "all claimed")

func test_daily_first_claim() -> void:
	var clock := [T0]
	var p := new_profile("", clock)
	var s: Dictionary = p.get_daily_reward_state()
	eq(s.claimable, true, "claimable on first launch")
	eq(s.day, 1, "day 1")
	eq(s.reward, 20, "day 1 reward")
	eq(s.cycle, [20, 30, 40, 50, 60, 80, 150] as Array[int], "7-day cycle")
	var r: Dictionary = p.claim_daily_reward()
	eq(r.ok, true, "claimed")
	eq(r.coins, 20, "coins")
	eq(p.get_coins(), 270, "balance")
	var again: Dictionary = p.claim_daily_reward()
	eq(again.ok, false, "second claim the same day refused")
	eq(again.reason, "claimed_today", "reason")
	eq(p.get_coins(), 270, "no double payout")
	var after: Dictionary = p.get_daily_reward_state()
	eq(after.claimable, false, "not claimable any more today")
	eq(after.day, 2, "tomorrow is day 2")
	eq(after.seconds_until_next, int(DAY - 3600.0), "countdown to local midnight")

func test_daily_consecutive_cycle_and_wrap() -> void:
	var clock := [T0]
	var p := new_profile("", clock)
	var expected := [20, 30, 40, 50, 60, 80, 150, 20, 30]
	var total := 0
	for i in expected.size():
		var s: Dictionary = p.get_daily_reward_state()
		eq(s.claimable, true, "day %d claimable" % (i + 1))
		var r: Dictionary = p.claim_daily_reward()
		eq(r.coins, expected[i], "reward on consecutive day %d" % (i + 1))
		eq(r.day, (i % 7) + 1, "cycle day")
		total += expected[i]
		clock[0] += DAY
	eq(p.get_coins(), 250 + total, "balance after nine consecutive days")

func test_daily_resets_after_missed_day() -> void:
	var clock := [T0]
	var p := new_profile("", clock)
	p.claim_daily_reward()                 # day 1
	clock[0] += DAY
	p.claim_daily_reward()                 # day 2
	clock[0] += DAY
	eq(p.claim_daily_reward().coins, 40, "day 3")
	clock[0] += 2.0 * DAY                  # one day skipped
	var s: Dictionary = p.get_daily_reward_state()
	eq(s.claimable, true, "claimable again")
	eq(s.day, 1, "streak reset to day 1")
	eq(s.streak_reset, true, "reset flagged")
	eq(p.claim_daily_reward().coins, 20, "day 1 reward after the reset")
	clock[0] += DAY
	eq(p.claim_daily_reward().coins, 30, "streak builds again")

func test_daily_same_day_later_hour_still_blocked() -> void:
	var clock := [T0]
	var p := new_profile("", clock)
	p.claim_daily_reward()
	clock[0] += 20.0 * 3600.0              # 21:00 the same day
	eq(p.claim_daily_reward().ok, false, "still the same day")
	clock[0] += 3.0 * 3600.0               # 00:00 next day
	eq(p.claim_daily_reward().ok, true, "next calendar day")

func test_daily_clock_rollback_guard() -> void:
	var clock := [T0]
	var p := new_profile("", clock)
	p.claim_daily_reward()                 # day N
	clock[0] += DAY
	p.claim_daily_reward()                 # day N+1 (legit or clock pushed forward)
	var coins: int = p.get_coins()
	clock[0] -= 3.0 * DAY                  # clock set back
	var s: Dictionary = p.get_daily_reward_state()
	eq(s.claimable, false, "not claimable after rollback")
	eq(s.reason, "clock_rollback", "reason")
	check(int(s.seconds_until_next) > 0, "waits for real time to catch up")
	eq(p.claim_daily_reward().ok, false, "claim refused")
	eq(p.get_coins(), coins, "no coins from rollback")
	clock[0] += 3.0 * DAY                  # back to the real day N+1
	eq(p.claim_daily_reward().reason, "claimed_today", "already claimed that day")
	clock[0] += DAY
	var r: Dictionary = p.claim_daily_reward()
	eq(r.ok, true, "streak continues once time really passed")
	eq(r.coins, 40, "day 3 reward (streak kept)")

func test_daily_state_persists() -> void:
	var dir := tmp_dir()
	var clock := [T0]
	var p := new_profile(dir + "/save.json", clock)
	p.claim_daily_reward()
	var q := new_profile(dir + "/save.json", clock)
	eq(q.get_daily_reward_state().claimable, false, "claim remembered after restart")
	eq(q.get_coins(), 270, "coins remembered")
	clock[0] += DAY
	eq(q.claim_daily_reward().coins, 30, "streak remembered")
