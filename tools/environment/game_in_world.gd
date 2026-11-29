extends SceneTree
## Dev render: the REAL Gameplay scene (table, tower, cannon, HUD of an existing level) inside ANOTHER world scene,
## e.g. level 1's tower in Candy Works before any level 61+ exists. No level data is touched: the level is loaded as
## usual and its environment node is swapped right after the scene is built.
##   SS_LEVEL=1 tools/sandbox.sh environment render --fixed-fps 60 --resolution 540x960 -s res://tools/environment/game_in_world.gd -- \
##       <world.tscn> <out_prefix> <warmup_frames> [count=1] [step_frames=30]
## Saves <out_prefix>.png (count 1) or <out_prefix>_0.png .. _<count-1>.png (a sequence for motion sheets).
const GAMEPLAY := "res://scenes/gameplay/Gameplay.tscn"

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var game: Node = (load(GAMEPLAY) as PackedScene).instantiate()
	root.add_child(game)
	await process_frame                       # Gameplay._ready (builds the level and its own world) has run by now
	var old := game.get("environment") as Node
	var ws := game.get("water") as Node
	if ws != null:                            # the swapped-in world has no sea (or would need its own WaterService)
		game.set("water", null)
		ws.get_parent().remove_child(ws)
		ws.queue_free()
	if old != null:
		old.get_parent().remove_child(old)
		old.queue_free()
	else:
		push_warning("game_in_world: Gameplay has no `environment` node to replace")
	var world := (load(a[0]) as PackedScene).instantiate() as Node3D
	world.name = "Environment"
	game.add_child(world)
	game.move_child(world, 0)
	game.set("environment", world)
	print("swapped environment -> ", a[0], " (level ", OS.get_environment("SS_LEVEL"), ")")
	var count := int(a[3]) if a.size() > 3 else 1
	var step := int(a[4]) if a.size() > 4 else 30
	for i in int(a[2]):
		await process_frame
	for k in count:
		if k > 0:
			for i in step:
				await process_frame
		await RenderingServer.frame_post_draw
		var out := "%s.png" % a[1] if count == 1 else "%s_%d.png" % [a[1], k]
		root.get_viewport().get_texture().get_image().save_png(out)
		print("saved ", out)
	quit(0)
