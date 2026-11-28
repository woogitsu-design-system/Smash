extends Node3D
## Moves the node on a slow horizontal circle (seagulls, far boats). Decorative.

@export var radius: float = 6.0
@export var speed_deg: float = 12.0
@export var height_wobble: float = 0.4
@export var phase_deg: float = 0.0

var _a: float = 0.0
var _centre: Vector3

func _ready() -> void:
	_centre = position
	_a = deg_to_rad(phase_deg)
	_apply()

func _process(delta: float) -> void:
	_a = fposmod(_a + deg_to_rad(speed_deg) * delta, TAU)
	_apply()

func _apply() -> void:
	position = _centre + Vector3(cos(_a) * radius, sin(_a * 2.0) * height_wobble, sin(_a) * radius)
	rotation.y = -_a - PI * 0.5 if speed_deg >= 0.0 else -_a + PI * 0.5
