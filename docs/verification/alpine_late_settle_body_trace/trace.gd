extends SceneTree
## Read stock lite bodies at the awaited physics-frame signal. Never change their state.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const FIXTURE_SHA256 := {
	9102: "a58cd96069b01b7734a37f2e3b1d715bd7cb881bf28bd07edd5da4659e99e5f6",
	9116: "ae67b51744d6432ce00aad2c9f4644060ac392f6971699cfcbf06e3792472113",
}
const TOTAL_SAMPLES := 1200
const ANCHORS := [210, 1140]
const BODY_FIELDS := ["id", "live", "position_m", "dx_m", "dy_m", "dz_m", "displacement_m",
		"velocity_m_per_s", "angular_velocity_rad_per_s", "sleeping", "tilt_degrees", "damaged"]
const MAX_MOVE := 0.02
const MAX_TILT_DEG := 2.0
const STRICT_MAX_DISTANCE := 0.01


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2 or args[0] not in ["9102", "9116"]:
		printerr("Usage: -- 9102|9116 OUTPUT_JSON")
		quit(2)
		return
	var level_id := int(args[0])
	var fixture_sha := FileAccess.get_sha256(LevelLoader.level_path(level_id))
	if fixture_sha != FIXTURE_SHA256[level_id] or FileAccess.file_exists(args[1]):
		printerr("Expected the exact seed-41 fixture and a fresh output file")
		quit(2)
		return
	var runner := LevelSim.new(self)
	var sim := runner.create(level_id)
	var game: Gameplay = sim.game
	var authored: Array[Dictionary] = []
	var up_axes: Dictionary = {}
	var frames: Array[Dictionary] = []
	var snapshots: Dictionary = {}
	var endpoints: Dictionary = {}
	var windows: Dictionary = {}
	for tick in range(1, TOTAL_SAMPLES + 1):
		await physics_frame
		if tick == 1:
			# Gameplay._ready() assigns these after startup. Count and sample this same frame.
			if game.load_failed or game.level == null or game.flow == null or game.tracker == null:
				printerr("Seed-41 fixture not loaded at the first counted sample: ", level_id)
				sim.free_sim()
				await process_frame
				quit(2)
				return
			for item in game.level.items:
				authored.append({"id": item.id, "product": item.product_id, "position_m": xyz(item.position),
						"rotation_degrees": xyz(item.rotation_degrees), "cracked": item.cracked})
				up_axes[item.id] = Basis.from_euler(Vector3(deg_to_rad(item.rotation_degrees.x),
						deg_to_rad(item.rotation_degrees.y), deg_to_rad(item.rotation_degrees.z))).y
		var state := GameFlow.state_name(game.flow.state)
		var tracker_count := game.tracker.removed_count()
		var body_rows: Array = []
		var snapshot_rows: Array[Dictionary] = []
		var save_snapshot := tick in ANCHORS or tick == TOTAL_SAMPLES
		if tick in ANCHORS:
			windows[tick] = {}
		for item in game.level.items:
			var body: ProductBody = game.bodies_by_id.get(item.id)
			var live := is_instance_valid(body) and not body.is_destroyed
			var fields: Array = [item.id, live]
			if live:
				var position := body.global_position
				var delta := position - item.position
				var up: Vector3 = up_axes[item.id]
				var tilt := rad_to_deg(up.angle_to(body.global_transform.basis.y))
				fields.append_array([xyz(position), delta.x, delta.y, delta.z, delta.length(),
						xyz(body.linear_velocity), xyz(body.angular_velocity), body.sleeping, tilt,
						body.is_damaged and not item.cracked])
			if save_snapshot:
				var sample: Dictionary = {}
				for i in fields.size():
					sample[BODY_FIELDS[i]] = fields[i]
				snapshot_rows.append(sample)
			update_windows(windows, item.id, body, live, tick)
			body_rows.append(fields)
		frames.append({"tick": tick, "state": state, "tracker_count": tracker_count, "bodies": body_rows})
		if save_snapshot:
			snapshots[str(tick)] = snapshot_rows
		if tick == ANCHORS[0] or tick == TOTAL_SAMPLES:
			endpoints[str(tick)] = stock_endpoint(authored, snapshot_rows, tracker_count, state)
	var report := {"seed": 41, "level": level_id, "fixture_sha256": fixture_sha, "samples": TOTAL_SAMPLES,
			"frame_body_fields": BODY_FIELDS, "authored": authored, "frames": frames, "snapshots": snapshots,
			"endpoints": endpoints, "windows": pack_windows(windows, authored)}
	sim.free_sim()
	await process_frame
	if not write_report(args[1], report):
		printerr("Could not write trace JSON")
		quit(2)
		return
	print("TRACE level %d samples=%d" % [level_id, TOTAL_SAMPLES])
	quit(0)


func xyz(value: Vector3) -> Array[float]:
	return [value.x, value.y, value.z]


func update_windows(windows: Dictionary, item_id: String, body: ProductBody, live: bool, tick: int) -> void:
	for anchor: int in ANCHORS:
		if tick < anchor:
			continue
		var items: Dictionary = windows[anchor]
		if tick == anchor:
			items[item_id] = {"id": item_id, "anchor_position_m": xyz(body.global_position) if live else null,
					"reference": body.global_position if live else Vector3.ZERO,
					"instance_id": body.get_instance_id() if live else 0,
					"expected_samples": TOTAL_SAMPLES - anchor, "compared_samples": 0,
					"peak_distance_m": null, "peak_tick": null, "peak_position_m": null}
			continue
		var entry: Dictionary = items[item_id]
		if not live or entry["instance_id"] != body.get_instance_id():
			continue
		var position := body.global_position
		var reference: Vector3 = entry["reference"]
		var distance := position.distance_to(reference)
		entry["compared_samples"] += 1
		if entry["peak_distance_m"] == null or distance > entry["peak_distance_m"]:
			entry["peak_distance_m"] = distance
			entry["peak_tick"] = tick
			entry["peak_position_m"] = xyz(position)


func pack_windows(windows: Dictionary, authored: Array[Dictionary]) -> Dictionary:
	var result: Dictionary = {}
	for anchor: int in ANCHORS:
		var rows: Array[Dictionary] = []
		for item: Dictionary in authored:
			var row: Dictionary = windows[anchor][item["id"]]
			row.erase("reference")
			row.erase("instance_id")
			rows.append(row)
		result[str(anchor)] = rows
	return result


func stock_endpoint(authored: Array[Dictionary], bodies: Array[Dictionary], removed: int, state: String) -> Dictionary:
	var worst_h := 0.0
	var worst_v := 0.0
	var worst_distance := 0.0
	var worst_tilt := 0.0
	var component_item := ""
	var component_axis := ""
	var distance_item := ""
	var missing := 0
	var damaged := 0
	for i in bodies.size():
		var body := bodies[i]
		if not body["live"]:
			missing += 1
			continue
		if body["damaged"]:
			damaged += 1
		var label := "%s(%s)" % [body["id"], authored[i]["product"]]
		var h := Vector2(body["dx_m"], body["dz_m"]).length()
		var v := absf(body["dy_m"])
		var distance: float = body["displacement_m"]
		if maxf(h, v) > maxf(worst_h, worst_v):
			component_item = label
			component_axis = "horizontal" if h >= v else "vertical"
		if distance > worst_distance:
			distance_item = label
		worst_h = maxf(worst_h, h)
		worst_v = maxf(worst_v, v)
		worst_distance = maxf(worst_distance, distance)
		worst_tilt = maxf(worst_tilt, body["tilt_degrees"])
	var ok := (missing == 0 and damaged == 0 and worst_h <= MAX_MOVE and worst_v <= MAX_MOVE
			and worst_distance <= STRICT_MAX_DISTANCE and worst_tilt <= MAX_TILT_DEG
			and removed == 0 and state == GameFlow.state_name(GameFlow.State.READY))
	return {"status": "pass" if ok else "fail", "displacement_m": worst_distance, "horizontal_m": worst_h,
			"vertical_m": worst_v, "tilt_degrees": worst_tilt, "missing": missing, "removed": removed,
			"removed_or_missing": removed + missing, "damaged": damaged, "flow_state": state,
			"max_3d_item": distance_item, "worst_component_item": component_item, "worst_component_axis": component_axis}


func write_report(path: String, report: Dictionary) -> bool:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify(report, "", true, true) + "\n")
	var ok := file.get_error() == OK
	file.close()
	return ok
