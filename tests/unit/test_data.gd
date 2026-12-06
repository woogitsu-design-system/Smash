extends "res://tests/unit/unit_case.gd"
## Data files owned by the UI/meta agent: economy.json, worlds.json, i18n/strings.csv.

func test_economy_json_matches_gdd() -> void:
	var res := JsonStore.read("res://data/economy.json")
	check(res.ok, "economy.json parses")
	var cfg: Dictionary = res.data
	eq(cfg.get("initial_coins"), 250, "start balance")
	eq(cfg.level_reward.per_new_star, 25, "coins per new star")
	eq(cfg.level_reward.milestone_reward, 150, "milestone reward")
	eq(cfg.get("premium_currency_enabled"), false, "no premium currency")
	eq(cfg.get("iap_enabled"), false, "no IAP")
	eq(cfg.get("ads_enabled"), false, "no ads")
	var prices: Array[int] = []
	for b: Dictionary in cfg.boosters:
		prices.append(int(b.cost))
	eq(prices, [100, 150, 120] as Array[int], "booster prices heavy/burst/bounce")
	for s: Dictionary in cfg.skins:
		if int(s.cost) > 0:
			check(int(s.cost) >= 400 and int(s.cost) <= 1800, "skin %s price within 400..1800" % s.id)

func test_worlds_json_contract() -> void:
	var res := JsonStore.read("res://data/worlds.json")
	check(res.ok, "worlds.json parses")
	var worlds: Array = res.data.worlds
	var expected := {"boardwalk": [1, 20], "harbor": [21, 40], "alpine": [41, 60],
		"candy_works": [61, 80], "rooftop_fair": [81, 100], "alpine_return": [101, 120],
		"candy_works_return": [121, 140], "alpine_trials": [141, 160], "boardwalk_alleys": [161, 180],
		"harbor_load_line": [181, 182]}
	eq(worlds.size(), expected.size(), "ten declared campaign pages")
	for w: Dictionary in worlds:
		for field: String in ["id", "name_key", "levels", "environment_scene", "music", "platform_skin", "cannon_default_skin"]:
			check(w.has(field), "world %s has field %s" % [w.get("id", "?"), field])
		eq(w.levels, expected.get(w.id, []), "level range of %s" % w.id)
		check(str(w.environment_scene).begins_with("res://scenes/world/"), "environment scene path of %s" % w.id)
		if w.has("fallback_world"):
			check(expected.has(w.fallback_world) and w.fallback_world != w.id, "fallback world of %s is another declared world" % w.id)
	# worlds are contiguous blocks of levels, in order
	var next_first := 1
	for w: Dictionary in worlds:
		eq(int(w.levels[0]), next_first, "world %s starts right after the previous one" % w.id)
		next_first = int(w.levels[1]) + 1
	eq(next_first - 1, LevelLoader.max_level_id(), "the final chapter ends at the last indexed level")
	var alpine: Dictionary = worlds[2]
	var alpine_return: Dictionary = worlds[5]
	eq(alpine_return.fallback_world, alpine.id, "Alpine Return uses the Alpine fallback art")
	for field: String in ["environment_scene", "music", "platform_skin", "palette"]:
		eq(alpine_return[field], alpine[field], "Alpine Return reuses Alpine %s" % field)
	var candy_works: Dictionary = worlds[3]
	var second_shift: Dictionary = worlds[6]
	eq(second_shift.fallback_world, candy_works.id, "Second Shift uses Candy Works fallback art")
	for field: String in ["environment_scene", "music", "platform_skin", "palette"]:
		eq(second_shift[field], candy_works[field], "Second Shift reuses Candy Works %s" % field)
	var alpine_trials: Dictionary = worlds[7]
	eq(alpine_trials.fallback_world, alpine.id, "Alpine Trials uses Alpine fallback art")
	eq(alpine_trials.unlock, {"type": "world_completed", "world": "candy_works_return"}, "Alpine Trials follows Second Shift")
	for field: String in ["environment_scene", "music", "platform_skin", "palette"]:
		eq(alpine_trials[field], alpine[field], "Alpine Trials reuses Alpine %s" % field)
	var boardwalk: Dictionary = worlds[0]
	var alleys: Dictionary = worlds[8]
	eq(alleys.fallback_world, boardwalk.id, "Boardwalk Alleys uses Boardwalk fallback art")
	eq(alleys.unlock, {"type": "world_completed", "world": "alpine_trials"}, "Boardwalk Alleys follows Alpine Trials")
	for field: String in ["environment_scene", "music", "platform_skin", "palette"]:
		eq(alleys[field], boardwalk[field], "Boardwalk Alleys reuses Boardwalk %s" % field)
	var harbor: Dictionary = worlds[1]
	var load_line: Dictionary = worlds[9]
	eq(load_line.id, "harbor_load_line", "the tenth page is Harbor Load Line")
	eq(load_line.fallback_world, harbor.id, "Harbor Load Line uses Harbor fallback art")
	eq(load_line.unlock, {"type": "world_completed", "world": "boardwalk_alleys"}, "Harbor Load Line follows Boardwalk Alleys")
	for field: String in ["environment_scene", "music", "platform_skin", "palette"]:
		eq(load_line[field], harbor[field], "Harbor Load Line reuses Harbor %s" % field)

func test_translations_complete_for_pl_and_en() -> void:
	var translations := Localization.parse_csv("res://i18n/strings.csv")
	eq(translations.size(), 2, "two locales in strings.csv")
	if translations.size() < 2:
		return
	var by_locale := {}
	for t: Translation in translations:
		by_locale[t.locale] = t
	check(by_locale.has("en") and by_locale.has("pl"), "en and pl columns present")
	var en: Translation = by_locale.get("en")
	var pl: Translation = by_locale.get("pl")
	if en == null or pl == null:
		return
	check(en.get_message_count() >= 60, "enough keys (%d)" % en.get_message_count())
	eq(pl.get_message_count(), en.get_message_count(), "same number of keys in both languages")
	var missing: Array[String] = []
	for key: StringName in en.get_message_list():
		if str(pl.get_message(key)).strip_edges().is_empty() or str(en.get_message(key)).strip_edges().is_empty():
			missing.append(str(key))
	eq(missing, [] as Array[String], "no empty translations")
	for key: String in ["WORLD_BOARDWALK", "WORLD_HARBOR", "WORLD_ALPINE", "WORLD_CANDY_WORKS", "WORLD_ROOFTOP_FAIR", "WORLD_CANDY_WORKS_RETURN", "HUD_LEVEL", "BTN_PLAY", "TOAST_LEVEL_SOON"]:
		check(not str(en.get_message(key)).is_empty(), "key %s exists" % key)
	check(str(pl.get_message("SETTINGS_TITLE")) != str(en.get_message("SETTINGS_TITLE")), "pl differs from en")
