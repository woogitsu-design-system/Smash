extends SceneTree
## CI guard (fast, no simulation of shots): every campaign level has a recorded 3-star solution in
## tests/gameplay/solutions.json and that solution was recorded for exactly today's content - same level file,
## same physics data of the products it uses, same ball / launch / engine physics (support/level_hash.gd).
## This is the physics-freeze guard: changing a mass, the cannon pivot, the tick rate, a damage rule ... makes the
## stored hashes stale and this test FAIL until the affected levels are re-proved:
##   tools/gameplay/check_levels.sh replay     replays the stale levels and stamps the ones that still win 3 stars
##   tools/gameplay/check_levels.sh solve      re-solves what the replay could not prove (then merge_solutions.py)
##   godot --headless -s res://tests/gameplay/test_level_hashes.gd

const LevelHash := preload("res://tests/gameplay/support/level_hash.gd")


func _initialize() -> void:
	var hasher := LevelHash.new(self)
	await hasher.prepare()
	var solutions := LevelHash.load_solutions()
	var ids := LevelLoader.level_ids()
	var failures := 0
	if ids.is_empty():
		print("FAIL level hashes: no levels in %s" % LevelLoader.INDEX_PATH)
		failures += 1
	var a := LevelHash.canonical({"b": [1, 2.5, "x"], "a": {"z": null, "y": true}})
	var b := LevelHash.canonical({"a": {"y": true, "z": null}, "b": [1.0, 2.5, "x"]})
	if a != b or a != "{\"a\":{\"y\":true,\"z\":null},\"b\":[1.000000,2.500000,\"x\"]}":
		print("FAIL canonical form is not order / number-type independent: %s vs %s" % [a, b])
		failures += 1
	else:
		print("PASS canonical form ignores key order and int / float spelling")
	var stale := PackedStringArray()
	var unsolved := PackedStringArray()
	for id in ids:
		if not solutions.has(id):
			unsolved.append(str(id))
		elif str((solutions[id] as Dictionary).get("hash", "")) != hasher.level_hash(id):
			stale.append(str(id))
	if not unsolved.is_empty():
		print("FAIL %d level(s) without a recorded solution: %s" % [unsolved.size(), " ".join(unsolved)])
		failures += 1
	if not stale.is_empty():
		var changed := hasher.changed_physics_parts(solutions)
		print("FAIL %d level(s) changed since their solution was recorded: %s" % [stale.size(), " ".join(stale)])
		print("     physics parts that changed: %s" % (", ".join(changed) if not changed.is_empty() else "none - level files or product data"))
		print("     re-prove them: tools/gameplay/check_levels.sh replay   (then `solve` for the ones that no longer win)")
		failures += 1
	if failures == 0:
		print("PASS level hashes: %d level(s), every recorded solution matches today's level / product / physics content (physics %s)" % [
			ids.size(), hasher.physics_parts()["hash"]])
	print("level hashes: %d failure(s)" % failures)
	quit(1 if failures > 0 else 0)
