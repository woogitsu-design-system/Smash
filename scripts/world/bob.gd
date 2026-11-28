extends Node3D
## Gentle bobbing / rocking for boats, buoys, hanging lanterns and signs (decorative, no physics).

@export var bob_height: float = 0.06
@export var bob_speed: float = 0.9
@export var rock_deg: Vector3 = Vector3(2.0, 0.0, 3.0)
@export var phase: float = 0.0

var _t: float = 0.0
var _base_pos: Vector3
var _base_rot: Vector3

func _ready() -> void:
	_base_pos = position
	_base_rot = rotation
	_t = phase

func _process(delta: float) -> void:
	_t += delta * bob_speed
	position = _base_pos + Vector3(0.0, sin(_t) * bob_height, 0.0)
	rotation = _base_rot + Vector3(deg_to_rad(rock_deg.x) * sin(_t * 0.8 + 1.0), deg_to_rad(rock_deg.y) * sin(_t * 0.5),
			deg_to_rad(rock_deg.z) * sin(_t * 1.1))
