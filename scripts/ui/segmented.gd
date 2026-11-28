class_name SegmentedControl
extends PanelContainer
## Two-or-more option selector ("PL | EN", "30 | 60") in a dark slot; the chosen option is a raised
## teal key, the others sit flat.

signal selected(value: Variant)

var _values: Array = []
var _buttons: Array[ChunkyButton] = []
var _current: Variant = null
var _active_kind: String = "teal"

func _init() -> void:
	add_theme_stylebox_override("panel", UIKit.style("slot", 34, 0).with_margins(8, 8))
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var row := UIKit.hbox(6)
	row.name = "Row"
	add_child(row)

## options: Array of [value, text]
func setup(options: Array, current: Variant, active_kind: String = "teal", font_size: int = 42,
		cell: Vector2 = Vector2(128, 100)) -> SegmentedControl:
	_active_kind = active_kind
	var row: HBoxContainer = get_node("Row")
	for o: Array in options:
		var b := ChunkyButton.new()
		b.corner_radius = 26
		b.lip = 8
		b.setup(str(o[1]), "navy", "", font_size, cell)
		b.pressed.connect(_on_pressed.bind(o[0]))
		row.add_child(b)
		_values.append(o[0])
		_buttons.append(b)
	set_value(current)
	return self

func set_value(value: Variant) -> void:
	_current = value
	for i in _buttons.size():
		var active: bool = _values[i] == value
		var b := _buttons[i]
		if active:
			b.set_kind(_active_kind)
		else:
			_flat(b)

func get_value() -> Variant:
	return _current

func _flat(b: ChunkyButton) -> void:
	var s := StyleBoxEmpty.new()
	s.content_margin_left = 20
	s.content_margin_right = 20
	for n: String in ["normal", "hover", "pressed", "disabled"]:
		b.add_theme_stylebox_override(n, s)
	b.kind = "flat"

func _on_pressed(value: Variant) -> void:
	if value == _current:
		return
	set_value(value)
	selected.emit(value)
