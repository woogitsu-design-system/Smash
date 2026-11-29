class_name VFXPool
extends Node3D
## Pooled VFX entry point (cannon agent). Every effect is a pre-built one-shot CPUParticles3D that is
## restarted on demand - nothing is allocated after _ready(). Billboard quads with tiny procedural
## textures and unshaded vertex-colour materials: works on Mobile and Compatibility.
## Joins the group "vfx_pool" so ToyCannon.fire() can find it.

enum Kind { FLASH, PUFF, DUST, CHIP, SPLINTER, DROP, RING, SPARKLE, STAR, SPLASH, RIPPLE }

const POOL_SIZES: Array[int] = [4, 6, 4, 5, 3, 4, 3, 2, 5, 5, 5]   ## indexed by Kind
const TRAIL_COUNT := 2
const TEX := 32
const TEX_STAR := 64          ## the crisp impact star needs more pixels than the soft blobs

const COL_CREAM := Color(1.0, 0.93, 0.78)
const COL_SAND := Color(0.84, 0.7, 0.5)
const COL_CARDBOARD := Color(0.72, 0.5, 0.28)
const COL_WOOD := Color(0.55, 0.33, 0.15)
const COL_ICE := Color(0.5, 0.84, 1.0)
const COL_GLASS := Color(0.72, 0.94, 1.0)
const COL_METAL := Color(0.72, 0.78, 0.86)
const COL_STAR := Color(1.0, 0.98, 0.86)
const COL_WATER := Color(0.82, 0.97, 1.0)
const COL_FOAM := Color(0.96, 1.0, 1.0)
const COL_FROST := Color(0.9, 0.98, 1.0)
const COL_PAPER := Color(0.9, 0.78, 0.6)
const STAR_MERGE_FRAMES := 6     ## physics frames (0.1 s): two impacts this close in time and space share one flash + star
const STAR_MERGE_DIST2 := 0.36

var _textures: Dictionary = {}            ## name -> ImageTexture (shared by all emitters of this pool)
var _materials: Dictionary = {}           ## name -> StandardMaterial3D
var _quad: QuadMesh = null
var _flat: PlaneMesh = null               ## horizontal quad for the ripple ring lying on the water

var _pools: Array = []                    ## Kind -> Array[CPUParticles3D]
var _cursor: PackedInt32Array = PackedInt32Array()
var _trails: Array[CPUParticles3D] = []
var _trail_targets: PackedInt64Array = PackedInt64Array()
var _trail_last: PackedVector3Array = PackedVector3Array()
var _active := 0
var _star_frame := -1000
var _star_pos := Vector3.ZERO


func _ready() -> void:
	add_to_group(&"vfx_pool")
	_build_shared()
	_cursor.resize(Kind.size())
	for kind in Kind.size():
		var list: Array[CPUParticles3D] = []
		for i in POOL_SIZES[kind]:
			var p := _make(kind)
			p.name = "%s%d" % [Kind.keys()[kind].capitalize(), i]
			add_child(p)
			p.finished.connect(_on_finished.bind(p))
			list.append(p)
		_pools.append(list)
	_trail_targets.resize(TRAIL_COUNT)
	_trail_last.resize(TRAIL_COUNT)
	for i in TRAIL_COUNT:
		var t := _make_trail()
		t.name = "Trail%d" % i
		add_child(t)
		_trails.append(t)
	set_process(false)


# ------------------------------------------------------------------ public API

## Small contact flash + puffs (strength 0..1).
func spawn_impact(pos: Vector3, normal: Vector3, strength: float) -> void:
	var s := clampf(strength, 0.1, 1.0)
	var n := normal.normalized() if normal.length_squared() > 0.0001 else Vector3.UP
	# the ball's first contact and the crack / dent it causes report the same hit twice: one flash + star only
	var now := Engine.get_physics_frames()
	var twin := now - _star_frame < STAR_MERGE_FRAMES and pos.distance_squared_to(_star_pos) < STAR_MERGE_DIST2
	if s > 0.3 and not twin:
		_emit(Kind.FLASH, pos + n * 0.03, n, Color(1.0, 0.9, 0.55), 0.3 + 0.45 * s, 0.0)
	if s >= 0.5 and not twin:   # ball-strength hits: crisp white star on top of the warm glow (concept look)
		_emit(Kind.STAR, pos + n * 0.05, n, COL_STAR, 0.26 + 0.34 * s, 0.0)
		_star_frame = now
		_star_pos = pos
	_emit(Kind.PUFF, pos, n, COL_CREAM, 0.55 + 0.6 * s, 0.6 + 0.9 * s)


## Shards / dust / ice chips / juice drops by material
## ("cardboard","plastic","glass","metal","ice","wood","rubber","special").
func spawn_break(material: String, pos: Vector3, tint: Color) -> void:
	var t := _vivid(Color(tint.r, tint.g, tint.b, 1.0))
	match material:
		"cardboard":   # paper scraps in the pack colour + a light paper-dust puff
			_emit(Kind.PUFF, pos, Vector3.UP, COL_PAPER.lerp(t, 0.2), 1.1, 1.0)
			_emit(Kind.CHIP, pos, Vector3.UP, COL_CARDBOARD.lerp(t, 0.8), 1.15, 0.8)
		"glass":       # white glint, pale shards, drops of the contents
			_emit(Kind.STAR, pos, Vector3.UP, COL_STAR, 0.34, 0.0)
			_emit(Kind.CHIP, pos, Vector3.UP, COL_FROST.lerp(t, 0.25), 1.0, 1.2)
			_emit(Kind.DROP, pos, Vector3.UP, t, 1.15, 1.0)
		"ice":         # frosty white chunks (the blue debris pieces carry the colour) + cold mist
			_emit(Kind.STAR, pos, Vector3.UP, COL_FROST, 0.3, 0.0)
			_emit(Kind.CHIP, pos, Vector3.UP, COL_FROST.lerp(COL_ICE, 0.25), 1.3, 1.0)
			_emit(Kind.PUFF, pos, Vector3.UP, COL_FROST, 0.9, 0.7)
		"wood":
			_emit(Kind.SPLINTER, pos, Vector3.UP, COL_WOOD.lerp(t, 0.45), 1.0, 1.0)
			_emit(Kind.PUFF, pos, Vector3.UP, COL_SAND, 1.0, 0.8)
		"metal":       # can / tin: a clink glint and a few flakes of paint
			_emit(Kind.FLASH, pos, Vector3.UP, Color(1.0, 0.93, 0.7), 0.55, 0.0)
			_emit(Kind.STAR, pos, Vector3.UP, COL_STAR, 0.32, 0.0)
			_emit(Kind.CHIP, pos, Vector3.UP, COL_METAL.lerp(t, 0.7), 0.85, 1.1)
		"plastic":     # bottle: bits of plastic and a squirt of the drink
			_emit(Kind.CHIP, pos, Vector3.UP, t.lightened(0.15), 1.0, 1.0)
			_emit(Kind.DROP, pos, Vector3.UP, t, 1.2, 0.9)
		"rubber":
			_emit(Kind.PUFF, pos, Vector3.UP, COL_CREAM.lerp(t, 0.4), 1.0, 0.9)
		_:
			_emit(Kind.FLASH, pos, Vector3.UP, t.lightened(0.5), 0.5, 0.0)
			_emit(Kind.DROP, pos, Vector3.UP, t.lightened(0.2), 1.0, 1.0)


## First-hit crack of a 2-stage product (wooden crate): a few small splinters / chips and a little dust at the
## hit point - no flash (the ball impact already has one). Unknown materials only get the dust.
func spawn_crack(material: String, pos: Vector3, tint: Color) -> void:
	var t := _vivid(Color(tint.r, tint.g, tint.b, 1.0))
	match material:
		"wood":
			_emit(Kind.SPLINTER, pos, Vector3.BACK, COL_WOOD.lerp(t, 0.45), 0.62, 0.55)
		"ice":
			_emit(Kind.CHIP, pos, Vector3.BACK, COL_FROST.lerp(COL_ICE, 0.25), 0.8, 0.55)
		"cardboard":
			_emit(Kind.CHIP, pos, Vector3.BACK, COL_CARDBOARD.lerp(t, 0.8), 0.75, 0.5)
	_emit(Kind.PUFF, pos, Vector3.BACK, COL_SAND, 0.7, 0.6)


## Muzzle puff ring; xform = muzzle pose with -Z forward.
func spawn_muzzle(xform: Transform3D) -> void:
	var fwd := -xform.basis.z.normalized()
	var pos := xform.origin
	_emit(Kind.FLASH, pos + fwd * 0.05, fwd, Color(1.0, 0.9, 0.62), 0.55, 0.0)
	_emit(Kind.RING, pos + fwd * 0.08, fwd, Color(1.0, 0.97, 0.88, 0.85), 0.55, 0.0)
	_emit(Kind.PUFF, pos, fwd, COL_CREAM, 1.2, 1.5)


## An object hits the deck.
func spawn_dust(pos: Vector3) -> void:
	_emit(Kind.DUST, pos + Vector3(0.0, 0.02, 0.0), Vector3.UP, COL_SAND, 1.0, 1.0)


## Subtle trail following `target` (auto-detaches when the target is freed or leaves the tree).
func spawn_trail_attach(target: Node3D) -> void:
	if target == null or not is_instance_valid(target) or not target.is_inside_tree():
		return
	var id := target.get_instance_id()
	var slot := -1
	for i in TRAIL_COUNT:
		if _trail_targets[i] == id:
			slot = i
			break
		if slot < 0 and _trail_targets[i] == 0:
			slot = i
	if slot < 0:
		slot = 0
	_trail_targets[slot] = id
	_trail_last[slot] = target.global_position
	var t := _trails[slot]
	t.global_position = target.global_position
	t.visible = true
	t.restart()
	t.emitting = true
	set_process(true)


## Burst-ball shockwave ring (v2).
func spawn_burst(pos: Vector3, radius: float) -> void:
	var r := clampf(radius, 0.3, 3.0)
	_emit(Kind.RING, pos, Vector3.UP, Color(1.0, 0.86, 0.55, 0.9), r * 2.0, 0.0)
	_emit(Kind.FLASH, pos, Vector3.UP, Color(1.0, 0.9, 0.6), 0.9, 0.0)
	_emit(Kind.PUFF, pos, Vector3.UP, COL_CREAM, 1.6, 1.8)


## Something dropped into the water at `pos` (a point on the surface). size 0..1: 0.15 = a crumb, 0.4 = a can,
## 1 = a big crate. White/cyan droplets thrown up, a short foam puff and two rings spreading flat on the water.
func spawn_splash(pos: Vector3, size: float) -> void:
	var s := clampf(size, 0.1, 1.0)
	_emit(Kind.RIPPLE, pos + Vector3(0.0, 0.03, 0.0), Vector3.UP, COL_FOAM, 0.8 + 2.1 * s, 0.0)
	_emit(Kind.SPLASH, pos + Vector3(0.0, 0.04, 0.0), Vector3.UP, COL_WATER, 0.8 + 0.9 * s, 0.65 + 0.6 * s)
	if s > 0.3:
		_emit(Kind.PUFF, pos + Vector3(0.0, 0.06, 0.0), Vector3.UP, COL_FOAM, 1.1 + 1.5 * s, 0.6 + 0.6 * s)


## Small victory sparkle (v2).
func spawn_celebration(pos: Vector3) -> void:
	_emit(Kind.SPARKLE, pos, Vector3.UP, Color.WHITE, 1.0, 1.0)
	_emit(Kind.SPARKLE, pos + Vector3(0.0, 0.25, 0.0), Vector3.UP, Color(1.0, 0.95, 0.8), 0.8, 1.3)


## Number of effects currently playing (tests / debugging).
func get_active_count() -> int:
	return _active


## Total number of pooled emitters; constant after _ready().
func get_pool_size() -> int:
	var n := TRAIL_COUNT
	for s in POOL_SIZES:
		n += s
	return n


func is_trail_active() -> bool:
	for i in TRAIL_COUNT:
		if _trail_targets[i] != 0:
			return true
	return false


# ------------------------------------------------------------------ internals

func _process(_delta: float) -> void:
	var any := false
	for i in TRAIL_COUNT:
		var id := _trail_targets[i]
		if id == 0:
			continue
		var t := _trails[i]
		var target := instance_from_id(id) as Node3D
		if target == null or not target.is_inside_tree():
			_trail_targets[i] = 0
			t.emitting = false
			continue
		any = true
		var p := target.global_position
		var moving := p.distance_squared_to(_trail_last[i]) > 0.000004
		_trail_last[i] = p
		t.global_position = p
		if t.emitting != moving:
			t.emitting = moving
	if not any:
		set_process(false)


func _emit(kind: int, pos: Vector3, dir: Vector3, color: Color, size: float, speed: float) -> void:
	var list: Array = _pools[kind]
	var idx := _cursor[kind]
	_cursor[kind] = (idx + 1) % list.size()
	var p: CPUParticles3D = list[idx]
	if not p.visible:
		_active += 1
		p.visible = true
	p.global_position = pos
	p.direction = dir
	p.color = color
	var base_scale: float = p.get_meta(&"s")
	var base_speed: float = p.get_meta(&"v")
	p.scale_amount_min = base_scale * size * 0.7
	p.scale_amount_max = base_scale * size
	p.initial_velocity_min = base_speed * speed * 0.45
	p.initial_velocity_max = base_speed * speed
	p.restart()
	p.emitting = true


func _on_finished(p: CPUParticles3D) -> void:
	if p.visible and not p.emitting:
		p.visible = false
		_active = maxi(_active - 1, 0)


func _base(tex: String, additive: bool) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.mesh = _quad
	p.material_override = _material(tex, additive)
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.one_shot = true
	p.emitting = false
	p.visible = false
	p.local_coords = false
	p.explosiveness = 1.0
	p.fixed_fps = 0
	return p


func _make(kind: int) -> CPUParticles3D:
	var p: CPUParticles3D
	var size := 0.1
	var speed := 1.0
	match kind:
		Kind.FLASH:
			p = _base("star", true)
			p.amount = 1
			p.lifetime = 0.16
			p.gravity = Vector3.ZERO
			p.spread = 0.0
			p.angle_min = -30.0
			p.angle_max = 30.0
			p.scale_amount_curve = _curve(0.55, 1.0, 0.0)
			size = 1.0
			speed = 0.0
		Kind.STAR:   # crisp alpha-blended star, drawn over everything for one beat
			p = _base("spark", false)
			p.amount = 1
			p.lifetime = 0.2
			p.gravity = Vector3.ZERO
			p.spread = 0.0
			p.angle_min = -18.0
			p.angle_max = 18.0
			p.scale_amount_curve = _curve(0.7, 1.0, 0.15)
			p.color_ramp = _fade(1.0, 0.7)
			size = 1.0
			speed = 0.0
		Kind.PUFF:
			p = _base("soft", false)
			p.amount = 5
			p.lifetime = 0.45
			p.gravity = Vector3(0.0, 0.5, 0.0)
			p.spread = 55.0
			p.damping_min = 2.0
			p.damping_max = 3.5
			p.angle_min = 0.0
			p.angle_max = 360.0
			p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
			p.emission_sphere_radius = 0.05
			p.scale_amount_curve = _curve(0.5, 1.0, 0.75)
			p.color_ramp = _fade(0.55, 0.25)
			size = 0.17
			speed = 1.5
		Kind.DUST:
			p = _base("soft", false)
			p.amount = 8
			p.lifetime = 0.65
			p.gravity = Vector3(0.0, 0.25, 0.0)
			p.spread = 180.0
			p.flatness = 0.9
			p.damping_min = 2.5
			p.damping_max = 4.0
			p.angle_min = 0.0
			p.angle_max = 360.0
			p.scale_amount_curve = _curve(0.45, 1.0, 0.9)
			p.color_ramp = _fade(0.45, 0.25)
			size = 0.23
			speed = 1.6
		Kind.CHIP:
			p = _base("chip", false)
			p.amount = 10
			p.lifetime = 0.75
			p.gravity = Vector3(0.0, -8.5, 0.0)
			p.spread = 150.0
			p.angle_min = 0.0
			p.angle_max = 360.0
			p.angular_velocity_min = -540.0
			p.angular_velocity_max = 540.0
			p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
			p.emission_sphere_radius = 0.1
			p.scale_amount_curve = _curve(1.0, 1.0, 0.25)
			p.color_ramp = _fade(1.0, 0.8)
			size = 0.1
			speed = 3.2
		Kind.SPLINTER:
			p = _base("splinter", false)
			p.amount = 9
			p.lifetime = 0.8
			p.gravity = Vector3(0.0, -8.5, 0.0)
			p.spread = 140.0
			p.angle_min = 0.0
			p.angle_max = 360.0
			p.angular_velocity_min = -420.0
			p.angular_velocity_max = 420.0
			p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
			p.emission_sphere_radius = 0.1
			p.scale_amount_curve = _curve(1.0, 1.0, 0.4)
			p.color_ramp = _fade(1.0, 0.8)
			size = 0.16
			speed = 3.0
		Kind.DROP:
			p = _base("dot", false)
			p.amount = 12
			p.lifetime = 0.7
			p.gravity = Vector3(0.0, -8.0, 0.0)
			p.spread = 110.0
			p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
			p.emission_sphere_radius = 0.08
			p.scale_amount_curve = _curve(1.0, 0.85, 0.2)
			p.color_ramp = _fade(1.0, 0.75)
			size = 0.06
			speed = 2.6
		Kind.RING:
			p = _base("ring", false)
			p.amount = 1
			p.lifetime = 0.32
			p.gravity = Vector3.ZERO
			p.spread = 0.0
			p.scale_amount_curve = _curve(0.25, 0.8, 1.0)
			p.color_ramp = _fade(0.9, 0.2)
			size = 1.0
			speed = 0.0
		Kind.SPLASH:   # water droplets thrown up in a crown, falling back
			p = _base("dot", false)
			p.amount = 18
			p.lifetime = 0.9
			p.explosiveness = 0.92
			p.gravity = Vector3(0.0, -9.0, 0.0)
			p.spread = 38.0
			p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
			p.emission_sphere_radius = 0.07
			p.scale_amount_curve = _curve(0.8, 1.0, 0.3)
			p.color_ramp = _fade(0.95, 0.7)
			size = 0.095
			speed = 5.0
		Kind.RIPPLE:   # two rings spreading flat on the water surface
			p = _base("ring", false)
			p.mesh = _flat
			p.material_override = _material("ring", false, true)
			p.amount = 2
			p.lifetime = 0.9
			p.explosiveness = 0.72
			p.gravity = Vector3.ZERO
			p.spread = 0.0
			p.scale_amount_curve = _curve(0.2, 0.62, 1.0)
			p.color_ramp = _fade(0.85, 0.3)
			size = 1.0
			speed = 0.0
		_:
			p = _base("star", true)
			p.amount = 14
			p.lifetime = 1.1
			p.explosiveness = 0.85
			p.gravity = Vector3(0.0, -2.2, 0.0)
			p.spread = 50.0
			p.damping_min = 0.6
			p.damping_max = 1.2
			p.angle_min = 0.0
			p.angle_max = 90.0
			p.angular_velocity_min = -120.0
			p.angular_velocity_max = 120.0
			p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
			p.emission_sphere_radius = 0.25
			p.scale_amount_curve = _curve(0.4, 1.0, 0.0)
			p.color_initial_ramp = _confetti()
			size = 0.13
			speed = 2.4
	p.set_meta(&"s", size)
	p.set_meta(&"v", speed)
	p.scale_amount_min = size * 0.7
	p.scale_amount_max = size
	p.initial_velocity_min = speed * 0.45
	p.initial_velocity_max = speed
	return p


func _make_trail() -> CPUParticles3D:
	var p := _base("soft", false)
	p.one_shot = false
	p.explosiveness = 0.0
	p.amount = 10
	p.lifetime = 0.28
	p.gravity = Vector3.ZERO
	p.spread = 180.0
	p.initial_velocity_min = 0.0
	p.initial_velocity_max = 0.08
	p.scale_amount_min = 0.1
	p.scale_amount_max = 0.14
	p.scale_amount_curve = _curve(1.0, 0.7, 0.0)
	p.color = Color(1.0, 0.96, 0.86, 0.5)
	p.color_ramp = _fade(0.7, 0.4)
	return p


## Product tints are often dark label colours; push them to a saturated, bright debris colour.
static func _vivid(c: Color) -> Color:
	if c.s < 0.12:
		return Color.from_hsv(c.h, c.s, clampf(c.v, 0.75, 0.97))   # white / grey products stay neutral
	return Color.from_hsv(c.h, clampf(c.s * 1.2, 0.62, 0.95), clampf(c.v * 1.15, 0.72, 0.98))


static func _curve(a: float, b: float, c: float) -> Curve:
	var cv := Curve.new()
	cv.add_point(Vector2(0.0, a))
	cv.add_point(Vector2(0.3, b))
	cv.add_point(Vector2(1.0, c))
	return cv


static func _fade(alpha: float, hold: float) -> Gradient:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, hold, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, alpha), Color(1, 1, 1, alpha), Color(1, 1, 1, 0.0)])
	return g


static func _confetti() -> Gradient:
	var g := Gradient.new()
	g.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	g.offsets = PackedFloat32Array([0.0, 0.25, 0.5, 0.75])
	g.colors = PackedColorArray([Color(1.0, 0.86, 0.4), Color(1.0, 0.56, 0.45), Color(0.45, 0.9, 0.92), Color(1.0, 0.97, 0.88)])
	return g


func _material(tex: String, additive: bool, flat: bool = false) -> StandardMaterial3D:
	var key := tex + ("+" if additive else "") + ("_" if flat else "")
	if _materials.has(key):
		return _materials[key]
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if additive else BaseMaterial3D.BLEND_MODE_MIX
	m.vertex_color_use_as_albedo = true
	if flat:   # lies in the emitter's XZ plane (water rings), visible from both sides
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	else:
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.billboard_keep_scale = true
	m.albedo_texture = _textures[tex]
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	m.disable_receive_shadows = true
	m.disable_fog = true
	if tex == "spark":
		m.no_depth_test = true
		m.render_priority = 2
	_materials[key] = m
	return m


func _build_shared() -> void:
	if _quad != null:
		return
	_quad = QuadMesh.new()
	_quad.size = Vector2.ONE
	_flat = PlaneMesh.new()
	_flat.size = Vector2.ONE
	for tex_name: String in ["soft", "dot", "chip", "splinter", "star", "ring", "spark"]:
		var n := TEX_STAR if tex_name == "spark" else TEX
		var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
		for y in n:
			for x in n:
				var u := (float(x) + 0.5) / n * 2.0 - 1.0
				var v := (float(y) + 0.5) / n * 2.0 - 1.0
				var l := _shade(tex_name, u, v)
				img.set_pixel(x, y, Color(l, l, l, _alpha(tex_name, u, v)))
		_textures[tex_name] = ImageTexture.create_from_image(img)


## Brightness inside a sprite: shards and splinters get a lit facet and a shaded one (toy look, reads on any
## background); everything else is plain white and takes the vertex colour as is.
static func _shade(tex_name: String, u: float, v: float) -> float:
	match tex_name:
		"chip":
			return 1.0 if v < u * 0.35 - 0.02 else 0.8
		"splinter":
			return 1.0 if v + u * 0.12 < 0.0 else 0.72
	return 1.0


static func _alpha(tex_name: String, u: float, v: float) -> float:
	var r := sqrt(u * u + v * v)
	match tex_name:
		"soft":
			var a := clampf(1.0 - r, 0.0, 1.0)
			return a * a * (3.0 - 2.0 * a)
		"dot":
			return clampf((0.8 - r) * 8.0, 0.0, 1.0)
		"chip":   # irregular shard: a skewed diamond
			return clampf((0.85 - (absf(u + v * 0.35) * 1.5 + absf(v) * 0.95)) * 9.0, 0.0, 1.0)
		"splinter":
			return clampf((0.16 - absf(v + u * 0.12)) * 14.0, 0.0, 1.0) * clampf((0.92 - absf(u)) * 8.0, 0.0, 1.0)
		"star":   # soft 4-point star with a round core
			var spike := clampf(1.0 - (absf(u) * absf(v) * 18.0 + r * 0.9), 0.0, 1.0)
			var core := clampf(1.0 - r * 2.4, 0.0, 1.0)
			return clampf(spike * spike + core, 0.0, 1.0)
		"spark":  # crisp 8-point star: 4 long + 4 short spikes, hard edge
			var u2 := (u + v) * 0.7071
			var v2 := (u - v) * 0.7071
			var long_spike := 1.0 - (absf(u) * absf(v) * 14.0 + r * 1.04)
			var short_spike := 1.0 - (absf(u2) * absf(v2) * 20.0 + r * 1.9)
			return clampf(maxf(maxf(long_spike, short_spike), (0.24 - r) * 6.0) * 5.0, 0.0, 1.0)
		_:        # ring
			return clampf(1.0 - absf(r - 0.78) * 7.0, 0.0, 1.0)
