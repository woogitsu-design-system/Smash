extends Node
## Screenshot / QA harness for the menu screens (never used by the game itself).
## Env (debug builds):
##   UI_SCENE  = map | workshop                      (default map)
##   UI_SAVE   = fresh | mid | rich | done | sixty | poor    in-memory save preset (nothing is written)
##   UI_STATE  = state passed to <screen>.debug_show(), e.g. daily, chest, chest_open, settings,
##               quit, page:1 (map) or upgrades, boosters, skins, skin:<id> (workshop)
##   UI_LEVELS = N    pretend levels 1..N are authored (to preview a fully built map)
##   UI_WORLDS = all  also show worlds of data/worlds.json that have no authored level yet
##   UI_NO3D   = 1    skip the 3D backdrop
##   UI_AUTODAILY = 1 let the daily popup open by itself like in the real game
##   UI_DAILY  = claimed | day5        daily-reward state
##   UI_LANG / UI_LEFT / UI_SAFE as everywhere else.

const SCENES := {
	"map": "res://scenes/menu/MainMenu.tscn",
	"workshop": "res://scenes/menu/Workshop.tscn",
}

func _ready() -> void:
	if OS.get_environment("UI_WORLDS") == "all":
		ProgressionService.include_unbuilt_worlds = true
		Profile.progression = ProgressionService.new(ProgressionService.load_worlds())
	apply_save_preset(OS.get_environment("UI_SAVE"), OS.get_environment("UI_DAILY"))
	var levels := OS.get_environment("UI_LEVELS")
	if not levels.is_empty():
		MapPage.debug_levels_exist_until = int(levels)
	if OS.get_environment("UI_AUTODAILY") != "1":
		MainMenu.auto_daily_popup = false       # screenshots open popups explicitly via UI_STATE
	if OS.get_environment("UI_NO3D") == "1":
		MainMenu.use_3d_backdrop = false
	var which := OS.get_environment("UI_SCENE")
	var path: String = SCENES.get(which, SCENES["map"])
	var screen: Node = (load(path) as PackedScene).instantiate()
	add_child(screen)
	var state := OS.get_environment("UI_STATE")
	if not state.is_empty():
		for i in 20:
			await get_tree().process_frame
		for part: String in state.split("+"):
			if screen.has_method("debug_show"):
				screen.call("debug_show", part)
			for i in 4:
				await get_tree().process_frame

static func _levels(stars: Array) -> Dictionary:
	var out := {}
	for i in stars.size():
		out[str(i + 1)] = {"best_stars": int(stars[i]), "completed": true, "best_shots": 2 + (i % 3)}
	return out

static func apply_save_preset(preset: String, daily: String = "") -> void:
	var state := {}
	match preset:
		"mid":
			state = {"coins": 1240, "highest_unlocked_level": 3, "levels": _levels([3, 2])}
		"poor":
			state = {"coins": 90, "highest_unlocked_level": 3, "levels": _levels([3, 2])}
		"rich":
			state = {"coins": 5230, "highest_unlocked_level": 13,
				"levels": _levels([3, 3, 2, 3, 1, 3, 2, 3, 3, 2, 3, 2]),
				"upgrades": {"power": 2, "ammo": 1},
				"inventory": {"boosters": {"heavy": 3, "burst": 1}, "skins": ["default", "sunset"]},
				"equipped_skin": "sunset", "chests_claimed": 1}
		"done":
			var all: Array = []
			for i in 20:
				all.append(3 if i % 4 != 2 else 2)
			state = {"coins": 12450, "highest_unlocked_level": 21, "levels": _levels(all),
				"upgrades": {"power": 4, "ammo": 2},
				"inventory": {"boosters": {"heavy": 5, "burst": 4, "bounce": 2}, "skins": ["default", "sunset", "ocean", "midnight"]},
				"equipped_skin": "ocean", "chests_claimed": 5}
		"sixty":   # worlds 1-3 finished, level 61 unlocked (use with UI_WORLDS=all UI_LEVELS=70)
			var sixty: Array = []
			for i in 60:
				sixty.append(3 if i % 5 != 3 else 2)
			state = {"coins": 20300, "highest_unlocked_level": 61, "levels": _levels(sixty),
				"upgrades": {"power": 4, "ammo": 2}, "chests_claimed": 16}
		_:
			state = {"coins": 250, "highest_unlocked_level": 1, "levels": {}}
	var today := BonusService.day_of(float(Profile.clock.call()))
	match daily:
		"claimed":
			state["daily"] = {"last_claim_day": today, "streak": 3, "max_seen_day": today}
		"day5":
			state["daily"] = {"last_claim_day": today - 1, "streak": 4, "max_seen_day": today}
		"none":
			state["daily"] = {"last_claim_day": today, "streak": 1, "max_seen_day": today}
		_:
			state["daily"] = {"last_claim_day": -1, "streak": 0, "max_seen_day": -1}
	Profile.debug_set_state(state)
