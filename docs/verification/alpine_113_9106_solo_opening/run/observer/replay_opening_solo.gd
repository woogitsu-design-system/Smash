extends SceneTree
## Frozen stock one-aim replay of the unselected 113/9106 opening.
## Usage: --headless --fixed-fps 60 -s <script> -- 9106 6

const LEVEL := 9106
const PROFILE_AMMO := 6
const SUPPLY := 7
const FIXTURE := "res://tests/gameplay/levels/level_9106.json"
const FIXTURE_SHA256 := "6e781a69097e5b650d36c01b4ee55220d496d218ab32be0d80f78894e9e8f2c1"
const AIM := Vector3(-0.32048702239990234, 2.6196181774139404, -0.44904518127441406)
const AIM_F32_BE := "bea416e04027a7d3bee5e940"


class ReplayObserver:
	extends "res://tests/gameplay/support/solver.gd"

	func _init(scene: SceneTree) -> void:
		super(scene)

	# Read live phase and counters at the stock endpoint, before replay frees the world.
	func _state_of(sample: LevelSim.Sim, shots: Array) -> Dictionary:
		var game: Gameplay = sample.game
		if game.load_failed or game.level == null or game.flow == null or game.tracker == null:
			return {"ok": false, "error": "profile world failed to load"}
		var state := super._state_of(sample, shots)
		var removed_ids := game.tracker.removed_ids()
		removed_ids.sort()
		state.merge({
			"flow": GameFlow.state_name(game.flow.state), "ready": game.is_ready_to_shoot(),
			"ticks": sample.ticks, "queued_fired": sample.fired,
			"removed_ids": removed_ids, "shots_left": game.shots_left, "total_shots": game.total_shots,
			"lite": game.lite, "energy_multiplier": game.energy_multiplier,
			"bonus_shots": game.options["bonus_shots"],
		})
		return state


func _initialize() -> void:
	if OS.get_cmdline_user_args() != PackedStringArray(["9106", "6"]):
		printerr("Frozen opening replay expects 9106 6")
		quit(2)
		return
	if not _fixture_matches() or _float32_words(AIM) != AIM_F32_BE:
		printerr("Expected the frozen unshadowed fixture and exact binary32 aim")
		quit(2)
		return
	var solver := ReplayObserver.new(self)
	solver.extra_options = {"goal_required": 999, "base_shots_override": PROFILE_AMMO}
	var result: Dictionary = await solver.replay(LEVEL, [AIM])
	var error := _validation_error(result, solver.sims_run)
	if not _fixture_matches():
		error = "installed fixture or resolved path changed"
	_emit(result, solver.sims_run, error)


func _fixture_matches() -> bool:
	LevelLoader.reload_index()
	return LevelLoader.level_path(LEVEL) == FIXTURE and FileAccess.get_sha256(FIXTURE) == FIXTURE_SHA256


func _float32_words(aim: Vector3) -> String:
	var bytes := PackedByteArray()
	bytes.resize(4)
	var encoded := ""
	for coordinate: float in [aim.x, aim.y, aim.z]:
		bytes.encode_float(0, coordinate)
		bytes.reverse()
		encoded += bytes.hex_encode()
	return encoded


func _validation_error(result: Dictionary, simulations: int) -> String:
	if not result.get("ok", false):
		return str(result.get("error", "stock replay failed"))
	# LevelSim observes a terminal state before checking its tick limit.
	var last_tick: int = 6001 if result["won"] else 6000
	if (
		simulations != 1 or result["shots"].size() != 1
		or _float32_words(result["shots"][0]) != AIM_F32_BE
		or not result["all_fired"] or result["queued_fired"] != 1 or result["shots_used"] != 1
		or result["ticks"] < 1 or result["ticks"] > last_tick
	):
		return "stock replay did not complete exactly one actual shot"
	if (
		result["required"] != SUPPLY or result["total_shots"] != PROFILE_AMMO
		or result["shots_left"] != PROFILE_AMMO - 1 or not result["lite"]
		or result["energy_multiplier"] != 1.0 or result["bonus_shots"] != 0
		or result["removed"] < 0 or result["removed"] > SUPPLY or result["removed_ids"].size() != result["removed"]
	):
		return "loaded profiler controls or removal count differ"
	var ready: bool = result["flow"] == "READY" and result["ready"] and not result["won"] and not result["lost"]
	var won: bool = result["flow"] == "VICTORY" and result["won"] and not result["lost"]
	if not (
		(ready and result["removed"] < SUPPLY and result["stars"] == 0)
		or (won and result["removed"] == SUPPLY and result["stars"] == 3)
	):
		return "stock replay resolved outside READY or coherent victory"
	return ""


func _emit(result: Dictionary, simulations: int, error: String) -> void:
	var replay := {"simulations": simulations, "ok": result.get("ok", false)}
	for field: String in [
		"shots_used", "queued_fired", "all_fired", "flow", "ready", "ticks", "stars", "won", "lost",
		"required", "removed", "removed_ids", "shots_left", "total_shots", "lite", "energy_multiplier", "bonus_shots",
	]:
		if result.has(field):
			replay[field] = result[field]
	var report := {
		"status": "complete" if error.is_empty() else "incomplete",
		"seed": 113, "level": LEVEL, "fixture_sha256": FileAccess.get_sha256(FIXTURE),
		"aim": [AIM.x, AIM.y, AIM.z], "aim_f32_be_hex": _float32_words(AIM),
		"prior_ordinal": 92, "prior_rank": 9,
		"controls": {
			"profile_goal_override": 999, "profile_ammo_override": PROFILE_AMMO,
			"lite": true, "energy_multiplier": 1.0, "bonus_shots": 0,
		},
		"replay": replay,
	}
	if not error.is_empty():
		report["error"] = error
	print("SOLO_OPENING ", JSON.stringify(report, "", true, true))
	quit(0 if error.is_empty() else 2)
