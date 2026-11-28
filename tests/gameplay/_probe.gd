extends SceneTree
# temporary probe: contact impulses + sim speed
var bodies: Array = []
var maxima: Dictionary = {}
func _initialize() -> void:
	var cat := ProductCatalog.load_default()
	print("catalog ", cat.products.size(), " errors ", cat.errors)
	var world := Node3D.new()
	root.add_child(world)
	var plat := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 1.08; cyl.height = 0.16
	cs.shape = cyl
	plat.add_child(cs)
	plat.position = Vector3(0, 0.72, 0)
	world.add_child(plat)
	var y := 0.8
	var names := ["wood_crate", "jam_red", "ice_beam", "cola_glass", "ice_beam", "soda_blue", "wood_crate", "wood_crate", "wood_crate"]
	for nm in names:
		var p := cat.get_profile(nm)
		var b := ProductBody.new()
		b.setup(nm + str(bodies.size()), p, false)
		var d: Vector3 = p["dimensions"]
		b.position = Vector3(0, y + d.y * 0.5, 0)
		y += d.y
		world.add_child(b)
		b.damage_enabled = true
		b.impact_reported.connect(func(body, imp, pos, nrm): maxima[body.item_id] = maxf(maxima.get(body.item_id, 0.0), imp))
		b.break_requested.connect(func(body, imp, pos): print("BREAK ", body.item_id, " ", imp); body._pending = false)
		b.dent_requested.connect(func(body, imp, pos): print("DENT ", body.item_id, " ", imp); body.apply_dent())
		bodies.append(b)
	var t0 := Time.get_ticks_msec()
	for i in 180:
		await physics_frame
	print("180 ticks in ms: ", Time.get_ticks_msec() - t0)
	print("rest maxima: ", maxima)
	for b in bodies:
		print(b.item_id, " y=", b.position.y, " sleeping=", b.sleeping)
	maxima.clear()
	# shoot a ball at the cola
	var ball := RigidBody3D.new()
	var s := SphereShape3D.new(); s.radius = 0.12
	var bc := CollisionShape3D.new(); bc.shape = s
	ball.add_child(bc)
	ball.mass = 0.45
	ball.continuous_cd = true
	ball.collision_layer = 4
	ball.collision_mask = 3
	ball.position = Vector3(0, 1.75, 3.0)
	ball.linear_velocity = Vector3(0, 0.6, -15)
	world.add_child(ball)
	for i in 120:
		await physics_frame
	print("hit maxima: ", maxima)
	for b in bodies:
		print(b.item_id, " pos=", b.position)
	quit()
