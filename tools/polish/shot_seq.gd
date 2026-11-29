extends SceneTree
## Like tools/shot.gd, but saves several frames after SHOT_CALL so a one-shot VFX can be picked.
## godot ... --fixed-fps 60 -s res://tools/polish/shot_seq.gd -- <scene.tscn> <out_prefix> <warmup_frames> <f1,f2,...>
## Saves <out_prefix>_<f>.png for every listed frame offset (counted from the SHOT_CALL).
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var scene: Node = load(args[0]).instantiate()
	root.add_child(scene)
	var warmup := int(args[2])
	var offsets: PackedStringArray = args[3].split(",")
	var call := OS.get_environment("SHOT_CALL")
	for i in warmup:
		await process_frame
	if call != "" and scene.has_method(call):
		scene.call(call)
	var frame := 0
	for o in offsets:
		while frame < int(o):
			await process_frame
			frame += 1
		await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png("%s_%s.png" % [args[1], o])
	quit()
