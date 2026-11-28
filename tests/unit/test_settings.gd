extends "res://tests/unit/unit_case.gd"
## Settings: defaults, validation, persistence (temp files; the autoload is not touched).

func _settings(path: String) -> Node:
	var s: Node = SettingsScript.new()
	s.load_settings(path)
	_nodes.append(s)
	return s

func test_defaults() -> void:
	var s := _settings(tmp_dir() + "/settings.json")
	eq(s.music_enabled, true, "music on")
	eq(s.sfx_enabled, true, "sfx on")
	eq(s.haptics_enabled, true, "haptics on")
	eq(s.fps_target, 60, "60 fps")
	eq(s.left_handed, false, "right-handed layout")
	check(s.language in ["pl", "en"], "language is pl or en (from OS locale)")
	eq(s.language, SettingsScript.default_language(), "language follows the OS locale")

func test_values_persist() -> void:
	var path := tmp_dir() + "/settings.json"
	var s := _settings(path)
	s.set_value("music_enabled", false)
	s.set_value("language", "en")
	s.set_value("fps_target", 30)
	s.set_value("left_handed", true)
	var saved_fps := Engine.max_fps
	var t := _settings(path)
	eq(t.music_enabled, false, "music")
	eq(t.language, "en", "language")
	eq(t.fps_target, 30, "fps")
	eq(t.left_handed, true, "left handed")
	eq(t.sfx_enabled, true, "untouched value keeps default")
	eq(saved_fps, 30, "fps cap applied to the engine")
	Engine.max_fps = 0

func test_invalid_values_rejected() -> void:
	var s := _settings(tmp_dir() + "/settings.json")
	s.set_value("language", "en")
	s.set_value("language", "de")
	eq(s.language, "en", "unsupported language ignored")
	s.set_value("fps_target", 144)
	eq(s.fps_target, 60, "unsupported fps ignored")
	s.set_value("no_such_key", 1)
	check(true, "unknown key does not crash")
	Engine.max_fps = 0

func test_changed_signal() -> void:
	var s := _settings(tmp_dir() + "/settings.json")
	var seen: Array = []
	s.changed.connect(func(key: String, value: Variant) -> void: seen.append([key, value]))
	s.set_value("sfx_enabled", false)
	s.set_value("sfx_enabled", false)      # no change → no second signal
	s.toggle("haptics_enabled")
	eq(seen, [["sfx_enabled", false], ["haptics_enabled", false]], "signals")

func test_corrupt_settings_fall_back_to_defaults() -> void:
	var path := tmp_dir() + "/settings.json"
	write_text(path, "{{{ nope")
	var s := _settings(path)
	eq(s.fps_target, 60, "defaults used")
	write_text(path, JSON.stringify({"fps_target": "fast", "language": 7, "music_enabled": false}))
	var t := _settings(path)
	eq(t.fps_target, 60, "bad fps ignored")
	eq(t.music_enabled, false, "good value still read")

func test_legacy_settings_import() -> void:
	var path := tmp_dir() + "/settings.json"
	var s := _settings(path)
	s.import_legacy({"music": false, "sfx": true, "haptics": false, "language": "en"})
	eq(s.music_enabled, false, "music from v1 save")
	eq(s.haptics_enabled, false, "haptics from v1 save")
	eq(s.language, "en", "language from v1 save")
	s.import_legacy({"music": true})
	eq(s.music_enabled, false, "legacy import only happens when no settings file exists")
	TranslationServer.set_locale("en")
