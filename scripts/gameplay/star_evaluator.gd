class_name StarEvaluator
## Stars depend only on the number of shots used on a won attempt (GDD §2).

## 0 when the goal was not reached; otherwise 1..3.
static func evaluate(goal_reached: bool, shots_used: int, three_star_max_shots: int, two_star_max_shots: int) -> int:
	if not goal_reached:
		return 0
	if shots_used <= three_star_max_shots:
		return 3
	if shots_used <= two_star_max_shots:
		return 2
	return 1
