extends SceneTree
## Opt-in fixed-route sensitivity measurement. Seed zero is the unperturbed control.
## No arguments: recorded Rooftop sample. One route: -- <level ID> <shot JSON path>.

const Replay := preload("res://tests/gameplay/replay_rooftop_real.gd")
const LEVELS := [83, 96, 98, 86, 81, 82, 84, 85, 87]
const OFFSET_METRES := 0.03

func _initialize() -> void:
	var routes := _load_routes(OS.get_cmdline_user_args())
	if routes.is_empty():
		quit(1)
		return
	var runner := Replay.LevelSim.new(self)
	var invalid_runs := 0
	for level_id: int in routes:
		var route: Dictionary = routes[level_id]
		for seed_id in range(9):
			var rng := RandomNumberGenerator.new()
			rng.seed = seed_id
			var sim := runner.create(level_id, {}, {"lite": false, "hud": false})
			for point: Array in route.shots:
				var target := Vector3(point[0], point[1], point[2])
				if seed_id != 0:
					target.x += rng.randf_range(-OFFSET_METRES, OFFSET_METRES)
					target.y += rng.randf_range(-OFFSET_METRES, OFFSET_METRES)
				sim.shots.append(target)
			await runner.run_all([sim])
			var game := sim.game
			var won: bool = game.flow.state == GameFlow.State.VICTORY
			var exhausted: bool = game.is_ready_to_shoot() and game.shots_used == sim.shots.size()
			var valid: bool = not game.load_failed and (won or exhausted)
			if seed_id == 0:
				valid = valid and won and game.stars == 3 and game.shots_used == sim.shots.size()
			if not valid:
				invalid_runs += 1
			print("level=%d seed=%d targets=%d/%d shots=%d state=%s stars=%d valid=%s" % [
				level_id, seed_id, game.tracker.removed_count(), game.tracker.required,
				game.shots_used, GameFlow.State.keys()[game.flow.state], game.stars, valid])
			sim.free_sim()
			await process_frame
	quit(1 if invalid_runs else 0)

func _load_routes(args: PackedStringArray) -> Dictionary:
	if not args.is_empty():
		if args.size() != 2 or not args[0].is_valid_int():
			push_error("Expected a level ID and a shot JSON path")
			return {}
		var level_id := int(args[0])
		if level_id < 1 or not LevelLoader.level_exists(level_id):
			push_error("Unknown level %d" % level_id)
			return {}
		var proof = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
		if not _valid_route(proof, level_id):
			push_error("Invalid shot route for level %d" % level_id)
			return {}
		return {level_id: proof}

	var recorded = JSON.parse_string(FileAccess.get_file_as_string(Replay.SHOTS))
	if not recorded is Array or recorded.size() != Replay.LAST_LEVEL - Replay.FIRST_LEVEL + 1:
		push_error("Incomplete Rooftop route set")
		return {}
	var routes := {}
	for level_id: int in LEVELS:
		var proof = recorded[level_id - Replay.FIRST_LEVEL]
		if not proof is Dictionary or proof.get("level") != level_id or not _valid_route(proof, level_id):
			push_error("Invalid Rooftop route for level %d" % level_id)
			return {}
		routes[level_id] = proof
	return routes

func _valid_route(proof: Variant, level_id: int) -> bool:
	if not proof is Dictionary or proof.get("level", level_id) != level_id:
		return false
	var shots = proof.get("shots")
	if not shots is Array or shots.is_empty():
		return false
	for point in shots:
		if not point is Array or point.size() != 3:
			return false
		for value in point:
			if not (value is float or value is int) or not is_finite(value):
				return false
	return true
