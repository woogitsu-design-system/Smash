extends SceneTree
## Tool (not a test): content hash of every campaign level versus the hash stored with its recorded solution.
##   godot --headless --path <box> -s res://tools/gameplay/level_hashes.gd [-- quiet]
## Prints one line per level that is not up to date and, for scripts, two machine-readable lines:
##   STALE <ids...>      solution recorded, but the level / its products / the physics part changed since
##   UNSOLVED <ids...>   no recorded solution at all
## See tests/gameplay/support/level_hash.gd for what the hash covers.

const LevelHash := preload("res://tests/gameplay/support/level_hash.gd")


func _initialize() -> void:
	var quiet := OS.get_cmdline_user_args().has("quiet")
	var hasher := LevelHash.new(self)
	await hasher.prepare()
	var solutions := LevelHash.load_solutions()
	var stale := PackedStringArray()
	var unsolved := PackedStringArray()
	var ids := LevelLoader.level_ids()
	for id in ids:
		var h := hasher.level_hash(id)
		if not solutions.has(id):
			unsolved.append(str(id))
			if not quiet:
				print("level %02d  %s  unsolved" % [id, h])
		elif str((solutions[id] as Dictionary).get("hash", "")) != h:
			stale.append(str(id))
			if not quiet:
				print("level %02d  %s  stale (stored %s)" % [id, h, (solutions[id] as Dictionary).get("hash", "-")])
	var parts: Dictionary = hasher.physics_parts()["parts"]
	if not quiet:
		print("physics %s: %s" % [hasher.physics_parts()["hash"], parts])
		var changed := hasher.changed_physics_parts(solutions)
		if not changed.is_empty():
			print("physics parts changed since the last stamp: %s" % ", ".join(changed))
		print("%d level(s): %d up to date, %d stale, %d unsolved" % [ids.size(), ids.size() - stale.size() - unsolved.size(), stale.size(), unsolved.size()])
	print("STALE " + " ".join(stale))
	print("UNSOLVED " + " ".join(unsolved))
	quit(0)
