shader_type spatial;
// Small boats and buoys far out on the water: env_vcol shading + bob, roll and a slow drift, all in the vertex
// shader (one draw call for the whole fleet, no script). Every vertex of one boat carries the same numbers:
//   UV.x = phase 0..1, UV.y = drift amplitude (m) along the boat's heading, UV2.x = heading (radians around Y,
//   0 = +X, towards -Z for positive angles), UV2.y = bob height (m).
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert, specular_schlick_ggx, world_vertex_coords;
uniform float water_y = -1.1;
uniform float bob_speed = 0.9;
uniform float roll_angle = 0.035;     // radians: the mast tip leans this much
uniform float drift_speed = 0.075;    // rad/s: one way in ~40 s
uniform float specular_amount : hint_range(0.0, 1.0) = 0.5;

vec3 srgb_to_linear(vec3 c) {
	return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}

void vertex() {
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
	float ph = UV.x * 6.2832;
	vec2 fwd = vec2(cos(UV2.x), -sin(UV2.x));
	vec2 side = vec2(-fwd.y, fwd.x);
	float roll = roll_angle * sin(TIME * bob_speed * 0.8 + ph * 2.0);
	float drift = UV.y * sin(TIME * drift_speed * (0.8 + 0.4 * UV.x) + ph);
	VERTEX.xz += fwd * drift + side * (roll * (VERTEX.y - water_y));
	VERTEX.y += UV2.y * sin(TIME * bob_speed + ph * 3.0);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = COLOR.a;
	SPECULAR = specular_amount;
}
