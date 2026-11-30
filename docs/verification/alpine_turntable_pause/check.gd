extends SceneTree
## Full-HUD pause during the first turn of the archived 24-survivor route.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const ID := 9100
const STEP := PI / 4.0
const FIXTURE_SHA := "0fe53e62bd2d85627ea68ec8f6b3da968cccdd0084408cd58c85349fb56fdc1f"
const AIMS_SHA := "07e9ba5f4af335932883a29ebe3153cb4e1db759d3771abe0f5035cee8d34e8e"
const GONE := ["p02", "p06", "p15", "p19"]
const TOLERANCE := 0.003

var failures: Array[String] = []


func check(ok: bool, label: String) -> bool:
	if not ok:
		failures.append(label)
	print(("PASS " if ok else "FAIL ") + label)
	return ok


func components(pose: Transform3D) -> Array:
	var result := []
	for v: Vector3 in [pose.origin, pose.basis.x, pose.basis.y, pose.basis.z]:
		result.append_array([v.x, v.y, v.z])
	return result


func capture(game: Gameplay, ring: Node3D) -> Dictionary:
	var poses := {}
	for item in game.level.items:
		var body: ProductBody = game.bodies_by_id.get(item.id)
		if is_instance_valid(body) and not game.tracker.is_gone(item.id) and not body.is_destroyed \
				and not body.is_queued_for_deletion():
			poses[item.id] = components(body.global_transform)
	return {"bodies": poses, "ring": components(ring.global_transform)}


func archived_roster(game: Gameplay, poses: Dictionary) -> bool:
	if poses.size() != 24:
		return false
	for item in game.level.items:
		if poses.has(item.id) == (item.id in GONE):
			return false
	return true


func hold(game: Gameplay, ring: Node3D, frozen: Dictionary, ticks: int) -> bool:
	var exact := true
	for tick in ticks:
		await physics_frame
		exact = exact and game.is_paused() and game.flow.state == GameFlow.State.TURNING \
				and game.turntable_steps == 0 and capture(game, ring) == frozen
	return exact


func geometry_error(left: Dictionary, right: Dictionary) -> float:
	var bodies: Dictionary = left["bodies"].duplicate()
	var expected: Dictionary = right["bodies"].duplicate()
	bodies["ring"] = left["ring"]
	expected["ring"] = right["ring"]
	if bodies.size() != expected.size():
		return INF
	var error := 0.0
	for key: String in bodies:
		if not expected.has(key):
			return INF
		var p: Array = bodies[key]
		var q: Array = expected[key]
		for i in [0, 3, 6, 9]:
			var a := Vector3(p[i], p[i + 1], p[i + 2])
			var b := Vector3(q[i], q[i + 1], q[i + 2])
			error = maxf(error, a.distance_to(b))
	return error


func input_locked(game: Gameplay, next_aim: Vector3) -> bool:
	var touch := InputEventScreenTouch.new()
	touch.position = Vector2(270, 400)
	touch.pressed = true
	game.aim._unhandled_input(touch)
	touch.pressed = false
	game.aim._unhandled_input(touch)
	return not game.aim.aiming and not game.flow.can_aim() and not game.fire_at(next_aim) \
			and game.shots_used == 1 and game.shots_left == 8


func measure(sim: LevelSim, s: LevelSim.Sim, shots: Array[Vector3], mode: String,
		control: Dictionary, result: Dictionary) -> void:
	var game: Gameplay = s.game
	if not check(not game.load_failed and not game.lite and game.hud != null
			and game.environment.scene_file_path == "res://scenes/world/alpine/Alpine.tscn"
			and game.level.turn_step_degrees == 45 and game.level.items.size() == 28, "calibrated full Alpine scene and HUD"):
		return
	var ring := game.platform.get_node_or_null("TurntableRing") as Node3D
	if not check(ring != null, "visible turntable ring exists"):
		return
	game.flow.state_changed.connect(func(previous: int, state: int) -> void:
		if game.shots_used != 1:
			return
		if state == GameFlow.State.TURNING:
			result["turn_entry"] = capture(game, ring)
		if previous == GameFlow.State.TURNING and state == GameFlow.State.READY:
			result["first_ready"] = capture(game, ring))
	await sim.run_all([s])
	if not check(game.is_ready_to_shoot() and game.shots_left == 9
			and game.tracker.removed_count() == 0 and game.fire_at(shots[0]), "first exact aim fired with base ammunition"):
		return
	for tick in 900:
		if game.is_finished() or (game.flow.state == GameFlow.State.TURNING and ring.rotation.y >= STEP / 2.0):
			break
		await physics_frame
	result["midturn_degrees"] = rad_to_deg(ring.rotation.y)
	if not check(game.flow.state == GameFlow.State.TURNING and ring.rotation.y >= STEP / 2.0
			and ring.rotation.y < STEP / 2.0 + deg_to_rad(3.0) and game.tracker.removed_count() == 2,
			"first turn is near 22.5 degrees after two counted removals"):
		return
	result["midturn"] = capture(game, ring)
	if not check(result.has("turn_entry") and archived_roster(game, result["turn_entry"]["bodies"])
			and archived_roster(game, result["midturn"]["bodies"]), "matches all 24 archived survivor IDs"):
		return
	check(input_locked(game, shots[1]), "touch and scripted input locked during the turn")
	if mode == "paused":
		game.notification(Node.NOTIFICATION_APPLICATION_PAUSED)
		var background := await hold(game, ring, result["midturn"], 60)
		game.notification(Node.NOTIFICATION_APPLICATION_RESUMED)
		var foreground := await hold(game, ring, result["midturn"], 5)
		result["held_exactly"] = {"background_60": background, "foreground_5": foreground}
		check(background and foreground, "all 24 global body transforms and ring held at all 65 paused samples")
		check(input_locked(game, shots[1]), "touch and scripted input locked while pause panel is open")
		var resume: Button
		for button: Button in game.hud.find_children("*", "Button", true, false):
			if button.text == "BTN_RESUME" and button.is_visible_in_tree():
				resume = button
				break
		if not check(resume != null, "visible HUD Resume button"):
			return
		resume.pressed.emit()
		check(not game.is_paused() and not resume.is_visible_in_tree(), "HUD resumes game and closes pause panel")
	await sim.run_all([s])
	if not check(result.has("first_ready") and game.is_ready_to_shoot() and game.turntable_steps == 1
			and archived_roster(game, result["first_ready"]["bodies"])
			and ring.basis.is_equal_approx(Basis(Vector3.UP, STEP)), "READY after one 45-degree turn with all 24 survivors"):
		return
	if mode == "paused":
		for phase: String in ["turn_entry", "midturn", "first_ready"]:
			var error := geometry_error(result[phase], control[phase])
			result[phase + "_geometry_error"] = error if is_finite(error) else null
			check(error < TOLERANCE, phase + " ring/body geometry agrees with independent control")
	var removals := [game.tracker.removed_count()]
	for i in range(1, shots.size()):
		if not check(game.is_ready_to_shoot() and game.fire_at(shots[i]), "exact archived aim %d fired" % (i + 1)):
			return
		await sim.run_all([s])
		removals.append(game.tracker.removed_count())
	result["outcome"] = {"removals": removals, "won": game.flow.state == GameFlow.State.VICTORY,
			"stars": game.stars, "fired": game.shots_used, "turns": game.turntable_steps}
	check(result["outcome"] == {"removals": [2, 3, 7], "won": true, "stars": 3, "fired": 3, "turns": 2},
			"archived route reaches 2, 3, 7 removals and wins three stars on shot three")


func _initialize() -> void:
	await process_frame
	var args := OS.get_cmdline_user_args()
	if args.size() != 4 or args[0] not in ["control", "paused"]:
		printerr("Usage: -- control|paused AIMS_JSON CONTROL_JSON OUTPUT_JSON")
		quit(2)
		return
	var mode: String = args[0]
	if FileAccess.get_sha256(args[1]) != AIMS_SHA or FileAccess.get_sha256(LevelLoader.level_path(ID)) != FIXTURE_SHA:
		printerr("Calibrated fixture or archived aims SHA-256 differs")
		quit(2)
		return
	var aims: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	var shots: Array[Vector3] = []
	for aim: Array in aims["shots"]:
		shots.append(Vector3(aim[0], aim[1], aim[2]))
	var control: Dictionary = {}
	if mode == "paused":
		var previous: Variant = JSON.parse_string(FileAccess.get_file_as_string(args[2]))
		if not (previous is Dictionary and previous.get("mode") == "control"
				and previous.get("fixture_sha256") == FIXTURE_SHA and previous.get("aims_sha256") == AIMS_SHA
				and previous.get("failures") == [] and previous.has("first_ready")):
			printerr("Passing control receipt required")
			quit(2)
			return
		control = previous
	var sim := LevelSim.new(self)
	var s := sim.create(ID, {}, {"lite": false, "hud": true})
	var result := {"mode": mode, "level": ID, "step_degrees": 45, "fixture_sha256": FIXTURE_SHA, "aims_sha256": AIMS_SHA}
	await measure(sim, s, shots, mode, control, result)
	s.free_sim()
	await process_frame
	await process_frame
	result["failures"] = failures
	var file := FileAccess.open(args[3], FileAccess.WRITE)
	if file == null:
		printerr("Could not write result")
		quit(2)
		return
	file.store_line(JSON.stringify(result, "", true, true))
	file.close()
	print("RESULT " + JSON.stringify({"mode": mode, "failures": failures, "outcome": result.get("outcome")}))
	quit(0 if failures.is_empty() else 1)
