extends Node
## Autoload `CompatTuning`: when the game runs on the Compatibility renderer (OpenGL 3 fallback on old phones),
## the same scenes come out brighter and flatter than on Mobile (Vulkan), because GLES3 lights and tonemaps in a
## different space. This nudges every WorldEnvironment / DirectionalLight3D as it enters the tree so both
## renderers look alike. No effect on the Mobile renderer, physics or gameplay.

const EXPOSURE := 1.0       # multiplies Environment.tonemap_exposure
const CONTRAST := 1.0
const SATURATION := 0.88   # GLES3 comes out over-saturated (red deck)
const SUN_ENERGY := 0.55    # multiplies DirectionalLight3D.light_energy; GLES3 sun reads ~1.8x brighter
## Tuned 2026-11-29 on levels 1/21/41 (lavapipe GLES3 vs Vulkan Mobile). Products/table still read a bit paler than on
## Mobile (material-level, not fixable globally).

var active := false


func _ready() -> void:
	active = str(RenderingServer.get_current_rendering_method()) == "gl_compatibility" \
		or OS.get_environment("SS_FORCE_COMPAT_TUNING") == "1"
	if not active:
		return
	get_tree().node_added.connect(_on_node_added)


func _f(key: String, default_value: float) -> float:
	var v := OS.get_environment(key)   # dev overrides for tuning renders
	return float(v) if v != "" else default_value


func _on_node_added(node: Node) -> void:
	if node is WorldEnvironment:
		var we := node as WorldEnvironment
		if we.environment == null or we.environment.has_meta("compat_tuned"):
			return
		var env := we.environment.duplicate() as Environment
		env.set_meta("compat_tuned", true)
		env.tonemap_exposure *= _f("SS_COMPAT_EXPOSURE", EXPOSURE)
		env.adjustment_enabled = true
		env.adjustment_contrast *= _f("SS_COMPAT_CONTRAST", CONTRAST)
		env.adjustment_saturation *= _f("SS_COMPAT_SATURATION", SATURATION)
		we.environment = env
	elif node is DirectionalLight3D:
		var l := node as DirectionalLight3D
		if not l.has_meta("compat_tuned"):
			l.set_meta("compat_tuned", true)
			l.light_energy *= _f("SS_COMPAT_SUN", SUN_ENERGY)
