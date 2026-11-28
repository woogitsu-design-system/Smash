class_name FallbackWorld
## Simple primitive stand-ins used only while another agent's scene is missing (or in
## headless physics sims where the scenery is irrelevant). Geometry matches the Arena
## contract exactly so gameplay behaves the same with or without the final art.

## Deck collider only (large box, top at y = 0, layer 1). `with_visuals` adds a plain
## plank-coloured mesh, a sun and a sky so the fallback is still pleasant to look at.
static func make_environment(with_visuals: bool) -> Node3D:
	var root := Node3D.new()
	root.name = "FallbackEnvironment"
	var deck := StaticBody3D.new()
	deck.name = "Deck"
	deck.collision_layer = ProductBody.LAYER_WORLD
	deck.collision_mask = 0
	var pm := PhysicsMaterial.new()
	pm.friction = 0.7
	pm.bounce = 0.05
	deck.physics_material_override = pm
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(60.0, 1.0, 60.0)
	cs.shape = box
	cs.position = Vector3(0.0, -0.5, 0.0)
	deck.add_child(cs)
	root.add_child(deck)
	if not with_visuals:
		return root
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(40.0, 0.2, 40.0)
	mi.mesh = bm
	mi.position = Vector3(0.0, -0.1, 0.0)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("#c98a56")
	mat.roughness = 0.75
	mi.material_override = mat
	deck.add_child(mi)
	for i in range(-12, 13):
		var line := MeshInstance3D.new()
		var lm := BoxMesh.new()
		lm.size = Vector3(40.0, 0.004, 0.03)
		line.mesh = lm
		line.position = Vector3(0.0, 0.002, float(i) * 0.9)
		var lmat := StandardMaterial3D.new()
		lmat.albedo_color = Color("#a36a3c")
		line.material_override = lmat
		line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(line)
	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	sun.rotation_degrees = Vector3(-50.0, -38.0, 0.0)
	sun.light_energy = 1.25
	sun.light_color = Color("#fff3df")
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 22.0
	root.add_child(sun)
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var psm := ProceduralSkyMaterial.new()
	psm.sky_top_color = Color("#2f8fdc")
	psm.sky_horizon_color = Color("#bfe6f7")
	psm.ground_horizon_color = Color("#bfe6f7")
	psm.ground_bottom_color = Color("#6fb3d6")
	sky.sky_material = psm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	we.environment = env
	root.add_child(we)
	return root


## Toy table: flat cylinder slab (top at y = top_y) + pedestal, layer 1.
static func make_platform(radius: float, top_y: float, with_visuals: bool) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = "FallbackPlatform"
	body.collision_layer = ProductBody.LAYER_WORLD
	body.collision_mask = 0
	var pm := PhysicsMaterial.new()
	pm.friction = 0.6
	pm.bounce = 0.05
	body.physics_material_override = pm
	var slab_h := 0.16
	var slab := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = radius
	cyl.height = slab_h
	slab.shape = cyl
	slab.position = Vector3(0.0, top_y - slab_h * 0.5, 0.0)
	body.add_child(slab)
	var ped := CollisionShape3D.new()
	var pc := CylinderShape3D.new()
	pc.radius = 0.3
	pc.height = top_y - slab_h
	ped.shape = pc
	ped.position = Vector3(0.0, (top_y - slab_h) * 0.5, 0.0)
	body.add_child(ped)
	if with_visuals:
		_cyl_mesh(body, radius, slab_h, slab.position, Color("#f3d5a1"))
		_cyl_mesh(body, radius + 0.015, slab_h * 0.55, slab.position - Vector3(0.0, 0.03, 0.0), Color("#e76a51"))
		_cyl_mesh(body, 0.3, top_y - slab_h, ped.position, Color("#e76a51"))
		_cyl_mesh(body, 0.5, 0.1, Vector3(0.0, 0.05, 0.0), Color("#f3d5a1"))
	return body


static func _cyl_mesh(parent: Node3D, radius: float, height: float, pos: Vector3, color: Color) -> void:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = radius
	cm.bottom_radius = radius
	cm.height = height
	cm.radial_segments = 40
	mi.mesh = cm
	mi.position = pos
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.5
	mi.material_override = mat
	parent.add_child(mi)
