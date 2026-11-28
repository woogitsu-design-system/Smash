extends SceneTree
## Dev helper: prints the merged world AABB of the visual meshes of a scene (and of each mesh with -v).
##   godot --headless -s res://tools/gameplay/print_aabb.gd -- [-v] res://scenes/cannon/Cannon.tscn
func _initialize() -> void:
	var verbose := false
	for path in OS.get_cmdline_user_args():
		if path == "-v":
			verbose = true
			continue
		var n: Node3D = load(path).instantiate()
		root.add_child(n)
		await process_frame
		var box := AABB()
		var first := true
		for mi: Node in n.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			if m.mesh == null or not m.is_visible_in_tree():
				continue
			var a := m.global_transform * m.get_aabb()
			if verbose:
				print("   %-40s min=%s max=%s" % [n.get_path_to(m), a.position, a.end])
			box = a if first else box.merge(a)
			first = false
		print("%s  min=%s max=%s size=%s" % [path, box.position, box.end, box.size])
		n.queue_free()
	quit(0)
