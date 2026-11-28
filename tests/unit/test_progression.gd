extends "res://tests/unit/unit_case.gd"
## Unlocks, stars and worlds.

func test_fresh_profile_only_level_one_unlocked() -> void:
	var p := new_profile()
	eq(p.is_level_unlocked(1), true, "L1 unlocked")
	eq(p.is_level_unlocked(2), false, "L2 locked")
	eq(p.is_level_unlocked(0), false, "L0 does not exist")
	eq(p.get_highest_unlocked_level(), 1, "highest unlocked")
	eq(p.get_current_level(), 1, "current level")
	eq(p.get_total_stars(), 0, "no stars")

func test_clearing_unlocks_next_level() -> void:
	var p := new_profile()
	var r: Dictionary = p.commit_level_result("a1", 1, 1, 6)
	eq(r.unlocked_level, 2, "result.unlocked_level")
	eq(r.next_level, 2, "result.next_level")
	eq(p.is_level_completed(1), true, "L1 completed")
	eq(p.is_level_unlocked(2), true, "L2 unlocked")
	eq(p.is_level_unlocked(3), false, "L3 still locked")
	eq(p.get_current_level(), 2, "current level moves on")

func test_stars_are_not_required_to_unlock() -> void:
	var p := new_profile()
	for level in range(1, 6):
		p.commit_level_result("a%d" % level, level, 1, 9)
	eq(p.get_highest_unlocked_level(), 6, "one star per level is enough to progress")
	eq(p.get_total_stars(), 5, "total stars")

func test_stars_never_decrease_and_best_shots_kept() -> void:
	var p := new_profile()
	p.commit_level_result("a1", 2, 3, 3)
	p.commit_level_result("a2", 2, 1, 7)
	eq(p.get_best_stars(2), 3, "best stars kept")
	eq(p.get_best_shots(2), 3, "best (lowest) shots kept")
	p.commit_level_result("a3", 2, 3, 2)
	eq(p.get_best_shots(2), 2, "better shot count recorded")

func test_replaying_old_level_does_not_move_unlock_back() -> void:
	var p := new_profile()
	for level in range(1, 5):
		p.commit_level_result("a%d" % level, level, 2, 5)
	p.commit_level_result("replay", 1, 3, 2)
	eq(p.get_highest_unlocked_level(), 5, "highest unlocked unchanged by replay")

func test_worlds_unlock_after_previous_world() -> void:
	var p := new_profile()
	eq(p.is_world_unlocked("boardwalk"), true, "first world open")
	eq(p.is_world_unlocked("harbor"), false, "harbor locked")
	eq(p.is_world_unlocked("alpine"), false, "alpine locked")
	eq(p.is_world_unlocked("nope"), false, "unknown world")
	var last: Dictionary = {}
	for level in range(1, 21):
		last = p.commit_level_result("w1-%d" % level, level, 2, 5)
		if level == 19:
			eq(p.is_world_unlocked("harbor"), false, "harbor still locked after L19")
	eq(last.world_completed, "boardwalk", "result reports the finished world")
	eq(last.world_unlocked, "harbor", "result reports the unlocked world")
	eq(p.is_world_unlocked("harbor"), true, "harbor unlocked after L20")
	eq(p.is_level_unlocked(21), true, "L21 unlocked")
	eq(p.is_world_unlocked("alpine"), false, "alpine still locked")

func test_world_progress_summary() -> void:
	var p := new_profile()
	p.commit_level_result("a1", 1, 3, 2)
	p.commit_level_result("a2", 2, 2, 4)
	var w: Dictionary = p.get_world_progress("boardwalk")
	eq(w.levels_total, 20, "levels in world")
	eq(w.levels_completed, 2, "completed")
	eq(w.stars, 5, "stars")
	eq(w.stars_max, 60, "max stars")
	eq(w.current_level, 3, "current level")
	eq(w.unlocked, true, "unlocked")
	eq(w.completed, false, "not completed")
	var h: Dictionary = p.get_world_progress("harbor")
	eq(h.unlocked, false, "harbor locked")
	eq(h.unlock_world, "boardwalk", "harbor needs boardwalk")
	eq(h.first_level, 21, "harbor first level")
	eq(p.get_world_progress("nope"), {}, "unknown world")

func test_last_level_has_no_next() -> void:
	var p := new_profile()
	var max_level: int = p.get_max_level()
	eq(max_level, 60, "three worlds of twenty levels")
	var r: Dictionary = p.commit_level_result("end", max_level, 3, 4)
	eq(r.ok, true, "last level can be committed")
	eq(r.next_level, 0, "no next level after the last one")
	eq(p.get_highest_unlocked_level(), max_level, "unlock clamped to the last level")

func test_world_of_level() -> void:
	var p := new_profile()
	eq(p.get_world_of_level(1), "boardwalk", "L1")
	eq(p.get_world_of_level(20), "boardwalk", "L20")
	eq(p.get_world_of_level(21), "harbor", "L21")
	eq(p.get_world_of_level(60), "alpine", "L60")
	eq(p.get_world_of_level(61), "", "L61 does not exist")
