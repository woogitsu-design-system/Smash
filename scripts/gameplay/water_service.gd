class_name WaterService
extends Node
## Water around the deck (boardwalk, harbor). The environment declares it with root metadata:
## `water_y` (float) and `deck_rect` (Rect2 in x/z = the deck collider). Worlds without the
## metadata have no water and this service stays disabled.
##
## A rigid body whose centre drops to the surface outside the deck rectangle "enters" the water:
## one splash (VFX + sound), then the service owns its motion -
##   * floaters (cardboard, plastic, wood, ice, rubber, the ball): gravity off, strong drag, a soft
##     spring to the surface with a small bob; after FLOAT_TIME they shrink away and are freed;
##   * sinkers (glass, metal): slow sinking with drag, freed once fully under the surface.
## Fixed slot arrays, no per-frame allocation; at most MAX_SLOTS bodies are simulated at a time
## (the oldest one is finished early when the pool is full).
## Purely cosmetic for the puzzle: anything that reaches the water has already left the table.

signal body_removed(body: RigidBody3D)

const MAX_SLOTS := 24
const FLOAT_TIME := 3.1           ## s a floater bobs before it starts to vanish
const FADE_TIME := 0.6            ## s of the shrink-out
const SINK_TIMEOUT := 3.5         ## s; a sinker is gone by then at the latest
const SPRING := 34.0              ## 1/s^2 pull of a floater towards the surface
const BOB_HEIGHT := 0.03          ## m
const BOB_SPEED := 3.4            ## rad/s
const FLOAT_DAMP := 2.6
const SINK_DAMP := 3.2
const SINK_ACCEL := 1.25          ## m/s^2 (terminal speed = SINK_ACCEL / SINK_DAMP ~ 0.4 m/s)
const ENTRY_SPEED_KEEP := 0.3     ## fraction of the velocity that survives hitting the water
const SINK_ENTRY_KEEP := 0.12     ## sinkers: the splash eats nearly all of it, then they go down slowly
const SPLASH_VFX_COOLDOWN := 0.05

var enabled: bool = false
var water_y: float = 0.0
var deck_rect: Rect2 = Rect2()
var vfx: Node = null              ## VFXPool (optional; spawn_splash)
var audio: Node = null            ## AudioService (optional; play_splash)

var _body: Array[RigidBody3D] = []
var _visual: Array[Node3D] = []
var _vscale: PackedVector3Array = PackedVector3Array()
var _id: PackedInt64Array = PackedInt64Array()      ## instance id, 0 = free slot
var _age: PackedFloat32Array = PackedFloat32Array()
var _phase: PackedFloat32Array = PackedFloat32Array()
var _radius: PackedFloat32Array = PackedFloat32Array()
var _floats: PackedByteArray = PackedByteArray()
var _wet: Dictionary = {}                           ## instance id -> slot (bodies already in the water)
var _active: int = 0
var _vfx_cd: float = 0.0


func _init() -> void:
	_body.resize(MAX_SLOTS)
	_visual.resize(MAX_SLOTS)
	_vscale.resize(MAX_SLOTS)
	_id.resize(MAX_SLOTS)
	_age.resize(MAX_SLOTS)
	_phase.resize(MAX_SLOTS)
	_radius.resize(MAX_SLOTS)
	_floats.resize(MAX_SLOTS)


## Read the water contract from an environment root. Returns true when the world has water.
func configure_from(env: Node) -> bool:
	enabled = false
	if env != null and env.has_meta(&"water_y") and env.has_meta(&"deck_rect"):
		var r: Variant = env.get_meta(&"deck_rect")
		if r is Rect2:
			configure(float(env.get_meta(&"water_y")), r)
	return enabled


func configure(p_water_y: float, p_deck_rect: Rect2) -> void:
	water_y = p_water_y
	deck_rect = p_deck_rect
	enabled = true


static func material_floats(material: String) -> bool:
	return material != "glass" and material != "metal"


## True when `pos` is over open water (outside the deck rectangle).
func is_over_water(pos: Vector3) -> bool:
	return enabled and not deck_rect.has_point(Vector2(pos.x, pos.z))


## True when a point is in the water: over open water and at / below the surface.
func is_in_water(pos: Vector3) -> bool:
	return enabled and pos.y < water_y and not deck_rect.has_point(Vector2(pos.x, pos.z))


func is_wet(body: Object) -> bool:
	return _wet.has(body.get_instance_id())


func active_count() -> int:
	return _active


## Call every physics tick for a body that may fall in (cheap early-outs). `radius` = its bounding
## radius, `size` 0..1 scales the splash, `visual` (optional) is shrunk when a floater vanishes.
## Returns true on the tick the body enters the water.
func try_enter(body: RigidBody3D, radius: float, floats: bool, size: float, visual: Node3D = null) -> bool:
	if not enabled:
		return false
	var pos := body.global_position
	if pos.y > water_y + radius * 0.4 or deck_rect.has_point(Vector2(pos.x, pos.z)):
		return false
	var id := body.get_instance_id()
	if _wet.has(id):
		return false
	var slot := _take_slot()
	_wet[id] = slot
	_id[slot] = id
	_body[slot] = body
	_visual[slot] = visual
	_vscale[slot] = visual.scale if visual != null else Vector3.ONE
	_age[slot] = 0.0
	_phase[slot] = fmod(absf(pos.x * 7.3 + pos.z * 3.1), TAU)
	_radius[slot] = radius
	_floats[slot] = 1 if floats else 0
	_active += 1
	body.sleeping = false
	body.can_sleep = false
	body.gravity_scale = 0.0
	body.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	body.angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	body.linear_damp = FLOAT_DAMP if floats else SINK_DAMP
	body.angular_damp = 2.2
	body.linear_velocity *= ENTRY_SPEED_KEEP if floats else SINK_ENTRY_KEEP
	body.angular_velocity *= 0.5
	splash(Vector3(pos.x, water_y, pos.z), size)
	return true


## Splash VFX + sound at a point on the surface (also used for debris pieces).
func splash(pos: Vector3, size: float) -> void:
	if vfx != null and _vfx_cd <= 0.0 and vfx.has_method("spawn_splash"):
		_vfx_cd = SPLASH_VFX_COOLDOWN
		vfx.call("spawn_splash", pos, size)
	if audio != null and audio.has_method("play_splash"):
		audio.call("play_splash", size, pos)


func _take_slot() -> int:
	var oldest := 0
	var oldest_age := -1.0
	for i in MAX_SLOTS:
		if _id[i] == 0:
			return i
		if _age[i] > oldest_age:
			oldest_age = _age[i]
			oldest = i
	_finish(oldest)
	return oldest


func _physics_process(delta: float) -> void:
	if _vfx_cd > 0.0:
		_vfx_cd -= delta
	if _active == 0:
		return
	for i in MAX_SLOTS:
		if _id[i] == 0:
			continue
		var body := _body[i]
		if not is_instance_valid(body) or not body.is_inside_tree():
			_clear(i)
			continue
		var age := _age[i] + delta
		_age[i] = age
		var y := body.global_position.y
		if _floats[i] == 1:
			var target := water_y + sin(age * BOB_SPEED + _phase[i]) * BOB_HEIGHT
			body.apply_central_force(Vector3(0.0, clampf(target - y, -0.5, 0.5) * SPRING * body.mass, 0.0))
			if age > FLOAT_TIME:
				var k := 1.0 - (age - FLOAT_TIME) / FADE_TIME
				if k <= 0.02:
					_finish(i)
					continue
				var v := _visual[i]
				if v != null and is_instance_valid(v):
					v.scale = _vscale[i] * k
		else:
			body.apply_central_force(Vector3(0.0, -SINK_ACCEL * body.mass, 0.0))
			if y + _radius[i] < water_y - 0.05 or age > SINK_TIMEOUT:
				_finish(i)


## The body is done: free it (products are marked destroyed first so nobody touches them again).
func _finish(slot: int) -> void:
	var body := _body[slot]
	_clear(slot)
	if not is_instance_valid(body):
		return
	if body is ProductBody:
		(body as ProductBody).mark_destroyed()
	body.collision_layer = 0
	body.collision_mask = 0
	body.visible = false
	body_removed.emit(body)
	body.queue_free()


func _clear(slot: int) -> void:
	_wet.erase(_id[slot])
	_id[slot] = 0
	_body[slot] = null
	_visual[slot] = null
	_active = maxi(_active - 1, 0)
