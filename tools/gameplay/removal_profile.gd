extends SceneTree
## Level-design helper (not a test): "how many products can the base cannon remove with N shots?"
## Runs the solver with the goal overridden to "remove everything that counts" and prints the
## best removed count at each depth. The search ends on victory, exhaustion, or the shot horizon.
## Use the profile to pick `required` and the star thresholds of a new layout.
##   godot --headless --fixed-fps 60 -s res://tools/gameplay/removal_profile.gd -- <first> [last] [max_shots=6]
## Env: SOLVE_BEAM (default 2), SOLVE_OFFSETS (default 3), PROFILE_WITNESS=1 (exact aims per depth)

const Solver := preload("res://tests/gameplay/support/solver.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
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
		solver.capture_profile_witnesses = _env("PROFILE_WITNESS", "0") == "1"
		solver.extra_options = {"goal_required": 999, "base_shots_override": max_shots}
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
		if solver.capture_profile_witnesses:
			_print_witness(level_id, max_shots, solver)
	quit(0)


func _print_witness(level_id: int, max_shots: int, solver: Solver) -> void:
	var depths: Array[Dictionary] = []
	for i in solver.profile.size():
		var row: Dictionary = solver.profile_witnesses[i + 1].duplicate()
		var shots: Array = []
		for aim: Vector3 in row["shots"]:
			shots.append([aim.x, aim.y, aim.z])
		row["shots"] = shots
		depths.append(row)
	var record := {
		"level": level_id, "fixture_sha256": FileAccess.get_sha256(LevelLoader.level_path(level_id)),
		"profile_max_shots": max_shots, "beam_width": solver.beam_width,
		"offsets_per_body": solver.offsets_per_body, "depths": depths,
	}
	print("PROFILE_WITNESS ", JSON.stringify(record, "", true, true))


func _env(key: String, default_value: String) -> String:
	var v := OS.get_environment(key)
	return v if v != "" else default_value
