extends Node
## Scene navigation with an iris-wipe transition (autoload "Router"), global Android back-button
## dispatch and a small toast. Public API (keep stable):
##   current_level_id, play_level(), go_to_map(), go_to_workshop(), reload_level()
signal scene_changed(path: String)

const GAMEPLAY_SCENE := "res://scenes/gameplay/Gameplay.tscn"
const MAP_SCENE := "res://scenes/menu/MainMenu.tscn"
const WORKSHOP_SCENE := "res://scenes/menu/Workshop.tscn"
const LEVEL_FILE := "res://data/levels/level_%02d.json"

const WIPE_SHADER := "
shader_type canvas_item;
uniform float progress : hint_range(0.0, 1.0) = 0.0;   // 0 = fully open, 1 = fully covered
uniform vec2 aspect = vec2(1.0, 1.78);
uniform vec4 ring_color : source_color = vec4(0.96, 0.54, 0.12, 1.0);
void fragment() {
	vec2 p = (UV - vec2(0.5)) * aspect;
	float max_r = length(aspect) * 0.5 + 0.06;
	float r = (1.0 - progress) * max_r;
	float d = length(p);
	float cover = smoothstep(r - 0.004, r + 0.004, d);
	float ring = smoothstep(r - 0.004, r + 0.004, d) * (1.0 - smoothstep(r + 0.022, r + 0.03, d));
	vec3 col = mix(COLOR.rgb, ring_color.rgb, ring * step(0.001, progress) * step(progress, 0.999));
	COLOR = vec4(col, cover * step(0.0005, progress));
}
"

var current_level_id: int = 1
## World page the map should open on ("" = the world of the current level).
var map_world_hint: String = ""

var _layer: CanvasLayer
var _wipe: ColorRect
var _wipe_material: ShaderMaterial
var _spinner: TextureRect
var _toast: PanelContainer
var _toast_label: Label
var _toast_tween: Tween
var _busy: bool = false
var _back_handlers: Array[Dictionary] = []     ## [{owner: Node, handler: Callable}]

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().quit_on_go_back = false
	_build_overlay()

func _build_overlay() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 120
	add_child(_layer)
	_wipe = ColorRect.new()
	_wipe.color = UIKit.NAVY
	_wipe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_wipe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var shader := Shader.new()
	shader.code = WIPE_SHADER
	_wipe_material = ShaderMaterial.new()
	_wipe_material.shader = shader
	_wipe.material = _wipe_material
	_layer.add_child(_wipe)
	_spinner = UIKit.icon_rect("ball", 150)
	_spinner.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_spinner.position -= Vector2(75, 75)
	_spinner.pivot_offset = Vector2(75, 75)
	_spinner.modulate.a = 0.0
	_layer.add_child(_spinner)
	_toast = UIKit.panel("navy", 36, 8, 36, 14)
	_toast.visible = false
	_toast_label = UIKit.label("", 38)
	_toast_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_toast_label.custom_minimum_size = Vector2(520, 0)
	_toast.add_child(_toast_label)
	_layer.add_child(_toast)

func _process(delta: float) -> void:
	if _spinner != null and _spinner.modulate.a > 0.0:
		_spinner.rotation += delta * 5.0

# ---- public navigation -------------------------------------------------------------------------
func is_transitioning() -> bool:
	return _busy

func play_level(level_id: int) -> void:
	if _busy:
		return
	if not ResourceLoader.exists(GAMEPLAY_SCENE) or not FileAccess.file_exists(LEVEL_FILE % level_id):
		toast(tr("TOAST_LEVEL_SOON"))
		AudioService.play_ui("error")
		return
	current_level_id = level_id
	map_world_hint = ""
	_change_scene(GAMEPLAY_SCENE)

func go_to_map() -> void:
	_change_scene(MAP_SCENE)

func go_to_workshop() -> void:
	_change_scene(WORKSHOP_SCENE if ResourceLoader.exists(WORKSHOP_SCENE) else MAP_SCENE)

func reload_level() -> void:
	if _busy:
		return
	_change_scene(GAMEPLAY_SCENE)

func go_to(scene_path: String) -> void:
	_change_scene(scene_path)

## Quits on platforms where that is allowed (never on iOS).
func can_quit() -> bool:
	return OS.get_name() != "iOS" and not OS.has_feature("web")

func quit_game() -> void:
	if not can_quit():
		return
	Profile.flush()
	Settings.flush()
	get_tree().quit()

# ---- back button -------------------------------------------------------------------------------
## Registers a back handler owned by `owner` (auto-removed when the node leaves the tree).
## The newest handler is asked first; it returns true when it consumed the back press.
func push_back_handler(owner: Node, handler: Callable) -> void:
	_back_handlers.append({"owner": owner, "handler": handler})
	if not owner.tree_exiting.is_connected(_drop_handlers_of.bind(owner)):
		owner.tree_exiting.connect(_drop_handlers_of.bind(owner), CONNECT_ONE_SHOT)

func pop_back_handler(owner: Node) -> void:
	for i in range(_back_handlers.size() - 1, -1, -1):
		if _back_handlers[i].owner == owner:
			_back_handlers.remove_at(i)
			return

func _drop_handlers_of(owner: Node) -> void:
	_back_handlers = _back_handlers.filter(func(h: Dictionary) -> bool: return h.owner != owner)

func handle_back() -> bool:
	if _busy:
		return true
	for i in range(_back_handlers.size() - 1, -1, -1):
		var h: Dictionary = _back_handlers[i]
		if not is_instance_valid(h.owner) or not (h.owner as Node).is_inside_tree():
			_back_handlers.remove_at(i)
			continue
		if not (h.handler as Callable).is_valid():
			continue
		if bool((h.handler as Callable).call()):
			return true
	return false

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		handle_back()

func _unhandled_input(event: InputEvent) -> void:
	# Desktop equivalent of the Android back button.
	if event.is_action_pressed("ui_cancel") and not event.is_echo():
		if handle_back():
			get_viewport().set_input_as_handled()

# ---- toast -------------------------------------------------------------------------------------
func toast(text: String, seconds: float = 1.8) -> void:
	_toast_label.text = text
	_toast.visible = true
	_toast.reset_size()
	var view := _toast.get_viewport_rect().size
	_toast.position = Vector2((view.x - _toast.size.x) * 0.5, view.y * 0.68)
	_toast.pivot_offset = _toast.size * 0.5
	if _toast_tween != null:
		_toast_tween.kill()
	_toast.modulate.a = 0.0
	_toast.scale = Vector2(0.8, 0.8)
	_toast_tween = create_tween().set_ignore_time_scale(true)
	_toast_tween.tween_property(_toast, "modulate:a", 1.0, 0.12)
	_toast_tween.parallel().tween_property(_toast, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_toast_tween.tween_interval(seconds)
	_toast_tween.tween_property(_toast, "modulate:a", 0.0, 0.25)
	_toast_tween.tween_callback(_toast.hide)

# ---- transition --------------------------------------------------------------------------------
func _set_wipe(value: float) -> void:
	_wipe_material.set_shader_parameter("progress", value)

func _animate_wipe(from: float, to: float, duration: float) -> void:
	var view := _wipe.get_viewport_rect().size
	_wipe_material.set_shader_parameter("aspect", Vector2(1.0, view.y / maxf(1.0, view.x)))
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_method(_set_wipe, from, to, duration).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.parallel().tween_property(_spinner, "modulate:a", 1.0 if to > from else 0.0, duration * 0.6) \
		.set_delay(duration * 0.4 if to > from else 0.0)
	await tw.finished

func _change_scene(path: String) -> void:
	if _busy:
		return
	if not ResourceLoader.exists(path):
		toast(tr("TOAST_LEVEL_SOON"))
		return
	_busy = true
	_wipe.mouse_filter = Control.MOUSE_FILTER_STOP      # swallow taps during the transition
	await _animate_wipe(0.0, 1.0, 0.32)
	var tree := get_tree()
	tree.paused = false
	Engine.time_scale = 1.0
	var packed: PackedScene = null
	if ResourceLoader.load_threaded_request(path) == OK:
		while true:
			var status := ResourceLoader.load_threaded_get_status(path)
			if status == ResourceLoader.THREAD_LOAD_LOADED:
				packed = ResourceLoader.load_threaded_get(path) as PackedScene
				break
			if status != ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				break
			await tree.process_frame
	if packed == null:
		packed = load(path) as PackedScene
	if packed == null:
		push_error("Router: cannot load scene %s" % path)
		toast(tr("TOAST_LEVEL_SOON"))
	else:
		tree.change_scene_to_packed(packed)
		await tree.process_frame
		await tree.process_frame
		scene_changed.emit(path)
	await _animate_wipe(1.0, 0.0, 0.38)
	_wipe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_busy = false
