shader_type spatial;
// Seagulls: env_vcol shading + wings that flap in short bursts and glide in between (vertex shader only).
// Model space: beak towards +X, wings along +-Z. UV.x = distance from the wing root (m, 0 on the body),
// UV.y = per-bird phase 0..1.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert, specular_schlick_ggx;
uniform float flap_angle = 0.55;      // radians, half stroke
uniform float flap_speed = 13.0;      // rad/s (~2 beats per second)
uniform float burst_speed = 0.42;     // rad/s: one burst about every 15 s
uniform float specular_amount : hint_range(0.0, 1.0) = 0.4;

vec3 srgb_to_linear(vec3 c) {
	return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}

void vertex() {
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
	float ph = UV.y * 6.2832;
	float burst = smoothstep(0.45, 0.8, sin(TIME * burst_speed + ph));
	float a = flap_angle * burst * sin(TIME * flap_speed + ph * 3.0) + 0.06 * sin(TIME * 1.1 + ph);
	float w = UV.x;
	VERTEX.y += w * sin(a);
	VERTEX.z -= sign(VERTEX.z) * w * (1.0 - cos(a));
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = COLOR.a;
	SPECULAR = specular_amount;
}
