extends Node
## Persistent player settings (autoload "Settings"). Stored in user://settings.json with the same
## atomic writer as the save. Applies locale and frame cap; other systems listen to `changed`.
## Public API (keep stable):
signal changed(key: String, value: Variant)

const DEFAULT_PATH := "user://settings.json"
const KEYS: Array[String] = ["music_enabled", "sfx_enabled", "haptics_enabled", "language", "fps_target", "left_handed"]
const LANGUAGES: Array[String] = ["pl", "en"]
const FPS_OPTIONS: Array[int] = [30, 60]

var music_enabled: bool = true
var sfx_enabled: bool = true
var haptics_enabled: bool = true
var language: String = "pl"        ## "pl" | "en"
var fps_target: int = 60           ## 30 | 60
var left_handed: bool = false      ## mirrors HUD only, never the camera

var _path: String = DEFAULT_PATH
var _persist_enabled: bool = true
var _loaded: bool = false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var env_path := OS.get_environment("SNACK_SETTINGS_PATH")
	load_settings(env_path if not env_path.is_empty() else DEFAULT_PATH)
	if OS.is_debug_build():
		# Screenshot / QA overrides; never written to disk.
		var lang := OS.get_environment("UI_LANG")
		var left := OS.get_environment("UI_LEFT")
		if LANGUAGES.has(lang) or not left.is_empty():
			_persist_enabled = false
			if LANGUAGES.has(lang):
				language = lang
			if not left.is_empty():
				left_handed = left == "1"
	Localization.register()
	_apply_all()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST:
		flush()

static func default_language() -> String:
	return "pl" if OS.get_locale_language() == "pl" else "en"

## Loads settings from `path` (missing/corrupt file → defaults, language from the OS locale).
func load_settings(path: String = DEFAULT_PATH) -> void:
	_path = path
	music_enabled = true
	sfx_enabled = true
	haptics_enabled = true
	language = default_language()
	fps_target = 60
	left_handed = false
	var res := JsonStore.read(path)
	if not res.ok:
		res = JsonStore.read(path + JsonStore.BAK_SUFFIX)
	if res.ok:
		_apply_dictionary(res.data)
	_loaded = true

func to_dictionary() -> Dictionary:
	return {"schema_version": 1, "music_enabled": music_enabled, "sfx_enabled": sfx_enabled,
		"haptics_enabled": haptics_enabled, "language": language, "fps_target": fps_target,
		"left_handed": left_handed}

func _apply_dictionary(d: Dictionary) -> void:
	for key: String in KEYS:
		if d.has(key):
			var v: Variant = _validated(key, d[key])
			if v != null:
				set(key, v)

## Returns the value coerced to the right type, or null when it is not acceptable.
func _validated(key: String, value: Variant) -> Variant:
	match key:
		"music_enabled", "sfx_enabled", "haptics_enabled", "left_handed":
			if typeof(value) in [TYPE_BOOL, TYPE_INT, TYPE_FLOAT]:
				return bool(value)
		"language":
			if typeof(value) == TYPE_STRING and LANGUAGES.has(value):
				return value
		"fps_target":
			if typeof(value) in [TYPE_INT, TYPE_FLOAT] and FPS_OPTIONS.has(int(value)):
				return int(value)
	return null

func set_value(key: String, value: Variant) -> void:
	if not KEYS.has(key):
		push_warning("Settings: unknown key '%s'" % key)
		return
	var v: Variant = _validated(key, value)
	if v == null:
		push_warning("Settings: invalid value for '%s': %s" % [key, str(value)])
		return
	if get(key) == v:
		return
	set(key, v)
	_apply(key)
	flush()
	changed.emit(key, v)

func toggle(key: String) -> void:
	if typeof(get(key)) == TYPE_BOOL:
		set_value(key, not bool(get(key)))

func flush() -> bool:
	if not _persist_enabled or not _loaded:
		return true
	return JsonStore.write_atomic(_path, to_dictionary(), true)

## Settings found in a schema-v1 save file; only used when no settings file exists yet.
func import_legacy(legacy: Dictionary) -> void:
	if FileAccess.file_exists(_path):
		return
	var mapped := {}
	for pair: Array in [["music", "music_enabled"], ["sfx", "sfx_enabled"], ["haptics", "haptics_enabled"],
			["language", "language"], ["fps", "fps_target"], ["left_handed", "left_handed"]]:
		if legacy.has(pair[0]):
			mapped[pair[1]] = legacy[pair[0]]
	_apply_dictionary(mapped)
	_apply_all()
	flush()
	for key: String in KEYS:
		changed.emit(key, get(key))

func _apply_all() -> void:
	for key: String in KEYS:
		_apply(key)

func _apply(key: String) -> void:
	match key:
		"language":
			TranslationServer.set_locale(language)
		"fps_target":
			Engine.max_fps = fps_target

func vibrate(duration_ms: int = 30) -> void:
	if haptics_enabled and duration_ms > 0 and OS.has_feature("mobile"):
		Input.vibrate_handheld(duration_ms)
