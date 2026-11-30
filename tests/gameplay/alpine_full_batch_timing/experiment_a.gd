extends SceneTree
## Fixed-aim observation. Only the hitter receives the archived aim list.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const LEVEL_ID := 9108
const AIM_COUNT := 5
const REQUIRED := 12
const TRACE_LIMIT := 4096
const FULL_OPTIONS := {"lite": false, "hud": false}

var _start_usec := 0
var _process_ordinal := 0
var _sample_ordinal := 0
var _labels: Dictionary = {}
var _live: Dictionary = {}
var _worlds: Dictionary = {}
var _goals: Dictionary = {}
var _sample_counts: Dictionary = {}
var _exposure_counts: Dictionary = {}
var _exposure_first: Dictionary = {}
var _exposure_last: Dictionary = {}
var _last_snapshot: Dictionary = {}
var _trace: Array[Dictionary] = []
var _dropped := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 3 or args[0] not in ["overlap", "isolated"]:
		printerr("Usage: -- overlap|isolated AIM_FILE OUTPUT_JSON")
		quit(2)
		return
	var aims := _read_aims(args[1])
	if aims.size() != AIM_COUNT:
		printerr("Expected the five archived exact aim points")
		quit(2)
		return
	# The root and autoloads must enter the tree before LevelSim adds either scene.
	await process_frame
	_start_usec = Time.get_ticks_usec()
	node_added.connect(_on_node_added)
	node_removed.connect(_on_node_removed)
	physics_frame.connect(_on_physics_frame)
	process_frame.connect(_on_process_frame)
	await _run_trial(args[0], aims, args[2])


func _read_aims(path: String) -> Array[Vector3]:
	var aims: Array[Vector3] = []
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary or not parsed.get("shots") is Array:
		return aims
	for coordinates: Variant in parsed.shots:
		if not coordinates is Array or coordinates.size() != 3:
			aims.clear()
			return aims
		for coordinate: Variant in coordinates:
			if typeof(coordinate) not in [TYPE_FLOAT, TYPE_INT] or not is_finite(float(coordinate)):
				aims.clear()
				return aims
		aims.append(Vector3(coordinates[0], coordinates[1], coordinates[2]))
	return aims


func _on_node_added(node: Node) -> void:
	if not node is Gameplay:
		return
	var game := node as Gameplay
	var identifier := game.get_instance_id()
	var label := _labels.size() + 1
	_labels[identifier] = label
	_live[label] = game
	_goals[label] = 0
	game.ready.connect(_on_game_ready.bind(game, label), CONNECT_ONE_SHOT)
	_observe("node_added", label)


func _on_game_ready(game: Gameplay, label: int) -> void:
	_worlds[label] = game.get_world_3d().space.get_id()
	if game.tracker != null:
		game.tracker.goal_completed.connect(_on_goal.bind(label))
	_observe("game_ready", label)


func _on_goal(label: int) -> void:
	_goals[label] = int(_goals[label]) + 1
	_observe("goal_completed", label)


func _on_node_removed(node: Node) -> void:
	var label := int(_labels.get(node.get_instance_id(), 0))
	if label == 0:
		return
	_live.erase(label)
	_observe("node_removed", label)


func _on_physics_frame() -> void:
	_observe("physics_frame")


func _on_process_frame() -> void:
	_process_ordinal += 1
	_observe("process_frame")


func _observe(kind: String, event_instance: int = 0) -> Dictionary:
	var scale := Engine.time_scale
	var lives: Array[Dictionary] = []
	for label: int in _live:
		var game := _live[label] as Gameplay
		if not is_instance_valid(game) or not game.is_inside_tree() or game.flow == null:
			continue
		lives.append({
			"instance": label, "space": game.get_world_3d().space.get_id(),
			"state": game.flow.state, "shots_used": game.shots_used,
			"local_slowmo": bool(game.get("_slowmo_active")), "goal_signals": _goals[label],
		})
	_sample_ordinal += 1
	_sample_counts[kind] = int(_sample_counts.get(kind, 0)) + 1
	var exposure := false
	if scale < 1.0 and lives.size() == 2:
		var hitter := lives[0]
		var sibling := lives[1]
		exposure = (hitter.instance == 1 and hitter.local_slowmo and sibling.instance == 2
			and hitter.space != sibling.space and not sibling.local_slowmo and sibling.goal_signals == 0)
	var snapshot := {"scale": scale, "live": lives, "exposure": exposure}
	var frame := kind in ["physics_frame", "process_frame"]
	var record := {"sample": _sample_ordinal, "kind": kind, "instance": event_instance,
		"physics_frame": Engine.get_physics_frames(), "process_frame": _process_ordinal,
		"elapsed_usec": Time.get_ticks_usec() - _start_usec, "state": snapshot}
	if exposure:
		_exposure_counts[kind] = int(_exposure_counts.get(kind, 0)) + 1
		if _exposure_first.is_empty():
			_exposure_first = record
		_exposure_last = record
	if not frame or snapshot != _last_snapshot:
		if _trace.size() < TRACE_LIMIT:
			_trace.append(record)
		else:
			_dropped += 1
	_last_snapshot = snapshot
	return record


func _run_trial(condition: String, aims: Array[Vector3], output: String) -> void:
	var sim := LevelSim.new(self)
	var hitter := sim.create(LEVEL_ID, {}, FULL_OPTIONS)
	var sibling: LevelSim.Sim
	var hitter_create := _observe("hitter_created", 1)
	if condition == "overlap":
		sibling = sim.create(LEVEL_ID, {}, FULL_OPTIONS)
	var sibling_create: Dictionary = {}
	if sibling != null:
		sibling_create = _observe("sibling_created", 2)
	var hit := hitter.game as Gameplay
	if not hit.load_failed and hit.level != null and hit.level.goal_required == REQUIRED:
		hitter.shots.assign(aims)
		await sim.run_all([hitter])
	var terminal := {"load_failed": hit.load_failed, "fired": hit.shots_used,
		"removed": hit.tracker.removed_count() if hit.tracker != null else null,
		"victory": hit.flow != null and hit.flow.state == GameFlow.State.VICTORY,
		"stars": hit.stars}
	_observe("hitter_returned", 1)
	hitter.free_sim()
	_observe("hitter_deletion_queued", 1)
	await process_frame
	await process_frame
	var hitter_exited := not _live.has(1)
	var teardown := _observe("hitter_teardown_checkpoint", 1)
	if condition == "isolated" and hitter_exited:
		sibling = sim.create(LEVEL_ID, {}, FULL_OPTIONS)
		sibling_create = _observe("sibling_created", 2)
	await physics_frame
	await process_frame
	var sibling_idle := false
	if sibling != null:
		sibling_idle = not sibling.game.load_failed and sibling.game.shots_used == 0 and int(_goals.get(2, 0)) == 0
		sibling.free_sim()
	await process_frame
	await process_frame
	var observed := not _exposure_first.is_empty()
	var distinct: bool = _worlds.has(1) and _worlds.has(2) and _worlds[1] != _worlds[2]
	var streams := int(_sample_counts.get("physics_frame", 0)) > 0 and int(_sample_counts.get("process_frame", 0)) > 0
	var expected_lifetime := false
	if not sibling_create.is_empty():
		if condition == "overlap":
			expected_lifetime = (sibling_create.state.live.size() == 2 and teardown.state.live.size() == 1
				and sibling_create.physics_frame == hitter_create.physics_frame)
		else:
			expected_lifetime = sibling_create.state.live.size() == 1 and teardown.state.live.is_empty()
	var complete: bool = (distinct and expected_lifetime and hitter_exited and not _live.has(2) and sibling_idle and streams
		and _dropped == 0 and terminal.victory and terminal.stars == 3 and terminal.fired == AIM_COUNT
		and int(_goals.get(1, 0)) > 0 and not sibling_create.is_empty())
	var result := {
		"condition": condition, "status": "complete" if complete else "inconclusive",
		"engine": Engine.get_version_info().string, "terminal": terminal,
		"instance_spaces": _worlds, "distinct_spaces": distinct, "goal_signals": _goals,
		"expected_lifetime_observed": expected_lifetime,
		"idle_sibling": sibling_idle, "hitter_exited_before_checkpoint": hitter_exited,
		"teardown_checkpoint": teardown, "sibling_creation": sibling_create,
		"sample_counts": _sample_counts, "exposure_observed": observed,
		"exposure_samples": _exposure_counts, "exposure_first": _exposure_first,
		"exposure_last": _exposure_last, "trace_entries_dropped": _dropped, "trace": _trace,
	}
	var file := FileAccess.open(output, FileAccess.WRITE)
	if file == null:
		printerr("Unable to save trial JSON: ", output)
		quit(2)
		return
	file.store_string(JSON.stringify(result, "\t") + "\n")
	file.close()
	print("EXPERIMENT_A ", JSON.stringify({
		"condition": condition, "status": result.status, "exposure_observed": observed,
		"physics_exposure_samples": _exposure_counts.get("physics_frame", 0),
		"process_exposure_samples": _exposure_counts.get("process_frame", 0),
	}))
	quit(0 if complete else 1)
