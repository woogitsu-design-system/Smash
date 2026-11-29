extends SceneTree
## Screenshot of a world (or its Preview scene) from an arbitrary camera - for inspecting props up close.
##   tools/sandbox.sh environment render --resolution 540x960 -s res://tools/environment/shot_cam.gd -- \
##       <scene.tscn> <out.png> <frames> <px> <py> <pz> <tx> <ty> <tz> <fov> [more: out2 px py pz tx ty tz fov ...]
## Use the *Preview* scene (a camera created at runtime in a bare world scene renders with a wrong aspect under Xvfb);
## SHOT_HIDE=Dummies hides the dummy table/tower/cannon. SHOT_DEBUG=1 prints the camera state.
## Special camera name "game": the gameplay rig's framing (scripts/gameplay/camera_rig.gd) for the current aspect
## (SHOT_WORLD=alpine picks that world's camera tweak, default harbor).
func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var scene: Node = (load(a[0]) as PackedScene).instantiate()
	root.add_child(scene)
	for hide_name in OS.get_environment("SHOT_HIDE").split(",", false):   # e.g. SHOT_HIDE=Dummies -> the bare world
		var h := scene.find_child(hide_name, true, false) as Node3D
		if h != null:
			h.visible = false
	var cam: Camera3D = null
	for c in scene.find_children("*", "Camera3D", true, false):
		cam = c
	if cam == null:
		cam = Camera3D.new()
		root.add_child(cam)
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.near = 0.1
	cam.far = 1200.0
	cam.current = true
	var i := 1
	var frames := int(a[2])
	await process_frame   # the viewport has no size before the first frame (NaN aspect -> NaN camera)
	await process_frame
	while i < a.size():
		var out := a[i]
		var off := 2 if i == 1 else 1
		if a[i + off] == "game":
			var vp := root.get_viewport().get_visible_rect().size
			var top_y := float(a[i + off + 1])
			var world_id := OS.get_environment("SHOT_WORLD") if OS.get_environment("SHOT_WORLD") != "" else "harbor"
			var f: Dictionary = GameCameraRig.compute_framing(vp.x / vp.y, top_y, world_id)
			cam.fov = f["fov"]
			cam.look_at_from_position(f["position"], f["target"], Vector3.UP)
			i += off + 2
		else:
			var p := Vector3(float(a[i + off]), float(a[i + off + 1]), float(a[i + off + 2]))
			var t := Vector3(float(a[i + off + 3]), float(a[i + off + 4]), float(a[i + off + 5]))
			cam.fov = float(a[i + off + 6])
			cam.look_at_from_position(p, t, Vector3.UP)
			i += off + 7
		for k in frames:
			await process_frame
		if OS.get_environment("SHOT_DEBUG") != "":
			print("cam fov=", cam.fov, " pos=", cam.global_position, " current=", root.get_viewport().get_camera_3d() == cam, " size=", root.get_viewport().get_visible_rect().size, " keep=", cam.keep_aspect)
		await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png(out)
		print("saved ", out)
	quit(0)
