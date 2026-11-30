extends SceneTree
## Passive callback delivery log for the one frozen full-scene opening.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const LEVEL := 9102
const FIXTURE_SHA256 := "bc37ebca20c83935e0a351780c6e3b7bc44ffa307b0e50c47ea97258367fdbb4"
const PROOF_SHA256 := "98845c5a226267ed0415d39a0f5725506ea90fac41957d9326a8cbc18beb01f5"

var _game: Gameplay
var _roster: Dictionary = {}
var _listeners: Dictionary = {
	"shot_fired": false, "first_contact": false, "product_destroyed": false,
	"product_dented": false, "item_removed": false,
}
var _attachment := "unavailable"
var _events: Array[Dictionary] = []
var _errors: Array[String] = []
var _removed_signals: Array[String] = []
var _shot_events := 0
var _contact_events := 0
var _reported_contacts_resolved := 0
var _projectile_id := ""
var _projectile_variant := ""
var _body_listeners_at_shot := false
var _sealed := false


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 3 or args[0] != str(LEVEL):
		printerr("Usage: -- 9102 ONE_AIM_JSON NEW_TRACE_JSON")
		quit(2)
		return
	var fixture_path := LevelLoader.level_path(LEVEL)
	if FileAccess.get_sha256(fixture_path) != FIXTURE_SHA256 or FileAccess.get_sha256(args[1]) != PROOF_SHA256 \
			or FileAccess.file_exists(args[2]):
		printerr("Expected the frozen fixture and aim, with a fresh trace path")
		quit(2)
		return
	var proof: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	var point: Array = proof["shots"][0]
	var aim := Vector3(point[0], point[1], point[2])
	if not aim.is_finite():
		printerr("The exact aim must have finite coordinates")
		quit(2)
		return
	var runner := LevelSim.new(self)
	var sim := runner.create(LEVEL, {}, {"lite": false, "hud": false})
	_game = sim.game
	_listeners["shot_fired"] = _game.shot_fired.connect(_on_shot_fired) == OK
	if _game.is_node_ready():
		_attach_modules("already_ready")
	elif _game.level_started.connect(_on_level_started, CONNECT_ONE_SHOT) != OK:
		_errors.append("Could not bind the level-start callback")
	# Solver.replay queues the aim and delegates firing and termination to run_all.
	sim.shots = [aim]
	await runner.run_all([sim])
	_sealed = true
	var terminal := _terminal(sim.fired, sim.ticks)
	_check_parity(terminal)
	# Preserve the stock replay driver's cleanup boundaries without extending the tape.
	sim.free_sim()
	await process_frame
	await process_frame
	if FileAccess.get_sha256(fixture_path) != FIXTURE_SHA256 or FileAccess.get_sha256(args[1]) != PROOF_SHA256:
		_errors.append("An input changed during observation")
	var status := "complete" if _errors.is_empty() else "incomplete"
	var report := {"seed": 41, "level": LEVEL, "fixture_sha256": FIXTURE_SHA256, "proof_sha256": PROOF_SHA256,
			"aim_m": _xyz(aim), "status": status, "events": _events, "errors": _errors,
			"listeners": _listeners, "attachment": _attachment, "terminal": terminal,
			"shot_fired_callbacks": _shot_events, "first_contact_callbacks": _contact_events,
			"resolved_first_contacts": _reported_contacts_resolved}
	if not _write(args[2], report):
		printerr("Could not write contact trace")
		quit(2)
		return
	print("CONTACT_TRACE level %d status=%s" % [LEVEL, status])
	quit(0 if status == "complete" else 2)


func _on_level_started(level_id: int) -> void:
	if level_id == LEVEL:
		_attach_modules("level_started")
	else:
		_errors.append("Unexpected level-start identity")


func _attach_modules(source: String) -> void:
	if _game.load_failed or _game.level == null or _game.tracker == null or _game.destruction == null:
		_errors.append("Gameplay modules unavailable at observer attachment")
		return
	_attachment = source
	for item in _game.level.items:
		_roster[item.id] = item.product_id
	_listeners["product_destroyed"] = _game.destruction.product_destroyed.connect(_on_product_destroyed) == OK
	_listeners["product_dented"] = _game.destruction.product_dented.connect(_on_product_dented) == OK
	_listeners["item_removed"] = _game.tracker.item_removed.connect(_on_item_removed) == OK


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
		_errors.append("Shot-fired callback had no projectile")
	_body_listeners_at_shot = (_listeners["product_destroyed"] and _listeners["product_dented"]
			and _listeners["item_removed"])
	_emit_event("shot_fired", {"projectile_id": _projectile_id, "variant": _projectile_variant,
			"shots_used": _game.shots_used, "shots_left": shots_left,
			"contact_listener_installed": _listeners["first_contact"], "body_listeners_installed": _body_listeners_at_shot})


func _on_first_contact(ball: Projectile, position: Vector3, collider: Object) -> void:
	if _sealed:
		return
	_contact_events += 1
	var ball_id := str(ball.get_instance_id()) if is_instance_valid(ball) else ""
	var identity := _identity(collider)
	if ball_id.is_empty() or ball_id != _projectile_id:
		_errors.append("First-contact callback belongs to an unresolved projectile")
	elif identity["status"] == "resolved":
		_reported_contacts_resolved += 1
	_emit_event("first_contact", {"projectile_id": ball_id, "collider": identity, "position_m": _xyz(position)})


func _on_product_destroyed(body: ProductBody, position: Vector3) -> void:
	if not _sealed:
		_emit_event("product_destroyed", {"body": _identity(body), "position_m": _xyz(position)})


func _on_product_dented(body: ProductBody, position: Vector3) -> void:
	if not _sealed:
		_emit_event("product_dented", {"body": _identity(body), "position_m": _xyz(position)})


func _on_item_removed(item_id: String, position: Vector3, destroyed: bool) -> void:
	if _sealed:
		return
	if not _roster.has(item_id):
		_errors.append("Tracker removal has no authored item identity")
	_removed_signals.append(item_id)
	_emit_event("item_removed", {"item_id": item_id, "product_id": _roster.get(item_id),
			"position_m": _xyz(position), "destroyed": destroyed})


func _identity(object: Object) -> Dictionary:
	if not is_instance_valid(object):
		return {"status": "unresolved", "reason": "null_or_freed_object"}
	var meta := {"status": "unresolved", "engine_class": object.get_class(),
			"instance_id": str(object.get_instance_id())}
	var node := object as Node
	if node != null and node.is_inside_tree():
		meta["node_name"] = str(node.name)
		meta["node_path"] = str(node.get_path())
	var body := object as ProductBody
	if body != null:
		meta["kind"] = "product"
		meta["item_id"] = body.item_id
		meta["product_id"] = str(body.profile.get("id", ""))
		if _roster.has(body.item_id) and _roster[body.item_id] == meta["product_id"]:
			meta["status"] = "resolved"
		else:
			meta["reason"] = "product_not_in_authored_roster"
	elif meta.has("node_path"):
		meta["kind"] = "node"
		meta["status"] = "resolved"
	else:
		meta["reason"] = "nonproduct_without_in_tree_node_path"
	return meta


func _xyz(point: Vector3) -> Variant:
	if not point.is_finite():
		_errors.append("Nonfinite world-space point")
		return null
	return [point.x, point.y, point.z]


func _emit_event(kind: String, values: Dictionary) -> void:
	values["seq"] = _events.size() + 1
	values["kind"] = kind
	values["physics_frame"] = Engine.get_physics_frames()
	values["process_frame"] = Engine.get_process_frames()
	_events.append(values)


func _terminal(fired: int, ticks: int) -> Dictionary:
	var summary := {"queued_aims_fired": fired, "physics_waits": ticks, "load_ok": false}
	if _game.load_failed or _game.level == null or _game.flow == null or _game.tracker == null:
		_errors.append("Full-scene fixture never reached a valid terminal readout")
		return summary
	var removed_ids: Array[String] = []
	var gone_ids: Array[String] = []
	for item in _game.level.items:
		if _game.tracker.is_removed(item.id):
			removed_ids.append(item.id)
		if _game.tracker.is_gone(item.id):
			gone_ids.append(item.id)
	var signalled := _removed_signals.duplicate()
	signalled.sort()
	var counted := removed_ids.duplicate()
	counted.sort()
	summary.merge({"load_ok": true, "lite": _game.lite, "hud_enabled": is_instance_valid(_game.hud),
			"world": _game.level.world, "required": _game.level.goal_required, "base_shots": _game.level.base_shots,
			"three_star_cap": _game.level.three_star_max_shots, "total_shots": _game.total_shots,
			"shots_used": _game.shots_used, "shots_left": _game.shots_left, "energy_multiplier": _game.energy_multiplier,
			"ball_grants": not _game.level.ball_sequence.is_empty(), "projectile_variant": _projectile_variant,
			"flow_state": GameFlow.state_name(_game.flow.state), "stars": _game.stars,
			"removed": _game.tracker.removed_count(), "removed_ids": removed_ids, "gone_ids": gone_ids,
			"item_removed_signal_ids": _removed_signals, "signal_mask_matches": signalled == counted}, true)
	return summary


func _check_parity(terminal: Dictionary) -> void:
	if not terminal["load_ok"]:
		return
	if (_listeners.values().has(false) or _attachment == "unavailable" or _shot_events != 1
			or not _body_listeners_at_shot):
		_errors.append("Expected all observers attached before the one actual shot")
	if _contact_events != 1 or _reported_contacts_resolved != 1:
		_errors.append("Expected one first-contact callback with resolved identity")
	if terminal["lite"] or terminal["hud_enabled"] or terminal["world"] != "alpine" or terminal["required"] != 3 \
			or terminal["base_shots"] != 11 or terminal["total_shots"] != 11 or terminal["three_star_cap"] != 5 \
			or terminal["energy_multiplier"] != 1.0 or terminal["ball_grants"] or terminal["projectile_variant"] != "normal":
		_errors.append("Full-scene ordinary shot controls differ")
	if terminal["queued_aims_fired"] != 1 or terminal["shots_used"] != 1 or terminal["shots_left"] != 10 \
			or terminal["flow_state"] != "READY" or terminal["stars"] != 0 or terminal["removed"] != 0:
		_errors.append("Ordinary one-shot zero-count READY outcome differs")
	if not terminal["signal_mask_matches"] or terminal["removed_ids"].size() != terminal["removed"]:
		_errors.append("Counted removal callbacks do not match the terminal tracker")
	for item_id: String in terminal["removed_ids"]:
		if item_id not in terminal["gone_ids"]:
			_errors.append("Counted item absent from the terminal gone mask")


func _write(path: String, report: Dictionary) -> bool:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify(report, " ", true, true) + "\n")
	var written := file.get_error() == OK
	file.close()
	return written
