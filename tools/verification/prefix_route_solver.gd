extends "res://tests/gameplay/support/solver.gd"
## Prefix-constrained full-scene search for a validated ordinary lab fixture.
## Candidate snapshots predict eligibility. Only fresh exact states feed the beam.
## A provisional win still needs the ordinary independent all-prefix replay.

const BEAM_WIDTH := 3
const BATCH_SIZE := 40
const MAX_CANDIDATES := 150
const OFFSETS_PER_BODY := 1
const JITTER := 0.0
const JITTER_SEED := 1
const OPENING_LIMIT_PERCENT := 65
const MAX_CONSECUTIVE_STALLS := 1
const REASONS := ["unfired", "loss", "decreasing", "opening", "stall", "early_win",
	"non_three_star", "invalid_native"]

var trace_shortlist: bool = false

# The inherited replay calls our state observer, including for the exact root.
var _required: int
var _counting_supply: int


func _init(p_tree: SceneTree) -> void:
	super(p_tree)
	beam_width = BEAM_WIDTH
	batch_size = BATCH_SIZE
	max_candidates = MAX_CANDIDATES
	offsets_per_body = OFFSETS_PER_BODY
	jitter = JITTER
	jitter_seed = JITTER_SEED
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
		state["required"] != _required or state["removed"] < 0 or state["removed"] > _counting_supply
		or state["shots_used"] < 0 or state["shots_used"] > shots.size()
		or not is_finite(float(state["score"]))
		or not (ready or state["won"] or state["lost"])
		or (state["won"] and state["removed"] < _required)
		or (ready and state["removed"] >= _required)
	):
		return {"ok": false, "error": "simulation returned inconsistent fixture or flow state"}
	state["ready"] = ready
	return state


func _rejection(state: Dictionary, parent: Dictionary, depth: int, min_depth: int, fired: bool) -> String:
	if not fired:
		return "unfired"
	if state["lost"]:
		return "loss"
	if state["removed"] < parent["removed"]:
		return "decreasing"
	if depth == 1 and 100 * state["removed"] > OPENING_LIMIT_PERCENT * _required:
		return "opening"
	if state["removed"] == parent["removed"] and parent["previous_stall"]:
		return "stall"
	if state["won"] and depth < min_depth:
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
	var row := {
		"depth": depth, "parents": parents, "candidate_simulations": 0,
		"predicted_eligible": 0, "predicted_rejections": _reason_counts(),
		"exact_replays": 0, "exact_eligible": 0, "exact_rejections": _reason_counts(), "retained": 0,
	}
	if trace_shortlist:
		row["witnesses"] = {"first_predicted_early_win": null, "exact_attempts": []}
	return row


func _witness_shots(shots: Array) -> Array:
	var encoded: Array = []
	for aim: Vector3 in shots:
		encoded.append([aim.x, aim.y, aim.z])
	return encoded


func _candidate_states(
	beam: Array, level: LevelDefinition, catalog: ProductCatalog, row: Dictionary, min_depth: int
) -> Dictionary:
	var children: Array = []
	var depth: int = row["depth"]
	for parent: Dictionary in beam:
		var candidates := _candidates(level, catalog, parent["snapshot"])
		for start in range(0, candidates.size(), batch_size):
			var batch: Array = []
			for index in range(start, mini(start + batch_size, candidates.size())):
				var s := sim.create(level.id, parent["snapshot"], extra_options)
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
					reason = _rejection(state, parent, depth, min_depth, s.fired >= 1 and state["shots_used"] == depth)
				if reason.is_empty():
					row["predicted_eligible"] += 1
					state.erase("snapshot")
					state["parent"] = parent
					children.append(state)
				else:
					row["predicted_rejections"][reason] += 1
					if (
						trace_shortlist and reason == "early_win"
						and row["witnesses"]["first_predicted_early_win"] == null
					):
						var counts: Array = (parent["prefix_counts"] as Array).duplicate()
						counts.append(state["removed"])
						row["witnesses"]["first_predicted_early_win"] = {
							"shots": _witness_shots(aims), "prefix_counts": counts,
						}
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


func solve_prefix(level: LevelDefinition, catalog: ProductCatalog, target_depth: int) -> Dictionary:
	sims_run = 0
	var rows: Array = []
	if level == null or catalog == null or target_depth < 1:
		return _result("incomplete", rows, 0, {}, "expected a loaded fixture and positive target depth")
	_required = level.goal_required
	_counting_supply = level.counting_item_count()
	if _required < 1 or _required > _counting_supply or level.three_star_max_shots < 1:
		return _result("incomplete", rows, 0, {}, "loaded fixture has invalid goal or three-star cap")
	var min_depth := target_depth - 1
	var max_depth := level.three_star_max_shots
	# Clip to the authored cap before adding one to the target.
	if target_depth < max_depth:
		max_depth = target_depth + 1
	var root: Dictionary = await replay(level.id, [])
	var root_replays := sims_run
	if not root["ok"]:
		return _result("incomplete", rows, root_replays, {}, root["error"])
	if not root["ready"] or root["shots_used"] != 0 or root["removed"] != 0 or not root["all_fired"]:
		return _result("incomplete", rows, root_replays, {}, "root is not exact zero-shot zero-removal READY")
	root["prefix_counts"] = []
	root["previous_stall"] = false
	var beam: Array = [root]
	for depth_index: int in max_depth:
		var depth := depth_index + 1
		var row := _depth_row(depth, beam.size())
		rows.append(row)
		var evaluated: Dictionary = await _candidate_states(beam, level, catalog, row, min_depth)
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
			var exact: Dictionary = await replay(level.id, child["shots"])
			row["exact_replays"] += sims_run - before
			var witness: Dictionary
			if trace_shortlist:
				witness = {
					"shots": _witness_shots(child["shots"]), "predicted_removed": child["removed"],
					"exact_removed": null, "outcome": "invalid_native",
				}
				row["witnesses"]["exact_attempts"].append(witness)
			if not exact["ok"]:
				row["exact_rejections"]["invalid_native"] += 1
				return _result("incomplete", rows, root_replays, {}, exact["error"])
			var parent: Dictionary = child["parent"]
			var reason := _rejection(exact, parent, depth, min_depth, exact["all_fired"] and exact["shots_used"] == depth)
			if trace_shortlist:
				witness["exact_removed"] = exact["removed"]
				witness["outcome"] = reason if not reason.is_empty() else (
					"provisional_win" if exact["won"] else "retained"
				)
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
