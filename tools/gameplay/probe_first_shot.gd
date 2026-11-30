extends SceneTree
## Measure every aim in the stock lite removal profiler's opening candidate list.
## godot --headless --fixed-fps 60 -s res://tools/gameplay/probe_first_shot.gd -- LEVEL_ID PROFILE_MAX_SHOTS [KNOWN_AIMS_JSON]
## PROFILE_MAX_SHOTS matches the profile run (the Alpine benchmark uses target + 1).
## KNOWN_AIMS_JSON optionally supplies a JSON array of [x,y,z] world coordinates.
## FIRST_SHOT reports the first maximum in candidate order. The generated tie count
## includes that winner. Supplied aims are measured separately, even if duplicated.
const Solver := preload("res://tests/gameplay/support/solver.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2 or args.size() > 3 or not args[0].is_valid_int() or not args[1].is_valid_int():
		printerr("Expected LEVEL_ID PROFILE_MAX_SHOTS [KNOWN_AIMS_JSON]")
		quit(1)
		return
	var level_id := int(args[0])
	var max_shots := int(args[1])
	if level_id < 1 or max_shots < 1:
		printerr("Level ID and profile shot budget must be positive")
		quit(1)
		return
	var known: Array = []
	if args.size() == 3:
		var file := FileAccess.open(args[2], FileAccess.READ)
		if file == null:
			printerr("Cannot open known aims: ", args[2])
			quit(1)
			return
		var input: Variant = JSON.parse_string(file.get_as_text())
		if not input is Array:
			printerr("Known aims must be a JSON array of [x,y,z] coordinates")
			quit(1)
			return
		for point: Variant in input:
			if not point is Array or point.size() != 3 or not point.all(_is_number):
				printerr("Expected three numeric coordinates in each known aim")
				quit(1)
				return
			var aim := Vector3(point[0], point[1], point[2])
			if not aim.is_finite():
				printerr("Known aim exceeds the finite Vector3 range")
				quit(1)
				return
			known.append(aim)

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
	var observations := await _measure(level_id, candidates + known, solver)
	if observations.size() != candidates.size() + known.size():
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
	quit(0)


func _is_number(value: Variant) -> bool:
	return typeof(value) in [TYPE_INT, TYPE_FLOAT]


func _measure(level_id: int, aims: Array, solver: Solver) -> Array:
	var observations := []
	for start in range(0, aims.size(), solver.batch_size):
		var batch := []
		for index in range(start, mini(start + solver.batch_size, aims.size())):
			var sample := solver.sim.create(level_id, {}, solver.extra_options)
			sample.shots = [aims[index]]
			batch.append(sample)
		await solver.sim.run_all(batch)
		var valid := true
		for sample in batch:
			var g: Gameplay = sample.game
			var aim: Vector3 = sample.shots[0]
			if g.load_failed or g.shots_used != 1 or not (g.is_ready_to_shoot() or g.is_finished()):
				printerr("One-shot simulation failed to resolve for aim ", aim)
				valid = false
			else:
				observations.append({"aim": [aim.x, aim.y, aim.z], "removed": g.tracker.removed_count()})
			sample.free_sim()
		await process_frame
		if not valid:
			return []
	return observations
