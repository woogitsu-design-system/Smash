extends SceneTree
## Adapter for the frozen seed 120 / level 9109 full-scene prefix search.
## Usage: --headless --path <private project> --fixed-fps 60
##        -s res://tools/verification/run_prefix_search.gd -- <fresh absolute report path>

const PrefixSearch := preload("res://tools/verification/prefix_search.gd")
const CaseConfig := preload("res://tools/verification/transfer_case.gd")
const COUNTERS := ["search_simulations", "candidate_simulations", "exact_replays", "root_replays"]
const EXIT := {"provisional_win": 0, "exhausted": 1, "incomplete": 2}


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1 or not args[0].begins_with("/"):
		printerr("Expected one fresh absolute report path after --")
		quit(2)
		return
	var path := args[0].simplify_path()
	if not _fresh_path(path):
		printerr("Report path must be fresh in an existing directory: ", path)
		quit(2)
		return

	var report := {
		"status": "incomplete", "seed": CaseConfig.SEED, "level": CaseConfig.LEVEL_ID,
		"fixture_sha256": FileAccess.get_sha256(CaseConfig.FIXTURE_PATH),
		"required": CaseConfig.REQUIRED, "three_star_max_shots": CaseConfig.THREE_STAR_CAP,
		"target_depth": CaseConfig.TARGET_DEPTH,
		"target_window": [CaseConfig.MIN_DEPTH, CaseConfig.MAX_DEPTH],
		"opening_share_limit": CaseConfig.OPENING_LIMIT_PERCENT / 100.0,
		"max_consecutive_stalls": CaseConfig.MAX_CONSECUTIVE_STALLS,
		"beam": CaseConfig.BEAM_WIDTH, "offsets": CaseConfig.OFFSETS_PER_BODY,
		"batch_size": CaseConfig.BATCH_SIZE,
		"mode": "full", "hud": false, "shots": [], "prefix_counts": [], "depth_rows": [],
		"search_simulations": 0, "candidate_simulations": 0, "exact_replays": 0, "root_replays": 0,
	}
	if report["fixture_sha256"] != CaseConfig.FIXTURE_SHA256 \
			or LevelLoader.level_path(CaseConfig.LEVEL_ID) != CaseConfig.FIXTURE_PATH:
		_finish(path, report, "Expected the exact unshadowed lab fixture")
		return
	var loaded := LevelLoader.load_level(CaseConfig.LEVEL_ID, ProductCatalog.load_default())
	if not loaded["ok"]:
		_finish(path, report, "Frozen lab fixture did not load")
		return
	var level: LevelDefinition = loaded["level"]
	if not CaseConfig.matches_level(level):
		_finish(path, report, "Loaded fixture controls differ")
		return

	var solver := PrefixSearch.new(self)
	solver.beam_width = CaseConfig.BEAM_WIDTH
	solver.offsets_per_body = CaseConfig.OFFSETS_PER_BODY
	solver.batch_size = CaseConfig.BATCH_SIZE
	solver.jitter = CaseConfig.JITTER
	solver.jitter_seed = CaseConfig.JITTER_SEED
	solver.extra_options = {"lite": false, "hud": false}
	var result: Dictionary = await solver.solve_prefix()
	var error := _apply_result(report, result)
	if FileAccess.get_sha256(CaseConfig.FIXTURE_PATH) != CaseConfig.FIXTURE_SHA256 \
			or LevelLoader.level_path(CaseConfig.LEVEL_ID) != CaseConfig.FIXTURE_PATH:
		error = "Installed fixture changed during the search"
	_finish(path, report, error)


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
		if aims.size() < CaseConfig.MIN_DEPTH \
				or aims.size() > mini(CaseConfig.MAX_DEPTH, CaseConfig.THREE_STAR_CAP):
			return "Provisional route length is outside the frozen window"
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
