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


## Collider fingerprint of the platform (shape class, size, transform of every CollisionShape3D).
func _platform_shapes(platform: Node) -> String:
	var out := ""
	for c in platform.find_children("*", "CollisionShape3D", true, false):
		var cs := c as CollisionShape3D
		var dims := ""
		if cs.shape is CylinderShape3D:
			dims = "%.4f/%.4f" % [(cs.shape as CylinderShape3D).radius, (cs.shape as CylinderShape3D).height]
		elif cs.shape is BoxShape3D:
			dims = str((cs.shape as BoxShape3D).size)
		out += "%s|%s|%s|%s|%s;" % [cs.name, cs.shape.get_class() if cs.shape != null else "-", dims, str(cs.transform), str(cs.disabled)]
	return out


func _emitting(pool: Node, prefix: String) -> int:
	var n := 0
	for c in pool.get_children():
		if str(c.name).begins_with(prefix) and (c as CPUParticles3D).emitting:
			n += 1
	return n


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
		var shape_before := _platform_shapes(platform)
		for id: String in ["boardwalk", "harbor", "alpine", "candy_works", "rooftop_fair"]:
			platform.call("set_skin", id)
			_check(platform.call("get_skin") == id, "platform has the %s skin" % id)
		_check(_platform_shapes(platform) == shape_before, "platform skins never touch the colliders")
		platform.call("set_skin", "unknown_world")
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
		# triangle budget (owner decision 2026-11-29): the whole cannon, all three emblems included, <= 10 000
		var tris := 0
		for mi: Node in cannon.find_children("*", "MeshInstance3D", true, false):
			var mesh := (mi as MeshInstance3D).mesh
			for si in mesh.get_surface_count():
				var arrays := mesh.surface_get_arrays(si)
				var idx: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
				tris += (idx.size() if idx.size() > 0 else (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()) / 3
		_check(tris > 3000 and tris <= 10000, "cannon triangle budget <= 10000 (got %d)" % tris)
		var pitch_node := cannon.get_node("Base/Yaw/Pitch") as Node3D
		var muzzle_node := cannon.get_node("Base/Yaw/Pitch/Barrel/Muzzle") as Node3D
		_check(pitch_node.position.is_equal_approx(Vector3(0.0, 0.735, 0.0)) and muzzle_node.position.is_equal_approx(Vector3(0.0, 0.0, -0.62)),
			"launch geometry (pivot y 0.735, muzzle 0.62) = data/projectile.json launch: the level proofs depend on it")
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
		# after the shot the barrel sinks back to the level idle pose (keeps the table uncovered) ...
		cannon.set("return_to_rest_delay", 0.05)
		cannon.call("aim_at_direction", target, true)
		cannon.call("fire")
		for i in 150:
			await process_frame
		_check(absf(float(cannon.call("get_aim_pitch_deg")) - float(cannon.get("rest_pitch_deg"))) < 0.5 and absf(float(cannon.call("get_aim_yaw_deg"))) < 0.5,
			"barrel returns to the idle pose after a shot (pitch %.2f deg)" % float(cannon.call("get_aim_pitch_deg")))
		_check(float(cannon.get("rest_pitch_deg")) <= 2.0, "idle barrel is level (rest pitch %.1f deg): a raised idle barrel covers the table rim" % float(cannon.get("rest_pitch_deg")))
		# ... unless the player aims again first
		cannon.call("fire")
		cannon.call("aim_at_direction", target, true)
		for i in 60:
			await process_frame
		_check(absf(float(cannon.call("get_aim_pitch_deg")) - 35.0) < 0.5, "a new aim cancels the return to idle")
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
		for m: String in ["spawn_impact", "spawn_break", "spawn_muzzle", "spawn_dust", "spawn_trail_attach", "spawn_burst", "spawn_celebration", "spawn_splash", "spawn_crack"]:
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
			pool.call("spawn_crack", mat, Vector3(0, 1, 0), Color.RED)
		var particles := 0
		for c in pool.get_children():
			particles += (c as CPUParticles3D).amount
		_check(particles <= 360, "VFX pool worst case stays cheap (%d particles <= 360)" % particles)
		var stars_before := _emitting(pool, "Star")
		pool.call("spawn_impact", Vector3(5, 0, 0), Vector3.UP, 1.0)
		pool.call("spawn_impact", Vector3(5.1, 0, 0), Vector3.UP, 1.0)   # ball contact + the crack it causes
		_check(_emitting(pool, "Star") == stars_before + 1, "two impacts at the same spot and moment share one star")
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
	# ---- AudioService (real synthesized sounds, voice limiting, settings)
	var audio := root.get_node_or_null("AudioService")
	if audio == null:
		print("SKIP AudioService autoload not present in this run")
	else:
		for m: String in ["play_sfx", "play_sfx_3d", "play_impact", "play_break", "play_ui", "play_music", "stop_music"]:
			_check(audio.has_method(m), "AudioService has " + m)
		var missing: Array[String] = []
		var ids: Array[String] = ["click", "back", "buy", "error", "star", "coin", "pause", "whoosh", "cannon_fire",
			"cannon_aim_tick", "victory", "defeat", "combo", "booster_select", "burst", "boing", "chest_open",
			"daily_reward", "slowmo", "mega_smash", "music_menu", "music_boardwalk", "music_harbor", "music_alpine", "music_candy_works", "music_rooftop_fair",
			"break_glass", "break_ice", "break_cardboard", "break_wood", "break_plastic", "break_metal"]
		for mat: String in ["cardboard", "plastic", "glass", "metal", "ice", "wood", "rubber", "deck"]:
			ids.append("impact_%s_a" % mat)
			ids.append("impact_%s_b" % mat)
		for id: String in ids:
			if not bool(audio.call("has_sound", id)):
				missing.append(id)
		_check(missing.is_empty(), "all %d synthesized sounds load (missing: %s)" % [ids.size(), str(missing)])
		audio.call("play_sfx", "cannon_fire")
		audio.call("play_sfx_3d", "cannon_fire", Vector3.ZERO, 0.0)
		audio.call("play_ui", "click")
		audio.call("play_sfx", "no_such_sound")
		for i in 60:
			for mat: String in ["cardboard", "plastic", "glass", "metal", "ice", "wood", "rubber", "deck", "platform", "special", "???"]:
				audio.call("play_impact", mat, 0.5 + i * 0.2, Vector3.ZERO)
		var voices := int(audio.call("get_active_impact_voices"))
		_check(voices <= 6, "impact voices are limited (%d sounding after 660 requests)" % voices)
		for mat: String in ["glass", "ice", "cardboard", "wood", "plastic", "metal", "rubber", "special", "???"]:
			audio.call("play_break", mat, Vector3.ZERO)
		_check(int(audio.call("get_active_impact_voices")) <= 6, "breaks share the impact voice cap")
		audio.call("_on_setting_changed", "music_enabled", true)   # saved settings may have music off
		audio.call("play_music", "boardwalk")
		_check(str(audio.call("get_music_id")) == "boardwalk", "play_music remembers the track")
		_check(bool(audio.call("is_music_playing")), "music plays when music_enabled is true")
		# worlds 4-5: their own file when the lead has dropped it in, the boardwalk track until then
		for world_music: String in ["candy_works", "rooftop_fair", "no_such_world"]:
			audio.call("play_music", world_music)
			_check(str(audio.call("get_music_id")) == world_music, "play_music remembers '%s'" % world_music)
			_check(bool(audio.call("is_music_playing")), "music '%s' plays (own=%s, else boardwalk fallback)" % [
				world_music, str(audio.call("has_sound", "music_" + world_music))])
		audio.call("play_music", "boardwalk")
		audio.call("_on_setting_changed", "music_enabled", false)
		for i in 20:
			await process_frame
		_check(not bool(audio.call("is_music_playing")), "music stops when music_enabled goes false")
		_check(str(audio.call("get_music_id")) == "boardwalk", "track is remembered while music is disabled")
		audio.call("_on_setting_changed", "music_enabled", true)
		_check(bool(audio.call("is_music_playing")), "music resumes when music_enabled goes true again")
		audio.call("_on_setting_changed", "sfx_enabled", false)
		audio.call("play_impact", "glass", 5.0, Vector3.ZERO)
		_check(int(audio.call("get_active_impact_voices")) == 0, "no impacts while sfx_enabled is false")
		audio.call("_on_setting_changed", "sfx_enabled", true)
		audio.notification(NOTIFICATION_APPLICATION_PAUSED)
		_check(not bool(audio.call("is_music_playing")), "music pauses on APPLICATION_PAUSED")
		audio.notification(NOTIFICATION_APPLICATION_RESUMED)
		audio.call("stop_music", 0.0)
		_check(str(audio.call("get_music_id")) == "", "stop_music clears the track")
		var settings := root.get_node_or_null("Settings")
		if settings != null:                                       # leave the service as the saved settings want it
			audio.call("_on_setting_changed", "music_enabled", bool(settings.get("music_enabled")))
			audio.call("_on_setting_changed", "sfx_enabled", bool(settings.get("sfx_enabled")))
	print("RESULT %s (%d failed)" % ["OK" if _failed == 0 else "FAILED", _failed])
	quit(1 if _failed > 0 else 0)
