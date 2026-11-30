extends SceneTree
## Passive first-READY no-shot observation on the original Alpine 9102 fixture.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const LEVEL := 9102
const FIXTURE_PATH := "res://tests/gameplay/levels/level_9102.json"
const FIXTURE_SHA256 := "0914c4307392b7def6bd902e7deea66184588b9c430a206b164e8f6a8744f368"
const PRE_SPAWN_BODY_IDS := ["p08", "p10", "p12"]
const PRE_SPAWN_CHECKPOINTS := ["loaded_while_loading", "loading_to_ready"]

var _game: Gameplay
var _roster: Dictionary = {}
var _listeners := {"shot_fired": false, "flow_changed": false}
var _attachment := "unavailable"
var _events: Array[Dictionary] = []
var _errors: Array[String] = []
var _pre_spawn: Dictionary = {}
var _shot_events := 0
var _sealed := false


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 3 or args[0] != str(LEVEL) or args[1] not in ["lite", "full"]:
		printerr("Usage: -- 9102 <lite|full> NEW_TRACE_JSON")
		quit(2)
		return
	var fixture_path := LevelLoader.level_path(LEVEL)
	if fixture_path != FIXTURE_PATH or FileAccess.get_sha256(fixture_path) != FIXTURE_SHA256 \
			or FileAccess.file_exists(args[2]):
		printerr("Expected the frozen original fixture and a fresh trace path")
		quit(2)
		return
	var mode: String = args[1]
	var runner := LevelSim.new(self)
	var options := {"lite": false, "hud": false} if mode == "full" else {}
	var sim := runner.create(LEVEL, {}, options)
	_game = sim.game
	_listeners["shot_fired"] = _game.shot_fired.connect(_on_shot_fired) == OK
	if _game.is_node_ready():
		_attach_modules("already_ready")
	elif _game.level_started.connect(_on_level_started, CONNECT_ONE_SHOT) != OK:
		_errors.append("Could not bind the level-start callback")
	# The stock Sim queue starts empty. Stock run_all stops when it observes READY.
	if not _game.load_failed:
		await runner.run_all([sim])
	_sealed = true
	var terminal := _terminal(sim)
	_check_parity(terminal, mode)

	sim.free_sim()
	runner = null
	await process_frame
	await process_frame
	if FileAccess.get_sha256(fixture_path) != FIXTURE_SHA256:
		_errors.append("The fixture changed during observation")
	var status := "complete" if _errors.is_empty() else "incomplete"
	var report := {"schema_version": 1, "seed": 41, "level": LEVEL, "mode": mode,
			"fixture_sha256": FIXTURE_SHA256, "fixture_path": FIXTURE_PATH,
			"status": status, "errors": _errors, "listeners": _listeners, "attachment": _attachment,
			"shot_fired_callbacks": _shot_events, "events": _events, "terminal": terminal,
			"pre_spawn": _pre_spawn}
	var file := FileAccess.open(args[2], FileAccess.WRITE)
	if file == null:
		printerr("Could not write no-shot trace")
		quit(2)
		return
	file.store_string(JSON.stringify(report, " ", true, true) + "\n")
	var written := file.get_error() == OK
	file.close()
	if not written:
		printerr("Could not finish no-shot trace")
		quit(2)
		return
	print("NO_SHOT_TRACE level %d mode=%s status=%s" % [LEVEL, mode, status])
	quit(0 if status == "complete" else 2)


func _on_level_started(level_id: int) -> void:
	if level_id != LEVEL:
		_errors.append("Unexpected level-start identity")
		return
	_attach_modules("level_started")


func _attach_modules(source: String) -> void:
	if _game.load_failed or _game.level == null or _game.flow == null or _game.tracker == null \
			or _game.level.source_path != FIXTURE_PATH:
		_errors.append("Gameplay modules unavailable at observer attachment")
		return
	_attachment = source
	for item in _game.level.items:
		_roster[item.id] = item.product_id
	_listeners["flow_changed"] = _game.flow.state_changed.connect(_on_flow_changed) == OK
	_capture_pre_spawn("loaded_while_loading", GameFlow.State.LOADING)


func _on_shot_fired(_shots_left: int) -> void:
	if not _sealed:
		_shot_events += 1


func _on_flow_changed(previous: int, current: int) -> void:
	if not _sealed:
		var row := _clock()
		row.merge({"seq": _events.size() + 1, "kind": "flow_changed",
				"previous": GameFlow.state_name(previous), "current": GameFlow.state_name(current)})
		_events.append(row)
		if previous == GameFlow.State.LOADING and current == GameFlow.State.READY:
			_capture_pre_spawn("loading_to_ready", GameFlow.State.READY)


func _capture_pre_spawn(name: String, expected_state: int) -> void:
	if _pre_spawn.has(name):
		return
	var sample := _clock()
	var projectile_present := is_instance_valid(_game.projectile)
	var state: int = _game.flow.state
	sample.merge({"flow_state": GameFlow.state_name(state), "shots_used": _game.shots_used,
			"projectile_present": projectile_present, "attachment": _attachment,
			"removed": _game.tracker.removed_count()})
	if state != expected_state or _game.shots_used != 0 or projectile_present or sample["removed"] != 0:
		_errors.append("Unexpected flow, ammo, projectile or counted removal at " + name)
	var bodies: Dictionary = {}
	for item_id: String in PRE_SPAWN_BODY_IDS:
		bodies[item_id] = _pre_spawn_body(item_id, name)
	sample["bodies"] = bodies
	_pre_spawn[name] = sample


func _body_handle(item_id: String) -> ProductBody:
	var handle: Variant = _game.bodies_by_id.get(item_id)
	return handle as ProductBody if is_instance_valid(handle) else null


func _valid_tracked_body(body: ProductBody, item_id: String) -> bool:
	return (body != null and body.is_inside_tree() and not body.is_destroyed and body.item_id == item_id
			and str(body.profile.get("id", "")) == _roster.get(item_id))


func _pre_spawn_body(item_id: String, checkpoint: String) -> Dictionary:
	var body := _body_handle(item_id)
	var in_tree := body != null and body.is_inside_tree()
	var sample := {"item_id": item_id, "product_id": _roster.get(item_id), "in_tree": in_tree,
			"origin_m": null, "basis_columns": null, "linear_velocity_mps": null,
			"angular_velocity_radps": null, "sleeping": null}
	if not _valid_tracked_body(body, item_id):
		_errors.append("Required pre-spawn body unavailable at " + checkpoint + ": " + item_id)
		return sample
	var pose := body.global_transform
	sample["origin_m"] = _xyz(pose.origin)
	sample["basis_columns"] = [_xyz(pose.basis.x), _xyz(pose.basis.y), _xyz(pose.basis.z)]
	sample["linear_velocity_mps"] = _xyz(body.linear_velocity)
	sample["angular_velocity_radps"] = _xyz(body.angular_velocity)
	sample["sleeping"] = body.sleeping
	return sample


func _xyz(point: Vector3) -> Variant:
	if not point.is_finite():
		_errors.append("Nonfinite world-space vector")
		return null
	return [point.x, point.y, point.z]


func _clock() -> Dictionary:
	return {"physics_frame": Engine.get_physics_frames(), "process_frame": Engine.get_process_frames(),
			"time_scale": Engine.time_scale}


func _terminal(sim: LevelSim.Sim) -> Dictionary:
	var summary := _clock()
	summary.merge({"load_ok": false, "physics_waits": sim.ticks, "queued_aims_fired": sim.fired,
			"queued_aims_count": sim.shots.size(), "tracked_bodies_valid": false})
	if _game.load_failed or _game.level == null or _game.flow == null or _game.tracker == null \
			or _game.level.source_path != FIXTURE_PATH:
		_errors.append("Fixture never reached a valid terminal readout")
		return summary
	var counted: Array[String] = []
	var gone: Array[String] = []
	for item in _game.level.items:
		if _game.tracker.is_removed(item.id):
			counted.append(item.id)
		if _game.tracker.is_gone(item.id):
			gone.append(item.id)
	summary.merge({"lite": _game.lite, "hud_enabled": is_instance_valid(_game.hud),
			"world": _game.level.world, "required": _game.level.goal_required, "base_shots": _game.level.base_shots,
			"total_shots": _game.total_shots, "three_star_cap": _game.level.three_star_max_shots,
			"shots_used": _game.shots_used, "shots_left": _game.shots_left,
			"energy_multiplier": _game.energy_multiplier, "ball_grants": not _game.level.ball_sequence.is_empty(),
			"projectile_present": is_instance_valid(_game.projectile), "flow_state": GameFlow.state_name(_game.flow.state),
			"stars": _game.stars, "removed": _game.tracker.removed_count(), "removed_ids": counted, "gone_ids": gone})
	var tracked_bodies_valid := true
	for item_id: String in PRE_SPAWN_BODY_IDS:
		if not _valid_tracked_body(_body_handle(item_id), item_id):
			tracked_bodies_valid = false
	summary["tracked_bodies_valid"] = tracked_bodies_valid
	summary["load_ok"] = true
	return summary


func _check_parity(terminal: Dictionary, mode: String) -> void:
	for checkpoint: String in PRE_SPAWN_CHECKPOINTS:
		if not _pre_spawn.has(checkpoint):
			_errors.append("Missing no-shot checkpoint: " + checkpoint)
	if not terminal["load_ok"]:
		return
	if terminal["lite"] != (mode == "lite") or terminal["hud_enabled"] or terminal["world"] != "alpine" \
			or terminal["required"] != 3 or terminal["base_shots"] != 11 or terminal["total_shots"] != 11 \
			or terminal["three_star_cap"] != 5 or terminal["energy_multiplier"] != 1.0 or terminal["ball_grants"]:
		_errors.append("Ordinary no-shot controls differ")
	if _listeners.values().has(false) or _attachment == "unavailable" or _shot_events != 0:
		_errors.append("Expected both listeners and no shot")
	if not terminal["tracked_bodies_valid"]:
		_errors.append("Required tracked body unavailable at stock READY stop")
	if terminal["queued_aims_count"] != 0 or terminal["queued_aims_fired"] != 0 or terminal["shots_used"] != 0 \
			or terminal["shots_left"] != 11 or terminal["projectile_present"]:
		_errors.append("No-shot queue, projectile or ammo differs")
	if (terminal["flow_state"] != "READY" or terminal["stars"] != 0 or terminal["removed"] != 0
			or _events.size() != 1 or not (1 <= terminal["physics_waits"] and terminal["physics_waits"] <= 6000)):
		_errors.append("No-shot run did not stop at stock first READY")
