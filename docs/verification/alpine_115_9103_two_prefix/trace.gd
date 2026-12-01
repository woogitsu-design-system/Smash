extends SceneTree
## Passive observation of one stock two-aim replay on the ordinary 115/9103 fixture.

const Solver := preload("res://tests/gameplay/support/solver.gd")
const LEVEL := 9103
const FIXTURE_PATH := "res://tests/gameplay/levels/level_9103.json"
const FIXTURE_SHA256 := "86600482f3e9013c84130ec6278c7fdc5caf36bf9d934acb9490887c9e0597e5"
const PROOF_SHA256 := "1cec7a7b6b417290c73d58263fa865e8e7bd5920d789fdf69df69ebe432fd4fb"

var _game: Gameplay
var _roster: Dictionary = {}
var _listeners := {"shot_fired": false, "first_contact": false, "item_removed": false, "flow_changed": false}
var _attachment := "unavailable"
var _events: Array[Dictionary] = []
var _errors: Array[String] = []
var _checkpoints: Dictionary = {}
var _removed_signals: Array[String] = []
var _aims: Array[Vector3] = []
var _shots: Array[Dictionary] = []
var _shot_ordinals: Dictionary = {}
var _contact_events := 0
var _sealed := false


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 4 or args[0] != str(LEVEL) or args[1] not in ["lite", "full"]:
		printerr("Usage: -- 9103 <lite|full> TWO_AIM_JSON NEW_TRACE_JSON")
		quit(2)
		return
	var fixture_path := LevelLoader.level_path(LEVEL)
	if fixture_path != FIXTURE_PATH or FileAccess.get_sha256(fixture_path) != FIXTURE_SHA256 \
			or FileAccess.get_sha256(args[2]) != PROOF_SHA256 \
			or FileAccess.file_exists(args[3]):
		printerr("Expected the frozen ordinary fixture and two-aim proof, with a fresh trace path")
		quit(2)
		return
	var mode: String = args[1]
	var proof: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[2]))
	var raw_aims: Array = proof["shots"]
	if raw_aims.size() != 2:
		printerr("Expected exactly two aim vectors")
		quit(2)
		return
	for point: Array in raw_aims:
		var aim := Vector3(point[0], point[1], point[2])
		if not aim.is_finite():
			printerr("Expected exact finite Vector3 aims")
			quit(2)
			return
		_aims.append(aim)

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
	if not _game.load_failed:
		sim.shots = _aims.duplicate()
		await solver.sim.run_all([sim])
		solver.sims_run += 1
	_sealed = true
	var terminal := _terminal(solver, sim)
	_check_parity(terminal, mode)

	sim.free_sim()
	solver = null
	await process_frame
	await process_frame
	if FileAccess.get_sha256(fixture_path) != FIXTURE_SHA256 or FileAccess.get_sha256(args[2]) != PROOF_SHA256:
		_errors.append("An input changed during observation")
	var status := "complete" if _errors.is_empty() else "incomplete"
	var report := {"schema_version": 1, "seed": 115, "level": LEVEL, "mode": mode,
			"fixture_sha256": FIXTURE_SHA256, "proof_sha256": PROOF_SHA256, "aims_m": [_xyz(_aims[0]), _xyz(_aims[1])],
			"fixture_path": FIXTURE_PATH,
			"status": status, "errors": _errors, "listeners": _listeners, "attachment": _attachment,
			"shot_fired_callbacks": _shots.size(), "first_contact_callbacks": _contact_events,
			"events": _events, "shots": _shots, "checkpoints": _checkpoints, "terminal": terminal}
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
	print("TWO_AIM_TRACE level %d mode=%s status=%s" % [LEVEL, mode, status])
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
	_listeners["item_removed"] = _game.tracker.item_removed.connect(_on_item_removed) == OK
	_listeners["flow_changed"] = _game.flow.state_changed.connect(_on_flow_changed) == OK


func _on_shot_fired(shots_left: int) -> void:
	if _sealed:
		return
	var ordinal := _shots.size() + 1
	var ball := _game.projectile as Projectile
	var ball_id := ""
	var variant := ""
	var connected := false
	if is_instance_valid(ball) and ball.is_inside_tree():
		ball_id = str(ball.get_instance_id())
		variant = ball.variant
		if _shot_ordinals.has(ball_id):
			_errors.append("The two launch callbacks reused a projectile")
		else:
			_shot_ordinals[ball_id] = ordinal
			connected = ball.first_contact.connect(_on_first_contact) == OK
	else:
		_errors.append("Shot callback had no projectile")
	_listeners["first_contact"] = connected and (ordinal == 1 or _listeners["first_contact"])
	var aim = _xyz(_aims[ordinal - 1]) if ordinal <= _aims.size() else null
	_event("shot_fired", {"ordinal": ordinal, "projectile_id": ball_id, "variant": variant,
			"shots_used": _game.shots_used, "shots_left": shots_left, "aim_m": aim, "launch": _projectile(ball),
			"contact_listener_installed": connected})
	_shots.append({"ordinal": ordinal, "projectile_id": ball_id, "shot_seq": _events.size(),
			"first_contact_seq": null})
	if ordinal > _aims.size() or _game.shots_used != ordinal or shots_left != 12 - ordinal or variant != "normal":
		_errors.append("Actual shot order, ammo or projectile variant differs")


func _on_first_contact(ball: Projectile, position: Vector3, collider: Object) -> void:
	if _sealed:
		return
	_contact_events += 1
	var ball_id := str(ball.get_instance_id()) if is_instance_valid(ball) else ""
	var ordinal := int(_shot_ordinals.get(ball_id, 0))
	var identity := _identity(collider)
	if ordinal == 0 or identity["status"] != "resolved":
		_errors.append("First-contact projectile or collider identity unresolved")
	_event("first_contact", {"ordinal": ordinal, "projectile_id": ball_id, "collider": identity,
			"position_m": _xyz(position)})
	if ordinal == 0:
		return
	var shot: Dictionary = _shots[ordinal - 1]
	if shot["first_contact_seq"] != null:
		_errors.append("A projectile delivered multiple first-contact reports")
	else:
		shot["first_contact_seq"] = _events.size()


func _on_item_removed(item_id: String, position: Vector3, destroyed: bool) -> void:
	if _sealed:
		return
	if not _roster.has(item_id):
		_errors.append("Tracker removal had no authored item identity")
	_removed_signals.append(item_id)
	_event("item_removed", {"item_id": item_id, "product_id": _roster.get(item_id),
			"position_m": _xyz(position), "destroyed": destroyed})


func _on_flow_changed(previous: int, current: int) -> void:
	if _sealed:
		return
	_event("flow_changed", {"previous": GameFlow.state_name(previous), "current": GameFlow.state_name(current)})
	if _game.shots_used != 1:
		return
	if previous == GameFlow.State.RESOLVING and current == GameFlow.State.READY:
		_boundary("after_first_ready")
	elif previous == GameFlow.State.READY and current == GameFlow.State.AIMING:
		_boundary("before_second_spawn")


func _boundary(label: String) -> void:
	if _checkpoints.has(label):
		_errors.append("Duplicate inter-shot boundary: " + label)
		return
	var sample := _mask_checkpoint()
	sample["event_seq"] = _events.size()
	if label == "before_second_spawn":
		sample["surviving_counted_bodies"] = _surviving_counted_bodies()
	_checkpoints[label] = sample
	if _shots.size() != 1 or _game.shots_left != 11 or is_instance_valid(_game.projectile):
		_errors.append("Expected one actual shot and a cleared projectile at " + label)


func _surviving_counted_bodies() -> Dictionary:
	var tracker := _game.tracker
	var bodies: Dictionary = {}
	for item in _game.level.items:
		if item.counts_for_goal and not item.protected and not tracker.is_gone(item.id):
			bodies[item.id] = _counted_body_sample(item.id, item.product_id)
	return bodies


func _counted_body_sample(item_id: String, product_id: String) -> Dictionary:
	var sample := {"item_id": item_id, "product_id": product_id, "available": false,
			"unavailable_reason": null, "origin_m": null, "basis_columns": null,
			"linear_velocity_mps": null, "angular_velocity_radps": null, "sleeping": null, "off_platform": null}
	var handle: Variant = _game.bodies_by_id.get(item_id)
	var body: ProductBody = handle as ProductBody if is_instance_valid(handle) else null
	if body == null:
		sample["unavailable_reason"] = "missing_or_freed"
	elif not body.is_inside_tree():
		sample["unavailable_reason"] = "outside_tree"
	elif body.is_destroyed:
		sample["unavailable_reason"] = "destroyed"
	elif body.is_queued_for_deletion():
		sample["unavailable_reason"] = "queued_for_deletion"
	elif body.item_id != item_id or str(body.profile.get("id", "")) != product_id:
		sample["unavailable_reason"] = "identity_mismatch"
	else:
		var pose := body.global_transform
		sample["available"] = true
		sample["origin_m"] = _xyz(pose.origin)
		sample["basis_columns"] = [_xyz(pose.basis.x), _xyz(pose.basis.y), _xyz(pose.basis.z)]
		sample["linear_velocity_mps"] = _xyz(body.linear_velocity)
		sample["angular_velocity_radps"] = _xyz(body.angular_velocity)
		sample["sleeping"] = body.sleeping
		sample["off_platform"] = _game.tracker.is_off_platform(pose.origin)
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


func _projectile(ball: Projectile) -> Variant:
	if not is_instance_valid(ball) or not ball.is_inside_tree():
		return null
	return {"instance_id": str(ball.get_instance_id()), "variant": ball.variant,
			"position_m": _xyz(ball.global_position), "linear_velocity_mps": _xyz(ball.linear_velocity),
			"has_hit": ball.has_hit, "age_s": ball.age}


func _mask_checkpoint() -> Dictionary:
	var sample := _clock()
	var counted: Array[String] = []
	var gone: Array[String] = []
	for item in _game.level.items:
		if _game.tracker.is_removed(item.id):
			counted.append(item.id)
		if _game.tracker.is_gone(item.id):
			gone.append(item.id)
	sample.merge({"flow_state": GameFlow.state_name(_game.flow.state), "shots_used": _game.shots_used,
			"shots_left": _game.shots_left, "projectile_present": is_instance_valid(_game.projectile),
			"removed": _game.tracker.removed_count(), "removed_ids": counted, "gone_ids": gone,
			"item_removed_signal_ids": _removed_signals.duplicate()})
	return sample


func _terminal(solver: Solver, sim: Variant) -> Dictionary:
	var summary := {"load_ok": false, "physics_waits": sim.ticks, "queued_aims_fired": sim.fired,
			"queued_aims_count": sim.shots.size()}
	if _game.load_failed or _game.level == null or _game.flow == null or _game.tracker == null \
			or _game.level.source_path != FIXTURE_PATH:
		_errors.append("Fixture never reached a valid terminal readout")
		return summary
	var stock := solver._state_of(sim, _aims)
	var depth_two := {"removed": [stock["removed"]] if stock["all_fired"] else [],
			"won": stock["all_fired"] and stock["won"] and stock["stars"] == 3}
	summary.merge(_mask_checkpoint())
	summary.merge({"lite": _game.lite, "hud_enabled": is_instance_valid(_game.hud),
			"world": _game.level.world, "required": stock["required"], "base_shots": _game.level.base_shots,
			"total_shots": _game.total_shots, "three_star_cap": _game.level.three_star_max_shots,
			"energy_multiplier": _game.energy_multiplier, "ball_grants": not _game.level.ball_sequence.is_empty(),
			"stars": stock["stars"], "depth_two_result": depth_two})
	summary["load_ok"] = true
	return summary


func _validate_mask(sample: Dictionary, label: String, terminal: Dictionary) -> void:
	var received: Array = sample["item_removed_signal_ids"].duplicate()
	var counted: Array = sample["removed_ids"].duplicate()
	received.sort()
	counted.sort()
	if received != counted or counted.size() != sample["removed"]:
		_errors.append("Counted callbacks do not match the tracker at " + label)
	for item_id: String in counted:
		if item_id not in sample["gone_ids"] or item_id not in terminal["removed_ids"]:
			_errors.append("Counted mask is inconsistent at " + label)
	for item_id: String in sample["gone_ids"]:
		if item_id not in terminal["gone_ids"]:
			_errors.append("Gone mask exceeds terminal at " + label)


func _check_parity(terminal: Dictionary, mode: String) -> void:
	if not terminal["load_ok"]:
		return
	var lite := mode == "lite"
	if terminal["lite"] != lite or terminal["hud_enabled"] or terminal["world"] != "alpine" \
			or terminal["required"] != 7 or terminal["base_shots"] != 12 or terminal["total_shots"] != 12 \
			or terminal["three_star_cap"] != 6 or terminal["energy_multiplier"] != 1.0 or terminal["ball_grants"]:
		_errors.append("Ordinary replay controls differ")
	if _listeners.values().has(false) or _attachment == "unavailable" or _shots.size() != 2 or _shot_ordinals.size() != 2:
		_errors.append("Expected all listeners and two actual launches with distinct projectiles")
	if terminal["queued_aims_count"] != 2 or terminal["queued_aims_fired"] != 2 or terminal["shots_used"] != 2 \
			or terminal["shots_left"] != 10 or terminal["projectile_present"]:
		_errors.append("Ordinary two-shot accounting differs")
	var expected := {"removed": [6] if lite else [5], "won": false}
	if (terminal["depth_two_result"] != expected or terminal["flow_state"] != "READY"
			or terminal["stars"] != 0 or not (1 <= terminal["physics_waits"] and terminal["physics_waits"] <= 6000)):
		_errors.append("Stock ordinary depth-two parity differs")
	_validate_mask(terminal, "terminal", terminal)
	for label: String in ["after_first_ready", "before_second_spawn"]:
		if not _checkpoints.has(label):
			_errors.append("Missing inter-shot boundary: " + label)
		else:
			_validate_mask(_checkpoints[label], label, terminal)
