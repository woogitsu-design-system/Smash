extends SceneTree
## Level-design helper (not a test): "how many products can the base cannon remove with N shots?"
## Runs the solver with the goal overridden to "remove everything that counts", so the search never
## stops early, and prints the best removed count after each shot. Use it to pick `required` and
## the star thresholds of a new layout.
##   godot --headless --fixed-fps 60 -s res://tools/gameplay/removal_profile.gd -- <first> [last] [max_shots=6]
## Env: SOLVE_BEAM (default 2), SOLVE_OFFSETS (default 3)

const Solver := preload("res://opener_trace/solver_observer.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 4 or args.slice(0, 3) != PackedStringArray(["9115", "9115", "7"]):
		printerr("Usage: -- 9115 9115 7 NEW_PROFILE_PATH")
		quit(2)
		return
	var fixture_sha := FileAccess.get_sha256(LevelLoader.level_path(9115))
	if fixture_sha != "1cefb6a56644fe9056abe3956ac762764bc455c0b8e035d50cec9a11f300b241" or FileAccess.file_exists(args[3]):
		printerr("Expected frozen seed-119 ground fixture and a new profile file")
		quit(2)
		return
	var max_shots := int(args[2]) if args.size() > 2 else 6
	var catalog := ProductCatalog.load_default()
	for level_id in LevelLoader.ids_from_args(args.slice(0, 2)):
		var lres := LevelLoader.load_level(level_id, catalog)
		if not lres["ok"]:
			print("L%02d invalid: %s" % [level_id, lres["errors"]])
			continue
		var level: LevelDefinition = lres["level"]
		var solver := Solver.new(self)
		solver.beam_width = int(_env("SOLVE_BEAM", "2"))
		solver.offsets_per_body = int(_env("SOLVE_OFFSETS", "3"))
		solver.extra_options = {"goal_required": 999, "base_shots_override": max_shots}
		if solver.beam_width != 2 or solver.offsets_per_body != 3:
			printerr("Expected the frozen stock-profile setting")
			quit(2)
			return
		var t0 := Time.get_ticks_msec()
		var res: Dictionary = await solver.solve(level_id, max_shots)
		var parts := PackedStringArray()
		for v: Vector3 in res.get("shots", []):
			parts.append("(%.2f,%.2f,%.2f)" % [v.x, v.y, v.z])
		print("PROFILE L%02d objects=%d counting=%d required=%d stars=%d/%d  removed-after-shot=%s  (%d sims, %.0fs)  %s" % [
			level_id, level.items.size(), level.counting_item_count(), level.goal_required, level.three_star_max_shots,
			level.two_star_max_shots, str(solver.profile), res.get("sims", 0), (Time.get_ticks_msec() - t0) / 1000.0, " ".join(parts)])
		if _env("PROFILE_LEFT", "1") == "1":
			for i in solver.profile_left.size():
				print("     after shot %d left on the table: %s" % [i + 1, " ".join(solver.profile_left[i])])
		var all_left: Array = []
		for roster: PackedStringArray in solver.profile_left:
			all_left.append(Array(roster))
		var updates := solver.depth_one_updates
		var witness: Dictionary = updates.back() if not updates.is_empty() else {}
		var receipt := {"seed": 119, "level": level_id, "fixture_sha256": fixture_sha, "lite": true,
				"profile_budget": max_shots, "expected_profile_override": solver.extra_options,
				"beam": solver.beam_width, "offsets": solver.offsets_per_body, "batch_size": solver.batch_size,
				"max_candidates": solver.max_candidates, "jitter": solver.jitter, "jitter_seed": solver.jitter_seed,
				"counting_supply": level.counting_item_count(), "draft_required": level.goal_required,
				"profile": solver.profile, "profile_left": all_left, "search_sims": res.get("sims", 0),
				"depth_one_updates": updates, "witness": witness,
				"shots": [witness["aim"]] if not witness.is_empty() else []}
		var out := FileAccess.open(args[3], FileAccess.WRITE)
		if out == null:
			printerr("Cannot write opening witness")
			quit(2)
			return
		out.store_string(JSON.stringify(receipt, " ", true, true) + "\n")
		var written := out.get_error() == OK
		out.close()
		if not written:
			printerr("Incomplete opening witness file")
			quit(2)
			return
	quit(0)


func _env(key: String, default_value: String) -> String:
	var v := OS.get_environment(key)
	return v if v != "" else default_value
