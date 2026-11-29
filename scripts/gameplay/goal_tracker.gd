class_name GoalTracker
extends Node
## Counts goal items exactly once. An item is "removed" when
##   * its destruction was confirmed (shattered), or
##   * its centre of mass has been outside the platform outline AND at least
##     `BELOW_MARGIN` under the table top for `OUTSIDE_TIME` seconds, or
##   * it fell below the kill plane, or
##   * it fell into the water around the deck (`notify_removed`, reported by Gameplay / WaterService).
## Debris never counts. Protected items that get removed fail the level.

signal progress_changed(current: int, required: int)
signal item_removed(item_id: String, world_position: Vector3, destroyed: bool)
signal goal_completed
signal protected_lost(item_id: String)

const BELOW_MARGIN := 0.15
const OUTSIDE_TIME := 0.25
const UNDER_SLAB_MARGIN := 0.30

var required: int = 1
var platform_center: Vector3 = Arena.PLATFORM_CENTER
var platform_radius: float = Arena.PLATFORM_RADIUS
var platform_top_y: float = Arena.PLATFORM_TOP_Y
var kill_y: float = Arena.KILL_Y
var completed: bool = false
var protect_failed: bool = false

var _bodies: Dictionary = {}        ## item_id -> ProductBody (all products, counting or not)
var _outside: Dictionary = {}       ## item_id -> seconds outside
var _removed: Dictionary = {}       ## item_id -> true (counting items only, unique)
var _gone: Dictionary = {}          ## item_id -> true (every item that left the table for good)


func configure(level: LevelDefinition) -> void:
	required = level.goal_required
	platform_radius = level.platform_radius
	platform_top_y = level.platform_top_y
	completed = false
	protect_failed = false
	_bodies.clear()
	_outside.clear()
	_removed.clear()
	_gone.clear()


func register(body: ProductBody) -> void:
	_bodies[body.item_id] = body
	_outside[body.item_id] = 0.0


func removed_count() -> int:
	return _removed.size()


func removed_ids() -> Array:
	return _removed.keys()


func is_removed(item_id: String) -> bool:
	return _removed.has(item_id)


func is_gone(item_id: String) -> bool:
	return _gone.has(item_id)


func is_goal_reached() -> bool:
	return _removed.size() >= required


## True when a centre of mass at `pos` has left the table for good: clearly below the
## top surface and either outside the platform outline or under the table slab
## (the table is solid, so a centre that low can only belong to something that fell off).
func is_off_platform(pos: Vector3) -> bool:
	if pos.y >= platform_top_y - BELOW_MARGIN:
		return false
	if pos.y < platform_top_y - UNDER_SLAB_MARGIN:
		return true
	var dx := pos.x - platform_center.x
	var dz := pos.z - platform_center.z
	return dx * dx + dz * dz > platform_radius * platform_radius


## A body was destroyed (shatter). Counts immediately; idempotent.
func notify_destroyed(body: ProductBody) -> void:
	_mark_gone(body, true)


## A body left the play area for good without being destroyed (it fell into the water). Idempotent.
func notify_removed(body: ProductBody) -> void:
	_mark_gone(body, false)


func _physics_process(delta: float) -> void:
	_scan(delta, false)


## Final pass before a verdict: anything currently off the platform counts at once.
func final_update() -> void:
	_scan(0.0, true)


func _scan(delta: float, immediate: bool) -> void:
	for item_id: String in _bodies:
		if _gone.has(item_id):
			continue
		var body: ProductBody = _bodies[item_id]
		if not is_instance_valid(body) or not body.is_inside_tree():
			continue
		var pos := body.global_position
		if pos.y < kill_y:
			_mark_gone(body, false)
			continue
		if is_off_platform(pos):
			var t: float = _outside[item_id] + delta
			_outside[item_id] = t
			if immediate or t >= OUTSIDE_TIME:
				_mark_gone(body, false)
		else:
			_outside[item_id] = 0.0


func _mark_gone(body: ProductBody, destroyed: bool) -> void:
	var item_id := body.item_id
	if _gone.has(item_id):
		return
	_gone[item_id] = true
	var pos := body.global_position if body.is_inside_tree() else body.position
	if body.is_protected:
		if not protect_failed:
			protect_failed = true
			protected_lost.emit(item_id)
		return
	if not body.counts_for_goal:
		return
	_removed[item_id] = true
	item_removed.emit(item_id, pos, destroyed)
	progress_changed.emit(_removed.size(), required)
	if not completed and _removed.size() >= required:
		completed = true
		goal_completed.emit()
