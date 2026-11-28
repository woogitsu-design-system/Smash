extends SceneTree
## Integration smoke test (headless, no rendering): the REAL Gameplay scene — real HUD, cannon,
## platform, not `lite` — is playable with pointer input.
##  * a tap on the pause button pauses and never shoots,
##  * dragging back onto the cannon cancels without spending ammo,
##  * a touch on the tower fires exactly one shot, the ball starts at the real muzzle,
##  * the shot knocks products off the table and the level resolves.

const GAMEPLAY_SCENE := "res://scenes/gameplay/Gameplay.tscn"
const HUD_SCENE := "res://scenes/ui/HUD.tscn"
const CANNON_SCENE := "res://scenes/cannon/Cannon.tscn"

var _failures: int = 0


func _check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failures += 1


func _mouse(pos: Vector2, pressed: bool) -> void:
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = pressed
	ev.position = pos
	ev.global_position = pos
	root.push_input(ev, true)


func _touch(pos: Vector2, pressed: bool) -> void:
	var ev := InputEventScreenTouch.new()
	ev.index = 0
	ev.pressed = pressed
	ev.position = pos
	root.push_input(ev, true)


func _drag(pos: Vector2) -> void:
	var ev := InputEventScreenDrag.new()
	ev.index = 0
	ev.position = pos
	root.push_input(ev, true)


func _initialize() -> void:
	for path: String in [GAMEPLAY_SCENE, HUD_SCENE, CANNON_SCENE]:
		if not ResourceLoader.exists(path):
			print("SKIP playable: %s missing" % path)
			quit(0)
			return
	var g: Gameplay = (load(GAMEPLAY_SCENE) as PackedScene).instantiate()
	g.options = {"level_id": 1, "profile": null, "energy_multiplier": 1.0, "bonus_shots": 0}
	root.add_child(g)
	var ticks := 0
	while not g.is_ready_to_shoot() and ticks < 300:
		await physics_frame
		ticks += 1
	_check(g.is_ready_to_shoot(), "level 1 reaches READY with the real scenes (%d ticks)" % ticks)
	if not g.is_ready_to_shoot():
		quit(1)
		return
	# (no static `GameHUD` reference here: `-s` scripts compile before the autoloads exist)
	var hud_script := g.hud.get_script() as Script if g.hud != null else null
	_check(hud_script != null and hud_script.resource_path == "res://scripts/ui/hud.gd", "real GameHUD is used")
	_check(g.cannon is ToyCannon, "real ToyCannon is used")
	_check(g.platform is ToyPlatform, "real ToyPlatform is used")
	var total: int = g.shots_left
	var cam: Camera3D = g.camera_rig.camera
	var size: Vector2 = root.get_visible_rect().size
	var mid_y: float = g.level.platform_top_y + (g.level.tower_top_y - g.level.platform_top_y) * 0.35
	var on_tower: Vector2 = cam.unproject_position(Vector3(0.12, mid_y, 0.0))
	_check(Rect2(Vector2.ZERO, size).has_point(on_tower), "tower is inside the frame (%s of %s)" % [on_tower, size])
	var hud_rect := Rect2(0.0, 0.0, size.x, 0.0)
	var pause_button := g.hud.find_child("PauseButton", true, false) as Control
	_check(pause_button != null, "HUD has a pause button")
	if pause_button != null:
		hud_rect = pause_button.get_global_rect()
		var top_screen: Vector2 = cam.unproject_position(Vector3(0.0, g.level.tower_top_y, 0.0))
		_check(top_screen.y > hud_rect.end.y, "top of the tower (y=%.0f px) is below the HUD top row (%.0f px)" % [top_screen.y, hud_rect.end.y])

		# 1. tapping the pause button pauses and does not shoot
		var c := hud_rect.get_center()
		_mouse(c, true)
		await process_frame
		_mouse(c, false)
		await process_frame
		await process_frame
		_check(g.shots_left == total and not is_instance_valid(g.projectile), "tap on the pause button does not shoot")
		_check(g.is_paused(), "tap on the pause button pauses the game")
		g.set_paused(false)
		await physics_frame
		_check(g.is_ready_to_shoot(), "resume returns to READY")

	# 2. aim, drag back onto the cannon, release: cancelled, no ammo spent
	_touch(on_tower, true)
	await process_frame
	_check(g.flow.state == GameFlow.State.AIMING, "touch on the tower starts aiming")
	var cancel_pos := Vector2(size.x * 0.5, size.y * 0.97)
	_drag(cancel_pos)
	await process_frame
	_touch(cancel_pos, false)
	await process_frame
	_check(g.shots_left == total and g.flow.state == GameFlow.State.READY, "release over the cannon cancels and keeps the ammo (%d/%d)" % [g.shots_left, total])

	# 3. a real shot: touch, small drag, release on the tower
	_touch(on_tower + Vector2(30.0, 0.0), true)
	await process_frame
	_drag(on_tower)
	await process_frame
	_touch(on_tower, false)
	_check(g.shots_left == total - 1, "one touch release spends exactly one shot (%d -> %d)" % [total, g.shots_left])
	_check(g.flow.state == GameFlow.State.SHOT_IN_FLIGHT, "state is SHOT_IN_FLIGHT after the release")
	var has_ball := is_instance_valid(g.projectile)
	_check(has_ball, "a projectile exists")
	if has_ball:
		var muzzle: Vector3 = g.cannon.call("get_muzzle_position")
		var off: float = g.projectile.global_position.distance_to(muzzle)
		_check(off < 0.03, "ball starts at the real cannon muzzle (%.1f mm off)" % (off * 1000.0))
	ticks = 0
	while not g.is_ready_to_shoot() and not g.is_finished() and ticks < 1500:
		await physics_frame
		ticks += 1
	_check(g.is_ready_to_shoot() or g.is_finished(), "the shot resolves (%.1f s, state %s)" % [ticks / 60.0, GameFlow.state_name(g.flow.state)])
	_check(g.tracker.removed_count() >= 1, "the shot knocked products off the table (%d removed, goal %d)" % [g.tracker.removed_count(), g.level.goal_required])
	Engine.time_scale = 1.0
	print("RESULT %s (%d failed)" % ["OK" if _failures == 0 else "FAILED", _failures])
	quit(1 if _failures > 0 else 0)
