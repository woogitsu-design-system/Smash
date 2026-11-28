extends SceneTree
const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
func _initialize() -> void:
	var ls := LevelSim.new(self)
	var t0 := Time.get_ticks_msec()
	var sims := []
	for i in 24:
		var s = ls.create(1)
		s.shots = [Vector3(-0.6 + 0.05 * (i % 12), 1.0 + 0.1 * (i % 3), 0.0)] if i < 12 else [Vector3(-0.6 + 0.05 * (i % 12), 1.0 + 0.1 * (i % 3), 0.0)]
		sims.append(s)
	await ls.run_all(sims)
	print("24 sims ms=", Time.get_ticks_msec() - t0)
	for i in 24:
		var g = sims[i].game
		var h := 0.0
		for b in g.bodies:
			if is_instance_valid(b): h += b.global_position.x * 1000.0 + b.global_position.y
		print(i, " removed=", g.tracker.removed_count(), " ticks=", sims[i].ticks, " hash=", h)
	quit()
