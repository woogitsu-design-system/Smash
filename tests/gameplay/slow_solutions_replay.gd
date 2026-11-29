extends SceneTree
## SLOW-suite regression (fast to run, but it depends on the simulation repeating bit-for-bit, which
## Jolt only guarantees for the same build on the same CPU family — so it is not part of the CI set):
## replays the recorded solver solutions (tests/gameplay/solutions.json) through the real Gameplay
## scene (lite mode, base cannon, energy 1.0, no bonus shots) and checks that every level is still
## won with 3 stars.  Re-record with tools/gameplay/check_levels.sh solve + merge_solutions.py.
##   godot --headless --fixed-fps 60 -s res://tests/gameplay/slow_solutions_replay.gd

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const SOLUTIONS := "res://tests/gameplay/solutions.json"


func _initialize() -> void:
	if not FileAccess.file_exists(SOLUTIONS):
		print("SKIP solutions replay: %s missing" % SOLUTIONS)
		quit(0)
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SOLUTIONS))
	if not (parsed is Dictionary):
		print("FAIL solutions replay: %s is not valid JSON" % SOLUTIONS)
		quit(1)
		return
	var ls := LevelSim.new(self)
	var sims: Array = []
	for entry: Dictionary in (parsed as Dictionary).get("solutions", []):
		var id := int(entry["level"])
		if not LevelLoader.level_exists(id):
			continue
		var s := ls.create(id)
		s.tag = id
		for p: Array in entry["shots"]:
			s.shots.append(Vector3(float(p[0]), float(p[1]), float(p[2])))
		sims.append(s)
	await ls.run_all(sims)
	var failures := 0
	for s: LevelSim.Sim in sims:
		var g := s.game
		var ok: bool = not g.load_failed and g.flow.state == GameFlow.State.VICTORY and g.stars == 3
		if g.load_failed:
			print("FAIL level %02d replay: level data invalid" % int(s.tag))
		else:
			print("%s level %02d replay: %s, %d★, %d shot(s) (3★ limit %d), %d/%d removed" % ["PASS" if ok else "FAIL", int(s.tag),
				GameFlow.state_name(g.flow.state), g.stars, g.shots_used, g.level.three_star_max_shots,
				g.tracker.removed_count(), g.level.goal_required])
		if not ok:
			failures += 1
		s.free_sim()
	print("solutions replay: %d level(s), %d failure(s)" % [sims.size(), failures])
	quit(1 if failures > 0 else 0)
