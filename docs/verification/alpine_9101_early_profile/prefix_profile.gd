extends SceneTree
## Stock profiling on exactly two solver depths with the original five-shot ammo override.

const Solver := preload("res://tests/gameplay/support/solver.gd")
const LEVEL := 9101
const FIXTURE := "res://tests/gameplay/levels/level_9101.json"
const FIXTURE_SHA := "11fd1e2b268caa1c84d0c618d84690aead71764796a81a3b0ac535a79a7061c6"
const AMMO := 5
const DEPTH := 2
const GOAL_OVERRIDE := 999


func _initialize() -> void:
	if OS.get_cmdline_user_args() != PackedStringArray(["9101", "5", "2"]):
		fail("Expected arguments: 9101 5 2")
		return
	if LevelLoader.level_path(LEVEL) != FIXTURE or FileAccess.get_sha256(FIXTURE) != FIXTURE_SHA:
		fail("Wrong installed lab fixture")
		return
	var loaded := LevelLoader.load_level(LEVEL, ProductCatalog.load_default())
	if not loaded["ok"]:
		fail("Invalid level data: %s" % [loaded["errors"]])
		return
	var level: LevelDefinition = loaded["level"]
	var supply := level.counting_item_count()
	if (level.id != LEVEL or level.items.size() != 27 or supply != 7
			or level.goal_required != 6 or level.three_star_max_shots != 5
			or level.two_star_max_shots != 8):
		fail("Unexpected fixture metadata")
		return

	var solver := Solver.new(self)
	solver.beam_width = 2
	solver.offsets_per_body = 3
	solver.extra_options = {"goal_required": GOAL_OVERRIDE, "base_shots_override": AMMO}
	var result: Dictionary = await solver.solve(LEVEL, DEPTH)
	if result.has("error"):
		fail("Stock solve error: %s" % [result["error"]])
		return
	var effective_goal := clampi(GOAL_OVERRIDE, 1, supply)
	if (result.get("required", 0) != effective_goal
			or solver.sims_run <= 0 or result.get("sims", 0) != solver.sims_run
			or solver.profile.size() > DEPTH or solver.profile.size() != solver.profile_left.size()):
		fail("Invalid stock solve accounting")
		return
	var rosters: Array = []
	for row in solver.profile_left:
		var items: Array[String] = []
		for token in row:
			items.append(str(token))
		rosters.append(items)
	print("PREFIX_PROFILE ", JSON.stringify({
		"level": LEVEL, "fixture_sha256": FIXTURE_SHA, "objects": level.items.size(),
		"counting_supply": supply, "raw_required": level.goal_required,
		"raw_stars": [level.three_star_max_shots, level.two_star_max_shots],
		"ammo_override": AMMO, "depth_cap": DEPTH, "goal_override": GOAL_OVERRIDE,
		"effective_goal": effective_goal, "beam_width": solver.beam_width,
		"offsets_per_body": solver.offsets_per_body, "batch_size": solver.batch_size,
		"max_candidates": solver.max_candidates, "jitter": solver.jitter,
		"jitter_seed": solver.jitter_seed, "simulations": solver.sims_run,
		"counts": solver.profile, "left_rosters": rosters,
	}))
	quit(0)


func fail(reason: String) -> void:
	printerr("PREFIX_PROFILE_ERROR ", reason)
	quit(2)
