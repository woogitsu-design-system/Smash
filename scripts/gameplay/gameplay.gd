class_name Gameplay
extends Node3D
## Root of `scenes/gameplay/Gameplay.tscn`.
## Assembles the arena (world environment, toy table, cannon, VFX pool, HUD, camera,
## the level's products) and wires the gameplay modules together:
##   GameFlow (state machine) · LevelLoader/TowerBuilder · AimController + TrajectoryGuide
##   ProjectileFactory · ProductBody + DestructionService · GoalTracker · StarEvaluator
##   ComboTracker · GameCameraRig.
## Every dependency owned by another agent is optional: missing scenes fall back to
## simple primitives and every foreign API call is guarded.
##
## `options` (set before the node enters the tree; used by tests, tools and captures):
##   level_id:int            override Router.current_level_id
##   lite:bool               physics-only: no scenery, HUD, VFX, audio, slow-motion
##   energy_multiplier:float override Profile.get_energy_multiplier()
##   bonus_shots:int         override Profile.get_bonus_shots()
##   profile:Object          stand-in for the Profile autoload (tests)
##   hud:bool                false = no HUD at all
## Levels may grant special balls for fixed shots (`ball_sequence`, see LevelLoader._read_ball_sequence).
## `lower_height` levels also score items lowered below a rope (HeightGoal, judged at each verdict): progress and
## victory go through goal_progress() / goal_reached(), which equal the GoalTracker's count for every other goal type.

signal level_started(level_id: int)
signal shot_fired(shots_left: int)
signal goal_progress_changed(current: int, required: int)
signal level_resolved(victory: bool, result: Dictionary)
signal turntable_angle_changed(angle_radians: float)
signal pause_changed(paused: bool)

const PLATFORM_SCENE := "res://scenes/platform/Platform.tscn"
const CANNON_SCENE := "res://scenes/cannon/Cannon.tscn"
const VFX_SCENE := "res://scenes/vfx/VFXPool.tscn"
const HUD_SCENE := "res://scenes/ui/HUD.tscn"
const WORLDS_PATH := "res://data/worlds.json"
const DEFAULT_ENVIRONMENT := "res://scenes/world/boardwalk/Boardwalk.tscn"
const BOOSTER_IDS: Array[String] = ["heavy", "burst", "bounce"]
const LOADING_MIN_TIME := 0.35
const LOADING_MAX_TIME := 1.5
const MOTION_LINEAR := 0.12       ## m/s   — above this a body is "still moving"
const MOTION_ANGULAR := 0.35      ## rad/s
const SLOWMO_SCALE := 0.35
const SLOWMO_SECONDS := 0.8
const ROPE_THICKNESS := 0.015     ## lower_height rope: cross-section (m)
const ROPE_GAP := 0.04            ## ... ring radius = platform radius + this

var turntable_steps: int = 0
var _turn_bodies: Dictionary = {}  ## item_id -> pose and motion before the step

var options: Dictionary = {}

# --- modules -------------------------------------------------------------------
var catalog: ProductCatalog
var level: LevelDefinition
var flow: GameFlow
var tracker: GoalTracker
var height_goal: HeightGoal              ## lower_height levels only (null otherwise)
var combo: ComboTracker
var destruction: DestructionService
var water: WaterService                  ## null when the world has no water (alpine, lite sims)
var factory: ProjectileFactory
var aim: AimController
var guide: TrajectoryGuide
var camera_rig: GameCameraRig

# --- scene parts ---------------------------------------------------------------
var environment: Node3D
var platform: Node3D
var cannon: Node3D
var vfx: Node
var hud: Node
var products_root: Node3D
var bodies: Array[ProductBody] = []      ## live products only (destroyed ones are pruned)
var bodies_by_id: Dictionary = {}        ## item_id -> ProductBody (may hold freed instances)
var projectile: Projectile

# --- attempt state -------------------------------------------------------------
var lite: bool = false
var load_failed: bool = false
var total_shots: int = 0
var shots_left: int = 0
var shots_used: int = 0
var attempt_id: String = ""
var result: Dictionary = {}
var stars: int = 0
var selected_booster: String = ""
var energy_multiplier: float = 1.0
var gravity: float = 9.8
var world_info: Dictionary = {}           ## the level's own entry of data/worlds.json ({"id": ...} when it has none)
var world_fallback: Dictionary = {}       ## entry of `fallback_world`, set only while the world's own scene is missing
var _debug_targets: Array[Vector3] = []   ## queued aim points of a scripted multi-shot render (debug_fire)

var _profile: Object
var _router: Object
var _audio: Object
var _settings: Object
var _committed: bool = false
var _last_fire_frame: int = -1
var _slowmo_until_msec: int = 0
var _slowmo_active: bool = false
var _audio_budget: float = 0.0
var _vfx_budget: float = 0.0
var _haptic_cd: float = 0.0
var _dust_cd: float = 0.0
var _last_shot_warned: bool = false
var _uses_fallback_cannon: bool = false
var _physics_was_paused: bool = false


func _ready() -> void:
	lite = bool(options.get("lite", false))
	_profile = options.get("profile", get_node_or_null("/root/Profile"))
	_router = get_node_or_null("/root/Router")
	_audio = null if lite else get_node_or_null("/root/AudioService")
	_settings = get_node_or_null("/root/Settings")
	gravity = float(ProjectSettings.get_setting("physics/3d/default_gravity", 9.8))
	attempt_id = "L%d-%d-%d" % [_resolve_level_id(), Time.get_ticks_usec(), randi()]

	catalog = ProductCatalog.load_default()
	for e in catalog.errors:
		push_warning("products.json: " + e)
	var level_id := _resolve_level_id()
	var res := LevelLoader.load_level(level_id, catalog)
	if not res["ok"]:
		for e: String in res["errors"]:
			push_error("level %d: %s" % [level_id, e])
		load_failed = true
		_build_modules()
		if not lite and _router != null and _router.has_method("go_to_map"):
			_router.call_deferred("go_to_map")
		return
	level = res["level"]
	if options.has("goal_required"):
		# level-design tooling only (tools/gameplay/removal_profile.gd): "how many can N shots remove?"
		level.goal_required = clampi(int(options["goal_required"]), 1, level.counting_item_count())
	world_info = _load_world_info(level.world)
	_resolve_world_fallback()

	_build_modules()
	_build_world()
	_build_products()
	_configure()
	level_started.emit(level.id)


func _resolve_level_id() -> int:
	if options.has("level_id"):
		return int(options["level_id"])
	if OS.is_debug_build() and OS.get_environment("SS_LEVEL") != "":
		return int(OS.get_environment("SS_LEVEL"))   # dev renders: tools/gameplay/render_level.sh
	var r := get_node_or_null("/root/Router")
	if r != null and r.get("current_level_id") != null:
		return int(r.get("current_level_id"))
	return 1


func _load_world_info(world_id: String) -> Dictionary:
	if FileAccess.file_exists(WORLDS_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(WORLDS_PATH))
		if parsed is Dictionary and (parsed as Dictionary).get("worlds", null) is Array:
			for w: Variant in (parsed as Dictionary)["worlds"]:
				if w is Dictionary and str((w as Dictionary).get("id", "")) == world_id:
					return w
	return {"id": world_id}


func _conventional_scene(world_id: String) -> String:
	return "res://scenes/world/%s/%s.tscn" % [world_id, world_id.capitalize().replace(" ", "")]


## A world may be declared (data/worlds.json, level files) before its scene is built. Until
## `environment_scene` (or scenes/world/<id>/<Id>.tscn) exists, the level borrows the whole look -
## scenery, platform skin, music, camera framing - of the entry's `fallback_world`. Without that key the
## old behaviour applies: Boardwalk.tscn and the boardwalk defaults of the platform / audio / camera code.
func _resolve_world_fallback() -> void:
	world_fallback = {}
	var own := str(world_info.get("environment_scene", ""))
	if (own != "" and ResourceLoader.exists(own)) or ResourceLoader.exists(_conventional_scene(level.world)):
		return
	var fb := str(world_info.get("fallback_world", ""))
	if fb != "" and fb != level.world:
		var info := _load_world_info(fb)
		if info.size() > 1:
			world_fallback = info


## Value of a world property that decides the look (falls back as a whole, see above).
func _world_look(key: String, default_value: Variant) -> Variant:
	if not world_fallback.is_empty():
		return world_fallback.get(key, default_value)
	return world_info.get(key, default_value)


## World id used for everything visual (== level.world unless the fallback is active).
func look_world_id() -> String:
	return str(_world_look("id", level.world))


# ------------------------------------------------------------------ assembly ----

func _build_modules() -> void:
	flow = GameFlow.new()
	flow.name = "GameFlow"
	add_child(flow)
	tracker = GoalTracker.new()
	tracker.name = "GoalTracker"
	add_child(tracker)
	combo = ComboTracker.new()
	combo.name = "ComboTracker"
	add_child(combo)
	destruction = DestructionService.new()
	destruction.name = "DestructionService"
	destruction.cosmetic_enabled = not lite
	add_child(destruction)
	factory = ProjectileFactory.new()
	factory.name = "ProjectileFactory"
	factory.with_visuals = not lite
	add_child(factory)
	camera_rig = GameCameraRig.new()
	camera_rig.name = "CameraRig"
	camera_rig.effects_enabled = not lite
	add_child(camera_rig)
	guide = TrajectoryGuide.new()
	guide.name = "TrajectoryGuide"
	var aim_cfg: Dictionary = factory.config.get("aim", {})
	guide.dot_count = int(aim_cfg.get("guide_dots", 12))
	guide.guide_time = float(aim_cfg.get("guide_time", 0.2))
	add_child(guide)
	aim = AimController.new()
	aim.name = "AimController"
	aim.flow = flow
	aim.camera = camera_rig.camera
	aim.gravity = gravity
	aim.configure(factory.config)
	add_child(aim)

	flow.state_changed.connect(_on_state_changed)
	aim.aim_started.connect(_on_aim_started)
	aim.aim_changed.connect(_on_aim_changed)
	aim.aim_cancelled.connect(_on_aim_cancelled)
	aim.fire_requested.connect(_on_fire_requested)
	tracker.progress_changed.connect(_on_progress_changed)
	tracker.item_removed.connect(_on_item_removed)
	tracker.goal_completed.connect(_on_goal_completed)
	tracker.protected_lost.connect(_on_protected_lost)
	combo.combo.connect(_on_combo)
	combo.mega.connect(_on_mega)
	destruction.product_destroyed.connect(_on_product_destroyed)


func _instance_scene(path: String) -> Node:
	if path.is_empty() or not ResourceLoader.exists(path):
		return null
	var packed := load(path) as PackedScene
	if packed == null:
		return null
	return packed.instantiate()


func _build_world() -> void:
	# environment (sun, sky, deck collider, scenery) chosen by the level's world
	if not lite:
		var candidates: Array[String] = []
		if world_info.get("environment_scene", null) != null:
			candidates.append(str(world_info["environment_scene"]))
		candidates.append(_conventional_scene(level.world))
		if world_fallback.get("environment_scene", null) != null:
			candidates.append(str(world_fallback["environment_scene"]))
		candidates.append(DEFAULT_ENVIRONMENT)
		for path in candidates:
			environment = _instance_scene(path) as Node3D
			if environment != null:
				break
	if environment == null:
		environment = FallbackWorld.make_environment(not lite)
	elif not _has_static_body(environment):
		# scenery without its deck collider yet: add ours so nothing falls through
		environment.add_child(FallbackWorld.make_environment(false))
	environment.name = "Environment"
	add_child(environment)
	# sea around the deck (boardwalk / harbor declare `water_y` + `deck_rect`); lite sims have no scenery,
	# so no water - anything that could reach it has already left the table, the verdict is the same
	if not lite and environment.has_meta(&"water_y"):
		var ws := WaterService.new()
		ws.name = "WaterService"
		if ws.configure_from(environment):
			water = ws
			add_child(ws)
			ws.body_removed.connect(_on_water_body_removed)
		else:
			ws.free()

	# toy table
	platform = _instance_scene(PLATFORM_SCENE) as Node3D
	if platform == null:
		platform = FallbackWorld.make_platform(level.platform_radius, level.platform_top_y, not lite)
	platform.name = "Platform"
	add_child(platform)
	platform.global_position = Arena.PLATFORM_CENTER
	var skin_world := str(_world_look("platform_skin", look_world_id()))
	if platform.has_method("set_skin"):
		platform.call("set_skin", skin_world)

	# cannon
	cannon = _instance_scene(CANNON_SCENE) as Node3D
	if cannon == null or not cannon.has_method("aim_at_direction"):
		if cannon != null:
			cannon.free()
		var fc := FallbackCannon.new()
		fc.visuals = not lite
		cannon = fc
		_uses_fallback_cannon = true
	cannon.name = "Cannon"
	add_child(cannon)
	cannon.global_position = Arena.CANNON_BASE
	if cannon.has_method("set_skin"):
		var skin := "default"
		if _profile != null and _profile.has_method("get_equipped_skin"):
			skin = str(_profile.call("get_equipped_skin"))
		if skin == "default" and _world_look("cannon_default_skin", null) != null:
			skin = str(_world_look("cannon_default_skin", "default"))
		cannon.call("set_skin", skin)

	# VFX pool
	if not lite:
		vfx = _instance_scene(VFX_SCENE)
		if vfx != null:
			vfx.name = "VFXPool"
			add_child(vfx)
	destruction.vfx = vfx
	destruction.audio = _audio
	if water != null:
		water.vfx = vfx
		water.audio = _audio
		destruction.water = water

	# HUD
	if not lite and bool(options.get("hud", true)):
		var layer := CanvasLayer.new()
		layer.name = "HUDLayer"
		layer.layer = 10
		add_child(layer)
		hud = _instance_scene(HUD_SCENE)
		if hud == null or not hud.has_method("setup"):
			if hud != null:
				hud.free()
			hud = FallbackHUD.new()
		hud.name = "HUD"
		layer.add_child(hud)
		_connect_hud("pause_pressed", _on_hud_pause)
		_connect_hud("resume_pressed", _on_hud_resume)
		_connect_hud("retry_pressed", _on_hud_retry)
		_connect_hud("next_pressed", _on_hud_next)
		_connect_hud("map_pressed", _on_hud_map)
		_connect_hud("booster_selected", _on_booster_selected)


func _has_static_body(node: Node) -> bool:
	if node is StaticBody3D:
		return true
	for c in node.get_children():
		if _has_static_body(c):
			return true
	return false


func _connect_hud(sig: String, target: Callable) -> void:
	if hud != null and hud.has_signal(sig):
		hud.connect(sig, target)


func _build_products() -> void:
	products_root = Node3D.new()
	products_root.name = "Products"
	add_child(products_root)
	tracker.configure(level)
	if level.goal_type == "lower_height":
		height_goal = HeightGoal.new()
		height_goal.configure(level, MOTION_LINEAR, MOTION_ANGULAR)
		if not lite:
			_build_rope()
	bodies = TowerBuilder.build(level, catalog, products_root, not lite)
	for b in bodies:
		bodies_by_id[b.item_id] = b
		tracker.register(b)
		destruction.warm_up(b.profile)
		b.break_requested.connect(_on_break_requested)
		b.dent_requested.connect(_on_dent_requested)
		if not lite:
			b.impact_reported.connect(_on_impact)


## lower_height: a thin ring of rope round the table at `line_y`. Drawn only: no collision, and not a child of
## the Platform, so it neither turns with the table nor enters the table shapes the physics hash measures.
func _build_rope() -> void:
	var r := level.platform_radius + ROPE_GAP
	var mesh := TorusMesh.new()
	mesh.inner_radius = r - ROPE_THICKNESS * 0.5
	mesh.outer_radius = r + ROPE_THICKNESS * 0.5
	mesh.rings = 96
	mesh.ring_segments = 8
	var pal: Dictionary = world_info.get("palette", world_fallback.get("palette", {}))
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(str(pal.get("path_dark", "#7A4526")))
	mat.roughness = 0.85
	mesh.material = mat
	var rope := MeshInstance3D.new()
	rope.name = "LoadLine"
	rope.mesh = mesh
	rope.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(rope)
	rope.global_position = Vector3(Arena.PLATFORM_CENTER.x, level.goal_line_y, Arena.PLATFORM_CENTER.z)


func _configure() -> void:
	if not lite and platform.has_method("set_turntable"):
		platform.call("set_turntable", level.turn_step_degrees > 0, float(level.turn_step_degrees))
	energy_multiplier = 1.0
	if options.has("energy_multiplier"):
		energy_multiplier = float(options["energy_multiplier"])
	elif _profile != null and _profile.has_method("get_energy_multiplier"):
		energy_multiplier = float(_profile.call("get_energy_multiplier"))
	var bonus := 0
	if options.has("bonus_shots"):
		bonus = int(options["bonus_shots"])
	elif _profile != null and _profile.has_method("get_bonus_shots"):
		bonus = int(_profile.call("get_bonus_shots"))
	total_shots = level.base_shots + maxi(bonus, 0)
	if options.has("base_shots_override"):
		total_shots = maxi(int(options["base_shots_override"]), 1)   # level-design tooling only
	shots_left = total_shots
	shots_used = 0
	aim.speed = factory.launch_speed(energy_multiplier)
	camera_rig.configure(look_world_id(), level.tower_top_y)
	_hud_call("setup", [level.id, level.goal_type, level.goal_required, shots_left])
	_hud_call("set_goal_hint", [level.goal_tags, level.goal_product_ids])
	_hud_call("set_goal_progress", [0, level.goal_required])
	_hud_call("set_shots", [shots_left])
	_hud_call("set_protected_items", [protected_bodies(), camera_rig.camera])
	_refresh_next_ball()
	_refresh_boosters()
	if _audio != null and _audio.has_method("play_music"):
		_audio.call("play_music", str(_world_look("music", look_world_id())))
	_check_cannon_geometry()


## The ball must visibly leave the real muzzle: take the launch geometry (pitch pivot and
## pivot→muzzle distance) from the cannon that is actually in the scene. `data/projectile.json`
## → "launch" mirrors these numbers and is only the fallback when the nodes are missing.
## Runs in lite mode too, so the automated proofs use exactly the geometry the player gets.
func _check_cannon_geometry() -> void:
	if cannon == null:
		return
	var pitch := cannon.get_node_or_null("Base/Yaw/Pitch") as Node3D
	var muzzle := cannon.get_node_or_null("Base/Yaw/Pitch/Barrel/Muzzle") as Node3D
	if pitch == null or muzzle == null:
		return
	var barrel := cannon.get_node_or_null("Base/Yaw/Pitch/Barrel") as Node3D
	var local := muzzle.position if barrel == null else barrel.position + muzzle.position
	var real_pivot := pitch.global_position
	var real_length := absf(local.z)
	if real_length < 0.2 or real_length > 1.5:
		return
	if not _uses_fallback_cannon and (real_pivot.distance_to(aim.pivot) > 0.02 or absf(real_length - aim.barrel_length) > 0.02):
		push_warning("Cannon launch geometry (pivot %s, muzzle %.3f) differs from data/projectile.json (pivot %s, muzzle %.3f); using the cannon's" % [real_pivot, real_length, aim.pivot, aim.barrel_length])
	aim.pivot = real_pivot
	aim.barrel_length = real_length


# ---------------------------------------------------------------- main loop ----

func _physics_process(delta: float) -> void:
	if flow == null or load_failed or flow.paused:
		return
	_audio_budget = minf(_audio_budget + delta * 28.0, 5.0)
	_vfx_budget = minf(_vfx_budget + delta * 14.0, 3.0)
	_haptic_cd = maxf(_haptic_cd - delta, 0.0)
	_dust_cd = maxf(_dust_cd - delta, 0.0)
	match flow.state:
		GameFlow.State.LOADING:
			if flow.state_time >= LOADING_MIN_TIME and (flow.state_time >= LOADING_MAX_TIME or not _tower_moving()):
				flow.transition(GameFlow.State.READY)
		GameFlow.State.SHOT_IN_FLIGHT:
			if _flight_over():
				flow.transition(GameFlow.State.RESOLVING)
		GameFlow.State.RESOLVING:
			if flow.tick_resolving(delta, _relevant_motion(), tracker.is_goal_reached()):
				_verdict()
		GameFlow.State.TURNING:
			_tick_turn()
	_cull_fallen()
	if water != null:
		_scan_water()
	if not _debug_targets.is_empty() and is_ready_to_shoot():   # dev renders only (debug_fire with several targets)
		fire_at(_debug_targets.pop_front())


func _process(_delta: float) -> void:
	if _slowmo_active and Time.get_ticks_msec() >= _slowmo_until_msec:
		_end_slowmo()


func _tower_moving() -> bool:
	for b in bodies:
		if is_instance_valid(b) and not b.sleeping:
			if b.linear_velocity.length_squared() > 0.0016 or b.angular_velocity.length_squared() > 0.01:
				return true
	return false


func _flight_over() -> bool:
	if not is_instance_valid(projectile):
		return true
	if projectile.has_hit:
		return true
	if projectile.age >= float(factory.config.get("max_flight_time", 2.5)):
		return true
	var p := projectile.global_position
	return p.y < Arena.KILL_Y or p.z < -14.0 or absf(p.x) > 14.0


## True while something that can still change the outcome is moving.
func _relevant_motion() -> bool:
	var lin2 := MOTION_LINEAR * MOTION_LINEAR
	var ang2 := MOTION_ANGULAR * MOTION_ANGULAR
	for b in bodies:
		if not is_instance_valid(b) or b.is_destroyed or b.sleeping:
			continue
		if tracker.is_gone(b.item_id):
			continue
		if tracker.is_off_platform(b.global_position):
			continue
		if b.linear_velocity.length_squared() > lin2 or b.angular_velocity.length_squared() > ang2:
			return true
	if is_instance_valid(projectile):
		var p := projectile.global_position
		var d := Vector2(p.x - Arena.PLATFORM_CENTER.x, p.z - Arena.PLATFORM_CENTER.z).length()
		if d < level.platform_radius + 0.35 and p.y > level.platform_top_y - 0.05 and projectile.linear_velocity.length_squared() > 0.36:
			return true
	return false


func _cull_fallen() -> void:
	var i := bodies.size() - 1
	while i >= 0:
		var b := bodies[i]
		if b.is_destroyed:
			bodies.remove_at(i)
		elif b.global_position.y < Arena.KILL_Y - 0.5:
			b.mark_destroyed()
			b.queue_free()
			bodies.remove_at(i)
		i -= 1
	if is_instance_valid(projectile) and projectile.global_position.y < Arena.KILL_Y:
		projectile.queue_free()
		projectile = null


## Products and the ball that reach the sea: WaterService splashes them and takes over (float / sink,
## then frees them). A product in the water is counted as removed at once.
func _scan_water() -> void:
	var wy := water.water_y
	var i := bodies.size() - 1
	while i >= 0:   # index loop: a full water pool finishes its oldest body, which erases it from `bodies`
		if i >= bodies.size():
			i = bodies.size() - 1
			continue
		var b := bodies[i]
		i -= 1
		if b.is_destroyed or b.global_position.y - b.bounding_radius > wy:
			continue
		var size := clampf(0.2 + b.mass * 0.3 + b.bounding_radius * 0.4, 0.2, 1.0)
		if water.try_enter(b, b.bounding_radius, WaterService.material_floats(b.material_name), size, b.visual):
			b.damage_enabled = false
			tracker.notify_removed(b)
	if is_instance_valid(projectile) and projectile.global_position.y - Arena.BALL_RADIUS <= wy:
		water.try_enter(projectile, Arena.BALL_RADIUS, true, 0.4, projectile.get_child(1) as Node3D if projectile.get_child_count() > 1 else null)


func _on_water_body_removed(body: RigidBody3D) -> void:
	if body is ProductBody:
		bodies.erase(body)
	elif body == projectile:
		projectile = null


# --------------------------------------------------------------------- flow ----

func _on_state_changed(_previous: int, current: int) -> void:
	match current:
		GameFlow.State.READY:
			for b in bodies:
				if is_instance_valid(b):
					b.damage_enabled = true
			guide.hide_guide()
			_hud_call("set_aiming", [false])
			if shots_left == 1 and not _last_shot_warned and level.goal_required > goal_progress():
				_last_shot_warned = true
				_hud_call("show_message", ["LAST_SHOT"])
		GameFlow.State.AIMING:
			_hud_call("set_aiming", [true])
		GameFlow.State.SHOT_IN_FLIGHT:
			guide.hide_guide()
			_hud_call("set_aiming", [false])


func _on_aim_started() -> void:
	_play_sfx("cannon_aim_tick")


func _on_aim_changed(sol: Dictionary) -> void:
	if not bool(sol.get("valid", false)):
		guide.hide_guide()
		return
	if cannon != null:
		cannon.call("aim_at_direction", sol["direction"], false)
	guide.show_solution(sol["origin"], sol["velocity"], gravity, sol["target"], float(sol["time"]),
		camera_rig.camera.global_position, bool(sol.get("cancel_armed", false)))


func _on_aim_cancelled() -> void:
	guide.hide_guide()
	if flow.state == GameFlow.State.AIMING:
		flow.transition(GameFlow.State.READY)


## The only place a shot is created. Ammo (and a booster) is spent only after the
## projectile really exists; at most one shot per physics frame / per release.
func _on_fire_requested(sol: Dictionary) -> void:
	if flow.state != GameFlow.State.AIMING or flow.paused:
		return
	var frame := Engine.get_physics_frames()
	if shots_left <= 0 or frame == _last_fire_frame or not bool(sol.get("valid", false)):
		flow.transition(GameFlow.State.READY)
		return
	# Ball for this shot: a ball granted by the level (`ball_sequence`, free, by absolute shot number) wins;
	# otherwise the booster the player selected and owns; otherwise the ordinary ball.
	var variant := "normal"
	var from_booster := false
	var granted := granted_ball_for_next_shot()
	if granted != "":
		variant = granted
	elif selected_booster != "" and factory.has_variant(selected_booster) and _booster_count(selected_booster) > 0:
		variant = selected_booster
		from_booster = true
	_clear_projectile()
	var p := factory.spawn(sol["origin"], sol["velocity"], variant)
	if p == null:
		flow.transition(GameFlow.State.READY)
		return
	projectile = p
	_last_fire_frame = frame
	shots_left -= 1
	shots_used += 1
	if from_booster:
		# only a player's own booster is spent; a granted ball never touches the inventory and leaves the
		# player's selection alone (it is used by the next shot that has no granted ball)
		if _profile != null and _profile.has_method("consume_booster"):
			_profile.call("consume_booster", variant)
		selected_booster = ""
		_refresh_boosters()
	p.first_contact.connect(_on_projectile_first_contact)
	combo.reset()
	flow.transition(GameFlow.State.SHOT_IN_FLIGHT)
	_hud_call("set_shots", [shots_left])
	_refresh_next_ball()
	shot_fired.emit(shots_left)
	if cannon != null:
		cannon.call("aim_at_direction", sol["direction"], true)
		if cannon.has_method("fire"):
			cannon.call("fire")
	if _uses_fallback_cannon:
		_play_sfx("cannon_fire")
	if vfx != null:
		if _uses_fallback_cannon and vfx.has_method("spawn_muzzle"):
			vfx.call("spawn_muzzle", Transform3D(Basis.looking_at(sol["direction"], Vector3.UP), sol["origin"]))
		if vfx.has_method("spawn_trail_attach"):
			vfx.call("spawn_trail_attach", p)
	camera_rig.kick_recoil(1.0)
	_vibrate(25)


func _on_projectile_first_contact(p: Projectile, pos: Vector3, _collider: Object) -> void:
	if not is_instance_valid(p):
		return
	match p.variant:
		"burst":
			_apply_burst(pos, p.variant_value("burst_radius", 1.1), p.variant_value("burst_impulse", 2.5), p.variant_value("burst_lift", 0.3))
			if vfx != null and vfx.has_method("spawn_burst"):
				vfx.call("spawn_burst", pos, p.variant_value("burst_radius", 1.1))
			_play_sfx("burst")
			camera_rig.add_trauma(0.5)
			_vibrate(40)
		"bounce":
			_play_sfx("boing")
		"heavy":
			camera_rig.add_trauma(0.35)
	# The ball's first hit always gets the star flash: light products (cans) report contact impulses far
	# below the `_on_impact` threshold, so without this most shots landed with no impact VFX at all.
	if vfx != null and p.variant != "burst" and vfx.has_method("spawn_impact"):
		vfx.call("spawn_impact", pos, Vector3.BACK, 1.0)
	if not lite and _audio != null and _audio.has_method("play_impact"):
		_audio.call("play_impact", "rubber", p.mass * p.linear_velocity.length(), pos)


## Burst ball: one controlled radial impulse to nearby products (no extra damage).
func _apply_burst(centre: Vector3, radius: float, impulse: float, lift: float) -> void:
	for b in bodies:
		if not is_instance_valid(b) or b.is_destroyed:
			continue
		var d := b.global_position - centre
		var dist := d.length()
		if dist > radius:
			continue
		var falloff := 1.0 - dist / radius
		var dir := d / dist if dist > 0.001 else Vector3.UP
		b.sleeping = false
		b.apply_central_impulse((dir + Vector3.UP * lift) * impulse * falloff)


func _verdict() -> void:
	tracker.final_update()
	_clear_projectile()
	_evaluate_height()
	if tracker.protect_failed:
		_enter_defeat()
	elif goal_reached():
		_enter_victory()
	elif shots_left <= 0:
		_enter_defeat()
	elif level.turn_step_degrees > 0:
		_begin_turn()
	else:
		flow.transition(GameFlow.State.READY)


## Carry the surviving products rigidly as one layout. Absolute starting poses prevent
## drift within a step. Removed products and debris continue simulating independently.
func _begin_turn() -> void:
	_turn_bodies.clear()
	for b in bodies:
		if b.is_destroyed or b.is_queued_for_deletion() or tracker.is_gone(b.item_id):
			continue
		var offset := b.global_position - Arena.PLATFORM_CENTER
		if Vector2(offset.x, offset.z).length() > level.platform_radius:
			continue  # an airborne product beyond the rim keeps its own trajectory
		_turn_bodies[b.item_id] = {"pose": b.global_transform, "linear": b.linear_velocity,
			"angular": b.angular_velocity, "asleep": b.sleeping,
			"layer": b.collision_layer, "mask": b.collision_mask}
		b.damage_enabled = false
		b.freeze = true
		b.collision_layer = 0
		b.collision_mask = 0
	flow.transition(GameFlow.State.TURNING)


func _tick_turn() -> void:
	var t := clampf(flow.state_time / GameFlow.TURN_SECONDS, 0.0, 1.0)
	var angle := deg_to_rad(level.turn_step_degrees) * smoothstep(0.0, 1.0, t)
	var rotation_y := Basis(Vector3.UP, angle)
	for item_id: String in _turn_bodies:
		if not is_instance_valid(bodies_by_id.get(item_id)):
			continue
		var b: ProductBody = bodies_by_id[item_id]
		if b.is_destroyed or b.is_queued_for_deletion() or tracker.is_gone(item_id):
			continue
		var st: Dictionary = _turn_bodies[item_id]
		var pose: Transform3D = st.pose
		var offset := pose.origin - Arena.PLATFORM_CENTER
		b.global_transform = Transform3D(rotation_y * pose.basis, Arena.PLATFORM_CENTER + rotation_y * offset)
		if t >= 1.0:
			b.freeze = false
			b.collision_layer = st.layer
			b.collision_mask = st.mask
			b.linear_velocity = rotation_y * (st.linear as Vector3)
			b.angular_velocity = rotation_y * (st.angular as Vector3)
			b.sleeping = st.asleep
	_set_turn_angle(deg_to_rad(turntable_steps * level.turn_step_degrees) + angle)
	if t >= 1.0:
		turntable_steps += 1
		_turn_bodies.clear()
		# A product beyond the rim may have fallen while the table was turning.
		tracker.final_update()
		_evaluate_height()
		if tracker.protect_failed:
			_enter_defeat()
		elif goal_reached():
			_enter_victory()
		else:
			flow.transition(GameFlow.State.READY)


func _set_turn_angle(angle: float) -> void:
	if not lite and platform.has_method("set_turntable_angle"):
		platform.call("set_turntable_angle", rad_to_deg(angle))
	turntable_angle_changed.emit(angle)


func _enter_victory() -> void:
	if not flow.transition(GameFlow.State.VICTORY):
		return
	stars = StarEvaluator.evaluate(true, shots_used, level.three_star_max_shots, level.two_star_max_shots)
	result = _commit_reward()
	level_resolved.emit(true, result)
	_play_sfx("victory")
	_vibrate(60)
	if vfx != null and vfx.has_method("spawn_celebration"):
		vfx.call("spawn_celebration", Arena.PLATFORM_CENTER + Vector3(0.0, level.platform_top_y + 1.4, 0.0))
	if hud != null:
		# let the slow-motion collapse play out before the panel covers it (real time)
		var t := get_tree().create_timer(0.75, true, false, true)
		t.timeout.connect(_show_victory_panel)


func _show_victory_panel() -> void:
	_end_slowmo()
	_hud_call("show_victory", [result])


## Exactly one reward transaction per attempt (idempotent attempt id on the Profile side too).
func _commit_reward() -> Dictionary:
	if _committed:
		return result
	_committed = true
	var r: Dictionary = {}
	# lab / fixture levels (ids >= 9000) are never part of the player's progress
	if _profile != null and _profile.has_method("commit_level_result") and not LevelLoader.is_lab_id(level.id):
		var v: Variant = _profile.call("commit_level_result", attempt_id, level.id, stars, shots_used)
		if v is Dictionary:
			r = v
	if not r.has("level_id"):
		r["level_id"] = level.id
	if not r.has("stars"):
		r["stars"] = stars
	if not r.has("shots_used"):
		r["shots_used"] = shots_used
	return r


func _enter_defeat() -> void:
	if not flow.transition(GameFlow.State.DEFEAT):
		return
	result = {"level_id": level.id, "stars": 0, "shots_used": shots_used}
	level_resolved.emit(false, result)
	_play_sfx("defeat")
	_end_slowmo()
	_hud_call("show_defeat", [level.id, goal_progress(), level.goal_required])


func _clear_projectile() -> void:
	if is_instance_valid(projectile):
		projectile.queue_free()
	projectile = null


# ------------------------------------------------------- goals, combo, juice ----

## Goal progress shown to the player: the GoalTracker's count, plus (lower_height) the items lowered below the rope.
func goal_progress() -> int:
	if height_goal != null:
		return height_goal.progress(tracker)
	return tracker.removed_count()


func goal_reached() -> bool:
	if height_goal != null:
		return goal_progress() >= level.goal_required
	return tracker.is_goal_reached()


## lower_height: judge the rope once everything has settled (verdict, end of a table turn).
func _evaluate_height() -> void:
	if height_goal == null:
		return
	var before := goal_progress()
	height_goal.evaluate(bodies, tracker)
	if goal_progress() != before:
		_on_progress_changed(goal_progress(), level.goal_required)


func _on_progress_changed(_current: int, required: int) -> void:
	var current := goal_progress()
	_hud_call("set_goal_progress", [current, required])
	goal_progress_changed.emit(current, required)


func _on_item_removed(_item_id: String, world_position: Vector3, _destroyed: bool) -> void:
	if flow.state == GameFlow.State.SHOT_IN_FLIGHT or flow.state == GameFlow.State.RESOLVING:
		combo.add_removal(world_position)


func _on_combo(count: int, world_position: Vector3) -> void:
	if hud == null:
		return
	var cam := camera_rig.camera
	var p := world_position
	p.y = maxf(p.y, 0.4)
	var screen := cam.unproject_position(p) if not cam.is_position_behind(p) else get_viewport().get_visible_rect().size * 0.5
	_hud_call("show_combo", [count, screen])
	_play_sfx("combo")


func _on_mega(_count: int) -> void:
	_hud_call("show_message", ["MEGA_SMASH"])
	_play_sfx("mega_smash")
	camera_rig.add_trauma(0.45)
	_vibrate(45)


## Live products that must stay on the table (`"protected": true` in the level file).
func protected_bodies() -> Array:
	var out: Array = []
	for b in bodies:
		if is_instance_valid(b) and b.is_protected:
			out.append(b)
	return out


## A protected item left the table: the level is lost at the next verdict (`_verdict`); tell the player now.
func _on_protected_lost(item_id: String) -> void:
	_hud_call("show_protected_lost", [item_id])
	_play_ui("error")
	_vibrate(80)


func _on_goal_completed() -> void:
	if lite:
		return
	if flow.state == GameFlow.State.SHOT_IN_FLIGHT or flow.state == GameFlow.State.RESOLVING:
		_start_slowmo()
		camera_rig.nudge(1.1)


func _start_slowmo() -> void:
	if _slowmo_active:
		return
	_slowmo_active = true
	_slowmo_until_msec = Time.get_ticks_msec() + int(SLOWMO_SECONDS * 1000.0)
	Engine.time_scale = SLOWMO_SCALE
	_play_sfx("slowmo")


func _end_slowmo() -> void:
	if _slowmo_active:
		_slowmo_active = false
		Engine.time_scale = 1.0


func _on_break_requested(body: ProductBody, _impulse: float, position: Vector3) -> void:
	if is_instance_valid(body):
		destruction.shatter(body, position)
		camera_rig.add_trauma(0.18)


func _on_dent_requested(body: ProductBody, impulse: float, position: Vector3) -> void:
	if is_instance_valid(body):
		destruction.dent(body, position, impulse)


func _on_product_destroyed(body: ProductBody, _position: Vector3) -> void:
	tracker.notify_destroyed(body)
	bodies.erase(body)


func _on_impact(body: ProductBody, impulse: float, position: Vector3, normal: Vector3) -> void:
	if _audio != null and _audio_budget >= 1.0 and _audio.has_method("play_impact"):
		_audio_budget -= 1.0
		_audio.call("play_impact", body.material_name, impulse, position)
	if vfx != null:
		if impulse > 1.2 and _vfx_budget >= 1.0 and vfx.has_method("spawn_impact"):
			_vfx_budget -= 1.0
			vfx.call("spawn_impact", position, normal, clampf(impulse / 6.0, 0.15, 1.0))
		if position.y < 0.12 and impulse > 0.8 and _dust_cd <= 0.0 and vfx.has_method("spawn_dust"):
			_dust_cd = 0.12
			vfx.call("spawn_dust", position)
	if impulse > 3.5:
		camera_rig.add_trauma(clampf(impulse / 30.0, 0.05, 0.25))
		if _haptic_cd <= 0.0:
			_haptic_cd = 0.3
			_vibrate(18)


# ------------------------------------------------------------------ boosters ----

## Special ball the level grants for the next shot ("" = none). Shot numbers are absolute, so the
## answer only depends on `shots_used` (which snapshots carry - the solver gets it for free).
func granted_ball_for_next_shot() -> String:
	if level == null or shots_left <= 0:
		return ""
	var v := level.granted_ball(shots_used + 1)
	return v if v != "" and factory != null and factory.has_variant(v) else ""


## HUD (optional method): `set_next_ball(variant: String, granted: bool)` - the ammo pill shows the ball the
## level loads for the next shot. Not called with the player's own booster choice (the booster button shows it).
func _refresh_next_ball() -> void:
	var v := granted_ball_for_next_shot()
	_hud_call("set_next_ball", [v if v != "" else "normal", v != ""])


func _booster_count(id: String) -> int:
	if _profile != null and _profile.has_method("get_booster_count"):
		return int(_profile.call("get_booster_count", id))
	return 0


func _refresh_boosters() -> void:
	if hud == null or not hud.has_method("set_boosters"):
		return
	var counts := {}
	for id in BOOSTER_IDS:
		counts[id] = _booster_count(id)
	if selected_booster != "" and int(counts.get(selected_booster, 0)) <= 0:
		selected_booster = ""
	hud.call("set_boosters", counts, selected_booster)


func _on_booster_selected(id: String) -> void:
	if flow.is_terminal() or flow.state == GameFlow.State.TURNING:
		return
	if id == "" or (BOOSTER_IDS.has(id) and _booster_count(id) > 0):
		selected_booster = id
		if id != "":
			_play_sfx("booster_select")
	_refresh_boosters()


# ------------------------------------------------------------- pause / HUD ----

func set_paused(p: bool) -> void:
	if flow == null or flow.is_terminal() or flow.paused == p:
		return
	if p:
		aim.cancel_aim()
		_end_slowmo()
	flow.set_paused(p)
	PhysicsServer3D.set_active(not p)
	_physics_was_paused = p
	# the physics server is stopped: the water / debris timers (float time, fade-out) must stop with it
	destruction.set_physics_process(not p)
	if water != null:
		water.set_physics_process(not p)
	aim.input_enabled = not p
	_hud_call("show_pause", [p])
	if _audio != null and _audio.has_method("set_paused"):
		_audio.call("set_paused", p)
	pause_changed.emit(p)


func is_paused() -> bool:
	return flow != null and flow.paused


func _on_hud_pause() -> void:
	_play_ui("pause")
	set_paused(true)


func _on_hud_resume() -> void:
	set_paused(false)


func _leave_cleanup() -> void:
	_end_slowmo()
	if _physics_was_paused:
		PhysicsServer3D.set_active(true)
		_physics_was_paused = false
	if get_tree() != null and get_tree().paused:
		get_tree().paused = false


func _on_hud_retry() -> void:
	_leave_cleanup()
	if _router != null and _router.has_method("reload_level"):
		_router.call("reload_level")
	else:
		get_tree().reload_current_scene()


func _on_hud_next() -> void:
	_leave_cleanup()
	var next_id := level.id + 1
	if _router == null:
		return
	if not LevelLoader.is_lab_id(next_id) and LevelLoader.level_exists(next_id) and _router.has_method("play_level"):
		_router.call("play_level", next_id)
	elif _router.has_method("go_to_map"):
		_router.call("go_to_map")


func _on_hud_map() -> void:
	_leave_cleanup()
	if _router != null and _router.has_method("go_to_map"):
		_router.call("go_to_map")


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_APPLICATION_PAUSED:
			_auto_pause()
		NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT:
			if OS.has_feature("mobile"):
				_auto_pause()
		NOTIFICATION_WM_GO_BACK_REQUEST:
			handle_back()
		NOTIFICATION_PREDELETE:
			pass


func _auto_pause() -> void:
	if lite or flow == null or load_failed or flow.is_terminal():
		return
	if flow.state == GameFlow.State.LOADING:
		return
	set_paused(true)


## Android back button: playing -> pause, paused -> resume, result screen -> map.
func handle_back() -> void:
	if lite or flow == null:
		return
	if flow.is_terminal():
		_on_hud_map()
	elif flow.paused:
		set_paused(false)
	elif flow.state != GameFlow.State.LOADING:
		set_paused(true)


func _exit_tree() -> void:
	_end_slowmo()
	if _physics_was_paused:
		PhysicsServer3D.set_active(true)
		_physics_was_paused = false


func _hud_call(method: String, args: Array) -> void:
	if hud != null and hud.has_method(method):
		hud.callv(method, args)


func _play_sfx(id: String) -> void:
	if _audio != null and _audio.has_method("play_sfx"):
		_audio.call("play_sfx", id)


func _play_ui(id: String) -> void:
	if _audio != null and _audio.has_method("play_ui"):
		_audio.call("play_ui", id)


func _vibrate(ms: int) -> void:
	if not lite and _settings != null and _settings.has_method("vibrate"):
		_settings.call("vibrate", ms)


# ------------------------------------------------- test / tool / capture API ----

func is_ready_to_shoot() -> bool:
	return flow != null and flow.state == GameFlow.State.READY and not flow.paused


func is_finished() -> bool:
	return flow != null and flow.is_terminal()


## Fire at a world-space target through the normal pipeline (aim solve -> spawn -> ammo).
## Returns true when a projectile was created.
func fire_at(target: Vector3, booster: String = "") -> bool:
	if not is_ready_to_shoot():
		return false
	if booster != "":
		selected_booster = booster
	if not flow.transition(GameFlow.State.AIMING):
		return false
	var sol := aim.solve_for_target(target)
	var before := shots_used
	_on_fire_requested(sol)
	if shots_used == before and flow.state == GameFlow.State.AIMING:
		flow.transition(GameFlow.State.READY)
	return shots_used > before


## Scripted shot for screenshots (`SHOT_CALL=debug_fire`): aims at the middle of the tower.
## `SS_TARGET="x,y,z"` picks the aim point; `"x,y,z;x,y,z;..."` fires a sequence, each next shot as soon as
## the previous one has resolved (the same rule the headless solver uses).
func debug_fire() -> void:
	var env := OS.get_environment("SS_TARGET")   # dev renders
	if env != "":
		_debug_targets.clear()
		for part in env.split(";", false):
			var p := part.split_floats(",")
			if p.size() == 3:
				_debug_targets.append(Vector3(p[0], p[1], p[2]))
		if not _debug_targets.is_empty():
			fire_at(_debug_targets.pop_front())
			return
	var y := level.platform_top_y + (level.tower_top_y - level.platform_top_y) * 0.35 if level != null else 1.6
	fire_at(Vector3(0.12, y, 0.0))


## Scripted aim pose for screenshots (`SHOT_CALL=debug_aim`): shows the guide without firing.
func debug_aim() -> void:
	if not is_ready_to_shoot() or not flow.transition(GameFlow.State.AIMING):
		return
	var y := level.platform_top_y + (level.tower_top_y - level.platform_top_y) * 0.55
	var sol := aim.solve_for_target(Vector3(-0.2, y, 0.2))
	sol["cancel_armed"] = false
	_on_aim_changed(sol)
	if cannon != null:
		cannon.call("aim_at_direction", sol["direction"], true)


## Poses of everything at rest — lets the solver branch from a settled state.
func get_snapshot() -> Dictionary:
	var items := {}
	for b in bodies:
		if is_instance_valid(b) and not b.is_destroyed:
			items[b.item_id] = {"t": b.global_transform, "damaged": b.is_damaged}
			if level.turn_step_degrees > 0:
				items[b.item_id].merge({"linear": b.linear_velocity, "angular": b.angular_velocity, "asleep": b.sleeping})
	return {
		"turntable_steps": turntable_steps,
		"items": items,
		"removed": tracker.removed_ids().duplicate(),
		"gone": tracker._gone.keys(),
		"protect_failed": tracker.protect_failed,
		"lowered": height_goal.lowered.keys() if height_goal != null else [],
		"shots_left": shots_left,
		"shots_used": shots_used,
	}


func apply_snapshot(snap: Dictionary) -> void:
	var items: Dictionary = snap["items"]
	for b: ProductBody in bodies.duplicate():
		if not items.has(b.item_id):
			bodies.erase(b)
			b.mark_destroyed()
			b.collision_layer = 0
			b.collision_mask = 0
			b.queue_free()
			continue
		var st: Dictionary = items[b.item_id]
		b.global_transform = st["t"]
		b.linear_velocity = st.get("linear", Vector3.ZERO)
		b.angular_velocity = st.get("angular", Vector3.ZERO)
		if st.has("asleep"):
			b.sleeping = st.asleep
		if bool(st["damaged"]) and not b.is_damaged:
			b.apply_dent()
		b.reset_physics_interpolation()
	for id: String in snap["gone"]:
		tracker._gone[id] = true
	for id: String in snap["removed"]:
		tracker._removed[id] = true
	tracker.protect_failed = bool(snap.get("protect_failed", false))
	if height_goal != null:
		for id: String in snap.get("lowered", []):
			height_goal.lowered[id] = true
	tracker.completed = tracker.is_goal_reached()
	shots_left = int(snap["shots_left"])
	shots_used = int(snap["shots_used"])
	turntable_steps = int(snap.get("turntable_steps", 0))
	if level.turn_step_degrees > 0:
		_set_turn_angle(deg_to_rad(turntable_steps * level.turn_step_degrees))
		# The solver captured READY. Running the initial settle again would advance the
		# saved velocities in the branch while the original is already allowed to fire.
		if flow.state == GameFlow.State.LOADING:
			flow.transition(GameFlow.State.READY)
	_hud_call("set_shots", [shots_left])
	_hud_call("set_goal_progress", [goal_progress(), tracker.required])
	_refresh_next_ball()
