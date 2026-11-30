extends SceneTree
## Dev render: the REAL Gameplay scene of an existing level, moved into ANOTHER world (scene + platform skin +
## camera framing), e.g. level 1's tower on the Candy Works table before any level 61+ exists. No level data is
## touched. Same idea as tools/environment/game_in_world.gd, plus the toy table's skin and the camera world.
##   SS_LEVEL=1 tools/sandbox.sh skin render --fixed-fps 60 --resolution 540x960 -s res://tools/cannon/world_skin_shot.gd -- \
##       <world_id> <world.tscn> <out.png> [warmup_frames=120]
const GAMEPLAY := "res://scenes/gameplay/Gameplay.tscn"

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var game: Node = (load(GAMEPLAY) as PackedScene).instantiate()
	root.add_child(game)
	await process_frame
	var ws := game.get("water") as Node
	if ws != null:
		game.set("water", null)
		ws.get_parent().remove_child(ws)
		ws.queue_free()
	var old := game.get("environment") as Node
	if old != null:
		old.get_parent().remove_child(old)
		old.queue_free()
	var world := (load(a[1]) as PackedScene).instantiate() as Node3D
	world.name = "Environment"
	game.add_child(world)
	game.move_child(world, 0)
	game.set("environment", world)
	var platform := game.get("platform") as Node
	platform.call("set_skin", a[0])
	var rig := game.get("camera_rig") as Node
	if rig != null and rig.has_method("configure"):
		rig.call("configure", a[0], float(rig.get("tower_top_y")))
	print("world ", a[0], " skin=", platform.call("get_skin"), " level ", OS.get_environment("SS_LEVEL"))
	for i in (int(a[3]) if a.size() > 3 else 120):
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_viewport().get_texture().get_image().save_png(a[2])
	print("saved ", a[2])
	quit(0)
