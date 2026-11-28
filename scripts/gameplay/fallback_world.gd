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
	_add_deck_visuals(root)
	_add_sea_and_railing(root)
	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	sun.rotation_degrees = Vector3(-48.0, -32.0, 0.0)
	sun.light_energy = 1.55
	sun.light_color = Color("#fff1d6")
	sun.shadow_enabled = true
	sun.shadow_bias = 0.04
	sun.shadow_normal_bias = 1.2
	sun.shadow_blur = 1.4
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 16.0
	root.add_child(sun)
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var psm := ProceduralSkyMaterial.new()
	psm.sky_top_color = Color("#1f8fe6")
	psm.sky_horizon_color = Color("#bfeaf7")
	psm.sky_curve = 0.09
	psm.ground_horizon_color = Color("#bfeaf7")
	psm.ground_bottom_color = Color("#3aa7d8")
	psm.sun_angle_max = 0.0
	sky.sky_material = psm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	# Warm, neutral fill instead of sky-blue ambient: keeps the toy colours saturated.
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#ffe9cf")
	env.ambient_light_energy = 0.62
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 1.35
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.12
	env.adjustment_contrast = 1.04
	we.environment = env
	root.add_child(we)
	return root


## Warm wooden boardwalk: planks across the view (one MultiMesh, per-plank shade).
static func _add_deck_visuals(root: Node3D) -> void:
	var plank_w := 0.42
	var count := 44
	var z_far := -7.0
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var bm := BoxMesh.new()
	bm.size = Vector3(26.0, 0.12, plank_w - 0.025)
	mm.mesh = bm
	mm.instance_count = count
	var shades: Array[Color] = [Color("#d99a5b"), Color("#cf8d4e"), Color("#e0a566"), Color("#c98549"), Color("#d6955a")]
	for i in count:
		var z := z_far + plank_w * (float(i) + 0.5)
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(0.0, -0.06, z)))
		mm.set_instance_color(i, shades[(i * 7 + i / 3) % shades.size()])
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "Planks"
	mmi.multimesh = mm
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.72
	mmi.material_override = mat
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mmi)
	# dark gaps between the planks / deck underside
	var under := MeshInstance3D.new()
	var um := BoxMesh.new()
	um.size = Vector3(26.0, 0.3, plank_w * float(count))
	under.mesh = um
	under.position = Vector3(0.0, -0.17, z_far + plank_w * float(count) * 0.5)
	var umat := StandardMaterial3D.new()
	umat.albedo_color = Color("#8a5630")
	umat.roughness = 0.9
	under.material_override = umat
	under.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(under)


## Calm sea to the horizon and a simple white/teal railing at the far deck edge.
static func _add_sea_and_railing(root: Node3D) -> void:
	var sea := MeshInstance3D.new()
	var pmesh := PlaneMesh.new()
	pmesh.size = Vector2(600.0, 600.0)
	sea.mesh = pmesh
	sea.position = Vector3(0.0, -1.6, -200.0)
	var smat := StandardMaterial3D.new()
	smat.albedo_color = Color("#21a3cf")
	smat.roughness = 0.25
	smat.metallic = 0.1
	sea.material_override = smat
	sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(sea)
	var white := StandardMaterial3D.new()
	white.albedo_color = Color("#f5e8d3")
	white.roughness = 0.6
	var teal := StandardMaterial3D.new()
	teal.albedo_color = Color("#28a8df")
	teal.roughness = 0.5
	var z := -6.85
	for i in range(-6, 7):
		_box(root, Vector3(0.12, 1.05, 0.12), Vector3(float(i) * 1.6, 0.525, z), white)
	_box(root, Vector3(21.0, 0.1, 0.16), Vector3(0.0, 1.08, z), teal)
	_box(root, Vector3(21.0, 0.06, 0.08), Vector3(0.0, 0.55, z), white)


static func _box(parent: Node3D, size: Vector3, pos: Vector3, mat: Material) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.position = pos
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)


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
