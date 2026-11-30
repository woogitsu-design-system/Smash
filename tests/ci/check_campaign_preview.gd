extends SceneTree

func _initialize() -> void:
	await process_frame
	var profile := root.get_node_or_null("Profile")
	if not OS.has_feature("campaign_preview") or profile == null:
		_fail("Preview feature or profile not loaded")
		return
	if int(profile.call("get_highest_unlocked_level")) != 100 or int(profile.call("get_total_stars")) != 0:
		_fail("A fresh preview should unlock 100 levels and start with zero stars")
		return

	var menu_scene := load("res://scenes/menu/MainMenu.tscn") as PackedScene
	var menu_script: GDScript = load("res://scripts/ui/main_menu.gd")
	menu_script.set("auto_daily_popup", false)
	menu_script.set("use_3d_backdrop", false)
	var menu := menu_scene.instantiate()
	root.add_child(menu)
	current_scene = menu
	await process_frame
	var pages: Array = menu.get("pages")
	var expected_id := 1
	for page_index in pages.size():
		var page: Node = pages[page_index]
		if page.get("locked"):
			_fail("A campaign world is locked")
			return
		menu.call("go_to_page", page_index, false)
		for level_node: Node in page.get("nodes"):
			var level_id := int(level_node.get("level_id"))
			if level_id != expected_id or not bool(level_node.call("is_playable")):
				_fail("Level %d is missing or locked" % expected_id)
				return
			if int(menu.get("selected_level")) != level_id:
				menu.call("_on_level_pressed", level_id)
			if int(menu.get("selected_level")) != level_id or not bool(menu.call("is_selected_playable")):
				_fail("Level %d cannot be selected in the map" % level_id)
				return
			expected_id += 1
	if expected_id != 101:
		_fail("Expected 100 campaign levels")
		return

	menu.call("_on_play_pressed")
	var deadline := Time.get_ticks_msec() + 30_000
	while Time.get_ticks_msec() < deadline:
		await process_frame
		if current_scene != null and current_scene.scene_file_path == "res://scenes/gameplay/Gameplay.tscn":
			var level: RefCounted = current_scene.get("level")
			if level != null and int(level.get("id")) == 100:
				print("PASS preview: all 100 levels selectable and level 100 loaded")
				quit()
				return
	_fail("The Play button did not load level 100")

func _fail(message: String) -> void:
	printerr("FAIL preview: " + message)
	quit(1)
