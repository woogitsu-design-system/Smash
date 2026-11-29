extends SceneTree
## SLOW-suite regression (fast to run, but it depends on the simulation repeating bit-for-bit, which
## Jolt only guarantees for the same build on the same CPU family — so it is not part of the CI set):
## replays the recorded solver solutions (tests/gameplay/solutions.json) through the real Gameplay
## scene (lite mode, base cannon, energy 1.0, no bonus shots) and checks that every level is still
## won with 3 stars.  Re-record with tools/gameplay/check_levels.sh solve + merge_solutions.py.
##   godot --headless --fixed-fps 60 -s res://tests/gameplay/slow_solutions_replay.gd [-- <what> [out=<file>]]
##   <what>   all (default)   every recorded level - the full proof, also what RUN_SLOW=1 runs
##            changed         only levels whose content hash (support/level_hash.gd) differs from the one stored
##                            with the solution, or that have none: the incremental re-proof
##            <first> [last]  a range of level ids
##   out=<file>  write {"physics", "passed": {id: current hash}, "failed": [ids]} - `merge_solutions.py --stamp`
##               stores the new hashes of the levels that passed (tools/gameplay/check_levels.sh replay does both).
## Every campaign level (data/levels/index.json) must have a recorded solution; a missing one is a FAIL.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const LevelHash := preload("res://tests/gameplay/support/level_hash.gd")
const BATCH := 20


func _initialize() -> void:
	var what := "all"
	var out_path := ""
	var range_args := PackedStringArray()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("out="):
			out_path = a.substr(4)
		elif a == "all" or a == "changed":
			what = a
		elif a.is_valid_int():
			range_args.append(a)
			what = "range"
	var solutions := LevelHash.load_solutions()
	if solutions.is_empty():
		print("FAIL solutions replay: %s missing or not valid JSON" % LevelHash.SOLUTIONS)
		quit(1)
		return
	var hasher := LevelHash.new(self)
	await hasher.prepare()
	var failures := 0
	var skipped := 0
	var stale := 0
	var wanted: Array[int] = LevelLoader.ids_from_args(range_args)
	var ids: Array[int] = []
	var hashes := {}
	for id in wanted:
		if not solutions.has(id):
			print("FAIL level %02d replay: no recorded solution (tools/gameplay/check_levels.sh solve 0 %d)" % [id, id])
			failures += 1
			continue
		hashes[id] = hasher.level_hash(id)
		var fresh: bool = str((solutions[id] as Dictionary).get("hash", "")) == str(hashes[id])
		if not fresh:
			stale += 1
		if what == "changed" and fresh:
			skipped += 1
			continue
		ids.append(id)
	if stale > 0:
		print("NOTE %d level(s) have a stale or missing content hash; physics parts that changed since the last stamp: %s" % [
			stale, ", ".join(hasher.changed_physics_parts(solutions)) if not hasher.changed_physics_parts(solutions).is_empty() else "none (level / product data)"])
	var ls := LevelSim.new(self)
	var passed := {}
	var failed: Array[int] = []
	var i := 0
	while i < ids.size():
		var sims: Array = []
		for j in range(i, mini(i + BATCH, ids.size())):
			var s := ls.create(ids[j])
			s.tag = ids[j]
			for p: Array in (solutions[ids[j]] as Dictionary)["shots"]:
				s.shots.append(Vector3(float(p[0]), float(p[1]), float(p[2])))
			sims.append(s)
		await ls.run_all(sims)
		for s: LevelSim.Sim in sims:
			var g := s.game
			var id := int(s.tag)
			var ok: bool = not g.load_failed and g.flow.state == GameFlow.State.VICTORY and g.stars == 3
			if g.load_failed:
				print("FAIL level %02d replay: level data invalid" % id)
			else:
				print("%s level %02d replay: %s, %d★, %d shot(s) (3★ limit %d), %d/%d removed" % ["PASS" if ok else "FAIL", id,
					GameFlow.state_name(g.flow.state), g.stars, g.shots_used, g.level.three_star_max_shots,
					g.tracker.removed_count(), g.level.goal_required])
			if ok:
				passed[str(id)] = hashes[id]
			else:
				failures += 1
				failed.append(id)
			s.free_sim()
		i += BATCH
		await process_frame
	if out_path != "":
		var f := FileAccess.open(out_path, FileAccess.WRITE)
		if f != null:
			f.store_string(JSON.stringify({"physics": hasher.physics_parts(), "passed": passed, "failed": failed}, " "))
			f.close()
	print("solutions replay (%s): %d level(s) replayed, %d skipped (hash unchanged), %d stale hash(es), %d failure(s)" % [what, ids.size(), skipped, stale, failures])
	quit(1 if failures > 0 else 0)
