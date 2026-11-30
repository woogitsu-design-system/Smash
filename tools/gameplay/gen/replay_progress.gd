extends SceneTree
## Measure removal on each prefix of the solver's recorded, exact-float shot line.
## SOLVE_REAL=1 uses the full gameplay scene with the HUD disabled.

const Solver := preload("res://tests/gameplay/support/solver.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var proof: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	var solver := Solver.new(self)
	var full_scene := OS.get_environment("SOLVE_REAL") == "1"
	if full_scene:
		solver.extra_options = {"lite": false, "hud": false}
	var shots: Array = []
	var counts: Array[int] = []
	var result: Dictionary = {}
	var unfired_prefix := 0
	for point: Array in proof.shots:
		if full_scene and not shots.is_empty():
			# Let a full process frame flush the previous viewport's queued deletion.
			# Gameplay restores the global slow-motion scale when it exits the tree.
			await process_frame
			await process_frame
		shots.append(Vector3(point[0], point[1], point[2]))
		result = await solver.replay(int(args[0]), shots)
		if not result.get("ok", false):
			printerr("Replay failed: ", result.get("error", "unknown simulation error"))
			quit(1)
			return
		if not result.all_fired:
			if not result.won and not result.lost:
				printerr("Replay stalled before shot ", shots.size())
				quit(1)
				return
			unfired_prefix = shots.size()
			break
		counts.append(int(result.removed))
	var won: bool = unfired_prefix == 0 and result.get("won", false) and result.get("stars", 0) == 3
	result.clear()
	solver = null
	await process_frame
	await process_frame
	var playback := {"won": won, "removed": counts}
	if unfired_prefix > 0:
		playback["unfired_prefix"] = unfired_prefix
	print("REPLAY ", JSON.stringify(playback))
	quit(0)
