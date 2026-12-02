class_name MapPage
extends Control
## One world page of the map: drawn backdrop (fades out when the real 3D world is behind it), a
## winding illustrated path and 20 level medallions laid out as a serpentine from the bottom
## (thumb zone) to the top. Locked worlds are dimmed and show how to unlock them.

signal level_pressed(level_id: int)

const COLS := 4
const MARKER_BOB_HEIGHT := 20.0

var world: Dictionary = {}
var world_id: String = ""
var first_level: int = 1
var last_level: int = 20
var nodes: Array[LevelNode] = []
var backdrop: MapBackdrop
var locked: bool = false
var top_inset: float = 360.0          ## space taken by the top bar + title (set by the menu)
var bottom_inset: float = 340.0       ## space taken by the CTA row + dots
var stats_pill_rect: Rect2:
	set(value):
		if stats_pill_rect != value:
			stats_pill_rect = value
			_place_marker(false)

var _path_layer: UIFx.DrawLayer
var _nodes_layer: Control
var _dim: ColorRect
var _lock_card: PanelContainer
var _lock_text: Label
var _marker: TextureRect
var _marker_tween: Tween
var _curve: Curve2D = Curve2D.new()
var _progress_offset: float = 0.0
var _selected_level: int = 0
var _accent: Color = UIKit.TEAL
var _path_color: Color = Color("F5E8D3")
var _path_dark: Color = Color("B9793F")
var _path_style: String = "planks"

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true

func setup(world_data: Dictionary) -> void:
	world = world_data
	world_id = str(world.get("id", ""))
	var range_: Array = world.get("levels", [1, 20])
	first_level = int(range_[0])
	last_level = int(range_[1])
	var pal: Dictionary = world.get("palette", {})
	_accent = Color(str(pal.get("primary", "#14A4AF")))
	_path_color = Color(str(pal.get("path", "#F5E8D3")))
	_path_dark = Color(str(pal.get("path_dark", "#B9793F")))
	_path_style = str(pal.get("path_style", "planks"))

	backdrop = MapBackdrop.new()
	# worlds without their own drawn backdrop borrow the one of their `fallback_world` (data/worlds.json)
	backdrop.world_id = world_id if MapBackdrop.has_art(world_id) else str(world.get("fallback_world", world_id))
	add_child(backdrop)
	_path_layer = UIFx.DrawLayer.new(_paint_path)
	_path_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_path_layer)
	_nodes_layer = Control.new()
	_nodes_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_nodes_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_nodes_layer)
	for id in range(first_level, last_level + 1):
		var n := LevelNode.new()
		n.name = "Level%02d" % id
		n.pressed.connect(_on_node_pressed.bind(id))
		_nodes_layer.add_child(n)
		nodes.append(n)
	_marker = UIKit.icon_rect("ball", 84)
	_marker.name = "Marker"
	_marker.size = Vector2(84, 84)
	_marker.pivot_offset = Vector2(42, 42)
	_marker.visible = false
	_nodes_layer.add_child(_marker)

	_dim = ColorRect.new()
	_dim.color = Color(0.05, 0.11, 0.18, 0.36)
	_dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim.visible = false
	add_child(_dim)
	var holder := CenterContainer.new()
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim.add_child(holder)
	_lock_card = UIKit.panel("navy", 56, 12, 48, 36)
	_lock_card.name = "LockCard"
	_lock_card.custom_minimum_size = Vector2(760, 0)
	holder.add_child(_lock_card)
	var col := UIKit.vbox(14)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	_lock_card.add_child(col)
	col.add_child(UIKit.icon_rect("lock", 150))
	_lock_text = UIKit.label("", 52)
	_lock_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_lock_text.custom_minimum_size = Vector2(660, 0)
	col.add_child(_lock_text)
	resized.connect(layout)

func node_for(level_id: int) -> LevelNode:
	var idx := level_id - first_level
	return nodes[idx] if idx >= 0 and idx < nodes.size() else null

## Previews / tests only: pretend levels 1..N are authored.
static var debug_levels_exist_until: int = 0

static func level_exists(level_id: int) -> bool:
	return level_id <= debug_levels_exist_until or LevelLoader.level_exists(level_id)

## Re-reads the profile and updates every node. `selected_level` gets the ball marker.
func refresh(selected_level: int) -> void:
	_selected_level = selected_level
	locked = not Profile.is_world_unlocked(world_id)
	var current := Profile.get_current_level()
	var current_done := Profile.is_level_completed(current)       # everything finished
	for i in nodes.size():
		var n := nodes[i]
		var id := first_level + i
		var st := LevelNode.State.LOCKED
		var exists := level_exists(id)
		if Profile.is_level_completed(id) and exists:
			st = LevelNode.State.DONE
		elif not exists:
			st = LevelNode.State.SOON
		elif Profile.is_level_unlocked(id):
			st = LevelNode.State.CURRENT if (id == current and not current_done) else LevelNode.State.OPEN
		n.setup(id, st, Profile.get_best_stars(id), _accent)
		n.set_selected(id == selected_level and n.is_playable())
	_dim.visible = locked
	if locked:
		var prog: Dictionary = Profile.get_world_progress(world_id)
		var prev_id := str(prog.get("unlock_world", ""))
		var prev_name := prev_id
		for w: Dictionary in Profile.get_worlds():
			if str(w.get("id", "")) == prev_id:
				prev_name = tr(str(w.get("name_key", prev_id)))
		_lock_text.text = tr("MAP_WORLD_LOCKED") % prev_name
	layout()

## Positions nodes and rebuilds the path curve for the current size.
func layout() -> void:
	if nodes.is_empty() or size.x <= 0.0:
		return
	var count := nodes.size()
	var rows := int(ceil(count / float(COLS)))
	var col_w := minf(size.x, 1080.0)
	var x0 := (size.x - col_w) * 0.5
	var top := top_inset + 96.0
	var bottom := size.y - bottom_inset - 150.0
	var dy := clampf((bottom - top) / maxf(1.0, rows - 1.0), 170.0, 310.0)
	var used := dy * (rows - 1)
	var base_y := bottom - maxf(0.0, (bottom - top - used) * 0.5)
	var xs: Array[float] = [0.15, 0.385, 0.615, 0.85]
	var centers: Array[Vector2] = []
	for i in count:
		var row := i / COLS
		var col := i % COLS
		if row % 2 == 1:
			col = COLS - 1 - col
		var wobble := sin(float(i) * 1.7 + float(first_level)) * dy * 0.07
		var c := Vector2(x0 + col_w * xs[col], base_y - row * dy + wobble)
		centers.append(c)
		nodes[i].set_center(c + Vector2(0, 14))
	# path through all node centres, with a rounded outward loop at each row end
	_curve = Curve2D.new()
	_curve.bake_interval = 12.0
	var way: Array[Vector2] = []
	for i in count:
		way.append(centers[i])
		if i % COLS == COLS - 1 and i < count - 1:
			var dir := 1.0 if (i / COLS) % 2 == 0 else -1.0
			way.append((centers[i] + centers[i + 1]) * 0.5 + Vector2(dir * col_w * 0.085, 0))
	# lead-in from below the first node and lead-out above the last one
	# The path arrives from the previous world (left edge) and leaves towards the next (right edge).
	way.push_front(Vector2(minf(-90.0, x0 - 90.0), centers[0].y + dy * 0.34))
	var last_dir := -1.0 if ((count - 1) / COLS) % 2 == 1 else 1.0
	way.append(centers[count - 1] + Vector2(last_dir * col_w * 0.1, -dy * 0.3))
	way.append(Vector2(size.x + 90.0 if last_dir > 0.0 else -90.0, centers[count - 1].y - dy * 0.42))
	for i in way.size():
		var prev := way[maxi(i - 1, 0)]
		var next := way[mini(i + 1, way.size() - 1)]
		var tangent := (next - prev) * 0.22
		_curve.add_point(way[i], -tangent, tangent)
	_update_progress()
	_place_marker(false)
	_path_layer.queue_redraw()

func _update_progress() -> void:
	var reach := Profile.get_current_level()
	if Profile.is_level_completed(reach):
		reach = last_level + 1
	var idx := clampi(reach - first_level, -1, nodes.size() - 1)
	if locked or idx < 0:
		_progress_offset = 0.0
	elif reach > last_level:
		_progress_offset = _curve.get_baked_length()
	else:
		_progress_offset = _curve.get_closest_offset(nodes[idx].center() - Vector2(0, 14))

func set_selected_level(level_id: int, animate: bool = true) -> void:
	_selected_level = level_id
	for n: LevelNode in nodes:
		n.set_selected(n.level_id == level_id and n.is_playable())
	_place_marker(animate)

func _place_marker(animate: bool) -> void:
	var n := node_for(_selected_level)
	if _marker_tween != null:
		_marker_tween.kill()
		_marker_tween = null
	if n == null or locked or not n.is_playable():
		_marker.visible = false
		return
	var target := _marker_target(n)
	_marker.visible = true
	if animate and is_inside_tree():
		var tw := _marker.create_tween().set_ignore_time_scale(true)
		tw.tween_property(_marker, "position", target, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_callback(_bob_marker.bind(target))
		_marker_tween = tw
	else:
		_marker.position = target
		if is_inside_tree():
			_bob_marker(target)

func _marker_target(n: LevelNode) -> Vector2:
	var center := n.center()
	var radius := n.radius()
	var bob := Vector2(0, MARKER_BOB_HEIGHT)
	var target := center - _marker.size * 0.5 - Vector2(0, radius + 62.0)
	if Rect2(target - bob, _marker.size + bob).intersects(stats_pill_rect):
		# Beside its medallion and below the stats pill for the full bob.
		var gap := 8.0
		var x := center.x + radius + gap
		if x + _marker.size.x > size.x:
			x = center.x - radius - gap - _marker.size.x
		target = Vector2(x, stats_pill_rect.end.y + MARKER_BOB_HEIGHT + gap)
	return target

func _bob_marker(base: Vector2) -> void:
	_marker.position = base
	_marker_tween = _marker.create_tween().set_ignore_time_scale(true).set_loops()
	_marker_tween.tween_property(_marker, "position:y", base.y - MARKER_BOB_HEIGHT, 0.42).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_marker_tween.tween_property(_marker, "position:y", base.y, 0.42).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)

func _on_node_pressed(level_id: int) -> void:
	level_pressed.emit(level_id)

# ---- path painting -----------------------------------------------------------------------------
func _paint_path(layer: Control) -> void:
	if _curve.point_count < 2:
		return
	var pts := _curve.get_baked_points()
	if pts.size() < 2:
		return
	var total := _curve.get_baked_length()
	var width := 78.0
	var shadow := PackedVector2Array()
	for p: Vector2 in pts:
		shadow.append(p + Vector2(0, 14))
	layer.draw_polyline(shadow, Color(0.03, 0.08, 0.14, 0.26), width + 10.0, true)
	layer.draw_polyline(pts, _path_dark, width + 6.0, true)
	var ghost := _path_color.lerp(_path_dark, 0.32)
	layer.draw_polyline(pts, ghost, width - 14.0, true)
	# travelled part in the bright colour
	if _progress_offset > 4.0:
		var done := PackedVector2Array()
		var steps := int(_progress_offset / 12.0)
		for i in steps + 1:
			done.append(_curve.sample_baked(minf(_progress_offset, i * 12.0)))
		done.append(_curve.sample_baked(_progress_offset))
		if done.size() >= 2:
			layer.draw_polyline(done, _path_color, width - 14.0, true)
			layer.draw_polyline(done, Color(1, 1, 1, 0.35), 8.0, true)
	match _path_style:
		"rails":
			_paint_ticks(layer, total, 30.0, width - 18.0, Color(_path_dark.darkened(0.25), 0.75), 9.0)
			for side: float in [-1.0, 1.0]:
				var rail := PackedVector2Array()
				var n := int(total / 12.0)
				for i in n + 1:
					var o := minf(total, i * 12.0)
					var t := _curve.sample_baked_with_rotation(o)
					rail.append(t.origin + t.y * side * 17.0)
				layer.draw_polyline(rail, Color("5C6B7A"), 7.0, true)
				layer.draw_polyline(rail, Color(1, 1, 1, 0.35), 2.0, true)
		"rope":
			_paint_ticks(layer, total, 40.0, width - 16.0, Color(_path_dark, 0.5), 5.0)
			var n2 := int(total / 34.0)
			for i in n2:
				var a := _curve.sample_baked(i * 34.0 + 6.0)
				var b := _curve.sample_baked(i * 34.0 + 22.0)
				layer.draw_line(a, b, Color(1, 1, 1, 0.5), 7.0, true)
		_:
			_paint_ticks(layer, total, 32.0, width - 16.0, Color(_path_dark, 0.5), 6.0)

func _paint_ticks(layer: Control, total: float, spacing: float, length: float, color: Color, thickness: float) -> void:
	var n := int(total / spacing)
	for i in range(1, n):
		var t := _curve.sample_baked_with_rotation(i * spacing)
		var normal := t.y * (length * 0.5)
		layer.draw_line(t.origin - normal, t.origin + normal, color, thickness, true)
