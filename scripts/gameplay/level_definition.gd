class_name LevelDefinition
extends RefCounted
## Validated, read-only description of one level. Built by LevelLoader from JSON and
## never mutated afterwards, so every attempt (retry) starts from the identical layout.

const GOAL_TYPES: Array[String] = ["remove_count", "remove_tagged", "break_ice", "remove_percent", "lower_height"]

var id: int = 1
var world: String = "boardwalk"
var title: String = ""
var platform_radius: float = Arena.PLATFORM_RADIUS
var turn_step_degrees: int = 0             ## optional positive yaw between shots
var platform_top_y: float = Arena.PLATFORM_TOP_Y
var goal_type: String = "remove_count"
var goal_required: int = 1
var goal_tags: Array[String] = []          ## remove_tagged: all tags must be present on the product
var goal_product_ids: Array[String] = []   ## remove_tagged / break_ice: explicit product ids
var goal_line_y: float = 0.0               ## lower_height: world height of the rope (see HeightGoal)
var base_shots: int = 6
var three_star_max_shots: int = 2
var two_star_max_shots: int = 4
var ball_sequence: Dictionary = {}          ## shot number (int, 1-based) -> ball variant granted free by the level
var items: Array[LevelItem] = []
var tower_top_y: float = 0.0               ## computed: highest point of the layout (for camera framing)
var source_path: String = ""


class LevelItem extends RefCounted:
	var id: String = ""
	var product_id: String = ""
	var position: Vector3 = Vector3.ZERO
	var rotation_degrees: Vector3 = Vector3.ZERO
	var counts_for_goal: bool = true      ## after goal filtering: this item is a goal target
	var protected: bool = false           ## must stay on the table (protect levels)
	var break_impulse_scale: float = 1.0  ## per-instance fragility tweak (e.g. fragile ice supports)
	var cracked: bool = false             ## starts in the damaged look: the next solid hit breaks it


## Special ball the level hands out for shot `shot_number` (1 = first shot); "" = ordinary ball.
func granted_ball(shot_number: int) -> String:
	return str(ball_sequence.get(shot_number, ""))


func counting_item_count() -> int:
	var n := 0
	for it in items:
		if it.counts_for_goal:
			n += 1
	return n


func has_protected() -> bool:
	for it in items:
		if it.protected:
			return true
	return false
