class_name VFXPool
extends Node3D
## STUB (cannon agent stopped early - see docs/agents/cannon.md for the planned design).
## Pooled VFX entry point. The contract API is complete and safe to call; the effects themselves
## are not implemented yet, so every call is currently a no-op.
## Joins the group "vfx_pool" so ToyCannon.fire() can find it.


func _ready() -> void:
	add_to_group(&"vfx_pool")


## Small contact flash + puffs (strength 0..1).
func spawn_impact(_pos: Vector3, _normal: Vector3, _strength: float) -> void:
	pass


## Shards / dust / ice chips / juice drops by material
## ("cardboard","plastic","glass","metal","ice","wood","rubber","special").
func spawn_break(_material: String, _pos: Vector3, _tint: Color) -> void:
	pass


## Muzzle puff ring; xform = muzzle pose with -Z forward.
func spawn_muzzle(_xform: Transform3D) -> void:
	pass


## An object hits the deck.
func spawn_dust(_pos: Vector3) -> void:
	pass


## Subtle trail following `target` (must auto-detach when the target is freed).
func spawn_trail_attach(_target: Node3D) -> void:
	pass


## Burst-ball shockwave ring (v2).
func spawn_burst(_pos: Vector3, _radius: float) -> void:
	pass


## Small victory sparkle (v2).
func spawn_celebration(_pos: Vector3) -> void:
	pass
