extends SceneTree
## Disposable generated fixture only. Kept outside test_*.gd CI discovery.

const EXTRA := "res://assets/products/product_material_2.tres"
const ALBEDO := "res://assets/products/products_albedo_2.res"
const MASK := "res://assets/products/products_mask_2.res"

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var old := load("res://scenes/products/visual/pretzel_box.tscn") as PackedScene
	if old == null or ResourceLoader.has_cached(ALBEDO) or ResourceLoader.has_cached(MASK):
		quit(1)
		return
	var product := (load("res://scenes/products/visual/overflow_fixture.tscn") as PackedScene).instantiate() as Node3D
	var debris := (load("res://scenes/products/debris/overflow_fixture_debris.tscn") as PackedScene).instantiate()
	for part: MeshInstance3D in product.get_children() + debris.get_children():
		var mat := part.get_active_material(0) as ShaderMaterial
		if part.mesh.get_surface_count() != 1 or mat.resource_path != EXTRA or mat.get_shader_parameter("albedo_tex").resource_path != ALBEDO or mat.get_shader_parameter("mask_tex").resource_path != MASK:
			quit(1)
			return
	debris.free()
	root.add_child(product)
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.position.z = 0.9
	var light := DirectionalLight3D.new()
	root.add_child(light)
	for frame in 5:
		await process_frame
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	var pixel := image.get_pixel(image.get_width() / 2, image.get_height() / 2)
	var err := image.save_png(OS.get_cmdline_user_args()[0])
	print("Page 2 centre pixel ", pixel, ", rendered image ", image.get_size())
	quit(0 if err == OK and pixel.g > 0.45 and pixel.g > 2 * maxf(pixel.r, pixel.b) else 1)
