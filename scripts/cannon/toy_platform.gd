class_name ToyPlatform
extends StaticBody3D
## The round toy table the tower stands on. Top surface y = 0.80, playable radius 1.08 (see Arena).
## set_skin(world_id) recolours it per world: "boardwalk" (cream/coral), "harbor" (red/gold/navy),
## "alpine" (yellow/red/blue), "candy_works" (cream/pink candy-stripe/mint), "rooftop_fair"
## (cream/orange/sky blue). Any other id falls back to "boardwalk". Geometry and colliders never change.

const SKINS: PackedStringArray = ["boardwalk", "harbor", "alpine", "candy_works", "rooftop_fair"]

@export var skin: String = "boardwalk"

var _template: Material


func _ready() -> void:
	_template = ($Mesh as MeshInstance3D).get_surface_override_material(0)
	if skin != "boardwalk":
		set_skin(skin)


func set_skin(world_id: String) -> void:
	if not ToyPalette.has_skin("platform", world_id):
		world_id = "boardwalk"
	skin = world_id
	if not is_node_ready():
		return
	ToyPalette.apply(self, ToyPalette.get_material("platform", world_id, _template))


func get_skin() -> String:
	return skin
