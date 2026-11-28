class_name CoinPill
extends PanelContainer
## Navy pill with a gold coin and the player's balance. Follows Profile.coins_changed with a
## count-up + punch; `hold()` freezes the number while coins are still flying towards it.

var _icon: TextureRect
var _label: Label
var _shown: int = 0
var _held: bool = false
var _tween: Tween

func _init() -> void:
	add_theme_stylebox_override("panel", UIKit.style("navy", 44, 8).with_margins(26, 8))
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var row := UIKit.hbox(12)
	add_child(row)
	_icon = UIKit.icon_rect("coin", 70)
	row.add_child(_icon)
	_label = UIKit.label("0", 50)
	_label.custom_minimum_size = Vector2(96, 0)
	row.add_child(_label)

func _ready() -> void:
	_shown = Profile.get_coins()
	_label.text = UIKit.format_int(_shown)
	Profile.coins_changed.connect(_on_coins_changed)

func get_value_shown() -> int:
	return _shown

## Centre of the coin icon in global canvas coordinates (target for flying coins).
func coin_target() -> Vector2:
	return _icon.global_position + _icon.size * 0.5

## While held the label keeps the old value; `release()` counts up to the real balance.
func hold() -> void:
	_held = true

func release(duration: float = 0.6) -> void:
	_held = false
	_animate_to(Profile.get_coins(), duration)

func bump() -> void:
	UIKit.punch(_icon, 1.3, 0.2)

func _on_coins_changed(coins: int) -> void:
	if _held:
		return
	_animate_to(coins, 0.5)

func _animate_to(value: int, duration: float) -> void:
	if value == _shown:
		return
	if _tween != null:
		_tween.kill()
	_tween = UIKit.count_to(_label, _shown, value, duration)
	_shown = value
	UIKit.punch(self, 1.1, 0.3)
