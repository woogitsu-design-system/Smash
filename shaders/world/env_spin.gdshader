shader_type spatial;
// Things that turn about the world Z axis (they face the camera): gears, lollipop swirls, fan wheels.
// env_vcol shading without grain; every vertex of one wheel carries the same numbers:
//   UV = pivot (world x, y), UV2.x = angular speed (rad/s, the sign is the direction), UV2.y = emission.
// The mesh instance must sit at the world origin (generator buckets do). Only TIME, sin and cos: Mobile + Compatibility.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert, specular_schlick_ggx, world_vertex_coords;
uniform float specular_amount : hint_range(0.0, 1.0) = 0.5;
uniform float emission_gain = 1.0;
uniform float speed_scale = 1.0;
varying float v_emit;

vec3 srgb_to_linear(vec3 c) {
	return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}

void vertex() {
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
	v_emit = UV2.y;
	float a = TIME * UV2.x * speed_scale;
	float c = cos(a);
	float s = sin(a);
	vec2 p = VERTEX.xy - UV;
	VERTEX.xy = UV + vec2(c * p.x - s * p.y, s * p.x + c * p.y);
	NORMAL.xy = vec2(c * NORMAL.x - s * NORMAL.y, s * NORMAL.x + c * NORMAL.y);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = COLOR.a;
	SPECULAR = specular_amount;
	EMISSION = COLOR.rgb * v_emit * emission_gain;
}
