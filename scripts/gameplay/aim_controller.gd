class_name AimController
extends Node
## Touch-first aiming (mouse for desktop tests).
## Press on the play field, drag to move the target, release to fire one shot.
## The touch ray is cast from the camera: the target is the hit point on a product /
## the table, or the point on the vertical plane through the tower. The launch
## velocity comes from Ballistics with a fixed speed — no auto-aim, no random spread.
## Cancel (no ammo used): release over the cannon zone, second finger, right click,
## cancelled touch, pointer leaving the window, app losing focus.
## Aim gestures use `_unhandled_input`, so a HUD control can block them.
## Touch ownership is tracked before GUI dispatch so a HUD touch can cancel an active aim.

signal aim_started
signal aim_changed(solution: Dictionary)
signal aim_cancelled
signal fire_requested(solution: Dictionary)

var camera: Camera3D
var flow: GameFlow
var speed: float = 15.0
var gravity: float = 9.8
var pivot: Vector3 = Vector3(0.0, 1.05, 3.6)
var barrel_length: float = 0.8
var plane_z: float = 0.0
var aim_min: Vector3 = Vector3(-1.9, 0.35, -1.3)
var aim_max: Vector3 = Vector3(1.9, 4.6, 1.3)
var cancel_zone_height: float = 0.13       ## fraction of the screen height, from the bottom
var cancel_zone_half_width: float = 0.3    ## fraction of the screen width around the centre
var input_enabled: bool = true

var aiming: bool = false
var cancel_armed: bool = false
var last_solution: Dictionary = {}
var _touch_index: int = -1
var _mouse_active: bool = false
var _blocked_until_release: bool = false
var _pressed_touch_indices: Dictionary[int, bool] = {}
var _touches_down: int:
	get:
		return _pressed_touch_indices.size()


func configure(cfg: Dictionary) -> void:
	var aim: Dictionary = cfg.get("aim", {})
	aim_min = Vector3(float(aim.get("min_x", -1.9)), float(aim.get("min_y", 0.35)), float(aim.get("min_z", -1.3)))
	aim_max = Vector3(float(aim.get("max_x", 1.9)), float(aim.get("max_y", 4.6)), float(aim.get("max_z", 1.3)))
	cancel_zone_height = float(aim.get("cancel_zone_height", 0.13))
	cancel_zone_half_width = float(aim.get("cancel_zone_half_width", 0.3))
	var launch: Dictionary = cfg.get("launch", {})
	var pv: Variant = launch.get("pivot", null)
	if pv is Array and (pv as Array).size() == 3:
		pivot = Vector3(float(pv[0]), float(pv[1]), float(pv[2]))
	barrel_length = float(launch.get("barrel_length", 0.8))


# ---------------------------------------------------------------- solving ----

## Full shot solution for a world-space target point (also used by tests / solver).
## {valid, target, origin, velocity, time, direction}
func solve_for_target(raw_target: Vector3) -> Dictionary:
	var target := raw_target.clamp(aim_min, aim_max)
	var origin := pivot + (target - pivot).normalized() * barrel_length
	var sol := {"ok": false}
	for i in 4:
		target = Ballistics.clamp_reachable(origin, target, speed, gravity)
		sol = Ballistics.solve(origin, target, speed, gravity)
		if not sol["ok"]:
			break
		var dir: Vector3 = (sol["velocity"] as Vector3).normalized()
		var next_origin := pivot + dir * barrel_length
		if next_origin.distance_squared_to(origin) < 1e-8:
			origin = next_origin
			break
		origin = next_origin
	if not sol["ok"]:
		return {"valid": false, "target": target, "origin": origin, "velocity": Vector3.ZERO, "time": 0.0, "direction": Vector3.FORWARD}
	sol = Ballistics.solve(origin, target, speed, gravity)
	if not sol["ok"]:
		return {"valid": false, "target": target, "origin": origin, "velocity": Vector3.ZERO, "time": 0.0, "direction": Vector3.FORWARD}
	var vel: Vector3 = sol["velocity"]
	return {"valid": true, "target": target, "origin": origin, "velocity": vel, "time": float(sol["time"]), "direction": vel.normalized()}


## World-space target under a screen position (viewport/canvas coordinates).
func target_from_screen(screen_pos: Vector2) -> Vector3:
	if camera == null or not camera.is_inside_tree():
		return Vector3(0.0, 1.8, plane_z)
	var from := camera.project_ray_origin(screen_pos)
	var dir := camera.project_ray_normal(screen_pos)
	var space := camera.get_world_3d().direct_space_state
	if space != null:
		var q := PhysicsRayQueryParameters3D.create(from, from + dir * 40.0, ProductBody.LAYER_WORLD | ProductBody.LAYER_PRODUCT)
		var hit := space.intersect_ray(q)
		if not hit.is_empty():
			var p: Vector3 = hit["position"]
			if p.z <= aim_max.z and p.z >= aim_min.z and p.y >= aim_min.y - 0.05 and absf(p.x) <= aim_max.x:
				return p
	# vertical plane through the tower
	if absf(dir.z) > 0.0001:
		var t := (plane_z - from.z) / dir.z
		if t > 0.0:
			return from + dir * t
	return Vector3(0.0, 1.8, plane_z)


func solve_for_screen(screen_pos: Vector2) -> Dictionary:
	return solve_for_target(target_from_screen(screen_pos))


func is_in_cancel_zone(screen_pos: Vector2) -> bool:
	var vp := get_viewport()
	if vp == null:
		return false
	var size := vp.get_visible_rect().size
	if size.x <= 0.0 or size.y <= 0.0:
		return false
	return screen_pos.y > size.y * (1.0 - cancel_zone_height) and absf(screen_pos.x - size.x * 0.5) < size.x * cancel_zone_half_width


# ------------------------------------------------------------------ input ----

func _can_aim() -> bool:
	return input_enabled and flow != null and flow.can_aim()


func _input(event: InputEvent) -> void:
	if not event is InputEventScreenTouch:
		return
	var touch := event as InputEventScreenTouch
	if touch.pressed:
		_pressed_touch_indices[touch.index] = true
		if aiming and touch.index != _touch_index:
			_blocked_until_release = true
			cancel_aim()
	else:
		_pressed_touch_indices.erase(touch.index)
		if _pressed_touch_indices.is_empty():
			_blocked_until_release = false


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var st := event as InputEventScreenTouch
		if st.pressed:
			if not aiming and not _blocked_until_release and _touches_down == 1 and _can_aim():
				_touch_index = st.index
				_begin(st.position)
				get_viewport().set_input_as_handled()
		elif aiming and st.index == _touch_index:
			_touch_index = -1
			if st.canceled:
				cancel_aim()
			else:
				_release(st.position)
			get_viewport().set_input_as_handled()
	elif event is InputEventScreenDrag:
		var sd := event as InputEventScreenDrag
		if aiming and sd.index == _touch_index:
			_update(sd.position)
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.device == InputEvent.DEVICE_ID_EMULATION:
			return   # generated from a touch that is already handled above
		if mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
				if not aiming and _can_aim():
					_mouse_active = true
					_begin(mb.position)
					get_viewport().set_input_as_handled()
			elif aiming and _mouse_active:
				_mouse_active = false
				_release(mb.position)
				get_viewport().set_input_as_handled()
		elif mb.button_index == MOUSE_BUTTON_RIGHT and mb.pressed and aiming:
			cancel_aim()
	elif event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion
		if mm.device == InputEvent.DEVICE_ID_EMULATION:
			return
		if aiming and _mouse_active:
			_update(mm.position)


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_WM_MOUSE_EXIT, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED:
			if aiming:
				cancel_aim()
			_pressed_touch_indices.clear()
			_blocked_until_release = false


func _begin(screen_pos: Vector2) -> void:
	if flow == null or not flow.transition(GameFlow.State.AIMING):
		return
	aiming = true
	cancel_armed = false
	aim_started.emit()
	_update(screen_pos)


func _update(screen_pos: Vector2) -> void:
	if not aiming:
		return
	cancel_armed = is_in_cancel_zone(screen_pos)
	last_solution = solve_for_screen(screen_pos)
	last_solution["cancel_armed"] = cancel_armed
	aim_changed.emit(last_solution)


func _release(screen_pos: Vector2) -> void:
	if not aiming:
		return
	_update(screen_pos)
	aiming = false
	_mouse_active = false
	_touch_index = -1
	if cancel_armed or not bool(last_solution.get("valid", false)):
		cancel_armed = false
		aim_cancelled.emit()
		return
	fire_requested.emit(last_solution)


## Abort the current aim without firing. Safe to call at any time.
func cancel_aim() -> void:
	if not aiming:
		return
	aiming = false
	_mouse_active = false
	_touch_index = -1
	cancel_armed = false
	aim_cancelled.emit()
