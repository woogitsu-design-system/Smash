class_name DestructionService
extends Node3D
## Turns a "break" / "dent" request of a ProductBody into what the player sees:
## the product disappears (shatter) or swaps to its damaged look (dent), its debris
## scene pieces become light pooled rigid bodies (layer 4, collide with the static
## world only so they never influence the puzzle), plus VFX + audio hooks.
## Debris is purely cosmetic and never counted.

signal product_destroyed(body: ProductBody, position: Vector3)
signal product_dented(body: ProductBody, position: Vector3)

const POOL_SIZE := 40
const DEBRIS_LIFETIME := 3.4
const DEBRIS_FADE := 0.6
const MAX_SPILL_PIECES := 4
const PARK_POS := Vector3(0.0, -60.0, 0.0)
const WET_LIFETIME := 1.5        ## s a debris piece stays visible once it is in the water
const DRY := 0
const WET_FLOAT := 1
const WET_SINK := 2

var vfx: Node = null             ## VFXPool (optional)
var audio: Node = null           ## AudioService (optional)
var water: WaterService = null   ## optional: debris that lands in the sea splashes, then floats or sinks
var cosmetic_enabled: bool = true  ## false in headless sims: no debris / vfx / audio

var _pool: Array[RigidBody3D] = []
var _life: PackedFloat32Array = PackedFloat32Array()
var _visuals: Array[Node3D] = []
var _base_scale: PackedVector3Array = PackedVector3Array()
var _sinks: PackedByteArray = PackedByteArray()   ## 1 = glass / metal piece
var _wet: PackedByteArray = PackedByteArray()     ## DRY | WET_FLOAT | WET_SINK
var _cursor: int = 0
var _scene_cache: Dictionary = {}
var _fallback_mats: Dictionary = {}
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = 0x5eed5
	if cosmetic_enabled:
		_build_pool()


func _build_pool() -> void:
	for i in POOL_SIZE:
		var rb := RigidBody3D.new()
		rb.name = "Debris%02d" % i
		rb.collision_layer = 0
		rb.collision_mask = 0
		rb.mass = 0.05
		rb.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
		rb.freeze = true
		rb.can_sleep = true
		rb.linear_damp = 0.2
		rb.angular_damp = 0.6
		var pm := PhysicsMaterial.new()
		pm.friction = 0.7
		pm.bounce = 0.2
		rb.physics_material_override = pm
		var cs := CollisionShape3D.new()
		cs.shape = BoxShape3D.new()
		rb.add_child(cs)
		rb.position = PARK_POS
		rb.visible = false
		add_child(rb)
		_pool.append(rb)
		_life.append(0.0)
		_visuals.append(null)
		_base_scale.append(Vector3.ONE)
		_sinks.append(0)
		_wet.append(DRY)


## Preload a product's debris scene so breaking it later does not hitch.
func warm_up(profile: Dictionary) -> void:
	if not cosmetic_enabled:
		return
	var path := str(profile.get("debris_scene", ""))
	if path.is_empty() or _scene_cache.has(path):
		return
	if ResourceLoader.exists(path):
		_scene_cache[path] = load(path) as PackedScene
	else:
		_scene_cache[path] = null


## Shatter: the product is confirmed destroyed and leaves the tree.
func shatter(body: ProductBody, hit_position: Vector3) -> void:
	if body.is_destroyed or not is_instance_valid(body):
		return
	body.mark_destroyed()
	var xform := body.global_transform
	var vel := body.linear_velocity
	product_destroyed.emit(body, xform.origin)
	if cosmetic_enabled:
		_spawn_debris(body.profile, xform, vel, 99, 1.0)
		if vfx != null and vfx.has_method("spawn_break"):
			vfx.call("spawn_break", body.material_name, xform.origin, body.tint)
		if audio != null and audio.has_method("play_break"):
			audio.call("play_break", body.material_name, xform.origin)
	body.collision_layer = 0
	body.collision_mask = 0
	body.visible = false
	body.queue_free()


## Dent / first crumble stage: swap the look, spill a few pieces, keep the body.
func dent(body: ProductBody, hit_position: Vector3, impulse: float) -> void:
	if body.is_destroyed or not is_instance_valid(body):
		return
	var first := not body.is_damaged
	body.apply_dent()
	if not first:
		return
	product_dented.emit(body, hit_position)
	if cosmetic_enabled:
		if body.damage_mode == "dent":
			_spawn_debris(body.profile, body.global_transform, body.linear_velocity, MAX_SPILL_PIECES, 0.6)
		if vfx != null and vfx.has_method("spawn_impact"):
			vfx.call("spawn_impact", hit_position, Vector3.UP, clampf(impulse / 6.0, 0.3, 1.0))
		# first crumble stage (cracked crate / ice): splinters + dust so it does not read as a plain ball impact
		if body.damage_mode == "crumble" and vfx != null and vfx.has_method("spawn_crack"):
			vfx.call("spawn_crack", body.material_name, hit_position, body.tint)
		# first (crack) stage: wood has its own "crack_wood" recording; the full break keeps "break_wood"
		if audio != null and audio.has_method("play_crack"):
			audio.call("play_crack", body.material_name, impulse, hit_position)
		elif audio != null and audio.has_method("play_impact"):
			audio.call("play_impact", body.material_name, impulse * 1.5, hit_position)


func _spawn_debris(profile: Dictionary, xform: Transform3D, inherit_velocity: Vector3, max_pieces: int, energy: float) -> void:
	var path := str(profile.get("debris_scene", ""))
	var packed: PackedScene = null
	if not path.is_empty():
		if not _scene_cache.has(path):
			warm_up(profile)
		packed = _scene_cache.get(path, null)
	var pieces: Array[MeshInstance3D] = []
	var holder: Node3D = null
	if packed != null:
		holder = packed.instantiate() as Node3D
		if holder != null:
			for c in holder.get_children():
				if c is MeshInstance3D:
					pieces.append(c as MeshInstance3D)
	if pieces.is_empty():
		if max_pieces < 99:
			if holder != null:
				holder.free()
			return   # no spill art for this product: nothing to show for a dent
		pieces = _fallback_pieces(profile)
	var n := mini(pieces.size(), max_pieces)
	var sinks := not WaterService.material_floats(str(profile.get("material", "")))
	for i in n:
		var mi := pieces[i]
		var local := mi.transform
		if mi.get_parent() != null:
			mi.get_parent().remove_child(mi)
		# instanced children keep `owner = <debris scene root>`; re-parenting them under a pooled
		# body would log "will make owner ... inconsistent" for every piece.
		mi.owner = null
		_activate(mi, xform * local, xform.origin, inherit_velocity, energy, sinks)
	for i in range(n, pieces.size()):
		if pieces[i].get_parent() == null:
			pieces[i].free()
	if holder != null:
		holder.free()


func _fallback_pieces(profile: Dictionary) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	var dims: Vector3 = profile["dimensions"]
	var tint: Color = profile["tint"]
	var key := tint.to_html()
	if not _fallback_mats.has(key):
		var m := StandardMaterial3D.new()
		m.albedo_color = tint
		m.roughness = 0.35
		_fallback_mats[key] = m
	for i in 5:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(dims.x * _rng.randf_range(0.25, 0.45), dims.y * _rng.randf_range(0.2, 0.35), dims.z * _rng.randf_range(0.2, 0.4))
		mi.mesh = bm
		mi.material_override = _fallback_mats[key]
		mi.position = Vector3(_rng.randf_range(-0.3, 0.3) * dims.x, _rng.randf_range(-0.35, 0.35) * dims.y, _rng.randf_range(-0.3, 0.3) * dims.z)
		out.append(mi)
	return out


func _activate(mi: MeshInstance3D, world_xform: Transform3D, centre: Vector3, inherit_velocity: Vector3, energy: float,
		sinks: bool = false) -> void:
	var idx := _cursor
	_cursor = (_cursor + 1) % POOL_SIZE
	var rb := _pool[idx]
	_release(idx)
	var aabb := mi.get_aabb() if mi.mesh != null else AABB(Vector3(-0.04, -0.04, -0.04), Vector3(0.08, 0.08, 0.08))
	var scale_v := world_xform.basis.get_scale()
	var size := (aabb.size * scale_v).max(Vector3(0.03, 0.03, 0.03)).min(Vector3(0.5, 0.5, 0.5))
	var shape := (rb.get_child(0) as CollisionShape3D).shape as BoxShape3D
	shape.size = size
	var centre_offset := aabb.get_center()
	var body_xform := Transform3D(world_xform.basis.orthonormalized(), world_xform * centre_offset)
	rb.freeze = true
	rb.global_transform = body_xform
	rb.reset_physics_interpolation()
	mi.transform = Transform3D(Basis.from_scale(scale_v), -centre_offset * scale_v)
	rb.add_child(mi)
	_visuals[idx] = mi
	_base_scale[idx] = scale_v
	_sinks[idx] = 1 if sinks else 0
	_life[idx] = DEBRIS_LIFETIME + _rng.randf_range(-0.4, 0.4)
	rb.visible = true
	rb.collision_layer = ProductBody.LAYER_DEBRIS
	rb.collision_mask = ProductBody.LAYER_WORLD
	rb.freeze = false
	var out := body_xform.origin - centre
	if out.length_squared() < 0.0001:
		out = Vector3(_rng.randf_range(-1.0, 1.0), 0.5, _rng.randf_range(-1.0, 1.0))
	out = out.normalized()
	rb.linear_velocity = inherit_velocity * 0.6 + (out * _rng.randf_range(0.8, 2.2) + Vector3.UP * _rng.randf_range(0.8, 2.0)) * energy
	rb.angular_velocity = Vector3(_rng.randf_range(-6.0, 6.0), _rng.randf_range(-6.0, 6.0), _rng.randf_range(-6.0, 6.0)) * energy


func _release(idx: int) -> void:
	var rb := _pool[idx]
	var v := _visuals[idx]
	if v != null and is_instance_valid(v):
		v.queue_free()
	_visuals[idx] = null
	_life[idx] = 0.0
	if _wet[idx] != DRY:
		_wet[idx] = DRY
		rb.gravity_scale = 1.0
		rb.linear_damp = 0.2
	if not rb.freeze:
		rb.freeze = true
	rb.collision_layer = 0
	rb.collision_mask = 0
	rb.visible = false
	rb.position = PARK_POS
	rb.reset_physics_interpolation()


func _physics_process(delta: float) -> void:
	for i in _pool.size():
		var t := _life[i]
		if t <= 0.0:
			continue
		t -= delta
		if t <= 0.0 or _pool[i].global_position.y < Arena.KILL_Y:
			_release(i)
			continue
		if water != null:
			t = _water_step(i, t)
			if t <= 0.0:
				_release(i)
				continue
		_life[i] = t
		if t < DEBRIS_FADE:
			var v := _visuals[i]
			if v != null:
				v.scale = _base_scale[i] * maxf(t / DEBRIS_FADE, 0.02)


## Debris in the sea: one small splash on entry, then light pieces bob on the surface and glass / metal
## pieces sink; either way the piece is gone within WET_LIFETIME. Returns the (possibly shortened) lifetime.
func _water_step(i: int, t: float) -> float:
	var rb := _pool[i]
	var state := _wet[i]
	if state == DRY:
		var pos := rb.global_position
		if not water.is_in_water(pos):
			return t
		state = WET_SINK if _sinks[i] == 1 else WET_FLOAT
		_wet[i] = state
		rb.gravity_scale = 0.0
		rb.linear_damp = 3.0
		rb.linear_velocity *= 0.3
		rb.sleeping = false
		water.splash(Vector3(pos.x, water.water_y, pos.z), 0.15)
		t = minf(t, WET_LIFETIME)
	var y := rb.global_position.y
	if state == WET_FLOAT:
		rb.apply_central_force(Vector3(0.0, clampf(water.water_y - y, -0.5, 0.5) * 34.0 * rb.mass, 0.0))
	else:
		rb.apply_central_force(Vector3(0.0, -1.9 * rb.mass, 0.0))
		if y < water.water_y - 0.3:
			return 0.0
	return t


func active_debris_count() -> int:
	var n := 0
	for t in _life:
		if t > 0.0:
			n += 1
	return n
