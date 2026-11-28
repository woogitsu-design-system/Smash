class_name ToyBall
extends Node3D
## Visual-only toy ball (radius Arena.BALL_RADIUS = 0.12). Gameplay wraps it in a RigidBody3D.
## set_variant: "normal" coral/cream stripes, "heavy" steel + gold, "burst" hot red/yellow (slightly glowing),
## "bounce" lime/white rubber. Materials only.

const VARIANTS: PackedStringArray = ["normal", "heavy", "burst", "bounce"]

@export var variant: String = "normal"

var _template: Material


func _ready() -> void:
	_template = ($Mesh as MeshInstance3D).get_surface_override_material(0)
	if variant != "normal":
		set_variant(variant)


func set_variant(id: String) -> void:
	if not ToyPalette.has_skin("ball", id):
		id = "normal"
	variant = id
	if not is_node_ready():
		return
	ToyPalette.apply(self, ToyPalette.get_material("ball", id, _template))


func get_variant() -> String:
	return variant
