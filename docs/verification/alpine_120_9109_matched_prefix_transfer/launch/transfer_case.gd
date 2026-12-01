extends RefCounted
## Frozen calibrated Alpine 120/9109 fixture and matched search controls.

const SEED := 120
const LEVEL_ID := 9109
const FIXTURE_PATH := "res://tests/gameplay/levels/level_9109.json"
const FIXTURE_SHA256 := "a653763c4a638bb8e1fa112f190ed83b0314223d3f38087a46c92d1a69b3e95b"
const WORLD := "alpine"
const GOAL_TYPE := "remove_percent"
const REQUIRED := 10
const COUNTING_SUPPLY := 11
const TARGET_IDS: Array[String] = [
	"p01", "p02", "p03", "p04", "p05", "p06", "p23", "p24", "p25", "p26", "p27",
]
const OBJECT_COUNT := 27
const BASE_SHOTS := 15
const TARGET_DEPTH := 7
const MIN_DEPTH := TARGET_DEPTH - 1
const MAX_DEPTH := TARGET_DEPTH + 1
const THREE_STAR_CAP := 8

const OPENING_LIMIT_PERCENT := 65
const MAX_CONSECUTIVE_STALLS := 1
const BEAM_WIDTH := 3
const OFFSETS_PER_BODY := 1
const BATCH_SIZE := 40
const MAX_CANDIDATES := 150
const JITTER := 0.0
const JITTER_SEED := 1


static func matches_level(level: LevelDefinition) -> bool:
	if (
		level == null or level.id != LEVEL_ID or level.source_path != FIXTURE_PATH
		or level.world != WORLD or level.goal_type != GOAL_TYPE or level.goal_required != REQUIRED
		or level.counting_item_count() != COUNTING_SUPPLY or level.items.size() != OBJECT_COUNT
		or level.three_star_max_shots != THREE_STAR_CAP or level.base_shots != BASE_SHOTS
		or level.turn_step_degrees != 0 or not level.ball_sequence.is_empty() or level.has_protected()
	):
		return false
	var targets: Array[String] = []
	for item: LevelDefinition.LevelItem in level.items:
		if item.counts_for_goal:
			targets.append(item.id)
	return targets == TARGET_IDS
