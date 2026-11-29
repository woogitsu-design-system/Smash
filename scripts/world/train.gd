extends Node3D
## Alpine train (decorative, no physics): waits at the platform, pulls out along the track into the tunnel,
## stays away for a moment and rolls back in. The node's local +X runs along the track away from the camera, so the
## train only ever moves away from its parked pose (never towards the play lane). The carriages are the instances of
## the child MultiMeshInstance3D; a carriage is hidden once it is completely inside the tunnel.

@export var travel: float = 54.0          ## metres the train moves along +X until every carriage is inside the tunnel
@export var hide_beyond: float = 64.0     ## local x of a carriage centre from which it is hidden (inside the hill)
@export var dwell: float = 14.0           ## seconds at the platform
@export var depart: float = 20.0          ## seconds from standstill into the tunnel
@export var away: float = 6.0             ## seconds out of sight
@export var arrive: float = 20.0          ## seconds from the tunnel to standstill
@export var start_time: float = 0.0       ## 0 = parked at the platform when the level starts

var _t: float = 0.0
var _mm: MultiMesh
var _base: Array[Transform3D] = []

## Offset along the track (0 = parked) at time t. Pure, so tests can sample the whole loop.
static func offset_at(t: float, p_travel: float, p_dwell: float, p_depart: float, p_away: float, p_arrive: float) -> float:
	var cycle := p_dwell + p_depart + p_away + p_arrive
	if cycle <= 0.0:
		return 0.0
	var u := fposmod(t, cycle)
	if u < p_dwell:
		return 0.0
	u -= p_dwell
	if u < p_depart:
		var a := u / p_depart
		return p_travel * a * a                      # constant acceleration from standstill
	u -= p_depart
	if u < p_away:
		return p_travel
	u -= p_away
	var b := 1.0 - u / p_arrive
	return p_travel * b * b                          # constant braking to standstill

func offset_now() -> float:
	return offset_at(_t, travel, dwell, depart, away, arrive)

func _ready() -> void:
	_t = start_time
	for c in get_children():
		var mmi := c as MultiMeshInstance3D
		if mmi != null and mmi.multimesh != null:
			_mm = mmi.multimesh
			# the builder stores the parked transforms as metadata (a headless RenderingServer drops the buffer)
			var stored: Variant = mmi.get_meta(&"instance_transforms", [])
			for x: Transform3D in stored:
				_base.append(x)
			break
	if _mm == null or _base.size() != _mm.instance_count:
		set_process(false)

func _process(delta: float) -> void:
	_t += delta
	var off := offset_now()
	for i in _base.size():
		var x := _base[i]
		x.origin.x += off
		if x.origin.x >= hide_beyond:
			x = Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3(hide_beyond, x.origin.y, x.origin.z))
		_mm.set_instance_transform(i, x)
