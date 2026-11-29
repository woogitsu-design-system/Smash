shader_type spatial;
// Additive camera-facing glow sprite for bulbs / lanterns (MultiMesh of quads). Works on Mobile + Compatibility.
// Optional per-instance custom data: INSTANCE_CUSTOM.xy = (drop, phase) of a swinging lantern (env_sway.gdshaderinc);
// without custom data the sprite stays put.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
uniform float intensity = 0.95;
uniform float pulse = 0.08;
#include "env_sway.gdshaderinc"
varying float v_phase;

void vertex() {
	vec3 origin = MODEL_MATRIX[3].xyz + sway_offset(INSTANCE_CUSTOM.x, INSTANCE_CUSTOM.y, TIME);
	float sc = length(MODEL_MATRIX[0].xyz);
	v_phase = origin.x * 3.1 + origin.z * 1.7;
	vec3 right = INV_VIEW_MATRIX[0].xyz;
	vec3 up = INV_VIEW_MATRIX[1].xyz;
	vec3 wp = origin + (right * VERTEX.x + up * VERTEX.y) * sc;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
}

void fragment() {
	float d = length(UV * 2.0 - 1.0);
	float a = pow(max(1.0 - d, 0.0), 2.2);
	float tw = 1.0 + pulse * sin(TIME * 2.0 + v_phase);
	ALBEDO = COLOR.rgb * a * intensity * tw;
}
