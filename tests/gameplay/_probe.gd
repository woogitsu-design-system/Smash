extends SceneTree
func _initialize() -> void:
	var g: Node = load("res://scenes/gameplay/Gameplay.tscn").instantiate()
	g.options = {"level_id": 1, "lite": true}
	root.add_child(g)
	for i in 240:
		await physics_frame
		if i % 30 == 0:
			print(i, " state=", GameFlow.state_name(g.flow.state))
	for b in g.bodies:
		print(b.item_id, " ", b.global_position, " sleeping=", b.sleeping)
	print("fire: ", g.fire_at(Vector3(0, 1.3, 0)))
	for i in 400:
		await physics_frame
		if i % 30 == 0:
			print(i, " state=", GameFlow.state_name(g.flow.state), " removed=", g.tracker.removed_count(), " shots=", g.shots_left)
	quit()
