extends RefCounted
## Test/tool support: runs lite (physics-only) Gameplay instances, each inside its own
## SubViewport with a private World3D (= private Jolt space), so that
##  * every simulation starts from an identical, fresh physics world (reproducible),
##  * many candidate shots can be simulated in parallel in one process.
## The simulated game is the real Gameplay scene with `options.lite = true`.

const GAMEPLAY_SCENE := "res://scenes/gameplay/Gameplay.tscn"

var tree: SceneTree
var packed: PackedScene


func _init(p_tree: SceneTree) -> void:
	tree = p_tree
	packed = load(GAMEPLAY_SCENE)


class Sim extends RefCounted:
	var viewport: SubViewport
	var game: Node          ## Gameplay
	var shots: Array = []   ## queued targets (Vector3)
	var fired: int = 0
	var done: bool = false
	var tag: Variant = null
	var ticks: int = 0

	func free_sim() -> void:
		if is_instance_valid(viewport):
			viewport.queue_free()
		viewport = null
		game = null


## Create a simulation of `level_id`. `snapshot` (optional) restores a settled state.
func create(level_id: int, snapshot: Dictionary = {}, extra_options: Dictionary = {}) -> Sim:
	var s := Sim.new()
	s.viewport = SubViewport.new()
	s.viewport.own_world_3d = true
	s.viewport.size = Vector2i(540, 960)
	s.viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	s.game = packed.instantiate()
	var opts := {"level_id": level_id, "lite": true, "energy_multiplier": 1.0, "bonus_shots": 0, "profile": null}
	for k: String in extra_options:
		opts[k] = extra_options[k]
	s.game.options = opts
	s.viewport.add_child(s.game)
	tree.root.add_child(s.viewport)
	if not snapshot.is_empty() and not s.game.load_failed:
		s.game.apply_snapshot(snapshot)
	return s


## Advance all sims until each one fired its queued shots and came to rest
## (READY with no shots queued, or a terminal state). Returns when all are done.
func run_all(sims: Array, max_ticks: int = 6000) -> void:
	var pending := sims.size()
	for s: Sim in sims:
		s.done = false
		s.ticks = 0
	while pending > 0:
		await tree.physics_frame
		pending = 0
		for s: Sim in sims:
			if s.done:
				continue
			s.ticks += 1
			var g := s.game
			if g.load_failed or g.is_finished() or s.ticks > max_ticks:
				s.done = true
				continue
			if g.is_ready_to_shoot():
				if s.fired < s.shots.size():
					var shot: Variant = s.shots[s.fired]
					s.fired += 1
					if not g.fire_at(shot as Vector3):
						s.done = true
						continue
				else:
					s.done = true
					continue
			pending += 1


## Wait `ticks` physics frames.
func wait_ticks(ticks: int) -> void:
	for i in ticks:
		await tree.physics_frame
