extends SceneTree

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const SHOTS := "res://tests/gameplay/rooftop_real_shots.json"
const FIRST_LEVEL := 81
const LAST_LEVEL := 100

func _initialize() -> void:
	var proofs = JSON.parse_string(FileAccess.get_file_as_string(SHOTS))
	if not proofs is Array or proofs.size() != LAST_LEVEL - FIRST_LEVEL + 1:
		push_error("Expected one Rooftop shot sequence per campaign level")
		quit(1)
		return

	var runner := LevelSim.new(self)
	var failures := 0
	for index in range(proofs.size()):
		var proof = proofs[index]
		var level_id := FIRST_LEVEL + index
		if not proof is Dictionary or proof.get("level") != level_id or not proof.get("shots") is Array:
			push_error("Invalid shot sequence for level %d" % level_id)
			quit(1)
			return
		var sim := runner.create(level_id, {}, {"lite": false, "hud": false})
		for point: Array in proof.shots:
			sim.shots.append(Vector3(point[0], point[1], point[2]))
		await runner.run_all([sim])
		var game := sim.game
		var passed: bool = not game.load_failed and game.flow.state == GameFlow.State.VICTORY and game.stars == 3
		print("%s level %d: %d shots, %d stars" % [
			"PASS" if passed else "FAIL", level_id, game.shots_used, game.stars])
		if not passed:
			failures += 1
		sim.free_sim()
		await process_frame
	print("Rooftop real-scene replays: %d checked, %d failures" % [proofs.size(), failures])
	quit(1 if failures else 0)
