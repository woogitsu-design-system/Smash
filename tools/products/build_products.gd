extends SceneTree
## Import step of the product pipeline. Reads tools/products/build/*.json + atlas PNGs (written by
## gen_products.py) and writes, inside the project it runs in:
##   assets/products/products_albedo.res, products_mask.res   (PortableCompressedTexture2D, ETC2 + mipmaps)
##   assets/products/product_material.tres                    (shared ShaderMaterial)
##   assets/products/meshes/<id>*.res                         (ArrayMesh)
##   scenes/products/visual/<id>.tscn, scenes/products/debris/<id>_debris.tscn
## Run through tools/products/build.sh (it runs this in the sandbox and copies the results back).

const BUILD := "res://tools/products/build/"
const MAT_PATH := "res://assets/products/product_material.tres"
const MESH_DIR := "res://assets/products/meshes/"
const VIS_DIR := "res://scenes/products/visual/"
const DEB_DIR := "res://scenes/products/debris/"

var _materials: Dictionary
var _material: ShaderMaterial
var _fail := 0


func _initialize() -> void:
	for d: String in [MESH_DIR, VIS_DIR, DEB_DIR]:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(d))
	var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BUILD + "manifest.json"))
	for entry: Dictionary in manifest["products"]:
		var page := int(entry.get("page", 1))
		if not _materials.has(page):
			_materials[page] = _build_material(page)
		_material = _materials[page]
		_build_product(str(entry["id"]))
	print("build_products: done, failures=%d" % _fail)
	quit(1 if _fail > 0 else 0)


func _tex(png: String, out: String) -> Texture2D:
	var img := Image.load_from_file(ProjectSettings.globalize_path(BUILD + png))
	if img == null:
		push_error("missing " + png)
		_fail += 1
		return null
	img.convert(Image.FORMAT_RGB8)
	img.generate_mipmaps()
	var tex := PortableCompressedTexture2D.new()
	tex.keep_compressed_buffer = true
	tex.create_from_image(img, PortableCompressedTexture2D.COMPRESSION_MODE_ETC2)
	var err := ResourceSaver.save(tex, out)
	if err != OK:
		push_error("save failed " + out)
		_fail += 1
	return load(out) as Texture2D


func _build_material(page: int) -> ShaderMaterial:
	var suffix := "" if page == 1 else "_%d" % page
	var path := MAT_PATH.replace(".tres", suffix + ".tres")
	var material := ShaderMaterial.new()
	material.shader = load("res://assets/products/product.gdshader")
	for kind: String in ["albedo", "mask"]:
		var stem := "products_" + kind + suffix
		var tex := _tex(stem + ".png", "res://assets/products/" + stem + ".res")
		material.set_shader_parameter(kind + "_tex", tex)
	if ResourceSaver.save(material, path) != OK:
		push_error("save failed " + path)
		_fail += 1
	return load(path) as ShaderMaterial


func _f32(b64: String) -> PackedFloat32Array:
	return Marshalls.base64_to_raw(b64).to_float32_array()


func _mesh(doc: Dictionary, path: String) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	for s: Dictionary in doc["surfaces"]:
		var v := _f32(s["v"])
		var n := _f32(s["n"])
		var uv := _f32(s["uv"])
		var c := _f32(s["c"])
		var count := int(s["vcount"])
		var pv := PackedVector3Array()
		var pn := PackedVector3Array()
		var puv := PackedVector2Array()
		var pc := PackedColorArray()
		pv.resize(count)
		pn.resize(count)
		puv.resize(count)
		pc.resize(count)
		for i in count:
			pv[i] = Vector3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2])
			pn[i] = Vector3(n[i * 3], n[i * 3 + 1], n[i * 3 + 2])
			puv[i] = Vector2(uv[i * 2], uv[i * 2 + 1])
			pc[i] = Color(c[i * 4], c[i * 4 + 1], c[i * 4 + 2], 1.0)
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = pv
		arrays[Mesh.ARRAY_NORMAL] = pn
		arrays[Mesh.ARRAY_TEX_UV] = puv
		arrays[Mesh.ARRAY_COLOR] = pc
		arrays[Mesh.ARRAY_INDEX] = Marshalls.base64_to_raw(s["i"]).to_int32_array()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		mesh.surface_set_material(mesh.get_surface_count() - 1, _material)
	var err := ResourceSaver.save(mesh, path, ResourceSaver.FLAG_COMPRESS)
	if err != OK:
		push_error("save failed " + path)
		_fail += 1
	return load(path) as ArrayMesh


func _own(node: Node, owner: Node) -> void:
	owner.add_child(node)
	node.owner = owner


func _save_scene(root: Node, path: String) -> void:
	var ps := PackedScene.new()
	ps.pack(root)
	if ResourceSaver.save(ps, path) != OK:
		push_error("save failed " + path)
		_fail += 1
	root.free()


func _build_product(id: String) -> void:
	var doc: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BUILD + id + ".json"))
	var root := Node3D.new()
	root.name = id.to_pascal_case()
	var intact := MeshInstance3D.new()
	intact.name = "Intact"
	intact.mesh = _mesh(doc["intact"], MESH_DIR + id + ".res")
	_own(intact, root)
	if doc.has("damaged"):
		var dmg := MeshInstance3D.new()
		dmg.name = "Damaged"
		dmg.mesh = _mesh(doc["damaged"], MESH_DIR + id + "_damaged.res")
		dmg.visible = false
		_own(dmg, root)
	_save_scene(root, VIS_DIR + id + ".tscn")
	var pieces: Array = doc.get("debris", [])
	if pieces.is_empty():
		return
	var droot := Node3D.new()
	droot.name = id.to_pascal_case() + "Debris"
	var k := 0
	for p: Dictionary in pieces:
		var mi := MeshInstance3D.new()
		mi.name = str(p["name"])
		mi.mesh = _mesh(p, MESH_DIR + "%s_debris_%d.res" % [id, k])
		var pos: Array = p["pos"]
		mi.position = Vector3(pos[0], pos[1], pos[2])
		_own(mi, droot)
		k += 1
	_save_scene(droot, DEB_DIR + id + "_debris.tscn")
