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
	eq(max_level, LevelLoader.max_level_id(), "campaign ends at the last indexed level")
	eq(LevelLoader.level_ids(), range(1, max_level + 1), "each unlocked campaign level has an indexed layout")
	var last_world: String = p.get_world_of_level(max_level)
	var progression := ProgressionService.new(p.get_worlds())
	var state := SaveRepository.default_data()
	for id in range(1, max_level):
		progression.apply_win(state, id, 1, 8)
	p.debug_set_state(state)
	eq(p.get_world_progress(last_world).completed, false, "the finale is required to complete the last chapter")
	var r: Dictionary = p.commit_level_result("end", max_level, 3, 4)
	eq(r.ok, true, "last level can be committed")
	eq(r.next_level, 0, "no next level after the last one")
	eq(p.get_highest_unlocked_level(), max_level, "unlock clamped to the last level")
	eq(r.world_completed, last_world, "the finale completes the last chapter")
	eq(p.get_world_progress(last_world).completed, true, "last chapter is marked complete")

func test_declared_worlds_without_levels_stay_hidden() -> void:
	var worlds := ProgressionService.load_worlds()
	var first_unbuilt := LevelLoader.max_level_id() + 1
	var future_world := {"id": "future", "levels": [first_unbuilt, first_unbuilt + 19]}
	worlds.append(future_world)
	var playable := ProgressionService.playable_worlds(worlds)
	eq(playable.size(), 10, "the empty eleventh page stays hidden")
	eq(playable.back().id, "harbor_load_line", "Harbor Load Line is the last playable page")
	ProgressionService.include_unbuilt_worlds = true
	var preview := ProgressionService.playable_worlds(worlds)
	ProgressionService.include_unbuilt_worlds = false
	eq(preview.back().id, "future", "the preview can include the unbuilt world")

func test_save_that_finished_the_old_last_level_gets_the_new_world() -> void:
	# a real save can only store highest_unlocked_level = 60 while 60 is the last level (it is clamped on write)
	var three := ProgressionService.new(ProgressionService.default_worlds())
	var data := {"highest_unlocked_level": 1, "levels": {}}
	for id in range(1, 61):
		three.apply_win(data, id, 3, 2)
	eq(int(data.highest_unlocked_level), 60, "stored unlock is clamped to the last level of the 60-level game")
	eq(three.highest_unlocked(data), 60, "nothing beyond the last level while the game has 60")
	eq(three.current_level(data), 60, "Play stays on the last level when everything is done")
	# the game grows: the same save, now with the declared worlds 4 and 5
	ProgressionService.include_unbuilt_worlds = true
	var five := ProgressionService.new(ProgressionService.load_worlds().slice(0, 5))
	ProgressionService.include_unbuilt_worlds = false
	eq(five.highest_unlocked(data), 61, "level 61 is open for a save that finished level 60")
	eq(five.is_unlocked(data, 61), true, "L61 unlocked")
	eq(five.is_unlocked(data, 62), false, "L62 still locked")
	eq(five.is_world_unlocked(data, "candy_works"), true, "Candy Works unlocked")
	eq(five.is_world_unlocked(data, "rooftop_fair"), false, "Rooftop Fair locked")
	eq(five.current_level(data), 61, "Play targets level 61")
	var r: Dictionary = five.apply_win(data, 61, 2, 5)
	eq(int(r.unlocked_level), 62, "winning 61 unlocks 62")

func test_world_of_level() -> void:
	var p := new_profile()
	eq(p.get_world_of_level(1), "boardwalk", "L1")
	eq(p.get_world_of_level(20), "boardwalk", "L20")
	eq(p.get_world_of_level(21), "harbor", "L21")
	eq(p.get_world_of_level(60), "alpine", "L60")
	eq(p.get_world_of_level(61), "candy_works", "L61")
	eq(p.get_world_of_level(80), "candy_works", "L80")
	eq(p.get_world_of_level(81), "rooftop_fair", "L81")
	eq(p.get_world_of_level(100), "rooftop_fair", "L100")
	var last_level := LevelLoader.max_level_id()
	for id in range(101, 121):
		eq(p.get_world_of_level(id), "alpine_return", "L%d has its own Alpine Return map page" % id)
		eq(LevelLoader.world_of(id), "alpine", "L%d still uses the Alpine game world" % id)
	for id in range(121, 141):
		eq(p.get_world_of_level(id), "candy_works_return", "L%d belongs to Second Shift" % id)
		eq(LevelLoader.world_of(id), "candy_works", "L%d uses the Candy Works game world" % id)
	for id in range(141, 161):
		eq(p.get_world_of_level(id), "alpine_trials", "L%d belongs to Alpine Trials" % id)
		eq(LevelLoader.world_of(id), "alpine", "L%d uses the existing Alpine game world" % id)
	for id in range(161, 181):
		eq(p.get_world_of_level(id), "boardwalk_alleys", "L%d belongs to Boardwalk Alleys" % id)
		eq(LevelLoader.world_of(id), "boardwalk", "L%d uses the existing Boardwalk game world" % id)
	for id in range(181, last_level + 1):
		eq(p.get_world_of_level(id), "harbor_load_line", "L%d belongs to Harbor Load Line" % id)
		eq(LevelLoader.world_of(id), "harbor", "L%d uses the existing Harbor game world" % id)
	eq(p.get_world_of_level(last_level + 1), "", "the next unauthored level is outside the campaign")

func test_save_that_finished_candy_works_unlocks_rooftop_fair() -> void:
	var worlds := ProgressionService.load_worlds()
	var old := ProgressionService.new(worlds.slice(0, 4))
	var save := {"highest_unlocked_level": 1, "levels": {}}
	for id in range(1, 81):
		old.apply_win(save, id, 1, 8)
	eq(int(save.highest_unlocked_level), 80, "the old campaign stored L80 as its last unlock")
	var current := ProgressionService.new(worlds)
	eq(current.current_level(save), 81, "Play resumes at the fair entrance")
	eq(current.is_world_unlocked(save, "rooftop_fair"), true, "Rooftop Fair unlocked")
	eq(current.is_unlocked(save, 82), false, "L82 still requires a win on L81")

func test_rooftop_fair_unlocks_alpine_return_on_old_and_new_saves() -> void:
	var p := new_profile()
	var worlds: Array = p.get_worlds()
	var old := ProgressionService.new(worlds.slice(0, 5))
	var state := SaveRepository.default_data()
	for id in range(1, 100):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state)
	eq(p.is_world_unlocked("alpine_return"), false, "Alpine Return stays locked before beating L100")
	var fresh_clear: Dictionary = p.commit_level_result("clear-100", 100, 2, 6)
	eq(fresh_clear.next_level, 101, "Next after beating L100 starts L101")
	eq(fresh_clear.world_completed, "rooftop_fair", "beating L100 completes Rooftop Fair")
	eq(fresh_clear.world_unlocked, "alpine_return", "beating L100 unlocks Alpine Return")
	old.apply_win(state, 100, 2, 6)
	eq(int(state.highest_unlocked_level), 100, "the old campaign stored L100 as its last unlock")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 101, "an old completed save resumes at L101")
	eq(grown.is_world_unlocked("alpine_return"), true, "Alpine Return opens on an old completed save")
	eq(grown.is_level_unlocked(102), false, "L102 still requires beating L101")

func test_alpine_return_continues_after_its_previous_campaign_ends() -> void:
	for previous_end: int in [105, 110, 115]:
		var next_level := previous_end + 1
		var p := new_profile()
		var old_worlds: Array = p.get_worlds().slice(0, 6).duplicate(true)
		var old_return: Dictionary = old_worlds.back()
		old_return["levels"] = [101, previous_end]
		var old := ProgressionService.new(old_worlds)
		var state := SaveRepository.default_data()
		for id in range(1, previous_end):
			old.apply_win(state, id, 1, 8)
		p.debug_set_state(state.duplicate(true))
		eq(p.is_level_unlocked(next_level), false, "L%d requires beating L%d" % [next_level, previous_end])
		var clear: Dictionary = p.commit_level_result("clear-%d" % previous_end, previous_end, 2, 6)
		eq(clear.next_level, next_level, "Next after beating L%d starts L%d" % [previous_end, next_level])
		eq(clear.world_completed, "", "beating L%d no longer completes Alpine Return" % previous_end)
		eq(clear.world_unlocked, "", "L%d continues the same world" % next_level)

		old.apply_win(state, previous_end, 2, 6)
		eq(int(state.highest_unlocked_level), previous_end, "the old campaign caps the saved unlock")
		var path := tmp_dir() + "/save.json"
		write_text(path, JSON.stringify(state))
		var grown := new_profile(path)
		eq(grown.get_highest_unlocked_level(), next_level, "a completed L%d save unlocks its successor" % previous_end)
		eq(grown.get_current_level(), next_level, "a completed L%d save resumes at L%d" % [previous_end, next_level])
		eq(grown.get_world_of_level(next_level), "alpine_return", "L%d belongs to Alpine Return" % next_level)
		eq(grown.get_world_progress("alpine_return").completed, false, "the extended page is still in progress")
		eq(grown.is_level_unlocked(next_level + 1), false, "L%d is still locked" % (next_level + 1))

func test_alpine_return_unlocks_second_shift_on_old_and_new_saves() -> void:
	var p := new_profile()
	var old := ProgressionService.new(p.get_worlds().slice(0, 6))
	var state := SaveRepository.default_data(475)
	state.upgrades.power = 1
	for id in range(1, 120):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(121), false, "L121 is locked until L120 is completed")
	var clear: Dictionary = p.commit_level_result("clear-120", 120, 3, 5)
	eq(clear.next_level, 121, "Next after L120 starts Second Shift")
	eq(clear.world_completed, "alpine_return", "beating L120 completes Alpine Return")
	eq(clear.world_unlocked, "candy_works_return", "beating L120 unlocks Second Shift")
	old.apply_win(state, 120, 3, 5)
	eq(int(state.highest_unlocked_level), 120, "old save capped the unlock at L120")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 121, "completed L120 save resumes at L121")
	eq(grown.get_world_progress("alpine_return").completed, true, "Alpine Return stays complete")
	eq(grown.get_best_stars(120), 3, "the saved L120 best is retained")
	eq(grown.get_coins(), 475, "the saved balance is retained")
	eq(grown.get_power_level(), 1, "the saved upgrade is retained")
	eq(grown.is_level_unlocked(122), false, "L122 still requires beating L121")
	var next: Dictionary = grown.commit_level_result("clear-121", 121, 2, 5)
	eq(next.next_level, 122, "winning the first Second Shift level unlocks L122")

func test_second_shift_continues_after_level_125() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 7).duplicate(true)
	var older_second_shift: Dictionary = older_worlds.back()
	older_second_shift["levels"] = [121, 125]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data()
	for id in range(1, 125):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(126), false, "L126 requires a win on L125")
	var fresh_clear: Dictionary = p.commit_level_result("clear-125", 125, 3, 4)
	eq(fresh_clear.next_level, 126, "Next after L125 starts L126")
	eq(fresh_clear.world_completed, "", "L125 remains inside Second Shift")
	old.apply_win(state, 125, 3, 4)
	eq(int(state.highest_unlocked_level), 125, "the old campaign capped the saved unlock at L125")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 126, "a completed L125 save resumes at L126")
	eq(grown.get_world_of_level(126), "candy_works_return", "L126 stays on the same chapter page")
	eq(grown.get_world_progress("candy_works_return").completed, false, "the expanded chapter is still in progress")
	eq(grown.get_best_stars(125), 3, "the L125 result is preserved")
	eq(grown.is_level_unlocked(127), false, "L127 still requires a win on L126")

func test_second_shift_continues_after_level_130() -> void:
	var p := new_profile()
	var old_worlds: Array = p.get_worlds().slice(0, 7).duplicate(true)
	var old_second_shift: Dictionary = old_worlds.back()
	old_second_shift["levels"] = [121, 130]
	var old := ProgressionService.new(old_worlds)
	var state := SaveRepository.default_data()
	for id in range(1, 130):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(131), false, "L131 requires a win on L130")
	var clear: Dictionary = p.commit_level_result("clear-130", 130, 3, 4)
	eq(clear.next_level, 131, "Next after L130 starts L131")
	eq(clear.world_completed, "", "L130 remains inside Second Shift")
	old.apply_win(state, 130, 3, 4)
	eq(int(state.highest_unlocked_level), 130, "the old campaign capped the saved unlock at L130")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 131, "a completed L130 save resumes at L131")
	eq(grown.get_world_of_level(131), "candy_works_return", "L131 stays on the same chapter page")
	eq(grown.get_best_stars(130), 3, "the L130 result is preserved")
	eq(grown.is_level_unlocked(132), false, "L132 still requires a win on L131")

func test_second_shift_continues_after_level_135() -> void:
	var p := new_profile()
	var old_worlds: Array = p.get_worlds().slice(0, 7).duplicate(true)
	var old_second_shift: Dictionary = old_worlds.back()
	old_second_shift["levels"] = [121, 135]
	var old := ProgressionService.new(old_worlds)
	var state := SaveRepository.default_data(475)
	for id in range(1, 135):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(136), false, "L136 requires a win on L135")
	var clear: Dictionary = p.commit_level_result("clear-135", 135, 3, 5)
	eq(clear.next_level, 136, "Next after L135 starts L136")
	eq(clear.world_completed, "", "L135 remains inside Second Shift")
	old.apply_win(state, 135, 3, 5)
	eq(int(state.highest_unlocked_level), 135, "the old campaign capped the saved unlock at L135")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 136, "a completed L135 save resumes at L136")
	eq(grown.is_level_unlocked(136), true, "the resumed level is unlocked")
	eq(grown.is_level_unlocked(137), false, "L137 still requires a win on L136")
	eq(grown.get_world_of_level(136), "candy_works_return", "L136 stays on the same chapter page")
	eq(grown.get_world_progress("candy_works_return").completed, false, "the extended chapter is in progress")
	eq(grown.get_best_stars(135), 3, "the L135 best stars are preserved")
	eq(grown.get_best_shots(135), 5, "the L135 best shots are preserved")
	eq(grown.get_coins(), 475, "the saved balance is preserved")

func test_second_shift_unlocks_alpine_trials_on_old_and_new_saves() -> void:
	var p := new_profile()
	var old := ProgressionService.new(p.get_worlds().slice(0, 7))
	var state := SaveRepository.default_data(475)
	state.upgrades.power = 1
	for id in range(1, 140):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.get_current_level(), 140, "L140 remains current until it is cleared")
	eq(p.get_world_progress("candy_works_return").completed, false, "Second Shift still ends at L140")
	eq(p.is_level_unlocked(141), false, "L141 requires a win on L140")
	var clear: Dictionary = p.commit_level_result("clear-140", 140, 3, 7)
	eq(clear.ok, true, "L140 result is saved")
	eq(clear.next_level, 141, "Next after L140 starts Alpine Trials")
	eq(clear.world_completed, "candy_works_return", "L140 completes Second Shift")
	eq(clear.world_unlocked, "alpine_trials", "L140 opens the new chapter")
	old.apply_win(state, 140, 3, 7)
	eq(int(state.highest_unlocked_level), 140, "the old campaign capped its stored unlock at L140")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 141, "a completed L140 save resumes at L141")
	eq(grown.get_world_progress("candy_works_return").completed, true, "Second Shift stays completed")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 475, "the saved balance is retained")
	eq(grown.get_power_level(), 1, "the saved upgrade is retained")
	eq(grown.is_level_unlocked(142), false, "L142 still requires a win on L141")
	var next: Dictionary = grown.commit_level_result("clear-141", 141, 3, 2)
	eq(next.next_level, 142, "L141 opens L142")


func test_alpine_trials_continues_after_level_145() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 145]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(475)
	state.upgrades.power = 1
	for id in range(1, 145):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(146), false, "L146 requires a win on L145")
	var clear: Dictionary = p.commit_level_result("clear-145", 145, 3, 5)
	eq(clear.next_level, 146, "Next after L145 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L145")
	eq(clear.world_unlocked, "", "clearing L145 unlocks a level on the same page")

	old.apply_win(state, 145, 3, 5)
	eq(int(state.highest_unlocked_level), 145, "the old campaign capped its stored unlock at L145")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 146, "a completed L145 save resumes at L146")
	eq(grown.get_world_of_level(146), "alpine_trials", "L146 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has levels to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 475, "the saved balance is retained")
	eq(grown.get_power_level(), 1, "the saved upgrade is retained")
	eq(grown.is_level_unlocked(147), false, "L147 still requires a win on L146")
	var replay: Dictionary = grown.commit_level_result("replay-145", 145, 2, 8)
	eq(replay.next_level, 146, "replaying L145 returns to L146")
	eq(grown.get_highest_unlocked_level(), 146, "replaying L145 keeps the resumed unlock")
	eq(grown.get_best_stars(145), 3, "the earlier L145 stars are retained")
	eq(grown.get_best_shots(145), 5, "the earlier L145 best shot count is retained")


func test_alpine_trials_continues_after_level_150() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 150]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(475)
	state.upgrades.power = 1
	for id in range(1, 150):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(151), false, "L151 requires a win on L150")
	var clear: Dictionary = p.commit_level_result("clear-150", 150, 3, 3)
	eq(clear.next_level, 151, "Next after L150 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L150")
	eq(clear.world_unlocked, "", "clearing L150 unlocks a level on the same page")

	old.apply_win(state, 150, 3, 3)
	eq(int(state.highest_unlocked_level), 150, "the old campaign capped its stored unlock at L150")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 151, "a completed L150 save resumes at L151")
	eq(grown.get_world_of_level(151), "alpine_trials", "L151 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 475, "the saved balance is retained")
	eq(grown.get_power_level(), 1, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-150", 150, 2, 5)
	eq(replay.next_level, 151, "replaying L150 returns to L151")
	eq(grown.get_highest_unlocked_level(), 151, "replaying L150 keeps the resumed unlock")
	eq(grown.get_best_stars(150), 3, "the earlier L150 stars are retained")
	eq(grown.get_best_shots(150), 3, "the earlier L150 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-151", 151, 3, 2)
	eq(finale.ok, true, "the L151 result is saved")
	eq(finale.next_level, 152, "Next after L151 stays on Alpine Trials")
	eq(finale.world_completed, "", "L151 no longer completes the expanded Alpine Trials page")


func test_alpine_trials_continues_after_level_151() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 151]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(520)
	state.upgrades.power = 2
	for id in range(1, 151):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(152), false, "L152 requires a win on L151")
	var clear: Dictionary = p.commit_level_result("clear-151", 151, 3, 2)
	eq(clear.next_level, 152, "Next after L151 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L151")
	eq(clear.world_unlocked, "", "clearing L151 unlocks a level on the same page")

	old.apply_win(state, 151, 3, 2)
	eq(int(state.highest_unlocked_level), 151, "the old campaign capped its stored unlock at L151")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 152, "a completed L151 save resumes at L152")
	eq(grown.get_world_of_level(152), "alpine_trials", "L152 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 520, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-151", 151, 2, 4)
	eq(replay.next_level, 152, "replaying L151 returns to L152")
	eq(grown.get_highest_unlocked_level(), 152, "replaying L151 keeps the resumed unlock")
	eq(grown.get_best_stars(151), 3, "the earlier L151 stars are retained")
	eq(grown.get_best_shots(151), 2, "the earlier L151 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-152", 152, 3, 3)
	eq(finale.ok, true, "the L152 result is saved")
	eq(finale.next_level, 153, "Next after L152 stays on Alpine Trials")
	eq(finale.world_completed, "", "L152 no longer completes the expanded Alpine Trials page")


func test_alpine_trials_continues_after_level_152() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 152]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(560)
	state.upgrades.power = 2
	for id in range(1, 152):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(153), false, "L153 requires a win on L152")
	var clear: Dictionary = p.commit_level_result("clear-152", 152, 3, 3)
	eq(clear.next_level, 153, "Next after L152 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L152")
	eq(clear.world_unlocked, "", "clearing L152 unlocks a level on the same page")

	old.apply_win(state, 152, 3, 3)
	eq(int(state.highest_unlocked_level), 152, "the old campaign capped its stored unlock at L152")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 153, "a completed L152 save resumes at L153")
	eq(grown.get_world_of_level(153), "alpine_trials", "L153 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 560, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-152", 152, 2, 4)
	eq(replay.next_level, 153, "replaying L152 returns to L153")
	eq(grown.get_highest_unlocked_level(), 153, "replaying L152 keeps the resumed unlock")
	eq(grown.get_best_stars(152), 3, "the earlier L152 stars are retained")
	eq(grown.get_best_shots(152), 3, "the earlier L152 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-153", 153, 3, 3)
	eq(finale.ok, true, "the L153 result is saved")
	eq(finale.next_level, 154, "Next after L153 stays on Alpine Trials")
	eq(finale.world_completed, "", "L153 no longer completes the expanded Alpine Trials page")


func test_alpine_trials_continues_after_level_153() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 153]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(610)
	state.upgrades.power = 2
	for id in range(1, 153):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(154), false, "L154 requires a win on L153")
	var clear: Dictionary = p.commit_level_result("clear-153", 153, 3, 3)
	eq(clear.next_level, 154, "Next after L153 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L153")
	eq(clear.world_unlocked, "", "clearing L153 unlocks a level on the same page")

	old.apply_win(state, 153, 3, 3)
	eq(int(state.highest_unlocked_level), 153, "the old campaign capped its stored unlock at L153")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 154, "a completed L153 save resumes at L154")
	eq(grown.get_world_of_level(154), "alpine_trials", "L154 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 610, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-153", 153, 2, 4)
	eq(replay.next_level, 154, "replaying L153 returns to L154")
	eq(grown.get_highest_unlocked_level(), 154, "replaying L153 keeps the resumed unlock")
	eq(grown.get_best_stars(153), 3, "the earlier L153 stars are retained")
	eq(grown.get_best_shots(153), 3, "the earlier L153 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-154", 154, 3, 2)
	eq(finale.ok, true, "the L154 result is saved")
	eq(finale.next_level, 155, "Next after L154 stays on Alpine Trials")
	eq(finale.world_completed, "", "L154 no longer completes the expanded Alpine Trials page")


func test_alpine_trials_continues_after_level_154() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 154]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(640)
	state.upgrades.power = 2
	for id in range(1, 154):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(155), false, "L155 requires a win on L154")
	var clear: Dictionary = p.commit_level_result("clear-154", 154, 3, 2)
	eq(clear.next_level, 155, "Next after L154 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L154")
	eq(clear.world_unlocked, "", "clearing L154 unlocks a level on the same page")

	old.apply_win(state, 154, 3, 2)
	eq(int(state.highest_unlocked_level), 154, "the old campaign capped its stored unlock at L154")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 155, "a completed L154 save resumes at L155")
	eq(grown.get_world_of_level(155), "alpine_trials", "L155 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 640, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-154", 154, 2, 3)
	eq(replay.next_level, 155, "replaying L154 returns to L155")
	eq(grown.get_highest_unlocked_level(), 155, "replaying L154 keeps the resumed unlock")
	eq(grown.get_best_stars(154), 3, "the earlier L154 stars are retained")
	eq(grown.get_best_shots(154), 2, "the earlier L154 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-155", 155, 3, 2)
	eq(finale.ok, true, "the L155 result is saved")
	eq(finale.next_level, 156, "Next after L155 stays on Alpine Trials")
	eq(finale.world_completed, "", "L155 no longer completes the expanded Alpine Trials page")


func test_alpine_trials_continues_after_level_155() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 155]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(640)
	state.upgrades.power = 2
	for id in range(1, 155):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(156), false, "L156 requires a win on L155")
	var clear: Dictionary = p.commit_level_result("clear-155", 155, 3, 2)
	eq(clear.next_level, 156, "Next after L155 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L155")
	eq(clear.world_unlocked, "", "clearing L155 unlocks a level on the same page")

	old.apply_win(state, 155, 3, 2)
	eq(int(state.highest_unlocked_level), 155, "the old campaign capped its stored unlock at L155")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 156, "a completed L155 save resumes at L156")
	eq(grown.get_world_of_level(156), "alpine_trials", "L156 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 640, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-155", 155, 2, 3)
	eq(replay.next_level, 156, "replaying L155 returns to L156")
	eq(grown.get_highest_unlocked_level(), 156, "replaying L155 keeps the resumed unlock")
	eq(grown.get_best_stars(155), 3, "the earlier L155 stars are retained")
	eq(grown.get_best_shots(155), 2, "the earlier L155 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-156", 156, 3, 2)
	eq(finale.ok, true, "the L156 result is saved")
	eq(finale.next_level, 157, "Next after L156 stays on Alpine Trials")
	eq(finale.world_completed, "", "L156 no longer completes the expanded Alpine Trials page")


func test_alpine_trials_continues_after_level_156() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 156]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(640)
	state.upgrades.power = 2
	for id in range(1, 156):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(157), false, "L157 requires a win on L156")
	var clear: Dictionary = p.commit_level_result("clear-156", 156, 3, 2)
	eq(clear.next_level, 157, "Next after L156 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L156")
	eq(clear.world_unlocked, "", "clearing L156 unlocks a level on the same page")

	old.apply_win(state, 156, 3, 2)
	eq(int(state.highest_unlocked_level), 156, "the old campaign capped its stored unlock at L156")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 157, "a completed L156 save resumes at L157")
	eq(grown.get_world_of_level(157), "alpine_trials", "L157 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 640, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-156", 156, 2, 3)
	eq(replay.next_level, 157, "replaying L156 returns to L157")
	eq(grown.get_highest_unlocked_level(), 157, "replaying L156 keeps the resumed unlock")
	eq(grown.get_best_stars(156), 3, "the earlier L156 stars are retained")
	eq(grown.get_best_shots(156), 2, "the earlier L156 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-157", 157, 3, 2)
	eq(finale.ok, true, "the L157 result is saved")
	eq(finale.next_level, 158, "Next after L157 stays on Alpine Trials")
	eq(finale.world_completed, "", "L157 no longer completes the expanded Alpine Trials page")


func test_alpine_trials_continues_after_level_157() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 157]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(640)
	state.upgrades.power = 2
	for id in range(1, 157):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(158), false, "L158 requires a win on L157")
	var clear: Dictionary = p.commit_level_result("clear-157", 157, 3, 2)
	eq(clear.next_level, 158, "Next after L157 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L157")
	eq(clear.world_unlocked, "", "clearing L157 unlocks a level on the same page")

	old.apply_win(state, 157, 3, 2)
	eq(int(state.highest_unlocked_level), 157, "the old campaign capped its stored unlock at L157")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 158, "a completed L157 save resumes at L158")
	eq(grown.get_world_of_level(158), "alpine_trials", "L158 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 640, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-157", 157, 2, 3)
	eq(replay.next_level, 158, "replaying L157 returns to L158")
	eq(grown.get_highest_unlocked_level(), 158, "replaying L157 keeps the resumed unlock")
	eq(grown.get_best_stars(157), 3, "the earlier L157 stars are retained")
	eq(grown.get_best_shots(157), 2, "the earlier L157 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-158", 158, 3, 2)
	eq(finale.ok, true, "the L158 result is saved")
	eq(finale.next_level, 159, "Next after L158 stays on Alpine Trials")
	eq(finale.world_completed, "", "L158 no longer completes the expanded Alpine Trials page")


func test_alpine_trials_continues_after_level_158() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 158]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(640)
	state.upgrades.power = 2
	for id in range(1, 158):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(159), false, "L159 requires a win on L158")
	var clear: Dictionary = p.commit_level_result("clear-158", 158, 3, 2)
	eq(clear.next_level, 159, "Next after L158 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L158")
	eq(clear.world_unlocked, "", "clearing L158 unlocks a level on the same page")

	old.apply_win(state, 158, 3, 2)
	eq(int(state.highest_unlocked_level), 158, "the old campaign capped its stored unlock at L158")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 159, "a completed L158 save resumes at L159")
	eq(grown.get_world_of_level(159), "alpine_trials", "L159 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 640, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-158", 158, 2, 3)
	eq(replay.next_level, 159, "replaying L158 returns to L159")
	eq(grown.get_highest_unlocked_level(), 159, "replaying L158 keeps the resumed unlock")
	eq(grown.get_best_stars(158), 3, "the earlier L158 stars are retained")
	eq(grown.get_best_shots(158), 2, "the earlier L158 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-159", 159, 3, 2)
	eq(finale.ok, true, "the L159 result is saved")
	eq(finale.next_level, 160, "Next after L159 stays on Alpine Trials")
	eq(finale.world_completed, "", "L159 no longer completes the expanded Alpine Trials page")


func test_alpine_trials_continues_after_level_159() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 8).duplicate(true)
	var older_trials: Dictionary = older_worlds.back()
	older_trials["levels"] = [141, 159]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(640)
	state.upgrades.power = 2
	for id in range(1, 159):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(160), false, "L160 requires a win on L159")
	var clear: Dictionary = p.commit_level_result("clear-159", 159, 3, 2)
	eq(clear.next_level, 160, "Next after L159 stays on Alpine Trials")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L159")
	eq(clear.world_unlocked, "", "clearing L159 unlocks a level on the same page")

	old.apply_win(state, 159, 3, 2)
	eq(int(state.highest_unlocked_level), 159, "the old campaign capped its stored unlock at L159")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 160, "a completed L159 save resumes at L160")
	eq(grown.get_world_of_level(160), "alpine_trials", "L160 belongs to the existing Alpine Trials page")
	eq(grown.get_world_progress("alpine_trials").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 640, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-159", 159, 2, 3)
	eq(replay.next_level, 160, "replaying L159 returns to L160")
	eq(grown.get_highest_unlocked_level(), 160, "replaying L159 keeps the resumed unlock")
	eq(grown.get_best_stars(159), 3, "the earlier L159 stars are retained")
	eq(grown.get_best_shots(159), 2, "the earlier L159 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-160", 160, 3, 3)
	eq(finale.ok, true, "the L160 result is saved")
	eq(finale.world_completed, "alpine_trials", "L160 completes the Alpine Trials page")
	eq(finale.next_level, 161, "Next after L160 starts Boardwalk Alleys")
	eq(finale.world_unlocked, "boardwalk_alleys", "L160 opens the new chapter")


func test_alpine_trials_unlocks_boardwalk_alleys_on_old_and_new_saves() -> void:
	var p := new_profile()
	var old := ProgressionService.new(p.get_worlds().slice(0, 8))
	var state := SaveRepository.default_data(710)
	state.upgrades.power = 2
	for id in range(1, 160):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.get_current_level(), 160, "L160 remains current until it is cleared")
	eq(p.get_world_progress("alpine_trials").completed, false, "Alpine Trials still ends at L160")
	eq(p.is_level_unlocked(161), false, "L161 requires a win on L160")
	eq(p.is_world_unlocked("boardwalk_alleys"), false, "Boardwalk Alleys is locked before Alpine Trials is complete")
	var clear: Dictionary = p.commit_level_result("clear-160", 160, 3, 3)
	eq(clear.ok, true, "L160 result is saved")
	eq(clear.next_level, 161, "Next after L160 starts Boardwalk Alleys")
	eq(clear.world_completed, "alpine_trials", "L160 completes Alpine Trials")
	eq(clear.world_unlocked, "boardwalk_alleys", "L160 opens the new chapter")
	eq(p.is_world_unlocked("boardwalk_alleys"), true, "Boardwalk Alleys is unlocked after L160")
	old.apply_win(state, 160, 3, 3)
	eq(int(state.highest_unlocked_level), 160, "the old campaign capped its stored unlock at L160")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 161, "a completed L160 save resumes at L161")
	eq(grown.get_world_of_level(161), "boardwalk_alleys", "L161 belongs to Boardwalk Alleys")
	eq(grown.get_world_progress("alpine_trials").completed, true, "Alpine Trials stays completed")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 710, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var next: Dictionary = grown.commit_level_result("clear-161", 161, 3, 2)
	eq(next.ok, true, "the L161 result is saved")
	eq(next.next_level, 162, "Next after L161 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L161")
	eq(grown.get_best_stars(161), 3, "the L161 stars are recorded")


func test_boardwalk_alleys_continues_after_level_161() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 161]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 161):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(162), false, "L162 requires a win on L161")
	var clear: Dictionary = p.commit_level_result("clear-161", 161, 3, 2)
	eq(clear.next_level, 162, "Next after L161 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L161")
	eq(clear.world_unlocked, "", "clearing L161 unlocks a level on the same page")

	old.apply_win(state, 161, 3, 2)
	eq(int(state.highest_unlocked_level), 161, "the old campaign capped its stored unlock at L161")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 162, "a completed L161 save resumes at L162")
	eq(grown.get_world_of_level(162), "boardwalk_alleys", "L162 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-161", 161, 2, 3)
	eq(replay.next_level, 162, "replaying L161 returns to L162")
	eq(grown.get_highest_unlocked_level(), 162, "replaying L161 keeps the resumed unlock")
	eq(grown.get_best_stars(161), 3, "the earlier L161 stars are retained")
	eq(grown.get_best_shots(161), 2, "the earlier L161 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-162", 162, 3, 2)
	eq(next.ok, true, "the L162 result is saved")
	eq(next.next_level, 163, "Next after L162 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L162")
	eq(grown.get_best_stars(162), 3, "the L162 stars are recorded")


func test_boardwalk_alleys_continues_after_level_162() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 162]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 162):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(163), false, "L163 requires a win on L162")
	var clear: Dictionary = p.commit_level_result("clear-162", 162, 3, 2)
	eq(clear.next_level, 163, "Next after L162 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L162")
	eq(clear.world_unlocked, "", "clearing L162 unlocks a level on the same page")

	old.apply_win(state, 162, 3, 2)
	eq(int(state.highest_unlocked_level), 162, "the old campaign capped its stored unlock at L162")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 163, "a completed L162 save resumes at L163")
	eq(grown.get_world_of_level(163), "boardwalk_alleys", "L163 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-162", 162, 2, 3)
	eq(replay.next_level, 163, "replaying L162 returns to L163")
	eq(grown.get_highest_unlocked_level(), 163, "replaying L162 keeps the resumed unlock")
	eq(grown.get_best_stars(162), 3, "the earlier L162 stars are retained")
	eq(grown.get_best_shots(162), 2, "the earlier L162 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-163", 163, 3, 3)
	eq(next.ok, true, "the L163 result is saved")
	eq(next.next_level, 164, "Next after L163 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L163")
	eq(grown.get_best_stars(163), 3, "the L163 stars are recorded")


func test_boardwalk_alleys_continues_after_level_163() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 163]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 163):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(164), false, "L164 requires a win on L163")
	var clear: Dictionary = p.commit_level_result("clear-163", 163, 3, 3)
	eq(clear.next_level, 164, "Next after L163 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L163")
	eq(clear.world_unlocked, "", "clearing L163 unlocks a level on the same page")

	old.apply_win(state, 163, 3, 3)
	eq(int(state.highest_unlocked_level), 163, "the old campaign capped its stored unlock at L163")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 164, "a completed L163 save resumes at L164")
	eq(grown.get_world_of_level(164), "boardwalk_alleys", "L164 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-163", 163, 2, 4)
	eq(replay.next_level, 164, "replaying L163 returns to L164")
	eq(grown.get_highest_unlocked_level(), 164, "replaying L163 keeps the resumed unlock")
	eq(grown.get_best_stars(163), 3, "the earlier L163 stars are retained")
	eq(grown.get_best_shots(163), 3, "the earlier L163 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-164", 164, 3, 3)
	eq(next.ok, true, "the L164 result is saved")
	eq(next.next_level, 165, "Next after L164 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L164")
	eq(grown.get_best_stars(164), 3, "the L164 stars are recorded")


func test_boardwalk_alleys_continues_after_level_164() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 164]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 164):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(165), false, "L165 requires a win on L164")
	var clear: Dictionary = p.commit_level_result("clear-164", 164, 3, 3)
	eq(clear.next_level, 165, "Next after L164 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L164")
	eq(clear.world_unlocked, "", "clearing L164 unlocks a level on the same page")

	old.apply_win(state, 164, 3, 3)
	eq(int(state.highest_unlocked_level), 164, "the old campaign capped its stored unlock at L164")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 165, "a completed L164 save resumes at L165")
	eq(grown.get_world_of_level(165), "boardwalk_alleys", "L165 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-164", 164, 2, 4)
	eq(replay.next_level, 165, "replaying L164 returns to L165")
	eq(grown.get_highest_unlocked_level(), 165, "replaying L164 keeps the resumed unlock")
	eq(grown.get_best_stars(164), 3, "the earlier L164 stars are retained")
	eq(grown.get_best_shots(164), 3, "the earlier L164 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-165", 165, 3, 3)
	eq(next.ok, true, "the L165 result is saved")
	eq(next.next_level, 166, "Next after L165 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L165")
	eq(grown.get_best_stars(165), 3, "the L165 stars are recorded")


func test_boardwalk_alleys_continues_after_level_165() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 165]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 165):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(166), false, "L166 requires a win on L165")
	var clear: Dictionary = p.commit_level_result("clear-165", 165, 3, 3)
	eq(clear.next_level, 166, "Next after L165 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L165")
	eq(clear.world_unlocked, "", "clearing L165 unlocks a level on the same page")

	old.apply_win(state, 165, 3, 3)
	eq(int(state.highest_unlocked_level), 165, "the old campaign capped its stored unlock at L165")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 166, "a completed L165 save resumes at L166")
	eq(grown.get_world_of_level(166), "boardwalk_alleys", "L166 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-165", 165, 2, 4)
	eq(replay.next_level, 166, "replaying L165 returns to L166")
	eq(grown.get_highest_unlocked_level(), 166, "replaying L165 keeps the resumed unlock")
	eq(grown.get_best_stars(165), 3, "the earlier L165 stars are retained")
	eq(grown.get_best_shots(165), 3, "the earlier L165 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-166", 166, 3, 3)
	eq(next.ok, true, "the L166 result is saved")
	eq(next.next_level, 167, "Next after L166 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L166")
	eq(grown.get_best_stars(166), 3, "the L166 stars are recorded")


func test_boardwalk_alleys_continues_after_level_166() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 166]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 166):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(167), false, "L167 requires a win on L166")
	var clear: Dictionary = p.commit_level_result("clear-166", 166, 3, 3)
	eq(clear.next_level, 167, "Next after L166 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L166")
	eq(clear.world_unlocked, "", "clearing L166 unlocks a level on the same page")

	old.apply_win(state, 166, 3, 3)
	eq(int(state.highest_unlocked_level), 166, "the old campaign capped its stored unlock at L166")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 167, "a completed L166 save resumes at L167")
	eq(grown.get_world_of_level(167), "boardwalk_alleys", "L167 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-166", 166, 2, 4)
	eq(replay.next_level, 167, "replaying L166 returns to L167")
	eq(grown.get_highest_unlocked_level(), 167, "replaying L166 keeps the resumed unlock")
	eq(grown.get_best_stars(166), 3, "the earlier L166 stars are retained")
	eq(grown.get_best_shots(166), 3, "the earlier L166 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-167", 167, 3, 3)
	eq(next.ok, true, "the L167 result is saved")
	eq(next.next_level, 168, "Next after L167 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L167")
	eq(grown.get_best_stars(167), 3, "the L167 stars are recorded")


func test_boardwalk_alleys_continues_after_level_167() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 167]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 167):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(168), false, "L168 requires a win on L167")
	var clear: Dictionary = p.commit_level_result("clear-167", 167, 3, 3)
	eq(clear.next_level, 168, "Next after L167 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L167")
	eq(clear.world_unlocked, "", "clearing L167 unlocks a level on the same page")

	old.apply_win(state, 167, 3, 3)
	eq(int(state.highest_unlocked_level), 167, "the old campaign capped its stored unlock at L167")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 168, "a completed L167 save resumes at L168")
	eq(grown.get_world_of_level(168), "boardwalk_alleys", "L168 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-167", 167, 2, 4)
	eq(replay.next_level, 168, "replaying L167 returns to L168")
	eq(grown.get_highest_unlocked_level(), 168, "replaying L167 keeps the resumed unlock")
	eq(grown.get_best_stars(167), 3, "the earlier L167 stars are retained")
	eq(grown.get_best_shots(167), 3, "the earlier L167 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-168", 168, 3, 3)
	eq(next.ok, true, "the L168 result is saved")
	eq(next.next_level, 169, "Next after L168 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L168")
	eq(grown.get_best_stars(168), 3, "the L168 stars are recorded")


func test_boardwalk_alleys_continues_after_level_168() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 168]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 168):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(169), false, "L169 requires a win on L168")
	var clear: Dictionary = p.commit_level_result("clear-168", 168, 3, 3)
	eq(clear.next_level, 169, "Next after L168 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L168")
	eq(clear.world_unlocked, "", "clearing L168 unlocks a level on the same page")

	old.apply_win(state, 168, 3, 3)
	eq(int(state.highest_unlocked_level), 168, "the old campaign capped its stored unlock at L168")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 169, "a completed L168 save resumes at L169")
	eq(grown.get_world_of_level(169), "boardwalk_alleys", "L169 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-168", 168, 2, 4)
	eq(replay.next_level, 169, "replaying L168 returns to L169")
	eq(grown.get_highest_unlocked_level(), 169, "replaying L168 keeps the resumed unlock")
	eq(grown.get_best_stars(168), 3, "the earlier L168 stars are retained")
	eq(grown.get_best_shots(168), 3, "the earlier L168 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-169", 169, 3, 3)
	eq(next.ok, true, "the L169 result is saved")
	eq(next.next_level, 170, "Next after L169 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L169")
	eq(grown.get_best_stars(169), 3, "the L169 stars are recorded")


func test_boardwalk_alleys_continues_after_level_169() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 169]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 169):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(170), false, "L170 requires a win on L169")
	var clear: Dictionary = p.commit_level_result("clear-169", 169, 3, 3)
	eq(clear.next_level, 170, "Next after L169 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L169")
	eq(clear.world_unlocked, "", "clearing L169 unlocks a level on the same page")

	old.apply_win(state, 169, 3, 3)
	eq(int(state.highest_unlocked_level), 169, "the old campaign capped its stored unlock at L169")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 170, "a completed L169 save resumes at L170")
	eq(grown.get_world_of_level(170), "boardwalk_alleys", "L170 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-169", 169, 2, 4)
	eq(replay.next_level, 170, "replaying L169 returns to L170")
	eq(grown.get_highest_unlocked_level(), 170, "replaying L169 keeps the resumed unlock")
	eq(grown.get_best_stars(169), 3, "the earlier L169 stars are retained")
	eq(grown.get_best_shots(169), 3, "the earlier L169 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-170", 170, 3, 3)
	eq(next.ok, true, "the L170 result is saved")
	eq(next.next_level, 171, "Next after L170 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L170")
	eq(grown.get_best_stars(170), 3, "the L170 stars are recorded")


func test_boardwalk_alleys_continues_after_level_170() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 170]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 170):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(171), false, "L171 requires a win on L170")
	var clear: Dictionary = p.commit_level_result("clear-170", 170, 3, 3)
	eq(clear.next_level, 171, "Next after L170 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L170")
	eq(clear.world_unlocked, "", "clearing L170 unlocks a level on the same page")

	old.apply_win(state, 170, 3, 3)
	eq(int(state.highest_unlocked_level), 170, "the old campaign capped its stored unlock at L170")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 171, "a completed L170 save resumes at L171")
	eq(grown.get_world_of_level(171), "boardwalk_alleys", "L171 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-170", 170, 2, 4)
	eq(replay.next_level, 171, "replaying L170 returns to L171")
	eq(grown.get_highest_unlocked_level(), 171, "replaying L170 keeps the resumed unlock")
	eq(grown.get_best_stars(170), 3, "the earlier L170 stars are retained")
	eq(grown.get_best_shots(170), 3, "the earlier L170 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-171", 171, 3, 3)
	eq(next.ok, true, "the L171 result is saved")
	eq(next.next_level, 172, "Next after L171 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L171")
	eq(grown.get_best_stars(171), 3, "the L171 stars are recorded")


func test_boardwalk_alleys_continues_after_level_171() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 171]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 171):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(172), false, "L172 requires a win on L171")
	var clear: Dictionary = p.commit_level_result("clear-171", 171, 3, 3)
	eq(clear.next_level, 172, "Next after L171 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L171")
	eq(clear.world_unlocked, "", "clearing L171 unlocks a level on the same page")

	old.apply_win(state, 171, 3, 3)
	eq(int(state.highest_unlocked_level), 171, "the old campaign capped its stored unlock at L171")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 172, "a completed L171 save resumes at L172")
	eq(grown.get_world_of_level(172), "boardwalk_alleys", "L172 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-171", 171, 2, 4)
	eq(replay.next_level, 172, "replaying L171 returns to L172")
	eq(grown.get_highest_unlocked_level(), 172, "replaying L171 keeps the resumed unlock")
	eq(grown.get_best_stars(171), 3, "the earlier L171 stars are retained")
	eq(grown.get_best_shots(171), 3, "the earlier L171 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-172", 172, 3, 3)
	eq(next.ok, true, "the L172 result is saved")
	eq(next.next_level, 173, "Next after L172 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L172")
	eq(grown.get_best_stars(172), 3, "the L172 stars are recorded")


func test_boardwalk_alleys_continues_after_level_172() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 172]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 172):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(173), false, "L173 requires a win on L172")
	var clear: Dictionary = p.commit_level_result("clear-172", 172, 3, 3)
	eq(clear.next_level, 173, "Next after L172 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L172")
	eq(clear.world_unlocked, "", "clearing L172 unlocks a level on the same page")

	old.apply_win(state, 172, 3, 3)
	eq(int(state.highest_unlocked_level), 172, "the old campaign capped its stored unlock at L172")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 173, "a completed L172 save resumes at L173")
	eq(grown.get_world_of_level(173), "boardwalk_alleys", "L173 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-172", 172, 2, 4)
	eq(replay.next_level, 173, "replaying L172 returns to L173")
	eq(grown.get_highest_unlocked_level(), 173, "replaying L172 keeps the resumed unlock")
	eq(grown.get_best_stars(172), 3, "the earlier L172 stars are retained")
	eq(grown.get_best_shots(172), 3, "the earlier L172 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-173", 173, 3, 3)
	eq(next.ok, true, "the L173 result is saved")
	eq(next.next_level, 174, "Next after L173 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L173")
	eq(grown.get_best_stars(173), 3, "the L173 stars are recorded")


func test_boardwalk_alleys_continues_after_level_173() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 173]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 173):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(174), false, "L174 requires a win on L173")
	var clear: Dictionary = p.commit_level_result("clear-173", 173, 3, 3)
	eq(clear.next_level, 174, "Next after L173 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L173")
	eq(clear.world_unlocked, "", "clearing L173 unlocks a level on the same page")

	old.apply_win(state, 173, 3, 3)
	eq(int(state.highest_unlocked_level), 173, "the old campaign capped its stored unlock at L173")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 174, "a completed L173 save resumes at L174")
	eq(grown.get_world_of_level(174), "boardwalk_alleys", "L174 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-173", 173, 2, 4)
	eq(replay.next_level, 174, "replaying L173 returns to L174")
	eq(grown.get_highest_unlocked_level(), 174, "replaying L173 keeps the resumed unlock")
	eq(grown.get_best_stars(173), 3, "the earlier L173 stars are retained")
	eq(grown.get_best_shots(173), 3, "the earlier L173 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-174", 174, 3, 4)
	eq(next.ok, true, "the L174 result is saved")
	eq(next.next_level, 175, "Next after L174 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L174")
	eq(grown.get_best_stars(174), 3, "the L174 stars are recorded")


func test_boardwalk_alleys_continues_after_level_174() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 174]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 174):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(175), false, "L175 requires a win on L174")
	var clear: Dictionary = p.commit_level_result("clear-174", 174, 3, 4)
	eq(clear.next_level, 175, "Next after L174 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L174")
	eq(clear.world_unlocked, "", "clearing L174 unlocks a level on the same page")

	old.apply_win(state, 174, 3, 4)
	eq(int(state.highest_unlocked_level), 174, "the old campaign capped its stored unlock at L174")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 175, "a completed L174 save resumes at L175")
	eq(grown.get_world_of_level(175), "boardwalk_alleys", "L175 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-174", 174, 2, 5)
	eq(replay.next_level, 175, "replaying L174 returns to L175")
	eq(grown.get_highest_unlocked_level(), 175, "replaying L174 keeps the resumed unlock")
	eq(grown.get_best_stars(174), 3, "the earlier L174 stars are retained")
	eq(grown.get_best_shots(174), 4, "the earlier L174 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-175", 175, 3, 3)
	eq(next.ok, true, "the L175 result is saved")
	eq(next.next_level, 176, "Next after L175 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L175")
	eq(grown.get_best_stars(175), 3, "the L175 stars are recorded")


func test_boardwalk_alleys_continues_after_level_175() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 175]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 175):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(176), false, "L176 requires a win on L175")
	var clear: Dictionary = p.commit_level_result("clear-175", 175, 3, 3)
	eq(clear.next_level, 176, "Next after L175 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L175")
	eq(clear.world_unlocked, "", "clearing L175 unlocks a level on the same page")

	old.apply_win(state, 175, 3, 3)
	eq(int(state.highest_unlocked_level), 175, "the old campaign capped its stored unlock at L175")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 176, "a completed L175 save resumes at L176")
	eq(grown.get_world_of_level(176), "boardwalk_alleys", "L176 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-175", 175, 2, 4)
	eq(replay.next_level, 176, "replaying L175 returns to L176")
	eq(grown.get_highest_unlocked_level(), 176, "replaying L175 keeps the resumed unlock")
	eq(grown.get_best_stars(175), 3, "the earlier L175 stars are retained")
	eq(grown.get_best_shots(175), 3, "the earlier L175 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-176", 176, 3, 3)
	eq(next.ok, true, "the L176 result is saved")
	eq(next.next_level, 177, "Next after L176 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L176")
	eq(grown.get_best_stars(176), 3, "the L176 stars are recorded")


func test_boardwalk_alleys_continues_after_level_176() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 176]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 176):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(177), false, "L177 requires a win on L176")
	var clear: Dictionary = p.commit_level_result("clear-176", 176, 3, 3)
	eq(clear.next_level, 177, "Next after L176 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L176")
	eq(clear.world_unlocked, "", "clearing L176 unlocks a level on the same page")

	old.apply_win(state, 176, 3, 3)
	eq(int(state.highest_unlocked_level), 176, "the old campaign capped its stored unlock at L176")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 177, "a completed L176 save resumes at L177")
	eq(grown.get_world_of_level(177), "boardwalk_alleys", "L177 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-176", 176, 2, 4)
	eq(replay.next_level, 177, "replaying L176 returns to L177")
	eq(grown.get_highest_unlocked_level(), 177, "replaying L176 keeps the resumed unlock")
	eq(grown.get_best_stars(176), 3, "the earlier L176 stars are retained")
	eq(grown.get_best_shots(176), 3, "the earlier L176 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-177", 177, 3, 3)
	eq(next.ok, true, "the L177 result is saved")
	eq(next.next_level, 178, "Next after L177 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L177")
	eq(grown.get_best_stars(177), 3, "the L177 stars are recorded")


func test_boardwalk_alleys_continues_after_level_177() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 177]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 177):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(178), false, "L178 requires a win on L177")
	var clear: Dictionary = p.commit_level_result("clear-177", 177, 3, 3)
	eq(clear.next_level, 178, "Next after L177 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L177")
	eq(clear.world_unlocked, "", "clearing L177 unlocks a level on the same page")

	old.apply_win(state, 177, 3, 3)
	eq(int(state.highest_unlocked_level), 177, "the old campaign capped its stored unlock at L177")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 178, "a completed L177 save resumes at L178")
	eq(grown.get_world_of_level(178), "boardwalk_alleys", "L178 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-177", 177, 2, 4)
	eq(replay.next_level, 178, "replaying L177 returns to L178")
	eq(grown.get_highest_unlocked_level(), 178, "replaying L177 keeps the resumed unlock")
	eq(grown.get_best_stars(177), 3, "the earlier L177 stars are retained")
	eq(grown.get_best_shots(177), 3, "the earlier L177 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-178", 178, 3, 3)
	eq(next.ok, true, "the L178 result is saved")
	eq(next.next_level, 179, "Next after L178 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L178")
	eq(grown.get_best_stars(178), 3, "the L178 stars are recorded")


func test_boardwalk_alleys_continues_after_level_178() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 178]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(720)
	state.upgrades.power = 2
	for id in range(1, 178):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(179), false, "L179 requires a win on L178")
	var clear: Dictionary = p.commit_level_result("clear-178", 178, 3, 3)
	eq(clear.next_level, 179, "Next after L178 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L178")
	eq(clear.world_unlocked, "", "clearing L178 unlocks a level on the same page")

	old.apply_win(state, 178, 3, 3)
	eq(int(state.highest_unlocked_level), 178, "the old campaign capped its stored unlock at L178")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 179, "a completed L178 save resumes at L179")
	eq(grown.get_world_of_level(179), "boardwalk_alleys", "L179 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 720, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-178", 178, 2, 4)
	eq(replay.next_level, 179, "replaying L178 returns to L179")
	eq(grown.get_highest_unlocked_level(), 179, "replaying L178 keeps the resumed unlock")
	eq(grown.get_best_stars(178), 3, "the earlier L178 stars are retained")
	eq(grown.get_best_shots(178), 3, "the earlier L178 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-179", 179, 3, 3)
	eq(next.ok, true, "the L179 result is saved")
	eq(next.next_level, 180, "Next after L179 stays on Boardwalk Alleys")
	eq(next.world_completed, "", "Boardwalk Alleys remains in progress after L179")
	eq(grown.get_best_stars(179), 3, "the L179 stars are recorded")


func test_boardwalk_alleys_continues_after_level_179() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 9).duplicate(true)
	var older_alleys: Dictionary = older_worlds.back()
	older_alleys["levels"] = [161, 179]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(760)
	state.upgrades.power = 2
	for id in range(1, 179):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(180), false, "L180 requires a win on L179")
	var clear: Dictionary = p.commit_level_result("clear-179", 179, 3, 3)
	eq(clear.next_level, 180, "Next after L179 stays on Boardwalk Alleys")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L179")
	eq(clear.world_unlocked, "", "clearing L179 unlocks a level on the same page")

	old.apply_win(state, 179, 3, 3)
	eq(int(state.highest_unlocked_level), 179, "the old campaign capped its stored unlock at L179")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 180, "a completed L179 save resumes at L180")
	eq(grown.get_world_of_level(180), "boardwalk_alleys", "L180 belongs to the existing Boardwalk Alleys page")
	eq(grown.get_world_progress("boardwalk_alleys").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 760, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-179", 179, 2, 4)
	eq(replay.next_level, 180, "replaying L179 returns to L180")
	eq(grown.get_highest_unlocked_level(), 180, "replaying L179 keeps the resumed unlock")
	eq(grown.get_best_stars(179), 3, "the earlier L179 stars are retained")
	eq(grown.get_best_shots(179), 3, "the earlier L179 best shot count is retained")
	var finale: Dictionary = grown.commit_level_result("clear-180", 180, 3, 4)
	eq(finale.ok, true, "the L180 result is saved")
	eq(finale.world_completed, "boardwalk_alleys", "L180 completes the Boardwalk Alleys page")
	eq(finale.next_level, 181, "Next after L180 starts Harbor Load Line")
	eq(finale.world_unlocked, "harbor_load_line", "L180 opens the new chapter")
	eq(grown.get_best_stars(180), 3, "the L180 stars are recorded")


func test_boardwalk_alleys_unlocks_harbor_load_line_on_old_and_new_saves() -> void:
	var p := new_profile()
	var old := ProgressionService.new(p.get_worlds().slice(0, 9))
	var state := SaveRepository.default_data(780)
	state.upgrades.power = 2
	for id in range(1, 180):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.get_current_level(), 180, "L180 remains current until it is cleared")
	eq(p.get_world_progress("boardwalk_alleys").completed, false, "Boardwalk Alleys still ends at L180")
	eq(p.is_level_unlocked(181), false, "L181 requires a win on L180")
	eq(p.is_world_unlocked("harbor_load_line"), false, "Harbor Load Line is locked before Boardwalk Alleys is complete")
	var clear: Dictionary = p.commit_level_result("clear-180", 180, 3, 4)
	eq(clear.ok, true, "L180 result is saved")
	eq(clear.next_level, 181, "Next after L180 starts Harbor Load Line")
	eq(clear.world_completed, "boardwalk_alleys", "L180 completes Boardwalk Alleys")
	eq(clear.world_unlocked, "harbor_load_line", "L180 opens the new chapter")
	eq(p.is_world_unlocked("harbor_load_line"), true, "Harbor Load Line is unlocked after L180")
	old.apply_win(state, 180, 3, 4)
	eq(int(state.highest_unlocked_level), 180, "the old campaign capped its stored unlock at L180")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 181, "a completed L180 save resumes at L181")
	eq(grown.get_world_of_level(181), "harbor_load_line", "L181 belongs to Harbor Load Line")
	eq(grown.get_world_progress("boardwalk_alleys").completed, true, "Boardwalk Alleys stays completed")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 780, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var next: Dictionary = grown.commit_level_result("clear-181", 181, 3, 2)
	eq(next.ok, true, "the L181 result is saved")
	eq(next.next_level, 182, "Next after L181 stays on Harbor Load Line")
	eq(next.world_completed, "", "Harbor Load Line remains in progress after L181")
	eq(grown.get_best_stars(181), 3, "the L181 stars are recorded")


func test_harbor_load_line_continues_after_level_181() -> void:
	var p := new_profile()
	var older_worlds: Array = p.get_worlds().slice(0, 10).duplicate(true)
	var older_load_line: Dictionary = older_worlds.back()
	older_load_line["levels"] = [181, 181]
	var old := ProgressionService.new(older_worlds)
	var state := SaveRepository.default_data(800)
	state.upgrades.power = 2
	for id in range(1, 181):
		old.apply_win(state, id, 1, 8)
	p.debug_set_state(state.duplicate(true))
	eq(p.is_level_unlocked(182), false, "L182 requires a win on L181")
	var clear: Dictionary = p.commit_level_result("clear-181", 181, 3, 2)
	eq(clear.next_level, 182, "Next after L181 stays on Harbor Load Line")
	eq(clear.world_completed, "", "the expanded chapter remains in progress after L181")
	eq(clear.world_unlocked, "", "clearing L181 unlocks a level on the same page")

	old.apply_win(state, 181, 3, 2)
	eq(int(state.highest_unlocked_level), 181, "the old campaign capped its stored unlock at L181")
	var path := tmp_dir() + "/save.json"
	write_text(path, JSON.stringify(state))
	var grown := new_profile(path)
	eq(grown.get_current_level(), 182, "a completed L181 save resumes at L182")
	eq(grown.get_world_of_level(182), "harbor_load_line", "L182 belongs to the existing Harbor Load Line page")
	eq(grown.get_world_progress("harbor_load_line").completed, false, "the resumed chapter still has a level to clear")
	eq(grown.get_save_snapshot()["levels"], state["levels"], "all existing best results are preserved")
	eq(grown.get_coins(), 800, "the saved balance is retained")
	eq(grown.get_power_level(), 2, "the saved upgrade is retained")
	var replay: Dictionary = grown.commit_level_result("replay-181", 181, 2, 3)
	eq(replay.next_level, 182, "replaying L181 returns to L182")
	eq(grown.get_highest_unlocked_level(), 182, "replaying L181 keeps the resumed unlock")
	eq(grown.get_best_stars(181), 3, "the earlier L181 stars are retained")
	eq(grown.get_best_shots(181), 2, "the earlier L181 best shot count is retained")
	var next: Dictionary = grown.commit_level_result("clear-182", 182, 3, 2)
	eq(next.ok, true, "the L182 result is saved")
	eq(next.world_completed, "harbor_load_line", "L182 completes the current two-level Harbor Load Line page")
	eq(next.next_level, 0, "L182 is the last campaign level for now, so there is no Next")
	eq(grown.get_best_stars(182), 3, "the L182 stars are recorded")
