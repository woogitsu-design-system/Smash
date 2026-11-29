extends SceneTree
## Dev review of the break / splash VFX in the REAL Gameplay scene (game camera, HUD on).
## Triggers the real code path (DestructionService.shatter / dent, VFXPool.spawn_splash) on a product of the
## level and saves a frame sequence. Driven by tools/cannon/vfx_review.sh (which builds the contact sheet).
##   godot --fixed-fps 60 --resolution 540x960 -s res://tools/cannon/vfx_review.gd -- <out_prefix> <f1,f2,...> <what>
## <what>:  break:<material>[:<product_id>]   shatter the topmost product of that material
##          crack                             first-hit stage of the topmost wooden crate (dent)
##          crackbreak                        crack at frame 0, break 24 frames later (the 2-hit crate)
##          splash:<size 0..1>[:<x>]          VFXPool.spawn_splash on the water behind the deck (SS_CAM=close: close camera)
##          fx:<material>:<#rrggbb>           bare VFXPool.spawn_break above the tower (no debris pieces)
## Prints "VFXPOS <x> <y>" (screen pixels of the effect) for the cropper.
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var offsets: PackedStringArray = args[1].split(",")
	var what: PackedStringArray = args[2].split(":")
	var g: Node = load("res://scenes/gameplay/Gameplay.tscn").instantiate()
	g.options = {"goal_required": 999}
	root.add_child(g)
	for i in 500:
		await physics_frame
		if g.is_ready_to_shoot():
			break
	for i in 20:
		await process_frame
	var cam: Camera3D = g.camera_rig.camera
	var pos := Vector3.ZERO
	var later: Callable
	match what[0]:
		"break", "crack", "crackbreak":
			var mat := what[1] if what.size() > 1 and what[0] == "break" else "wood"
			var want := what[2] if what.size() > 2 else ""
			var best: ProductBody = null
			for b: ProductBody in g.bodies:
				if b.material_name != mat or (want != "" and b.product_id != want):
					continue
				if best == null or b.global_position.y > best.global_position.y:
					best = b
			if best == null:
				push_error("no product of material %s %s in this level" % [mat, want])
				quit(1)
				return
			pos = best.global_position
			print("VFXBODY ", best.product_id, " ", pos)
			if what[0] == "break":
				g.destruction.shatter(best, pos)
			else:
				g.destruction.dent(best, pos + Vector3(0.0, 0.0, best.bounding_radius * 0.6), 4.0)
				# until DestructionService.dent() calls it itself (docs/requests/cannon-to-gameplay-vfx.md)
				if g.vfx.has_method("spawn_crack") and not FileAccess.get_file_as_string("res://scripts/gameplay/destruction_service.gd").contains("spawn_crack"):
					g.vfx.call("spawn_crack", best.material_name, pos + Vector3(0.0, 0.0, best.bounding_radius * 0.6), best.tint)
				if what[0] == "crackbreak":
					later = func() -> void:
						if is_instance_valid(best):
							g.destruction.shatter(best, best.global_position)
		"splash":
			var rect: Rect2 = g.water.deck_rect if g.water != null else Rect2(-9, -7, 12, 15)
			var wy: float = g.water.water_y if g.water != null else 0.0
			var sx := float(what[2]) if what.size() > 2 else 2.0
			pos = Vector3(sx, wy, rect.position.y - 2.0)   # behind the deck: the only water the game camera sees
			if OS.get_environment("SS_CAM") == "close":     # close camera at the back edge (as water_demo.gd "back")
				for c in g.get_children():
					if c is CanvasLayer:
						(c as CanvasLayer).visible = false
				cam = Camera3D.new()
				cam.fov = 50.0
				root.add_child(cam)
				cam.look_at_from_position(Vector3(sx + 2.0, 4.2, rect.position.y + 3.4), pos + Vector3(0.0, 0.3, 0.0))
				cam.make_current()
				await process_frame
			g.vfx.call("spawn_splash", pos, float(what[1]))
		"fx":
			pos = Vector3(0.0, g.level.tower_top_y + 0.45, 0.0)
			g.vfx.call("spawn_break", what[1], pos, Color(what[2]) if what.size() > 2 else Color.WHITE)
	var sp := cam.unproject_position(pos)
	print("VFXPOS %d %d" % [int(sp.x), int(sp.y)])
	var frame := 0
	for o in offsets:
		while frame < int(o):
			await process_frame
			frame += 1
			if frame == 24 and later.is_valid():
				later.call()
		await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png("%s_%s.png" % [args[0], o])
	quit()
