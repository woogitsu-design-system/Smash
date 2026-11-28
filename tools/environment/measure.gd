extends SceneTree
## Draw-call / primitive measurement for a world scene (needs a rendering context):
##   tools/sandbox.sh environment render --resolution 540x960 -s res://tools/environment/measure.gd -- res://scenes/world/boardwalk/BoardwalkPreview.tscn
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var scene: Node = (load(args[0]) as PackedScene).instantiate()
	root.add_child(scene)
	await process_frame
	if scene.find_children("*", "Camera3D", true, false).is_empty():   # world scenes have no camera: add the contract one
		var cam := Camera3D.new()
		cam.fov = 46.0
		cam.far = 1200.0
		root.add_child(cam)
		cam.look_at_from_position(Vector3(0, 2.25, 6.6), Vector3(0, 1.85, 0), Vector3.UP)
		cam.current = true
	for i in 20:
		await process_frame
	await RenderingServer.frame_post_draw
	print("MEASURE %s draw_calls=%d objects=%d primitives=%d" % [args[0],
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	quit(0)
