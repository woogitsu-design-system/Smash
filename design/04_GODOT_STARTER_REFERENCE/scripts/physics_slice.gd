extends Node3D
## Untested Godot 4.6 starter. True physics, one level, placeholder environment.
## Production aim guide, breakage, sound, complete progression and menus remain TODO.

const SPEED: float = 12.0
const GRAVITY: float = 9.8
const MUZZLE := Vector3(0, 0.88, 2.55)
const BALL_RADIUS := 0.115
var catalog: Dictionary = {}
var level: Dictionary = {}
var products: Dictionary = {}
var removed: Dictionary = {}
var outside_time: Dictionary = {}
var camera: Camera3D
var cannon: Node3D
var projectile: RigidBody3D
var hud: Label
var notice: Label
var retry: Button
var shots_left: int = 0
var initial_shots: int = 0
var state: String = "loading"
var resolving_time: float = 0.0
var still_time: float = 0.0
var load_time: float = 0.0
var touch_id: int = -1
var mouse_down: bool = false

func _ready() -> void:
    var cat: Dictionary = _read_json("res://data/products.json")
    level = _read_json("res://data/level_01.json")
    if not cat.has("products") or not level.has("products"):
        push_error("Missing or invalid game data")
        return
    for p in cat["products"]:
        catalog[p["id"]] = p
    _build_stage()
    _build_hud()
    initial_shots = int(level["base_shots"])
    shots_left = initial_shots
    for item in level["products"]:
        _spawn_product(item)
    _update_hud("Tap or drag to aim")

func _read_json(path: String) -> Dictionary:
    if not FileAccess.file_exists(path):
        return {}
    var value: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
    return value if value is Dictionary else {}

func _v3(values: Array) -> Vector3:
    return Vector3(float(values[0]), float(values[1]), float(values[2]))

func _material(c: Color, roughness: float = 0.6) -> StandardMaterial3D:
    var m := StandardMaterial3D.new()
    m.albedo_color = c
    m.roughness = roughness
    return m

func _mesh_node(mesh: Mesh, c: Color) -> MeshInstance3D:
    var node := MeshInstance3D.new()
    node.mesh = mesh
    node.material_override = _material(c)
    return node

func _static_box(size: Vector3, pos: Vector3, c: Color) -> void:
    var body := StaticBody3D.new()
    add_child(body)
    body.position = pos
    var shape := BoxShape3D.new()
    shape.size = size
    var collision := CollisionShape3D.new()
    collision.shape = shape
    body.add_child(collision)
    var mesh := BoxMesh.new()
    mesh.size = size
    body.add_child(_mesh_node(mesh, c))

func _stage_cylinder(radius: float, height: float, pos: Vector3, color: Color, solid: bool) -> void:
    var mesh := CylinderMesh.new()
    mesh.top_radius = radius
    mesh.bottom_radius = radius
    mesh.height = height
    var visual := _mesh_node(mesh, color)
    if solid:
        var body := StaticBody3D.new()
        add_child(body)
        body.position = pos
        var shape := CylinderShape3D.new()
        shape.radius = radius
        shape.height = height
        var col := CollisionShape3D.new()
        col.shape = shape
        body.add_child(col)
        body.add_child(visual)
    else:
        add_child(visual)
        visual.position = pos

func _build_stage() -> void:
    var world := WorldEnvironment.new()
    var env := Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color("80cce9")
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color("d3e6f1")
    env.ambient_light_energy = 0.60
    world.environment = env
    add_child(world)
    var light := DirectionalLight3D.new()
    add_child(light)
    light.rotation_degrees = Vector3(-48,-35,0)
    light.light_energy = 1.35
    light.shadow_enabled = true
    _static_box(Vector3(24, 0.15, 24), Vector3(0,-0.075,0), Color("caa16f"))
    var radius := float(level["platform"]["radius"])
    var top := float(level["platform"]["top_y"])
    _stage_cylinder(radius, .16, Vector3(0,top-.08,0),Color("f0c77c"),true)
    _stage_cylinder(.30,.60,Vector3(0,.30,0),Color("df6c53"),true)
    _stage_cylinder(.46,.12,Vector3(0,.06,0),Color("f3d5a1"),true)
    for i in range(-5,6):
        var plank := BoxMesh.new()
        plank.size = Vector3(.018,.006,12)
        var line := _mesh_node(plank,Color("b48654"))
        add_child(line)
        line.position = Vector3(float(i)*.8,.003,0)
    camera = Camera3D.new()
    add_child(camera)
    camera.position = Vector3(0,2.0,5.4)
    camera.look_at(Vector3(0,1.42,0),Vector3.UP)
    camera.fov = 48.0
    camera.current = true
    var packed := load("res://assets/props/cannon_blockout.glb") as PackedScene
    if packed:
        cannon = packed.instantiate() as Node3D
        add_child(cannon)
        cannon.position = Vector3(0,.70,2.93)

func _spawn_product(item: Dictionary) -> void:
    var id: String = str(item["id"])
    var p: Dictionary = catalog[str(item["product_id"])]
    var dimensions := _v3(p["dimensions"])
    var body := RigidBody3D.new()
    body.name = id
    body.mass = float(p["mass"])
    var phys := PhysicsMaterial.new()
    phys.friction = float(p["friction"])
    phys.bounce = float(p["bounce"])
    body.physics_material_override = phys
    var col := CollisionShape3D.new()
    if p["collider"] == "cylinder":
        var cylinder := CylinderShape3D.new()
        cylinder.radius = dimensions.x / 2.0
        cylinder.height = dimensions.y
        col.shape = cylinder
    else:
        var shape := BoxShape3D.new()
        shape.size = dimensions
        col.shape = shape
    body.add_child(col)
    var packed := load(str(p["asset"])) as PackedScene
    if packed:
        body.add_child(packed.instantiate())
    else:
        push_error("Missing model: " + str(p["asset"]))
        var mesh := BoxMesh.new()
        mesh.size = dimensions
        body.add_child(_mesh_node(mesh, Color("eb4d47")))
    body.position = _v3(item["position"])
    body.rotation_degrees = _v3(item["rotation_degrees"])
    add_child(body)
    products[id] = body
    outside_time[id] = 0.0

func _build_hud() -> void:
    var layer := CanvasLayer.new()
    add_child(layer)
    var root := Control.new()
    root.mouse_filter = Control.MOUSE_FILTER_IGNORE
    layer.add_child(root)
    root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    hud = Label.new()
    hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
    root.add_child(hud)
    hud.position = Vector2(18,16)
    hud.add_theme_font_size_override("font_size",22)
    hud.add_theme_color_override("font_color",Color("17344b"))
    notice = Label.new()
    notice.mouse_filter = Control.MOUSE_FILTER_IGNORE
    root.add_child(notice)
    notice.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
    notice.offset_top = -62
    notice.offset_bottom = -8
    notice.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    notice.add_theme_font_size_override("font_size",20)
    notice.add_theme_color_override("font_color",Color("17344b"))
    retry = Button.new()
    root.add_child(retry)
    retry.text = "Restart"
    retry.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
    retry.offset_left = -120
    retry.offset_right = -12
    retry.offset_top = 12
    retry.offset_bottom = 54
    retry.pressed.connect(func(): get_tree().reload_current_scene())

func _update_hud(message: String = "") -> void:
    if hud == null:
        return
    hud.text = "LEVEL 01   %d / %d\nSHOTS  %d" % [removed.size(), int(level["goal"]["required"]), shots_left]
    if not message.is_empty():
        notice.text = message

func _unhandled_input(event: InputEvent) -> void:
    if state != "ready" and state != "aiming":
        return
    if event is InputEventScreenTouch:
        if event.pressed and touch_id == -1 and not mouse_down:
            touch_id = event.index
            state = "aiming"
            _aim(event.position)
        elif not event.pressed and event.index == touch_id:
            touch_id = -1
            if event.canceled:
                state = "ready"
            else:
                _fire(event.position)
        get_viewport().set_input_as_handled()
    elif event is InputEventScreenDrag and event.index == touch_id:
        _aim(event.position)
        get_viewport().set_input_as_handled()
    elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and touch_id == -1:
        if event.pressed:
            mouse_down = true
            state = "aiming"
            _aim(event.position)
        elif mouse_down:
            mouse_down = false
            _fire(event.position)
        get_viewport().set_input_as_handled()
    elif event is InputEventMouseMotion and mouse_down:
        _aim(event.position)

func _target(screen: Vector2) -> Vector3:
    var origin := camera.project_ray_origin(screen)
    var ray := camera.project_ray_normal(screen)
    if absf(ray.z) < .001:
        return Vector3(0,1.4,0)
    var t := -origin.z / ray.z
    var p := origin + ray * maxf(0.0,t)
    return Vector3(clampf(p.x,-1.1,1.1),clampf(p.y,.83,2.9),0)

func _velocity(target: Vector3) -> Vector3:
    var d := target - MUZZLE
    var horizontal := Vector3(d.x,0,d.z)
    var length := horizontal.length()
    if length < .01:
        return Vector3.ZERO
    var v2 := SPEED*SPEED
    var discriminant := v2*v2 - GRAVITY*(GRAVITY*length*length + 2*d.y*v2)
    if discriminant < 0:
        return Vector3.ZERO
    var angle := atan((v2 - sqrt(discriminant))/(GRAVITY*length))
    return horizontal.normalized()*SPEED*cos(angle)+Vector3.UP*SPEED*sin(angle)

func _aim(screen: Vector2) -> void:
    if is_instance_valid(cannon):
        var target := _target(screen)
        # Placeholder barrel orientation; split barrel/base in final assets.
        cannon.rotation.y = atan2(-target.x,2.93)

func _fire(screen: Vector2) -> void:
    if state != "aiming" or shots_left <= 0:
        state = "ready"
        return
    var v := _velocity(_target(screen))
    if v == Vector3.ZERO:
        state = "ready"
        return
    projectile = RigidBody3D.new()
    projectile.mass = .72
    projectile.continuous_cd = true
    var shape := SphereShape3D.new()
    shape.radius = BALL_RADIUS
    var collision := CollisionShape3D.new()
    collision.shape = shape
    projectile.add_child(collision)
    var model := load("res://assets/props/ball.glb") as PackedScene
    if model:
        projectile.add_child(model.instantiate())
    add_child(projectile)
    projectile.global_position = MUZZLE
    projectile.linear_velocity = v
    shots_left -= 1
    resolving_time = 0.0
    still_time = 0.0
    state = "resolving"
    _update_hud("Watch the stack!")

func _physics_process(delta: float) -> void:
    if state == "loading":
        if products.is_empty():
            return
        load_time += delta
        if load_time >= 1.2:
            state = "ready"
        return
    if state != "resolving":
        return
    resolving_time += delta
    var moving := false
    var radius := float(level["platform"]["radius"])
    var top := float(level["platform"]["top_y"])
    for item in level["products"]:
        var id: String = str(item["id"])
        var b: RigidBody3D = products[id]
        if not is_instance_valid(b):
            continue
        if b.linear_velocity.length() > .12 or b.angular_velocity.length() > .25:
            moving = true
        if removed.has(id) or not item["counts_for_goal"]:
            continue
        var pos := b.global_position
        if Vector2(pos.x,pos.z).length() > radius and pos.y < top-.12:
            outside_time[id] = float(outside_time[id]) + delta
            if float(outside_time[id]) >= .25:
                removed[id] = true
        else:
            outside_time[id] = 0.0
    if moving:
        still_time = 0.0
    else:
        still_time += delta
    _update_hud()
    if (resolving_time > .8 and still_time > .4) or resolving_time >= 6.0:
        if is_instance_valid(projectile):
            projectile.queue_free()
        projectile = null
        if removed.size() >= int(level["goal"]["required"]):
            state = "victory"
            var used := initial_shots-shots_left
            var stars := 1
            if used <= int(level["stars"]["three_star_max_shots"]):
                stars = 3
            elif used <= int(level["stars"]["two_star_max_shots"]):
                stars = 2
            _update_hud("Level complete! %d stars" % stars)
        elif shots_left == 0:
            state = "defeat"
            _update_hud("Out of shots. Restart!")
        else:
            state = "ready"
            _update_hud("Tap or drag to aim")
