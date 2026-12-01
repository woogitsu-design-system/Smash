extends SceneTree
## Stock profile controls with a private completed-depth certificate cutoff.

const Solver := preload("res://tools/verification/early_stop_trial/certificate_solver.gd")
const LEVEL := 9119
const FIXTURE := "res://tests/gameplay/levels/level_9119.json"
const FIXTURE_SHA := "ddaacc9ee399b754112a81fec80dfe454e331903c49927fda038ae6583cc8bab"
const AMMO := 9
const DEPTH := 9
const GOAL_OVERRIDE := 999


func _initialize() -> void:
	if OS.get_cmdline_user_args() != PackedStringArray(["9119", "9", "9"]):
		fail("Expected arguments: 9119 9 9")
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
	if (level.id != LEVEL or level.items.size() != 28 or supply != 5
			or level.goal_required != 4 or level.three_star_max_shots != 9
			or level.two_star_max_shots != 12):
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
	print("CERTIFICATE_PROFILE ", JSON.stringify({
		"level": LEVEL, "fixture_sha256": FIXTURE_SHA, "objects": level.items.size(),
		"counting_supply": supply, "raw_required": level.goal_required,
		"raw_stars": [level.three_star_max_shots, level.two_star_max_shots],
		"ammo_override": AMMO, "depth_cap": DEPTH, "goal_override": GOAL_OVERRIDE,
		"effective_goal": effective_goal, "beam_width": solver.beam_width,
		"offsets_per_body": solver.offsets_per_body, "batch_size": solver.batch_size,
		"max_candidates": solver.max_candidates, "jitter": solver.jitter,
		"jitter_seed": solver.jitter_seed, "simulations": solver.sims_run,
		"counts": solver.profile, "left_rosters": rosters,
		"certificate_depth": solver.certificate_depth,
		"stock_solved": result.get("solved", false),
	}))
	quit(0)


func fail(reason: String) -> void:
	printerr("CERTIFICATE_PROFILE_ERROR ", reason)
	quit(2)
