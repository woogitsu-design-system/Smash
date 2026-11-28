class_name SettingsPanel
extends UIModal
## Settings popup used by the map and by the pause card: music, sound effects, vibration,
## language (PL / EN), frame rate (30 / 60) and the left-handed HUD layout. Every control writes
## straight to the Settings autoload (which validates, applies and saves).

const TOGGLES: Array[Array] = [
	["music_enabled", "SETTINGS_MUSIC", "music", "coral"],
	["sfx_enabled", "SETTINGS_SFX", "sfx", "orange"],
	["haptics_enabled", "SETTINGS_HAPTICS", "vibration", "yellow"],
]

var _toggles: Dictionary = {}            ## key -> ToggleSwitch
var _language: SegmentedControl
var _fps: SegmentedControl

func _init() -> void:
	super._init()
	name = "SettingsPanel"
	build("SETTINGS_TITLE", "teal", 900.0)
	body.add_theme_constant_override("separation", 16)
	for t: Array in TOGGLES:
		_add_toggle_row(t[0], t[1], t[2], t[3])
	_language = SegmentedControl.new().setup([["pl", "PL"], ["en", "EN"]], Settings.language, "teal")
	_language.name = "Language"
	_language.selected.connect(func(v: Variant) -> void: Settings.set_value("language", v))
	_add_row("SETTINGS_LANGUAGE", "language", "teal", _language)
	_fps = SegmentedControl.new().setup([[30, "30"], [60, "60"]], Settings.fps_target, "teal")
	_fps.name = "Fps"
	_fps.selected.connect(func(v: Variant) -> void: Settings.set_value("fps_target", v))
	_add_row("SETTINGS_FPS", "fps", "green", _fps)
	_add_toggle_row("left_handed", "SETTINGS_LEFT_HANDED", "hand", "navy")
	body.add_child(UIKit.spacer(Vector2(0, 4), false))
	add_button("BTN_OK", "green", close, "check", 54, Vector2(420, 124))
	Settings.changed.connect(_on_setting_changed)

func _add_toggle_row(key: String, label_key: String, icon_name: String, badge_kind: String) -> void:
	var sw := ToggleSwitch.new()
	sw.name = "Toggle_" + key
	sw.set_on(bool(Settings.get(key)))
	sw.switched.connect(func(on: bool) -> void: Settings.set_value(key, on))
	_toggles[key] = sw
	_add_row(label_key, icon_name, badge_kind, sw)

func _add_row(label_key: String, icon_name: String, badge_kind: String, control: Control) -> void:
	var row_panel := UIKit.panel("paper", 36, 8, 22, 12)
	row_panel.name = "Row_" + label_key
	var row := UIKit.hbox(22)
	row_panel.add_child(row)
	var badge := UIKit.panel(badge_kind, 30, 6, 14, 10)
	badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	badge.add_child(UIKit.icon_rect(icon_name, 58))
	row.add_child(badge)
	var l := UIKit.ink_label(label_key, 44, UIKit.INK, 700)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(260, 0)
	row.add_child(l)
	control.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(control)
	body.add_child(row_panel)

func _on_setting_changed(key: String, value: Variant) -> void:
	if _toggles.has(key):
		var sw: ToggleSwitch = _toggles[key]
		if sw.on != bool(value):
			sw.set_on(bool(value), true)
	elif key == "language":
		_language.set_value(value)
	elif key == "fps_target":
		_fps.set_value(value)

## For tests / the preview harness.
func get_toggle(key: String) -> ToggleSwitch:
	return _toggles.get(key)
