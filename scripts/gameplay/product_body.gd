class_name ProductBody
extends RigidBody3D
## One snack on the table: a plain RigidBody3D configured from the product catalogue.
## Damage is driven by the contact impulse reported by the physics engine inside
## `_integrate_forces` (never by timers). The body only *reports* (signals); breaking,
## debris, VFX and audio are handled by DestructionService / Gameplay.

signal break_requested(body: ProductBody, impulse: float, position: Vector3)
signal dent_requested(body: ProductBody, impulse: float, position: Vector3)
signal impact_reported(body: ProductBody, impulse: float, position: Vector3, normal: Vector3)

const LAYER_WORLD := 1
const LAYER_PRODUCT := 2
const LAYER_PROJECTILE := 4
const LAYER_DEBRIS := 8
const IMPACT_MIN_IMPULSE := 0.3     ## below this a contact is silent
const IMPACT_COOLDOWN := 0.09       ## s between two reported impacts of the same body
const CRUMBLE_INSTANT_FACTOR := 1.6 ## crumble: one hit this many times the threshold breaks at once

var item_id: String = ""
var product_id: String = ""
var profile: Dictionary = {}
var material_name: String = "cardboard"
var tint: Color = Color.WHITE
var counts_for_goal: bool = true
var is_protected: bool = false
var break_impulse: float = -1.0      ## <= 0: unbreakable
var damage_mode: String = "none"
var damage_enabled: bool = false     ## switched on by Gameplay once the tower has settled
var is_damaged: bool = false         ## dent / first crumble stage reached
var is_destroyed: bool = false       ## shattered; about to leave the tree
var half_extent_y: float = 0.1
var bounding_radius: float = 0.2
var visual: Node3D

var _pending: bool = false
var _impact_cd: float = 0.0
var _break_block: float = 0.0
var _grp_ids: PackedInt64Array = PackedInt64Array()
var _grp_imp: PackedVector3Array = PackedVector3Array()
var _grp_pos: PackedVector3Array = PackedVector3Array()


## Configure from a catalogue profile. `with_visual=false` builds a physics-only body (tests).
func setup(p_item_id: String, p_profile: Dictionary, with_visual: bool = true) -> void:
	item_id = p_item_id
	name = "P_" + p_item_id
	profile = p_profile
	product_id = str(p_profile["id"])
	material_name = str(p_profile["material"])
	tint = p_profile["tint"]
	break_impulse = float(p_profile["break_impulse"])
	damage_mode = str(p_profile["damage_mode"])
	var dims: Vector3 = p_profile["dimensions"]
	half_extent_y = dims.y * 0.5
	bounding_radius = dims.length() * 0.5

	mass = float(p_profile["mass"])
	var pm := PhysicsMaterial.new()
	pm.friction = float(p_profile["friction"])
	pm.bounce = float(p_profile["bounce"])
	physics_material_override = pm
	collision_layer = LAYER_PRODUCT
	collision_mask = LAYER_WORLD | LAYER_PRODUCT | LAYER_PROJECTILE
	contact_monitor = true
	max_contacts_reported = 8
	continuous_cd = false
	can_sleep = true
	linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	linear_damp = 0.03
	angular_damp = 0.12
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON

	var cs := CollisionShape3D.new()
	cs.name = "Shape"
	cs.shape = make_shape(p_profile)
	add_child(cs)
	if with_visual:
		visual = make_visual(p_profile)
		add_child(visual)


static func make_shape(p: Dictionary) -> Shape3D:
	var dims: Vector3 = p["dimensions"]
	match str(p["collider"]):
		"cylinder":
			var c := CylinderShape3D.new()
			c.radius = float(p["collider_radius"])
			c.height = float(p["collider_height"])
			return c
		"capsule":
			var k := CapsuleShape3D.new()
			k.radius = float(p["collider_radius"])
			k.height = maxf(float(p["collider_height"]), k.radius * 2.0)
			return k
		"sphere":
			var s := SphereShape3D.new()
			s.radius = float(p["collider_radius"])
			return s
	var b := BoxShape3D.new()
	b.size = dims
	return b


## Instance the product's visual scene; fall back to a tinted primitive so the game is
## always playable while art is missing.
static func make_visual(p: Dictionary) -> Node3D:
	var path := str(p["visual_scene"])
	if not path.is_empty() and ResourceLoader.exists(path):
		var packed := load(path) as PackedScene
		if packed != null:
			var inst := packed.instantiate() as Node3D
			if inst != null:
				inst.name = "Visual"
				return inst
	var holder := Node3D.new()
	holder.name = "Visual"
	var mi := MeshInstance3D.new()
	mi.name = "Intact"
	var dims: Vector3 = p["dimensions"]
	if str(p["collider"]) == "cylinder":
		var cm := CylinderMesh.new()
		cm.top_radius = float(p["collider_radius"])
		cm.bottom_radius = float(p["collider_radius"])
		cm.height = float(p["collider_height"])
		cm.radial_segments = 20
		cm.rings = 1
		mi.mesh = cm
	else:
		var bm := BoxMesh.new()
		bm.size = dims
		mi.mesh = bm
	var mat := StandardMaterial3D.new()
	mat.albedo_color = p["tint"]
	mat.roughness = 0.55
	mi.material_override = mat
	holder.add_child(mi)
	return holder


func has_tag(tag: String) -> bool:
	return (profile.get("tags", []) as Array).has(tag)


func _physics_process(delta: float) -> void:
	if _impact_cd > 0.0:
		_impact_cd -= delta
	if _break_block > 0.0:
		_break_block -= delta


func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	if not damage_enabled or is_destroyed or _pending:
		return
	var n := state.get_contact_count()
	if n == 0:
		return
	# Sum the impulse per collider: one hit spread over several manifold points is one hit.
	_grp_ids.resize(0)
	_grp_imp.resize(0)
	_grp_pos.resize(0)
	for i in n:
		var imp := state.get_contact_impulse(i)
		if imp.length_squared() < 0.0004:
			continue
		var cid := state.get_contact_collider_id(i)
		var g := _grp_ids.find(cid)
		if g == -1:
			_grp_ids.append(cid)
			_grp_imp.append(imp)
			_grp_pos.append(state.get_contact_collider_position(i))
		else:
			_grp_imp[g] += imp
	var best := 0.0
	var best_i := -1
	for g in _grp_ids.size():
		var m := _grp_imp[g].length()
		if m > best:
			best = m
			best_i = g
	if best_i == -1 or best < IMPACT_MIN_IMPULSE:
		return
	var pos := _grp_pos[best_i]
	if break_impulse > 0.0 and best >= break_impulse and damage_mode != "none" and _break_block <= 0.0:
		match damage_mode:
			"shatter":
				_pending = true
				break_requested.emit.call_deferred(self, best, pos)
				return
			"crumble":
				if is_damaged or best >= break_impulse * CRUMBLE_INSTANT_FACTOR:
					_pending = true
					break_requested.emit.call_deferred(self, best, pos)
					return
				_pending = true
				dent_requested.emit.call_deferred(self, best, pos)
				return
			"dent":
				if not is_damaged:
					_pending = true
					dent_requested.emit.call_deferred(self, best, pos)
					return
	if _impact_cd <= 0.0:
		_impact_cd = IMPACT_COOLDOWN
		var nrm := _grp_imp[best_i] / best
		impact_reported.emit.call_deferred(self, best, pos, nrm)


## Called by DestructionService after a dent (or first crumble stage) was applied.
func apply_dent() -> void:
	is_damaged = true
	_pending = false
	_impact_cd = 0.25
	_break_block = 0.2   # the same hit must not immediately trigger the second stage
	if visual != null:
		var intact := visual.get_node_or_null("Intact") as Node3D
		var damaged := visual.get_node_or_null("Damaged") as Node3D
		if damaged != null:
			damaged.visible = true
			if intact != null:
				intact.visible = false


func mark_destroyed() -> void:
	is_destroyed = true
	_pending = true
