shader_type spatial;
// The Y-axis twin of env_spin: things that turn about a vertical axis (a carousel). env_vcol shading without grain.
// Every vertex of one roundabout carries the same pivot:
//   UV = pivot (world x, z), UV2.x = bob phase (0 = rigid part; anything else = a horse that also rides up and
//   down its pole with that phase), UV2.y = emission. The speed is one uniform for the whole material.
// The mesh instance must sit at the world origin (generator buckets do). Only TIME, sin and cos: Mobile + Compatibility.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert, specular_schlick_ggx, world_vertex_coords;
uniform float speed = 0.3;            // rad/s, the sign is the direction
uniform float bob_height = 0.08;      // metres up and down (horses)
uniform float bob_speed = 1.6;
uniform float specular_amount : hint_range(0.0, 1.0) = 0.5;
uniform float emission_gain = 1.0;
varying float v_emit;

vec3 srgb_to_linear(vec3 c) {
	return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}

void vertex() {
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
	v_emit = UV2.y;
	float a = TIME * speed;
	float c = cos(a);
	float s = sin(a);
	vec2 p = VERTEX.xz - UV;
	VERTEX.xz = UV + vec2(c * p.x - s * p.y, s * p.x + c * p.y);
	NORMAL.xz = vec2(c * NORMAL.x - s * NORMAL.z, s * NORMAL.x + c * NORMAL.z);
	VERTEX.y += step(0.0001, UV2.x) * bob_height * sin(TIME * bob_speed + UV2.x * 6.2832);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = COLOR.a;
	SPECULAR = specular_amount;
	EMISSION = COLOR.rgb * v_emit * emission_gain;
}
