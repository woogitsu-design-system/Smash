extends SceneTree
## Passive observation of the stock one-aim replay on the selected 9102 fixture.

const Solver := preload("res://tests/gameplay/support/solver.gd")
const LEVEL := 9102
const FIXTURE_PATH := "res://tests/gameplay/levels/level_9102.json"
const FIXTURE_SHA256 := "bc37ebca20c83935e0a351780c6e3b7bc44ffa307b0e50c47ea97258367fdbb4"
const PROOF_SHA256 := "3c6721de4726f3bb85aa7d36a18511d0357666a34baef8169b835be2264439dd"
const BODY_IDS := ["p01", "p02", "p03", "p10", "p14"]
const PRE_SPAWN_BODY_IDS := ["p08", "p10", "p12"]
const PRE_SPAWN_CHECKPOINTS := ["loaded_while_loading", "loading_to_ready", "ready_to_aiming_pre_spawn"]

var _game: Gameplay
var _roster: Dictionary = {}
var _platform: Dictionary = {}
var _listeners := {"shot_fired": false, "first_contact": false, "item_removed": false, "flow_changed": false}
var _attachment := "unavailable"
var _events: Array[Dictionary] = []
var _errors: Array[String] = []
var _checkpoints: Dictionary = {}
var _pre_spawn: Dictionary = {}
var _removed_signals: Array[String] = []
var _projectile_id := ""
var _projectile_variant := ""
var _shot_events := 0
var _contact_events := 0
var _sealed := false


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 4 or args[0] != str(LEVEL) or args[1] not in ["lite", "full"]:
		printerr("Usage: -- 9102 <lite|full> ONE_AIM_JSON NEW_TRACE_JSON")
		quit(2)
		return
	var fixture_path := LevelLoader.level_path(LEVEL)
	if fixture_path != FIXTURE_PATH or FileAccess.get_sha256(fixture_path) != FIXTURE_SHA256 \
			or FileAccess.get_sha256(args[2]) != PROOF_SHA256 \
			or FileAccess.file_exists(args[3]):
		printerr("Expected the frozen selected fixture and aim, with a fresh trace path")
		quit(2)
		return
	var mode: String = args[1]
	var proof: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[2]))
	var point: Array = proof["shots"][0]
	var aim := Vector3(point[0], point[1], point[2])
	if not aim.is_finite():
		printerr("Expected the exact finite Vector3 aim")
		quit(2)
		return

	var solver := Solver.new(self)
	if mode == "full":
		solver.extra_options = {"lite": false, "hud": false}
	# Mirror Solver.replay, using its untouched LevelSim, game options and state readout.
	var sim := solver.sim.create(LEVEL, {}, solver.extra_options)
	_game = sim.game
	_listeners["shot_fired"] = _game.shot_fired.connect(_on_shot_fired) == OK
	if _game.is_node_ready():
		_attach_modules("already_ready")
	elif _game.level_started.connect(_on_level_started, CONNECT_ONE_SHOT) != OK:
		_errors.append("Could not bind the level-start callback")
	var shots := [aim]
	if not _game.load_failed:
		sim.shots = shots.duplicate()
		await solver.sim.run_all([sim])
		solver.sims_run += 1
	_sealed = true
	var terminal := _terminal(solver, sim, shots)
	_check_parity(terminal, mode)

	sim.free_sim()
	solver = null
	await process_frame
	await process_frame
	if FileAccess.get_sha256(fixture_path) != FIXTURE_SHA256 or FileAccess.get_sha256(args[2]) != PROOF_SHA256:
		_errors.append("An input changed during observation")
	var status := "complete" if _errors.is_empty() else "incomplete"
	var report := {"schema_version": 1, "seed": 41, "level": LEVEL, "mode": mode,
			"fixture_sha256": FIXTURE_SHA256, "proof_sha256": PROOF_SHA256, "aim_m": _xyz(aim),
			"fixture_path": FIXTURE_PATH,
			"status": status, "errors": _errors, "listeners": _listeners, "attachment": _attachment,
			"shot_fired_callbacks": _shot_events, "first_contact_callbacks": _contact_events,
			"platform": _platform, "events": _events, "checkpoints": _checkpoints, "terminal": terminal,
			"pre_spawn": _pre_spawn}
	var file := FileAccess.open(args[3], FileAccess.WRITE)
	if file == null:
		printerr("Could not write paired replay trace")
		quit(2)
		return
	file.store_string(JSON.stringify(report, " ", true, true) + "\n")
	var written := file.get_error() == OK
	file.close()
	if not written:
		printerr("Could not finish paired replay trace")
		quit(2)
		return
	if terminal.has("replay"):
		print("REPLAY ", JSON.stringify(terminal["replay"]))
	print("MODE_TRACE level %d mode=%s status=%s" % [LEVEL, mode, status])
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
	var tracker := _game.tracker
	_platform = {"center_m": _xyz(tracker.platform_center), "radius_m": tracker.platform_radius,
			"top_y_m": tracker.platform_top_y, "kill_y_m": tracker.kill_y,
			"below_margin_m": GoalTracker.BELOW_MARGIN, "under_slab_margin_m": GoalTracker.UNDER_SLAB_MARGIN}
	_listeners["item_removed"] = tracker.item_removed.connect(_on_item_removed) == OK
	_listeners["flow_changed"] = _game.flow.state_changed.connect(_on_flow_changed) == OK
	_capture_pre_spawn("loaded_while_loading", GameFlow.State.LOADING)


func _on_shot_fired(shots_left: int) -> void:
	if _sealed:
		return
	_shot_events += 1
	var ball := _game.projectile as Projectile
	if is_instance_valid(ball):
		_projectile_id = str(ball.get_instance_id())
		_projectile_variant = ball.variant
		_listeners["first_contact"] = ball.first_contact.connect(_on_first_contact) == OK
	else:
		_errors.append("Shot callback had no projectile")
	_event("shot_fired", {"projectile_id": _projectile_id, "variant": _projectile_variant,
			"shots_used": _game.shots_used, "shots_left": shots_left,
			"contact_listener_installed": _listeners["first_contact"]})
	_checkpoints["shot"] = _checkpoint()


func _on_first_contact(ball: Projectile, position: Vector3, collider: Object) -> void:
	if _sealed:
		return
	_contact_events += 1
	var ball_id := str(ball.get_instance_id()) if is_instance_valid(ball) else ""
	var identity := _identity(collider)
	if ball_id.is_empty() or ball_id != _projectile_id or identity["status"] != "resolved":
		_errors.append("First-contact projectile or collider identity unresolved")
	_event("first_contact", {"projectile_id": ball_id, "collider": identity, "position_m": _xyz(position)})
	_checkpoints["first_contact"] = _checkpoint()


func _on_item_removed(item_id: String, position: Vector3, destroyed: bool) -> void:
	if _sealed:
		return
	if not _roster.has(item_id):
		_errors.append("Tracker removal had no authored item identity")
	_removed_signals.append(item_id)
	_event("item_removed", {"item_id": item_id, "product_id": _roster.get(item_id),
			"position_m": _xyz(position), "destroyed": destroyed})


func _on_flow_changed(previous: int, current: int) -> void:
	if not _sealed:
		_event("flow_changed", {"previous": GameFlow.state_name(previous), "current": GameFlow.state_name(current)})
		if previous == GameFlow.State.LOADING and current == GameFlow.State.READY:
			_capture_pre_spawn("loading_to_ready", GameFlow.State.READY)
		elif previous == GameFlow.State.READY and current == GameFlow.State.AIMING:
			_capture_pre_spawn("ready_to_aiming_pre_spawn", GameFlow.State.AIMING)


func _capture_pre_spawn(name: String, expected_state: int) -> void:
	if _pre_spawn.has(name):
		return
	var sample := _clock()
	var projectile_present := is_instance_valid(_game.projectile)
	var state: int = _game.flow.state
	sample.merge({"flow_state": GameFlow.state_name(state), "shots_used": _game.shots_used,
			"projectile_present": projectile_present, "attachment": _attachment})
	if state != expected_state or _game.shots_used != 0 or projectile_present:
		_errors.append("Unexpected flow, ammo or projectile at " + name)
	var bodies: Dictionary = {}
	for item_id: String in PRE_SPAWN_BODY_IDS:
		bodies[item_id] = _pre_spawn_body(item_id, name)
	sample["bodies"] = bodies
	_pre_spawn[name] = sample


func _pre_spawn_body(item_id: String, checkpoint: String) -> Dictionary:
	var handle: Variant = _game.bodies_by_id.get(item_id)
	var body: ProductBody = handle as ProductBody if is_instance_valid(handle) else null
	var in_tree := body != null and body.is_inside_tree()
	var sample := {"item_id": item_id, "product_id": _roster.get(item_id), "in_tree": in_tree,
			"origin_m": null, "basis_columns": null, "linear_velocity_mps": null,
			"angular_velocity_radps": null, "sleeping": null}
	if not in_tree or body.is_destroyed or body.item_id != item_id \
			or str(body.profile.get("id", "")) != _roster.get(item_id):
		_errors.append("Required pre-spawn body unavailable at " + checkpoint + ": " + item_id)
		return sample
	var pose := body.global_transform
	sample["origin_m"] = _xyz(pose.origin)
	sample["basis_columns"] = [_xyz(pose.basis.x), _xyz(pose.basis.y), _xyz(pose.basis.z)]
	sample["linear_velocity_mps"] = _xyz(body.linear_velocity)
	sample["angular_velocity_radps"] = _xyz(body.angular_velocity)
	sample["sleeping"] = body.sleeping
	return sample


func _identity(object: Object) -> Dictionary:
	if not is_instance_valid(object):
		return {"status": "unresolved", "reason": "null_or_freed_object"}
	var identity := {"status": "unresolved", "engine_class": object.get_class(),
			"instance_id": str(object.get_instance_id())}
	var node := object as Node
	if node != null and node.is_inside_tree():
		identity["node_name"] = str(node.name)
		identity["node_path"] = str(node.get_path())
	var body := object as ProductBody
	if body != null:
		identity["kind"] = "product"
		identity["item_id"] = body.item_id
		identity["product_id"] = str(body.profile.get("id", ""))
		if _roster.get(body.item_id) == identity["product_id"]:
			identity["status"] = "resolved"
		else:
			identity["reason"] = "product_not_in_authored_roster"
	elif identity.has("node_path"):
		identity["kind"] = "node"
		identity["status"] = "resolved"
	else:
		identity["reason"] = "nonproduct_without_in_tree_node_path"
	return identity


func _xyz(point: Vector3) -> Variant:
	if not point.is_finite():
		_errors.append("Nonfinite world-space vector")
		return null
	return [point.x, point.y, point.z]


func _clock() -> Dictionary:
	return {"physics_frame": Engine.get_physics_frames(), "process_frame": Engine.get_process_frames(),
			"time_scale": Engine.time_scale}


func _event(kind: String, values: Dictionary) -> void:
	values.merge(_clock())
	values["seq"] = _events.size() + 1
	values["kind"] = kind
	_events.append(values)


func _projectile() -> Variant:
	var ball := _game.projectile as Projectile
	if not is_instance_valid(ball) or not ball.is_inside_tree():
		return null
	return {"instance_id": str(ball.get_instance_id()), "variant": ball.variant,
			"position_m": _xyz(ball.global_position), "linear_velocity_mps": _xyz(ball.linear_velocity),
			"has_hit": ball.has_hit, "age_s": ball.age}


func _body(item_id: String) -> Dictionary:
	var tracker := _game.tracker
	# The authored-ID map retains handles to bodies that have left the tree.
	var handle: Variant = _game.bodies_by_id.get(item_id)
	var body := handle as ProductBody if is_instance_valid(handle) else null
	var valid := body != null
	var in_tree := valid and body.is_inside_tree()
	var sample := {"product_id": _roster.get(item_id), "in_tree": in_tree,
			"alive": in_tree and not body.is_destroyed,
			"destroyed": body.is_destroyed if valid else null, "counted_removed": tracker.is_removed(item_id),
			"gone": tracker.is_gone(item_id), "position_m": null, "linear_velocity_mps": null, "com_m": null,
			"off_platform": null, "com_off_platform": null, "below_kill": null}
	if not in_tree:
		return sample
	var origin := body.global_position
	sample["position_m"] = _xyz(origin)
	sample["linear_velocity_mps"] = _xyz(body.linear_velocity)
	sample["off_platform"] = tracker.is_off_platform(origin)
	sample["below_kill"] = origin.y < tracker.kill_y
	# PhysicsDirectBodyState3D.center_of_mass is a world-oriented offset, not a world point.
	var state := PhysicsServer3D.body_get_direct_state(body.get_rid())
	if state != null:
		var com := state.transform.origin + state.center_of_mass
		sample["com_m"] = _xyz(com)
		sample["com_off_platform"] = tracker.is_off_platform(com)
	return sample


func _checkpoint() -> Dictionary:
	var bodies: Dictionary = {}
	for item_id: String in BODY_IDS:
		bodies[item_id] = _body(item_id)
	var sample := _clock()
	sample.merge({"flow_state": GameFlow.state_name(_game.flow.state), "shots_used": _game.shots_used,
			"shots_left": _game.shots_left, "projectile": _projectile(), "bodies": bodies})
	return sample


func _terminal(solver: Solver, sim: Variant, shots: Array) -> Dictionary:
	var summary := {"load_ok": false, "physics_waits": sim.ticks, "queued_aims_fired": sim.fired}
	if _game.load_failed or _game.level == null or _game.flow == null or _game.tracker == null \
			or _game.level.source_path != FIXTURE_PATH:
		_errors.append("Fixture never reached a valid terminal readout")
		return summary
	var stock := solver._state_of(sim, shots)
	var counted: Array[String] = []
	var gone: Array[String] = []
	for item in _game.level.items:
		if _game.tracker.is_removed(item.id):
			counted.append(item.id)
		if _game.tracker.is_gone(item.id):
			gone.append(item.id)
	var received := _removed_signals.duplicate()
	var expected := counted.duplicate()
	received.sort()
	expected.sort()
	_checkpoints["terminal"] = _checkpoint()
	var replay := {"removed": [stock["removed"]] if stock["all_fired"] else [],
			"won": stock["all_fired"] and stock["won"] and stock["stars"] == 3}
	if not stock["all_fired"] and (stock["won"] or stock["lost"]):
		replay["unfired_prefix"] = 1
	summary.merge({"lite": _game.lite, "hud_enabled": is_instance_valid(_game.hud),
			"world": _game.level.world, "required": stock["required"], "base_shots": _game.level.base_shots,
			"total_shots": _game.total_shots, "three_star_cap": _game.level.three_star_max_shots,
			"shots_used": stock["shots_used"], "shots_left": _game.shots_left,
			"energy_multiplier": _game.energy_multiplier, "ball_grants": not _game.level.ball_sequence.is_empty(),
			"projectile_variant": _projectile_variant, "flow_state": GameFlow.state_name(_game.flow.state),
			"stars": stock["stars"], "removed": stock["removed"], "removed_ids": counted, "gone_ids": gone,
			"item_removed_signal_ids": _removed_signals, "signal_mask_matches": received == expected, "replay": replay})
	summary["load_ok"] = true
	return summary


func _check_parity(terminal: Dictionary, mode: String) -> void:
	for checkpoint: String in PRE_SPAWN_CHECKPOINTS:
		if not _pre_spawn.has(checkpoint):
			_errors.append("Missing pre-spawn checkpoint: " + checkpoint)
	if not terminal["load_ok"]:
		return
	var lite := mode == "lite"
	if terminal["lite"] != lite or terminal["hud_enabled"] or terminal["world"] != "alpine" \
			or terminal["required"] != 3 or terminal["base_shots"] != 11 or terminal["total_shots"] != 11 \
			or terminal["three_star_cap"] != 5 or terminal["energy_multiplier"] != 1.0 \
			or terminal["ball_grants"] or terminal["projectile_variant"] != "normal":
		_errors.append("Ordinary replay controls differ")
	if _listeners.values().has(false) or _attachment == "unavailable" or _shot_events != 1 or _contact_events != 1:
		_errors.append("Expected all listeners, one actual shot and one resolved first contact")
	if terminal["queued_aims_fired"] != 1 or terminal["shots_used"] != 1 or terminal["shots_left"] != 10:
		_errors.append("Ordinary one-shot accounting differs")
	var expected := {"removed": [3] if lite else [2], "won": lite}
	if (terminal["replay"] != expected or terminal["flow_state"] != ("VICTORY" if lite else "READY")
			or terminal["stars"] != (3 if lite else 0) or not (1 <= terminal["physics_waits"] and terminal["physics_waits"] <= 6000)):
		_errors.append("Stock ordinary replay parity differs")
	if not terminal["signal_mask_matches"] or terminal["removed_ids"].size() != terminal["removed"]:
		_errors.append("Counted callbacks do not match the terminal tracker")
	for item_id: String in terminal["removed_ids"]:
		if item_id not in terminal["gone_ids"]:
			_errors.append("Counted item absent from terminal gone mask")
