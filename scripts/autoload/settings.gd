extends Node
## STUB — owned by UI/Meta agent. Persistent player settings.
## Public API (keep stable):
signal changed(key: String, value: Variant)
var music_enabled: bool = true
var sfx_enabled: bool = true
var haptics_enabled: bool = true
var language: String = "pl"        ## "pl" | "en"
var fps_target: int = 60           ## 30 | 60
var left_handed: bool = false      ## mirrors HUD only, never the camera

func set_value(key: String, value: Variant) -> void:
	set(key, value)
	changed.emit(key, value)

func vibrate(duration_ms: int = 30) -> void:
	if haptics_enabled:
		Input.vibrate_handheld(duration_ms)
