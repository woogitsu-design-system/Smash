extends SceneTree
## Render a scene and save a PNG.
## godot --path . --rendering-driver vulkan --resolution 540x960 -s res://tools/shot.gd -- <scene.tscn> <out.png> [frames]
## Optional env: SHOT_CALL=<method> calls scene.<method>() after load (e.g. to trigger a shot);
##               SHOT_EXTRA=<n>,<out2.png> saves a second capture n frames later.
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var scene: Node = load(args[0]).instantiate()
	root.add_child(scene)
	var frames := int(args[2]) if args.size() > 2 else 90
	var call := OS.get_environment("SHOT_CALL")
	for i in frames:
		await process_frame
	if call != "" and scene.has_method(call):
		scene.call(call)
	await RenderingServer.frame_post_draw
	root.get_viewport().get_texture().get_image().save_png(args[1])
	var extra := OS.get_environment("SHOT_EXTRA")
	if extra != "":
		var parts := extra.split(",")
		for i in int(parts[0]):
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png(parts[1])
	quit()
