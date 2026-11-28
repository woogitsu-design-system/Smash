class_name ProjectileFactory
extends Node3D
## Creates the cannon ball. Speed/mass/variants come from `data/projectile.json`.
## `spawn` either returns a live Projectile that is already in the tree and moving,
## or null — the caller decrements ammo only on a non-null result.

const CONFIG_PATH := "res://data/projectile.json"
const BALL_SCENE := "res://scenes/projectile/Ball.tscn"
const LEGACY_BALL := "res://assets/props/ball.glb"
const VARIANTS: Array[String] = ["normal", "heavy", "burst", "bounce"]

var config: Dictionary = {}
var with_visuals: bool = true
var _ball_packed: PackedScene = null
var _ball_checked: bool = false


func _init() -> void:
	config = load_config()


static func load_config() -> Dictionary:
	var defaults := {
		"base_speed": 15.0, "mass": 0.45, "radius": Arena.BALL_RADIUS, "friction": 0.5, "bounce": 0.25,
		"linear_damp": 0.0, "angular_damp": 0.05, "max_flight_time": 2.5, "aim": {}, "variants": {"normal": {}},
	}
	if FileAccess.file_exists(CONFIG_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(CONFIG_PATH))
		if parsed is Dictionary:
			for k: String in parsed:
				defaults[k] = parsed[k]
	defaults["base_speed"] = clampf(float(defaults["base_speed"]), 4.0, 40.0)
	defaults["mass"] = clampf(float(defaults["mass"]), 0.05, 10.0)
	defaults["radius"] = clampf(float(defaults["radius"]), 0.03, 0.5)
	return defaults


## Launch speed for an energy multiplier (velocity scales with sqrt(energy), GDD §5).
func launch_speed(energy_multiplier: float) -> float:
	return float(config["base_speed"]) * sqrt(maxf(energy_multiplier, 0.01))


func has_variant(variant: String) -> bool:
	return (config.get("variants", {}) as Dictionary).has(variant)


func spawn(origin: Vector3, velocity: Vector3, variant: String = "normal") -> Projectile:
	if not is_inside_tree():
		return null
	if not velocity.is_finite() or velocity.length_squared() < 0.01 or not origin.is_finite():
		return null
	if not has_variant(variant):
		variant = "normal"
	var p := Projectile.new()
	p.setup(config, variant, float(config["radius"]), _make_visual(variant))
	p.launch_speed = velocity.length()
	p.position = origin
	add_child(p)
	p.global_position = origin
	p.linear_velocity = velocity
	p.reset_physics_interpolation()
	return p


func _make_visual(variant: String) -> Node3D:
	if not with_visuals:
		return null
	if not _ball_checked:
		_ball_checked = true
		for path: String in [BALL_SCENE, LEGACY_BALL]:
			if ResourceLoader.exists(path):
				_ball_packed = load(path) as PackedScene
				if _ball_packed != null:
					break
	if _ball_packed != null:
		var inst := _ball_packed.instantiate() as Node3D
		if inst != null:
			if inst.has_method("set_variant"):
				inst.call("set_variant", variant)
			return inst
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = float(config["radius"])
	sm.height = sm.radius * 2.0
	sm.radial_segments = 20
	sm.rings = 10
	mi.mesh = sm
	var mat := StandardMaterial3D.new()
	mat.albedo_color = {"heavy": Color("#3a4a5c"), "burst": Color("#f7c34f"), "bounce": Color("#6ead46")}.get(variant, Color("#e76a51"))
	mat.roughness = 0.35
	mi.material_override = mat
	return mi
