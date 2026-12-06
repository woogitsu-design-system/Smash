extends SceneTree
## Headless smoke + state test of the menu screens (no rendering needed):
##   map (MainMenu.tscn): campaign pages, node states for given saves, locked world,
##   Play CTA, star chest, daily reward, settings, quit dialog;
##   workshop (Workshop.tscn): real cannon on the stage, upgrades / boosters / skins transactions.
## CI style: prints PASS/FAIL lines, quit(1) on any failure, quit(0) otherwise.
##   tools/sandbox.sh ui run -s res://tests/ui/test_menus.gd
## NOTE: scripts that use autoload identifiers are loaded at run time (never referenced by class
## name here) because a `-s` script is compiled before the autoloads are registered.

const MAP_SCENE := "res://scenes/menu/MainMenu.tscn"
const WORKSHOP_SCENE := "res://scenes/menu/Workshop.tscn"
const CANNON_SCENE := "res://scenes/cannon/Cannon.tscn"
const TMP_DIR := "user://ui_test_tmp"
# LevelNode.State
const LOCKED := 0
const SOON := 1
const OPEN := 2
const CURRENT := 3
const DONE := 4

var _failures: int = 0
var _checks: int = 0
var profile: Node
var settings: Node
var router: Node


func _check(ok: bool, what: String) -> void:
	_checks += 1
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failures += 1


func _eq(actual: Variant, expected: Variant, what: String) -> void:
	_check(actual == expected, "%s (got %s, expected %s)" % [what, str(actual), str(expected)])


func _mouse(pos: Vector2, pressed: bool) -> void:
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = pressed
	ev.position = pos
	ev.global_position = pos
	root.push_input(ev, true)


func _motion(pos: Vector2, relative: Vector2) -> void:
	var ev := InputEventMouseMotion.new()
	ev.position = pos
	ev.global_position = pos
	ev.relative = relative
	ev.button_mask = MOUSE_BUTTON_MASK_LEFT
	root.push_input(ev, true)


func _frames(n: int = 3) -> void:
	for i in n:
		await process_frame


static func _levels(stars: Array) -> Dictionary:
	var out := {}
	for i in stars.size():
		out[str(i + 1)] = {"best_stars": int(stars[i]), "completed": true, "best_shots": 2}
	return out


func _reset_save(state: Dictionary) -> void:
	# start from a clean default save every time (debug_set_state merges into the current one)
	var base := {"coins": 250, "highest_unlocked_level": 1, "levels": {}, "upgrades": {"power": 0, "ammo": 0},
		"inventory": {"boosters": {}, "skins": ["default"]}, "equipped_skin": "default", "chests_claimed": 0,
		"daily": {"last_claim_day": -1, "streak": 0, "max_seen_day": -1}, "attempts": []}
	for key: String in state:
		base[key] = state[key]
	profile.call("debug_set_state", base)


func _states(page: Object) -> Array[int]:
	var out: Array[int] = []
	for n: Object in page.get("nodes"):
		out.append(int(n.get("state")))
	return out


func _find_modal(screen: Node, node_name: String) -> Node:
	for c: Node in screen.get_children():
		if str(c.name) == node_name and not c.is_queued_for_deletion():
			return c
	return null


func _close_modals(screen: Node) -> void:
	for c: Node in screen.get_children():
		if c.has_method("is_closing") and c.has_signal("closed"):
			c.queue_free()
	await _frames(2)


func _initialize() -> void:
	profile = root.get_node_or_null("Profile")
	settings = root.get_node_or_null("Settings")
	router = root.get_node_or_null("Router")
	_check(profile != null and settings != null and router != null, "autoloads Profile / Settings / Router are present")
	if profile == null or settings == null or router == null:
		quit(1)
		return
	for path: String in [MAP_SCENE, WORKSHOP_SCENE]:
		if not ResourceLoader.exists(path):
			print("FAIL %s is missing" % path)
			quit(1)
			return
	# never touch the real save / settings
	DirAccess.make_dir_recursive_absolute(TMP_DIR)
	profile.call("setup", TMP_DIR + "/save.json")
	settings.call("load_settings", TMP_DIR + "/settings.json")
	settings.call("set_value", "language", "en")
	await _test_map()
	await _test_workshop()
	for f: String in DirAccess.get_files_at(TMP_DIR):
		DirAccess.remove_absolute(TMP_DIR + "/" + f)
	DirAccess.remove_absolute(TMP_DIR)
	print("")
	print("menu tests: %d checks, %d failed" % [_checks, _failures])
	print("RESULT: %s" % ("ALL GREEN" if _failures == 0 else "RED"))
	quit(1 if _failures > 0 else 0)


# ---- map -------------------------------------------------------------------------------------
func _open_map(with_3d: bool) -> Node:
	var menu_script: GDScript = load("res://scripts/ui/main_menu.gd")
	menu_script.set("use_3d_backdrop", with_3d)
	menu_script.set("auto_daily_popup", false)            # the test opens the popup itself
	var map: Node = (load(MAP_SCENE) as PackedScene).instantiate()
	root.add_child(map)
	await _frames(4)
	return map


func _test_map() -> void:
	var page_script: GDScript = load("res://scripts/ui/map_page.gd")

	# --- A: fresh save, pretend all 60 levels are authored -------------------------------------
	page_script.set("debug_levels_exist_until", 60)
	_reset_save({})
	var map := await _open_map(false)
	var pages: Array = map.get("pages")
	var worlds: Array = profile.call("get_worlds")
	_check(worlds.size() >= 3 and pages.size() == worlds.size(), "map has one page per playable world (%d)" % pages.size())
	var ids: Array[String] = []
	for i in mini(pages.size(), worlds.size()):
		var p: Object = pages[i]
		ids.append(str(p.get("world_id")))
		var levels: Array = worlds[i].levels
		_eq((p.get("nodes") as Array).size(), int(levels[1]) - int(levels[0]) + 1,
			"level nodes cover the declared range of %s" % ids.back())
	_eq(ids.slice(0, 3), ["boardwalk", "harbor", "alpine"] as Array[String], "pages follow data/worlds.json")
	var bw: Object = pages[0]
	var st := _states(bw)
	_eq(st[0], CURRENT, "fresh save: level 1 is the current node")
	_eq(st.count(LOCKED), 19, "fresh save: levels 2-20 are locked")
	_eq(int(map.get("selected_level")), 1, "fresh save: Play targets level 1")
	_check(bool(map.call("is_selected_playable")), "fresh save: Play CTA is enabled")
	_eq(int(map.get("page_index")), 0, "map opens on the boardwalk page")
	_check(bool(pages[1].get("locked")) and bool(pages[2].get("locked")), "harbor and alpine pages are locked")
	var lock_card: Node = (pages[1] as Node).find_child("LockCard", true, false)
	_check(lock_card != null and (lock_card as Control).is_visible_in_tree(), "locked world shows the unlock card")
	_eq(_states(pages[1]).count(LOCKED), 20, "locked world: all 20 nodes locked")
	_check(not bool(map.call("has_3d_backdrop")), "3D backdrop can be switched off")
	var pill: Object = map.get("coin_pill")
	_eq(int(pill.call("get_value_shown")), 250, "coin pill shows the start balance")
	_check((map.find_child("ChestBadge", true, false) as Control).visible == false, "no chest badge without stars")
	# locked node tap does not change the selection
	map.call("_on_level_pressed", 9)
	_eq(int(map.get("selected_level")), 1, "tapping a locked level keeps the selection")
	map.call("go_to_page", 1, false)
	_eq(int(map.get("page_index")), 1, "can page to the next world")
	map.call("go_to_page", 20, false)
	_eq(int(map.get("page_index")), pages.size() - 1, "page index is clamped")
	map.queue_free()
	await _frames(2)

	# --- B: five levels done (3,2,1,3,3) = 12 stars -> one chest waiting -----------------------
	_reset_save({"coins": 1000, "highest_unlocked_level": 6, "levels": _levels([3, 2, 1, 3, 3])})
	map = await _open_map(false)
	pages = map.get("pages")
	bw = pages[0]
	st = _states(bw)
	_eq(st.slice(0, 5).count(DONE), 5, "levels 1-5 are done")
	_eq(st[5], CURRENT, "level 6 is current")
	_eq(st.count(LOCKED), 14, "levels 7-20 are locked")
	var stars: Array[int] = []
	for i in 5:
		stars.append(int((bw.get("nodes") as Array)[i].get("stars")))
	_eq(stars, [3, 2, 1, 3, 3] as Array[int], "nodes show the best stars")
	_eq(int(map.get("selected_level")), 6, "Play targets the current level")
	_eq(int(profile.call("get_claimable_chests")), 1, "12 stars = one chest waiting")
	_check((map.find_child("ChestBadge", true, false) as Control).visible, "chest badge is visible")
	_eq((map.find_child("WorldTitle", true, false) as Label).text, "Sunny Boardwalk", "world title is translated (en)")
	# selecting a finished level
	map.call("_on_level_pressed", 2)
	_eq(int(map.get("selected_level")), 2, "tapping a finished level selects it")
	_check(((bw as Node).find_child("Marker", true, false) as Control).visible, "ball marker is shown on the selection")

	# real pointer input: tap a medallion, then swipe to the next world and back
	var n3: Control = (bw.get("nodes") as Array)[2]
	var tap := n3.get_global_rect().get_center() - Vector2(0, 14)
	_mouse(tap, true)
	_mouse(tap, false)
	await _frames(2)
	_eq(int(map.get("selected_level")), 3, "a tap on medallion 3 selects level 3")
	var w := (map as Control).size.x
	var h := (map as Control).size.y
	_mouse(Vector2(w * 0.8, h * 0.5), true)
	for k in 8:
		_motion(Vector2(w * (0.8 - 0.08 * (k + 1)), h * 0.5), Vector2(-w * 0.08, 0))
	_mouse(Vector2(w * 0.16, h * 0.5), false)
	await _frames(2)
	_eq(int(map.get("page_index")), 1, "swiping left opens the next world page")
	_eq(int(map.get("selected_level")), 3, "a swipe never presses a level")
	map.call("go_to_page", 0, false)

	# star chest
	map.call("open_chest")
	await _frames(3)
	var chest := _find_modal(map, "ChestPopup")
	_check(chest != null, "chest popup opens")
	if chest != null:
		chest.call("open_chest")
		_eq(int(profile.call("get_coins")), 1075, "opening chest #1 pays 75 coins at once")
		_eq(int(profile.call("get_claimable_chests")), 0, "chest is consumed")
		chest.call("open_chest")
		_eq(int(profile.call("get_coins")), 1075, "a second tap cannot pay twice")
	await _close_modals(map)

	# daily reward
	_check(bool((profile.call("get_daily_reward_state") as Dictionary).get("claimable", false)), "daily reward is claimable")
	map.call("open_daily")
	await _frames(3)
	var daily := _find_modal(map, "DailyPopup")
	_check(daily != null, "daily popup opens")
	if daily != null:
		var tiles := 0
		for i in range(1, 8):
			if daily.find_child("Day%d" % i, true, false) != null:
				tiles += 1
		_eq(tiles, 7, "daily popup has 7 day tiles")
		_check(bool((daily.find_child("Day1", true, false) as Node).get_meta("today", false)), "day 1 is today's tile")
		daily.call("claim")
		_eq(int(profile.call("get_coins")), 1095, "day 1 pays 20 coins")
		_check(not bool((profile.call("get_daily_reward_state") as Dictionary).get("claimable", true)), "cannot claim twice a day")
		daily.call("claim")
		_eq(int(profile.call("get_coins")), 1095, "second claim pays nothing")
	await _close_modals(map)

	# settings
	map.call("open_settings")
	await _frames(3)
	var panel := _find_modal(map, "SettingsPanel")
	_check(panel != null, "settings panel opens from the map")
	if panel != null:
		var rows := 0
		for key: String in ["SETTINGS_MUSIC", "SETTINGS_SFX", "SETTINGS_HAPTICS", "SETTINGS_LANGUAGE", "SETTINGS_FPS", "SETTINGS_LEFT_HANDED"]:
			if panel.find_child("Row_" + key, true, false) != null:
				rows += 1
		_eq(rows, 6, "settings has 6 rows (music, sfx, haptics, language, fps, left-handed)")
		var music: BaseButton = panel.call("get_toggle", "music_enabled")
		var before: bool = settings.get("music_enabled")
		music.pressed.emit()
		_eq(bool(settings.get("music_enabled")), not before, "music switch writes Settings.music_enabled")
		var left: BaseButton = panel.call("get_toggle", "left_handed")
		left.pressed.emit()
		_eq(bool(settings.get("left_handed")), true, "left-handed switch writes Settings.left_handed")
		(panel.find_child("Language", true, false) as Object).call("_on_pressed", "pl")
		_eq(str(settings.get("language")), "pl", "language selector switches to Polish")
		await _frames(3)
		_eq((map.find_child("WorldTitle", true, false) as Label).text, "Słoneczne Molo", "map title follows the language")
		(panel.find_child("Fps", true, false) as Object).call("_on_pressed", 30)
		_eq(int(settings.get("fps_target")), 30, "frame-rate selector writes 30")
		settings.call("set_value", "language", "en")
		settings.call("set_value", "fps_target", 60)
		settings.call("set_value", "left_handed", false)
	await _close_modals(map)

	# back button -> quit dialog (where quitting is allowed)
	if bool(router.call("can_quit")):
		_check(bool(router.call("handle_back")), "back on the map is handled")
		await _frames(2)
		_check(_find_modal(map, "QuitDialog") != null, "back on the map asks before quitting")
		await _close_modals(map)
	map.queue_free()
	await _frames(2)

	# --- C: boardwalk finished -> harbor unlocked ----------------------------------------------
	var all: Array = []
	for i in 20:
		all.append(3)
	_reset_save({"coins": 9000, "highest_unlocked_level": 21, "levels": _levels(all), "chests_claimed": 6})
	map = await _open_map(false)
	pages = map.get("pages")
	_eq(_states(pages[0]).count(DONE), 20, "finished world: 20 done nodes")
	_check(not bool(pages[1].get("locked")), "harbor unlocks after the boardwalk")
	_eq(_states(pages[1])[0], CURRENT, "level 21 is current")
	_eq(int(map.get("page_index")), 1, "map opens on the world of the current level")
	_check(bool(pages[2].get("locked")), "alpine is still locked")
	map.queue_free()
	await _frames(2)

	# --- D: only authored levels are playable --------------------------------------------------
	page_script.set("debug_levels_exist_until", 0)
	var authored := 0
	for id in range(1, 21):
		if LevelLoader.level_exists(id):
			authored += 1
	_reset_save({})
	map = await _open_map(false)
	pages = map.get("pages")
	_eq(_states(pages[0]).count(SOON), 20 - authored, "levels without a level file are 'coming soon' (%d authored)" % authored)
	if not LevelLoader.level_exists(1):
		_check(not bool(map.call("is_selected_playable")), "Play CTA is disabled when level 1 is not authored")
	else:
		_check(bool(map.call("is_selected_playable")), "Play CTA is enabled for authored level 1")
	map.queue_free()
	await _frames(2)

	# --- E: 3D backdrop --------------------------------------------------------------------------
	var boardwalk := "res://scenes/world/boardwalk/Boardwalk.tscn"
	if ResourceLoader.exists(boardwalk):
		map = await _open_map(true)
		_check(bool(map.call("has_3d_backdrop")), "boardwalk page uses the real 3D Boardwalk.tscn as backdrop")
		_check(map.find_child("World", true, false) != null, "3D world is instanced under the map")
		map.queue_free()
		await _frames(2)
	else:
		print("SKIP 3D backdrop: %s missing" % boardwalk)
	page_script.set("debug_levels_exist_until", 0)

	# --- F: later campaign pages ---
	var progression_script: GDScript = load("res://scripts/meta/progression_service.gd")
	var real_progression: Variant = profile.get("progression")
	progression_script.set("include_unbuilt_worlds", true)
	profile.set("progression", progression_script.new(progression_script.call("load_worlds")))
	var campaign_end := LevelLoader.max_level_id()
	page_script.set("debug_levels_exist_until", campaign_end)
	var sixty: Array = []
	sixty.resize(60)
	sixty.fill(3)
	_reset_save({"highest_unlocked_level": 61, "levels": _levels(sixty)})
	map = await _open_map(false)
	pages = map.get("pages")
	_eq(pages.size(), 10, "ten campaign chapters give ten map pages")
	if pages.size() == 10:
		_eq(str(pages[3].get("world_id")), "candy_works", "page 4 is Candy Works")
		_eq(str(pages[4].get("world_id")), "rooftop_fair", "page 5 is Rooftop Fair")
		_eq((pages[3].get("nodes") as Array).size(), 20, "Candy Works page has 20 level nodes")
		_eq(int((pages[3].get("nodes") as Array)[0].get("level_id")), 61, "its first node is level 61")
		_check(not bool(pages[3].get("locked")), "Candy Works unlocks after the alpine world")
		_eq(_states(pages[3])[0], CURRENT, "level 61 is current")
		_check(bool(pages[4].get("locked")), "Rooftop Fair is still locked")
		_eq(int(map.get("page_index")), 3, "map opens on the Candy Works page")
		_eq((map.find_child("WorldTitle", true, false) as Label).text, "Candy Works", "new world title is translated (en)")
		map.call("go_to_page", 4, false)
		_eq(int(map.get("page_index")), 4, "can page to the fifth world")
		map.call("go_to_page", 5, false)
		_eq(int(map.get("page_index")), 5, "can page to Alpine Return")
		_eq(str(pages[5].get("world_id")), "alpine_return", "page 6 is Alpine Return")
		_eq(str(pages[5].get("backdrop").get("world_id")), "alpine", "Alpine Return borrows the drawn Alpine art")
		var return_nodes: Array = pages[5].get("nodes")
		_eq(return_nodes.size(), 20, "Alpine Return has nodes L101–L120")
		if not return_nodes.is_empty():
			_eq(int(return_nodes.back().get("level_id")), 120, "Alpine Return ends at L120")
		_check(bool(pages[5].get("locked")), "Alpine Return is locked before Rooftop Fair is complete")
		map.call("go_to_page", 6, false)
		_eq(int(map.get("page_index")), 6, "can page to Second Shift")
		_eq(str(pages[6].get("world_id")), "candy_works_return", "page 7 is Second Shift")
		_eq(str(pages[6].get("backdrop").get("world_id")), "candy_works", "Second Shift uses Candy Works map art")
		var second_shift_nodes: Array = pages[6].get("nodes")
		_eq(second_shift_nodes.size(), 20, "Second Shift still shows L121–L140")
		if not second_shift_nodes.is_empty():
			_eq(int(second_shift_nodes.back().get("level_id")), 140, "Second Shift still ends at L140")
		_check(bool(pages[6].get("locked")), "Second Shift stays locked before L120 is completed")
		map.call("go_to_page", 7, false)
		_eq(int(map.get("page_index")), 7, "can page to Alpine Trials")
		_eq(str(pages[7].get("world_id")), "alpine_trials", "page 8 is Alpine Trials")
		_eq(str(pages[7].get("backdrop").get("world_id")), "alpine", "Alpine Trials reuses the drawn Alpine art")
		var trial_nodes: Array = pages[7].get("nodes")
		_eq(trial_nodes.size(), 20, "Alpine Trials shows L141–L160")
		if not trial_nodes.is_empty():
			_eq(int(trial_nodes[0].get("level_id")), 141, "Alpine Trials starts at L141")
			_eq(int(trial_nodes.back().get("level_id")), 160, "Alpine Trials ends at L160")
		_check(bool(pages[7].get("locked")), "Alpine Trials requires Second Shift")
		map.call("go_to_page", 8, false)
		_eq(int(map.get("page_index")), 8, "can page to Boardwalk Alleys")
		_eq(str(pages[8].get("world_id")), "boardwalk_alleys", "page 9 is Boardwalk Alleys")
		_eq(str(pages[8].get("backdrop").get("world_id")), "boardwalk", "Boardwalk Alleys reuses the drawn Boardwalk art")
		var alley_nodes: Array = pages[8].get("nodes")
		_eq(alley_nodes.size(), 20, "Boardwalk Alleys shows L161–L180")
		if not alley_nodes.is_empty():
			_eq(int(alley_nodes[0].get("level_id")), 161, "Boardwalk Alleys starts at L161")
			_eq(int(alley_nodes.back().get("level_id")), 180, "Boardwalk Alleys ends at L180")
		_check(bool(pages[8].get("locked")), "Boardwalk Alleys requires Alpine Trials")
		map.call("go_to_page", 12, false)
		_eq(int(map.get("page_index")), 9, "paging clamps to Harbor Load Line")
		_eq(str(pages[9].get("world_id")), "harbor_load_line", "page 10 is Harbor Load Line")
		_eq(str(pages[9].get("backdrop").get("world_id")), "harbor", "Harbor Load Line reuses the drawn Harbor art")
		var load_line_nodes: Array = pages[9].get("nodes")
		_eq(load_line_nodes.size(), campaign_end - 180, "Harbor Load Line shows every published level")
		if not load_line_nodes.is_empty():
			_eq(int(load_line_nodes[0].get("level_id")), 181, "Harbor Load Line starts at L181")
			_eq(int(load_line_nodes.back().get("level_id")), campaign_end, "the current finale is on Harbor Load Line")
		_check(bool(pages[9].get("locked")), "Harbor Load Line requires Boardwalk Alleys")
	map.queue_free()
	await _frames(2)
	var hundred: Array = []
	hundred.resize(100)
	hundred.fill(3)
	_reset_save({"highest_unlocked_level": 100, "levels": _levels(hundred)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 5, "a save with L100 complete opens on Alpine Return")
	_eq(int(map.get("selected_level")), 101, "Play selects L101 after L100")
	_check(bool(map.call("is_selected_playable")), "L101 is playable from the map")
	_eq((map.find_child("WorldTitle", true, false) as Label).text, "Alpine Return", "Alpine Return title is translated (en)")
	_check(bool(map.call("has_3d_backdrop")), "Alpine Return loads the real Alpine scene as its backdrop")
	map.queue_free()
	await _frames(2)
	progression_script.set("include_unbuilt_worlds", false)
	profile.set("progression", real_progression)
	page_script.set("debug_levels_exist_until", 0)
	var hundred_twenty: Array = []
	hundred_twenty.resize(120)
	hundred_twenty.fill(3)
	_reset_save({"highest_unlocked_level": 120, "levels": _levels(hundred_twenty)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 6, "completed L120 save opens Second Shift")
	_eq(int(map.get("selected_level")), 121, "Play selects L121 after L120")
	_check(bool(map.call("is_selected_playable")), "L121 is playable from the map")
	_eq((map.find_child("WorldTitle", true, false) as Label).text, "Second Shift", "Second Shift title is translated (en)")
	var world_node: Node3D = map.get("_world_node")
	_check(is_instance_valid(world_node), "Second Shift loads a real backdrop")
	if is_instance_valid(world_node):
		_eq(world_node.scene_file_path, "res://scenes/world/candy_works/CandyWorks.tscn", "Second Shift uses the existing Candy Works scene")
	pages = map.get("pages")
	if pages.size() == 10:
		var second_shift_states := _states(pages[6])
		_check(second_shift_states.size() >= 2, "Second Shift has its opening levels")
		if second_shift_states.size() >= 2:
			_eq(second_shift_states[0], CURRENT, "L121 is current")
			_eq(second_shift_states[1], LOCKED, "L122 is still locked")
	map.queue_free()
	await _frames(2)
	var through_140: Array = []
	through_140.resize(140)
	through_140.fill(3)
	_reset_save({"highest_unlocked_level": 140, "levels": _levels(through_140)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 7, "completed L140 save opens Alpine Trials")
	_eq(int(map.get("selected_level")), 141, "Play selects L141 after L140")
	_check(bool(map.call("is_selected_playable")), "L141 is playable from the map")
	_eq((map.find_child("WorldTitle", true, false) as Label).text, "Alpine Trials", "Alpine Trials title is translated (en)")
	var alpine_scene := map.get("_world_node") as Node3D
	_check(is_instance_valid(alpine_scene), "Alpine Trials loads a real backdrop")
	if is_instance_valid(alpine_scene):
		_eq(alpine_scene.scene_file_path, "res://scenes/world/alpine/Alpine.tscn", "Alpine Trials uses the existing Alpine scene")
	pages = map.get("pages")
	if pages.size() == 10:
		var trial_states := _states(pages[7])
		_eq(trial_states.size(), 20, "Alpine Trials shows L141–L160")
		if trial_states.size() == 20:
			_eq(trial_states[0], CURRENT, "L141 is current")
			for state: int in trial_states.slice(1):
				_eq(state, LOCKED, "Alpine Trials successors are still locked")
	map.queue_free()
	await _frames(2)
	var through_145: Array = []
	through_145.resize(145)
	through_145.fill(3)
	_reset_save({"highest_unlocked_level": 145, "levels": _levels(through_145)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L145 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 146, "Play selects L146 after L145")
	_check(bool(map.call("is_selected_playable")), "L146 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var resumed_states := _states(pages[7])
		_eq(resumed_states.size(), 20, "the resumed Alpine Trials page shows twenty levels")
		if resumed_states.size() == 20:
			for state: int in resumed_states.slice(0, 5):
				_eq(state, DONE, "each completed Alpine Trials level retains its map state")
			_eq(resumed_states[5], CURRENT, "L146 is current")
			for state: int in resumed_states.slice(6):
				_eq(state, LOCKED, "L147–L160 still require their preceding wins")
	map.queue_free()
	await _frames(2)
	var through_150: Array = []
	through_150.resize(150)
	through_150.fill(3)
	_reset_save({"highest_unlocked_level": 150, "levels": _levels(through_150)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L150 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 151, "Play selects L151 after L150")
	_check(bool(map.call("is_selected_playable")), "L151 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_150_states := _states(pages[7])
		_eq(after_150_states.size(), 20, "the Alpine Trials page still shows twenty levels after L150")
		if after_150_states.size() == 20:
			for state: int in after_150_states.slice(0, 10):
				_eq(state, DONE, "L141–L150 keep their completed map state")
			_eq(after_150_states[10], CURRENT, "L151 is current")
			_eq(after_150_states[11], LOCKED, "L152 still requires a win on L151")
			_eq(after_150_states[12], LOCKED, "L153 still requires a win on L152")
			_eq(after_150_states[13], LOCKED, "L154 still requires a win on L153")
			_eq(after_150_states[14], LOCKED, "L155 still requires a win on L154")
			_eq(after_150_states[15], LOCKED, "L156 still requires a win on L155")
			_eq(after_150_states[16], LOCKED, "L157 still requires a win on L156")
			_eq(after_150_states[17], LOCKED, "L158 still requires a win on L157")
			_eq(after_150_states[18], LOCKED, "L159 still requires a win on L158")
			_eq(after_150_states[19], LOCKED, "L160 still requires a win on L159")
	map.queue_free()
	await _frames(2)
	var through_151: Array = []
	through_151.resize(151)
	through_151.fill(3)
	_reset_save({"highest_unlocked_level": 151, "levels": _levels(through_151)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L151 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 152, "Play selects L152 after L151")
	_check(bool(map.call("is_selected_playable")), "L152 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_151_states := _states(pages[7])
		_eq(after_151_states.size(), 20, "the Alpine Trials page shows twenty levels after L151")
		if after_151_states.size() == 20:
			for state: int in after_151_states.slice(0, 11):
				_eq(state, DONE, "L141–L151 keep their completed map state")
			_eq(after_151_states[11], CURRENT, "L152 is current")
			_eq(after_151_states[12], LOCKED, "L153 still requires a win on L152")
			_eq(after_151_states[13], LOCKED, "L154 still requires a win on L153")
			_eq(after_151_states[14], LOCKED, "L155 still requires a win on L154")
			_eq(after_151_states[15], LOCKED, "L156 still requires a win on L155")
			_eq(after_151_states[16], LOCKED, "L157 still requires a win on L156")
			_eq(after_151_states[17], LOCKED, "L158 still requires a win on L157")
			_eq(after_151_states[18], LOCKED, "L159 still requires a win on L158")
			_eq(after_151_states[19], LOCKED, "L160 still requires a win on L159")
	map.queue_free()
	await _frames(2)
	var through_152: Array = []
	through_152.resize(152)
	through_152.fill(3)
	_reset_save({"highest_unlocked_level": 152, "levels": _levels(through_152)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L152 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 153, "Play selects L153 after L152")
	_check(bool(map.call("is_selected_playable")), "L153 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_152_states := _states(pages[7])
		_eq(after_152_states.size(), 20, "the Alpine Trials page shows twenty levels after L152")
		if after_152_states.size() == 20:
			for state: int in after_152_states.slice(0, 12):
				_eq(state, DONE, "L141–L152 keep their completed map state")
			_eq(after_152_states[12], CURRENT, "L153 is current")
			_eq(after_152_states[13], LOCKED, "L154 still requires a win on L153")
			_eq(after_152_states[14], LOCKED, "L155 still requires a win on L154")
			_eq(after_152_states[15], LOCKED, "L156 still requires a win on L155")
			_eq(after_152_states[16], LOCKED, "L157 still requires a win on L156")
			_eq(after_152_states[17], LOCKED, "L158 still requires a win on L157")
			_eq(after_152_states[18], LOCKED, "L159 still requires a win on L158")
			_eq(after_152_states[19], LOCKED, "L160 still requires a win on L159")
	map.queue_free()
	await _frames(2)
	var through_153: Array = []
	through_153.resize(153)
	through_153.fill(3)
	_reset_save({"highest_unlocked_level": 153, "levels": _levels(through_153)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L153 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 154, "Play selects L154 after L153")
	_check(bool(map.call("is_selected_playable")), "L154 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_153_states := _states(pages[7])
		_eq(after_153_states.size(), 20, "the Alpine Trials page shows twenty levels after L153")
		if after_153_states.size() == 20:
			for state: int in after_153_states.slice(0, 13):
				_eq(state, DONE, "L141–L153 keep their completed map state")
			_eq(after_153_states[13], CURRENT, "L154 is current")
			_eq(after_153_states[14], LOCKED, "L155 still requires a win on L154")
			_eq(after_153_states[15], LOCKED, "L156 still requires a win on L155")
			_eq(after_153_states[16], LOCKED, "L157 still requires a win on L156")
			_eq(after_153_states[17], LOCKED, "L158 still requires a win on L157")
			_eq(after_153_states[18], LOCKED, "L159 still requires a win on L158")
			_eq(after_153_states[19], LOCKED, "L160 still requires a win on L159")
	map.queue_free()
	await _frames(2)
	var through_154: Array = []
	through_154.resize(154)
	through_154.fill(3)
	_reset_save({"highest_unlocked_level": 154, "levels": _levels(through_154)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L154 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 155, "Play selects L155 after L154")
	_check(bool(map.call("is_selected_playable")), "L155 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_154_states := _states(pages[7])
		_eq(after_154_states.size(), 20, "the Alpine Trials page shows twenty levels after L154")
		if after_154_states.size() == 20:
			for state: int in after_154_states.slice(0, 14):
				_eq(state, DONE, "L141–L154 keep their completed map state")
			_eq(after_154_states[14], CURRENT, "L155 is current")
			_eq(after_154_states[15], LOCKED, "L156 still requires a win on L155")
			_eq(after_154_states[16], LOCKED, "L157 still requires a win on L156")
			_eq(after_154_states[17], LOCKED, "L158 still requires a win on L157")
			_eq(after_154_states[18], LOCKED, "L159 still requires a win on L158")
			_eq(after_154_states[19], LOCKED, "L160 still requires a win on L159")
	map.queue_free()
	await _frames(2)
	var through_155: Array = []
	through_155.resize(155)
	through_155.fill(3)
	_reset_save({"highest_unlocked_level": 155, "levels": _levels(through_155)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L155 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 156, "Play selects L156 after L155")
	_check(bool(map.call("is_selected_playable")), "L156 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_155_states := _states(pages[7])
		_eq(after_155_states.size(), 20, "the Alpine Trials page shows twenty levels after L155")
		if after_155_states.size() == 20:
			for state: int in after_155_states.slice(0, 15):
				_eq(state, DONE, "L141–L155 keep their completed map state")
			_eq(after_155_states[15], CURRENT, "L156 is current")
			_eq(after_155_states[16], LOCKED, "L157 still requires a win on L156")
			_eq(after_155_states[17], LOCKED, "L158 still requires a win on L157")
			_eq(after_155_states[18], LOCKED, "L159 still requires a win on L158")
			_eq(after_155_states[19], LOCKED, "L160 still requires a win on L159")
	map.queue_free()
	await _frames(2)
	var through_156: Array = []
	through_156.resize(156)
	through_156.fill(3)
	_reset_save({"highest_unlocked_level": 156, "levels": _levels(through_156)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L156 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 157, "Play selects L157 after L156")
	_check(bool(map.call("is_selected_playable")), "L157 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_156_states := _states(pages[7])
		_eq(after_156_states.size(), 20, "the Alpine Trials page shows twenty levels after L156")
		if after_156_states.size() == 20:
			for state: int in after_156_states.slice(0, 16):
				_eq(state, DONE, "L141–L156 keep their completed map state")
			_eq(after_156_states[16], CURRENT, "L157 is current")
			_eq(after_156_states[17], LOCKED, "L158 still requires a win on L157")
			_eq(after_156_states[18], LOCKED, "L159 still requires a win on L158")
			_eq(after_156_states[19], LOCKED, "L160 still requires a win on L159")
	map.queue_free()
	await _frames(2)
	var through_157: Array = []
	through_157.resize(157)
	through_157.fill(3)
	_reset_save({"highest_unlocked_level": 157, "levels": _levels(through_157)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L157 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 158, "Play selects L158 after L157")
	_check(bool(map.call("is_selected_playable")), "L158 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_157_states := _states(pages[7])
		_eq(after_157_states.size(), 20, "the Alpine Trials page shows twenty levels after L157")
		if after_157_states.size() == 20:
			for state: int in after_157_states.slice(0, 17):
				_eq(state, DONE, "L141–L157 keep their completed map state")
			_eq(after_157_states[17], CURRENT, "L158 is current")
			_eq(after_157_states[18], LOCKED, "L159 still requires a win on L158")
			_eq(after_157_states[19], LOCKED, "L160 still requires a win on L159")
	map.queue_free()
	await _frames(2)
	var through_158: Array = []
	through_158.resize(158)
	through_158.fill(3)
	_reset_save({"highest_unlocked_level": 158, "levels": _levels(through_158)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L158 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 159, "Play selects L159 after L158")
	_check(bool(map.call("is_selected_playable")), "L159 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_158_states := _states(pages[7])
		_eq(after_158_states.size(), 20, "the Alpine Trials page shows twenty levels after L158")
		if after_158_states.size() == 20:
			for state: int in after_158_states.slice(0, 18):
				_eq(state, DONE, "L141–L158 keep their completed map state")
			_eq(after_158_states[18], CURRENT, "L159 is current")
			_eq(after_158_states[19], LOCKED, "L160 still requires a win on L159")
	map.queue_free()
	await _frames(2)
	var through_159: Array = []
	through_159.resize(159)
	through_159.fill(3)
	_reset_save({"highest_unlocked_level": 159, "levels": _levels(through_159)})
	map = await _open_map(false)
	_eq(int(map.get("page_index")), 7, "completed L159 save stays on Alpine Trials")
	_eq(int(map.get("selected_level")), 160, "Play selects L160 after L159")
	_check(bool(map.call("is_selected_playable")), "L160 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_159_states := _states(pages[7])
		_eq(after_159_states.size(), 20, "the Alpine Trials page shows twenty levels after L159")
		if after_159_states.size() == 20:
			for state: int in after_159_states.slice(0, 19):
				_eq(state, DONE, "L141–L159 keep their completed map state")
			_eq(after_159_states[19], CURRENT, "L160 is current")
	map.queue_free()
	await _frames(2)
	var through_160: Array = []
	through_160.resize(160)
	through_160.fill(3)
	_reset_save({"highest_unlocked_level": 160, "levels": _levels(through_160)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L160 save opens Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 161, "Play selects L161 after L160")
	_check(bool(map.call("is_selected_playable")), "L161 is playable from the map")
	_eq((map.find_child("WorldTitle", true, false) as Label).text, "Boardwalk Alleys", "Boardwalk Alleys title is translated (en)")
	var boardwalk_scene := map.get("_world_node") as Node3D
	_check(is_instance_valid(boardwalk_scene), "Boardwalk Alleys loads a real backdrop")
	if is_instance_valid(boardwalk_scene):
		_eq(boardwalk_scene.scene_file_path, "res://scenes/world/boardwalk/Boardwalk.tscn", "Boardwalk Alleys uses the existing Boardwalk scene")
	pages = map.get("pages")
	if pages.size() == 10:
		var trials_done := _states(pages[7])
		_eq(trials_done.size(), 20, "Alpine Trials still shows twenty levels after L160")
		if trials_done.size() == 20:
			for state: int in trials_done:
				_eq(state, DONE, "every Alpine Trials level keeps its completed map state")
		var alley_states := _states(pages[8])
		_eq(alley_states.size(), 20, "Boardwalk Alleys shows its published nodes")
		if not alley_states.is_empty():
			_eq(alley_states[0], CURRENT, "L161 is current")
			for state: int in alley_states.slice(1):
				_eq(state, LOCKED, "Boardwalk Alleys successors are still locked")
	map.queue_free()
	await _frames(2)
	var through_161: Array = []
	through_161.resize(161)
	through_161.fill(3)
	_reset_save({"highest_unlocked_level": 161, "levels": _levels(through_161)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L161 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 162, "Play selects L162 after L161")
	_check(bool(map.call("is_selected_playable")), "L162 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_161_states := _states(pages[8])
		_eq(after_161_states.size(), 20, "Boardwalk Alleys shows its published nodes after L161")
		if after_161_states.size() >= 2:
			_eq(after_161_states[0], DONE, "L161 keeps its completed map state")
			_eq(after_161_states[1], CURRENT, "L162 is current")
			for state: int in after_161_states.slice(2):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked")
	map.queue_free()
	await _frames(2)
	var through_162: Array = []
	through_162.resize(162)
	through_162.fill(3)
	_reset_save({"highest_unlocked_level": 162, "levels": _levels(through_162)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L162 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 163, "Play selects L163 after L162")
	_check(bool(map.call("is_selected_playable")), "L163 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_162_states := _states(pages[8])
		_eq(after_162_states.size(), 20, "Boardwalk Alleys shows its published nodes after L162")
		if after_162_states.size() >= 3:
			_eq(after_162_states[0], DONE, "L161 keeps its completed map state after L162")
			_eq(after_162_states[1], DONE, "L162 keeps its completed map state")
			_eq(after_162_states[2], CURRENT, "L163 is current")
			for state: int in after_162_states.slice(3):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L162")
	map.queue_free()
	await _frames(2)
	var through_163: Array = []
	through_163.resize(163)
	through_163.fill(3)
	_reset_save({"highest_unlocked_level": 163, "levels": _levels(through_163)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L163 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 164, "Play selects L164 after L163")
	_check(bool(map.call("is_selected_playable")), "L164 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_163_states := _states(pages[8])
		_eq(after_163_states.size(), 20, "Boardwalk Alleys shows its published nodes after L163")
		if after_163_states.size() >= 4:
			_eq(after_163_states[0], DONE, "L161 keeps its completed map state after L163")
			_eq(after_163_states[1], DONE, "L162 keeps its completed map state after L163")
			_eq(after_163_states[2], DONE, "L163 keeps its completed map state")
			_eq(after_163_states[3], CURRENT, "L164 is current")
			for state: int in after_163_states.slice(4):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L163")
	map.queue_free()
	await _frames(2)
	var through_164: Array = []
	through_164.resize(164)
	through_164.fill(3)
	_reset_save({"highest_unlocked_level": 164, "levels": _levels(through_164)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L164 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 165, "Play selects L165 after L164")
	_check(bool(map.call("is_selected_playable")), "L165 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_164_states := _states(pages[8])
		_eq(after_164_states.size(), 20, "Boardwalk Alleys shows its published nodes after L164")
		if after_164_states.size() >= 5:
			_eq(after_164_states[0], DONE, "L161 keeps its completed map state after L164")
			_eq(after_164_states[1], DONE, "L162 keeps its completed map state after L164")
			_eq(after_164_states[2], DONE, "L163 keeps its completed map state after L164")
			_eq(after_164_states[3], DONE, "L164 keeps its completed map state")
			_eq(after_164_states[4], CURRENT, "L165 is current")
			for state: int in after_164_states.slice(5):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L164")
	map.queue_free()
	await _frames(2)
	var through_165: Array = []
	through_165.resize(165)
	through_165.fill(3)
	_reset_save({"highest_unlocked_level": 165, "levels": _levels(through_165)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L165 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 166, "Play selects L166 after L165")
	_check(bool(map.call("is_selected_playable")), "L166 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_165_states := _states(pages[8])
		_eq(after_165_states.size(), 20, "Boardwalk Alleys shows its published nodes after L165")
		if after_165_states.size() >= 6:
			_eq(after_165_states[0], DONE, "L161 keeps its completed map state after L165")
			_eq(after_165_states[1], DONE, "L162 keeps its completed map state after L165")
			_eq(after_165_states[2], DONE, "L163 keeps its completed map state after L165")
			_eq(after_165_states[3], DONE, "L164 keeps its completed map state after L165")
			_eq(after_165_states[4], DONE, "L165 keeps its completed map state")
			_eq(after_165_states[5], CURRENT, "L166 is current")
			for state: int in after_165_states.slice(6):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L165")
	map.queue_free()
	await _frames(2)
	var through_166: Array = []
	through_166.resize(166)
	through_166.fill(3)
	_reset_save({"highest_unlocked_level": 166, "levels": _levels(through_166)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L166 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 167, "Play selects L167 after L166")
	_check(bool(map.call("is_selected_playable")), "L167 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_166_states := _states(pages[8])
		_eq(after_166_states.size(), 20, "Boardwalk Alleys shows its published nodes after L166")
		if after_166_states.size() >= 7:
			_eq(after_166_states[0], DONE, "L161 keeps its completed map state after L166")
			_eq(after_166_states[1], DONE, "L162 keeps its completed map state after L166")
			_eq(after_166_states[2], DONE, "L163 keeps its completed map state after L166")
			_eq(after_166_states[3], DONE, "L164 keeps its completed map state after L166")
			_eq(after_166_states[4], DONE, "L165 keeps its completed map state after L166")
			_eq(after_166_states[5], DONE, "L166 keeps its completed map state")
			_eq(after_166_states[6], CURRENT, "L167 is current")
			for state: int in after_166_states.slice(7):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L166")
	map.queue_free()
	await _frames(2)
	var through_167: Array = []
	through_167.resize(167)
	through_167.fill(3)
	_reset_save({"highest_unlocked_level": 167, "levels": _levels(through_167)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L167 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 168, "Play selects L168 after L167")
	_check(bool(map.call("is_selected_playable")), "L168 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_167_states := _states(pages[8])
		_eq(after_167_states.size(), 20, "Boardwalk Alleys shows its published nodes after L167")
		if after_167_states.size() >= 8:
			_eq(after_167_states[0], DONE, "L161 keeps its completed map state after L167")
			_eq(after_167_states[1], DONE, "L162 keeps its completed map state after L167")
			_eq(after_167_states[2], DONE, "L163 keeps its completed map state after L167")
			_eq(after_167_states[3], DONE, "L164 keeps its completed map state after L167")
			_eq(after_167_states[4], DONE, "L165 keeps its completed map state after L167")
			_eq(after_167_states[5], DONE, "L166 keeps its completed map state after L167")
			_eq(after_167_states[6], DONE, "L167 keeps its completed map state")
			_eq(after_167_states[7], CURRENT, "L168 is current")
			for state: int in after_167_states.slice(8):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L167")
	map.queue_free()
	await _frames(2)
	var through_168: Array = []
	through_168.resize(168)
	through_168.fill(3)
	_reset_save({"highest_unlocked_level": 168, "levels": _levels(through_168)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L168 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 169, "Play selects L169 after L168")
	_check(bool(map.call("is_selected_playable")), "L169 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_168_states := _states(pages[8])
		_eq(after_168_states.size(), 20, "Boardwalk Alleys shows its published nodes after L168")
		if after_168_states.size() >= 9:
			_eq(after_168_states[0], DONE, "L161 keeps its completed map state after L168")
			_eq(after_168_states[1], DONE, "L162 keeps its completed map state after L168")
			_eq(after_168_states[2], DONE, "L163 keeps its completed map state after L168")
			_eq(after_168_states[3], DONE, "L164 keeps its completed map state after L168")
			_eq(after_168_states[4], DONE, "L165 keeps its completed map state after L168")
			_eq(after_168_states[5], DONE, "L166 keeps its completed map state after L168")
			_eq(after_168_states[6], DONE, "L167 keeps its completed map state after L168")
			_eq(after_168_states[7], DONE, "L168 keeps its completed map state")
			_eq(after_168_states[8], CURRENT, "L169 is current")
			for state: int in after_168_states.slice(9):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L168")
	map.queue_free()
	await _frames(2)
	var through_169: Array = []
	through_169.resize(169)
	through_169.fill(3)
	_reset_save({"highest_unlocked_level": 169, "levels": _levels(through_169)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L169 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 170, "Play selects L170 after L169")
	_check(bool(map.call("is_selected_playable")), "L170 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_169_states := _states(pages[8])
		_eq(after_169_states.size(), 20, "Boardwalk Alleys shows its published nodes after L169")
		if after_169_states.size() >= 10:
			_eq(after_169_states[0], DONE, "L161 keeps its completed map state after L169")
			_eq(after_169_states[1], DONE, "L162 keeps its completed map state after L169")
			_eq(after_169_states[2], DONE, "L163 keeps its completed map state after L169")
			_eq(after_169_states[3], DONE, "L164 keeps its completed map state after L169")
			_eq(after_169_states[4], DONE, "L165 keeps its completed map state after L169")
			_eq(after_169_states[5], DONE, "L166 keeps its completed map state after L169")
			_eq(after_169_states[6], DONE, "L167 keeps its completed map state after L169")
			_eq(after_169_states[7], DONE, "L168 keeps its completed map state after L169")
			_eq(after_169_states[8], DONE, "L169 keeps its completed map state")
			_eq(after_169_states[9], CURRENT, "L170 is current")
			for state: int in after_169_states.slice(10):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L169")
	map.queue_free()
	await _frames(2)
	var through_170: Array = []
	through_170.resize(170)
	through_170.fill(3)
	_reset_save({"highest_unlocked_level": 170, "levels": _levels(through_170)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L170 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 171, "Play selects L171 after L170")
	_check(bool(map.call("is_selected_playable")), "L171 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_170_states := _states(pages[8])
		_eq(after_170_states.size(), 20, "Boardwalk Alleys shows its published nodes after L170")
		if after_170_states.size() >= 11:
			_eq(after_170_states[0], DONE, "L161 keeps its completed map state after L170")
			_eq(after_170_states[1], DONE, "L162 keeps its completed map state after L170")
			_eq(after_170_states[2], DONE, "L163 keeps its completed map state after L170")
			_eq(after_170_states[3], DONE, "L164 keeps its completed map state after L170")
			_eq(after_170_states[4], DONE, "L165 keeps its completed map state after L170")
			_eq(after_170_states[5], DONE, "L166 keeps its completed map state after L170")
			_eq(after_170_states[6], DONE, "L167 keeps its completed map state after L170")
			_eq(after_170_states[7], DONE, "L168 keeps its completed map state after L170")
			_eq(after_170_states[8], DONE, "L169 keeps its completed map state after L170")
			_eq(after_170_states[9], DONE, "L170 keeps its completed map state")
			_eq(after_170_states[10], CURRENT, "L171 is current")
			for state: int in after_170_states.slice(11):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L170")
	map.queue_free()
	await _frames(2)
	var through_171: Array = []
	through_171.resize(171)
	through_171.fill(3)
	_reset_save({"highest_unlocked_level": 171, "levels": _levels(through_171)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L171 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 172, "Play selects L172 after L171")
	_check(bool(map.call("is_selected_playable")), "L172 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_171_states := _states(pages[8])
		_eq(after_171_states.size(), 20, "Boardwalk Alleys shows its published nodes after L171")
		if after_171_states.size() >= 12:
			_eq(after_171_states[0], DONE, "L161 keeps its completed map state after L171")
			_eq(after_171_states[1], DONE, "L162 keeps its completed map state after L171")
			_eq(after_171_states[2], DONE, "L163 keeps its completed map state after L171")
			_eq(after_171_states[3], DONE, "L164 keeps its completed map state after L171")
			_eq(after_171_states[4], DONE, "L165 keeps its completed map state after L171")
			_eq(after_171_states[5], DONE, "L166 keeps its completed map state after L171")
			_eq(after_171_states[6], DONE, "L167 keeps its completed map state after L171")
			_eq(after_171_states[7], DONE, "L168 keeps its completed map state after L171")
			_eq(after_171_states[8], DONE, "L169 keeps its completed map state after L171")
			_eq(after_171_states[9], DONE, "L170 keeps its completed map state after L171")
			_eq(after_171_states[10], DONE, "L171 keeps its completed map state")
			_eq(after_171_states[11], CURRENT, "L172 is current")
			for state: int in after_171_states.slice(12):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L171")
	map.queue_free()
	await _frames(2)
	var through_172: Array = []
	through_172.resize(172)
	through_172.fill(3)
	_reset_save({"highest_unlocked_level": 172, "levels": _levels(through_172)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L172 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 173, "Play selects L173 after L172")
	_check(bool(map.call("is_selected_playable")), "L173 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_172_states := _states(pages[8])
		_eq(after_172_states.size(), 20, "Boardwalk Alleys shows its published nodes after L172")
		if after_172_states.size() >= 13:
			_eq(after_172_states[0], DONE, "L161 keeps its completed map state after L172")
			_eq(after_172_states[1], DONE, "L162 keeps its completed map state after L172")
			_eq(after_172_states[2], DONE, "L163 keeps its completed map state after L172")
			_eq(after_172_states[3], DONE, "L164 keeps its completed map state after L172")
			_eq(after_172_states[4], DONE, "L165 keeps its completed map state after L172")
			_eq(after_172_states[5], DONE, "L166 keeps its completed map state after L172")
			_eq(after_172_states[6], DONE, "L167 keeps its completed map state after L172")
			_eq(after_172_states[7], DONE, "L168 keeps its completed map state after L172")
			_eq(after_172_states[8], DONE, "L169 keeps its completed map state after L172")
			_eq(after_172_states[9], DONE, "L170 keeps its completed map state after L172")
			_eq(after_172_states[10], DONE, "L171 keeps its completed map state after L172")
			_eq(after_172_states[11], DONE, "L172 keeps its completed map state")
			_eq(after_172_states[12], CURRENT, "L173 is current")
			for state: int in after_172_states.slice(13):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L172")
	map.queue_free()
	await _frames(2)
	var through_173: Array = []
	through_173.resize(173)
	through_173.fill(3)
	_reset_save({"highest_unlocked_level": 173, "levels": _levels(through_173)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L173 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 174, "Play selects L174 after L173")
	_check(bool(map.call("is_selected_playable")), "L174 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_173_states := _states(pages[8])
		_eq(after_173_states.size(), 20, "Boardwalk Alleys shows its published nodes after L173")
		if after_173_states.size() >= 14:
			_eq(after_173_states[0], DONE, "L161 keeps its completed map state after L173")
			_eq(after_173_states[1], DONE, "L162 keeps its completed map state after L173")
			_eq(after_173_states[2], DONE, "L163 keeps its completed map state after L173")
			_eq(after_173_states[3], DONE, "L164 keeps its completed map state after L173")
			_eq(after_173_states[4], DONE, "L165 keeps its completed map state after L173")
			_eq(after_173_states[5], DONE, "L166 keeps its completed map state after L173")
			_eq(after_173_states[6], DONE, "L167 keeps its completed map state after L173")
			_eq(after_173_states[7], DONE, "L168 keeps its completed map state after L173")
			_eq(after_173_states[8], DONE, "L169 keeps its completed map state after L173")
			_eq(after_173_states[9], DONE, "L170 keeps its completed map state after L173")
			_eq(after_173_states[10], DONE, "L171 keeps its completed map state after L173")
			_eq(after_173_states[11], DONE, "L172 keeps its completed map state after L173")
			_eq(after_173_states[12], DONE, "L173 keeps its completed map state")
			_eq(after_173_states[13], CURRENT, "L174 is current")
			for state: int in after_173_states.slice(14):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L173")
	map.queue_free()
	await _frames(2)
	var through_174: Array = []
	through_174.resize(174)
	through_174.fill(3)
	_reset_save({"highest_unlocked_level": 174, "levels": _levels(through_174)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L174 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 175, "Play selects L175 after L174")
	_check(bool(map.call("is_selected_playable")), "L175 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_174_states := _states(pages[8])
		_eq(after_174_states.size(), 20, "Boardwalk Alleys shows its published nodes after L174")
		if after_174_states.size() >= 15:
			_eq(after_174_states[0], DONE, "L161 keeps its completed map state after L174")
			_eq(after_174_states[1], DONE, "L162 keeps its completed map state after L174")
			_eq(after_174_states[2], DONE, "L163 keeps its completed map state after L174")
			_eq(after_174_states[3], DONE, "L164 keeps its completed map state after L174")
			_eq(after_174_states[4], DONE, "L165 keeps its completed map state after L174")
			_eq(after_174_states[5], DONE, "L166 keeps its completed map state after L174")
			_eq(after_174_states[6], DONE, "L167 keeps its completed map state after L174")
			_eq(after_174_states[7], DONE, "L168 keeps its completed map state after L174")
			_eq(after_174_states[8], DONE, "L169 keeps its completed map state after L174")
			_eq(after_174_states[9], DONE, "L170 keeps its completed map state after L174")
			_eq(after_174_states[10], DONE, "L171 keeps its completed map state after L174")
			_eq(after_174_states[11], DONE, "L172 keeps its completed map state after L174")
			_eq(after_174_states[12], DONE, "L173 keeps its completed map state after L174")
			_eq(after_174_states[13], DONE, "L174 keeps its completed map state")
			_eq(after_174_states[14], CURRENT, "L175 is current")
			for state: int in after_174_states.slice(15):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L174")
	map.queue_free()
	await _frames(2)
	var through_175: Array = []
	through_175.resize(175)
	through_175.fill(3)
	_reset_save({"highest_unlocked_level": 175, "levels": _levels(through_175)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L175 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 176, "Play selects L176 after L175")
	_check(bool(map.call("is_selected_playable")), "L176 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_175_states := _states(pages[8])
		_eq(after_175_states.size(), 20, "Boardwalk Alleys shows its published nodes after L175")
		if after_175_states.size() >= 16:
			_eq(after_175_states[0], DONE, "L161 keeps its completed map state after L175")
			_eq(after_175_states[1], DONE, "L162 keeps its completed map state after L175")
			_eq(after_175_states[2], DONE, "L163 keeps its completed map state after L175")
			_eq(after_175_states[3], DONE, "L164 keeps its completed map state after L175")
			_eq(after_175_states[4], DONE, "L165 keeps its completed map state after L175")
			_eq(after_175_states[5], DONE, "L166 keeps its completed map state after L175")
			_eq(after_175_states[6], DONE, "L167 keeps its completed map state after L175")
			_eq(after_175_states[7], DONE, "L168 keeps its completed map state after L175")
			_eq(after_175_states[8], DONE, "L169 keeps its completed map state after L175")
			_eq(after_175_states[9], DONE, "L170 keeps its completed map state after L175")
			_eq(after_175_states[10], DONE, "L171 keeps its completed map state after L175")
			_eq(after_175_states[11], DONE, "L172 keeps its completed map state after L175")
			_eq(after_175_states[12], DONE, "L173 keeps its completed map state after L175")
			_eq(after_175_states[13], DONE, "L174 keeps its completed map state after L175")
			_eq(after_175_states[14], DONE, "L175 keeps its completed map state")
			_eq(after_175_states[15], CURRENT, "L176 is current")
			for state: int in after_175_states.slice(16):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L175")
	map.queue_free()
	await _frames(2)
	var through_176: Array = []
	through_176.resize(176)
	through_176.fill(3)
	_reset_save({"highest_unlocked_level": 176, "levels": _levels(through_176)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L176 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 177, "Play selects L177 after L176")
	_check(bool(map.call("is_selected_playable")), "L177 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_176_states := _states(pages[8])
		_eq(after_176_states.size(), 20, "Boardwalk Alleys shows its published nodes after L176")
		if after_176_states.size() >= 17:
			_eq(after_176_states[0], DONE, "L161 keeps its completed map state after L176")
			_eq(after_176_states[1], DONE, "L162 keeps its completed map state after L176")
			_eq(after_176_states[2], DONE, "L163 keeps its completed map state after L176")
			_eq(after_176_states[3], DONE, "L164 keeps its completed map state after L176")
			_eq(after_176_states[4], DONE, "L165 keeps its completed map state after L176")
			_eq(after_176_states[5], DONE, "L166 keeps its completed map state after L176")
			_eq(after_176_states[6], DONE, "L167 keeps its completed map state after L176")
			_eq(after_176_states[7], DONE, "L168 keeps its completed map state after L176")
			_eq(after_176_states[8], DONE, "L169 keeps its completed map state after L176")
			_eq(after_176_states[9], DONE, "L170 keeps its completed map state after L176")
			_eq(after_176_states[10], DONE, "L171 keeps its completed map state after L176")
			_eq(after_176_states[11], DONE, "L172 keeps its completed map state after L176")
			_eq(after_176_states[12], DONE, "L173 keeps its completed map state after L176")
			_eq(after_176_states[13], DONE, "L174 keeps its completed map state after L176")
			_eq(after_176_states[14], DONE, "L175 keeps its completed map state after L176")
			_eq(after_176_states[15], DONE, "L176 keeps its completed map state")
			_eq(after_176_states[16], CURRENT, "L177 is current")
			for state: int in after_176_states.slice(17):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L176")
	map.queue_free()
	await _frames(2)
	var through_177: Array = []
	through_177.resize(177)
	through_177.fill(3)
	_reset_save({"highest_unlocked_level": 177, "levels": _levels(through_177)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L177 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 178, "Play selects L178 after L177")
	_check(bool(map.call("is_selected_playable")), "L178 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_177_states := _states(pages[8])
		_eq(after_177_states.size(), 20, "Boardwalk Alleys shows its published nodes after L177")
		if after_177_states.size() >= 18:
			_eq(after_177_states[0], DONE, "L161 keeps its completed map state after L177")
			_eq(after_177_states[1], DONE, "L162 keeps its completed map state after L177")
			_eq(after_177_states[2], DONE, "L163 keeps its completed map state after L177")
			_eq(after_177_states[3], DONE, "L164 keeps its completed map state after L177")
			_eq(after_177_states[4], DONE, "L165 keeps its completed map state after L177")
			_eq(after_177_states[5], DONE, "L166 keeps its completed map state after L177")
			_eq(after_177_states[6], DONE, "L167 keeps its completed map state after L177")
			_eq(after_177_states[7], DONE, "L168 keeps its completed map state after L177")
			_eq(after_177_states[8], DONE, "L169 keeps its completed map state after L177")
			_eq(after_177_states[9], DONE, "L170 keeps its completed map state after L177")
			_eq(after_177_states[10], DONE, "L171 keeps its completed map state after L177")
			_eq(after_177_states[11], DONE, "L172 keeps its completed map state after L177")
			_eq(after_177_states[12], DONE, "L173 keeps its completed map state after L177")
			_eq(after_177_states[13], DONE, "L174 keeps its completed map state after L177")
			_eq(after_177_states[14], DONE, "L175 keeps its completed map state after L177")
			_eq(after_177_states[15], DONE, "L176 keeps its completed map state after L177")
			_eq(after_177_states[16], DONE, "L177 keeps its completed map state")
			_eq(after_177_states[17], CURRENT, "L178 is current")
			for state: int in after_177_states.slice(18):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L177")
	map.queue_free()
	await _frames(2)
	var through_178: Array = []
	through_178.resize(178)
	through_178.fill(3)
	_reset_save({"highest_unlocked_level": 178, "levels": _levels(through_178)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L178 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 179, "Play selects L179 after L178")
	_check(bool(map.call("is_selected_playable")), "L179 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_178_states := _states(pages[8])
		_eq(after_178_states.size(), 20, "Boardwalk Alleys shows its published nodes after L178")
		if after_178_states.size() >= 19:
			_eq(after_178_states[0], DONE, "L161 keeps its completed map state after L178")
			_eq(after_178_states[1], DONE, "L162 keeps its completed map state after L178")
			_eq(after_178_states[2], DONE, "L163 keeps its completed map state after L178")
			_eq(after_178_states[3], DONE, "L164 keeps its completed map state after L178")
			_eq(after_178_states[4], DONE, "L165 keeps its completed map state after L178")
			_eq(after_178_states[5], DONE, "L166 keeps its completed map state after L178")
			_eq(after_178_states[6], DONE, "L167 keeps its completed map state after L178")
			_eq(after_178_states[7], DONE, "L168 keeps its completed map state after L178")
			_eq(after_178_states[8], DONE, "L169 keeps its completed map state after L178")
			_eq(after_178_states[9], DONE, "L170 keeps its completed map state after L178")
			_eq(after_178_states[10], DONE, "L171 keeps its completed map state after L178")
			_eq(after_178_states[11], DONE, "L172 keeps its completed map state after L178")
			_eq(after_178_states[12], DONE, "L173 keeps its completed map state after L178")
			_eq(after_178_states[13], DONE, "L174 keeps its completed map state after L178")
			_eq(after_178_states[14], DONE, "L175 keeps its completed map state after L178")
			_eq(after_178_states[15], DONE, "L176 keeps its completed map state after L178")
			_eq(after_178_states[16], DONE, "L177 keeps its completed map state after L178")
			_eq(after_178_states[17], DONE, "L178 keeps its completed map state")
			_eq(after_178_states[18], CURRENT, "L179 is current")
			for state: int in after_178_states.slice(19):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L178")
	map.queue_free()
	await _frames(2)
	var through_179: Array = []
	through_179.resize(179)
	through_179.fill(3)
	_reset_save({"highest_unlocked_level": 179, "levels": _levels(through_179)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 8, "completed L179 save stays on Boardwalk Alleys")
	_eq(int(map.get("selected_level")), 180, "Play selects L180 after L179")
	_check(bool(map.call("is_selected_playable")), "L180 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_179_states := _states(pages[8])
		_eq(after_179_states.size(), 20, "Boardwalk Alleys shows its published nodes after L179")
		if after_179_states.size() >= 20:
			_eq(after_179_states[0], DONE, "L161 keeps its completed map state after L179")
			_eq(after_179_states[1], DONE, "L162 keeps its completed map state after L179")
			_eq(after_179_states[2], DONE, "L163 keeps its completed map state after L179")
			_eq(after_179_states[3], DONE, "L164 keeps its completed map state after L179")
			_eq(after_179_states[4], DONE, "L165 keeps its completed map state after L179")
			_eq(after_179_states[5], DONE, "L166 keeps its completed map state after L179")
			_eq(after_179_states[6], DONE, "L167 keeps its completed map state after L179")
			_eq(after_179_states[7], DONE, "L168 keeps its completed map state after L179")
			_eq(after_179_states[8], DONE, "L169 keeps its completed map state after L179")
			_eq(after_179_states[9], DONE, "L170 keeps its completed map state after L179")
			_eq(after_179_states[10], DONE, "L171 keeps its completed map state after L179")
			_eq(after_179_states[11], DONE, "L172 keeps its completed map state after L179")
			_eq(after_179_states[12], DONE, "L173 keeps its completed map state after L179")
			_eq(after_179_states[13], DONE, "L174 keeps its completed map state after L179")
			_eq(after_179_states[14], DONE, "L175 keeps its completed map state after L179")
			_eq(after_179_states[15], DONE, "L176 keeps its completed map state after L179")
			_eq(after_179_states[16], DONE, "L177 keeps its completed map state after L179")
			_eq(after_179_states[17], DONE, "L178 keeps its completed map state after L179")
			_eq(after_179_states[18], DONE, "L179 keeps its completed map state")
			_eq(after_179_states[19], CURRENT, "L180 is current")
			for state: int in after_179_states.slice(20):
				_eq(state, LOCKED, "later Boardwalk Alleys levels are still locked after L179")
	map.queue_free()
	await _frames(2)
	var through_180: Array = []
	through_180.resize(180)
	through_180.fill(3)
	_reset_save({"highest_unlocked_level": 180, "levels": _levels(through_180)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 9, "completed L180 save opens Harbor Load Line")
	_eq(int(map.get("selected_level")), 181, "Play selects L181 after L180")
	_check(bool(map.call("is_selected_playable")), "L181 is playable from the map")
	_eq((map.find_child("WorldTitle", true, false) as Label).text, "Harbor Load Line", "Harbor Load Line title is translated (en)")
	var harbor_scene := map.get("_world_node") as Node3D
	_check(is_instance_valid(harbor_scene), "Harbor Load Line loads a real backdrop")
	if is_instance_valid(harbor_scene):
		_eq(harbor_scene.scene_file_path, "res://scenes/world/harbor/Harbor.tscn", "Harbor Load Line uses the existing Harbor scene")
	pages = map.get("pages")
	if pages.size() == 10:
		var alleys_done := _states(pages[8])
		_eq(alleys_done.size(), 20, "Boardwalk Alleys still shows twenty levels after L180")
		if alleys_done.size() == 20:
			for state: int in alleys_done:
				_eq(state, DONE, "every Boardwalk Alleys level keeps its completed map state")
		var load_line_states := _states(pages[9])
		_eq(load_line_states.size(), campaign_end - 180, "Harbor Load Line shows its published nodes")
		if not load_line_states.is_empty():
			_eq(load_line_states[0], CURRENT, "L181 is current")
			for state: int in load_line_states.slice(1):
				_eq(state, LOCKED, "Harbor Load Line successors are still locked")
	map.queue_free()
	await _frames(2)
	var through_181: Array = []
	through_181.resize(181)
	through_181.fill(3)
	_reset_save({"highest_unlocked_level": 181, "levels": _levels(through_181)})
	map = await _open_map(true)
	_eq(int(map.get("page_index")), 9, "completed L181 save stays on Harbor Load Line")
	_eq(int(map.get("selected_level")), 182, "Play selects L182 after L181")
	_check(bool(map.call("is_selected_playable")), "L182 is playable from the resumed map")
	pages = map.get("pages")
	if pages.size() == 10:
		var after_181_states := _states(pages[9])
		_eq(after_181_states.size(), campaign_end - 180, "Harbor Load Line shows its published nodes after L181")
		if after_181_states.size() >= 2:
			_eq(after_181_states[0], DONE, "L181 keeps its completed map state")
			_eq(after_181_states[1], CURRENT, "L182 is current")
			for state: int in after_181_states.slice(2):
				_eq(state, LOCKED, "later Harbor Load Line levels are still locked after L181")
	map.queue_free()
	await _frames(2)
	for previous_end: int in [105, 110, 115]:
		var completed: Array = []
		completed.resize(previous_end)
		completed.fill(3)
		_reset_save({"highest_unlocked_level": previous_end, "levels": _levels(completed)})
		map = await _open_map(false)
		_eq(int(map.get("page_index")), 5, "a save with L%d complete stays on Alpine Return" % previous_end)
		_eq(int(map.get("selected_level")), previous_end + 1, "Play selects L%d after L%d" % [previous_end + 1, previous_end])
		_check(bool(map.call("is_selected_playable")), "L%d is playable from the map" % (previous_end + 1))
		map.queue_free()
		await _frames(2)


	# The selection ball must clear the stats pill throughout its bob on the top row.
	var previous_size := root.size
	root.size = Vector2i(540, 960)
	var through_139: Array = []
	through_139.resize(139)
	through_139.fill(3)
	_reset_save({"highest_unlocked_level": 139, "levels": _levels(through_139)})
	map = await _open_map(false)
	_eq((map as Control).size, Vector2(1080, 1920), "top-row marker test uses the portrait canvas")
	_eq(int(map.get("page_index")), 6, "top-row marker test opens Second Shift")
	var second_shift: Node = (map.get("pages") as Array)[6]
	var stats_pill: Control = map.get("_stats_pill")
	var marker := second_shift.find_child("Marker", true, false) as Control
	var n139: Control = second_shift.call("node_for", 139)
	var tap_139 := n139.get_global_rect().get_center() - Vector2(0, 14)
	_mouse(tap_139, true)
	_mouse(tap_139, false)
	await _frames(2)
	_eq(int(map.get("selected_level")), 139, "top-row medallion 139 still responds to a tap")
	for id in range(137, 141):
		second_shift.call("set_selected_level", id, false)
		var envelope := marker.get_global_rect()
		envelope.position.y -= 20.0
		envelope.size.y += 20.0
		_check(marker.is_visible_in_tree() and not envelope.intersects(stats_pill.get_global_rect()),
			"L%d selection ball clears the stats pill through its bob" % id)
	map.queue_free()
	await _frames(2)
	root.size = previous_size


# ---- workshop --------------------------------------------------------------------------------
func _test_workshop() -> void:
	_reset_save({"coins": 250})
	var ws: Node = (load(WORKSHOP_SCENE) as PackedScene).instantiate()
	root.add_child(ws)
	await _frames(4)
	var stage: Object = ws.get("stage")
	_check(stage != null and stage.get("cannon") != null, "workshop stage shows a cannon")
	if ResourceLoader.exists(CANNON_SCENE):
		_check((stage.get("cannon") as Node).has_method("set_skin"), "the cannon is the real Cannon.tscn")
	else:
		print("SKIP real cannon: %s missing (fallback mesh used)" % CANNON_SCENE)
	var tabs := 0
	for id: String in ["upgrades", "boosters", "skins"]:
		if ws.find_child("Tab_" + id, true, false) != null:
			tabs += 1
	_eq(tabs, 3, "workshop has 3 tabs")
	_eq(str(ws.get("current_tab")), "upgrades", "workshop opens on Upgrades")
	_check(ws.find_child("Upgrade_power", true, false) != null and ws.find_child("Upgrade_ammo", true, false) != null,
		"Power and Ammo rows exist")

	# insufficient funds: 250 coins, Power I costs 300
	ws.call("_buy_upgrade", "power")
	_eq(int(profile.call("get_power_level")), 0, "cannot buy Power I with 250 coins")
	_eq(int(profile.call("get_coins")), 250, "balance untouched after a refused purchase")
	var buy := (ws.find_child("Upgrade_power", true, false) as Node).find_child("Buy", true, false)
	_check(buy != null and str(buy.get("kind")) == "disabled", "unaffordable price button is greyed out")

	# enough coins: buy every tier
	_reset_save({"coins": 10000})
	ws.call("show_tab", "upgrades")
	await _frames(2)
	buy = (ws.find_child("Upgrade_power", true, false) as Node).find_child("Buy", true, false)
	_check(buy != null and str(buy.get("kind")) == "green", "affordable price button is green")
	ws.call("_buy_upgrade", "power")
	_eq(int(profile.call("get_power_level")), 1, "Power I bought")
	_eq(int(profile.call("get_coins")), 9700, "Power I costs 300")
	for i in 3:
		ws.call("_buy_upgrade", "power")
	_eq(int(profile.call("get_power_level")), 4, "Power IV reached")
	_eq(int(profile.call("get_coins")), 10000 - 300 - 600 - 1000 - 1600, "tiers are paid sequentially")
	await _frames(2)
	var row := ws.find_child("Upgrade_power", true, false) as Node
	_check(row.find_child("MaxBadge", true, false) != null and row.find_child("Buy", true, false) == null,
		"maxed upgrade shows MAX and no buy button")
	ws.call("_buy_upgrade", "power")
	_eq(int(profile.call("get_power_level")), 4, "cannot buy beyond the last tier")
	ws.call("_buy_upgrade", "ammo")
	ws.call("_buy_upgrade", "ammo")
	_eq(int(profile.call("get_ammo_level")), 2, "Ammo II reached")
	_eq(int(profile.call("get_bonus_shots")), 2, "Ammo II gives +2 shots")

	# boosters
	ws.call("show_tab", "boosters")
	await _frames(2)
	var booster_rows := 0
	for id: String in ["heavy", "burst", "bounce"]:
		if ws.find_child("Booster_" + id, true, false) != null:
			booster_rows += 1
	_eq(booster_rows, 3, "three booster rows")
	var coins_before := int(profile.call("get_coins"))
	ws.call("_buy_booster", "heavy")
	ws.call("_buy_booster", "heavy")
	ws.call("_buy_booster", "burst")
	_eq(int(profile.call("get_booster_count", "heavy")), 2, "two heavy balls owned")
	_eq(int(profile.call("get_booster_count", "burst")), 1, "one burst ball owned")
	_eq(int(profile.call("get_coins")), coins_before - 100 - 100 - 150, "booster prices 100 / 150")
	var owned := ((ws.find_child("Booster_heavy", true, false) as Node).find_child("Owned", true, false) as Node).get_child(0) as Label
	_check(owned.text.contains("2"), "owned counter shows 2 (\"%s\")" % owned.text)

	# skins
	ws.call("show_tab", "skins")
	await _frames(2)
	var skin_ids: Array = profile.call("get_skin_ids")
	var tiles := 0
	for id: String in skin_ids:
		if ws.find_child("Skin_" + id, true, false) != null:
			tiles += 1
	_eq(tiles, skin_ids.size(), "one tile per skin in economy.json")
	if ResourceLoader.exists("res://scripts/cannon/toy_cannon.gd"):
		var cannon_script: GDScript = load("res://scripts/cannon/toy_cannon.gd")
		var cannon_skins: Array = Array(cannon_script.get_script_constant_map().get("SKINS", PackedStringArray()))
		var a := skin_ids.duplicate()
		a.sort()
		cannon_skins.sort()
		_eq(a, cannon_skins, "economy skins match the cannon's skins")
	ws.call("select_skin", "ocean", false)
	_eq(str(ws.get("selected_skin")), "ocean", "tapping a tile previews the skin")
	if ResourceLoader.exists(CANNON_SCENE):
		_eq(str(stage.call("get_skin")), "ocean", "preview is applied to the 3D cannon (set_skin)")
	_eq(str(profile.call("get_equipped_skin")), "default", "preview does not equip")
	var action := ws.find_child("SkinAction", true, false) as Button
	_eq(str(action.get_meta("mode", "")), "buy", "unowned coin skin offers Buy")
	coins_before = int(profile.call("get_coins"))
	ws.call("_on_skin_action")
	_check((profile.call("get_owned_skins") as Array).has("ocean"), "ocean bought")
	_eq(int(profile.call("get_coins")), coins_before - 900, "ocean costs 900")
	_eq(str(profile.call("get_equipped_skin")), "ocean", "a bought skin is equipped right away")
	_eq(str(action.get_meta("mode", "")), "equipped", "action shows Equipped")
	ws.call("select_skin", "default", false)
	_eq(str(action.get_meta("mode", "")), "equip", "owned skin offers Equip")
	ws.call("_on_skin_action")
	_eq(str(profile.call("get_equipped_skin")), "default", "equip switches the skin")
	ws.call("select_skin", "festival", false)
	_eq(str(action.get_meta("mode", "")), "stars", "star skin shows the star requirement")
	ws.call("_on_skin_action")
	_check(not (profile.call("get_owned_skins") as Array).has("festival"), "star skin cannot be bought")
	ws.call("show_tab", "upgrades")
	if ResourceLoader.exists(CANNON_SCENE):
		_eq(str(stage.call("get_skin")), "default", "leaving the skins tab restores the equipped skin")
	# orbit limits
	stage.call("begin_drag")
	stage.call("drag", Vector2(0, 5000))
	_check(float(stage.call("get_pitch_deg")) <= 46.01, "orbit pitch is limited at the top")
	stage.call("drag", Vector2(0, -9000))
	_check(float(stage.call("get_pitch_deg")) >= 3.99, "orbit pitch is limited at the bottom")
	stage.call("end_drag")
	ws.queue_free()
	await _frames(2)
