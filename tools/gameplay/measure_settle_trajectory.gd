extends SceneTree
## Opt-in comparison of authored-to-current displacement over 210 no-shot physics frames.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const SAMPLES := 210


func _initialize() -> void:
	var runner := LevelSim.new(self)
	for level_id in range(9100, 9120):
		var simulation := runner.create(level_id)
		if simulation.game.load_failed:
			push_error("Could not load lab level %d" % level_id)
			quit(1)
			return
		var peak := 0.0
		var endpoint := 0.0
		var peak_tick := 0
		for tick in range(1, SAMPLES + 1):
			await physics_frame
			endpoint = 0.0
			for item in simulation.game.level.items:
				var body: ProductBody = simulation.game.bodies_by_id.get(item.id)
				if not is_instance_valid(body) or body.is_destroyed:
					push_error("Missing body %s in level %d at tick %d" % [item.id, level_id, tick])
					quit(1)
					return
				var displacement := body.global_position.distance_to(item.position)
				endpoint = maxf(endpoint, displacement)
			if endpoint > peak:
				peak = endpoint
				peak_tick = tick
		print("TRACE %d end_mm=%.8f peak_mm=%.8f tick=%d" % [
			level_id, endpoint * 1000, peak * 1000, peak_tick])
		simulation.free_sim()
		await process_frame
	quit(0)
