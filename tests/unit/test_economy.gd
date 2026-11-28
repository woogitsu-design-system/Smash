extends "res://tests/unit/unit_case.gd"
## GDD section 5 + TEST_PLAN.md economy cases.

func test_initial_balance_is_250() -> void:
	var p := new_profile()
	eq(p.get_coins(), 250, "fresh profile balance")

func test_base_reward_formula() -> void:
	var e := EconomyService.new(EconomyService.load_config())
	eq(e.base_reward(1), 100, "L1 base")
	eq(e.base_reward(10), 100, "L10 base")
	eq(e.base_reward(11), 110, "L11 base")
	eq(e.base_reward(20), 110, "L20 base")
	eq(e.base_reward(21), 120, "L21 base")
	eq(e.base_reward(60), 150, "L60 base")
	eq(e.base_reward(101), 200, "L101 base (cap)")
	eq(e.base_reward(500), 200, "base reward never exceeds 200")
	eq(e.milestone_reward(10), 150, "L10 milestone")
	eq(e.milestone_reward(20), 150, "L20 milestone")
	eq(e.milestone_reward(15), 0, "L15 no milestone")

func test_l1_first_clear_three_stars_pays_175() -> void:
	var p := new_profile()
	var r: Dictionary = p.commit_level_result("a1", 1, 3, 2)
	eq(r.coins.base, 100, "base")
	eq(r.coins.stars, 75, "stars")
	eq(r.coins.milestone, 0, "milestone")
	eq(r.coins.total, 175, "total")
	eq(r.balance, 425, "balance in result")
	eq(p.get_coins(), 425, "balance in profile")
	eq(r.first_clear, true, "first_clear flag")
	eq(r.previous_best, 0, "previous_best")

func test_l1_replay_three_stars_pays_0() -> void:
	var p := new_profile()
	p.commit_level_result("a1", 1, 3, 2)
	var r: Dictionary = p.commit_level_result("a2", 1, 3, 2)
	eq(r.coins.total, 0, "replay total")
	eq(r.coins.base, 0, "replay base")
	eq(r.first_clear, false, "first_clear flag on replay")
	eq(p.get_coins(), 425, "balance unchanged by replay")

func test_two_to_three_stars_pays_25() -> void:
	var p := new_profile()
	var first: Dictionary = p.commit_level_result("a1", 1, 2, 4)
	eq(first.coins.total, 150, "first clear 2 stars")
	var second: Dictionary = p.commit_level_result("a2", 1, 3, 2)
	eq(second.coins.stars, 25, "one new star")
	eq(second.coins.total, 25, "2 -> 3 stars total")
	eq(second.previous_best, 2, "previous best")
	eq(p.get_coins(), 250 + 150 + 25, "balance")

func test_first_l10_two_stars_pays_300() -> void:
	var p := new_profile()
	var r: Dictionary = p.commit_level_result("a1", 10, 2, 8)
	eq(r.coins.base, 100, "base")
	eq(r.coins.stars, 50, "stars")
	eq(r.coins.milestone, 150, "milestone")
	eq(r.coins.total, 300, "total")

func test_milestone_is_not_repaid() -> void:
	var p := new_profile()
	p.commit_level_result("a1", 10, 2, 8)
	var again: Dictionary = p.commit_level_result("a2", 10, 2, 8)
	eq(again.coins.milestone, 0, "milestone on replay")
	eq(again.coins.total, 0, "replay with same stars")
	var better: Dictionary = p.commit_level_result("a3", 10, 3, 5)
	eq(better.coins.milestone, 0, "milestone on improved replay")
	eq(better.coins.total, 25, "only the new star is paid")
	eq(p.get_coins(), 250 + 300 + 25, "balance")

func test_worse_replay_never_lowers_stars_or_balance() -> void:
	var p := new_profile()
	p.commit_level_result("a1", 3, 3, 3)
	var r: Dictionary = p.commit_level_result("a2", 3, 1, 7)
	eq(r.coins.total, 0, "worse replay pays nothing")
	eq(p.get_best_stars(3), 3, "stars never decrease")
	check(p.get_coins() >= 0, "balance never negative")

func test_commit_is_idempotent_per_attempt_id() -> void:
	var dir := tmp_dir()
	var p := new_profile(dir + "/save.json")
	var signals := [0]
	p.reward_committed.connect(func(_r: Dictionary) -> void: signals[0] += 1)
	var first: Dictionary = p.commit_level_result("same-attempt", 1, 3, 2)
	var second: Dictionary = p.commit_level_result("same-attempt", 1, 3, 2)
	eq(second, first, "second call returns the same breakdown")
	eq(second.coins.total, 175, "breakdown still reports the original payout")
	eq(p.get_coins(), 425, "paid exactly once")
	eq(signals[0], 1, "reward_committed emitted once")
	# ...and stays idempotent after an app restart (attempt ids are persisted).
	var reloaded := new_profile(dir + "/save.json")
	var third: Dictionary = reloaded.commit_level_result("same-attempt", 1, 3, 2)
	eq(third, first, "same breakdown after reload")
	eq(reloaded.get_coins(), 425, "still paid exactly once after reload")

func test_invalid_results_pay_nothing() -> void:
	var p := new_profile()
	var zero: Dictionary = p.commit_level_result("z", 1, 0, 6)
	eq(zero.ok, false, "0 stars is not a win")
	eq(zero.coins.total, 0, "no payout for 0 stars")
	var bad: Dictionary = p.commit_level_result("b", 9999, 3, 1)
	eq(bad.ok, false, "unknown level rejected")
	var negative: Dictionary = p.commit_level_result("n", -4, 3, 1)
	eq(negative.ok, false, "negative level rejected")
	eq(p.get_coins(), 250, "balance untouched")
	eq(p.is_level_completed(1), false, "nothing recorded")

func test_reward_and_progress_saved_in_one_write() -> void:
	var dir := tmp_dir()
	var p := new_profile(dir + "/save.json")
	var writes_before: int = p.repository.write_count
	p.commit_level_result("a1", 1, 3, 2)
	eq(p.repository.write_count - writes_before, 1, "exactly one file write per commit")
	var on_disk: Dictionary = JsonStore.read(dir + "/save.json").data
	eq(on_disk.coins, 425, "balance on disk")
	eq(on_disk.levels["1"].best_stars, 3, "stars on disk")
	eq(on_disk.levels["1"].completed, true, "completed on disk")
	eq(on_disk.highest_unlocked_level, 2, "unlock on disk")

func test_simulation_table_first_ten_levels() -> void:
	# design/03_DATA/economy_simulation.csv: stars alternate 2,3 → balance 2025 after level 10.
	var p := new_profile()
	var expected := [400, 575, 725, 900, 1050, 1225, 1375, 1550, 1700, 2025]
	for i in 10:
		var level := i + 1
		var stars := 2 if level % 2 == 1 else 3
		p.commit_level_result("sim-%d" % level, level, stars, 4)
		eq(p.get_coins(), expected[i], "balance after level %d" % level)

func test_signals_emitted() -> void:
	var p := new_profile()
	var seen := {"coins": -1, "reward": {}}
	p.coins_changed.connect(func(c: int) -> void: seen.coins = c)
	p.reward_committed.connect(func(r: Dictionary) -> void: seen.reward = r)
	p.commit_level_result("a1", 1, 1, 6)
	eq(seen.coins, 375, "coins_changed carries the new balance")
	eq(seen.reward.get("level_id", 0), 1, "reward_committed carries the result")
