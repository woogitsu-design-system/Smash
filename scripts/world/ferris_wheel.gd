extends Node3D
## Slowly turning ferris wheel. `Wheel` (rim + spokes) spins around its local Z axis; the gondolas are a
## MultiMesh whose instances are re-placed every frame so they always hang upright.
## Built by tools/environment (no physics, purely decorative).

@export var speed_deg: float = 4.0          ## degrees per second
@export var ring_radius: float = 5.0        ## distance hub -> gondola pivot
@export var gondola_count: int = 10
@export var phase_deg: float = 0.0

var _angle: float = 0.0
@onready var _wheel: Node3D = get_node_or_null("Wheel") as Node3D
@onready var _gondolas: MultiMeshInstance3D = get_node_or_null("Gondolas") as MultiMeshInstance3D

func _ready() -> void:
	_angle = deg_to_rad(phase_deg)
	_apply()

func _process(delta: float) -> void:
	_angle = fposmod(_angle + deg_to_rad(speed_deg) * delta, TAU)
	_apply()

func _apply() -> void:
	if _wheel != null:
		_wheel.rotation.z = _angle
	if _gondolas == null or _gondolas.multimesh == null:
		return
	var mm: MultiMesh = _gondolas.multimesh
	var n: int = mini(gondola_count, mm.instance_count)
	for i in n:
		var a: float = _angle + TAU * float(i) / float(gondola_count)
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(cos(a) * ring_radius, sin(a) * ring_radius, 0.0)))
