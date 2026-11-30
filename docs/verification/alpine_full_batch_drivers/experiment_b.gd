extends SceneTree
## Scratch wrapper for the stock 1/5 solver. Batch size is the only search setting varied.

const Solver := preload("res://tests/gameplay/support/solver.gd")
const LevelHash := preload("res://tests/gameplay/support/level_hash.gd")
const LEVEL := 9108
const REQUIRED := 12
const CAP := 6
const TRACE_LIMIT := 16384

var _live: Dictionary = {}
var _goal_signals: Dictionary = {}
var _frame_counts: Dictionary = {}
var _trace: Array[Dictionary] = []
var _last_state: Dictionary = {}
var _dropped := 0
var _start_usec := 0
var _process_frames := 0
var _entries_below_normal := 0
var _restored_while_owner_active := 0
var _max_live_worlds := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 3 or args[0] not in ["1", "40"]:
		printerr("Usage: -- 1|40 SOLUTION_PATH TRACE_PATH")
		quit(2)
		return
	var catalog := ProductCatalog.load_default()
	var hasher := LevelHash.new(self)
	await hasher.prepare()
	var loaded := LevelLoader.load_level(LEVEL, catalog)
	if not loaded["ok"]:
		printerr("Level 9108 could not be loaded")
		quit(2)
		return
	var level: LevelDefinition = loaded["level"]
	if level.goal_required != REQUIRED or level.three_star_max_shots != CAP:
		printerr("Fixture goal or budget differs")
		quit(2)
		return

	_start_usec = Time.get_ticks_usec()
	node_added.connect(_on_node_added)
	node_removed.connect(_on_node_removed)
	physics_frame.connect(_sample.bind("physics_frame"))
	process_frame.connect(_on_process_frame)
	var solver := Solver.new(self)
	solver.beam_width = 1
	solver.offsets_per_body = 5
	solver.batch_size = int(args[0])
	solver.jitter = 0.0
	solver.jitter_seed = 1
	solver.extra_options = {"lite": false, "hud": false}
	var result: Dictionary = await solver.solve(LEVEL, CAP)
	var seconds := (Time.get_ticks_usec() - _start_usec) / 1000000.0
	await process_frame
	await process_frame
	_sample("after_search_teardown")

	if result.has("error"):
		printerr("Search error: ", result.error)
		quit(2)
		return
	var shots: Array = []
	for aim: Vector3 in result["shots"]:
		shots.append([aim.x, aim.y, aim.z])
	var proof := {
		"level": LEVEL, "solved": result["solved"], "stars": result["stars"],
		"shots_used": result["shots_used"], "three_star_max_shots": CAP,
		"removed": result["removed"], "required": result["required"], "sims": result["sims"],
		"seconds": seconds, "physics": hasher.physics_parts(), "hash": "", "shots": shots,
	}
	var observation := {
		"batch_size": solver.batch_size, "beam_width": solver.beam_width,
		"offsets_per_body": solver.offsets_per_body, "max_candidates": solver.max_candidates,
		"frame_samples": _frame_counts, "max_live_worlds": _max_live_worlds,
		"new_game_entries_below_normal": _entries_below_normal,
		"returns_to_normal_while_local_owner_active": _restored_while_owner_active,
		"trace_entries_dropped": _dropped, "trace": _trace,
	}
	if not _write_json(args[1], proof) or not _write_json(args[2], observation):
		printerr("Could not archive search proof or observer trace")
		quit(2)
		return
	if result["solved"] and int(result["stars"]) == 3:
		print("PASS level %02d 3★ in %d shot(s)" % [LEVEL, result["shots_used"]])
		quit(0)
	elif result["solved"]:
		printerr("Reported solve did not earn three stars")
		quit(2)
	else:
		print("FAIL level %02d no solution within %d shots (best %d/%d removed, %d sims, %.1fs)" %
			[LEVEL, CAP, result["removed"], REQUIRED, result["sims"], seconds])
		quit(1)


func _write_json(path: String, value: Dictionary) -> bool:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify(value, " ", true, true) + "\n")
	var saved := file.get_error() == OK
	file.close()
	return saved


func _on_node_added(node: Node) -> void:
	if not node is Gameplay:
		return
	var game := node as Gameplay
	if bool(game.options.get("lite", true)):
		return
	var id := game.get_instance_id()
	_live[id] = game
	_goal_signals[id] = 0
	if Engine.time_scale < 1.0:
		_entries_below_normal += 1
	game.ready.connect(_on_ready.bind(game, id), CONNECT_ONE_SHOT)
	_sample("node_added")


func _on_ready(game: Gameplay, id: int) -> void:
	if game.tracker != null:
		game.tracker.goal_completed.connect(_on_goal.bind(id))
	_sample("game_ready")


func _on_goal(id: int) -> void:
	_goal_signals[id] = int(_goal_signals[id]) + 1
	_sample("goal_completed")


func _on_node_removed(node: Node) -> void:
	var id := node.get_instance_id()
	if _live.erase(id):
		_goal_signals.erase(id)
		_sample("node_removed")


func _on_process_frame() -> void:
	_process_frames += 1
	_sample("process_frame")


func _sample(kind: String) -> void:
	var scale := Engine.time_scale
	var worlds: Dictionary = {}
	var owner_worlds: Dictionary = {}
	var idle_or_active: Dictionary = {}
	for id: int in _live:
		var game := _live[id] as Gameplay
		if not is_instance_valid(game) or not game.is_inside_tree() or game.flow == null:
			continue
		var space := game.get_world_3d().space.get_id()
		worlds[space] = true
		if bool(game.get("_slowmo_active")):
			owner_worlds[space] = true
		elif int(_goal_signals[id]) == 0:
			var active := game.flow.state in [GameFlow.State.SHOT_IN_FLIGHT, GameFlow.State.RESOLVING]
			idle_or_active[space] = bool(idle_or_active.get(space, false)) or active
	var exposed := false
	var active_exposed := false
	if scale < 1.0 and not owner_worlds.is_empty():
		for space: int in idle_or_active:
			if owner_worlds.size() > 1 or not owner_worlds.has(space):
				exposed = true
				active_exposed = active_exposed or bool(idle_or_active[space])
	var state := {"scale": scale, "live_worlds": worlds.size(), "local_owner_worlds": owner_worlds.size(),
		"exposed": exposed, "active_sibling_exposed": active_exposed}
	_max_live_worlds = maxi(_max_live_worlds, worlds.size())
	if scale == 1.0 and float(_last_state.get("scale", 1.0)) < 1.0 and not owner_worlds.is_empty():
		_restored_while_owner_active += 1
	if kind in ["physics_frame", "process_frame"]:
		var counts: Dictionary = _frame_counts.get(kind, {})
		counts["total"] = int(counts.get("total", 0)) + 1
		counts["overlap"] = int(counts.get("overlap", 0)) + int(worlds.size() > 1)
		counts["exposure"] = int(counts.get("exposure", 0)) + int(exposed)
		counts["active_sibling_exposure"] = int(counts.get("active_sibling_exposure", 0)) + int(active_exposed)
		_frame_counts[kind] = counts
	if state != _last_state:
		if _trace.size() < TRACE_LIMIT:
			_trace.append({"kind": kind, "physics_frame": Engine.get_physics_frames(),
				"process_frame": _process_frames, "elapsed_usec": Time.get_ticks_usec() - _start_usec,
				"state": state})
		else:
			_dropped += 1
	_last_state = state
