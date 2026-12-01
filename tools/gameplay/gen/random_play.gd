extends SceneTree
## Optional F9 diagnostic on a calibrated Alpine lab fixture.
## Use -- ID SHA256 REQUIRED [holdout]. Read the ordered F9_* JSON records from stdout/stderr.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const FIRST_LEVEL := 9100
const LAST_LEVEL := 9119
const PLAYTHROUGHS := 20
const HOLDOUT_FIRST_SEED := 21
# Stock LevelSim applies this budget per initial or post-shot settle.
const MAX_TICKS := 6000
const MAX_WINS := 9
const MAX_THREE_STAR_WINS := 1
const OFFSETS := ["center", "left", "right", "low", "high"]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if (args.size() < 3 or args.size() > 4 or (args.size() == 4 and args[3] != "holdout")
			or not args[0].is_valid_int() or not args[2].is_valid_int()):
		incomplete(0, 0, "Expected arguments: ID SHA256 REQUIRED [holdout]")
		return
	var first_seed := HOLDOUT_FIRST_SEED if args.size() == 4 else 1
	var last_seed := first_seed + PLAYTHROUGHS - 1
	var id := int(args[0])
	var fixture_sha := args[1].to_lower()
	var required := int(args[2])
	if (id < FIRST_LEVEL or id > LAST_LEVEL or required < 1
			or fixture_sha.length() != 64 or not fixture_sha.is_valid_hex_number()):
		incomplete(0, 0, "Expected an Alpine lab level, a SHA-256 digest and a positive required goal")
		return
	var fixture := "%s/%s" % [LevelLoader.FIXTURE_DIR, LevelLoader.file_name(id)]
	if (LevelLoader.level_ids().has(id) or LevelLoader.level_path(id) != fixture
			or FileAccess.get_sha256(fixture) != fixture_sha):
		incomplete(0, 0, "Wrong installed lab fixture")
		return
	var level_result := LevelLoader.load_path(fixture, ProductCatalog.load_default())
	if not level_result.ok:
		incomplete(0, 0, "Invalid installed lab fixture")
		return
	var level: LevelDefinition = level_result.level
	if (level.id != id or level.world != "alpine" or level.goal_required != required
			or level.has_protected() or level.turn_step_degrees != 0 or not level.ball_sequence.is_empty()):
		incomplete(0, 0, "Lab fixture differs from the requested ordinary Alpine controls")
		return
	var sim := LevelSim.new(self)
	emit_row("F9_START", {
		"level": id, "fixture_sha256": fixture_sha, "mode": "lite", "objects": level.items.size(),
		"goal_required": required, "counting_supply": level.counting_item_count(), "ammo": level.base_shots,
		"three_star_cap": level.three_star_max_shots, "two_star_cap": level.two_star_max_shots,
		"first_seed": first_seed, "last_seed": last_seed,
		"max_ticks_per_settle": MAX_TICKS, "offsets": OFFSETS,
	})
	var wins := 0
	var three_star_wins := 0
	for seed in range(first_seed, last_seed + 1):
		if Engine.time_scale != 1.0:
			incomplete(seed, seed - first_seed, "Engine time scale differs before a fresh play")
			return
		var run := sim.create(id)
		var result: Dictionary = await play(sim, run, seed, level)
		# Dispose of this entire world before creating the next one.
		var old_world := run.viewport
		run.free_sim()
		if is_instance_valid(old_world) and old_world.is_inside_tree():
			await old_world.tree_exited
		if result.has("error"):
			incomplete(seed, seed - first_seed, result["error"])
			return
		if result["won"]:
			wins += 1
			if result["stars"] == 3:
				three_star_wins += 1
		emit_row("F9_PLAY", result)
	emit_row("F9_END", {
		"completed": PLAYTHROUGHS, "wins": wins, "three_star_wins": three_star_wins,
		"max_wins": MAX_WINS, "max_three_star_wins": MAX_THREE_STAR_WINS,
		"passed": wins <= MAX_WINS and three_star_wins <= MAX_THREE_STAR_WINS,
	})
	quit(0)


func play(sim: LevelSim, run: LevelSim.Sim, seed: int, expected: LevelDefinition) -> Dictionary:
	await sim.run_all([run], MAX_TICKS)
	var game := run.game as Gameplay
	if not loaded(game) or run.ticks > MAX_TICKS or not game.is_ready_to_shoot():
		return {"error": "World did not load and settle to zero-shot READY"}
	var level: LevelDefinition = game.level
	var ammo := expected.base_shots
	var supply := expected.counting_item_count()
	var required := expected.goal_required
	if (level.source_path != expected.source_path or level.id != expected.id or level.world != expected.world
			or level.goal_type != expected.goal_type or level.goal_required != required
			or level.items.size() != expected.items.size() or level.counting_item_count() != supply
			or level.base_shots != ammo or level.three_star_max_shots != expected.three_star_max_shots
			or level.two_star_max_shots != expected.two_star_max_shots or level.has_protected()
			or level.turn_step_degrees != 0 or not level.ball_sequence.is_empty()
			or not game.lite or game.hud != null or game.energy_multiplier != 1.0 or not game.selected_booster.is_empty()
			or game.shots_used != 0 or game.shots_left != ammo or game.tracker.removed_count() != 0 or game.stars != 0):
		return {"error": "Unexpected starting controls"}
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	emit_row("F9_PLAY_START", {"seed": seed, "initial_state": "READY", "ready_ticks": run.ticks,
			"shots_used": 0, "shots_left": ammo, "removed": 0})
	for ordinal in range(1, ammo + 1):
		if not game.is_ready_to_shoot() or game.shots_used != ordinal - 1 or game.shots_left != ammo - ordinal + 1:
			return {"error": "Expected a legal READY state at the shot boundary"}
		var roster := eligible_bodies(game)
		if roster.is_empty():
			return {"error": "No eligible target in READY"}
		var ids: Array[String] = []
		for candidate in roster:
			ids.append(candidate.item_id)
		var body_index := rng.randi_range(0, roster.size() - 1)
		var offset_index := rng.randi_range(0, OFFSETS.size() - 1)
		var body: ProductBody = roster[body_index]
		var item_profile := game.catalog.get_profile(body.product_id)
		var dims: Vector3 = item_profile["dimensions"]
		var pose := body.global_transform
		var point := offset_aim(pose, dims, offset_index)
		if not point.is_finite() or not dims.is_finite() or not pose.basis.is_finite():
			return {"error": "Sampled nonfinite aim geometry"}
		emit_row("F9_AIM", {
			"seed": seed, "shot": ordinal, "eligible_ids": ids, "body_index": body_index,
			"item_id": body.item_id, "product_id": body.product_id, "offset_index": offset_index,
			"offset": OFFSETS[offset_index], "origin": xyz(pose.origin),
			"basis_columns": [xyz(pose.basis.x), xyz(pose.basis.y), xyz(pose.basis.z)],
			"dimensions": xyz(dims), "aim": xyz(point),
		})
		var before := game.tracker.removed_count()
		var fired := game.fire_at(point)
		var has_projectile := is_instance_valid(game.projectile)
		emit_row("F9_LAUNCH", {
			"seed": seed, "shot": ordinal, "fired": fired, "has_projectile": has_projectile,
			"state": GameFlow.state_name(game.flow.state), "shots_used": game.shots_used,
			"shots_left": game.shots_left,
		})
		if (not fired or game.shots_used != ordinal or game.shots_left != ammo - ordinal
				or game.flow.state != GameFlow.State.SHOT_IN_FLIGHT or not has_projectile or game.projectile.variant != "normal"):
			return {"error": "Sampled shot did not launch through stock Gameplay"}
		await sim.run_all([run], MAX_TICKS)
		if not loaded(game) or (run.ticks > MAX_TICKS and not game.is_finished()):
			return {"error": "Shot failed to settle within the stock watchdog"}
		if not game.is_finished() and not game.is_ready_to_shoot():
			return {"error": "Shot stopped outside READY or a terminal state"}
		var removed := game.tracker.removed_count()
		if game.shots_used != ordinal or game.shots_left != ammo - ordinal or removed < before or removed > supply:
			return {"error": "Actual shot or goal accounting differs"}
		var state := GameFlow.state_name(game.flow.state)
		emit_row("F9_SHOT", {
			"seed": seed, "shot": ordinal, "fired": true, "settle_ticks": run.ticks,
			"state": state, "shots_used": game.shots_used, "shots_left": game.shots_left,
			"removed_before": before, "removed_after": removed, "stars": game.stars,
		})
		if game.is_finished():
			var won := game.flow.state == GameFlow.State.VICTORY
			var stars := StarEvaluator.evaluate(won, ordinal, expected.three_star_max_shots, expected.two_star_max_shots)
			if (game.stars != stars or (won and removed < required)
					or (not won and (game.flow.state != GameFlow.State.DEFEAT
						or game.shots_left != 0 or removed >= required))):
				return {"error": "Incoherent terminal Gameplay state"}
			return {
				"seed": seed, "state": state, "won": won, "stars": game.stars,
				"shots_used": game.shots_used, "shots_left": game.shots_left, "removed": removed,
			}
	return {"error": "Gameplay did not produce a terminal result by ammo exhaustion"}


func loaded(game: Gameplay) -> bool:
	return is_instance_valid(game) and not game.load_failed and game.level != null and game.tracker != null


func eligible_bodies(game: Gameplay) -> Array[ProductBody]:
	var roster: Array[ProductBody] = []
	# Match stock candidate eligibility in authored order. Its height guard does
	# not establish that a body is supported by, or inside the rim of, the deck.
	for item in game.level.items:
		if not is_instance_valid(game.bodies_by_id.get(item.id)):
			continue
		var body: ProductBody = game.bodies_by_id[item.id]
		if (not body.is_inside_tree() or body.is_destroyed
				or game.tracker.is_gone(item.id) or body.global_position.y < game.level.platform_top_y - 0.1):
			continue
		roster.append(body)
	return roster


func offset_aim(pose: Transform3D, dims: Vector3, index: int) -> Vector3:
	# Same center and projected half extents as Solver._candidates at five offsets.
	# Each body/offset pair is draw-eligible even when another pair has the same aim.
	var b := pose.basis
	var hx := 0.5 * (absf(b.x.x) * dims.x + absf(b.y.x) * dims.y + absf(b.z.x) * dims.z)
	var hy := 0.5 * (absf(b.x.y) * dims.x + absf(b.y.y) * dims.y + absf(b.z.y) * dims.z)
	var center := pose.origin
	var points: Array[Vector3] = [center, center + Vector3(-hx * 0.6, 0, 0), center + Vector3(hx * 0.6, 0, 0),
			center + Vector3(0, -hy * 0.6, 0), center + Vector3(0, hy * 0.6, 0)]
	return points[index]


func xyz(value: Vector3) -> Array:
	return [value.x, value.y, value.z]


func emit_row(label: String, data: Dictionary) -> void:
	print(label, " ", JSON.stringify(data, "", true, true))


func incomplete(seed: int, completed: int, reason: String) -> void:
	printerr("F9_INCOMPLETE ", JSON.stringify({"seed": seed, "completed": completed, "reason": reason}))
	quit(2)
