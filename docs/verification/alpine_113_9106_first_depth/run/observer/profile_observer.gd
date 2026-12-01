extends SceneTree
## Frozen stock first-depth opening shortlist observation. Usage: -- 9106 9106 6

const Solver := preload("res://opening_profile_trace/solver_observer.gd")
const LEVEL := 9106
const PROFILE_AMMO := 6
const FIXTURE := "res://tests/gameplay/levels/level_9106.json"
const FIXTURE_SHA256 := "6e781a69097e5b650d36c01b4ee55220d496d218ab32be0d80f78894e9e8f2c1"
const KNOWN_AIM := Vector3(-0.32048702239990234, 2.6196181774139404, -0.44904518127441406)
const KNOWN_AIM_F32_BE := "bea416e04027a7d3bee5e940"


func _initialize() -> void:
	if OS.get_cmdline_user_args() != PackedStringArray(["9106", "9106", "6"]):
		printerr("Frozen first-depth observation expects 9106 9106 6")
		quit(2)
		return
	if not _fixture_matches():
		printerr("Expected the frozen unshadowed 113/9106 ordinary fixture")
		quit(2)
		return
	var catalog := ProductCatalog.load_default()
	var loaded := LevelLoader.load_level(LEVEL, catalog)
	if not loaded["ok"]:
		printerr("Frozen profile fixture could not be loaded")
		quit(2)
		return
	var level: LevelDefinition = loaded["level"]
	if level.id != LEVEL or level.source_path != FIXTURE or level.counting_item_count() != 7:
		printerr("Frozen profile fixture controls differ")
		quit(2)
		return
	var solver := Solver.new(self)
	solver.beam_width = 2
	solver.offsets_per_body = 3
	solver.extra_options = {"goal_required": 999, "base_shots_override": PROFILE_AMMO}
	var result: Dictionary = await solver.solve(LEVEL, 1)
	if result.has("error") or solver.observed_root.is_empty() or not _fixture_matches():
		printerr("Incomplete stock first-depth observation: ", result.get("error", "fixture or root differs"))
		quit(2)
		return
	var report := _report(solver, level, result)
	print("FIRST_DEPTH_PROFILE ", JSON.stringify(report, "", true, true))
	quit(0)


func _fixture_matches() -> bool:
	LevelLoader.reload_index()
	return LevelLoader.level_path(LEVEL) == FIXTURE and FileAccess.get_sha256(FIXTURE) == FIXTURE_SHA256


func _xyz(aim: Vector3) -> Array:
	return [aim.x, aim.y, aim.z]


func _state_fields(state: Dictionary) -> Dictionary:
	return {
		"removed": state["removed"], "won": state["won"], "lost": state["lost"],
		"score": state["score"], "shots_used": state["shots_used"], "all_fired": state["all_fired"],
	}


func _exact_fields(state: Dictionary) -> Dictionary:
	var fields := _state_fields(state)
	fields.merge({
		"required": state["required"], "stars": state["stars"], "flow": state["flow"],
		"ticks": state["ticks"], "queued_fired": state["queued_fired"],
	})
	return fields


func _report(solver: Solver, level: LevelDefinition, result: Dictionary) -> Dictionary:
	var candidates: Array = []
	var ranked_ordinals: Array = []
	var skipped: Array = []
	var attempts: Array = []
	var ordinal_by_aim := {}
	var rank_by_aim := {}
	var attempt_by_aim := {}
	for candidate: Dictionary in solver.candidate_order:
		var aim: Vector3 = candidate["shots"][0]
		var ordinal := candidates.size() + 1
		ordinal_by_aim[aim] = ordinal
		var row := _state_fields(candidate)
		row.merge({"ordinal": ordinal, "aim": _xyz(aim)})
		candidates.append(row)
	for candidate: Dictionary in solver.ranked_order:
		var aim: Vector3 = candidate["shots"][0]
		rank_by_aim[aim] = ranked_ordinals.size() + 1
		ranked_ordinals.append(ordinal_by_aim[aim])
	for candidate: Dictionary in solver.skipped_losses:
		skipped.append(rank_by_aim[candidate["shots"][0]])
	for attempt: Dictionary in solver.exact_attempts:
		var aim: Vector3 = attempt["predicted"]["shots"][0]
		var row := _exact_fields(attempt["exact"])
		row.merge({"rank": rank_by_aim[aim], "ordinal": ordinal_by_aim[aim], "aim": _xyz(aim)})
		attempt_by_aim[aim] = attempts.size() + 1
		attempts.append(row)
	var before_rank: Variant = null
	if not solver.stop_before.is_empty():
		before_rank = rank_by_aim[solver.stop_before["shots"][0]]
	var profile_left: Array = []
	for roster: PackedStringArray in solver.profile_left:
		profile_left.append(Array(roster))
	return {
		"status": "complete", "seed": 113, "level": LEVEL, "fixture_sha256": FIXTURE_SHA256,
		"controls": {
			"depth_limit": 1, "lite": true, "profile_goal_override": solver.extra_options["goal_required"],
			"profile_ammo_override": solver.extra_options["base_shots_override"],
			"draft_required": level.goal_required, "counting_supply": level.counting_item_count(),
			"beam": solver.beam_width, "offsets": solver.offsets_per_body,
			"batch_size": solver.batch_size, "max_candidates": solver.max_candidates,
			"jitter": solver.jitter, "jitter_seed": solver.jitter_seed,
		},
		"root": _exact_fields(solver.observed_root), "candidates": candidates, "ranked_ordinals": ranked_ordinals,
		"skipped_predicted_loss_ranks": skipped, "exact_attempts": attempts,
		"stop": {"reason": solver.stop_reason, "before_rank": before_rank},
		"charges": {"root": 1, "candidate": candidates.size(), "exact": attempts.size(), "total": result["sims"]},
		"profile": solver.profile, "profile_left": profile_left,
		"known_aim": {
			"aim": _xyz(KNOWN_AIM), "f32_be_hex": KNOWN_AIM_F32_BE,
			"ordinal": ordinal_by_aim.get(KNOWN_AIM), "rank": rank_by_aim.get(KNOWN_AIM),
			"exact_attempt": attempt_by_aim.get(KNOWN_AIM),
		},
	}
