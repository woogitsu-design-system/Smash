extends SceneTree
## Dev check for the Candy Works products (physics only, no rendering):
##   1. towers: every new product stacked 4 high on itself, plus mixed stacks (weight on light goods, goods on the
##      weight / the jelly / the marshmallow). 5 s with damage enabled from the first tick. Reports sideways drift,
##      residual speed, dent / break events and the largest reported contact impulse after the first second.
##   2. ball tests: rebound height of a normal ball dropped 1.5 m onto each "none" product, and how far a 15 m/s
##      normal ball pushes the iron weight.
## Run: tools/sandbox.sh products run --fixed-fps 60 -s res://tools/products/candy_stability.gd

const NEW: Array[String] = ["gumball_jar", "lollipop_box", "choco_stack", "gummy_tub", "candy_cane_beam", "cupcake_tray",
		"macaron_stack", "toffee_tin", "marshmallow_block", "iron_weight", "jelly_block", "golden_candy"]
const MIXED: Array = [
	["cookie_pack", "iron_weight"], ["cereal_box", "iron_weight"], ["marshmallow_block", "iron_weight"],
	["cupcake_tray", "iron_weight"], ["macaron_stack", "iron_weight"], ["lollipop_box", "iron_weight"],
	["gumball_jar", "iron_weight"], ["jelly_block", "iron_weight"], ["iron_weight", "iron_weight", "iron_weight"],
	["iron_weight", "candy_cane_beam", "gumball_jar"], ["iron_weight", "cereal_box", "cola_glass"],
	["jelly_block", "gumball_jar"], ["jelly_block", "candy_cane_beam", "macaron_stack"], ["jelly_block", "wood_crate"],
	["marshmallow_block", "wood_crate"], ["marshmallow_block", "marshmallow_block", "toffee_tin", "gumball_jar"],
	["candy_cane_beam", "toffee_tin", "choco_stack", "cupcake_tray"], ["toffee_tin", "gummy_tub", "golden_candy"],
	["choco_stack", "choco_stack", "macaron_stack"], ["macaron_stack", "wood_crate"], ["cupcake_tray", "wood_crate"],
]

var _world: Node
var _catalog: ProductCatalog
var _t := 0.0


class Stack:
	var key := ""
	var bodies: Array[ProductBody] = []
	var start: Array[Vector3] = []
	var dents := 0
	var breaks := 0
	var peak := 0.0
	var owner_script: Object

	func on_dent(b: ProductBody, _i: float, _p: Vector3) -> void:
		dents += 1
		b.apply_dent()

	func on_break(_b: ProductBody, _i: float, _p: Vector3) -> void:
		breaks += 1

	func on_impact(_b: ProductBody, i: float, _p: Vector3, _n: Vector3) -> void:
		if owner_script._t > 1.0:
			peak = maxf(peak, i)

	## Largest per-collider contact impulse on any body of the stack this tick (same sum as ProductBody).
	func sample() -> void:
		if owner_script._t <= 1.0:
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
	_static_box(Vector3(0, -0.5, 0), Vector3(400, 1, 40))
	var stacks: Array[Stack] = []
	var x := -150.0
	for pid in NEW:
		stacks.append(_stack([pid, pid, pid, pid], x))
		x += 4.0
	for ids: Array in MIXED:
		stacks.append(_stack(ids, x))
		x += 4.0
	# positive controls: these MUST report damage, otherwise the "dents 0 / breaks 0" columns prove nothing
	var ctl_drop := _stack(["cookie_pack"], x)
	ctl_drop.bodies.append_array(_stack(["iron_weight"], x).bodies)
	ctl_drop.bodies[1].dent_requested.connect(ctl_drop.on_dent)
	ctl_drop.bodies[1].global_position.y = 0.2 + 0.18 + 0.6          # weight dropped 0.6 m onto the pack
	var ctl_ball := _stack(["gumball_jar"], x + 4.0)
	var ctl_ball2 := _stack(["macaron_stack"], x + 8.0)
	var cfg0 := ProjectileFactory.load_config()
	_ball(cfg0, Vector3(x + 4.0, 0.23, 2.0), Vector3(0, 0.6, -float(cfg0["base_speed"])))
	_ball(cfg0, Vector3(x + 8.0, 0.25, 2.0), Vector3(0, 0.6, -float(cfg0["base_speed"])))
	for i in 300:
		await physics_frame
		_t += 1.0 / 60.0
		for s in stacks:
			s.sample()
	print("== positive controls ==")
	# informational (not a control): the reported impulse is limited by the light body's own mass
	print("info weight dropped 0.6 m on cookie_pack: dents %d" % ctl_drop.dents)
	print("%s 15 m/s ball into gumball_jar: breaks %d" % ["OK  " if ctl_ball.breaks > 0 else "FAIL", ctl_ball.breaks])
	print("%s 15 m/s ball into macaron_stack: breaks %d" % ["OK  " if ctl_ball2.breaks > 0 else "FAIL", ctl_ball2.breaks])
	print("== towers (bottom -> top), 5 s, damage on ==")
	var bad := 0
	for s in stacks:
		var drift := 0.0
		var speed := 0.0
		var sink := 0.0
		for k in s.bodies.size():
			var b := s.bodies[k]
			var d := b.global_position - s.start[k]
			drift = maxf(drift, Vector2(d.x, d.z).length())
			sink = maxf(sink, absf(d.y))
			speed = maxf(speed, b.linear_velocity.length() + b.angular_velocity.length() * 0.2)
		var ok := drift < 0.03 and sink < 0.03 and speed < 0.05 and s.dents == 0 and s.breaks == 0
		if not ok:
			bad += 1
		print("%s %-70s drift %.3f  dy %.3f  speed %.3f  dents %d  breaks %d  resting impulse (max, after 1 s) %.2f" % [
				"OK  " if ok else "FAIL", s.key, drift, sink, speed, s.dents, s.breaks, s.peak])
	print("towers: %d/%d stable and undamaged" % [stacks.size() - bad, stacks.size()])
	await _balls()
	quit(0)


func _stack(ids: Array, x: float) -> Stack:
	var s := Stack.new()
	s.owner_script = self
	s.key = " + ".join(PackedStringArray(ids))
	var y := 0.0
	for pid: String in ids:
		var prof := _catalog.get_profile(pid)
		var dims: Vector3 = prof["dimensions"]
		var b := ProductBody.new()
		b.setup("t", prof, false)
		_world.add_child(b)
		b.global_position = Vector3(x, y + dims.y * 0.5 + 0.002, 0)
		b.damage_enabled = true
		b.can_sleep = false          # keep reporting contacts so the resting load is measured
		b.dent_requested.connect(s.on_dent)
		b.break_requested.connect(s.on_break)
		b.impact_reported.connect(s.on_impact)
		s.bodies.append(b)
		s.start.append(b.global_position)
		y += dims.y + 0.002
	return s


func _balls() -> void:
	var cfg := ProjectileFactory.load_config()
	print("== ball tests (normal ball %.2f kg, bounce %.2f) ==" % [float(cfg["mass"]), float(cfg["bounce"])])
	var x := 100.0
	var drops: Array = []
	for pid: String in ["jelly_block", "marshmallow_block", "iron_weight", "golden_candy", "wood_crate", "cereal_box"]:
		var prof := _catalog.get_profile(pid)
		var dims: Vector3 = prof["dimensions"]
		var b := ProductBody.new()
		b.setup("t", prof, false)
		_world.add_child(b)
		b.global_position = Vector3(x, dims.y * 0.5, 0)
		var ball := _ball(cfg, Vector3(x, dims.y + 1.5, 0), Vector3.ZERO)
		drops.append({"pid": pid, "ball": ball, "top": dims.y, "peak": 0.0, "hit": false})
		x += 4.0
	# push test: 15 m/s horizontal hit on the weight / a wood crate / a jelly resting on the floor
	var pushes: Array = []
	for pid: String in ["iron_weight", "wood_crate_long", "wood_crate", "jelly_block"]:
		var prof := _catalog.get_profile(pid)
		var dims: Vector3 = prof["dimensions"]
		var b := ProductBody.new()
		b.setup("t", prof, false)
		_world.add_child(b)
		b.global_position = Vector3(x, dims.y * 0.5, 0)
		var ball := _ball(cfg, Vector3(x, dims.y * 0.5, 2.0), Vector3(0, 0.6, -float(cfg["base_speed"])))
		pushes.append({"pid": pid, "body": b, "ball": ball, "z0": 0.0, "peak_ball": 0.0})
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
