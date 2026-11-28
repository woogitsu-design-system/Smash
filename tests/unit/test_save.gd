extends "res://tests/unit/unit_case.gd"
## SaveRepository: atomic write, backup, corrupt-file recovery, schema migration.

func test_atomic_write_leaves_no_tmp_and_valid_json() -> void:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	var p := new_profile(path)
	p.commit_level_result("a1", 1, 3, 2)
	check(FileAccess.file_exists(path), "main save exists")
	check(not FileAccess.file_exists(path + ".tmp"), "tmp file removed after rename")
	var res := JsonStore.read(path)
	check(res.ok, "main save is valid JSON")
	eq(res.data.get("schema_version"), SaveRepository.SCHEMA_VERSION, "schema version written")

func test_backup_holds_previous_state() -> void:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	var p := new_profile(path)
	p.commit_level_result("a1", 1, 3, 2)     # balance 425
	p.commit_level_result("a2", 2, 3, 2)     # balance 600
	var bak := JsonStore.read(path + ".bak")
	check(bak.ok, "backup exists and is valid")
	eq(bak.data.get("coins"), 425, "backup = state before the last write")
	eq(JsonStore.read(path).data.get("coins"), 600, "main = latest state")

func test_failed_write_keeps_previous_save() -> void:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	check(JsonStore.write_atomic(path, {"schema_version": 2, "coins": 111}), "first write ok")
	# A stale, half-written tmp file from a crash must not break or replace anything.
	write_text(path + ".tmp", "{ \"schema_version\": 2, \"coi")
	eq(JsonStore.read(path).data.get("coins"), 111, "main save untouched by stale tmp")
	check(JsonStore.write_atomic(path, {"schema_version": 2, "coins": 222}), "next write ok")
	eq(JsonStore.read(path).data.get("coins"), 222, "main save updated")
	check(not FileAccess.file_exists(path + ".tmp"), "tmp cleaned up")
	# Writing into a location that cannot be created fails without side effects.
	write_text(dir + "/blocker", "x")
	check(not JsonStore.write_atomic(dir + "/blocker/sub/save.json", {"a": 1}), "write into a file-as-dir path is refused")

func test_corrupt_main_recovers_from_backup() -> void:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	var p := new_profile(path)
	p.commit_level_result("a1", 1, 3, 2)     # 425 (backup after next write)
	p.commit_level_result("a2", 2, 2, 4)     # 575
	write_text(path, "{\"schema_version\": 2, \"coins\": 57")   # truncated write
	var q := new_profile(path)
	eq(q.get_load_status(), "recovered_backup", "status")
	eq(q.get_coins(), 425, "balance from backup")
	eq(q.get_best_stars(1), 3, "progress from backup")
	check(JsonStore.read(path).ok, "main save rewritten as valid JSON")
	check(FileAccess.file_exists(path + ".corrupt"), "corrupt file kept for diagnostics")

func test_corrupt_main_and_backup_fall_back_to_defaults() -> void:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	write_text(path, "this is not json")
	write_text(path + ".bak", "[1, 2, 3]")
	var p := new_profile(path)
	eq(p.get_load_status(), "recovered_defaults", "status")
	eq(p.get_coins(), 250, "default balance")
	eq(p.get_highest_unlocked_level(), 1, "default progress")
	check(JsonStore.read(path).ok, "fresh valid save written")

func test_garbage_shapes_are_rejected_or_sanitized() -> void:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	write_text(path, "")
	eq(new_profile(path).get_load_status(), "recovered_defaults", "empty file")
	write_text(path, "{\"hello\": 1}")
	DirAccess.remove_absolute(path + ".bak")
	eq(new_profile(path).get_load_status(), "recovered_defaults", "object without save fields")
	write_text(path, JSON.stringify({"schema_version": 2, "coins": -500, "highest_unlocked_level": "abc",
		"levels": {"1": {"best_stars": 99, "completed": true}, "x": 5, "2": "nope"},
		"upgrades": {"power": 77, "ammo": -3}, "inventory": {"boosters": {"heavy": -2, "burst": 3}, "skins": "all"},
		"equipped_skin": "does_not_exist", "chests_claimed": -1, "daily": [], "attempts": "?"}))
	DirAccess.remove_absolute(path + ".bak")
	var p := new_profile(path)
	eq(p.get_load_status(), "ok", "odd but parseable save loads")
	eq(p.get_coins(), 0, "negative balance clamped to 0")
	eq(p.get_best_stars(1), 3, "stars clamped to 3")
	eq(p.get_power_level(), 4, "power clamped to max tier")
	eq(p.get_ammo_level(), 0, "negative ammo level clamped")
	eq(p.get_booster_count("heavy"), 0, "negative booster count dropped")
	eq(p.get_booster_count("burst"), 3, "valid booster count kept")
	eq(p.get_equipped_skin(), "default", "unknown skin falls back to default")
	eq(p.get_highest_unlocked_level(), 2, "unlock derived from completed levels")

func test_newer_schema_is_not_overwritten_blindly() -> void:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	write_text(path, JSON.stringify({"schema_version": 999, "coins": 5}))
	var p := new_profile(path)
	eq(p.get_load_status(), "recovered_defaults", "unknown future schema is not trusted")
	check(read_text(path + ".corrupt").contains("999"), "the future save is preserved next to the new one")

func test_migration_from_schema_v1_example() -> void:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	# The DevKit example, byte for byte.
	var example := read_text("res://data/save_example.json")
	if example.is_empty():
		example = read_text("res://design/03_DATA/save_example.json")
	check(not example.is_empty(), "save_example.json readable")
	write_text(path, example)
	var p := new_profile(path)
	eq(p.get_load_status(), "migrated", "status")
	eq(p.get_coins(), 250, "coins kept")
	eq(p.get_highest_unlocked_level(), 1, "unlock kept")
	eq(p.get_equipped_skin(), "default", "skin kept")
	eq(p.repository.legacy_settings.get("language"), "pl", "v1 settings handed over")
	var on_disk: Dictionary = JsonStore.read(path).data
	eq(on_disk.get("schema_version"), 2, "file upgraded to schema 2")
	check(not on_disk.has("settings"), "settings block moved out of the save")
	check(on_disk.has("daily") and on_disk.has("attempts") and on_disk.has("chests_claimed"), "v2 fields added")

func test_migration_keeps_v1_progress() -> void:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	write_text(path, JSON.stringify({"schema_version": 1, "coins": 1234, "highest_unlocked_level": 4,
		"levels": {"1": {"best_stars": 3, "completed": true}, "2": {"best_stars": 2, "completed": true},
			"3": {"best_stars": 1, "completed": true}},
		"upgrades": {"power": 2, "ammo": 1}, "inventory": {"heavy": 2}, "equipped_skin": "default",
		"settings": {"music": false, "sfx": true, "haptics": true, "language": "en"}}))
	var p := new_profile(path)
	eq(p.get_load_status(), "migrated", "status")
	eq(p.get_coins(), 1234, "coins")
	eq(p.get_best_stars(2), 2, "stars")
	eq(p.get_total_stars(), 6, "total stars")
	eq(p.get_power_level(), 2, "power level")
	eq(p.get_bonus_shots(), 1, "ammo bonus")
	eq(p.get_booster_count("heavy"), 2, "flat v1 inventory mapped to boosters")
	eq(p.is_level_unlocked(4), true, "level 4 unlocked")
	eq(p.is_level_unlocked(5), false, "level 5 locked")
	eq(p.repository.legacy_settings.get("music"), false, "legacy music setting")
	# Loading again is a plain "ok" (migration ran once and was saved).
	eq(new_profile(path).get_load_status(), "ok", "second load needs no migration")

func test_restart_restores_everything() -> void:
	var dir := tmp_dir()
	var path := dir + "/save.json"
	var p := new_profile(path)
	p.commit_level_result("a1", 1, 3, 2)
	p.commit_level_result("a2", 2, 2, 4)
	p.buy_upgrade("power")
	p.buy_booster("heavy")
	var q := new_profile(path)
	eq(q.get_load_status(), "ok", "status")
	eq(q.get_coins(), p.get_coins(), "coins")
	eq(q.get_best_stars(1), 3, "stars L1")
	eq(q.get_best_stars(2), 2, "stars L2")
	eq(q.get_power_level(), 1, "power level")
	eq(q.get_booster_count("heavy"), 1, "booster count")
	eq(q.get_highest_unlocked_level(), 3, "unlock")
	eq(q.get_save_snapshot(), p.get_save_snapshot(), "identical save after round trip")
