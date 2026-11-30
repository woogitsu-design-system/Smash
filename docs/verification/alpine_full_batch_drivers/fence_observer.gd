extends SceneTree
## Origin attribution only. The solver's existing physics and cleanup drive this observer.

const Solver := preload("res://lifecycle_fence/solver_observed.gd")
const LevelHash := preload("res://tests/gameplay/support/level_hash.gd")
const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const LEVEL := 9108
const GOAL := 12
const CAP := 6
const BATCH := 40

var _attached: Dictionary = {}
var _live: Dictionary = {}
var _events: Array[Dictionary] = []
var _peaks: Array[Dictionary] = []
var _errors: Array[String] = []
var _created := 0
var _max_event_worlds := 0
var _frame_counts: Dictionary = {}

signal replay_departed

var _replay_journal: Array[Dictionary] = []
var _serial_exits: Dictionary = {}
var _pending_replay := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 3 or args[2] not in ["stock", "fence"]:
		printerr("Usage: -- SOLUTION_PATH OBSERVATION_PATH stock|fence")
		quit(2)
		return
	var hasher := LevelHash.new(self)
	await hasher.prepare()
	var loaded := LevelLoader.load_level(LEVEL, ProductCatalog.load_default())
	if not loaded["ok"]:
		printerr("Could not load the calibrated fixture")
		quit(2)
		return
	var level: LevelDefinition = loaded["level"]
	if level.goal_required != GOAL or level.three_star_max_shots != CAP:
		printerr("Calibrated goal or shot cap differs")
		quit(2)
		return
	node_added.connect(_on_node_added)
	physics_frame.connect(_sample_frame.bind("physics_frame"))
	process_frame.connect(_sample_frame.bind("process_frame"))
	var solver := Solver.new(self)
	solver.beam_width = 1
	solver.offsets_per_body = 5
	solver.batch_size = BATCH
	solver.jitter = 0.0
	solver.jitter_seed = 1
	solver.extra_options = {"lite": false, "hud": false}
	solver.on_created = _on_created
	solver.note_replay = _note_replay
	if args[2] == "fence":
		solver.await_replay_exit = _await_replay_exit
	var result: Dictionary = await solver.solve(LEVEL, CAP)
	await process_frame
	await process_frame
	var observation := {
		"level": LEVEL, "batch_size": BATCH, "events": _events, "peaks": _peaks,
		"created": _created, "max_event_worlds": _max_event_worlds, "frames": _frame_counts,
		"errors": _errors, "unlabelled_game_ids": _attached.keys(), "live_on_finish": _live.keys(),
		"final_scale": Engine.time_scale, "sims": int(result.get("sims", -1)),
		"arm": args[2], "replay_journal": _replay_journal, "pending_replay": _pending_replay,
	}
	if not _write_json(args[1], observation):
		printerr("Could not write lifecycle observation")
		quit(2)
		return
	if result.has("error"):
		printerr("Search error: ", result.error)
		quit(2)
		return
	var aims: Array = []
	for shot: Vector3 in result["shots"]:
		aims.append([shot.x, shot.y, shot.z])
	var proof := {"level": LEVEL, "required": GOAL, "three_star_max_shots": CAP,
		"shots": aims, "shots_used": result["shots_used"], "stars": result["stars"],
		"removed": result["removed"], "sims": result["sims"], "solved": result["solved"],
		"physics": hasher.physics_parts(), "hash": ""}
	if not _write_json(args[0], proof):
		printerr("Could not write exact aim proof")
		quit(2)
		return
	if not _errors.is_empty() or not _attached.is_empty() or not _live.is_empty() or _created != result["sims"]:
		printerr("Incomplete lifecycle observation")
		quit(2)
		return
	quit(0 if result["solved"] and result["stars"] == 3 else 1)


func _on_node_added(node: Node) -> void:
	var game := node as Gameplay
	if game != null and not bool(game.options.get("lite", true)):
		_attached[game.get_instance_id()] = true


func _on_created(s: LevelSim.Sim, origin: String, depth: int, batch_start: int, candidate_index: int) -> void:
	var viewport: SubViewport = s.viewport
	var game: Gameplay = s.game
	var id := viewport.get_instance_id()
	var game_id := game.get_instance_id()
	if _live.has(id) or not _attached.erase(game_id):
		_errors.append("Duplicate or unattached factory world: %d" % id)
		return
	var marker := {"viewport_id": id, "game_id": game_id, "world": game.get_world_3d().space.get_id(),
		"origin": origin, "depth": depth, "batch_start": batch_start, "candidate_index": candidate_index}
	_live[id] = {"marker": marker, "viewport": weakref(viewport)}
	viewport.tree_exited.connect(_on_exited.bind(id), CONNECT_ONE_SHOT)
	_created += 1
	_append_event("created", marker)
	_max_event_worlds = maxi(_max_event_worlds, _live.size())
	if _live.size() > BATCH:
		var roster: Array[Dictionary] = []
		for entry: Dictionary in _live.values():
			var old := (entry["viewport"] as WeakRef).get_ref() as SubViewport
			if old == null:
				_errors.append("Missing viewport before exit was recorded")
				continue
			roster.append({"viewport_id": old.get_instance_id(), "queued_deletion": old.is_queued_for_deletion()})
		_peaks.append({"event": _events.size() - 1, "incoming": id, "roster": roster})


func _on_exited(id: int) -> void:
	if not _live.has(id):
		_errors.append("Exit without matching creation: %d" % id)
		return
	var entry: Dictionary = _live[id]
	_live.erase(id)
	_append_event("exited", entry["marker"])
	if entry["marker"]["origin"] != "candidate_batch":
		_serial_exits[id] = true
	if id == _pending_replay:
		_release_replay.call_deferred(id)


func _note_replay(id: int, phase: String) -> void:
	_replay_journal.append({"viewport_id": id, "phase": phase, "event_count": _events.size(),
		"physics_frame": Engine.get_physics_frames(), "process_frame": Engine.get_process_frames()})
	if phase != "queued" or _serial_exits.has(id):
		return
	if not _is_pending_viewport(id):
		_errors.append("Replay viewport was neither queued nor recorded as exited: %d" % id)


func _is_pending_viewport(id: int) -> bool:
	if not _live.has(id):
		return false
	var entry: Dictionary = _live[id]
	var viewport := (entry["viewport"] as WeakRef).get_ref() as SubViewport
	return entry["marker"]["origin"] != "candidate_batch" and is_instance_valid(viewport) \
		and viewport.is_inside_tree() and viewport.is_queued_for_deletion()


func _await_replay_exit(id: int) -> void:
	if _serial_exits.has(id):
		_note_replay(id, "already_exited")
		return
	if _pending_replay != 0 or not _is_pending_viewport(id):
		_errors.append("Invalid replay fence pending viewport: %d" % id)
		return
	_pending_replay = id
	_note_replay(id, "wait")
	await replay_departed


func _release_replay(id: int) -> void:
	if _pending_replay != id or _live.has(id) or not _serial_exits.has(id):
		_errors.append("Replay fence release lacked matching exit: %d" % id)
		return
	_pending_replay = 0
	_note_replay(id, "released")
	replay_departed.emit()


func _append_event(kind: String, marker: Dictionary) -> void:
	_events.append({"kind": kind, "viewport": marker, "live": _live.size(), "scale": Engine.time_scale,
		"physics_frame": Engine.get_physics_frames(), "process_frame": Engine.get_process_frames()})


func _sample_frame(phase: String) -> void:
	var counts: Dictionary = _frame_counts.get(phase, {"total": 0, "over_batch": 0, "max_live": 0})
	counts["total"] = int(counts["total"]) + 1
	counts["over_batch"] = int(counts["over_batch"]) + int(_live.size() > BATCH)
	counts["max_live"] = maxi(int(counts["max_live"]), _live.size())
	_frame_counts[phase] = counts


func _write_json(path: String, data: Dictionary) -> bool:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify(data, " ", true, true) + "\n")
	var ok := file.get_error() == OK
	file.close()
	return ok
