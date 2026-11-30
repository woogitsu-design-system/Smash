class_name FallbackHUD
extends Control
## Minimal stand-in for `scenes/ui/HUD.tscn` (same signals + methods as GameHUD) so the
## game stays fully playable while the real HUD is missing. Not the shipping look.

signal pause_pressed
signal retry_pressed
signal next_pressed
signal map_pressed
signal resume_pressed
signal booster_selected(id: String)

var _level_label: Label
var _goal_label: Label
var _shots_label: Label
var _shots: int = 0
var _ball_mark: String = "o"
var _msg_label: Label
var _combo_label: Label
var _panel: PanelContainer
var _panel_title: Label
var _panel_body: Label
var _btn_row: HBoxContainer
var _pause_btn: Button
var _msg_time: float = 0.0
var _combo_time: float = 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_level_label = _pill(Vector2(24, 24), Vector2(230, 72))
	_goal_label = _pill(Vector2(280, 24), Vector2(230, 72))
	_shots_label = _pill(Vector2(24, -140), Vector2(200, 96))
	_shots_label.get_parent().set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_shots_label.get_parent().position = Vector2(24, 0)
	_shots_label.get_parent().offset_top = -140
	_shots_label.get_parent().offset_bottom = -44
	_shots_label.get_parent().offset_left = 24
	_shots_label.get_parent().offset_right = 224
	_pause_btn = Button.new()
	_pause_btn.text = "II"
	_pause_btn.add_theme_font_size_override("font_size", 40)
	_pause_btn.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_pause_btn.offset_left = -120
	_pause_btn.offset_right = -24
	_pause_btn.offset_top = 24
	_pause_btn.offset_bottom = 120
	_pause_btn.pressed.connect(func() -> void: pause_pressed.emit())
	add_child(_pause_btn)
	_msg_label = _free_label(48)
	_msg_label.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_msg_label.offset_top = 150
	_msg_label.offset_left = -400
	_msg_label.offset_right = 400
	_msg_label.offset_bottom = 230
	_combo_label = _free_label(40)
	_combo_label.size = Vector2(300, 60)
	_panel = PanelContainer.new()
	_panel.set_anchors_preset(Control.PRESET_CENTER)
	_panel.offset_left = -330
	_panel.offset_right = 330
	_panel.offset_top = -260
	_panel.offset_bottom = 260
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("#24374d")
	sb.set_corner_radius_all(36)
	sb.set_content_margin_all(36)
	_panel.add_theme_stylebox_override("panel", sb)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 24)
	_panel.add_child(vb)
	_panel_title = Label.new()
	_panel_title.add_theme_font_size_override("font_size", 56)
	_panel_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(_panel_title)
	_panel_body = Label.new()
	_panel_body.add_theme_font_size_override("font_size", 36)
	_panel_body.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_panel_body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(_panel_body)
	_btn_row = HBoxContainer.new()
	_btn_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_btn_row.add_theme_constant_override("separation", 20)
	vb.add_child(_btn_row)
	add_child(_panel)
	_panel.visible = false


func _pill(pos: Vector2, size: Vector2) -> Label:
	var pc := PanelContainer.new()
	pc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pc.position = pos
	pc.custom_minimum_size = size
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("#24374d")
	sb.set_corner_radius_all(36)
	sb.set_content_margin_all(12)
	pc.add_theme_stylebox_override("panel", sb)
	var l := Label.new()
	l.add_theme_font_size_override("font_size", 36)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pc.add_child(l)
	add_child(pc)
	return l


func _free_label(font_size: int) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_outline_color", Color("#24374d"))
	l.add_theme_constant_override("outline_size", 12)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.visible = false
	add_child(l)
	return l


func _process(delta: float) -> void:
	if _msg_time > 0.0:
		_msg_time -= delta
		_msg_label.visible = _msg_time > 0.0
	if _combo_time > 0.0:
		_combo_time -= delta
		_combo_label.visible = _combo_time > 0.0


func setup(level_id: int, _goal_type: String, goal_required: int, shots: int) -> void:
	_level_label.text = "LEVEL %02d" % level_id
	set_goal_progress(0, goal_required)
	set_shots(shots)
	_panel.visible = false


func set_goal_progress(current: int, required: int) -> void:
	_goal_label.text = "%d / %d" % [mini(current, required), required]


func set_shots(remaining: int) -> void:
	_shots = remaining
	_shots_label.text = "%s  %d" % [_ball_mark, remaining]


## Level-granted special ball for the next shot: H(eavy) / B(urst) / J(ump = bounce) instead of "o".
func set_next_ball(variant: String, granted: bool) -> void:
	_ball_mark = str({"heavy": "H", "burst": "B", "bounce": "J"}.get(variant, "o")) if granted else "o"
	set_shots(_shots)


func set_aiming(_active: bool) -> void:
	pass


func show_combo(count: int, screen_pos: Vector2) -> void:
	_combo_label.text = "Combo x%d" % count
	_combo_label.position = screen_pos - Vector2(150, 80)
	_combo_time = 0.8
	_combo_label.visible = true


func show_message(key: String) -> void:
	_msg_label.text = tr(key)
	_msg_time = 1.2
	_msg_label.visible = true


func set_boosters(_counts: Dictionary, _selected: String) -> void:
	pass


func _set_buttons(defs: Array) -> void:
	for c in _btn_row.get_children():
		c.queue_free()
	for d: Array in defs:
		var b := Button.new()
		b.text = str(d[0])
		b.add_theme_font_size_override("font_size", 36)
		b.custom_minimum_size = Vector2(170, 96)
		var sig: Signal = d[1]
		b.pressed.connect(func() -> void: sig.emit())
		_btn_row.add_child(b)


func show_pause(p_visible: bool) -> void:
	_panel.visible = p_visible
	_pause_btn.visible = not p_visible
	if p_visible:
		_panel_title.text = "Pause"
		_panel_body.text = ""
		_set_buttons([["Resume", resume_pressed], ["Retry", retry_pressed], ["Map", map_pressed]])


func show_victory(result: Dictionary) -> void:
	_panel.visible = true
	_pause_btn.visible = false
	_panel_title.text = "Victory"
	var coins: Dictionary = result.get("coins", {})
	_panel_body.text = "Stars: %d / 3\nShots: %d\nCoins: +%d" % [int(result.get("stars", 0)), int(result.get("shots_used", 0)), int(coins.get("total", 0))]
	_set_buttons([["Next", next_pressed], ["Retry", retry_pressed], ["Map", map_pressed]])


func show_defeat(_level_id: int, goal_current: int, goal_required: int) -> void:
	_panel.visible = true
	_pause_btn.visible = false
	_panel_title.text = "Out of shots"
	_panel_body.text = "%d / %d" % [goal_current, goal_required]
	_set_buttons([["Retry", retry_pressed], ["Map", map_pressed]])
