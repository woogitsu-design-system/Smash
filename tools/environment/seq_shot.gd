extends SceneTree
## Frame sequence of a scene in ONE Godot run (for looking at background motion).
##   tools/sandbox.sh env render --fixed-fps 10 --resolution 540x960 -s res://tools/environment/seq_shot.gd -- \
##       <scene.tscn> <out_prefix> <warmup_frames> <count> <step_frames> [cam: "game" <top_y> | px py pz tx ty tz fov]
## Saves <out_prefix>_0.png .. _<count-1>.png. With --fixed-fps N one frame = 1/N s of scene and shader time, so
## "--fixed-fps 10 ... 5 6 5" = 6 frames 0.5 s apart (use 60 for the real Gameplay scene: its physics needs it).
## SHOT_HIDE=Dummies hides nodes by name, SHOT_WORLD=<id> picks the gameplay camera tweak, SS_LEVEL=<n> the level.
## tools/environment/contact_sheet.py glues the frames into one sheet.
func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var scene: Node = (load(a[0]) as PackedScene).instantiate()
	root.add_child(scene)
	for hide_name in OS.get_environment("SHOT_HIDE").split(",", false):
		var h := scene.find_child(hide_name, true, false) as Node3D
		if h != null:
			h.visible = false
	await process_frame
	await process_frame
	if a.size() > 5:
		var cam: Camera3D = null
		for c in scene.find_children("*", "Camera3D", true, false):
			cam = c
		if cam != null:
			cam.keep_aspect = Camera3D.KEEP_HEIGHT
			cam.far = 1200.0
			if a[5] == "game":
				var vp := root.get_viewport().get_visible_rect().size
				var world_id := OS.get_environment("SHOT_WORLD") if OS.get_environment("SHOT_WORLD") != "" else "harbor"
				var f: Dictionary = GameCameraRig.compute_framing(vp.x / vp.y, float(a[6]), world_id)
				cam.fov = f["fov"]
				cam.look_at_from_position(f["position"], f["target"], Vector3.UP)
			else:
				cam.fov = float(a[11])
				cam.look_at_from_position(Vector3(float(a[5]), float(a[6]), float(a[7])), Vector3(float(a[8]), float(a[9]), float(a[10])), Vector3.UP)
	for i in int(a[2]):
		await process_frame
	for k in int(a[3]):
		if k > 0:
			for i in int(a[4]):
				await process_frame
		await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png("%s_%d.png" % [a[1], k])
	print("saved %s_0..%d.png" % [a[1], int(a[3]) - 1])
	quit(0)
