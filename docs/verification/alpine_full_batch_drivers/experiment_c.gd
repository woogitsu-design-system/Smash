extends SceneTree
## Scratch wrapper for the stock 1/5 solver at batch size 40.
## The restore condition writes the global scale only after the stock goal handler.

const Solver := preload("res://tests/gameplay/support/solver.gd")
const LevelHash := preload("res://tests/gameplay/support/level_hash.gd")
const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const LEVEL := 9108
const REQUIRED := 12
const CAP := 6
const TRACE_LIMIT := 16384
const FULL_OPTIONS := {"lite": false, "hud": false}

class PhysicsDeltaProbe extends Node:
	var sample: Callable

	func _physics_process(delta: float) -> void:
		sample.call(delta)

var _condition := ""
var _goal_events: Array[Dictionary] = []
var _qualified_goals := 0
var _driver_restorations := 0
var _delta_intervals: Array[Dictionary] = []
var _delta_samples := 0
var _delta_dropped := 0
var _delta_invalid := 0
var _first_physics_signal := -1
var _last_physics_signal := -1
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
	if args.size() not in [3, 4] or args[0] not in ["observe", "restore"]:
		printerr("Usage: -- observe|restore SOLUTION_PATH TRACE_PATH [FIXED_AIMS_PATH]")
		quit(2)
		return
	_condition = args[0]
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
	physics_frame.connect(_on_physics_frame)
	process_frame.connect(_on_process_frame)
	var starting_scale := Engine.time_scale
	var probe := PhysicsDeltaProbe.new()
	probe.sample = _on_physics_delta
	# Sample before ordinary scene physics callbacks, without changing their priority.
	probe.process_physics_priority = -100
	root.add_child(probe)
	if args.size() == 4:
		await _fixed_probe(args[3], args[1], args[2], starting_scale)
		return
	var solver := Solver.new(self)
	solver.beam_width = 1
	solver.offsets_per_body = 5
	solver.batch_size = 40
	solver.jitter = 0.0
	solver.jitter_seed = 1
	solver.extra_options = FULL_OPTIONS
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
	var observation := _observation("search", starting_scale)
	observation.merge({"batch_size": solver.batch_size, "beam_width": solver.beam_width,
		"offsets_per_body": solver.offsets_per_body, "max_candidates": solver.max_candidates})
	if not _write_json(args[1], proof) or not _write_json(args[2], observation):
		printerr("Could not archive search proof or observer trace")
		quit(2)
		return
	if not observation["coverage_complete"]:
		printerr("Observer did not capture input scale, both clocks, and complete teardown")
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


func _fixed_probe(aim_path: String, result_path: String, trace_path: String, starting_scale: float) -> void:
	var loaded: Variant = JSON.parse_string(FileAccess.get_file_as_string(aim_path))
	if not loaded is Dictionary or not loaded.get("shots") is Array or loaded["shots"].size() != 5:
		printerr("Expected the archived five-aim proof")
		quit(2)
		return
	var aims: Array[Vector3] = []
	for point: Variant in loaded["shots"]:
		if not point is Array or point.size() != 3:
			printerr("Expected a three-coordinate aim")
			quit(2)
			return
		aims.append(Vector3(float(point[0]), float(point[1]), float(point[2])))
	var sim := LevelSim.new(self)
	var hitter := sim.create(LEVEL, {}, FULL_OPTIONS)
	var sibling := sim.create(LEVEL, {}, FULL_OPTIONS)
	var game := hitter.game as Gameplay
	var idle := sibling.game as Gameplay
	if game.load_failed or idle.load_failed or game.flow == null or idle.flow == null:
		printerr("Fixed probe worlds failed to load")
		quit(2)
		return
	var distinct := game.get_world_3d().space != idle.get_world_3d().space
	hitter.shots.assign(aims)
	await sim.run_all([hitter])
	var receipt := {"requested_aims": aims.size(), "shots_used": game.shots_used,
		"removed": game.tracker.removed_count(), "stars": game.stars,
		"won": game.flow.state == GameFlow.State.VICTORY, "distinct_spaces": distinct,
		"idle_sibling_shots": idle.shots_used}
	hitter.free_sim()
	await process_frame
	await process_frame
	_sample("after_hitter_teardown")
	sibling.free_sim()
	await process_frame
	await process_frame
	_sample("after_probe_teardown")
	var observation := _observation("fixed_probe", starting_scale)
	if not _write_json(result_path, receipt) or not _write_json(trace_path, observation):
		printerr("Could not archive fixed probe result")
		quit(2)
		return
	# Require exposure readback in the caller. The intervention can change the route result.
	var complete: bool = observation["coverage_complete"] and distinct and receipt["idle_sibling_shots"] == 0
	quit(0 if complete else 2)


func _observation(mode: String, starting_scale: float) -> Dictionary:
	var physics_count := int(_frame_counts.get("physics_frame", {}).get("total", 0))
	var complete: bool = (_dropped == 0 and _delta_dropped == 0 and _delta_invalid == 0
		and _delta_samples > 0 and _delta_samples == physics_count
		and _first_physics_signal >= 0 and physics_count == _last_physics_signal - _first_physics_signal + 1
		and _max_live_worlds > 0
		and not _frame_counts.get("process_frame", {}).is_empty() and _live.is_empty()
		and starting_scale == 1.0 and Engine.time_scale == 1.0)
	return {"condition": _condition, "mode": mode,
		"starting_scale": starting_scale, "final_state": _last_state, "coverage_complete": complete,
		"physics_ticks_per_second": Engine.physics_ticks_per_second,
		"goal_events": _goal_events, "qualifying_goals": _qualified_goals, "driver_restorations": _driver_restorations,
		"physics_delta_samples": _delta_samples, "physics_delta_intervals": _delta_intervals,
		"physics_delta_intervals_dropped": _delta_dropped, "physics_delta_invalid_samples": _delta_invalid,
		"first_physics_signal": _first_physics_signal, "last_physics_signal": _last_physics_signal,
		"frame_samples": _frame_counts, "max_live_worlds": _max_live_worlds,
		"new_game_entries_below_normal": _entries_below_normal,
		"returns_to_normal_while_local_owner_active": _restored_while_owner_active,
		"trace_entries_dropped": _dropped, "trace": _trace}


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
	var game := _live[id] as Gameplay
	var before := _sample("goal_before_driver")
	var phase: int = game.flow.state
	var local_active := bool(game.get("_slowmo_active"))
	var qualifies: bool = (phase in [GameFlow.State.SHOT_IN_FLIGHT, GameFlow.State.RESOLVING]
		and local_active and before["scale"] < 1.0)
	var restored := qualifies and _condition == "restore"
	_qualified_goals += int(qualifies)
	if restored:
		Engine.time_scale = 1.0
		_driver_restorations += 1
	var after := _sample("goal_after_driver")
	_goal_events.append({"game_id": id, "world": game.get_world_3d().space.get_id(),
		"phase": GameFlow.state_name(phase), "shots_used": game.shots_used,
		"local_active": local_active, "deadline_msec": int(game.get("_slowmo_until_msec")),
		"qualifies": qualifies, "restored": restored, "before": before, "after": after,
		"physics_frame": Engine.get_physics_frames(), "process_frame": _process_frames,
		"elapsed_usec": Time.get_ticks_usec() - _start_usec})


func _on_node_removed(node: Node) -> void:
	var id := node.get_instance_id()
	if _live.erase(id):
		_goal_signals.erase(id)
		_sample("node_removed")


func _on_process_frame() -> void:
	_process_frames += 1
	_sample("process_frame")


func _on_physics_frame() -> void:
	_last_physics_signal = Engine.get_physics_frames()
	if _first_physics_signal < 0:
		_first_physics_signal = _last_physics_signal
	_sample("physics_frame")


func _on_physics_delta(delta: float) -> void:
	# The probe can enter during the preparation step that installed these hooks.
	# Start comparing the two streams on the first physics_frame signal we saw.
	if _first_physics_signal >= 0:
		_sample("physics_delta_callback", delta)


func _record_delta(delta: float, state: Dictionary) -> void:
	_delta_samples += 1
	if not is_finite(delta) or delta <= 0.0:
		_delta_invalid += 1
		return
	var sample := state.duplicate()
	sample["delta_seconds"] = delta
	var tick := Engine.get_physics_frames()
	if not _delta_intervals.is_empty():
		var last: Dictionary = _delta_intervals.back()
		if last["sample"] == sample and tick == int(last["last_physics_frame"]) + 1:
			last["last_physics_frame"] = tick
			last["last_process_frame"] = _process_frames
			last["samples"] = int(last["samples"]) + 1
			return
	if _delta_intervals.size() < TRACE_LIMIT:
		_delta_intervals.append({"phase": "physics_delta_callback", "sample": sample,
			"first_physics_frame": tick, "last_physics_frame": tick,
			"first_process_frame": _process_frames, "last_process_frame": _process_frames, "samples": 1})
	else:
		_delta_dropped += 1


func _sample(kind: String, delta: float = -1.0) -> Dictionary:
	var scale := Engine.time_scale
	var worlds: Dictionary = {}
	var owner_worlds: Dictionary = {}
	var idle_or_active: Dictionary = {}
	var active_worlds := 0
	var ready_worlds := 0
	var terminal_worlds := 0
	for id: int in _live:
		var game := _live[id] as Gameplay
		if not is_instance_valid(game) or not game.is_inside_tree() or game.flow == null:
			continue
		var space := game.get_world_3d().space.get_id()
		worlds[space] = true
		var active := game.flow.state in [GameFlow.State.SHOT_IN_FLIGHT, GameFlow.State.RESOLVING]
		active_worlds += int(active)
		ready_worlds += int(game.flow.state == GameFlow.State.READY)
		terminal_worlds += int(game.flow.is_terminal())
		if bool(game.get("_slowmo_active")):
			owner_worlds[space] = true
		elif int(_goal_signals[id]) == 0:
			idle_or_active[space] = bool(idle_or_active.get(space, false)) or active
	var distinct_non_owner := false
	var distinct_active_non_owner := false
	if not owner_worlds.is_empty():
		for space: int in idle_or_active:
			if owner_worlds.size() > 1 or not owner_worlds.has(space):
				distinct_non_owner = true
				distinct_active_non_owner = distinct_active_non_owner or bool(idle_or_active[space])
	var exposed := scale < 1.0 and distinct_non_owner
	var active_exposed := scale < 1.0 and distinct_active_non_owner
	var state := {"scale": scale, "live_worlds": worlds.size(), "local_owner_worlds": owner_worlds.size(),
		"active_worlds": active_worlds, "ready_worlds": ready_worlds, "terminal_worlds": terminal_worlds,
		"exposed": exposed, "active_sibling_exposed": active_exposed,
		"distinct_non_owner": distinct_non_owner, "distinct_active_non_owner": distinct_active_non_owner}
	_max_live_worlds = maxi(_max_live_worlds, worlds.size())
	if kind == "physics_delta_callback":
		_record_delta(delta, state)
		return state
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
	return state
