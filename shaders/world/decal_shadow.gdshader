shader_type spatial;
// Baked-looking contact shadow blobs under props (one merged quad mesh). COLOR.a = strength.
render_mode unshaded, blend_mix, depth_draw_never, cull_back, fog_disabled, shadows_disabled;
uniform vec3 shadow_color : source_color = vec3(0.23, 0.10, 0.05);

void fragment() {
	vec2 q = abs(UV * 2.0 - 1.0);
	float d = length(max(q - vec2(0.45), vec2(0.0))) / 0.55;
	float a = 1.0 - smoothstep(0.0, 1.0, d);
	ALBEDO = shadow_color;
	ALPHA = a * a * COLOR.a;
}
