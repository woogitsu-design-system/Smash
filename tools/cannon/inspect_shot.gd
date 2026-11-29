extends SceneTree
## Dev render of the real Gameplay scene from a free camera, to inspect how the cannon sits on the deck.
## SS_LEVEL=<n> tools/sandbox.sh cannon render --resolution 540x960 -s res://tools/cannon/inspect_shot.gd -- \
##     <out.png> "<cam x,y,z>" "<target x,y,z>" [fov=40] [frames=40] [aim: rest | "yaw,pitch" degrees]
## "<cam>" = game keeps the gameplay camera and the HUD (target / fov are then ignored).
## SS_CANNON_OFFSET="x,y,z" moves the cannon node for a MOCK of another placement (render only - nothing in
## the game changes; the launch geometry belongs to gameplay, see docs/requests/cannon-to-gameplay.md).
func _vec(s: String) -> Vector3:
	var p := s.split_floats(",")
	return Vector3(p[0], p[1], p[2])


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var scene: Node = load("res://scenes/gameplay/Gameplay.tscn").instantiate()
	root.add_child(scene)
	var frames := int(args[4]) if args.size() > 4 else 40
	for i in frames:
		await process_frame
	var cannon := scene.get_node_or_null("Cannon")
	if cannon != null and args.size() > 5 and args[5] != "rest":
		var a := args[5].split_floats(",")
		var dir := Basis(Vector3.UP, deg_to_rad(a[0])) * (Basis(Vector3.RIGHT, deg_to_rad(a[1])) * Vector3.FORWARD)
		cannon.call("aim_at_direction", dir, true)
	var off := OS.get_environment("SS_CANNON_OFFSET")
	if cannon != null and off != "":
		(cannon as Node3D).global_position += _vec(off)
	if args[1] != "game":
		for c in scene.get_children():      # hide the HUD layer(s)
			if c is CanvasLayer:
				(c as CanvasLayer).visible = false
		var cam := Camera3D.new()
		cam.fov = float(args[3]) if args.size() > 3 else 40.0
		cam.near = 0.05
		root.add_child(cam)
		cam.global_position = _vec(args[1])
		cam.look_at(_vec(args[2]), Vector3.UP)
		cam.current = true
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_viewport().get_texture().get_image().save_png(args[0])
	quit()
