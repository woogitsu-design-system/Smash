extends SceneTree
## SLOW: automated 3-star solvability search for every level with the base cannon
## (energy 1.0, no bonus shots, no boosters).
##   godot --headless --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- [first] [last] [out_dir]
## Env: SOLVE_BEAM (default 3), SOLVE_OFFSETS (1|3|5, default 5), SOLVE_JITTER (m), SOLVE_SEED,
##      SOLVE_EXTRA (extra shots allowed beyond the 3-star threshold when no 3-star line is found, default 0),
##      SOLVE_REAL=1 searches in the real scene (scenery, VFX, debris; no HUD) instead of lite mode: the extra
##      physics bodies change Jolt's contact ordering, so chaotic collapses differ from lite - a cross-check
##      that the 3-star threshold does not depend on one exact lite trajectory (slower; not for solutions.json).
## Prints one PASS/FAIL line per level and writes <out_dir>/solution_XX.json (with the level's content hash).
## Default range: every level of data/levels/index.json. Incremental use (only levels whose hash changed):
## tools/gameplay/check_levels.sh solve.

const Solver := preload("res://tests/gameplay/support/solver.gd")
const LevelHash := preload("res://tests/gameplay/support/level_hash.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[2] if args.size() > 2 else ""
	var ids: Array[int] = LevelLoader.ids_from_args(args)   # default: every level of data/levels/index.json
	var catalog := ProductCatalog.load_default()
	var hasher := LevelHash.new(self)
	await hasher.prepare()
	var real_scene := _env("SOLVE_REAL", "0") == "1"
	var failures := 0
	var total := 0
	for level_id in ids:
		var lres := LevelLoader.load_level(level_id, catalog)
		if not lres["ok"]:
			print("FAIL level %02d: invalid data %s" % [level_id, lres["errors"]])
			failures += 1
			continue
		total += 1
		var level: LevelDefinition = lres["level"]
		var solver := Solver.new(self)
		solver.beam_width = int(_env("SOLVE_BEAM", "3"))
		solver.offsets_per_body = int(_env("SOLVE_OFFSETS", "5"))
		solver.jitter = float(_env("SOLVE_JITTER", "0"))
		solver.jitter_seed = int(_env("SOLVE_SEED", "1"))
		solver.verbose = _env("SOLVE_VERBOSE", "0") == "1"
		if _env("SOLVE_REAL", "0") == "1":
			solver.extra_options = {"lite": false, "hud": false}
		var extra := int(_env("SOLVE_EXTRA", "0"))
		var t0 := Time.get_ticks_msec()
		var res: Dictionary = await solver.solve(level_id, level.three_star_max_shots + extra)
		var secs := (Time.get_ticks_msec() - t0) / 1000.0
		var shots_txt := _shots_text(res.get("shots", []))
		if res.get("solved", false) and int(res["stars"]) == 3:
			print("PASS level %02d 3★ in %d shot(s) (limit %d, %d/%d removed, %d sims, %.1fs): %s" % [level_id, res["shots_used"], level.three_star_max_shots, res["removed"], res["required"], res["sims"], secs, shots_txt])
		elif res.get("solved", false):
			print("FAIL level %02d solved but only %d★ in %d shots (3★ limit %d): %s" % [level_id, res["stars"], res["shots_used"], level.three_star_max_shots, shots_txt])
			failures += 1
		else:
			print("FAIL level %02d no solution within %d shots (best %s/%s removed, %s sims, %.1fs) %s" % [level_id, level.three_star_max_shots + extra, res.get("best_removed", "?"), res.get("required", "?"), res.get("sims", 0), secs, res.get("error", "")])
			failures += 1
		if out_dir != "":
			DirAccess.make_dir_recursive_absolute(out_dir)
			var f := FileAccess.open("%s/solution_%02d.json" % [out_dir, level_id], FileAccess.WRITE)
			if f != null:
				var shots_arr: Array = []
				for v: Vector3 in res.get("shots", []):
					shots_arr.append([v.x, v.y, v.z])   # exact float32 values: a rounded aim point is a different shot
				f.store_string(JSON.stringify({
					"level": level_id, "solved": res.get("solved", false), "stars": res.get("stars", 0),
					"shots_used": res.get("shots_used", 0), "three_star_max_shots": level.three_star_max_shots,
					"removed": res.get("removed", 0), "required": res.get("required", level.goal_required),
					"sims": res.get("sims", 0), "seconds": secs,
					# content hash the solution was found for (support/level_hash.gd); real-scene runs are cross-checks
					# and must never be merged, so they carry none
					"hash": "" if real_scene else hasher.level_hash(level_id), "physics": hasher.physics_parts(),
					"shots": shots_arr,
				}, " ", true, true))
				f.close()
	print("solvability: %d level(s), %d failure(s)" % [total, failures])
	quit(1 if failures > 0 else 0)


func _env(key: String, default_value: String) -> String:
	var v := OS.get_environment(key)
	return v if v != "" else default_value


func _shots_text(shots: Array) -> String:
	var parts := PackedStringArray()
	for v: Vector3 in shots:
		parts.append("(%.2f, %.2f, %.2f)" % [v.x, v.y, v.z])
	return " -> ".join(parts)
