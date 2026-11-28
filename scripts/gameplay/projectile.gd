class_name Projectile
extends RigidBody3D
## The cannon ball: a real RigidBody3D with continuous collision detection.
## Reports its first contact (end of the "shot in flight" phase) and, for the
## burst variant, asks Gameplay for a radial impulse at that moment.

signal first_contact(projectile: Projectile, position: Vector3, collider: Object)

var variant: String = "normal"
var config: Dictionary = {}
var has_hit: bool = false
var age: float = 0.0
var launch_speed: float = 0.0


func setup(base: Dictionary, p_variant: String, radius: float, visual: Node3D) -> void:
	variant = p_variant
	config = base
	name = "Projectile"
	var v: Dictionary = (base.get("variants", {}) as Dictionary).get(p_variant, {})
	mass = float(base.get("mass", 0.45)) * float(v.get("mass_multiplier", 1.0))
	var pm := PhysicsMaterial.new()
	pm.friction = float(v.get("friction", base.get("friction", 0.5)))
	pm.bounce = float(v.get("bounce", base.get("bounce", 0.25)))
	physics_material_override = pm
	linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	linear_damp = float(base.get("linear_damp", 0.0))
	angular_damp = float(base.get("angular_damp", 0.05))
	continuous_cd = true
	contact_monitor = true
	max_contacts_reported = 4
	can_sleep = false
	collision_layer = ProductBody.LAYER_PROJECTILE
	collision_mask = ProductBody.LAYER_WORLD | ProductBody.LAYER_PRODUCT
	var cs := CollisionShape3D.new()
	var s := SphereShape3D.new()
	s.radius = radius
	cs.shape = s
	add_child(cs)
	if visual != null:
		add_child(visual)


func variant_value(key: String, default_value: float) -> float:
	var v: Dictionary = (config.get("variants", {}) as Dictionary).get(variant, {})
	return float(v.get(key, default_value))


func _physics_process(delta: float) -> void:
	age += delta


func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	if has_hit:
		return
	if state.get_contact_count() > 0:
		has_hit = true
		var pos := state.get_contact_collider_position(0)
		var col := state.get_contact_collider_object(0)
		first_contact.emit.call_deferred(self, pos, col)
