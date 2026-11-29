extends Control
## Main scene: a short splash, then the world map (scenes/menu/MainMenu.tscn) through the Router.
## Fallback when the map scene is missing: straight into the newest authored unlocked level.

const MIN_SPLASH_SECONDS := 0.9
const MAP_SCENE := "res://scenes/menu/MainMenu.tscn"

var _started: bool = false

func _ready() -> void:
	UIKit.full_rect(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sky := ColorRect.new()
	sky.color = Color("40B6D9")
	UIKit.full_rect(sky)
	sky.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(sky)
	var band := ColorRect.new()
	band.color = Color("F5E8D3")
	band.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	band.anchor_top = 0.72
	band.offset_top = 0.0
	band.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(band)
	var center := CenterContainer.new()
	UIKit.full_rect(center)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	var box := UIKit.vbox(8)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	center.add_child(box)
	var title := UIKit.label("Snack\nSmash", 190, UIKit.WHITE, 26)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_constant_override("line_spacing", -70)
	box.add_child(title)
	var sub := UIKit.label("Boardwalk", 64, UIKit.YELLOW, 14)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(sub)
	_start.call_deferred()

func _start() -> void:
	if _started:
		return
	_started = true
	await get_tree().create_timer(MIN_SPLASH_SECONDS).timeout
	# Settings and Profile are autoloads that load synchronously in _ready; wait defensively anyway.
	var profile := get_node_or_null("/root/Profile")
	var guard := 0
	while profile != null and profile.has_method("get_load_status") and str(profile.call("get_load_status")) == "" and guard < 120:
		guard += 1
		await get_tree().process_frame
	var router := get_node_or_null("/root/Router")
	if router == null:
		push_error("Bootstrap: Router autoload missing")
		return
	if ResourceLoader.exists(MAP_SCENE):
		router.call("go_to_map")
		return
	var level := 1
	if profile != null and profile.has_method("get_highest_unlocked_level"):
		level = maxi(1, int(profile.call("get_highest_unlocked_level")))
	# Only levels that are authored can be played; fall back to the newest existing one.
	while level > 1 and not FileAccess.file_exists("res://data/levels/level_%02d.json" % level):
		level -= 1
	router.call("play_level", level)
