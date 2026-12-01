extends "res://tests/gameplay/support/solver.gd"
## Frozen experimental prefix-constrained full-scene search for Alpine 121/9107.
## Candidate snapshots predict eligibility. Only fresh exact states feed the beam.
## A provisional win still needs the ordinary independent all-prefix replay.

const LEVEL_ID := 9107
const REQUIRED := 8
const COUNTING_SUPPLY := 9
const MIN_DEPTH := 5
const MAX_DEPTH := 7
const OPENING_LIMIT_PERCENT := 65
const FIXTURE_PATH := "res://tests/gameplay/levels/level_9107.json"
const REASONS := ["unfired", "loss", "decreasing", "opening", "stall", "early_win",
	"non_three_star", "invalid_native"]


func _init(p_tree: SceneTree) -> void:
	super(p_tree)
	beam_width = 3
	batch_size = 40
	max_candidates = 150
	offsets_per_body = 1
	jitter = 0.0
	jitter_seed = 1
	extra_options = {"lite": false, "hud": false}


## Preserve the stock exact replay and add checks before reading its state.
func _state_of(s: LevelSim.Sim, shots: Array) -> Dictionary:
	var game: Node = s.game
	if (
		not is_instance_valid(game) or game.load_failed or game.level == null
		or game.tracker == null or game.flow == null
	):
		return {"ok": false, "error": "simulation failed to load"}
	# LevelSim.run_all ends a simulation when its stock 6000-tick limit is exceeded.
	if s.ticks > 6000:
		return {"ok": false, "error": "simulation exceeded the stock tick limit"}
	var state: Dictionary = super._state_of(s, shots)
	var ready: bool = game.flow.state == GameFlow.State.READY
	if (
		state["required"] != REQUIRED or state["removed"] < 0 or state["removed"] > COUNTING_SUPPLY
		or state["shots_used"] < 0 or state["shots_used"] > shots.size()
		or not is_finite(float(state["score"]))
		or not (ready or state["won"] or state["lost"])
		or (state["won"] and state["removed"] < REQUIRED)
		or (ready and state["removed"] >= REQUIRED)
	):
		return {"ok": false, "error": "simulation returned inconsistent fixture or flow state"}
	state["ready"] = ready
	return state


func _rejection(state: Dictionary, parent: Dictionary, depth: int, fired: bool) -> String:
	if not fired:
		return "unfired"
	if state["lost"]:
		return "loss"
	if state["removed"] < parent["removed"]:
		return "decreasing"
	if depth == 1 and 100 * state["removed"] > OPENING_LIMIT_PERCENT * REQUIRED:
		return "opening"
	if state["removed"] == parent["removed"] and parent["previous_stall"]:
		return "stall"
	if state["won"] and depth < MIN_DEPTH:
		return "early_win"
	if state["won"] and state["stars"] != 3:
		return "non_three_star"
	return ""


func _reason_counts() -> Dictionary:
	var counts := {}
	for reason: String in REASONS:
		counts[reason] = 0
	return counts


func _depth_row(depth: int, parents: int) -> Dictionary:
	return {
		"depth": depth, "parents": parents, "candidate_simulations": 0,
		"predicted_eligible": 0, "predicted_rejections": _reason_counts(),
		"exact_replays": 0, "exact_eligible": 0, "exact_rejections": _reason_counts(), "retained": 0,
	}


func _candidate_states(beam: Array, level: LevelDefinition, catalog: ProductCatalog, row: Dictionary) -> Dictionary:
	var children: Array = []
	var depth: int = row["depth"]
	for parent: Dictionary in beam:
		var candidates := _candidates(level, catalog, parent["snapshot"])
		for start in range(0, candidates.size(), batch_size):
			var batch: Array = []
			for index in range(start, mini(start + batch_size, candidates.size())):
				var s := sim.create(LEVEL_ID, parent["snapshot"], extra_options)
				s.shots = [candidates[index]]
				s.tag = candidates[index]
				batch.append(s)
			await sim.run_all(batch)
			sims_run += batch.size()
			row["candidate_simulations"] += batch.size()
			var error := ""
			for s: LevelSim.Sim in batch:
				var aims: Array = (parent["shots"] as Array).duplicate()
				aims.append(s.tag)
				var state := _state_of(s, aims)
				# This world restores a prefix and only queues the new aim. The stock
				# all_fired flag compares its local fired counter to the whole aim list.
				var reason := "invalid_native"
				if not state["ok"]:
					error = state["error"]
				elif state["shots_used"] < depth - 1:
					error = "candidate lost the restored shot count"
				else:
					reason = _rejection(state, parent, depth, s.fired >= 1 and state["shots_used"] == depth)
				if reason.is_empty():
					row["predicted_eligible"] += 1
					state.erase("snapshot")
					state["parent"] = parent
					children.append(state)
				else:
					row["predicted_rejections"][reason] += 1
				s.free_sim()
			await tree.process_frame
			if not error.is_empty():
				return {"children": children, "error": error}
	return {"children": children, "error": ""}


func _result(status: String, rows: Array, root_replays: int, route: Dictionary = {}, error: String = "") -> Dictionary:
	var candidates := 0
	var exact := 0
	for row: Dictionary in rows:
		candidates += int(row["candidate_simulations"])
		exact += int(row["exact_replays"])
	var result := {
		"status": status, "shots": route.get("shots", []), "prefix_counts": route.get("prefix_counts", []),
		"depth_rows": rows, "search_simulations": sims_run, "candidate_simulations": candidates,
		"exact_replays": exact, "root_replays": root_replays,
	}
	if not error.is_empty():
		result["error"] = error
	return result


func solve_prefix() -> Dictionary:
	sims_run = 0
	var catalog := ProductCatalog.load_default()
	var loaded := LevelLoader.load_level(LEVEL_ID, catalog)
	var rows: Array = []
	if not loaded["ok"]:
		return _result("incomplete", rows, 0, {}, "frozen fixture could not be loaded")
	var level: LevelDefinition = loaded["level"]
	if (
		level.source_path != FIXTURE_PATH or level.goal_type != "remove_tagged"
		or level.goal_required != REQUIRED or level.counting_item_count() != COUNTING_SUPPLY
		or level.three_star_max_shots != MAX_DEPTH or level.base_shots != 14 or level.items.size() != 37
		or level.turn_step_degrees != 0 or not level.ball_sequence.is_empty() or level.has_protected()
	):
		return _result("incomplete", rows, 0, {}, "loaded fixture controls differ")
	var root: Dictionary = await replay(LEVEL_ID, [])
	var root_replays := sims_run
	if not root["ok"]:
		return _result("incomplete", rows, root_replays, {}, root["error"])
	if not root["ready"] or root["shots_used"] != 0 or root["removed"] != 0 or not root["all_fired"]:
		return _result("incomplete", rows, root_replays, {}, "root is not exact zero-shot zero-removal READY")
	root["prefix_counts"] = []
	root["previous_stall"] = false
	var beam: Array = [root]
	for depth in range(1, MAX_DEPTH + 1):
		var row := _depth_row(depth, beam.size())
		rows.append(row)
		var evaluated: Dictionary = await _candidate_states(beam, level, catalog, row)
		if not evaluated["error"].is_empty():
			return _result("incomplete", rows, root_replays, {}, evaluated["error"])
		var children: Array = evaluated["children"]
		# Exactly the stock ordering on the eligible subset.
		children.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
			if a["won"] != b["won"]:
				return a["won"]
			if a["removed"] != b["removed"]:
				return a["removed"] > b["removed"]
			return a["score"] > b["score"])
		var next_beam: Array = []
		var tried := 0
		for child: Dictionary in children:
			if tried >= beam_width + 2 or next_beam.size() >= beam_width:
				break
			tried += 1
			var before := sims_run
			var exact: Dictionary = await replay(LEVEL_ID, child["shots"])
			row["exact_replays"] += sims_run - before
			if not exact["ok"]:
				row["exact_rejections"]["invalid_native"] += 1
				return _result("incomplete", rows, root_replays, {}, exact["error"])
			var parent: Dictionary = child["parent"]
			var reason := _rejection(exact, parent, depth, exact["all_fired"] and exact["shots_used"] == depth)
			if not reason.is_empty():
				row["exact_rejections"][reason] += 1
				continue
			row["exact_eligible"] += 1
			var counts: Array = (parent["prefix_counts"] as Array).duplicate()
			counts.append(exact["removed"])
			exact["prefix_counts"] = counts
			exact["previous_stall"] = exact["removed"] == parent["removed"]
			if exact["won"]:
				return _result("provisional_win", rows, root_replays, exact)
			next_beam.append(exact)
			row["retained"] += 1
		if next_beam.is_empty():
			break
		beam = next_beam
	return _result("exhausted", rows, root_replays)
