extends RefCounted
## Automated shot search used to prove that a level can be won (and won with 3 stars)
## by the BASE cannon: energy multiplier 1.0, no bonus shots, no boosters.
##
## Level-granted special balls (`ball_sequence`) need no handling here: Gameplay picks the ball from the
## shot number (`shots_used + 1`), which every snapshot carries, so a candidate shot fired from a restored
## state and the final from-scratch replay both get the level's ball. A solution stays a list of aim points.
##
## Beam search over shot sequences. Candidate shots are aimed at the products that are
## still on the table (centre and a few offsets). Candidates are evaluated in parallel
## from a snapshot of the settled state; every state kept in the beam — and the final
## answer — is re-simulated from a fresh level through the real game flow, so a
## reported solution is always an exact, reproducible replay.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")

var sim: LevelSim
var tree: SceneTree
var beam_width: int = 3
var batch_size: int = 40
var max_candidates: int = 150
var offsets_per_body: int = 5      ## 1 = centres only, 3 = +left/right, 5 = +low/high
var jitter: float = 0.0            ## metres of deterministic candidate jitter (robustness runs)
var jitter_seed: int = 1
var verbose: bool = false
var sims_run: int = 0
var extra_options: Dictionary = {}  ## passed to every simulated Gameplay (e.g. {"goal_required": 99} for profiling)
var profile: Array = []            ## best exact removed count after each shot of the last solve()
var profile_left: Array = []       ## ... and what was still on the table in that state ("id:product")
var capture_profile_witnesses: bool = false
var profile_witnesses: Dictionary = {}  ## exact replay that set each depth's recorded maximum
const CRACKED_CRATE_BONUS := 3.0   ## tie-break score for a cracked (first crumble stage) wooden crate, see _score()


func _init(p_tree: SceneTree) -> void:
	tree = p_tree
	sim = LevelSim.new(p_tree)


## Replay a full shot sequence from a fresh level. Returns the exact resulting state.
func replay(level_id: int, shots: Array) -> Dictionary:
	var s := sim.create(level_id, {}, extra_options)
	if s.game.load_failed:
		s.free_sim()
		return {"ok": false, "error": "level failed to load"}
	s.shots = shots.duplicate()
	await sim.run_all([s])
	sims_run += 1
	var st := _state_of(s, shots)
	s.free_sim()
	return st


func _state_of(s: LevelSim.Sim, shots: Array) -> Dictionary:
	var g := s.game
	var won: bool = g.flow.state == GameFlow.State.VICTORY
	var lost: bool = g.flow.state == GameFlow.State.DEFEAT
	var st := {
		"ok": true, "shots": shots.duplicate(), "won": won, "lost": lost,
		"removed": g.goal_progress(), "required": g.level.goal_required,
		"shots_used": g.shots_used, "stars": g.stars, "score": 0.0, "snapshot": {},
		"all_fired": s.fired >= shots.size(),
	}
	var left := PackedStringArray()
	for b: ProductBody in g.bodies:
		if is_instance_valid(b) and not b.is_destroyed and not g.tracker.is_gone(b.item_id):
			left.append("%s:%s" % [b.item_id, b.profile.get("id", "?")])
	st["left"] = left
	if not won and not lost:
		st["snapshot"] = g.get_snapshot()
		st["score"] = _score(g)
	return st


## Tie-break between states with the same progress: prefer remaining goal items that
## are close to the table edge or already knocked down low (easier to finish).
func _score(g: Node) -> float:
	var sc := 0.0
	# Non-counting crates (shields in tagged / ice goals): a broken or removed one must score above a cracked one.
	var alive := {}
	for b: ProductBody in g.bodies:
		if is_instance_valid(b) and not b.is_destroyed and not g.tracker.is_gone(b.item_id):
			alive[b.item_id] = true
	for it in g.level.items:
		if not it.counts_for_goal and str(it.product_id).begins_with("wood_crate") and not alive.has(it.id):
			sc += 2.0 * CRACKED_CRATE_BONUS
	for b: ProductBody in g.bodies:
		if b.is_destroyed or g.tracker.is_gone(b.item_id):
			continue
		# A cracked wooden crate is half-way gone (two-hit crumble): without this the greedy search never
		# "sees" the first hit on a crate, counting or shielding, because it removes nothing.
		if b.is_damaged and b.damage_mode == "crumble" and str(b.profile.get("material", "")) == "wood":
			sc += CRACKED_CRATE_BONUS
		if not b.counts_for_goal:
			continue
		var p := b.global_position
		sc += Vector2(p.x, p.z).length() / g.level.platform_radius
		if g.height_goal != null and not g.height_goal.lowered.has(b.item_id):
			sc += _lowering(g, b)
	return sc


## lower_height: how far a counting item that is not scored yet has come down towards the rope, 0..1
## ((top at the start - top now) / (top at the start - line_y)).
func _lowering(g: Node, b: ProductBody) -> float:
	for it in g.level.items:
		if it.id != b.item_id:
			continue
		var start_top: float = it.position.y + LevelLoader._half_height(b.profile["dimensions"], it.rotation_degrees)
		var span: float = start_top - g.level.goal_line_y
		if span <= 0.0:
			return 0.0
		return clampf((start_top - HeightGoal.top_of(b)) / span, 0.0, 1.0)
	return 0.0


func _candidates(g_level: LevelDefinition, catalog: ProductCatalog, snapshot: Dictionary) -> Array:
	var out: Array = []
	var seen := {}
	var items: Dictionary = snapshot["items"]
	var gone := {}
	for id: String in snapshot["gone"]:
		gone[id] = true
	var rng := RandomNumberGenerator.new()
	rng.seed = jitter_seed
	for it in g_level.items:
		if not items.has(it.id) or gone.has(it.id):
			continue
		var xf: Transform3D = items[it.id]["t"]
		var dims: Vector3 = catalog.get_profile(it.product_id)["dimensions"]
		var b := xf.basis
		var hx := 0.5 * (absf(b.x.x) * dims.x + absf(b.y.x) * dims.y + absf(b.z.x) * dims.z)
		var hy := 0.5 * (absf(b.x.y) * dims.x + absf(b.y.y) * dims.y + absf(b.z.y) * dims.z)
		var c := xf.origin
		if c.y < g_level.platform_top_y - 0.1:
			continue
		var pts: Array[Vector3] = [c]
		if offsets_per_body >= 3:
			pts.append(c + Vector3(-hx * 0.6, 0, 0))
			pts.append(c + Vector3(hx * 0.6, 0, 0))
		if offsets_per_body >= 5:
			pts.append(c + Vector3(0, -hy * 0.6, 0))
			pts.append(c + Vector3(0, hy * 0.6, 0))
		for p in pts:
			var q := p
			if jitter > 0.0:
				q += Vector3(rng.randf_range(-jitter, jitter), rng.randf_range(-jitter, jitter), 0.0)
			var key := Vector3i(roundi(q.x / 0.04), roundi(q.y / 0.04), roundi(q.z / 0.08))
			if seen.has(key):
				continue
			seen[key] = true
			out.append(q)
	if out.size() > max_candidates:
		var step := float(out.size()) / float(max_candidates)
		var reduced: Array = []
		for i in max_candidates:
			reduced.append(out[int(i * step)])
		out = reduced
	return out


## Search for a winning sequence of at most `max_shots` shots.
## Returns {solved, shots:[Vector3], shots_used, stars, removed, required, best_removed, sims}
func solve(level_id: int, max_shots: int) -> Dictionary:
	var catalog := ProductCatalog.load_default()
	var lres := LevelLoader.load_level(level_id, catalog)
	if not lres["ok"]:
		return {"solved": false, "error": "load failed: %s" % [lres["errors"]]}
	var level: LevelDefinition = lres["level"]
	var root_state: Dictionary = await replay(level_id, [])
	if not root_state["ok"]:
		return {"solved": false, "error": root_state["error"]}
	var beam: Array = [root_state]
	var best: Dictionary = root_state
	profile = []
	profile_left = []
	profile_witnesses.clear()
	for depth in max_shots:
		var children: Array = []
		for st: Dictionary in beam:
			var cands := _candidates(level, catalog, st["snapshot"])
			var i := 0
			while i < cands.size():
				var sims: Array = []
				for j in range(i, mini(i + batch_size, cands.size())):
					var s := sim.create(level_id, st["snapshot"], extra_options)
					s.shots = [cands[j]]
					s.tag = cands[j]
					sims.append(s)
				await sim.run_all(sims)
				sims_run += sims.size()
				for s: LevelSim.Sim in sims:
					var seq: Array = (st["shots"] as Array).duplicate()
					seq.append(s.tag)
					var child := _state_of(s, seq)
					child.erase("snapshot")
					children.append(child)
					s.free_sim()
				i += batch_size
				await tree.process_frame
		if children.is_empty():
			break
		children.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
			if a["won"] != b["won"]:
				return a["won"]
			if a["removed"] != b["removed"]:
				return a["removed"] > b["removed"]
			return a["score"] > b["score"])
		if verbose:
			print("  depth %d: %d candidates, best predicted removed=%d won=%s" % [depth + 1, children.size(), children[0]["removed"], children[0]["won"]])
		# exact re-simulation of the most promising children
		var next_beam: Array = []
		var tried := 0
		for ch: Dictionary in children:
			if tried >= beam_width + 2 or next_beam.size() >= beam_width:
				break
			if ch["lost"] and not ch["won"]:
				continue
			tried += 1
			var exact: Dictionary = await replay(level_id, ch["shots"])
			var first_at_depth := profile.size() <= depth
			if first_at_depth or exact["removed"] > profile[depth]:
				if first_at_depth:
					profile.append(exact["removed"])
					profile_left.append(exact["left"])
				else:
					profile[depth] = exact["removed"]
					profile_left[depth] = exact["left"]
				if capture_profile_witnesses:
					profile_witnesses[depth + 1] = {
						"depth": depth + 1, "removed": exact["removed"], "required": exact["required"],
						"shots_used": exact["shots_used"], "won": exact["won"], "shots": exact["shots"],
					}
			if exact["won"]:
				exact["solved"] = true
				exact["sims"] = sims_run
				exact["best_removed"] = exact["removed"]
				return exact
			if exact["lost"]:
				continue
			if exact["removed"] > best["removed"]:
				best = exact
			next_beam.append(exact)
		if next_beam.is_empty():
			break
		beam = next_beam
	return {"solved": false, "shots": best["shots"], "removed": best["removed"], "best_removed": best["removed"],
		"required": best["required"], "shots_used": best["shots_used"], "stars": 0, "sims": sims_run}
