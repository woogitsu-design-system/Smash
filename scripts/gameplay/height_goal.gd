class_name HeightGoal
extends RefCounted
## `lower_height` goal (docs/research/harbor_load_line.md, Etap 0). A rope hangs round the table at
## `line_y`. A counting item scores when
##   * GoalTracker removed it (fell off the table, shattered, fell into the water), or
##   * at a verdict (after a shot, everything at rest) it stands still with the top of its bounds
##     below `line_y - LINE_MARGIN`.
## A lowered item stays scored ("lowered" is never cleared), so the progress never goes down.
## Not in the physics hash (CODE_FILES): Gameplay asks it only at the verdict, it never touches a body.

const LINE_MARGIN := 0.02

var line_y: float = 0.0
var max_linear: float = 0.12    ## m/s, Gameplay.MOTION_LINEAR
var max_angular: float = 0.35   ## rad/s, Gameplay.MOTION_ANGULAR
var lowered: Dictionary = {}    ## item_id -> true


func configure(level: LevelDefinition, linear: float, angular: float) -> void:
	line_y = level.goal_line_y
	max_linear = linear
	max_angular = angular
	lowered.clear()


## World height of the top of `body`'s bounds: the product's box rotated by the body's basis (as the solver does).
static func top_of(body: ProductBody) -> float:
	var dims: Vector3 = body.profile["dimensions"]
	var b := body.global_transform.basis
	return body.global_position.y + 0.5 * (absf(b.x.y) * dims.x + absf(b.y.y) * dims.y + absf(b.z.y) * dims.z)


## Called at a verdict. Scores every counting, still body whose top is below the rope.
func evaluate(bodies: Array, tracker: GoalTracker) -> void:
	var lin2 := max_linear * max_linear
	var ang2 := max_angular * max_angular
	for v: Variant in bodies:
		if not is_instance_valid(v):
			continue
		var b := v as ProductBody
		if b == null or b.is_destroyed or not b.counts_for_goal:
			continue
		if lowered.has(b.item_id) or tracker.is_gone(b.item_id):
			continue
		if b.linear_velocity.length_squared() > lin2 or b.angular_velocity.length_squared() > ang2:
			continue
		if top_of(b) < line_y - LINE_MARGIN:
			lowered[b.item_id] = true


## Number of scored items: removed by the tracker or lowered (each item once).
func progress(tracker: GoalTracker) -> int:
	var n := lowered.size()
	for id: Variant in tracker.removed_ids():
		if not lowered.has(id):
			n += 1
	return n
