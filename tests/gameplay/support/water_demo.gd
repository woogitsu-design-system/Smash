extends SceneTree
## Dev render of the water behaviour (real Gameplay scene, Mobile renderer). After the level is READY it throws
## the first N products off the deck (alternating over the back edge and over the right edge - the same thing a
## strong shot does, but repeatable) and saves a frame sequence.
##   SS_LEVEL=10 tools/sandbox.sh water render --fixed-fps 60 --resolution 360x640 -s res://tests/gameplay/support/water_demo.gd -- \
##       <out_prefix> <f1,f2,...> [count=6] [cam: "game" | "back" | "side"]
## cam "back"/"side" add a close camera at the back / right deck edge (the game camera sees the sea from far away).
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var offsets: PackedStringArray = args[1].split(",")
	var count := int(args[2]) if args.size() > 2 else 6
	var cam_mode := args[3] if args.size() > 3 else "game"
	var g: Node = load("res://scenes/gameplay/Gameplay.tscn").instantiate()
	g.options = {"hud": cam_mode == "game", "goal_required": 999}
	root.add_child(g)
	for i in 400:
		await physics_frame
		if g.is_ready_to_shoot():
			break
	var rect: Rect2 = g.water.deck_rect if g.water != null else Rect2(-9, -7, 12, 15)
	if cam_mode != "game":
		var cam := Camera3D.new()
		cam.fov = 50.0
		root.add_child(cam)
		if cam_mode == "back":
			cam.look_at_from_position(Vector3(2.6, 4.2, rect.position.y + 3.4), Vector3(0.0, -1.1, rect.position.y - 1.6))
		else:
			cam.look_at_from_position(Vector3(rect.end.x - 3.2, 4.2, 3.2), Vector3(rect.end.x + 1.4, -1.1, -0.6))
		cam.make_current()
	var n := 0
	var all: Array = g.bodies.duplicate()
	for k in mini(count, all.size()):
		var b: ProductBody = all[k / 2] if k % 2 == 0 else all[all.size() - 1 - k / 2]   # a mix: bottom + top of the tower
		var to_back := cam_mode == "back" or (cam_mode == "game" and n % 2 == 0)
		var spread := (float(n) - float(count - 1) * 0.5) * 0.55
		var target := Vector3(spread, 0.0, rect.position.y - 1.6) if to_back else Vector3(rect.end.x + 1.4, 0.0, -0.6 + spread)
		var t := 0.9 + 0.12 * n
		var d := target - b.global_position
		b.sleeping = false
		b.linear_velocity = Vector3(d.x / t, (d.y - 0.5) / t + 4.9 * t, d.z / t)   # ballistic arc landing near `target`
		b.angular_velocity = Vector3(2.0, 1.0, 3.0)
		n += 1
	var frame := 0
	for o in offsets:
		while frame < int(o):
			await process_frame
			frame += 1
		await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png("%s_%s.png" % [args[0], o])
	quit()
