extends SceneTree
## Run one arm of the full-scene prefix policy ablation on an ordinary lab fixture.
## Usage: --headless --path <private project> --fixed-fps 60
##        -s res://tools/verification/run_ablation_prefix_solver.gd --
##        <lab level ID> <target depth> <fixture SHA-256> <fresh absolute report path> <on|off>

const PrefixSearch := preload("res://tools/verification/ablation_prefix_solver.gd")
const MAX_TARGET_DEPTH := 9223372036854775806  # T + 1 must be representable.
const COUNTERS := ["search_simulations", "candidate_simulations", "exact_replays", "root_replays"]
const EXIT := {"provisional_win": 0, "exhausted": 1, "incomplete": 2}


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 5 or not args[3].begins_with("/"):
		printerr("Expected lab level ID, target depth, fixture SHA-256, fresh absolute report path and on|off after --")
		quit(2)
		return
	var path := args[3].simplify_path()
	if not _fresh_path(path):
		printerr("Report path must be fresh in an existing directory: ", path)
		quit(2)
		return
	var level_id := _canonical_positive_int(args[0])
	var target_depth := _canonical_positive_int(args[1])
	var expected_sha := args[2]
	var prefix_policy := args[4]
	if prefix_policy != "on" and prefix_policy != "off":
		printerr("Expected prefix policy on or off")
		quit(2)
		return
	if not LevelLoader.is_lab_id(level_id) or target_depth == 0 \
			or target_depth > MAX_TARGET_DEPTH or not _is_sha256(expected_sha):
		printerr("Expected a canonical lab level ID, positive target depth and lowercase SHA-256")
		quit(2)
		return

	var name := LevelLoader.file_name(level_id)
	var fixture := "%s/%s" % [LevelLoader.FIXTURE_DIR, name]
	var shadow := "%s/%s" % [LevelLoader.LEVEL_DIR, name]
	var report := {
		"status": "incomplete", "level": level_id, "fixture_sha256": FileAccess.get_sha256(fixture),
		"required": 0, "counting_supply": 0, "goal_type": "", "three_star_max_shots": 0,
		"target_depth": target_depth, "target_window": [target_depth - 1, target_depth + 1],
		"opening_share_limit": PrefixSearch.OPENING_LIMIT_PERCENT / 100.0,
		"max_consecutive_stalls": PrefixSearch.MAX_CONSECUTIVE_STALLS,
		"beam": PrefixSearch.BEAM_WIDTH, "offsets": PrefixSearch.OFFSETS_PER_BODY,
		"batch_size": PrefixSearch.BATCH_SIZE,
		"mode": "full", "hud": false, "prefix_policy": prefix_policy,
		"shots": [], "prefix_counts": [], "depth_rows": [],
		"search_simulations": 0, "candidate_simulations": 0, "exact_replays": 0, "root_replays": 0,
	}
	if not _fixture_matches(level_id, fixture, shadow, expected_sha):
		_finish(path, report, "Expected the exact unshadowed lab fixture")
		return
	var catalog := ProductCatalog.load_default()
	var loaded := LevelLoader.load_level(level_id, catalog)
	if not loaded["ok"]:
		_finish(path, report, "Lab fixture did not load")
		return
	var level: LevelDefinition = loaded["level"]
	report["required"] = level.goal_required
	report["counting_supply"] = level.counting_item_count()
	report["goal_type"] = level.goal_type
	report["three_star_max_shots"] = level.three_star_max_shots
	if level.id != level_id or level.source_path != fixture:
		_finish(path, report, "Loaded fixture identity or source path differs")
		return
	if level.turn_step_degrees != 0 or not level.ball_sequence.is_empty() or level.has_protected():
		_finish(path, report, "Expected a lab fixture without turntable steps, granted balls or protected items")
		return
	if target_depth - 1 > level.three_star_max_shots:
		_finish(path, report, "Target depth window does not intersect the three-star shot cap")
		return

	var solver := PrefixSearch.new(self)
	var result: Dictionary = await solver.solve_prefix(level, catalog, target_depth, prefix_policy == "on")
	var error := _apply_result(report, result)
	if not _fixture_matches(level_id, fixture, shadow, expected_sha):
		error = "Installed fixture or resolved path changed during the search"
	_finish(path, report, error)


func _canonical_positive_int(text: String) -> int:
	if not text.is_valid_int():
		return 0
	var value := text.to_int()
	return value if value > 0 and str(value) == text else 0


func _is_sha256(text: String) -> bool:
	if text.length() != 64:
		return false
	for index in text.length():
		if "0123456789abcdef".find(text[index]) < 0:
			return false
	return true


func _fixture_matches(level_id: int, fixture: String, shadow: String, expected_sha: String) -> bool:
	LevelLoader.reload_index()
	return _fresh_path(shadow) and LevelLoader.level_path(level_id) == fixture \
		and FileAccess.get_sha256(fixture) == expected_sha


func _apply_result(report: Dictionary, result: Dictionary) -> String:
	for name: String in COUNTERS:
		var value: Variant = result.get(name)
		if not (value is int) or value < 0:
			return "Invalid search result counter: %s" % name
		report[name] = value
	var rows: Variant = result.get("depth_rows")
	if not (rows is Array):
		return "Invalid search result depth rows"
	report["depth_rows"] = rows

	var status: Variant = result.get("status")
	if not (status is String) or not EXIT.has(status):
		return "Invalid search result status"
	if status == "incomplete":
		var detail := str(result.get("error", ""))
		return detail if not detail.is_empty() else "Prefix search returned incomplete"
	var aims: Variant = result.get("shots")
	var counts: Variant = result.get("prefix_counts")
	if not (aims is Array and counts is Array) or aims.size() != counts.size():
		return "Invalid search result aims or prefix counts"
	if status == "provisional_win":
		var window: Array = report["target_window"]
		var minimum := maxi(1, window[0]) if report["prefix_policy"] == "on" else 1
		if aims.size() < minimum or aims.size() > mini(window[1], report["three_star_max_shots"]):
			return "Provisional route length is outside the search bounds"
	elif not aims.is_empty():
		return "Exhausted search returned a route"

	var encoded_aims := []
	for index in aims.size():
		var aim: Variant = aims[index]
		var count: Variant = counts[index]
		if not (aim is Vector3) or not aim.is_finite() or not (count is int) or count < 0:
			return "Invalid aim or prefix count at shot %d" % (index + 1)
		encoded_aims.append([aim.x, aim.y, aim.z])
	report["shots"] = encoded_aims
	report["prefix_counts"] = counts
	report["status"] = status
	return ""


func _fresh_path(path: String) -> bool:
	var parent := DirAccess.open(path.get_base_dir())
	return parent != null and not parent.is_link(path.get_file()) \
		and not FileAccess.file_exists(path) and not DirAccess.dir_exists_absolute(path)


func _finish(path: String, report: Dictionary, error: String) -> void:
	if not error.is_empty():
		report["status"] = "incomplete"
		report["error"] = error
		report["shots"] = []
		report["prefix_counts"] = []
	if not _fresh_path(path):
		printerr("Report destination became unavailable: ", path)
		quit(2)
		return
	var output := FileAccess.open(path, FileAccess.WRITE)
	if output == null:
		printerr("Could not open prefix search report: ", FileAccess.get_open_error())
		quit(2)
		return
	output.store_string(JSON.stringify(report, " ", true, true) + "\n")
	output.flush()
	var write_error := output.get_error()
	output.close()
	if write_error != OK:
		printerr("Could not write prefix search report: ", write_error)
		quit(2)
		return
	print("PREFIX_SEARCH ", report["status"])
	quit(EXIT[report["status"]])
