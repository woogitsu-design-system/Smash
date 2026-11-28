class_name ToyPalette
## Builds (and caches) the single palette material used by a toy prop for a given skin.
## A skin never touches geometry: it only swaps three tiny WIDTHx1 textures
## (albedo, roughness/metallic, emission) that the mesh UVs index into.

static var _cache: Dictionary = {}


static func table(kind: String) -> Dictionary:
	match kind:
		"cannon": return ToyPalettes.CANNON
		"platform": return ToyPalettes.PLATFORM
		"ball": return ToyPalettes.BALL
	return {}


static func has_skin(kind: String, id: String) -> bool:
	return table(kind).has(id)


static func ids(kind: String) -> Array:
	return table(kind).keys()


## Returns the shared material for kind/id ("cannon"/"harbor", "platform"/"alpine", "ball"/"heavy"...).
## `template` (optional) is duplicated so that tuning done in the .tres (clearcoat etc.) is kept.
static func get_material(kind: String, id: String, template: Material = null) -> StandardMaterial3D:
	var key := kind + "/" + id
	if _cache.has(key):
		return _cache[key]
	var skins := table(kind)
	if not skins.has(id):
		return null
	var skin: Dictionary = skins[id]
	var albedo: Array = skin["albedo"]
	var rough: Array = skin["rough"]
	var metal: Array = skin["metal"]
	var emission: Array = skin["emission"]
	var w := ToyPalettes.WIDTH
	var img_a := Image.create(w, 1, false, Image.FORMAT_RGBA8)
	var img_o := Image.create(w, 1, false, Image.FORMAT_RGBA8)
	var img_e := Image.create(w, 1, false, Image.FORMAT_RGBA8)
	var has_emission := false
	for i in w:
		var j: int = mini(i, albedo.size() - 1)
		img_a.set_pixel(i, 0, Color.html(albedo[j]))
		img_o.set_pixel(i, 0, Color(1.0, float(rough[j]), float(metal[j]), 1.0))
		var e := Color.html(emission[j])
		img_e.set_pixel(i, 0, e)
		if e.r + e.g + e.b > 0.0:
			has_emission = true
	var mat: StandardMaterial3D
	if template is StandardMaterial3D:
		mat = template.duplicate() as StandardMaterial3D
	else:
		mat = StandardMaterial3D.new()
		mat.clearcoat_enabled = true
		mat.clearcoat = 0.35
		mat.clearcoat_roughness = 0.25
		mat.metallic_specular = 0.55
	mat.resource_name = "toy_%s_%s" % [kind, id]
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	mat.albedo_color = Color.WHITE
	mat.albedo_texture = ImageTexture.create_from_image(img_a)
	var orm := ImageTexture.create_from_image(img_o)
	mat.roughness = 1.0
	mat.roughness_texture = orm
	mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	mat.metallic = 1.0
	mat.metallic_texture = orm
	mat.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
	mat.emission_enabled = has_emission
	if has_emission:
		mat.emission = Color.BLACK
		mat.emission_operator = BaseMaterial3D.EMISSION_OP_ADD
		mat.emission_energy_multiplier = 1.0
		mat.emission_texture = ImageTexture.create_from_image(img_e)
	else:
		mat.emission_texture = null
	_cache[key] = mat
	return mat


## Applies `mat` to surface 0 of every MeshInstance3D below `root` (the toy props are single-surface).
static func apply(root: Node, mat: Material) -> void:
	if mat == null:
		return
	if root is MeshInstance3D:
		(root as MeshInstance3D).set_surface_override_material(0, mat)
	for c in root.get_children():
		apply(c, mat)
