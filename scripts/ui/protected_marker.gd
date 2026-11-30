class_name ProtectedMarker
extends Control
## Floating shield badge that follows one protected product ("must stay on the table") on screen.
## Lives in the HUD (2D, never hidden by the tower), is NOT a child of the body: it reads the body's
## interpolated transform every frame and projects it through the gameplay camera, so it never touches physics
## and survives the body being freed. `lose()` plays the fail feedback from the last known spot.
## Self-contained on purpose: no autoloads (the gameplay tests compile HUD-free).

const BADGE := 108.0             ## shield height, canvas px (1080 x 1920 design space)
const GAP := 26.0               ## px between the badge's pointer and the top of the item
const BOB := 7.0                ## px
const RING := Color(1.0, 1.0, 1.0, 0.55)

var target: Node3D
var camera: Camera3D
var item_id: String = ""
var lost: bool = false

var _lift: float = 0.2          ## metres from the body's centre to "just above it"
var _time: float = 0.0
var _lost_time: float = 0.0
var _anchor: Vector2 = Vector2.ZERO     ## last known screen point above the item
var _has_anchor: bool = false


func setup(p_target: Node3D, p_camera: Camera3D) -> void:
	target = p_target
	camera = p_camera
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var id: Variant = p_target.get("item_id")
	item_id = str(id) if id != null else ""
	name = "ProtectedMarker_" + item_id
	var r: Variant = p_target.get("bounding_radius")
	var hy: Variant = p_target.get("half_extent_y")
	# a tumbling item keeps the badge clear of its silhouette: between the half height and the bounding radius
	_lift = maxf(float(hy) if hy != null else 0.15, 0.6 * (float(r) if r != null else 0.25))
	size = Vector2.ZERO
	_follow()


## Screen position of the badge centre (canvas px); `Vector2.ZERO` until the item was seen once.
func badge_position() -> Vector2:
	return position


func is_tracking() -> bool:
	return not lost and is_instance_valid(target) and target.is_inside_tree()


## The protected item is gone: crack + pop + sink, then the badge removes itself.
func lose() -> void:
	if lost:
		return
	lost = true
	_lost_time = 0.0
	queue_redraw()


func _process(delta: float) -> void:
	_time += delta
	if lost:
		_lost_time += delta
		if _lost_time > 1.6:
			queue_free()
			return
	else:
		_follow()
	visible = _has_anchor
	var bob := sin(_time * 3.2) * BOB if not lost else 0.0
	var shake := Vector2(sin(_time * 70.0) * 9.0 * maxf(0.0, 1.0 - _lost_time / 0.45), 0.0) if lost else Vector2.ZERO
	var sink := 60.0 * maxf(0.0, _lost_time - 0.7) if lost else 0.0
	position = _anchor + Vector2(0.0, -GAP - BADGE * 0.5 + bob + sink) + shake
	queue_redraw()


func _follow() -> void:
	if not is_instance_valid(target) or not target.is_inside_tree() or not is_instance_valid(camera) or not camera.is_inside_tree():
		return
	var view := camera.get_viewport().get_visible_rect().size
	if view.x < 1.0 or view.y < 1.0:
		return                       # nothing to project onto yet (headless start)
	var world := target.get_global_transform_interpolated().origin + Vector3.UP * _lift
	if (camera.get_camera_transform().affine_inverse() * world).z > -camera.near:
		return                       # behind (or inside) the camera: keep the last spot
	_anchor = camera.unproject_position(world)
	_has_anchor = true


func _draw() -> void:
	if not lost:
		var pulse := 0.5 + 0.5 * sin(_time * 3.2)
		draw_circle(Vector2.ZERO, BADGE * 0.6, Color(1.0, 1.0, 1.0, 0.3), true, -1.0, true)      # soft halo: readable on any tower
		draw_arc(Vector2.ZERO, BADGE * (0.62 + 0.06 * pulse), 0.0, TAU, 40, Color(RING.r, RING.g, RING.b, RING.a * (1.0 - 0.6 * pulse)), 5.0, true)
		# little pointer towards the item
		var tip := Vector2(0.0, BADGE * 0.5 + GAP * 0.75)
		var base := BADGE * 0.5 + 2.0
		draw_colored_polygon(PackedVector2Array([Vector2(-15.0, base - 2.0), Vector2(15.0, base - 2.0), tip + Vector2(0.0, 5.0)]), ShieldIcon.OUTLINE)
		draw_colored_polygon(PackedVector2Array([Vector2(-9.0, base), Vector2(9.0, base), tip + Vector2(0.0, -3.0)]), ShieldIcon.RIM)
		ShieldIcon.draw_shield(self, Vector2.ZERO, BADGE)
		return
	# fail feedback: coral flash ring, the shield pops big, cracks, then fades while sinking
	var pop := 1.0 + 0.7 * sin(minf(_lost_time / 0.3, 1.0) * PI) + 0.15
	var alpha := clampf(1.0 - (_lost_time - 0.9) / 0.6, 0.0, 1.0)
	var ring_t := clampf(_lost_time / 0.5, 0.0, 1.0)
	if ring_t < 1.0:
		draw_arc(Vector2.ZERO, BADGE * (0.6 + 1.3 * ring_t), 0.0, TAU, 48, Color(ShieldIcon.BROKEN_FILL, 1.0 - ring_t), 12.0 * (1.0 - ring_t) + 2.0, true)
	ShieldIcon.draw_shield(self, Vector2.ZERO, BADGE * pop, true, alpha)
