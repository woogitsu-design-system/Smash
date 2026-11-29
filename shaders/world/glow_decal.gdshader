shader_type spatial;
// Additive pool of warm light on the floor / a wall under a lamp (merged quads). COLOR.rgb = tint, COLOR.a = strength.
render_mode unshaded, blend_add, depth_draw_never, cull_back, fog_disabled, shadows_disabled;
uniform float intensity = 0.6;

void fragment() {
	float d = length(UV * 2.0 - 1.0);
	float a = pow(max(1.0 - d, 0.0), 1.8);
	ALBEDO = COLOR.rgb * (a * intensity * COLOR.a);
}
