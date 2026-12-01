extends SceneTree
## Scratch-only observer of the stock scheduler and batch-return reads.
## Use the frozen stock invocation: -- 9106 6, with no supplied aims.
## FIRST_SHOT preserves the stock aggregate. FIRST_SHOT_DWELL reports native samples.
const Solver := preload("res://tests/gameplay/support/solver.gd")
const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const EXPECTED_FIXTURE_SHA := "6e781a69097e5b650d36c01b4ee55220d496d218ab32be0d80f78894e9e8f2c1"
const FIXTURE_PATH := "res://tests/gameplay/levels/level_9106.json"
const ARCHIVED_AIM := Vector3(-0.32048702239990234, 2.6196181774139404, -0.44904518127441406)


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args != PackedStringArray(["9106", "6"]):
		printerr("Frozen opening dwell diagnostic expects 9106 6 without supplied aims")
		quit(1)
		return
	var level_id := int(args[0])
	var max_shots := int(args[1])
	if LevelLoader.level_path(level_id) != FIXTURE_PATH or FileAccess.get_sha256(FIXTURE_PATH) != EXPECTED_FIXTURE_SHA:
		printerr("Expected the exact unshadowed ordinary 113/9106 fixture")
		quit(1)
		return

	var catalog := ProductCatalog.load_default()
	var loaded := LevelLoader.load_level(level_id, catalog)
	if not loaded.ok:
		printerr("Level load failed: ", loaded.errors)
		quit(1)
		return
	var solver := Solver.new(self)
	solver.beam_width = 2
	solver.offsets_per_body = 3
	solver.extra_options = {"goal_required": 999, "base_shots_override": max_shots}
	var root_state := await solver.replay(level_id, [])
	if not root_state.get("ok", false) or root_state.get("snapshot", {}).is_empty():
		printerr("Could not settle a fresh opening position")
		quit(1)
		return
	var candidates := solver._candidates(loaded.level, catalog, root_state.snapshot)
	if candidates.is_empty():
		printerr("Opening position has no solver candidates")
		quit(1)
		return
	var rows: Array = []
	var observations := await _measure(level_id, candidates, solver, rows)
	if observations.size() != candidates.size():
		_print_dwell(level_id, max_shots, rows, "incomplete")
		quit(1)
		return

	var generated := {"count": candidates.size(), "best_removed": -1, "tie_count": 0, "best_aim": []}
	for index in candidates.size():
		var row: Dictionary = observations[index]
		if row.removed > generated.best_removed:
			generated.best_removed = row.removed
			generated.best_aim = row.aim
			generated.tie_count = 1
		elif row.removed == generated.best_removed:
			generated.tie_count += 1
	var report := {"level": level_id, "profile_max_shots": max_shots,
			"fixture_sha256": FileAccess.get_sha256(LevelLoader.level_path(level_id)),
			"generated": generated, "known": observations.slice(candidates.size())}
	print("FIRST_SHOT ", JSON.stringify(report, "", true, true))
	var status := "complete"
	if LevelLoader.level_path(level_id) != FIXTURE_PATH or report["fixture_sha256"] != EXPECTED_FIXTURE_SHA:
		status = "incomplete"
	for row: Dictionary in rows:
		var completion: Dictionary = row["completion"]
		if (
			completion["stop"] not in ["ready", "terminal"]
			or not completion["load_valid"] or completion["shots_used"] != 1
			or int(row["dwell_physics_frames"]) < 0
		):
			status = "incomplete"
	_print_dwell(level_id, max_shots, rows, status)
	quit(0 if status == "complete" else 1)


func _measure(level_id: int, aims: Array, solver: Solver, rows: Array) -> Array:
	var observations := []
	var batch_index := 0
	for start in range(0, aims.size(), solver.batch_size):
		batch_index += 1
		var batch := []
		for index in range(start, mini(start + solver.batch_size, aims.size())):
			var sample := solver.sim.create(level_id, {}, solver.extra_options)
			sample.shots = [aims[index]]
			batch.append(sample)
		var completions := {}
		await _run_all_observed(batch, completions)
		var batch_tick := 0
		for sample: LevelSim.Sim in batch:
			batch_tick = maxi(batch_tick, sample.ticks)
		var valid := true
		for sample in batch:
			var g: Gameplay = sample.game
			var aim: Vector3 = sample.shots[0]
			var completion: Dictionary = completions[sample.get_instance_id()]
			var batch_return := _read_endpoint(sample, batch_tick)
			rows.append({
				"ordinal": rows.size() + 1, "batch": batch_index,
				"aim": [aim.x, aim.y, aim.z], "completion": completion, "batch_return": batch_return,
				"dwell_physics_frames": batch_return["physics_frame"] - completion["physics_frame"],
			})
			if not batch_return["load_valid"] or g.shots_used != 1 or not (g.is_ready_to_shoot() or g.is_finished()):
				printerr("One-shot simulation failed to resolve for aim ", aim)
				valid = false
			else:
				observations.append({"aim": [aim.x, aim.y, aim.z], "removed": batch_return["removed"]})
			sample.free_sim()
		await process_frame
		if not valid:
			return []
	return observations


## Keep the stock LevelSim.run_all loop order and awaits. Observe only done branches.
func _run_all_observed(sims: Array, completions: Dictionary, max_ticks: int = 6000) -> void:
	var pending := sims.size()
	for s: LevelSim.Sim in sims:
		s.done = false
		s.ticks = 0
	while pending > 0:
		await physics_frame
		pending = 0
		for s: LevelSim.Sim in sims:
			if s.done:
				continue
			s.ticks += 1
			var g := s.game
			if g.load_failed or g.is_finished() or s.ticks > max_ticks:
				var stop := "load_failed" if g.load_failed else ("terminal" if g.is_finished() else "timeout")
				_record_completion(s, completions, stop)
				s.done = true
				continue
			if g.is_ready_to_shoot():
				if s.fired < s.shots.size():
					var shot: Variant = s.shots[s.fired]
					s.fired += 1
					if not g.fire_at(shot as Vector3):
						_record_completion(s, completions, "fire_rejected")
						s.done = true
						continue
				else:
					_record_completion(s, completions, "ready")
					s.done = true
					continue
			pending += 1


func _record_completion(sample: LevelSim.Sim, completions: Dictionary, stop: String) -> void:
	var record := _read_endpoint(sample, sample.ticks)
	record["stop"] = stop
	completions[sample.get_instance_id()] = record


func _read_endpoint(sample: LevelSim.Sim, tick: int) -> Dictionary:
	var game: Gameplay = sample.game
	var load_valid := not game.load_failed and game.flow != null and game.tracker != null
	return {
		"physics_frame": Engine.get_physics_frames(), "tick": tick,
		"load_valid": load_valid, "shots_used": game.shots_used,
		"flow": GameFlow.state_name(game.flow.state) if load_valid else null,
		"removed": game.tracker.removed_count() if load_valid else null,
	}


func _maximum(rows: Array, endpoint: String) -> Dictionary:
	var maximum := {"best_removed": -1, "tie_count": 0, "first_ordinal": 0, "best_aim": []}
	for row: Dictionary in rows:
		var removed: int = row[endpoint]["removed"]
		if removed > maximum["best_removed"]:
			maximum = {"best_removed": removed, "tie_count": 1,
				"first_ordinal": row["ordinal"], "best_aim": row["aim"]}
		elif removed == maximum["best_removed"]:
			maximum["tie_count"] += 1
	return maximum


func _print_dwell(level_id: int, max_shots: int, rows: Array, status: String) -> void:
	var archived_xyz := [ARCHIVED_AIM.x, ARCHIVED_AIM.y, ARCHIVED_AIM.z]
	var same_aim: Array[int] = []
	for row: Dictionary in rows:
		if row["aim"] == archived_xyz:
			same_aim.append(row["ordinal"])
	var completion_maximum := _maximum(rows, "completion") if status == "complete" else {}
	var batch_return_maximum := _maximum(rows, "batch_return") if status == "complete" else {}
	var archived_maximum_matches: bool = batch_return_maximum.get("best_aim", []) == archived_xyz
	var report := {
		"status": status, "level": level_id, "profile_max_shots": max_shots,
		"fixture_sha256": FileAccess.get_sha256(LevelLoader.level_path(level_id)),
		"rows": rows, "completion_maximum": completion_maximum, "batch_return_maximum": batch_return_maximum,
		"archived_aim": {
			"aim": archived_xyz, "ordinals": same_aim,
			"batch_return_maximum_matches": archived_maximum_matches,
			"archived_generated_parity": (
				rows.size() == 102 and archived_maximum_matches
				and batch_return_maximum.get("best_removed") == 5 and batch_return_maximum.get("tie_count") == 1
			),
		},
	}
	print("FIRST_SHOT_DWELL ", JSON.stringify(report, "", true, true))
