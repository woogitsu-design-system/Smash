extends "res://tests/unit/unit_case.gd"
## Upgrades (sequential tiers), boosters and skins.

func _rich_profile(coins: int) -> Node:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	var data := SaveRepository.default_data(coins)
	JsonStore.write_atomic(path, data)
	return new_profile(path)

func test_purchase_with_insufficient_balance_is_rejected() -> void:
	var p := new_profile()               # 250 coins, power I costs 300
	var events := [0]
	p.purchase_committed.connect(func(_u: String, _l: int) -> void: events[0] += 1)
	var r: Dictionary = p.buy_upgrade("power")
	eq(r.ok, false, "purchase refused")
	eq(r.reason, "insufficient", "reason")
	eq(r.cost, 300, "cost reported")
	eq(r.missing, 50, "missing coins reported")
	eq(p.get_coins(), 250, "balance untouched")
	eq(p.get_power_level(), 0, "level untouched")
	eq(events[0], 0, "no purchase signal")

func test_upgrade_prices_and_sequence() -> void:
	var p := _rich_profile(10000)
	var costs: Array[int] = []
	for i in 4:
		var r: Dictionary = p.buy_upgrade("power")
		eq(r.ok, true, "power tier %d bought" % (i + 1))
		eq(r.level, i + 1, "tiers are sequential")
		costs.append(int(r.cost))
	eq(costs, [300, 600, 1000, 1600] as Array[int], "power prices")
	eq(p.buy_upgrade("ammo").cost, 450, "ammo I price")
	eq(p.buy_upgrade("ammo").cost, 1000, "ammo II price")
	eq(p.get_coins(), 10000 - 3500 - 1450, "balance after all upgrades")

func test_max_tier_is_final() -> void:
	var p := _rich_profile(10000)
	for i in 4:
		p.buy_upgrade("power")
	var coins_before: int = p.get_coins()
	var r: Dictionary = p.buy_upgrade("power")
	eq(r.ok, false, "fifth power tier refused")
	eq(r.reason, "max", "reason")
	eq(p.get_power_level(), 4, "level stays at max")
	eq(p.get_coins(), coins_before, "no coins taken at max")
	p.buy_upgrade("ammo")
	p.buy_upgrade("ammo")
	eq(p.buy_upgrade("ammo").reason, "max", "ammo max")
	eq(p.get_upgrade_info("power").is_max, true, "info reports max")
	eq(p.get_upgrade_info("power").cost, 0, "no cost at max")

func test_energy_multiplier_is_last_tier_not_summed() -> void:
	var p := _rich_profile(10000)
	eq(p.get_energy_multiplier(), 1.0, "no upgrade = 1.0")
	var expected := [1.06, 1.12, 1.18, 1.24]
	for i in 4:
		p.buy_upgrade("power")
		check(is_equal_approx(p.get_energy_multiplier(), expected[i]), "tier %d multiplier = %.2f (got %.4f)" % [i + 1, expected[i], p.get_energy_multiplier()])
	check(p.get_energy_multiplier() < 1.25, "multipliers are not summed/multiplied together")

func test_bonus_shots_is_total_of_last_tier() -> void:
	var p := _rich_profile(10000)
	eq(p.get_bonus_shots(), 0, "no ammo upgrade")
	p.buy_upgrade("ammo")
	eq(p.get_bonus_shots(), 1, "ammo I = +1")
	p.buy_upgrade("ammo")
	eq(p.get_bonus_shots(), 2, "ammo II = +2 in total (not 3)")

func test_exact_balance_can_buy_and_never_goes_negative() -> void:
	var p := _rich_profile(300)
	eq(p.buy_upgrade("power").ok, true, "exact balance is enough")
	eq(p.get_coins(), 0, "balance is exactly zero")
	eq(p.buy_upgrade("power").reason, "insufficient", "nothing left")
	eq(p.buy_booster("heavy").reason, "insufficient", "booster refused at zero")
	eq(p.get_coins(), 0, "balance never negative")

func test_unknown_upgrade_rejected() -> void:
	var p := _rich_profile(5000)
	eq(p.buy_upgrade("reload_speed").reason, "unknown", "unknown upgrade")
	eq(p.get_coins(), 5000, "balance untouched")

func test_upgrade_info_before_after() -> void:
	var p := new_profile()
	var info: Dictionary = p.get_upgrade_info("power")
	eq(info.level, 0, "level")
	eq(info.max_level, 4, "max level")
	eq(info.cost, 300, "next cost")
	eq(info.affordable, false, "not affordable with 250")
	check(is_equal_approx(info.value, 1.0) and is_equal_approx(info.next_value, 1.06), "before/after values")
	var ammo: Dictionary = p.get_upgrade_info("ammo")
	eq(ammo.value, 0, "ammo now")
	eq(ammo.next_value, 1, "ammo after")

func test_booster_buy_and_consume() -> void:
	var p := new_profile()               # 250 coins
	eq(p.get_booster_cost("heavy"), 100, "heavy price")
	eq(p.get_booster_cost("burst"), 150, "burst price")
	eq(p.get_booster_cost("bounce"), 120, "bounce price")
	eq(p.buy_booster("heavy").ok, true, "buy heavy")
	eq(p.buy_booster("heavy").count, 2, "second heavy")
	eq(p.get_coins(), 50, "balance")
	var r: Dictionary = p.buy_booster("burst")
	eq(r.reason, "insufficient", "burst refused")
	eq(r.missing, 100, "missing coins")
	eq(p.buy_booster("laser").reason, "unknown", "unknown booster")
	eq(p.get_booster_counts(), {"heavy": 2, "burst": 0, "bounce": 0}, "counts")
	eq(p.consume_booster("heavy"), true, "consume one")
	eq(p.get_booster_count("heavy"), 1, "one left")
	eq(p.consume_booster("heavy"), true, "consume last")
	eq(p.consume_booster("heavy"), false, "nothing left to consume")
	eq(p.consume_booster("burst"), false, "cannot consume what is not owned")
	eq(p.get_booster_count("heavy"), 0, "count never negative")
	eq(p.get_coins(), 50, "consuming costs no coins")

func test_boosters_persist() -> void:
	var dir := tmp_dir()
	var p := new_profile(dir + "/save.json")
	p.buy_booster("bounce")
	var q := new_profile(dir + "/save.json")
	eq(q.get_booster_count("bounce"), 1, "booster survives restart")
	q.consume_booster("bounce")
	eq(new_profile(dir + "/save.json").get_booster_count("bounce"), 0, "consumption survives restart")

func test_skin_buy_equip() -> void:
	var p := _rich_profile(1000)
	eq(p.get_owned_skins(), ["default"] as Array[String], "only default owned")
	eq(p.equip_skin("sunset"), false, "cannot equip an unowned skin")
	var r: Dictionary = p.buy_skin("sunset")
	eq(r.ok, true, "sunset bought")
	eq(r.cost, 400, "sunset price")
	eq(p.get_coins(), 600, "balance")
	eq(p.buy_skin("sunset").reason, "owned", "cannot buy twice")
	eq(p.get_coins(), 600, "not charged twice")
	eq(p.buy_skin("midnight").reason, "insufficient", "midnight too expensive")
	eq(p.buy_skin("gold").reason, "unknown", "unknown skin")
	eq(p.equip_skin("sunset"), true, "equip owned skin")
	eq(p.get_equipped_skin(), "sunset", "equipped")
	eq(p.equip_skin("default"), true, "back to default")

func test_star_skins_unlock_by_stars_only() -> void:
	var p := _rich_profile(5000)
	var r: Dictionary = p.buy_skin("mint")
	eq(r.reason, "stars_required", "star skin cannot be bought")
	eq(r.stars_required, 25, "requirement reported")
	eq(p.get_coins(), 5000, "no coins taken")
	eq(p.get_skin_info("mint").owned, false, "not owned yet")
	for level in range(1, 9):
		p.commit_level_result("s%d" % level, level, 3, 2)   # 24 stars
	eq(p.get_skin_info("mint").owned, false, "24 stars is not enough")
	p.commit_level_result("s9", 9, 1, 9)                  # 25 stars
	eq(p.get_total_stars(), 25, "25 stars")
	eq(p.get_skin_info("mint").owned, true, "mint unlocked at 25 stars")
	eq(p.equip_skin("mint"), true, "can equip star skin")
	eq(p.get_skin_info("festival").owned, false, "festival needs 75")

func test_skin_prices_from_config() -> void:
	var p := new_profile()
	eq(p.get_skin_info("sunset").cost, 400, "sunset")
	eq(p.get_skin_info("ocean").cost, 900, "ocean")
	eq(p.get_skin_info("midnight").cost, 1800, "midnight")
	eq(p.get_skin_info("festival").stars_required, 75, "festival stars")
	eq(p.get_skin_ids().size(), 8, "eight skins (the cannon ships 8 looks)")
	eq(p.get_skin_info("harbor").cost, 1200, "harbor")
	eq(p.get_skin_info("alpine").cost, 1500, "alpine")
