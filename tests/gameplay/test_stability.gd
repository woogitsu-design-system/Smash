extends SceneTree
## Stability: every level, no shot, simulated for >= 3 s after initialisation.
## PASS when no product moved more than 2 cm (horizontally or vertically) from its
## authored pose, none tipped by more than 2 degrees and nothing was damaged/removed.
##   godot --headless --fixed-fps 60 -s res://tests/gameplay/test_stability.gd [-- first last]
## Default range: every level listed in data/levels/index.json (also checks that the index matches the files).

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const SIM_TICKS := 210          # 3.5 s at 60 Hz
const MAX_MOVE := 0.02
const MAX_TILT_DEG := 2.0
const BATCH := 12


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var ticks := SIM_TICKS
	var strict := OS.get_environment("LAB_STRICT_SETTLE") == "1"
	if strict:
		ticks = 1200 if OS.get_environment("LAB_LONG_SETTLE") == "1" else SIM_TICKS
	var ls := LevelSim.new(self)
	var ids: Array[int] = LevelLoader.ids_from_args(args)   # default: every level of data/levels/index.json
	if ids.is_empty():
		print("FAIL stability: no level files found")
		quit(1)
		return
	var failures := 0
	if args.is_empty():
		failures += _check_index()
	var i := 0
	while i < ids.size():
		var sims: Array = []
		for j in range(i, mini(i + BATCH, ids.size())):
			var s := ls.create(ids[j])
			s.tag = ids[j]
			sims.append(s)
		await ls.wait_ticks(ticks)
		for s: LevelSim.Sim in sims:
			var g := s.game
			var id: int = s.tag
			if g.load_failed:
				print("FAIL level %02d: level data invalid" % id)
				failures += 1
				s.free_sim()
				continue
			var worst_h := 0.0
			var worst_v := 0.0
			var worst_distance := 0.0
			var worst_tilt := 0.0
			var worst_id := ""
			var missing := 0
			var damaged := 0
			var level: LevelDefinition = g.level
			for it in level.items:
				var b: ProductBody = g.bodies_by_id.get(it.id)
				if not is_instance_valid(b) or b.is_destroyed:
					missing += 1
					continue
				if b.is_damaged and not it.cracked:
					damaged += 1
				var d: Vector3 = b.global_position - it.position
				var h := Vector2(d.x, d.z).length()
				var v := absf(d.y)
				var up0: Vector3 = Basis.from_euler(Vector3(deg_to_rad(it.rotation_degrees.x), deg_to_rad(it.rotation_degrees.y), deg_to_rad(it.rotation_degrees.z))).y
				var tilt: float = rad_to_deg(up0.angle_to(b.global_transform.basis.y))
				if maxf(h, v) > maxf(worst_h, worst_v):
					worst_id = "%s(%s)" % [it.id, it.product_id]
				worst_distance = maxf(worst_distance, d.length())
				worst_h = maxf(worst_h, h)
				worst_v = maxf(worst_v, v)
				worst_tilt = maxf(worst_tilt, tilt)
			var ok: bool = missing == 0 and damaged == 0 and worst_h <= MAX_MOVE and worst_v <= MAX_MOVE and (not strict or worst_distance <= 0.01) and worst_tilt <= MAX_TILT_DEG \
				and g.tracker.removed_count() == 0 and g.flow.state == GameFlow.State.READY
			if strict:
				print("LAB level %d max displacement %.2f mm" % [id, worst_distance * 1000.0])
			print("%s level %02d stability: %d objects, %.1f s, max move h=%.1f mm v=%.1f mm, max tilt %.2f deg, removed=%d damaged=%d state=%s%s" % [
				"PASS" if ok else "FAIL", id, level.items.size(), ticks / 60.0, worst_h * 1000.0, worst_v * 1000.0, worst_tilt,
				g.tracker.removed_count() + missing, damaged, GameFlow.state_name(g.flow.state), "" if ok else "  worst=" + worst_id])
			if not ok:
				failures += 1
			s.free_sim()
		i += BATCH
		await process_frame
	print("stability: %d level(s), %d failure(s)" % [ids.size(), failures])
	quit(1 if failures > 0 else 0)


## data/levels/index.json must list exactly the campaign level files that are in data/levels/
## (lab ids >= 9000 are never indexed) and every indexed level must load.
func _check_index() -> int:
	var on_disk: Array[int] = []
	for id in LevelLoader.scan_level_dir():
		if not LevelLoader.is_lab_id(id):
			on_disk.append(id)
	var indexed := LevelLoader.level_ids()
	var bad := 0
	if not FileAccess.file_exists(LevelLoader.INDEX_PATH):
		print("FAIL level index: %s missing (run tools/gameplay/layout_tool.py build)" % LevelLoader.INDEX_PATH)
		bad += 1
	elif indexed != on_disk:
		print("FAIL level index: index lists %d level(s), data/levels holds %d (run tools/gameplay/layout_tool.py build)" % [indexed.size(), on_disk.size()])
		bad += 1
	var catalog := ProductCatalog.load_default()
	for id in indexed:
		var res := LevelLoader.load_level(id, catalog)
		if not res["ok"]:
			print("FAIL level %02d: %s" % [id, res["errors"]])
			bad += 1
		elif (res["level"] as LevelDefinition).id != id or (res["level"] as LevelDefinition).world != LevelLoader.world_of(id):
			print("FAIL level %02d: id / world in the file differ from the index" % id)
			bad += 1
	if bad == 0:
		print("PASS level index: %d level(s), ids %d..%d, files and worlds match" % [indexed.size(), indexed[0], indexed[indexed.size() - 1]])
	return bad
