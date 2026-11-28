class_name TowerBuilder
## Spawns the ProductBody nodes of a LevelDefinition at their explicit authored poses.
## The definition is read-only; building twice yields the identical layout.

## Returns the bodies in authoring order.
static func build(level: LevelDefinition, catalog: ProductCatalog, parent: Node3D, with_visuals: bool = true) -> Array[ProductBody]:
	var out: Array[ProductBody] = []
	for it in level.items:
		var profile := catalog.get_profile(it.product_id)
		var body := ProductBody.new()
		body.setup(it.id, profile, with_visuals)
		body.counts_for_goal = it.counts_for_goal
		body.is_protected = it.protected
		if body.break_impulse > 0.0:
			body.break_impulse *= it.break_impulse_scale
		body.position = it.position
		body.rotation_degrees = it.rotation_degrees
		parent.add_child(body)
		body.reset_physics_interpolation()
		if it.cracked:
			body.apply_dent()
		out.append(body)
	return out
