extends Control
## UI test harness: shows the HUD over a neutral backdrop in a chosen state.
## Env (debug): UI_STATE = play | aiming | combo | pause | settings | victory | victory_replay | victory_chest |
##              defeat | boosters | booster_tray | protected | protected_lost | defeat_protected
##              UI_LANG = pl | en, UI_LEFT = 1, UI_SAFE = "l,t,r,b" (window px)

func _ready() -> void:
	var hud: GameHUD = $HUD
	hud.setup(7, "remove_count", 12, 8)
	hud.set_goal_progress(3, 12)
	var goal := OS.get_environment("UI_GOAL")       # e.g. "break_ice" | "remove_tagged:peanut_tin" | "remove_tagged:#glass"
	if goal != "":
		var parts := goal.split(":")
		hud.setup(7, parts[0], 12, 8)
		if parts.size() > 1:
			if parts[1].begins_with("#"):
				hud.set_goal_hint([parts[1].substr(1)], [])
			else:
				hud.set_goal_hint([], [parts[1]])
		hud.set_goal_progress(3, 12)
	match OS.get_environment("UI_STATE"):
		"aiming":
			hud.set_aiming(true)
		"combo":
			for i in 7:      # a big collapse: only the latest label may be visible
				hud.show_combo(2 + i, Vector2(500 + 12 * i, 800 - 8 * i))
			hud.show_message("MEGA_SMASH")
		"pause":
			hud.show_pause(true)
		"victory":
			hud.show_victory({"level_id": 10, "stars": 3, "shots_used": 5, "previous_best": 0, "first_clear": true,
				"coins": {"base": 100, "stars": 75, "milestone": 150, "total": 325}, "balance": 2025,
				"unlocked_level": 11, "next_level": 11})
		"victory_replay":
			hud.show_victory({"level_id": 3, "stars": 2, "shots_used": 5, "previous_best": 3, "first_clear": false,
				"coins": {"base": 0, "stars": 0, "milestone": 0, "total": 0}, "balance": 725,
				"unlocked_level": 4, "next_level": 4})
		"defeat":
			hud.show_defeat(7, 9, 12)
		"protected", "protected_lost", "defeat_protected":      # shield chip + hint; the item just fell; defeat card with the reason
			var cam := Camera3D.new()
			add_child(cam)
			cam.position = Vector3(0.0, 1.2, 4.0)
			var item := Node3D.new()
			add_child(item)
			item.position = Vector3(0.0, 0.6, 0.0)
			hud.setup(71, "remove_count", 12, 10)
			hud.set_protected_items([item], cam)
			if OS.get_environment("UI_STATE") != "protected":
				await get_tree().create_timer(0.6).timeout
				hud.show_protected_lost("")
			if OS.get_environment("UI_STATE") == "defeat_protected":
				hud.show_defeat(71, 5, 12)
		"boosters":
			hud.set_boosters({"heavy": 2, "burst": 1, "bounce": 0}, "heavy")
		"booster_tray":
			hud.set_boosters({"heavy": 2, "burst": 1, "bounce": 0}, "heavy")
			hud._open_booster_tray.call_deferred()
		"settings":
			hud.show_pause(true)
			hud.open_settings()
		"victory_chest":
			hud.show_victory({"level_id": 20, "stars": 3, "shots_used": 4, "previous_best": 0, "first_clear": true,
				"coins": {"base": 110, "stars": 75, "milestone": 150, "total": 335}, "balance": 4210,
				"unlocked_level": 21, "next_level": 21, "chests_claimable": 1, "world_unlocked": "harbor"})
