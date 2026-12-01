extends SceneTree
## F9 diagnostic on the exact calibrated ordinary Alpine 111/9105 fixture.
## Use -- 9105. Read the ordered F9_* JSON records from stdout/stderr.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const LEVEL := 9105
const FIXTURE := "res://tests/gameplay/levels/level_9105.json"
const FIXTURE_SHA := "7c248c79e33dd695b8e4cafcbd729373efa14db74a0cb348db68cdf06c378365"
const PLAYTHROUGHS := 20
const AMMO := 12
const GOAL := 10
const SUPPLY := 11
const OBJECTS := 23
const THREE_STAR_CAP := 6
const TWO_STAR_CAP := 9
# Stock LevelSim applies this budget per initial or post-shot settle.
const MAX_TICKS := 6000
const MAX_WINS := 9
const MAX_THREE_STAR_WINS := 1
const OFFSETS := ["center", "left", "right", "low", "high"]


func _initialize() -> void:
	if OS.get_cmdline_user_args() != PackedStringArray(["9105"]):
		incomplete(0, 0, "Expected arguments: 9105")
		return
	if LevelLoader.level_path(LEVEL) != FIXTURE or FileAccess.get_sha256(FIXTURE) != FIXTURE_SHA:
		incomplete(0, 0, "Wrong installed lab fixture")
		return
	var sim := LevelSim.new(self)
	emit_row("F9_START", {
		"level": LEVEL, "fixture_sha256": FIXTURE_SHA, "mode": "lite", "objects": OBJECTS,
		"goal_required": GOAL, "counting_supply": SUPPLY, "ammo": AMMO,
		"three_star_cap": THREE_STAR_CAP, "two_star_cap": TWO_STAR_CAP,
		"first_seed": 1, "last_seed": PLAYTHROUGHS,
		"max_ticks_per_settle": MAX_TICKS, "offsets": OFFSETS,
	})
	var wins := 0
	var three_star_wins := 0
	for seed in range(1, PLAYTHROUGHS + 1):
		if Engine.time_scale != 1.0:
			incomplete(seed, seed - 1, "Engine time scale differs before a fresh play")
			return
		var run := sim.create(LEVEL)
		var result: Dictionary = await play(sim, run, seed)
		# Dispose of this entire world before creating the next one.
		var old_world := run.viewport
		run.free_sim()
		if is_instance_valid(old_world) and old_world.is_inside_tree():
			await old_world.tree_exited
		if result.has("error"):
			incomplete(seed, seed - 1, result["error"])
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


func play(sim: LevelSim, run: LevelSim.Sim, seed: int) -> Dictionary:
	await sim.run_all([run], MAX_TICKS)
	var game := run.game as Gameplay
	if not loaded(game) or run.ticks > MAX_TICKS or not game.is_ready_to_shoot():
		return {"error": "World did not load and settle to zero-shot READY"}
	var level: LevelDefinition = game.level
	if (level.id != LEVEL or level.items.size() != OBJECTS or level.counting_item_count() != SUPPLY
			or level.goal_required != GOAL or level.base_shots != AMMO
			or level.three_star_max_shots != THREE_STAR_CAP or level.two_star_max_shots != TWO_STAR_CAP
			or game.shots_used != 0 or game.shots_left != AMMO or game.tracker.removed_count() != 0
			or game.stars != 0):
		return {"error": "Unexpected starting controls"}
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	emit_row("F9_PLAY_START", {"seed": seed, "initial_state": "READY", "ready_ticks": run.ticks,
			"shots_used": 0, "shots_left": AMMO, "removed": 0})
	for ordinal in range(1, AMMO + 1):
		if not game.is_ready_to_shoot() or game.shots_used != ordinal - 1 or game.shots_left != AMMO - ordinal + 1:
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
		if (not fired or game.shots_used != ordinal or game.shots_left != AMMO - ordinal
				or game.flow.state != GameFlow.State.SHOT_IN_FLIGHT or not has_projectile):
			return {"error": "Sampled shot did not launch through stock Gameplay"}
		await sim.run_all([run], MAX_TICKS)
		if not loaded(game) or (run.ticks > MAX_TICKS and not game.is_finished()):
			return {"error": "Shot failed to settle within the stock watchdog"}
		if not game.is_finished() and not game.is_ready_to_shoot():
			return {"error": "Shot stopped outside READY or a terminal state"}
		var removed := game.tracker.removed_count()
		if game.shots_used != ordinal or game.shots_left != AMMO - ordinal or removed < before or removed > SUPPLY:
			return {"error": "Actual shot or goal accounting differs"}
		var state := GameFlow.state_name(game.flow.state)
		emit_row("F9_SHOT", {
			"seed": seed, "shot": ordinal, "fired": true, "settle_ticks": run.ticks,
			"state": state, "shots_used": game.shots_used, "shots_left": game.shots_left,
			"removed_before": before, "removed_after": removed, "stars": game.stars,
		})
		if game.is_finished():
			var won := game.flow.state == GameFlow.State.VICTORY
			var stars := StarEvaluator.evaluate(won, ordinal, THREE_STAR_CAP, TWO_STAR_CAP)
			if (game.stars != stars or (won and removed < GOAL)
					or (not won and (game.flow.state != GameFlow.State.DEFEAT
						or game.shots_left != 0 or removed >= GOAL))):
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
