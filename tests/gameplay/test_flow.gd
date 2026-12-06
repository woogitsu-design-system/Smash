extends SceneTree
## Game-flow regression (CI, headless, lite mode — the real Gameplay scene without scenery):
##  * cancel keeps the ammo,
##  * pause freezes the flight and the state machine, blocks shooting, resume continues exactly there,
##  * the last shot can still win (victory is checked before "out of ammo"),
##  * the last shot can lose, and a defeat never commits a reward,
##  * the reward is committed exactly once per attempt (also when the verdict code runs again),
##  * retry asks the Router once, re-enables physics, and a reloaded level starts from scratch,
##  * levels pick their world from data/worlds.json (environment with fallback, platform skin, music),
##  * a declared world without a scene (candy_works / rooftop_fair fixtures 9001 / 9002) borrows its fallback world,
##  * level-granted special balls (`ball_sequence`): right ball on the right shot, free, kept across snapshots,
##    shown to the HUD, and the solver wins the fixture level with them,
##  * a protected item (campaign level 71, the cupcake tray) that leaves the table loses the level at once -
##    with shots to spare and even when the goal count is reached - and the HUD is told which item it was,
##  * the `lower_height` goal (rope at `goal.line_y`, fixtures 9301-9304): loader errors, an item knocked onto the
##    table below the rope scores (but not for remove_count), only at rest, for good, across snapshots and table
##    turns, a protected loss still loses, the rope is drawn without collision, and the solver wins 9304.
##   godot --headless -s res://tests/gameplay/test_flow.gd

const GAMEPLAY_SCENE := "res://scenes/gameplay/Gameplay.tscn"
const WORLDS_PATH := "res://data/worlds.json"
const FALLBACK_ENVIRONMENT := "res://scenes/world/boardwalk/Boardwalk.tscn"
const Solver := preload("res://tests/gameplay/support/solver.gd")
const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const FIXTURE_BALLS := 9001      ## candy_works, ball_sequence {2: heavy, 4: burst}
const FIXTURE_WORLD := 9002      ## rooftop_fair (no scene yet)
const PROTECT_LEVEL := 71        ## first campaign level with a `"protected": true` item
const HEIGHT_LEVEL := 9301     ## lower_height, rope 1.35: crate p04 on a sandbag, parcels p06 / p07 on a column
const HEIGHT_REMOVAL := 9302   ## the same layout with remove_count
const HEIGHT_TURN := 9303      ## the same layout on a 90-degree turntable
const HEIGHT_SOLVER := 9304    ## lower_height, rope 1.7: two parcels on two non-counting crates
const SHOT_CRATE := Vector3(-0.4, 1.22, 0.3)    ## low into crate p04: it drops whole onto the table
const SHOT_COLUMN := Vector3(0.45, 1.0, -0.35)  ## into the bottom crate of the column
const MISS := Vector3(1.9, 4.4, 0.0)   ## aim point far beside the tower: the ball flies past everything

var _failures: int = 0
var _packed: PackedScene


class FakeProfile extends Node:
	var commits: Array = []
	var boosters: Dictionary = {}     ## id -> owned count
	var consumed: Array = []

	func get_booster_count(id: String) -> int:
		return int(boosters.get(id, 0))

	func consume_booster(id: String) -> bool:
		if get_booster_count(id) <= 0:
			return false
		boosters[id] = get_booster_count(id) - 1
		consumed.append(id)
		return true

	func commit_level_result(attempt_id: String, level_id: int, stars: int, shots_used: int) -> Dictionary:
		commits.append({"attempt_id": attempt_id, "level_id": level_id, "stars": stars, "shots_used": shots_used})
		return {"level_id": level_id, "stars": stars, "shots_used": shots_used, "coins_awarded": 10}

	func get_energy_multiplier() -> float:
		return 1.0

	func get_bonus_shots() -> int:
		return 0

	func get_equipped_skin() -> String:
		return "default"


class FakeHud extends Node:
	var next_balls: Array = []        ## [variant, granted] of every set_next_ball call

	var protected_lost: Array = []    ## item ids of every show_protected_lost call
	var defeats: Array = []           ## [level_id, current, required] of every show_defeat call

	func set_next_ball(variant: String, granted: bool) -> void:
		next_balls.append([variant, granted])

	func show_protected_lost(item_id: String) -> void:
		protected_lost.append(item_id)

	func show_defeat(level_id: int, goal_current: int, goal_required: int) -> void:
		defeats.append([level_id, goal_current, goal_required])


class FakeRouter extends Node:
	var reloads: int = 0
	var current_level_id: int = 1

	func reload_level() -> void:
		reloads += 1


func _check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failures += 1


func _spawn(extra: Dictionary, profile: Object) -> Gameplay:
	var g: Gameplay = _packed.instantiate()
	var opts := {"level_id": 1, "lite": true, "energy_multiplier": 1.0, "bonus_shots": 0, "profile": profile}
	for k: String in extra:
		opts[k] = extra[k]
	g.options = opts
	root.add_child(g)
	return g


func _wait_ready(g: Gameplay, max_ticks: int = 400) -> bool:
	var ticks := 0
	while not g.is_ready_to_shoot() and not g.is_finished() and ticks < max_ticks:
		await physics_frame
		ticks += 1
	return g.is_ready_to_shoot()


func _wait_rest(g: Gameplay, max_ticks: int = 1500) -> void:
	var ticks := 0
	while not g.is_ready_to_shoot() and not g.is_finished() and ticks < max_ticks:
		await physics_frame
		ticks += 1


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


func _tower_target(g: Gameplay) -> Vector3:
	# the highest product of the level: one hit there always knocks something off the table
	var best: ProductBody = null
	for b: ProductBody in g.bodies:
		if best == null or b.global_position.y > best.global_position.y:
			best = b
	return best.global_position


func _dispose(g: Gameplay) -> void:
	g.queue_free()
	await process_frame
	await physics_frame


func _initialize() -> void:
	if not ResourceLoader.exists(GAMEPLAY_SCENE):
		print("SKIP flow: %s missing" % GAMEPLAY_SCENE)
		quit(0)
		return
	_packed = load(GAMEPLAY_SCENE)
	await _test_cancel_and_pause()
	await _test_last_shot_wins_and_reward_once()
	await _test_last_shot_loses()
	await _test_retry_resets()
	await _test_world_selection()
	await _test_world_fallback()
	_test_ball_sequence_schema()
	await _test_granted_balls()
	await _test_solver_uses_granted_balls()
	await _test_protected_item_lost()
	_test_lower_height_schema()
	await _test_lower_height_flow()
	await _test_lower_height_rest_and_permanence()
	await _test_lower_height_snapshot_turn_protect()
	await _test_lower_height_rope()
	await _test_lower_height_solver()
	PhysicsServer3D.set_active(true)
	print("flow: %d failure(s)" % _failures)
	quit(1 if _failures > 0 else 0)


# ------------------------------------------------------------ cancel / pause ----

func _test_cancel_and_pause() -> void:
	var profile := FakeProfile.new()
	var g := _spawn({}, profile)
	_check(await _wait_ready(g), "level 1 reaches READY in lite mode")
	if not g.is_ready_to_shoot():
		await _dispose(g)
		profile.free()
		return
	var total: int = g.shots_left
	_check(total == g.level.base_shots and g.shots_used == 0, "starts with the level's %d shots" % g.level.base_shots)

	# cancel: READY -> AIMING -> cancel -> READY, nothing spent
	_check(g.flow.transition(GameFlow.State.AIMING), "aiming starts from READY")
	g.aim.aiming = true
	g.aim.cancel_aim()
	_check(g.flow.state == GameFlow.State.READY and g.shots_left == total and g.shots_used == 0 and not is_instance_valid(g.projectile),
		"cancelled aim returns to READY and keeps the ammo (%d/%d)" % [g.shots_left, total])

	# pause while idle
	g.set_paused(true)
	_check(g.is_paused() and not g.is_ready_to_shoot(), "pause in READY blocks shooting")
	_check(not g.fire_at(_tower_target(g)) and g.shots_left == total, "fire while paused is refused and costs nothing")
	g.set_paused(false)
	_check(not g.is_paused() and g.is_ready_to_shoot() and g.flow.state == GameFlow.State.READY, "resume returns to READY")

	# pause in flight
	var target := _tower_target(g)
	_check(g.fire_at(target), "shot fired at the top of the tower")
	_check(g.shots_left == total - 1 and g.shots_used == 1 and g.flow.state == GameFlow.State.SHOT_IN_FLIGHT, "one shot spent, ball in flight")
	await _ticks(4)
	var mid_state: int = g.flow.state
	_check(mid_state == GameFlow.State.SHOT_IN_FLIGHT and is_instance_valid(g.projectile), "still in flight after 4 ticks")
	g.set_paused(true)
	await _ticks(2)
	var p0: Vector3 = g.projectile.global_position if is_instance_valid(g.projectile) else Vector3.ZERO
	var t0: float = g.flow.state_time
	var removed0: int = g.tracker.removed_count()
	await _ticks(45)
	var p1: Vector3 = g.projectile.global_position if is_instance_valid(g.projectile) else Vector3.ONE
	_check(g.is_paused() and g.flow.state == mid_state, "pause keeps the state (%s)" % GameFlow.state_name(g.flow.state))
	_check(p0.distance_to(p1) < 0.001, "ball does not move while paused (moved %.4f m in 45 ticks)" % p0.distance_to(p1))
	_check(is_equal_approx(g.flow.state_time, t0), "state clock stands still while paused")
	_check(g.tracker.removed_count() == removed0 and g.shots_left == total - 1, "nothing is removed or spent while paused")
	_check(not g.fire_at(target) and g.shots_used == 1, "no second shot while paused in flight")
	g.set_paused(true)   # idempotent
	_check(g.is_paused(), "pausing twice is harmless")
	g.set_paused(false)
	await _ticks(3)
	var p2: Vector3 = g.projectile.global_position if is_instance_valid(g.projectile) else Vector3.ONE * 99.0
	_check(p1.distance_to(p2) > 0.05, "resume continues the flight (ball moved %.2f m in 3 ticks)" % p1.distance_to(p2))
	await _wait_rest(g)
	_check(g.is_ready_to_shoot() or g.is_finished(), "the shot resolves after resume (%s)" % GameFlow.state_name(g.flow.state))
	_check(g.tracker.removed_count() > 0, "the resumed shot knocked %d product(s) off" % g.tracker.removed_count())
	_check(g.shots_used == 1 and g.shots_left == total - 1, "exactly one shot was spent over pause/resume")
	_check(profile.commits.is_empty() or g.is_finished(), "no reward before the level is won")
	await _dispose(g)
	profile.free()


# ---------------------------------------------- last shot wins / reward once ----

func _test_last_shot_wins_and_reward_once() -> void:
	var profile := FakeProfile.new()
	# one shot only, one product needed: the last (and only) ball has to decide the level
	var g := _spawn({"base_shots_override": 1, "goal_required": 1}, profile)
	_check(await _wait_ready(g) and g.shots_left == 1, "single-shot attempt is READY with 1 shot")
	var resolved: Array = []
	g.level_resolved.connect(func(victory: bool, _r: Dictionary) -> void: resolved.append(victory))
	_check(g.fire_at(_tower_target(g)), "last shot fired")
	_check(g.shots_left == 0, "ammo is at 0 while the last shot resolves")
	await _wait_rest(g)
	_check(g.flow.state == GameFlow.State.VICTORY, "last shot wins: %s with %d/%d removed and 0 shots left" % [
		GameFlow.state_name(g.flow.state), g.tracker.removed_count(), g.level.goal_required])
	_check(g.stars == 3, "one shot = 3 stars (got %d)" % g.stars)
	_check(resolved == [true], "level_resolved(victory) emitted once (%s)" % str(resolved))
	_check(profile.commits.size() == 1, "reward committed once (%d call(s))" % profile.commits.size())
	if profile.commits.size() >= 1:
		var c: Dictionary = profile.commits[0]
		_check(c["attempt_id"] == g.attempt_id and g.attempt_id != "" and c["level_id"] == 1 and c["stars"] == 3 and c["shots_used"] == 1,
			"commit carries attempt id, level, stars and shots (%s)" % str(c))
	_check(int(g.result.get("coins_awarded", 0)) == 10 and int(g.result.get("stars", 0)) == 3, "result is the Profile's answer")
	# the verdict code running again must not pay twice
	g._commit_reward()
	g._enter_victory()
	g._verdict()
	await _ticks(90)
	_check(profile.commits.size() == 1, "still one commit after re-running the verdict (%d)" % profile.commits.size())
	_check(resolved.size() == 1, "still one level_resolved signal")
	_check(not g.fire_at(_tower_target(g)) and g.shots_used == 1, "no shooting after the victory")
	g.set_paused(true)
	_check(not g.is_paused(), "a finished level cannot be paused")
	await _dispose(g)
	profile.free()


func _test_last_shot_loses() -> void:
	var profile := FakeProfile.new()
	var g := _spawn({"base_shots_override": 1}, profile)
	_check(await _wait_ready(g), "single-shot attempt (full goal) is READY")
	# far beside the tower: the ball flies past the table
	_check(g.fire_at(Vector3(1.9, 3.6, 0.0)), "last shot fired past the tower")
	await _wait_rest(g)
	_check(g.flow.state == GameFlow.State.DEFEAT, "out of ammo without the goal = %s" % GameFlow.state_name(g.flow.state))
	_check(g.stars == 0 and profile.commits.is_empty(), "defeat gives no stars and commits nothing")
	_check(not g.fire_at(_tower_target(g)), "no shooting after the defeat")
	await _dispose(g)
	profile.free()


# --------------------------------------------------------------------- retry ----

func _test_retry_resets() -> void:
	var profile := FakeProfile.new()
	var router := FakeRouter.new()
	var g := _spawn({}, profile)
	_check(await _wait_ready(g), "attempt A is READY")
	var first_attempt := g.attempt_id
	g._router = router
	g.fire_at(_tower_target(g))
	await _wait_rest(g)
	var removed_a: int = g.tracker.removed_count()
	_check(removed_a > 0 and g.shots_used == 1, "attempt A: one shot, %d removed" % removed_a)
	# retry from the pause menu: physics must be running again for the next scene
	g.set_paused(true)
	g._on_hud_retry()
	_check(router.reloads == 1, "retry asks the Router to reload once (%d)" % router.reloads)
	await _dispose(g)
	# what the Router does: a fresh instance of the same level
	var g2 := _spawn({}, profile)
	_check(await _wait_ready(g2), "attempt B is READY (physics active after a paused retry)")
	_check(g2.attempt_id != first_attempt and g2.attempt_id != "", "attempt B has a new attempt id")
	_check(g2.shots_left == g2.level.base_shots and g2.shots_used == 0, "attempt B has all %d shots again" % g2.level.base_shots)
	_check(g2.tracker.removed_count() == 0 and g2.bodies.size() == g2.level.items.size(), "attempt B has all %d products back" % g2.level.items.size())
	var worst := 0.0
	for it in g2.level.items:
		var b: ProductBody = g2.bodies_by_id.get(it.id)
		if is_instance_valid(b):
			worst = maxf(worst, b.global_position.distance_to(it.position))
		else:
			worst = 99.0
	_check(worst < 0.02, "attempt B starts from the authored poses (max offset %.1f mm)" % (worst * 1000.0))
	_check(not g2.is_paused() and g2.stars == 0 and g2.result.is_empty(), "attempt B is unpaused with a clean result")
	_check(g2.fire_at(_tower_target(g2)), "attempt B can shoot")
	await _ticks(3)
	_check(is_instance_valid(g2.projectile) and g2.projectile.linear_velocity.length() > 5.0, "the ball of attempt B really flies")
	await _wait_rest(g2)
	_check(profile.commits.is_empty(), "no reward was committed by the abandoned attempt")
	await _dispose(g2)
	profile.free()
	router.free()


# ---------------------------------------------------------- world selection ----

func _world_entry(world_id: String) -> Dictionary:
	if not FileAccess.file_exists(WORLDS_PATH):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(WORLDS_PATH))
	if parsed is Dictionary:
		for w: Variant in (parsed as Dictionary).get("worlds", []):
			if w is Dictionary and str((w as Dictionary).get("id", "")) == world_id:
				return w
	return {}


func _test_world_selection() -> void:
	var catalog := ProductCatalog.load_default()
	var openers := {1: "boardwalk", 21: "harbor", 41: "alpine", 61: "candy_works", 81: "rooftop_fair"}
	for level_id: int in openers:
		if not LevelLoader.level_exists(level_id):
			_check(false, "campaign opener %d exists" % level_id)
			continue
		var lres := LevelLoader.load_level(level_id, catalog)
		var world_id: String = (lres["level"] as LevelDefinition).world if lres["ok"] else ""
		var entry := _world_entry(world_id)
		if entry.is_empty():
			_check(false, "campaign opener %d has a world entry" % level_id)
			continue
		_check(world_id == openers[level_id], "level %d belongs to world '%s'" % [level_id, world_id])
		# real scenery, no HUD: the scene the player gets
		var profile := FakeProfile.new()
		var g: Gameplay = _packed.instantiate()
		g.options = {"level_id": level_id, "energy_multiplier": 1.0, "bonus_shots": 0, "profile": profile, "hud": false}
		root.add_child(g)
		_check(str(g.world_info.get("id", "")) == world_id, "level %d reads its world entry from worlds.json" % level_id)
		var wanted := str(entry.get("environment_scene", ""))
		var expected := wanted if ResourceLoader.exists(wanted) else FALLBACK_ENVIRONMENT
		if not ResourceLoader.exists(expected):
			print("SKIP level %d environment: neither %s nor the fallback exists" % [level_id, wanted])
		else:
			var got := g.environment.scene_file_path if g.environment != null else ""
			_check(got == expected, "level %d environment = %s%s" % [level_id, got, "" if expected == wanted else " (fallback, %s missing)" % wanted])
		_check(g.environment != null and g._has_static_body(g.environment), "level %d has a deck collider" % level_id)
		if g.platform != null and g.platform.has_method("get_skin"):
			_check(str(g.platform.call("get_skin")) == str(entry.get("platform_skin", world_id)),
				"level %d platform skin = %s" % [level_id, g.platform.call("get_skin")])
		else:
			print("SKIP level %d platform skin: Platform has no get_skin()" % level_id)
		var audio := root.get_node_or_null("AudioService")
		if audio != null and audio.get("_music_id") != null:
			_check(str(audio.get("_music_id")) == str(entry.get("music", world_id)), "level %d requested music '%s'" % [level_id, audio.get("_music_id")])
		else:
			print("SKIP level %d music: AudioService does not expose the requested track" % level_id)
		_check(await _wait_ready(g), "level %d reaches READY with its world scenery" % level_id)
		await _dispose(g)
		profile.free()


## Worlds that are declared before their scene exists (levels 61-80 candy_works, 81-100 rooftop_fair).
func _test_world_fallback() -> void:
	for level_id: int in [FIXTURE_BALLS, FIXTURE_WORLD]:
		if not LevelLoader.level_exists(level_id):
			_check(false, "fixture level %d exists (tests/gameplay/levels)" % level_id)
			continue
		var profile := FakeProfile.new()
		var g: Gameplay = _packed.instantiate()
		g.options = {"level_id": level_id, "energy_multiplier": 1.0, "bonus_shots": 0, "profile": profile, "hud": false}
		root.add_child(g)
		_check(not g.load_failed, "fixture level %d loads" % level_id)
		if g.load_failed:
			await _dispose(g)
			profile.free()
			continue
		var world_id: String = g.level.world
		_check(world_id == ("candy_works" if level_id == FIXTURE_BALLS else "rooftop_fair"), "level %d declares world '%s'" % [level_id, world_id])
		var entry := _world_entry(world_id)
		_check(not entry.is_empty() and str(g.world_info.get("id", "")) == world_id, "world '%s' is declared in worlds.json and read by the level" % world_id)
		var own := str(entry.get("environment_scene", ""))
		var fallback := _world_entry(str(entry.get("fallback_world", "")))
		var own_exists := ResourceLoader.exists(own)
		var expected := own
		if not own_exists:
			expected = str(fallback.get("environment_scene", FALLBACK_ENVIRONMENT))
			if not ResourceLoader.exists(expected):
				expected = FALLBACK_ENVIRONMENT
		var got := g.environment.scene_file_path if g.environment != null else ""
		_check(got == expected, "level %d (%s) environment = %s%s" % [level_id, world_id, got,
			"" if own_exists else " (fallback world '%s', %s not built yet)" % [fallback.get("id", "boardwalk"), own.get_file()]])
		_check(g.environment != null and g._has_static_body(g.environment), "level %d has a deck collider" % level_id)
		if own_exists:
			_check(g.world_fallback.is_empty() and g.look_world_id() == world_id, "level %d uses its own world look" % level_id)
		else:
			_check(g.look_world_id() == str(fallback.get("id", "")), "level %d borrows the whole look of '%s'" % [level_id, g.look_world_id()])
			if g.platform != null and g.platform.has_method("get_skin"):
				_check(str(g.platform.call("get_skin")) == str(fallback.get("platform_skin", "")), "level %d platform skin = %s" % [level_id, g.platform.call("get_skin")])
		await _wait_ready(g)
		_check(g.is_ready_to_shoot(), "level %d reaches READY in the real scene" % level_id)
		await _dispose(g)
		profile.free()


# ------------------------------------------------- level-granted special balls ----

func _level_dict(extra: Dictionary) -> Dictionary:
	var d := {
		"schema_version": 2, "id": 9100, "world": "boardwalk", "goal": {"type": "remove_count", "required": 1},
		"base_shots": 4, "stars": {"three_star_max_shots": 2, "two_star_max_shots": 3},
		"products": [{"id": "p01", "product_id": "soda_blue", "position": [0, 1.05, 0], "rotation_degrees": [0, 0, 0]}],
	}
	for k: String in extra:
		d[k] = extra[k]
	return d


func _test_ball_sequence_schema() -> void:
	var catalog := ProductCatalog.load_default()
	var res := LevelLoader.from_dict(_level_dict({}), catalog)
	_check(res["ok"] and (res["level"] as LevelDefinition).ball_sequence.is_empty(), "a level without ball_sequence grants nothing")
	res = LevelLoader.from_dict(_level_dict({"ball_sequence": {"3": "heavy", "1": "normal"}}), catalog)
	var lv: LevelDefinition = res["level"]
	_check(res["ok"] and lv.granted_ball(3) == "heavy" and lv.granted_ball(1) == "" and lv.granted_ball(2) == "" and lv.ball_sequence.size() == 1,
		"object form {\"3\": \"heavy\"}: shot 3 is heavy, the others ordinary")
	res = LevelLoader.from_dict(_level_dict({"ball_sequence": ["normal", "burst", null, "bounce"]}), catalog)
	lv = res["level"]
	_check(res["ok"] and lv.granted_ball(2) == "burst" and lv.granted_ball(4) == "bounce" and lv.granted_ball(1) == "" and lv.granted_ball(3) == "",
		"list form: entry i is shot i + 1")
	_check(not LevelLoader.from_dict(_level_dict({"ball_sequence": {"2": "plasma"}}), catalog)["ok"], "unknown ball variant is a load error")
	_check(not LevelLoader.from_dict(_level_dict({"ball_sequence": {"5": "heavy"}}), catalog)["ok"], "shot number beyond base_shots is a load error")
	_check(not LevelLoader.from_dict(_level_dict({"ball_sequence": {"0": "heavy"}}), catalog)["ok"], "shot number 0 is a load error")
	_check(not LevelLoader.from_dict(_level_dict({"ball_sequence": {"second": "heavy"}}), catalog)["ok"], "a key that is not a shot number is a load error")
	_check(not LevelLoader.from_dict(_level_dict({"ball_sequence": "heavy"}), catalog)["ok"], "ball_sequence must be an object or a list")


func _fire_and_variant(g: Gameplay, target: Vector3) -> String:
	if not g.fire_at(target):
		return "<no shot>"
	return g.projectile.variant if is_instance_valid(g.projectile) else "<no ball>"


func _test_granted_balls() -> void:
	if not LevelLoader.level_exists(FIXTURE_BALLS):
		_check(false, "fixture level %d exists" % FIXTURE_BALLS)
		return
	var profile := FakeProfile.new()
	profile.boosters = {"bounce": 1, "heavy": 2}
	var g := _spawn({"level_id": FIXTURE_BALLS, "bonus_shots": 2}, profile)
	var fake_hud := FakeHud.new()
	g.hud = fake_hud
	_check(await _wait_ready(g), "fixture %d reaches READY" % FIXTURE_BALLS)
	if not g.is_ready_to_shoot():
		await _dispose(g)
		profile.free()
		fake_hud.free()
		return
	_check(g.level.ball_sequence == {2: "heavy", 4: "burst"}, "fixture grants heavy on shot 2 and burst on shot 4")
	_check(g.total_shots == g.level.base_shots + 2, "bonus shots are appended (%d shots)" % g.total_shots)

	# shot 1: ordinary ball
	_check(g.granted_ball_for_next_shot() == "", "shot 1 has no granted ball")
	_check(_fire_and_variant(g, MISS) == "normal", "shot 1 fires the ordinary ball")
	_check(fake_hud.next_balls.size() > 0 and fake_hud.next_balls[-1] == ["heavy", true], "after shot 1 the HUD is told: next ball = heavy (granted)")
	await _wait_rest(g)

	# shot 2: granted heavy ball; the player has a booster selected - it is neither used nor spent
	g._on_booster_selected("bounce")
	_check(g.selected_booster == "bounce", "the player selects a bounce booster before the granted shot")
	var crate: ProductBody = g.bodies_by_id.get("p02")
	var crate_pos := crate.global_position
	_check(_fire_and_variant(g, crate_pos) == "heavy", "shot 2 fires the granted heavy ball")
	_check(is_instance_valid(g.projectile) and is_equal_approx(g.projectile.mass, float(g.factory.config["mass"]) * 3.0), "the granted ball has the heavy ball's mass")
	_check(profile.consumed.is_empty() and profile.boosters == {"bounce": 1, "heavy": 2}, "the granted ball costs no booster (inventory untouched)")
	_check(g.selected_booster == "bounce", "the player's selection is kept for a later shot")
	_check(fake_hud.next_balls[-1] == ["normal", false], "after shot 2 the HUD is told: next ball = ordinary")
	await _wait_rest(g)
	_check(not is_instance_valid(crate) or crate.is_destroyed, "the heavy ball broke the wooden crate in one hit")

	# shot 3: no grant -> the player's own booster, spent as usual
	_check(not g.is_finished() and _fire_and_variant(g, MISS) == "bounce", "shot 3 fires the player's bounce booster")
	_check(profile.consumed == ["bounce"] and g.selected_booster == "", "the player's booster is spent once")
	_check(fake_hud.next_balls[-1] == ["burst", true], "after shot 3 the HUD is told: next ball = burst (granted)")
	await _wait_rest(g)

	# the snapshot carries the shot number: a state restored from it still gets the burst ball on shot 4
	var snap := g.get_snapshot()
	var ls := LevelSim.new(self)
	var s := ls.create(FIXTURE_BALLS, snap)
	await _wait_ready(s.game)
	_check(s.game.shots_used == 3 and s.game.granted_ball_for_next_shot() == "burst", "a restored snapshot (3 shots used) grants the burst ball next")
	_check(_fire_and_variant(s.game, MISS) == "burst", "shot 4 of the restored state fires the burst ball (no profile at all)")
	s.free_sim()

	# shot 4 in the original attempt, then ordinary balls again (also for the bonus shots)
	_check(_fire_and_variant(g, MISS) == "burst", "shot 4 fires the granted burst ball")
	await _wait_rest(g)
	_check(not g.is_finished() and _fire_and_variant(g, MISS) == "normal", "shot 5 is ordinary again")
	_check(profile.consumed == ["bounce"], "nothing else was spent")
	_check(profile.commits.is_empty(), "no reward so far")
	await _wait_rest(g)
	await _dispose(g)
	profile.free()
	fake_hud.free()


## The solver needs no special case: the game hands out the granted ball by shot number.
func _test_solver_uses_granted_balls() -> void:
	if not LevelLoader.level_exists(FIXTURE_BALLS):
		return
	var catalog := ProductCatalog.load_default()
	var level: LevelDefinition = LevelLoader.load_level(FIXTURE_BALLS, catalog)["level"]
	var solver := Solver.new(self)
	solver.beam_width = 2
	solver.offsets_per_body = 3
	var res: Dictionary = await solver.solve(FIXTURE_BALLS, level.three_star_max_shots)
	_check(bool(res.get("solved", false)) and int(res.get("stars", 0)) == 3,
		"solver wins fixture %d with 3 stars in %s shot(s) (limit %d, %s sims)" % [FIXTURE_BALLS, res.get("shots_used", "?"), level.three_star_max_shots, res.get("sims", "?")])
	if bool(res.get("solved", false)):
		# exact replay of the recorded aim points: same result, and shot 2 really was the heavy ball
		var again: Dictionary = await solver.replay(FIXTURE_BALLS, res["shots"])
		_check(bool(again["won"]) and int(again["shots_used"]) == int(res["shots_used"]), "the solver's line replays identically")



# ------------------------------------------------------------ protected item ----
func _test_protected_item_lost() -> void:
	if not LevelLoader.level_exists(PROTECT_LEVEL):
		_check(false, "campaign level %d exists" % PROTECT_LEVEL)
		return
	var profile := FakeProfile.new()
	var g := _spawn({"level_id": PROTECT_LEVEL}, profile)
	var fake_hud := FakeHud.new()
	g.hud = fake_hud
	var ready := await _wait_ready(g)
	_check(ready, "level %d reaches READY" % PROTECT_LEVEL)
	if not ready:
		await _dispose(g)
		profile.free()
		fake_hud.free()
		return
	var resolved: Array = []
	var lost: Array = []
	g.level_resolved.connect(func(v: bool, _r: Dictionary) -> void: resolved.append(v))
	g.tracker.protected_lost.connect(func(id: String) -> void: lost.append(id))
	var guarded := g.protected_bodies()
	_check(g.level.has_protected() and guarded.size() == 1, "level %d has exactly one protected product (%d)" % [PROTECT_LEVEL, guarded.size()])
	var tray: ProductBody = guarded[0] if guarded.size() == 1 else null
	if tray == null:
		await _dispose(g)
		profile.free()
		fake_hud.free()
		return
	var tray_id := tray.item_id
	_check(tray.product_id == "cupcake_tray" and tray.is_protected, "the protected product is the cupcake tray (%s, %s)" % [tray_id, tray.product_id])
	_check(not g.tracker.protect_failed and fake_hud.protected_lost.is_empty(), "nothing is lost while the tray rests on the table")

	# shot 1 flies past everything: the tray stays, the level goes on
	_check(g.fire_at(MISS), "shot 1 fired past the tower")
	await _wait_rest(g)
	_check(g.is_ready_to_shoot() and not g.tracker.protect_failed and is_instance_valid(tray), "a miss keeps the protected tray and the level alive")

	# the tray is shoved off the edge (stands in for any collapse that carries it away)
	var total := g.total_shots
	var out := tray.global_position - Arena.PLATFORM_CENTER
	out.y = 0.0
	out = out.normalized() if out.length() > 0.05 else Vector3(0.0, 0.0, 1.0)
	tray.sleeping = false
	tray.apply_central_impulse((out * 4.5 + Vector3.UP * 1.5) * tray.mass)
	var waited := 0
	while not g.tracker.protect_failed and waited < 360:
		await physics_frame
		waited += 1
	_check(g.tracker.protect_failed and lost == [tray_id], "the tray left the table: protected_lost(%s) emitted once (%s, %d ticks)" % [tray_id, str(lost), waited])
	_check(fake_hud.protected_lost == [tray_id], "the HUD is told at once which protected item fell (%s)" % str(fake_hud.protected_lost))
	_check(not g.is_finished() and fake_hud.defeats.is_empty(), "the verdict waits for the next shot to resolve (%s)" % GameFlow.state_name(g.flow.state))
	_check(g.fire_at(MISS), "shot 2 fired past the tower")
	await _wait_rest(g, 2400)
	_check(g.flow.state == GameFlow.State.DEFEAT, "losing the protected item = %s" % GameFlow.state_name(g.flow.state))
	_check(g.shots_left == total - 2 and g.shots_left > 0, "the defeat comes with %d shot(s) to spare" % g.shots_left)
	_check(not g.tracker.is_removed(tray_id), "the protected tray never counts towards the goal (%d/%d)" % [g.tracker.removed_count(), g.level.goal_required])
	_check(resolved == [false] and g.stars == 0 and profile.commits.is_empty(), "level_resolved(defeat) once, no stars, no reward")
	_check(fake_hud.protected_lost == [tray_id] and lost == [tray_id], "the loss is reported exactly once")
	_check(fake_hud.defeats.size() == 1 and fake_hud.defeats[0][0] == PROTECT_LEVEL, "the HUD shows the defeat card once (%s)" % str(fake_hud.defeats))
	_check(not g.fire_at(_tower_target(g)), "no shooting after the protected item is lost")
	await _dispose(g)

	# even a reached goal does not save the level: the verdict checks the protected item first
	g = _spawn({"level_id": PROTECT_LEVEL, "goal_required": 1}, profile)
	fake_hud.protected_lost.clear()
	fake_hud.defeats.clear()
	g.hud = fake_hud
	if await _wait_ready(g):
		tray = g.protected_bodies()[0]
		g.tracker.notify_removed(tray)
		_check(g.tracker.protect_failed and fake_hud.protected_lost == [tray.item_id], "a tray reported as fallen into the water is lost too")
		_check(g.fire_at(_tower_target(g)), "a shot at the top of the tower")
		await _wait_rest(g, 2400)
		_check(g.tracker.is_goal_reached() and g.flow.state == GameFlow.State.DEFEAT,
			"goal reached (%d/%d) but the protected item is gone = %s" % [g.tracker.removed_count(), g.level.goal_required, GameFlow.state_name(g.flow.state)])
		_check(profile.commits.is_empty() and fake_hud.protected_lost.size() == 1, "no reward, and the loss is reported once")
	else:
		_check(false, "level %d (goal 1) reaches READY" % PROTECT_LEVEL)
	await _dispose(g)
	profile.free()
	fake_hud.free()


# ------------------------------------------------------------ lower_height ----

func _height_dict(goal: Dictionary) -> Dictionary:
	# two cans on the table (tops 1.269) and a non-counting crate (top 1.22)
	return {
		"schema_version": 2, "id": 9100, "world": "harbor", "goal": goal,
		"base_shots": 4, "stars": {"three_star_max_shots": 2, "two_star_max_shots": 3},
		"products": [
			{"id": "p01", "product_id": "soda_blue", "position": [-0.4, 1.0345, 0], "rotation_degrees": [0, 0, 0]},
			{"id": "p02", "product_id": "soda_lime", "position": [0.4, 1.0345, 0], "rotation_degrees": [0, 0, 0]},
			{"id": "p03", "product_id": "wood_crate", "position": [0, 1.01, -0.5], "rotation_degrees": [0, 0, 0], "counts_for_goal": false},
		],
	}


func _test_lower_height_schema() -> void:
	var catalog := ProductCatalog.load_default()
	var res := LevelLoader.from_dict(_height_dict({"type": "lower_height", "required": 2, "line_y": 1.2}), catalog)
	var lv: LevelDefinition = res["level"]
	_check(res["ok"] and lv.goal_type == "lower_height" and is_equal_approx(lv.goal_line_y, 1.2) and lv.goal_required == 2,
		"lower_height with line_y 1.2 loads (%s)" % str(res["errors"]))
	_check(res["ok"] and lv.counting_item_count() == 2, "the `counts_for_goal: false` support does not count")
	res = LevelLoader.from_dict(_height_dict({"type": "lower_height", "line_y": 1.2}), catalog)
	_check(res["ok"] and (res["level"] as LevelDefinition).goal_required == 2, "lower_height without `required` needs every counting item")
	var cases := {
		"missing line_y": {"type": "lower_height", "required": 2},
		"line_y not a number": {"type": "lower_height", "required": 2, "line_y": "high"},
		"line_y on the table (0.84 <= top + 0.05)": {"type": "lower_height", "required": 2, "line_y": 0.84},
		"line_y above the layout (1.3 >= 1.269)": {"type": "lower_height", "required": 2, "line_y": 1.3},
		"a counting item starts below the rope (crate top 1.22 <= 1.25)": {"type": "lower_height", "required": 1, "line_y": 1.25},
		"line_y on another goal type": {"type": "remove_count", "required": 2, "line_y": 1.2},
	}
	for what: String in cases:
		var d := _height_dict(cases[what])
		if what.begins_with("a counting item"):
			(d["products"][2] as Dictionary)["counts_for_goal"] = true
		res = LevelLoader.from_dict(d, catalog)
		_check(not res["ok"], "load error: %s (%s)" % [what, str(res["errors"])])


func _lowered(g: Gameplay) -> Array:
	var ids: Array = g.height_goal.lowered.keys() if g.height_goal != null else []
	ids.sort()
	return ids


func _test_lower_height_flow() -> void:
	for level_id: int in [HEIGHT_LEVEL, HEIGHT_REMOVAL, HEIGHT_TURN, HEIGHT_SOLVER]:
		_check(LevelLoader.level_exists(level_id), "fixture level %d exists" % level_id)
	if not LevelLoader.level_exists(HEIGHT_LEVEL) or not LevelLoader.level_exists(HEIGHT_REMOVAL):
		return
	var profile := FakeProfile.new()
	# 1. the crate knocked onto the table wins a lower_height goal of one item without leaving the table
	var g := _spawn({"level_id": HEIGHT_LEVEL, "goal_required": 1}, profile)
	_check(await _wait_ready(g) and g.height_goal != null and is_equal_approx(g.height_goal.line_y, 1.35), "fixture %d is READY with the rope at 1.35" % HEIGHT_LEVEL)
	var crate: ProductBody = g.bodies_by_id["p04"]
	_check(HeightGoal.top_of(crate) > 1.35 and g.goal_progress() == 0, "the crate starts above the rope (top %.3f)" % HeightGoal.top_of(crate))
	_check(g.fire_at(SHOT_CRATE), "shot low into the crate")
	await _wait_rest(g)
	_check(g.flow.state == GameFlow.State.VICTORY and g.stars == 3, "lower_height: crate below the rope = %s" % GameFlow.state_name(g.flow.state))
	_check(is_instance_valid(crate) and not g.tracker.is_gone("p04") and g.tracker.removed_count() == 0 and _lowered(g) == ["p04"],
		"the crate is still on the table (top %.3f), scored by the rope, not by the tracker" % (HeightGoal.top_of(crate) if is_instance_valid(crate) else -1.0))
	_check(profile.commits.is_empty(), "a lab level (id >= 9000) commits no reward")
	await _dispose(g)
	# 2. the same shot on the same layout with remove_count: nothing counts
	g = _spawn({"level_id": HEIGHT_REMOVAL, "goal_required": 1}, profile)
	_check(await _wait_ready(g) and g.height_goal == null, "fixture %d (remove_count) has no rope goal" % HEIGHT_REMOVAL)
	g.fire_at(SHOT_CRATE)
	await _wait_rest(g)
	crate = g.bodies_by_id["p04"]
	_check(g.flow.state == GameFlow.State.READY and g.goal_progress() == 0 and is_instance_valid(crate) and HeightGoal.top_of(crate) < 1.33,
		"remove_count: the same crate on the table counts nothing (%s, %d removed, top %.3f)" % [
			GameFlow.state_name(g.flow.state), g.goal_progress(), HeightGoal.top_of(crate) if is_instance_valid(crate) else -1.0])
	await _dispose(g)
	profile.free()


## 3. an item still moving at the verdict does not score; 4. a scored item stays scored.
func _test_lower_height_rest_and_permanence() -> void:
	if not LevelLoader.level_exists(HEIGHT_LEVEL):
		return
	var profile := FakeProfile.new()
	var g := _spawn({"level_id": HEIGHT_LEVEL}, profile)
	if not await _wait_ready(g):
		_check(false, "fixture %d is READY" % HEIGHT_LEVEL)
		await _dispose(g)
		profile.free()
		return
	var seen: Array = []
	g.goal_progress_changed.connect(func(current: int, _required: int) -> void: seen.append(current))
	var parcel: ProductBody = g.bodies_by_id["p06"]
	var up := parcel.global_transform
	# the parcel lies on the table in front (top 1.22), but still slides
	parcel.global_transform = Transform3D(Basis.IDENTITY, Vector3(0.0, 1.01, 0.55))
	parcel.linear_velocity = Vector3(0.5, 0.0, 0.0)
	parcel.angular_velocity = Vector3.ZERO
	g._evaluate_height()
	_check(_lowered(g).is_empty() and g.goal_progress() == 0, "a parcel below the rope that still moves (0.5 m/s) does not score")
	parcel.linear_velocity = Vector3.ZERO
	parcel.angular_velocity = Vector3(0.0, 0.6, 0.0)
	g._evaluate_height()
	_check(_lowered(g).is_empty(), "... nor while it still spins (0.6 rad/s)")
	parcel.angular_velocity = Vector3.ZERO
	g._evaluate_height()
	_check(_lowered(g) == ["p06"] and g.goal_progress() == 1 and seen == [1], "at rest below the rope it scores (progress %d, signals %s)" % [g.goal_progress(), str(seen)])
	# lifted back above the rope: still scored, the counter never goes down
	parcel.global_transform = up
	g._evaluate_height()
	_check(HeightGoal.top_of(parcel) > 1.35 and _lowered(g) == ["p06"] and g.goal_progress() == 1 and seen == [1],
		"lifted back above the rope (top %.3f) it stays scored" % HeightGoal.top_of(parcel))
	# a scored item that later leaves the table is counted once
	g.tracker.notify_removed(parcel)
	_check(g.tracker.removed_count() == 1 and g.goal_progress() == 1, "lowered, then removed: still one item (%d)" % g.goal_progress())
	await _dispose(g)
	profile.free()


## 5. snapshots keep `lowered`; 6. a protected loss still loses; 7. scores survive a table turn.
func _test_lower_height_snapshot_turn_protect() -> void:
	if not LevelLoader.level_exists(HEIGHT_LEVEL) or not LevelLoader.level_exists(HEIGHT_TURN):
		return
	var profile := FakeProfile.new()
	var g := _spawn({"level_id": HEIGHT_LEVEL}, profile)
	if not await _wait_ready(g):
		_check(false, "fixture %d is READY" % HEIGHT_LEVEL)
		await _dispose(g)
		profile.free()
		return
	g.fire_at(SHOT_CRATE)
	await _wait_rest(g)
	_check(g.is_ready_to_shoot() and _lowered(g) == ["p04"] and g.goal_progress() == 1, "shot 1 lowers the crate: 1/3, the level goes on")
	var snap := g.get_snapshot()
	_check(snap.get("lowered", []) == ["p04"], "the snapshot carries lowered = %s" % str(snap.get("lowered", [])))
	var ls := LevelSim.new(self)
	var s := ls.create(HEIGHT_LEVEL, snap)
	await _wait_ready(s.game)
	_check(_lowered(s.game) == ["p04"] and s.game.goal_progress() == 1, "a restored snapshot starts at 1/3 with the crate scored")
	s.shots = [SHOT_COLUMN]
	await ls.run_all([s])
	var branch_won: bool = s.game.flow.state == GameFlow.State.VICTORY
	s.free_sim()
	var solver := Solver.new(self)
	var full: Dictionary = await solver.replay(HEIGHT_LEVEL, [SHOT_CRATE, SHOT_COLUMN])
	_check(branch_won and bool(full["won"]) and int(full["removed"]) == 3,
		"the branch from the snapshot and the full replay both win with shot 2 into the column (%s / %s, %d/3)" % [branch_won, full["won"], full["removed"]])
	await _dispose(g)

	# 6. protected glass lost while the rope goal is reached
	g = _spawn({"level_id": HEIGHT_LEVEL, "goal_required": 1}, profile)
	if await _wait_ready(g):
		var glass: ProductBody = g.protected_bodies()[0]
		g.tracker.notify_removed(glass)
		g.fire_at(SHOT_CRATE)
		await _wait_rest(g)
		_check(g.goal_reached() and g.flow.state == GameFlow.State.DEFEAT,
			"lower_height reached (%d/1) but the protected glass is gone = %s" % [g.goal_progress(), GameFlow.state_name(g.flow.state)])
	await _dispose(g)

	# 7. turntable: the score survives the turn (and the verdict after it)
	g = _spawn({"level_id": HEIGHT_TURN}, profile)
	if await _wait_ready(g):
		g.fire_at(SHOT_CRATE)
		await _wait_rest(g, 2400)
		var crate: ProductBody = g.bodies_by_id["p04"]
		_check(g.is_ready_to_shoot() and g.turntable_steps == 1 and _lowered(g) == ["p04"] and g.goal_progress() == 1,
			"turntable: after the 90-degree turn the crate is still scored (%s, steps %d, %d/3)" % [
				GameFlow.state_name(g.flow.state), g.turntable_steps, g.goal_progress()])
		_check(is_instance_valid(crate) and HeightGoal.top_of(crate) < 1.33, "... and still lies below the rope (top %.3f)" % (HeightGoal.top_of(crate) if is_instance_valid(crate) else -1.0))
		var snap2 := g.get_snapshot()
		var s2 := ls.create(HEIGHT_TURN, snap2)
		await _wait_ready(s2.game)
		_check(s2.game.turntable_steps == 1 and _lowered(s2.game) == ["p04"], "a turntable snapshot keeps the turn and the score")
		s2.free_sim()
	else:
		_check(false, "fixture %d is READY" % HEIGHT_TURN)
	await _dispose(g)
	profile.free()


## The rope: drawn only outside lite mode, a ring round the table, no collision, not on the turning Platform.
func _test_lower_height_rope() -> void:
	if not LevelLoader.level_exists(HEIGHT_TURN):
		return
	var profile := FakeProfile.new()
	var g := _spawn({"level_id": HEIGHT_TURN}, profile)
	_check(g.get_node_or_null("LoadLine") == null, "lite mode draws no rope")
	await _dispose(g)
	g = _packed.instantiate()
	g.options = {"level_id": HEIGHT_TURN, "energy_multiplier": 1.0, "bonus_shots": 0, "profile": profile, "hud": false}
	root.add_child(g)
	var rope := g.get_node_or_null("LoadLine") as MeshInstance3D
	_check(rope != null and rope.mesh is TorusMesh, "the real scene draws the rope (LoadLine, TorusMesh)")
	if rope != null and rope.mesh is TorusMesh:
		var torus := rope.mesh as TorusMesh
		var radius := 0.5 * (torus.inner_radius + torus.outer_radius)
		_check(is_equal_approx(rope.global_position.y, 1.35) and absf(radius - (g.level.platform_radius + 0.04)) < 0.001
			and torus.outer_radius - torus.inner_radius < 0.02, "rope ring at y %.2f, radius %.3f, %.1f cm thick" % [
				rope.global_position.y, radius, (torus.outer_radius - torus.inner_radius) * 100.0])
		_check(rope.get_parent() == g and not g.platform.is_ancestor_of(rope) and rope.find_children("*", "CollisionObject3D").is_empty(),
			"the rope has no collision and does not turn with the Platform")
	await _wait_ready(g)
	_check(g.is_ready_to_shoot(), "fixture %d reaches READY in the real scene" % HEIGHT_TURN)
	await _dispose(g)
	profile.free()


## Solver smoke test: "base instead of the top" in one shot; the base shot lowers both parcels without removing them.
func _test_lower_height_solver() -> void:
	if not LevelLoader.level_exists(HEIGHT_SOLVER):
		return
	var solver := Solver.new(self)
	solver.beam_width = 2
	solver.offsets_per_body = 5
	var res: Dictionary = await solver.solve(HEIGHT_SOLVER, 1)
	_check(bool(res.get("solved", false)) and int(res.get("stars", 0)) == 3 and int(res.get("shots_used", 0)) == 1,
		"solver wins fixture %d (lower_height) in 1 shot (%s, %s sims)" % [HEIGHT_SOLVER, str(res.get("shots", [])), res.get("sims", "?")])
	var base: Dictionary = await solver.replay(HEIGHT_SOLVER, [Vector3(0.0, 1.0, -0.3)])
	_check(bool(base["won"]) and int(base["removed"]) == 2, "a ball into the bottom crate wins (%d/2)" % int(base["removed"]))
	var ls := LevelSim.new(self)
	var s := ls.create(HEIGHT_SOLVER)
	s.shots = [Vector3(0.0, 1.0, -0.3)]
	await ls.run_all([s])
	_check(s.game.tracker.removed_count() == 0 and _lowered(s.game) == ["p03", "p04"], "... with both parcels lowered onto the table, none removed (%s)" % str(_lowered(s.game)))
	s.free_sim()
