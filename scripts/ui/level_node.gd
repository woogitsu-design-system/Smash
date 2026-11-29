class_name LevelNode
extends BaseButton
## One level medallion on the map path. Drawn in code: soft shadow, white rim, coloured face with
## a darker bottom lip and a glossy highlight, number / lock, earned stars.
##   DONE     – world colour, 0–3 gold stars underneath
##   CURRENT  – bigger, yellow, pulsing ring
##   OPEN     – unlocked and playable but not the "current" one (yellow, no pulse)
##   LOCKED   – navy with a lock
##   SOON     – level file not authored yet: translucent, dashed rim ("coming soon")

enum State { LOCKED, SOON, OPEN, CURRENT, DONE }

const BASE_RADIUS := 64.0
const BOX := Vector2(190, 200)

var level_id: int = 1
var state: State = State.LOCKED
var stars: int = 0
var accent: Color = UIKit.TEAL
var selected: bool = false

var _label: Label
var _phase: float = 0.0
var _lock_tex: Texture2D
var _star_tex: Texture2D
var _star_empty_tex: Texture2D

func _init() -> void:
	focus_mode = Control.FOCUS_NONE
	custom_minimum_size = BOX
	size = BOX
	pivot_offset = BOX * 0.5
	_label = UIKit.label("", 60)
	_label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_label.offset_top = -22.0
	_label.offset_bottom = -22.0
	add_child(_label)
	button_down.connect(_on_down)
	button_up.connect(_on_up)
	_lock_tex = UIKit.icon("lock")
	_star_tex = UIKit.icon("star")
	_star_empty_tex = UIKit.icon("star_empty")
	set_process(false)

func setup(id: int, new_state: State, best_stars: int, world_accent: Color) -> void:
	level_id = id
	state = new_state
	stars = clampi(best_stars, 0, 3)
	accent = world_accent
	_label.text = str(id)
	_label.visible = state != State.LOCKED
	var ink := UIKit.NAVY_DARK
	var col := UIKit.WHITE
	match state:
		State.CURRENT, State.OPEN:
			ink = Color("7A4208")
		State.SOON:
			col = Color(1, 1, 1, 0.72)
			ink = Color(0.07, 0.15, 0.23, 0.6)
		State.DONE:
			ink = accent.darkened(0.55)
	UIKit.style_label(_label, 66 if state == State.CURRENT else 58, col, 12, ink)
	set_process(state == State.CURRENT)
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if is_playable() else Control.CURSOR_ARROW
	queue_redraw()

func is_playable() -> bool:
	return state == State.DONE or state == State.CURRENT or state == State.OPEN

func set_selected(value: bool) -> void:
	if selected != value:
		selected = value
		queue_redraw()

## Centre of the medallion in the parent's coordinates.
func center() -> Vector2:
	return position + BOX * 0.5

func set_center(p: Vector2) -> void:
	position = p - BOX * 0.5

func radius() -> float:
	return BASE_RADIUS * (1.2 if state == State.CURRENT else 1.0)

func _process(delta: float) -> void:
	_phase = fmod(_phase + delta * 0.8, 1.0)
	queue_redraw()

func _on_down() -> void:
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_property(self, "scale", Vector2(0.92, 0.92), 0.06)

func _on_up() -> void:
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_property(self, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _has_point(point: Vector2) -> bool:
	return point.distance_to(BOX * 0.5 - Vector2(0, 14)) <= radius() + 14.0

func _draw() -> void:
	var c := BOX * 0.5 - Vector2(0, 14)
	var r := radius()
	var face := accent
	var lip := accent.darkened(0.34)
	var rim := Color.WHITE
	var gloss := 0.26
	match state:
		State.CURRENT, State.OPEN:
			face = Color("FFC02E")
			lip = Color("D07F10")
		State.LOCKED:
			face = Color("2C4864")
			lip = Color("15283B")
			rim = Color("7FA6CC")
			gloss = 0.1
		State.SOON:
			face = Color(0.16, 0.27, 0.39, 0.5)
			lip = Color(0.08, 0.15, 0.23, 0.5)
			rim = Color(1, 1, 1, 0.0)
			gloss = 0.06
	if state == State.CURRENT:
		for k in 2:
			var f := fmod(_phase + 0.5 * k, 1.0)
			draw_arc(c, r + 6.0 + 40.0 * f, 0, TAU, 48, Color(1.0, 0.95, 0.6, (1.0 - f) * 0.75), 9.0 * (1.0 - f) + 2.0, true)
	if selected and state != State.CURRENT:
		draw_arc(c, r + 12.0, 0, TAU, 48, Color(1.0, 0.93, 0.5, 0.95), 8.0, true)
	if state != State.SOON:
		draw_circle(c + Vector2(0, 14), r + 2.0, Color(0.03, 0.08, 0.14, 0.28), true, -1.0, true)
		draw_circle(c + Vector2(0, 8), r + 1.0, Color(0.03, 0.08, 0.14, 0.2), true, -1.0, true)
	draw_circle(c, r, rim, true, -1.0, true)
	var inner := r - 7.0
	draw_circle(c, inner, lip, true, -1.0, true)
	var fr := inner - 5.0
	var fc := c - Vector2(0, 5)
	draw_circle(fc, fr, face, true, -1.0, true)
	UIFx.draw_ellipse(self, fc - Vector2(0, fr * 0.45), fr * 0.74, fr * 0.4, Color(1, 1, 1, gloss))
	if state == State.SOON:
		# dashed rim: "not built yet"
		var dashes := 14
		for i in dashes:
			var a := TAU * i / float(dashes)
			draw_arc(c, r - 3.0, a, a + TAU / dashes * 0.55, 6, Color(1, 1, 1, 0.6), 6.0, true)
	if state == State.LOCKED:
		var s := r * 1.0
		draw_texture_rect(_lock_tex, Rect2(fc - Vector2(s, s) * 0.5 - Vector2(0, 2), Vector2(s, s)), false, Color("A9C9E8"))
	if state == State.DONE:
		var sizes: Array[float] = [50.0, 60.0, 50.0]
		var offs: Array[Vector2] = [Vector2(-46, r * 0.86), Vector2(0, r * 1.04), Vector2(46, r * 0.86)]
		for i in 3:
			var tex := _star_tex if i < stars else _star_empty_tex
			var sz := sizes[i]
			draw_texture_rect(tex, Rect2(c + offs[i] - Vector2(sz, sz) * 0.5, Vector2(sz, sz)), false)
