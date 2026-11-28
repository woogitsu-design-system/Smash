class_name ToggleSwitch
extends BaseButton
## Chunky on/off switch: rounded track (green when on, slate when off) with a glossy white knob
## that slides with a little overshoot.

signal switched(on: bool)

var on: bool = false
var _t: float = 0.0          ## 0 = off, 1 = on (animated knob position)
var _tween: Tween

func _init() -> void:
	custom_minimum_size = Vector2(184, 112)
	focus_mode = Control.FOCUS_NONE
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	pressed.connect(_on_pressed)

func set_on(value: bool, animate: bool = false) -> void:
	on = value
	if _tween != null:
		_tween.kill()
	if animate and is_inside_tree():
		_tween = create_tween().set_ignore_time_scale(true)
		_tween.tween_method(_set_t, _t, 1.0 if on else 0.0, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	else:
		_set_t(1.0 if on else 0.0)

func _set_t(v: float) -> void:
	_t = v
	queue_redraw()

func _on_pressed() -> void:
	set_on(not on, true)
	AudioService.play_ui("click")
	Settings.vibrate(12)
	switched.emit(on)

func _draw() -> void:
	var h := minf(size.y, 84.0)
	var w := minf(size.x, 160.0)
	var rect := Rect2((size.x - w) * 0.5, (size.y - h) * 0.5, w, h)
	var k := clampf(_t, 0.0, 1.0)
	var track := Color("7C8B9B").lerp(UIKit.GREEN, k)
	var track_dark := Color("56636F").lerp(UIKit.GREEN_DARK, k)
	var sb := StyleBoxFlat.new()
	sb.set_corner_radius_all(int(h * 0.5))
	sb.bg_color = Color(0.03, 0.08, 0.14, 0.22)
	sb.draw(get_canvas_item(), Rect2(rect.position + Vector2(0, 6), rect.size))
	sb.bg_color = Color.WHITE
	sb.draw(get_canvas_item(), rect)
	sb.bg_color = track_dark
	sb.draw(get_canvas_item(), rect.grow(-5))
	sb.bg_color = track
	sb.draw(get_canvas_item(), Rect2(rect.position + Vector2(5, 11), rect.size - Vector2(10, 16)))
	var r := h * 0.5 - 9.0
	var x0 := rect.position.x + h * 0.5
	var x1 := rect.end.x - h * 0.5
	var c := Vector2(lerpf(x0, x1, _t), rect.position.y + h * 0.5)
	draw_circle(c + Vector2(0, 5), r, Color(0.03, 0.08, 0.14, 0.3), true, -1.0, true)
	draw_circle(c + Vector2(0, 2), r, Color("C9D6E2"), true, -1.0, true)
	draw_circle(c - Vector2(0, 2), r - 1.0, Color.WHITE, true, -1.0, true)
