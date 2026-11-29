extends SceneTree
## Water (CI, headless): the real Gameplay scene on a boardwalk level, with scenery (the deck collider
## and the water metadata come from Boardwalk.tscn) but without HUD.
##  * a product dropped over the sea behind the deck does not rest on an invisible floor: it ends at / below
##    the water surface, is counted as removed and is freed within a few seconds;
##  * a floater (cardboard) stays near the surface while it bobs, a sinker (glass / metal) goes under;
##  * a product dropped on the deck (inside the deck rectangle) rests at y ~ its half height (deck top y = 0);
##  * the cannon ball over the sea is taken by the water too.
##   godot --headless --fixed-fps 60 -s res://tests/gameplay/test_water.gd

const GAMEPLAY_SCENE := "res://scenes/gameplay/Gameplay.tscn"

var _failed := 0


func _check(ok: bool, msg: String) -> void:
	print(("PASS " if ok else "FAIL ") + msg)
	if not ok:
		_failed += 1


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


func _pick(g: Node, floats: bool, skip: Array) -> ProductBody:
	for b: ProductBody in g.bodies:
		if not skip.has(b) and WaterService.material_floats(b.material_name) == floats:
			return b
	return null


func _drop(b: ProductBody, pos: Vector3) -> void:
	b.global_position = pos
	b.linear_velocity = Vector3.ZERO
	b.angular_velocity = Vector3.ZERO
	b.sleeping = false
	b.reset_physics_interpolation()


func _initialize() -> void:
	if not ResourceLoader.exists("res://scenes/world/boardwalk/Boardwalk.tscn") or not ResourceLoader.exists(GAMEPLAY_SCENE):
		print("SKIP water: boardwalk / gameplay scene missing")
		quit(0)
		return
	var g: Node = (load(GAMEPLAY_SCENE) as PackedScene).instantiate()
	g.options = {"level_id": 16, "energy_multiplier": 1.0, "bonus_shots": 0, "profile": null, "hud": false, "goal_required": 999}
	root.add_child(g)
	await _ticks(5)
	if g.load_failed:
		print("FAIL water: level did not load")
		quit(1)
		return
	var water: WaterService = g.water
	_check(water != null and water.enabled, "boardwalk declares water (water_y / deck_rect metadata)")
	if water == null:
		quit(1)
		return
	var wy := water.water_y
	var rect := water.deck_rect
	print("INFO water_y=%.2f deck_rect=%s" % [wy, rect])
	_check(not water.is_over_water(Vector3(0, 0, 0)) and water.is_over_water(Vector3(0, 0, rect.position.y - 1.0))
			and water.is_over_water(Vector3(rect.end.x + 1.0, 0, 0)), "deck is not water; behind / right of the deck is")
	var t := 0
	while not g.is_ready_to_shoot() and t < 300:
		await physics_frame
		t += 1
	_check(g.is_ready_to_shoot(), "level reaches READY")

	var floater := _pick(g, true, [])
	var sinker := _pick(g, false, [])
	var on_deck := _pick(g, true, [floater])
	_check(floater != null and sinker != null and on_deck != null, "level has a floating and a sinking product")
	if floater == null or sinker == null or on_deck == null:
		quit(1)
		return
	var removed_before: int = g.tracker.removed_count()
	var f_id := floater.item_id
	var s_id := sinker.item_id
	var d_half: float = minf(on_deck.half_extent_y, on_deck.bounding_radius)
	print("INFO floater=%s (%s) sinker=%s (%s) deck=%s" % [floater.product_id, floater.material_name, sinker.product_id, sinker.material_name, on_deck.product_id])
	var back_z := rect.position.y - 1.5
	_drop(floater, Vector3(-0.8, 1.2, back_z))
	_drop(sinker, Vector3(0.8, 1.2, back_z))
	_drop(on_deck, Vector3(-3.5, on_deck.bounding_radius + 0.3, 3.0))

	# 1.5 s later: both are in the water (not resting at y = 0), counted, the floater still bobbing at the surface
	await _ticks(90)
	_check(g.tracker.is_gone(f_id) and g.tracker.is_gone(s_id), "both products in the sea count as gone")
	_check(g.tracker.removed_count() >= removed_before, "removed count did not go down (%d -> %d)" % [removed_before, g.tracker.removed_count()])
	var f_ok := is_instance_valid(floater) and water.is_wet(floater)
	_check(f_ok, "floater entered the water and is still there after 1.5 s")
	if f_ok:
		var fy := floater.global_position.y
		_check(absf(fy - wy) < 0.25, "floater bobs at the surface (y=%.2f, water %.2f)" % [fy, wy])
		_check(floater.linear_velocity.length() < 0.6, "floater drifts slowly (%.2f m/s)" % floater.linear_velocity.length())
	if is_instance_valid(sinker):
		_check(water.is_wet(sinker) and sinker.global_position.y < wy - 0.05, "sinker is going under (y=%.2f)" % sinker.global_position.y)
	else:
		print("PASS sinker already sunk and freed")

	# within 5 s of the drop everything in the water has been freed
	await _ticks(210)
	_check(not is_instance_valid(floater), "floater removed within 5 s")
	_check(not is_instance_valid(sinker), "sinker removed within 5 s")
	_check(water.active_count() == 0, "no body left in the water pool (%d)" % water.active_count())
	var live := 0
	for b: ProductBody in g.bodies:
		if not is_instance_valid(b):
			live = -999
	_check(live == 0, "Gameplay.bodies holds no freed instance")

	# the product on the deck is still there, resting on the deck top
	_check(is_instance_valid(on_deck) and not water.is_wet(on_deck), "product on the deck did not enter the water")
	if is_instance_valid(on_deck):
		var y := on_deck.global_position.y
		_check(y > d_half - 0.03 and y < on_deck.bounding_radius + 0.03, "product on the deck rests on y = 0 (centre y=%.3f, half=%.3f)" % [y, d_half])
		_check(on_deck.linear_velocity.length() < 0.2, "product on the deck is at rest")

	# pause: a floater in the water must not age / vanish while the game is paused
	var paused_b := _pick(g, true, [on_deck])
	if paused_b != null:
		_drop(paused_b, Vector3(0.0, 0.4, back_z))
		await _ticks(60)
		_check(water.is_wet(paused_b), "second floater is in the water")
		g.set_paused(true)
		await _ticks(360)
		_check(is_instance_valid(paused_b) and water.is_wet(paused_b), "floater survives a 6 s pause")
		g.set_paused(false)
		await _ticks(260)
		_check(not is_instance_valid(paused_b), "floater removed after resume")

	# debris: a glass product shattered just above the sea -> pieces splash, sink and go back to the pool clean
	var glass := _pick(g, false, [])
	if glass != null:
		_drop(glass, Vector3(0.5, wy + 0.5, back_z))
		await _ticks(2)
		g.destruction.shatter(glass, glass.global_position)
		_check(g.destruction.active_debris_count() > 0, "shatter spawned debris (%d)" % g.destruction.active_debris_count())
		var wet_seen := 0
		for i in 150:
			await physics_frame
			var w := 0
			for k in g.destruction._wet.size():
				if g.destruction._wet[k] != 0:
					w += 1
			wet_seen = maxi(wet_seen, w)
		_check(wet_seen > 0, "debris pieces entered the water (max %d wet at once)" % wet_seen)
		_check(g.destruction.active_debris_count() == 0, "all wet debris released within 2.5 s (%d left)" % g.destruction.active_debris_count())
		var clean := true
		for rb: RigidBody3D in g.destruction._pool:
			if not is_equal_approx(rb.gravity_scale, 1.0) or not is_equal_approx(rb.linear_damp, 0.2):
				clean = false
		_check(clean, "pooled debris bodies have gravity / damping restored")

	# the ball over the sea: splashes, floats, is freed and Gameplay forgets it
	if g.is_ready_to_shoot():
		_check(g.fire_at(Vector3(0.0, 2.0, 0.0)), "shot fired")
		await _ticks(2)
		var ball: RigidBody3D = g.projectile
		_check(is_instance_valid(ball), "ball exists")
		if is_instance_valid(ball):
			ball.global_position = Vector3(-0.5, 0.2, back_z)
			ball.linear_velocity = Vector3(0.0, -2.0, -1.0)
			await _ticks(40)
			_check(is_instance_valid(ball) and water.is_wet(ball), "ball entered the water")
			if is_instance_valid(ball):
				_check(absf(ball.global_position.y - wy) < 0.3, "ball floats at the surface (y=%.2f)" % ball.global_position.y)
			await _ticks(300)
			_check(not is_instance_valid(ball) and not is_instance_valid(g.projectile), "ball freed and forgotten by Gameplay")
			_check(g.is_ready_to_shoot() or g.is_finished(), "shot resolved (state %d)" % g.flow.state)
	else:
		print("INFO level not READY for the ball shot (state %d)" % g.flow.state)

	print("RESULT %s (%d failed)" % ["PASS" if _failed == 0 else "FAIL", _failed])
	g.queue_free()
	await _ticks(2)
	quit(1 if _failed > 0 else 0)
