extends SceneTree
## Opt-in fixed-route sensitivity measurement. Seed zero is the unperturbed control.

const Replay := preload("res://tests/gameplay/replay_rooftop_real.gd")
const LEVELS := [83, 96, 98, 86, 81, 82, 84, 85, 87]
const OFFSET_METRES := 0.03

func _initialize() -> void:
	var routes = JSON.parse_string(FileAccess.get_file_as_string(Replay.SHOTS))
	if not routes is Array or routes.size() != Replay.LAST_LEVEL - Replay.FIRST_LEVEL + 1:
		push_error("Incomplete Rooftop route set")
		quit(1)
		return

	var runner := Replay.LevelSim.new(self)
	var invalid_runs := 0
	for level_id: int in LEVELS:
		var route: Dictionary = routes[level_id - Replay.FIRST_LEVEL]
		if route.get("level") != level_id or not route.get("shots") is Array:
			push_error("Invalid Rooftop route for level %d" % level_id)
			quit(1)
			return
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
