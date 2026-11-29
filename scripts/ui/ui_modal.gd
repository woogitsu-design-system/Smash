class_name UIModal
extends Control
## Modal popup: dimmed backdrop + cream card with a coloured title ribbon and an optional round
## close button. Blocks input underneath, works while the tree is paused, closes on Android back.
## Build content into `body` (a VBoxContainer inside the card) before or after `open()`.

signal closed

var card: PanelContainer
var body: VBoxContainer
var ribbon: PanelContainer
var title_label: Label
var close_button: ChunkyButton
var fx_layer: Control                     ## above the card, for coins / sparkles
var dismiss_on_backdrop: bool = true
var can_close: bool = true

var _dim: ColorRect
var _holder: Control
var _column: VBoxContainer
var _title_key: String = ""
var _closing: bool = false
var _card_width: float = 880.0

func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_STOP
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

## Creates the chrome. ribbon_kind: coral | teal | orange | green | navy.
func build(title_key: String, ribbon_kind: String = "coral", card_width: float = 880.0, with_close: bool = true) -> UIModal:
	_title_key = title_key
	_card_width = card_width
	_dim = ColorRect.new()
	_dim.color = UIKit.DIM
	_dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim.gui_input.connect(_on_dim_input)
	add_child(_dim)

	var center := CenterContainer.new()
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)

	_column = VBoxContainer.new()
	_column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_column.add_theme_constant_override("separation", -58)
	center.add_child(_column)
	_holder = _column

	ribbon = UIKit.panel(ribbon_kind, 44, 12, 56, 12)
	ribbon.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	ribbon.z_index = 1
	ribbon.custom_minimum_size = Vector2(minf(560.0, card_width - 200.0), 0)
	title_label = UIKit.label(title_key, 62)
	ribbon.add_child(title_label)
	_column.add_child(ribbon)

	var wrap := MarginContainer.new()
	wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_column.add_child(wrap)
	card = UIKit.panel("card", 60, 16, 44, 40)
	card.mouse_filter = Control.MOUSE_FILTER_STOP
	card.custom_minimum_size = Vector2(card_width, 0)
	(card.get_theme_stylebox("panel") as ChunkyStyle).content_margin_top = 92.0
	wrap.add_child(card)
	body = UIKit.vbox(22)
	body.alignment = BoxContainer.ALIGNMENT_CENTER
	card.add_child(body)

	if with_close:
		var anchor := Control.new()
		anchor.mouse_filter = Control.MOUSE_FILTER_IGNORE
		wrap.add_child(anchor)
		close_button = UIKit.icon_button("close", "coral", 112, 56)
		close_button.sfx = "back"
		close_button.lip = 8
		close_button.set_kind("coral")
		close_button.add_theme_constant_override("icon_max_width", 50)
		close_button.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		close_button.offset_left = -88.0
		close_button.offset_right = 24.0
		close_button.offset_top = -24.0
		close_button.offset_bottom = 88.0
		close_button.z_index = 2
		close_button.pressed.connect(close)
		anchor.add_child(close_button)

	fx_layer = Control.new()
	fx_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fx_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fx_layer)
	return self

func set_title(key: String) -> void:
	_title_key = key
	if title_label != null:
		title_label.text = key

## Adds the modal to `parent` (usually the screen root) and plays the pop-in.
func open(parent: Node) -> UIModal:
	parent.add_child(self)
	_dim.modulate.a = 0.0
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_property(_dim, "modulate:a", 1.0, 0.18)
	_pop_in.call_deferred()
	Router.push_back_handler(self, _on_back)
	return self

func _pop_in() -> void:
	if not is_instance_valid(_holder):
		return
	_holder.pivot_offset = _holder.size * 0.5
	_holder.scale = Vector2(0.72, 0.72)
	_holder.modulate.a = 0.0
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_property(_holder, "scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(_holder, "modulate:a", 1.0, 0.12)

func close() -> void:
	if _closing or not can_close:
		return
	_closing = true
	Router.pop_back_handler(self)
	_holder.pivot_offset = _holder.size * 0.5
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_property(_holder, "scale", Vector2(0.8, 0.8), 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.parallel().tween_property(_holder, "modulate:a", 0.0, 0.14)
	tw.parallel().tween_property(_dim, "modulate:a", 0.0, 0.16)
	tw.tween_callback(func() -> void:
		closed.emit()
		queue_free())

func is_closing() -> bool:
	return _closing

func _on_back() -> bool:
	if can_close:
		AudioService.play_ui("back")
		close()
	return true            # a modal always swallows the back press

func _on_dim_input(event: InputEvent) -> void:
	if not dismiss_on_backdrop:
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		close()

## Convenience: a wide action button for the card.
func add_button(text_key: String, kind: String, action: Callable, icon_name: String = "", font_size: int = 54,
		min_size: Vector2 = Vector2(520, 128)) -> ChunkyButton:
	var b := UIKit.button(text_key, kind, icon_name, font_size, min_size)
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b.pressed.connect(action)
	body.add_child(b)
	return b
