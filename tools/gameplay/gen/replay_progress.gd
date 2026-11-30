extends SceneTree
## Measure removal on each prefix of the solver's recorded, exact-float shot line.

const Solver := preload("res://tests/gameplay/support/solver.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var proof: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	var solver := Solver.new(self)
	var shots: Array = []
	var counts: Array[int] = []
	var result: Dictionary = {}
	for point: Array in proof.shots:
		shots.append(Vector3(point[0], point[1], point[2]))
		result = await solver.replay(int(args[0]), shots)
		if not result.get("all_fired", false):
			printerr("Invalid solution prefix of length ", shots.size())
			quit(1)
			return
		counts.append(int(result.removed))
	var won: bool = result.get("won", false) and result.get("stars", 0) == 3
	result.clear()
	solver = null
	await process_frame
	await process_frame
	print("REPLAY ", JSON.stringify({"won": won, "removed": counts}))
	quit(0)
