extends SceneTree
## Headless smoke test for the cannon agent's deliverables (no rendering).
## Prints PASS/FAIL lines; quit(1) on any failure, quit(0) on success.

var _failed := 0


func _check(ok: bool, what: String) -> void:
	if ok:
		print("PASS ", what)
	else:
		print("FAIL ", what)
		_failed += 1


func _load(path: String) -> Node:
	if not ResourceLoader.exists(path):
		_check(false, "exists " + path)
		return null
	var ps := load(path) as PackedScene
	_check(ps != null, "load " + path)
	if ps == null:
		return null
	var n := ps.instantiate()
	root.add_child(n)
	return n


func _initialize() -> void:
	await process_frame
	# ---- platform
	var platform := _load("res://scenes/platform/Platform.tscn")
	if platform != null:
		_check(platform is StaticBody3D and (platform as StaticBody3D).collision_layer == 1, "platform is StaticBody3D on layer 1")
		var top := platform.get_node_or_null("TopCollider") as CollisionShape3D
		var top_y := -1.0
		if top != null and top.shape is CylinderShape3D:
			top_y = top.position.y + (top.shape as CylinderShape3D).height * 0.5
		_check(is_equal_approx(top_y, 0.8), "platform collider top at y=0.80 (got %.3f)" % top_y)
		for id: String in ["boardwalk", "harbor", "alpine", "unknown_world"]:
			platform.call("set_skin", id)
		_check(platform.call("get_skin") == "boardwalk", "platform unknown skin falls back to boardwalk")
	# ---- ball
	var ball := _load("res://scenes/projectile/Ball.tscn")
	if ball != null:
		var mesh := ball.get_node("Mesh") as MeshInstance3D
		var aabb := mesh.get_aabb()
		_check(absf(aabb.size.x * 0.5 - 0.12) < 0.005, "ball radius 0.12 (got %.3f)" % (aabb.size.x * 0.5))
		var mats := {}
		for id: String in ["normal", "heavy", "burst", "bounce"]:
			ball.call("set_variant", id)
			mats[mesh.get_surface_override_material(0)] = true
		_check(mats.size() == 4, "ball has 4 distinct variant materials")
	# ---- cannon
	var cannon := _load("res://scenes/cannon/Cannon.tscn")
	if cannon != null:
		cannon.position = Vector3(0.0, 0.0, 3.6)
		_check(cannon.get_node_or_null("Base/Yaw/Pitch/Barrel/Muzzle") is Marker3D, "cannon hierarchy Base/Yaw/Pitch/Barrel/Muzzle")
		for m: String in ["aim_at_direction", "get_muzzle_position", "get_muzzle_forward", "fire", "set_skin"]:
			_check(cannon.has_method(m), "cannon has " + m)
		_check(cannon.has_signal("fired"), "cannon has signal fired")
		var worst := 0.0
		for yaw_deg: float in [-40.0, -15.0, 0.0, 20.0, 45.0]:
			for pitch_deg: float in [0.0, 15.0, 40.0, 70.0]:
				var dir := Basis(Vector3.UP, deg_to_rad(yaw_deg)) * Basis(Vector3.RIGHT, deg_to_rad(pitch_deg)) * Vector3.FORWARD
				cannon.call("aim_at_direction", dir, true)
				var fwd: Vector3 = cannon.call("get_muzzle_forward")
				worst = maxf(worst, rad_to_deg(fwd.angle_to(dir)))
		_check(worst < 0.1, "aim_at_direction(instant): muzzle forward matches direction (worst %.4f deg)" % worst)
		cannon.call("aim_at_direction", Vector3(0.0, -1.0, -0.2), true)
		var down: Vector3 = cannon.call("get_muzzle_forward")
		_check(rad_to_deg(asin(down.y)) > -6.5, "pitch is clamped to the lower limit")
		# smooth aim converges
		var target := (Basis(Vector3.UP, deg_to_rad(25.0)) * Basis(Vector3.RIGHT, deg_to_rad(35.0)) * Vector3.FORWARD)
		cannon.call("aim_at_direction", Vector3.FORWARD, true)
		cannon.call("aim_at_direction", target, false)
		var before: Vector3 = cannon.call("get_muzzle_forward")
		_check(before.angle_to(target) > 0.1, "smooth aim does not snap")
		for i in 90:
			await process_frame
		var after: Vector3 = cannon.call("get_muzzle_forward")
		_check(rad_to_deg(after.angle_to(target)) < 0.5, "smooth aim converges (%.3f deg off)" % rad_to_deg(after.angle_to(target)))
		var muzzle: Vector3 = cannon.call("get_muzzle_position")
		_check(muzzle.y > 0.9 and muzzle.y < 1.6, "muzzle height plausible (y=%.2f)" % muzzle.y)
		var count := [0]
		cannon.connect("fired", func() -> void: count[0] += 1)
		var pos_before: Vector3 = cannon.call("get_muzzle_position")
		cannon.call("fire")
		await process_frame
		await process_frame
		var pos_after: Vector3 = cannon.call("get_muzzle_position")
		_check(count[0] == 1, "fire() emits fired once")
		_check(pos_before.distance_to(pos_after) < 1e-4, "muzzle pose is independent of the recoil animation")
		var skins := {}
		var base_mesh := cannon.get_node("Base/BaseMesh") as MeshInstance3D
		for id: String in ["default", "sunset", "mint", "ocean", "festival", "midnight", "harbor", "alpine"]:
			cannon.call("set_skin", id)
			skins[base_mesh.get_surface_override_material(0)] = true
		_check(skins.size() == 8, "8 cannon skins give 8 distinct materials")
		_check((cannon.get_node("Base/Yaw/Pitch/Barrel/EmblemZigzag") as Node3D).visible, "alpine skin shows the zig-zag medallion")
		cannon.call("set_skin", "nope")
		_check(cannon.call("get_skin") == "default", "unknown skin falls back to default")
	# ---- VFX pool (real pooled effects)
	var pool := _load("res://scenes/vfx/VFXPool.tscn")
	if pool != null:
		for m: String in ["spawn_impact", "spawn_break", "spawn_muzzle", "spawn_dust", "spawn_trail_attach", "spawn_burst", "spawn_celebration"]:
			_check(pool.has_method(m), "VFXPool has " + m)
		if not pool.is_inside_tree():
			root.add_child(pool)
		_check(pool.is_in_group("vfx_pool"), "VFXPool joins group vfx_pool")
		var nodes_before := pool.get_child_count()
		_check(nodes_before == int(pool.call("get_pool_size")) and nodes_before > 10, "VFXPool pre-builds its emitters (%d)" % nodes_before)
		_check(int(pool.call("get_active_count")) == 0, "VFXPool starts idle")
		pool.call("spawn_impact", Vector3.ZERO, Vector3.UP, 0.5)
		_check(int(pool.call("get_active_count")) >= 2, "spawn_impact starts a flash and a puff")
		for mat: String in ["cardboard", "plastic", "glass", "metal", "ice", "wood", "rubber", "special", "unknown"]:
			pool.call("spawn_break", mat, Vector3(0, 1, 0), Color.RED)
		pool.call("spawn_muzzle", Transform3D.IDENTITY)
		pool.call("spawn_dust", Vector3.ZERO)
		pool.call("spawn_burst", Vector3.ZERO, 1.0)
		pool.call("spawn_celebration", Vector3.ZERO)
		for i in 200:
			pool.call("spawn_impact", Vector3(i * 0.01, 0, 0), Vector3.ZERO, 1.0)
			pool.call("spawn_break", "glass", Vector3.ZERO, Color.BLUE)
		_check(pool.get_child_count() == nodes_before, "VFXPool never grows (pooled, %d nodes)" % pool.get_child_count())
		_check(int(pool.call("get_active_count")) <= nodes_before, "active effects are capped by the pool")
		var emitting := 0
		for c in pool.get_children():
			if c is CPUParticles3D and (c as CPUParticles3D).emitting:
				emitting += 1
		_check(emitting >= 6, "effects are really emitting (%d emitters)" % emitting)
		var dummy := Node3D.new()
		root.add_child(dummy)
		pool.call("spawn_trail_attach", dummy)
		_check(bool(pool.call("is_trail_active")), "trail attaches to a target")
		dummy.free()
		for i in 3:
			await process_frame
		_check(not bool(pool.call("is_trail_active")), "trail auto-detaches when the target is freed")
		pool.call("spawn_trail_attach", null)
		for i in 90:
			await process_frame
		_check(int(pool.call("get_active_count")) < 6, "one-shot effects return to the pool (%d still active)" % int(pool.call("get_active_count")))
	# ---- AudioService (API only - still the stub)
	var audio := root.get_node_or_null("AudioService")
	if audio == null:
		print("SKIP AudioService autoload not present in this run")
	else:
		for m: String in ["play_sfx", "play_sfx_3d", "play_impact", "play_break", "play_ui", "play_music", "stop_music"]:
			_check(audio.has_method(m), "AudioService has " + m)
		audio.call("play_sfx", "cannon_fire")
		audio.call("play_impact", "glass", 2.0, Vector3.ZERO)
		audio.call("play_break", "ice", Vector3.ZERO)
		audio.call("play_music", "boardwalk")
		audio.call("stop_music")
		print("SKIP AudioService sounds (stub: no audio assets synthesized yet)")
	print("RESULT %s (%d failed)" % ["OK" if _failed == 0 else "FAILED", _failed])
	quit(1 if _failed > 0 else 0)
