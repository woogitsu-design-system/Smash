extends SceneTree
## Dev check for the Rooftop Fair products (physics only, no rendering):
##   1. structures, 5 s with damage enabled from the first tick: every new product stacked 4 high on itself; the
##      3-2-1 tin-can pyramid; the fair plank as a bridge between two supports with goods on it; the sandbag on
##      light goods / on cans, and goods on the sandbag. Reports sideways drift, residual speed, dent / break
##      events and the largest reported contact impulse after the first second.
##   2. positive controls: a 15 m/s normal ball into EVERY breakable new product standing alone (peak reported
##      impulse vs its break_impulse, dents / breaks) and into the can pyramid (how many cans it knocks away).
##   3. ball tests on the sandbag: rebound height and push distance, next to iron_weight / wood_crate.
## Run: tools/sandbox.sh products run --fixed-fps 60 -s res://tools/products/fair_stability.gd

const NEW: Array[String] = ["popcorn_bucket", "cotton_candy_tub", "candy_apple_tray", "soda_cup", "pretzel_box",
		"lemonade_jug", "plush_box", "ring_toss_crate", "tin_can_red", "tin_can_teal", "sandbag", "fair_plank"]
const BREAKABLE: Array[String] = ["popcorn_bucket", "cotton_candy_tub", "candy_apple_tray", "soda_cup", "pretzel_box",
		"lemonade_jug", "plush_box", "ring_toss_crate", "tin_can_red", "tin_can_teal", "fair_plank"]
## heavy box on ONE tall, narrow plastic cylinder: the bag keeps creeping (also with the older orange_bottle) - reported, not counted
const KNOWN_CREEP: Array[String] = ["soda_cup + sandbag", "orange_bottle + sandbag"]
const PYRAMID: Array = [[["tin_can_red", -0.27], ["tin_can_teal", 0.0], ["tin_can_red", 0.27]],
		[["tin_can_teal", -0.135], ["tin_can_red", 0.135]], [["tin_can_teal", 0.0]]]
## every structure is a list of layers (bottom -> top); a layer is a list of [product id, x offset]
const STRUCTURES: Array = [
	# tin-can pyramids
	[[["tin_can_red", -0.27], ["tin_can_teal", 0.0], ["tin_can_red", 0.27]], [["tin_can_teal", -0.135], ["tin_can_red", 0.135]], [["tin_can_teal", 0.0]]],
	[[["tin_can_red", -0.405], ["tin_can_teal", -0.135], ["tin_can_red", 0.135], ["tin_can_teal", 0.405]],
			[["tin_can_teal", -0.27], ["tin_can_red", 0.0], ["tin_can_teal", 0.27]], [["tin_can_red", -0.135], ["tin_can_teal", 0.135]], [["tin_can_red", 0.0]]],
	[[["fair_plank", 0.0]], [["tin_can_red", -0.27], ["tin_can_teal", 0.0], ["tin_can_red", 0.27]], [["tin_can_teal", -0.135], ["tin_can_red", 0.135]], [["tin_can_teal", 0.0]]],
	# the plank as a bridge / shelf
	[[["ring_toss_crate", -0.46], ["ring_toss_crate", 0.46]], [["fair_plank", 0.0]], [["lemonade_jug", -0.4], ["popcorn_bucket", 0.0], ["soda_cup", 0.4]]],
	[[["tin_can_red", -0.56], ["tin_can_teal", 0.56]], [["fair_plank", 0.0]], [["sandbag", 0.0]]],
	[[["plush_box", -0.45], ["plush_box", 0.45]], [["fair_plank", 0.0]], [["tin_can_red", -0.5], ["cotton_candy_tub", 0.0], ["tin_can_teal", 0.5]],
			[["fair_plank", 0.0]], [["candy_apple_tray", 0.0]]],
	[[["wood_crate", -0.46], ["wood_crate", 0.46]], [["fair_plank", 0.0]], [["iron_weight", 0.0]]],
	[[["soda_cup", -0.58], ["lemonade_jug", 0.0], ["soda_cup", 0.58]], [["fair_plank", 0.0]], [["sandbag", -0.4], ["sandbag", 0.4]]],
	[[["cola_glass", -0.55], ["cola_glass", 0.55]], [["fair_plank", 0.0]], [["jam_red", -0.3], ["cereal_box", 0.25]]],
	# the sandbag on light goods and on cans
	[[["popcorn_bucket", 0.0]], [["sandbag", 0.0]]],
	[[["plush_box", 0.0]], [["sandbag", 0.0]]],
	[[["cotton_candy_tub", 0.0]], [["sandbag", 0.0]]],
	[[["candy_apple_tray", 0.0]], [["sandbag", 0.0]]],
	[[["pretzel_box", 0.0]], [["sandbag", 0.0]]],
	[[["soda_cup", 0.0]], [["sandbag", 0.0]]],
	[[["soda_cup", 0.0]], [["iron_weight", 0.0]]],
	[[["soda_cup", -0.13], ["soda_cup", 0.13]], [["sandbag", 0.0]]],
	[[["orange_bottle", 0.0]], [["sandbag", 0.0]]],
	[[["tin_can_red", -0.11], ["tin_can_teal", 0.16]], [["sandbag", 0.0]]],
	[[["tin_can_red", 0.0]], [["sandbag", 0.0]]],
	[[["lemonade_jug", 0.0]], [["sandbag", 0.0]]],
	[[["cookie_pack", 0.0]], [["sandbag", 0.0]]],
	[[["marshmallow_block", 0.0]], [["sandbag", 0.0]]],
	# goods on the sandbag
	[[["sandbag", 0.0]], [["lemonade_jug", 0.0]]],
	[[["sandbag", 0.0]], [["tin_can_red", -0.12], ["tin_can_teal", 0.12]], [["tin_can_red", 0.0]]],
	[[["sandbag", 0.0]], [["sandbag", 0.0]], [["sandbag", 0.0]], [["popcorn_bucket", 0.0]]],
	[[["sandbag", 0.0]], [["fair_plank", 0.0]], [["ring_toss_crate", -0.4], ["plush_box", 0.4]]],
	[[["sandbag", 0.0]], [["iron_weight", 0.0]]],
	[[["iron_weight", 0.0]], [["sandbag", 0.0]], [["cotton_candy_tub", 0.0]]],
	[[["ring_toss_crate", 0.0]], [["ring_toss_crate", 0.0]], [["sandbag", 0.0]], [["lemonade_jug", 0.0]]],
]

var _world: Node
var _catalog: ProductCatalog
var _t := 0.0


class Group:
	var key := ""
	var bodies: Array[ProductBody] = []
	var start: Array[Vector3] = []
	var dents := 0
	var breaks := 0
	var peak := 0.0          # largest per-collider impulse while resting (after 1 s)
	var hit := 0.0           # largest impact_reported impulse at any time
	var owner_script: Object

	func on_dent(b: ProductBody, _i: float, _p: Vector3) -> void:
		dents += 1
		b.apply_dent()

	func on_break(_b: ProductBody, _i: float, _p: Vector3) -> void:
		breaks += 1

	func on_impact(_b: ProductBody, i: float, _p: Vector3, _n: Vector3) -> void:
		hit = maxf(hit, i)

	func sample(always: bool = false) -> void:
		if owner_script._t <= 1.0 and not always:
			return
		for b in bodies:
			if not is_instance_valid(b) or b.is_destroyed:
				continue
			var st := PhysicsServer3D.body_get_direct_state(b.get_rid())
			var by := {}
			for i in st.get_contact_count():
				var cid := st.get_contact_collider_id(i)
				by[cid] = by.get(cid, Vector3.ZERO) + st.get_contact_impulse(i)
			for v: Vector3 in by.values():
				peak = maxf(peak, v.length())


func _initialize() -> void:
	await process_frame
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	_world = vp
	_catalog = ProductCatalog.load_default()
	_static_box(Vector3(0, -0.5, 0), Vector3(800, 1, 40))
	var groups: Array[Group] = []
	var x := -300.0
	for pid in NEW:
		groups.append(_build([[[pid, 0.0]], [[pid, 0.0]], [[pid, 0.0]], [[pid, 0.0]]], x))
		x += 5.0
	for layers: Array in STRUCTURES:
		groups.append(_build(layers, x))
		x += 5.0
	# positive controls: one of each breakable product alone on the floor, hit by a 15 m/s normal ball
	var cfg := ProjectileFactory.load_config()
	var speed := float(cfg["base_speed"])
	var controls: Array[Group] = []
	for pid in BREAKABLE:
		var c := _build([[[pid, 0.0]]], x)
		var h: float = (_catalog.get_profile(pid)["dimensions"] as Vector3).y
		_ball(cfg, Vector3(x, maxf(h * 0.5, 0.13), 2.0), Vector3(0, 0.6, -speed))
		controls.append(c)
		x += 5.0
	# ... and with a load on top (a sandbag), where the cap on reported contacts used to hide hits
	var loaded: Array[Group] = []
	for pid in ["tin_can_red", "plush_box", "popcorn_bucket", "pretzel_box", "ring_toss_crate"]:
		var c := _build([[[pid, 0.0]], [["sandbag", 0.0]]], x)
		var h: float = (_catalog.get_profile(pid)["dimensions"] as Vector3).y
		_ball(cfg, Vector3(x, maxf(h * 0.5, 0.13), 2.0), Vector3(0, 0.6, -speed))
		loaded.append(c)
		x += 5.0
	# plank bridge hit in the middle of its span (normal ball)
	var bridge := _build([[["ring_toss_crate", -0.46], ["ring_toss_crate", 0.46]], [["fair_plank", 0.0]], [["tin_can_red", 0.0]]], x)
	_ball(cfg, Vector3(x, 0.44 + 0.1, 2.0), Vector3(0, 0.6, -speed))
	x += 5.0
	# pyramids: ball into the middle row
	var pyr := _build(PYRAMID, x)
	_ball(cfg, Vector3(x, 0.32 + 0.16, 2.0), Vector3(0, 0.6, -speed))
	x += 5.0
	var pyr_low := _build(PYRAMID, x)
	_ball(cfg, Vector3(x + 0.135, 0.16, 2.0), Vector3(0, 0.6, -speed))
	x += 5.0
	for i in 300:
		await physics_frame
		_t += 1.0 / 60.0
		for s in groups:
			s.sample()
		for s in controls:
			s.sample(true)
	print("== positive controls: 15 m/s normal ball (%.2f kg) into one product standing alone ==" % float(cfg["mass"]))
	for c in controls:
		var prof := _catalog.get_profile(c.key)
		var want := float(prof["break_impulse"])
		var reacted := c.dents + c.breaks > 0
		print("%s %-18s %-8s mass %.2f  threshold %.1f  peak impulse %.2f (x%.1f)  dents %d  breaks %d" % [
				"OK  " if reacted else "FAIL", c.key, prof["damage_mode"], float(prof["mass"]), want, c.peak, c.peak / want, c.dents, c.breaks])
	print("== same hit with a 4 kg sandbag resting on the product ==")
	for c in loaded:
		print("%s %-34s peak impulse %.2f  dents %d  breaks %d" % ["OK  " if c.dents + c.breaks > 0 else "FAIL", c.key, c.hit, c.dents, c.breaks])
	print("%s plank bridge hit mid-span: peak %.2f  dents (cracks) %d  breaks %d" % [
			"OK  " if bridge.dents + bridge.breaks > 0 else "FAIL", bridge.hit, bridge.dents, bridge.breaks])
	for it: Array in [["middle row", pyr], ["bottom row", pyr_low]]:
		var p: Group = it[1]
		var moved := 0
		for k in p.bodies.size():
			if (p.bodies[k].global_position - p.start[k]).length() > 0.2:
				moved += 1
		print("%s can pyramid, ball into the %s: %d/6 cans knocked away (> 0.2 m), dents %d" % ["OK  " if moved >= 3 else "FAIL", it[0], moved, p.dents])
	print("== structures (bottom -> top), 5 s, damage on ==")
	var bad := 0
	for s in groups:
		var drift := 0.0
		var speed_max := 0.0
		var sink := 0.0
		for k in s.bodies.size():
			var b := s.bodies[k]
			var d := b.global_position - s.start[k]
			drift = maxf(drift, Vector2(d.x, d.z).length())
			sink = maxf(sink, absf(d.y))
			speed_max = maxf(speed_max, b.linear_velocity.length() + b.angular_velocity.length() * 0.2)
		var ok := drift < 0.03 and sink < 0.03 and speed_max < 0.05 and s.dents == 0 and s.breaks == 0
		var known := not ok and KNOWN_CREEP.has(s.key) and s.dents == 0 and s.breaks == 0 and drift < 0.1
		if not ok and not known:
			bad += 1
		print("%s %-110s drift %.3f  dy %.3f  speed %.3f  dents %d  breaks %d  resting impulse %.2f" % [
				"OK  " if ok else ("KNOWN" if known else "FAIL"), s.key, drift, sink, speed_max, s.dents, s.breaks, s.peak])
	print("structures: %d/%d stable and undamaged (%d known creeping pairs listed above are excluded)" % [
			groups.size() - bad - KNOWN_CREEP.size(), groups.size() - KNOWN_CREEP.size(), KNOWN_CREEP.size()])
	await _balls()
	quit(0)


## Layers of [id, x offset]; every layer rests on the tallest item of the layer below.
func _build(layers: Array, x: float) -> Group:
	var s := Group.new()
	s.owner_script = self
	var names := PackedStringArray()
	var y := 0.0
	for layer: Array in layers:
		var top := 0.0
		var ids := PackedStringArray()
		for it: Array in layer:
			var pid: String = it[0]
			var prof := _catalog.get_profile(pid)
			var dims: Vector3 = prof["dimensions"]
			var b := ProductBody.new()
			b.setup("t", prof, false)
			_world.add_child(b)
			b.global_position = Vector3(x + float(it[1]), y + dims.y * 0.5 + 0.002, 0)
			b.damage_enabled = true
			b.can_sleep = false          # keep reporting contacts so the resting load is measured
			b.dent_requested.connect(s.on_dent)
			b.break_requested.connect(s.on_break)
			b.impact_reported.connect(s.on_impact)
			s.bodies.append(b)
			s.start.append(b.global_position)
			top = maxf(top, dims.y)
			ids.append(pid)
		names.append(ids[0] if ids.size() == 1 else "(" + " ".join(ids) + ")")
		y += top + 0.002
	s.key = " + ".join(names)
	return s


func _balls() -> void:
	var cfg := ProjectileFactory.load_config()
	print("== ball tests (normal ball %.2f kg, bounce %.2f) ==" % [float(cfg["mass"]), float(cfg["bounce"])])
	var x := 150.0
	var drops: Array = []
	for pid: String in ["sandbag", "iron_weight", "marshmallow_block", "wood_crate", "fair_plank", "plush_box"]:
		var prof := _catalog.get_profile(pid)
		var dims: Vector3 = prof["dimensions"]
		var b := ProductBody.new()
		b.setup("t", prof, false)
		_world.add_child(b)
		b.global_position = Vector3(x, dims.y * 0.5, 0)
		var ball := _ball(cfg, Vector3(x, dims.y + 1.5, 0), Vector3.ZERO)
		drops.append({"pid": pid, "ball": ball, "top": dims.y, "peak": 0.0, "hit": false})
		x += 5.0
	var pushes: Array = []
	for pid: String in ["sandbag", "iron_weight", "wood_crate_long", "wood_crate", "ring_toss_crate", "fair_plank"]:
		var prof := _catalog.get_profile(pid)
		var dims: Vector3 = prof["dimensions"]
		var b := ProductBody.new()
		b.setup("t", prof, false)
		_world.add_child(b)
		b.global_position = Vector3(x, dims.y * 0.5, 0)
		var ball := _ball(cfg, Vector3(x, maxf(dims.y * 0.5, 0.125), 2.0), Vector3(0, 0.6, -float(cfg["base_speed"])))
		pushes.append({"pid": pid, "body": b, "ball": ball})
		x += 6.0
	for i in 240:
		await physics_frame
		for d: Dictionary in drops:
			var ball: RigidBody3D = d["ball"]
			if ball.linear_velocity.y > 0.05:
				d["hit"] = true
			if d["hit"]:
				d["peak"] = maxf(d["peak"], ball.global_position.y - float(cfg["radius"]) - float(d["top"]))
	for d: Dictionary in drops:
		print("drop 1.5 m on %-18s rebound %.2f m" % [d["pid"], d["peak"]])
	for p: Dictionary in pushes:
		var b: ProductBody = p["body"]
		print("15 m/s hit on %-16s (%.1f kg) pushed %.2f m, tilt %.0f deg" % [p["pid"], b.mass, absf(b.global_position.z),
				rad_to_deg(b.global_transform.basis.y.angle_to(Vector3.UP))])


func _ball(cfg: Dictionary, pos: Vector3, vel: Vector3) -> RigidBody3D:
	var rb := RigidBody3D.new()
	var cs := CollisionShape3D.new()
	var sh := SphereShape3D.new()
	sh.radius = float(cfg["radius"])
	cs.shape = sh
	rb.add_child(cs)
	rb.mass = float(cfg["mass"])
	var pm := PhysicsMaterial.new()
	pm.friction = float(cfg["friction"])
	pm.bounce = float(cfg["bounce"])
	rb.physics_material_override = pm
	rb.collision_layer = ProductBody.LAYER_PROJECTILE
	rb.collision_mask = ProductBody.LAYER_WORLD | ProductBody.LAYER_PRODUCT
	rb.continuous_cd = true
	_world.add_child(rb)
	rb.global_position = pos
	rb.linear_velocity = vel
	return rb


func _static_box(pos: Vector3, size: Vector3) -> void:
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	sb.collision_layer = ProductBody.LAYER_WORLD
	_world.add_child(sb)
	sb.global_position = pos
