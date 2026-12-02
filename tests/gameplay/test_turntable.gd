extends SceneTree
## Replay two fixed base-cannon shots through the real flow in both scene modes.
const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const FlowTests := preload("res://tests/gameplay/test_flow.gd")
const LAB := 9200
const FIRST := Vector3(-0.66, 1.11, 0.18)
const SECOND := Vector3(-0.22, 1.11, -0.61)
const FIRST_45 := Vector3(0.61, 1.11, -0.22)
const SECOND_45 := Vector3(-0.339416, 1.11, 0.593970)
const MISS := Vector3(1.9, 4.4, 0.0)
const THIRD_45_AFTER_MISS := Vector3(0.18, 1.11, 0.66)
var failures := 0
var sim: LevelSim


func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
	print(("PASS " if ok else "FAIL ") + label)


func close_pose(a: Transform3D, b: Transform3D) -> bool:
	return (a.origin.distance_to(b.origin) < 0.003
			and a.basis.x.distance_to(b.basis.x) < 0.003
			and a.basis.y.distance_to(b.basis.y) < 0.003
			and a.basis.z.distance_to(b.basis.z) < 0.003)


func _initialize() -> void:
	await process_frame
	sim = LevelSim.new(self)
	var catalog := ProductCatalog.load_default()
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LevelLoader.level_path(LAB)))
	check(not LevelLoader.level_ids().has(LAB), "turntable lab stays outside campaign")
	for degrees: Variant in [45, 90, -45, 0, 45.5, "90"]:
		data.platform.turn_step_degrees = degrees
		var result := LevelLoader.from_dict(data, catalog)
		check(result.ok == (degrees in [45, 90]), "loader handles turn step %s (%s)" % [degrees, type_string(typeof(degrees))])
	data.platform.erase("turn_step_degrees")
	var legacy := LevelLoader.from_dict(data, catalog)
	check(legacy.ok and legacy.level.turn_step_degrees == 0, "legacy table stays static")
	for lite in [true, false]:
		await exercise(lite)
		await check_45_degree_turn(lite)
		await check_grant_after_turn(lite)
	await check_second_turn_after_restore()
	for protected in [false, true]:
		await check_falling_product(protected)
	await check_second_45_degree_turn_after_restore()
	await check_hud_second_touch()
	print("turntable: %d failure(s)" % failures)
	quit(1 if failures else 0)


func exercise(lite: bool) -> void:
	var s := sim.create(LAB, {}, {"lite": lite, "hud": false})
	var g: Gameplay = s.game
	var states: Array[int] = []
	var angles: Array[float] = []
	var mode := "lite" if lite else "full"
	if not lite:
		check(g.environment.scene_file_path == "res://scenes/world/alpine/Alpine.tscn"
				and g.platform is ToyPlatform, "full scene uses Alpine and the toy platform")
	g.flow.state_changed.connect(func(_from: int, to: int): states.append(to))
	g.turntable_angle_changed.connect(func(radians: float): angles.append(radians))
	await sim.run_all([s])
	check(g.is_ready_to_shoot() and g.turntable_steps == 0 and angles.is_empty(), mode + " starts stationary")
	if not g.is_ready_to_shoot():
		s.free_sim()
		return
	var survivor: ProductBody = g.bodies_by_id["right"]
	var initial := survivor.global_transform
	check(g.fire_at(FIRST), mode + " fires first normal shot")
	for tick in 900:
		if g.flow.state == GameFlow.State.TURNING or g.is_finished():
			break
		await physics_frame
	check(g.flow.state == GameFlow.State.TURNING and states == [GameFlow.State.READY,
			GameFlow.State.AIMING, GameFlow.State.SHOT_IN_FLIGHT, GameFlow.State.RESOLVING,
			GameFlow.State.TURNING], mode + " starts turn only after resolution")
	if g.flow.state != GameFlow.State.TURNING:
		s.free_sim()
		return
	check(angles.is_empty() and close_pose(initial, survivor.global_transform), mode + " survivor stays still before turn")
	var anchor := g.platform.global_transform
	var start := survivor.global_transform
	push_test_touch(s.viewport, true)
	push_test_touch(s.viewport, false, false)
	check(not g.aim.aiming and not g.flow.can_aim() and not g.fire_at(SECOND)
			and g.shots_left == 1, mode + " rejects touch and scripted fire during turn")
	await sim.run_all([s])
	var rot := Basis(Vector3.UP, PI / 2)
	var expected := Transform3D(rot * start.basis, Arena.PLATFORM_CENTER + rot * (start.origin - Arena.PLATFORM_CENTER))
	check(g.turntable_steps == 1 and close_pose(expected, survivor.global_transform), mode + " rotates pose around platform center")
	check(angles.size() > 2 and angles[angles.size() / 2] > 0.0
			and angles[angles.size() / 2] < PI / 2 and is_equal_approx(angles.back(), PI / 2),
			mode + " animates to a quarter turn")
	check(close_pose(anchor, g.platform.global_transform), mode + " keeps the platform anchor fixed")
	var control_pose := survivor.global_transform
	var snapshot := g.get_snapshot()
	var branch := sim.create(LAB, snapshot, {"lite": lite, "hud": false})
	await sim.run_all([branch])
	var win_branch := sim.create(LAB, snapshot, {"lite": lite, "hud": false})
	var restored: Gameplay = branch.game
	check(restored.turntable_steps == 1 and restored.shots_left == 1 and restored.tracker.removed_count() == 1
			and close_pose(expected, restored.bodies_by_id["right"].global_transform), mode + " restores rotated survivor, goal and ammo")
	var count := angles.size()
	var branch_angles: Array[float] = []
	restored.turntable_angle_changed.connect(func(radians: float): branch_angles.append(radians))
	s.shots = [SECOND]
	branch.shots = [MISS]
	win_branch.shots = [SECOND]
	await sim.run_all([s, branch, win_branch])
	check(win_branch.game.flow.state == GameFlow.State.VICTORY and win_branch.game.stars == 3
			and win_branch.game.turntable_steps == 1, mode + " restored solver branch replays winning second shot")
	check(g.flow.state == GameFlow.State.VICTORY and g.stars == 3 and g.shots_used == 2
			and g.turntable_steps == 1 and angles.size() == count, mode + " two fixed shots win three stars without a final rotation")
	check(restored.flow.state == GameFlow.State.DEFEAT and restored.turntable_steps == 1
			and branch_angles.is_empty(), mode + " final miss loses without rotating")
	s.free_sim()
	branch.free_sim()
	win_branch.free_sim()
	await process_frame

	if not lite:
		await check_midturn_pause(90, "right", FIRST, SECOND, control_pose)


## The grant follows the absolute shot number across a completed turn and a READY restore.
func check_grant_after_turn(lite: bool) -> void:
	var mode := "lite" if lite else "full"
	var profile := FlowTests.FakeProfile.new()
	profile.boosters = {"heavy": 2, "bounce": 1}
	var options := {"lite": lite, "hud": not lite, "profile": profile}
	var live := sim.create(LAB, {}, options)
	var game: Gameplay = live.game
	game.level.ball_sequence = {2: "heavy"}
	live.shots = [FIRST]
	await sim.run_all([live])
	check(game.is_ready_to_shoot() and game.turntable_steps == 1 and game.shots_used == 1
			and game.granted_ball_for_next_shot() == "heavy", mode + " readies the shot-two heavy grant after one turn")
	if not lite:
		check(game.hud.get_next_ball() == "heavy", "full HUD shows the granted heavy ball after the turn")

	var branch := sim.create(LAB, {}, options)
	var restored: Gameplay = branch.game
	restored.level.ball_sequence = game.level.ball_sequence.duplicate()
	restored.apply_snapshot(game.get_snapshot())
	live.free_sim()
	check(restored.is_ready_to_shoot() and restored.shots_left == 1 and restored.turntable_steps == 1
			and restored.granted_ball_for_next_shot() == "heavy", mode + " restores the turn with the same shot due")
	if not lite:
		check(restored.hud.get_next_ball() == "heavy", "restored full HUD shows the shot-two grant")
		check(restored.hud._ammo_label.text == "1", "restored full HUD shows one remaining shot")
		check(restored.hud._goal_label.text == "1/2", "restored full HUD shows the first bottle removed")
	restored._on_booster_selected("bounce")
	var fired := restored.fire_at(SECOND)
	check(fired and is_instance_valid(restored.projectile) and restored.projectile.variant == "heavy"
			and restored.selected_booster == "bounce" and profile.consumed.is_empty()
			and profile.boosters == {"heavy": 2, "bounce": 1},
			mode + " restored shot spawns the heavy ball and preserves the owned boosters")
	await sim.run_all([branch])
	check(restored.flow.state == GameFlow.State.VICTORY and restored.stars == 3
			and restored.shots_used == 2 and restored.tracker.removed_count() == 2 and restored.turntable_steps == 1,
			mode + " restored granted shot wins the rotated lane on shot two")
	branch.free_sim()
	await process_frame
	profile.free()


func push_test_touch(viewport: Viewport, pressed: bool, cancel_release: bool = true,
		position: Vector2 = Vector2(270, 400), index: int = 0) -> void:
	var touch := InputEventScreenTouch.new()
	touch.index = index
	touch.position = position
	touch.pressed = pressed
	touch.canceled = not pressed and cancel_release
	viewport.push_input(touch, true)


## Real GUI dispatch used by Android: a secondary touch on Pause still cancels aim.
func check_hud_second_touch() -> void:
	var run := sim.create(LAB, {}, {"lite": false, "hud": true})
	var game: Gameplay = run.game
	var viewport := run.viewport
	await sim.run_all([run])
	var pause_button := game.hud.find_child("PauseButton", true, false) as Button
	check(game.is_ready_to_shoot() and is_instance_valid(pause_button) and pause_button.is_visible_in_tree()
			and pause_button.mouse_filter == Control.MOUSE_FILTER_STOP, "multitouch starts on the stock full HUD")
	if not game.is_ready_to_shoot() or not is_instance_valid(pause_button):
		run.free_sim()
		await process_frame
		return

	var aim_point := game.aim.camera.unproject_position(FIRST)
	var pause_point := pause_button.get_global_rect().get_center()
	var starting_rounds := game.shots_left
	var events: Array[String] = []
	var hud_presses: Array[int] = []
	game.aim.aim_cancelled.connect(func() -> void: events.append("cancel"))
	game.aim.fire_requested.connect(func(_solution: Dictionary) -> void: events.append("request"))
	game.shot_fired.connect(func(_rounds: int) -> void: events.append("shot"))
	pause_button.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventScreenTouch and event.pressed:
			hud_presses.append(event.index)
	)

	for first: int in [0, 1]:
		var positions := [aim_point, pause_point]
		events.clear()
		hud_presses.clear()
		push_test_touch(viewport, true, false, aim_point)
		check(game.aim.aiming and game.aim._touch_index == 0 and bool(game.aim.last_solution.get("valid", false)),
				"multitouch lift order %d acquires an aim from the playfield" % first)
		push_test_touch(viewport, true, false, pause_point, 1)
		check(hud_presses == [1] and game.is_ready_to_shoot() and not game.is_paused()
				and game.aim._blocked_until_release and game.aim._touches_down == 2 and events == ["cancel"],
				"multitouch lift order %d delivers the second touch to HUD and cancels aim" % first)
		push_test_touch(viewport, false, false, positions[first], first)
		check(game.aim._blocked_until_release and game.aim._touches_down == 1 and not game.aim.aiming,
				"multitouch lift order %d stays blocked until both fingers lift" % first)
		var last := 1 - first
		push_test_touch(viewport, false, false, positions[last], last)
		check(game.is_ready_to_shoot() and game.aim._touch_index == -1 and game.aim._touches_down == 0
				and not game.aim._blocked_until_release and events == ["cancel"]
				and game.shots_left == starting_rounds and game.shots_used == 0,
				"multitouch lift order %d clears ownership without requesting a shot" % first)
		if not game.is_ready_to_shoot():
			run.free_sim()
			await process_frame
			return

	events.clear()
	hud_presses.clear()
	push_test_touch(viewport, true, false, pause_point)
	push_test_touch(viewport, true, false, aim_point, 1)
	check(hud_presses == [0] and game.is_ready_to_shoot() and game.aim._touches_down == 2 and events.is_empty(),
			"a HUD-owned first touch prevents a second finger starting an aim")
	push_test_touch(viewport, false, false, pause_point)
	push_test_touch(viewport, false, false, aim_point, 1)
	check(game.is_ready_to_shoot() and game.aim._touches_down == 0 and game.shots_left == starting_rounds
			and events.is_empty(), "releasing HUD and playfield fingers leaves a clean aim state")

	for pressed: bool in [true, false]:
		var mouse := InputEventMouseButton.new()
		mouse.device = InputEvent.DEVICE_ID_EMULATION
		mouse.button_index = MOUSE_BUTTON_LEFT
		mouse.position = pause_point
		mouse.pressed = pressed
		viewport.push_input(mouse, true)
	check(game.is_paused() and game.shots_left == starting_rounds, "the emulated primary mouse still operates Pause")
	game.handle_back()
	await process_frame
	check(not game.is_paused() and events.is_empty(), "Back resumes without affecting touch ownership")

	push_test_touch(viewport, true, false, aim_point)
	push_test_touch(viewport, false, false, aim_point)
	check(events == ["shot", "request"] and game.shots_used == 1 and game.shots_left == starting_rounds - 1
			and is_instance_valid(game.projectile) and game.projectile.variant == "normal",
			"the next one-finger aim fires one Normal shot")
	run.free_sim()
	await process_frame


func check_midturn_pause(degrees: int, survivor_id: String, first_aim: Vector3, second_aim: Vector3,
		control_pose: Transform3D) -> void:
	var paused_run := sim.create(LAB, {}, {"lite": false, "hud": true})
	var game: Gameplay = paused_run.game
	game.level.turn_step_degrees = degrees
	var survivor: ProductBody = game.bodies_by_id[survivor_id]
	var ring := game.platform.get_node("TurntableRing") as Node3D
	var radians := deg_to_rad(degrees)
	var label := "full scene %d-degree turn" % degrees
	await sim.run_all([paused_run])
	var fired := game.fire_at(first_aim)
	check(fired, label + " fires first shot before pause")
	if not fired:
		paused_run.free_sim()
		await process_frame
		return
	for tick in 900:
		if game.is_finished() or (game.flow.state == GameFlow.State.TURNING and ring.rotation.y >= radians / 2.0):
			break
		await physics_frame
	var halfway := game.flow.state == GameFlow.State.TURNING and ring.rotation.y >= radians / 2.0 \
			and ring.rotation.y < radians and is_instance_valid(survivor)
	check(halfway, label + " reaches the middle before pausing")
	if not halfway:
		paused_run.free_sim()
		await process_frame
		return
	var held_pose := survivor.global_transform
	var held_ring := ring.basis
	for background: bool in [true, false]:
		var notification := (Node.NOTIFICATION_APPLICATION_PAUSED if background
				else Node.NOTIFICATION_APPLICATION_RESUMED)
		game.notification(notification)
		var held := true
		var ticks := 60 if background else 5
		for tick in ticks:
			await physics_frame
			held = held and game.is_paused() and game.flow.state == GameFlow.State.TURNING \
					and game.turntable_steps == 0 and is_instance_valid(survivor) \
					and held_pose.is_equal_approx(survivor.global_transform) \
					and held_ring.is_equal_approx(ring.basis)
		check(held, label + (" holds the ring and bottle in background" if background
				else " holds the ring and bottle after returning to foreground"))
	var aim_locked := not game.flow.can_aim()
	var shot_blocked := not game.fire_at(second_aim)
	check(aim_locked and shot_blocked and game.shots_left == 1,
			label + " rejects the second shot while the pause panel is open")
	var resume_button: Button
	for button: Button in game.hud.find_children("*", "Button", true, false):
		if button.text == "BTN_RESUME" and button.is_visible_in_tree():
			resume_button = button
			break
	check(resume_button != null, label + " offers Resume after returning to the app")
	if resume_button == null:
		paused_run.free_sim()
		await process_frame
		return
	resume_button.pressed.emit()
	check(not game.is_paused() and (not is_instance_valid(resume_button) or not resume_button.is_visible_in_tree()),
			label + " closes the pause panel on Resume")
	push_test_touch(paused_run.viewport, true)
	var turn_rejected_touch := game.flow.state == GameFlow.State.TURNING and not game.aim.aiming
	push_test_touch(paused_run.viewport, false)
	check(turn_rejected_touch and game.shots_used == 1 and game.shots_left == 1,
			label + " keeps touch aiming locked until the turn finishes")
	var held_touch_from_turn := false
	var held_touch_requests: Array[Dictionary] = []
	if degrees == 45:
		game.aim.fire_requested.connect(
				func(solution: Dictionary): held_touch_requests.append(solution), CONNECT_ONE_SHOT)
		push_test_touch(paused_run.viewport, true)
		held_touch_from_turn = (game.flow.state == GameFlow.State.TURNING and not game.aim.aiming
				and game.aim._touches_down == 1 and game.aim._touch_index == -1)
	await sim.run_all([paused_run])
	check(game.is_ready_to_shoot() and game.turntable_steps == 1 and game.shots_left == 1
			and is_instance_valid(survivor) and close_pose(control_pose, survivor.global_transform)
			and ring.basis.is_equal_approx(Basis(Vector3.UP, radians)),
			label + " finishes in the uninterrupted pose after Resume")
	if degrees == 45:
		var ready_before_release := game.is_ready_to_shoot()
		push_test_touch(paused_run.viewport, false, false)
		check(held_touch_from_turn and ready_before_release and game.is_ready_to_shoot()
				and not game.aim.aiming and game.shots_used == 1 and game.shots_left == 1
				and game.aim._touches_down == 0 and held_touch_requests.is_empty()
				and not is_instance_valid(game.projectile),
				label + " ignores a normal release for a touch begun during the turn")
	push_test_touch(paused_run.viewport, true)
	check(game.aim.aiming and game.flow.state == GameFlow.State.AIMING,
			label + " accepts touch aiming when the resumed turn reaches READY")
	push_test_touch(paused_run.viewport, false)
	var cancelled := game.is_ready_to_shoot() and not game.aim.aiming and game.shots_used == 1 \
			and game.shots_left == 1 and not is_instance_valid(game.projectile)
	check(cancelled, label + " cancels the restored touch aim without spending the second shot")
	if not cancelled:
		paused_run.free_sim()
		await process_frame
		return
	var postturn_angles: Array[float] = []
	if degrees == 45:
		var camera := game.aim.camera
		var can_target := is_instance_valid(survivor) and is_instance_valid(camera)
		check(can_target, label + " has a surviving bottle and camera for touch targeting")
		if not can_target:
			paused_run.free_sim()
			await process_frame
			return
		var touch_position := camera.unproject_position(survivor.global_position)
		game.turntable_angle_changed.connect(func(angle: float) -> void: postturn_angles.append(angle))
		var interrupted := await check_postturn_aim_pause(paused_run.viewport, game, survivor, ring, touch_position, label)
		if not interrupted:
			paused_run.free_sim()
			await process_frame
			return
		var fired_shots_left: Array[int] = []
		game.shot_fired.connect(func(shots_left: int): fired_shots_left.append(shots_left))
		push_test_touch(paused_run.viewport, true, false, touch_position)
		check(paused_run.viewport.get_visible_rect().has_point(touch_position)
				and game.flow.state == GameFlow.State.AIMING and game.aim.aiming
				and game.aim._touch_index == 0 and not game.aim.cancel_armed
				and bool(game.aim.last_solution.get("valid", false)),
				label + " starts a fresh touch aim at the rotated bottle")
		push_test_touch(paused_run.viewport, false, false, touch_position)
		check(fired_shots_left == [0] and game.shots_used == 2 and game.shots_left == 0
				and game.flow.state == GameFlow.State.SHOT_IN_FLIGHT and is_instance_valid(game.projectile),
				label + " fires exactly one shot on the fresh touch release")
	else:
		paused_run.shots = [second_aim]
	await sim.run_all([paused_run])
	check(game.flow.state == GameFlow.State.VICTORY and game.shots_used == 2 and game.stars == 3
			and game.tracker.removed_count() == 2 and game.turntable_steps == 1,
			label + (" wins on the second touch-aimed shot after Resume" if degrees == 45
			else " wins on the same second shot after Resume"))
	if degrees == 45:
		check(postturn_angles.is_empty(), label + " never rotates again after the interrupted aim")
	paused_run.free_sim()
	await process_frame


## A touch acquired after the completed turn must be canceled by application pause.
func check_postturn_aim_pause(viewport: Viewport, game: Gameplay, survivor: ProductBody, ring: Node3D,
		touch_position: Vector2, label: String) -> bool:
	var events: Array[String] = []
	game.aim.aim_cancelled.connect(func() -> void: events.append("cancel"))
	game.aim.fire_requested.connect(func(_solution: Dictionary) -> void: events.append("request"))
	game.shot_fired.connect(func(_shots_left: int) -> void: events.append("shot"))
	var saved_bottle := survivor.global_transform
	var saved_ring := ring.basis
	push_test_touch(viewport, true, false, touch_position)
	var aiming := (viewport.get_visible_rect().has_point(touch_position)
			and game.flow.state == GameFlow.State.AIMING and game.aim.aiming
			and game.aim._touch_index == 0 and game.aim._touches_down == 1
			and not game.aim.cancel_armed and bool(game.aim.last_solution.get("valid", false)))
	check(aiming, label + " acquires a valid held aim before application pause")
	if not aiming:
		return false

	for background: bool in [true, false]:
		var notification := (Node.NOTIFICATION_APPLICATION_PAUSED if background
				else Node.NOTIFICATION_APPLICATION_RESUMED)
		game.propagate_notification(notification)
		var held := true
		for tick in 5:
			await physics_frame
			held = held and game.is_paused() and game.flow.state == GameFlow.State.READY \
					and not game.aim.input_enabled and not game.aim.aiming \
					and game.aim._touch_index == -1 and game.aim._touches_down == 0 \
					and events == ["cancel"] and game.shots_used == 1 and game.shots_left == 1 \
					and game.tracker.removed_count() == 1 and game.turntable_steps == 1 \
					and not is_instance_valid(game.projectile) and is_instance_valid(survivor) \
					and saved_bottle.is_equal_approx(survivor.global_transform) and saved_ring.is_equal_approx(ring.basis)
		check(held, label + (" cancels the held aim on application pause" if background
				else " keeps the canceled aim and completed pose on foreground return"))
		if not held:
			return false

	var resume_button: Button
	for button: Button in game.hud.find_children("*", "Button", true, false):
		if button.text == "BTN_RESUME" and button.is_visible_in_tree():
			resume_button = button
			break
	check(resume_button != null, label + " offers Resume after canceling the held aim")
	if resume_button == null:
		return false
	resume_button.pressed.emit()
	var panel_closed := not is_instance_valid(resume_button) or not resume_button.is_visible_in_tree()
	push_test_touch(viewport, false, false, touch_position)
	var clean := (panel_closed and not game.is_paused() and game.is_ready_to_shoot()
			and game.aim.input_enabled and not game.aim.aiming
			and game.aim._touch_index == -1 and game.aim._touches_down == 0 and events == ["cancel"]
			and game.shots_used == 1 and game.shots_left == 1 and game.tracker.removed_count() == 1
			and game.turntable_steps == 1 and not is_instance_valid(game.projectile)
			and is_instance_valid(survivor) and close_pose(saved_bottle, survivor.global_transform)
			and saved_ring.is_equal_approx(ring.basis))
	check(clean, label + " ignores the held aim's normal release after Resume")
	return clean


func check_45_degree_turn(lite: bool) -> void:
	var s := sim.create(LAB, {}, {"lite": lite, "hud": not lite})
	var g: Gameplay = s.game
	g.level.turn_step_degrees = 45
	await sim.run_all([s])
	var mode := "lite" if lite else "full"
	var survivor: ProductBody = g.bodies_by_id["left"]
	var initial := survivor.global_transform
	var turn := Basis(Vector3.UP, deg_to_rad(45.0))
	var expected := Transform3D(turn * initial.basis,
			Arena.PLATFORM_CENTER + turn * (initial.origin - Arena.PLATFORM_CENTER))
	s.shots = [FIRST_45]
	await sim.run_all([s])
	var ready := g.is_ready_to_shoot() and g.turntable_steps == 1 and is_instance_valid(survivor)
	check(ready and close_pose(expected, survivor.global_transform),
			mode + " 45-degree step carries the surviving bottle to the new lane")
	if not ready:
		s.free_sim()
		await process_frame
		return
	var control_pose := survivor.global_transform
	var snapshot: Dictionary = {}
	if not lite:
		var ring := g.platform.get_node_or_null("TurntableRing") as Node3D
		check(ring != null and ring.basis.is_equal_approx(turn), "full scene shows the ring at 45 degrees")
		snapshot = g.get_snapshot()
	s.shots.append(SECOND_45)
	await sim.run_all([s])
	check(g.flow.state == GameFlow.State.VICTORY and g.stars == 3 and g.shots_used == 2
			and g.turntable_steps == 1, mode + " 45-degree route wins on shot two without another turn")
	s.free_sim()
	await process_frame

	if not lite:
		await check_45_degree_restore(snapshot, control_pose, turn)
		await check_midturn_pause(45, "left", FIRST_45, SECOND_45, control_pose)


func check_45_degree_restore(snapshot: Dictionary, control_pose: Transform3D, turn: Basis) -> void:
	var branch := sim.create(LAB, {}, {"lite": false, "hud": true})
	var g: Gameplay = branch.game
	check(not g.load_failed, "fresh full scene loads for the 45-degree restore")
	if not g.load_failed:
		# Apply the 45-degree setting before restoring the saved turn count.
		g.level.turn_step_degrees = 45
		g.apply_snapshot(snapshot)
		var ring := g.platform.get_node_or_null("TurntableRing") as Node3D
		var survivor: ProductBody = g.bodies_by_id.get("left")
		var ready := (g.is_ready_to_shoot() and g.turntable_steps == 1 and g.shots_used == 1
				and g.shots_left == 1 and g.tracker.removed_count() == 1 and g.tracker.is_removed("right"))
		check(ready, "full 45-degree snapshot restores READY, ammo and goal progress")
		check(ring != null and ring.basis.is_equal_approx(turn),
				"full 45-degree snapshot restores the ring")
		check(is_instance_valid(survivor) and not survivor.is_destroyed
				and close_pose(control_pose, survivor.global_transform),
				"full 45-degree snapshot restores the surviving bottle pose")
		if ready:
			var angles: Array[float] = []
			g.turntable_angle_changed.connect(func(angle: float): angles.append(angle))
			branch.shots = [SECOND_45]
			await sim.run_all([branch])
			check(g.flow.state == GameFlow.State.VICTORY and g.stars == 3 and g.shots_used == 2
					and g.tracker.removed_count() == 2 and g.turntable_steps == 1
					and angles.is_empty() and is_instance_valid(ring) and ring.basis.is_equal_approx(turn),
					"restored full 45-degree route wins on the same second shot without another turn")
	branch.free_sim()
	await process_frame


## A bonus shot permits two complete turns on the two-shot lab fixture.
func check_second_turn_after_restore() -> void:
	var opts := {"lite": false, "hud": false, "bonus_shots": 1}
	var first := sim.create(LAB, {}, opts)
	first.shots = [FIRST]
	await sim.run_all([first])
	var snapshot: Dictionary = first.game.get_snapshot()
	first.free_sim()
	var branch := sim.create(LAB, snapshot, opts)
	var g: Gameplay = branch.game
	var survivor: ProductBody = g.bodies_by_id["right"]
	var start := survivor.global_transform
	var ring := g.platform.get_node_or_null("TurntableRing") as Node3D
	var quarter := Basis(Vector3.UP, PI / 2)
	check(ring != null and ring.basis.is_equal_approx(quarter), "full scene restores ring at 90 degrees")
	var angles: Array[float] = []
	g.turntable_angle_changed.connect(func(angle: float): angles.append(angle))
	branch.shots = [MISS]
	await sim.run_all([branch])
	var expected := Transform3D(quarter * start.basis,
			Arena.PLATFORM_CENTER + quarter * (start.origin - Arena.PLATFORM_CENTER))
	check(g.is_ready_to_shoot() and g.shots_left == 1 and g.turntable_steps == 2
			and close_pose(expected, survivor.global_transform), "restored second turn carries survivor another quarter turn")
	var previous := PI / 2
	var cumulative := angles.size() > 2
	for angle: float in angles:
		cumulative = cumulative and angle >= previous - 0.00001
		previous = angle
	check(cumulative and is_equal_approx(previous, PI), "restored angle advances from 90 to 180 degrees")
	check(ring != null and ring.basis.is_equal_approx(Basis(Vector3.UP, PI)), "full scene displays ring at 180 degrees")
	branch.free_sim()
	await process_frame


## Reproduce a timeout verdict while a product is still airborne beyond the rim.
func check_falling_product(protected: bool) -> void:
	var s := sim.create(LAB)
	await sim.run_all([s])
	var g: Gameplay = s.game
	var body: ProductBody = g.bodies_by_id["right"]
	g.fire_at(MISS)
	for tick in 900:
		if g.flow.state == GameFlow.State.RESOLVING:
			break
		await physics_frame
	if g.flow.state != GameFlow.State.RESOLVING:
		check(false, "airborne fixture reaches resolution")
		s.free_sim()
		return
	g.tracker.required = 1
	body.is_protected = protected
	body.global_position = Vector3(g.level.platform_radius + 0.5, g.level.platform_top_y + 0.4, 0.1)
	body.sleeping = false
	body.linear_velocity = Vector3.DOWN
	g._verdict()
	check(g.flow.state == GameFlow.State.TURNING and not body.freeze, "airborne product keeps simulating beyond rim")
	var seen: Array[int] = []
	g.flow.state_changed.connect(func(_from: int, to: int): seen.append(to))
	await sim.run_all([s])
	var terminal := GameFlow.State.DEFEAT if protected else GameFlow.State.VICTORY
	check(seen == [terminal] and g.shots_left == 1 and g.turntable_steps == 1,
			"off-rim fall resolves directly from turn to " + GameFlow.state_name(terminal))
	s.free_sim()
	await process_frame


## A deliberate miss advances the restored layout to a second lane.
func check_second_45_degree_turn_after_restore() -> void:
	var opts := {"lite": false, "hud": true, "bonus_shots": 1}
	var first := sim.create(LAB, {}, opts)
	var g: Gameplay = first.game
	g.level.turn_step_degrees = 45
	first.shots = [FIRST_45]
	await sim.run_all([first])
	var source_body: ProductBody = g.bodies_by_id.get("left")
	var source_ready := (g.is_ready_to_shoot() and g.turntable_steps == 1 and g.shots_used == 1
			and g.shots_left == 2 and g.tracker.removed_count() == 1 and g.tracker.is_removed("right")
			and is_instance_valid(source_body) and not source_body.is_destroyed)
	check(source_ready, "45-degree lane source reaches READY after one shot")
	if not source_ready:
		first.free_sim()
		await process_frame
		return
	var before := source_body.global_transform
	var snapshot := g.get_snapshot()
	first.free_sim()
	await process_frame

	var branch := sim.create(LAB, {}, opts)
	g = branch.game
	g.level.turn_step_degrees = 45
	g.apply_snapshot(snapshot)
	var survivor: ProductBody = g.bodies_by_id.get("left")
	var ring := g.platform.get_node_or_null("TurntableRing") as Node3D
	var step := Basis(Vector3.UP, PI / 4)
	var restored := (g.is_ready_to_shoot() and g.turntable_steps == 1 and g.shots_used == 1
			and g.shots_left == 2 and g.tracker.removed_count() == 1 and g.tracker.is_removed("right")
			and is_instance_valid(survivor) and not survivor.is_destroyed
			and close_pose(before, survivor.global_transform) and ring != null
			and ring.basis.is_equal_approx(step))
	check(restored, "45-degree lane restore preserves the survivor, angle, ammo and progress")
	if not restored:
		branch.free_sim()
		await process_frame
		return

	var anchor := g.platform.global_transform
	var angles: Array[float] = []
	g.turntable_angle_changed.connect(func(angle: float): angles.append(angle))
	branch.shots = [MISS]
	await sim.run_all([branch])
	var expected := Transform3D(step * before.basis,
			Arena.PLATFORM_CENTER + step * (before.origin - Arena.PLATFORM_CENTER))
	var previous := PI / 4
	var forward := angles.size() > 2
	for angle in angles:
		forward = forward and angle >= previous - 0.00001
		previous = angle
	var quarter := Basis(Vector3.UP, PI / 2)
	var ready := (g.is_ready_to_shoot() and branch.fired == 1 and g.shots_used == 2 and g.shots_left == 1
			and g.turntable_steps == 2 and g.tracker.removed_count() == 1 and g.tracker.is_removed("right")
			and is_instance_valid(survivor) and not survivor.is_destroyed and close_pose(expected, survivor.global_transform)
			and close_pose(anchor, g.platform.global_transform) and ring.basis.is_equal_approx(quarter)
			and forward and is_equal_approx(previous, PI / 2))
	check(ready, "restored 45-degree miss advances a second lane without removal")
	if ready:
		var count := angles.size()
		branch.shots.append(THIRD_45_AFTER_MISS)
		await sim.run_all([branch])
		check(branch.fired == 2 and g.shots_used == 3 and g.shots_left == 0
				and g.flow.state == GameFlow.State.VICTORY and g.stars == 1
				and g.tracker.removed_count() == 2 and g.tracker.is_removed("left")
				and g.turntable_steps == 2 and angles.size() == count and ring.basis.is_equal_approx(quarter),
				"third shot wins from the second 45-degree lane without another turn")
	branch.free_sim()
	await process_frame
