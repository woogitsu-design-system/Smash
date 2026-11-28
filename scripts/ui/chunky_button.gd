class_name ChunkyButton
extends Button
## Glossy, chunky toy button with a press "sink", scale bounce, click sound and a light haptic tick.

@export var kind: String = "teal"
@export var sfx: String = "click"
var corner_radius: int = 40
var lip: int = 12
var tight_margins: bool = false           ## small side padding (tabs, narrow cells)

func _init() -> void:
	focus_mode = Control.FOCUS_NONE
	mouse_filter = Control.MOUSE_FILTER_STOP
	button_down.connect(_on_down)
	button_up.connect(_on_up)
	pressed.connect(_on_pressed)
	resized.connect(func() -> void: pivot_offset = size * 0.5)

func setup(label_text: String, style_kind: String = "teal", icon_name: String = "", font_size: int = 50,
		min_size: Vector2 = Vector2(0, 124)) -> void:
	text = label_text
	custom_minimum_size = min_size
	if not icon_name.is_empty():
		icon = UIKit.icon(icon_name)
		expand_icon = true
		add_theme_constant_override("icon_max_width", int(font_size * 1.25) if not label_text.is_empty() else int(min_size.y * 0.5))
		if label_text.is_empty():
			icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UIKit.style_label(self, font_size)
	for c: String in ["font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color", "font_disabled_color"]:
		add_theme_color_override(c, Color.WHITE)
	add_theme_constant_override("h_separation", 14)
	set_kind(style_kind)

func set_kind(style_kind: String) -> void:
	kind = style_kind
	var is_icon_only := text.is_empty()
	var mh := 18.0 if (is_icon_only or tight_margins) else 40.0
	var mv := 12.0 if is_icon_only else 14.0
	var normal := UIKit.style(kind, corner_radius, lip).with_margins(mh, mv)
	add_theme_stylebox_override("normal", normal)
	add_theme_stylebox_override("hover", normal)
	add_theme_stylebox_override("pressed", normal.as_pressed())
	add_theme_stylebox_override("disabled", UIKit.style("disabled", corner_radius, lip).with_margins(mh, mv))
	add_theme_stylebox_override("focus", StyleBoxEmpty.new())

func _on_down() -> void:
	pivot_offset = size * 0.5
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_property(self, "scale", Vector2(0.95, 0.95), 0.06)

func _on_up() -> void:
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_property(self, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _on_pressed() -> void:
	if not sfx.is_empty():
		AudioService.play_ui(sfx)
	Settings.vibrate(12)
