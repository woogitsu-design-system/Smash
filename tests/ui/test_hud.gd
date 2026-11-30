extends SceneTree
## Headless smoke test of scenes/ui/HUD.tscn: the whole contract API can be called, the pause card
## offers settings, the booster button opens the 3-slot picker and picking emits booster_selected.
## CI style: PASS/FAIL lines, quit(1) on failure.   tools/sandbox.sh ui run -s res://tests/ui/test_hud.gd

const HUD_SCENE := "res://scenes/ui/HUD.tscn"
const TMP_DIR := "user://ui_test_hud_tmp"

var _failures: int = 0
var _picked: Array[String] = []
var _events: Array[String] = []


func _check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failures += 1


func _initialize() -> void:
	var settings := root.get_node_or_null("Settings")
	var profile := root.get_node_or_null("Profile")
	if settings == null or profile == null or not ResourceLoader.exists(HUD_SCENE):
		print("FAIL HUD prerequisites missing")
		quit(1)
		return
	DirAccess.make_dir_recursive_absolute(TMP_DIR)
	profile.call("setup", TMP_DIR + "/save.json")
	settings.call("load_settings", TMP_DIR + "/settings.json")
	settings.call("set_value", "language", "en")
	var hud: Control = (load(HUD_SCENE) as PackedScene).instantiate()
	root.add_child(hud)
	await process_frame
	for sig: String in ["pause_pressed", "retry_pressed", "next_pressed", "map_pressed", "resume_pressed", "booster_selected"]:
		_check(hud.has_signal(sig), "HUD has signal %s" % sig)
	for method: String in ["setup", "set_goal_progress", "set_shots", "set_aiming", "show_combo", "show_pause",
			"show_victory", "show_defeat", "set_boosters", "show_message"]:
		_check(hud.has_method(method), "HUD has method %s" % method)
	_check(hud.mouse_filter == Control.MOUSE_FILTER_IGNORE, "HUD root lets aiming gestures through")
	hud.connect("booster_selected", func(id: String) -> void: _picked.append(id))
	hud.connect("pause_pressed", func() -> void: _events.append("pause"))
	hud.connect("resume_pressed", func() -> void: _events.append("resume"))

	hud.call("setup", 7, "remove_count", 12, 8)
	hud.call("set_goal_progress", 3, 12)
	hud.call("set_shots", 5)
	hud.call("set_aiming", true)
	hud.call("show_combo", 3, Vector2(300, 600))
	hud.call("show_message", "MEGA_SMASH")
	hud.call("set_aiming", false)
	await process_frame
	_check((hud.find_child("LevelPill", true, false) as Node).get_child(0).get("text") == "LEVEL 07", "level pill shows LEVEL 07")

	# level-granted special ball: the ammo pill swaps its ball icon (optional API, gameplay calls it guarded)
	_check(hud.has_method("set_next_ball"), "HUD has method set_next_ball")
	var ammo_icon := hud.find_child("AmmoIcon", true, false) as TextureRect
	var plain: Texture2D = ammo_icon.texture
	hud.call("set_next_ball", "heavy", true)
	_check(ammo_icon.texture != plain and str(hud.call("get_next_ball")) == "heavy", "ammo pill shows the granted heavy ball")
	hud.call("set_next_ball", "heavy", false)
	_check(ammo_icon.texture == plain, "a ball that is not granted keeps the normal ammo icon")
	hud.call("set_next_ball", "normal", false)
	_check(ammo_icon.texture == plain and str(hud.call("get_next_ball")) == "normal", "ammo pill is back to the normal ball")

	# boosters: hidden without stock, picker with three slots otherwise
	var button := hud.find_child("BoosterButton", true, false) as Button
	hud.call("set_boosters", {"heavy": 0, "burst": 0, "bounce": 0}, "")
	_check(not button.visible, "booster button is hidden when the player owns none")
	hud.call("set_boosters", {"heavy": 2, "burst": 1, "bounce": 0}, "")
	_check(button.visible, "booster button appears when boosters are owned")
	button.pressed.emit()
	await process_frame
	_check(bool(hud.call("is_booster_tray_open")), "booster button opens the picker")
	var slots := 0
	for id: String in ["heavy", "burst", "bounce"]:
		if hud.find_child("Slot_" + id, true, false) != null:
			slots += 1
	_check(slots == 3, "picker has 3 slots")
	(hud.find_child("Slot_bounce", true, false) as Button).pressed.emit()
	_check(_picked.is_empty(), "a booster that is not owned cannot be picked")
	(hud.find_child("Slot_heavy", true, false) as Button).pressed.emit()
	_check(_picked == (["heavy"] as Array[String]), "picking heavy emits booster_selected(\"heavy\")")
	_check(not bool(hud.call("is_booster_tray_open")), "picker closes after a choice")
	button.pressed.emit()
	(hud.find_child("Slot_heavy", true, false) as Button).pressed.emit()
	_check(_picked == (["heavy", ""] as Array[String]), "picking the selected booster again returns to the normal ball")

	# pause + settings
	(hud.find_child("PauseButton", true, false) as Button).pressed.emit()
	_check(_events == (["pause"] as Array[String]), "pause button emits pause_pressed")
	hud.call("show_pause", true)
	await process_frame
	var settings_button := hud.find_child("SettingsButton", true, false) as Button
	_check(settings_button != null, "pause card has a settings button")
	if settings_button != null:
		settings_button.pressed.emit()
		await process_frame
		_check(hud.find_child("SettingsPanel", true, false) != null, "settings panel opens from pause")
		var router := root.get_node("Router")
		router.call("handle_back")
		for i in 20:
			await process_frame
		_check(hud.find_child("SettingsPanel", true, false) == null, "back closes the settings panel first")
		router.call("handle_back")
		_check(_events == (["pause", "resume"] as Array[String]), "back on the pause card resumes")
	hud.call("show_pause", false)

	# result cards
	hud.call("show_victory", {"level_id": 10, "stars": 3, "shots_used": 5, "previous_best": 0, "first_clear": true,
		"coins": {"base": 100, "stars": 75, "milestone": 150, "total": 325}, "balance": 2025,
		"unlocked_level": 11, "next_level": 11, "chests_claimable": 1, "world_unlocked": ""})
	await process_frame
	_check(hud.find_child("Notice_chest", true, false) != null, "victory card announces a waiting star chest")
	hud.call("show_defeat", 7, 9, 12)
	await process_frame
	_check(true, "show_defeat runs")
	hud.queue_free()
	await process_frame
	for f: String in DirAccess.get_files_at(TMP_DIR):
		DirAccess.remove_absolute(TMP_DIR + "/" + f)
	DirAccess.remove_absolute(TMP_DIR)
	print("RESULT: %s" % ("ALL GREEN" if _failures == 0 else "RED"))
	quit(1 if _failures > 0 else 0)
