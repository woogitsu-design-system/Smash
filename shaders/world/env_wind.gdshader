shader_type spatial;
// Foliage, flags, flowers: same shading as env_vcol + cheap vertex sway. Double sided geometry is authored,
// so culling stays on. UV2.y = sway weight in metres.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert, specular_schlick_ggx, world_vertex_coords;
#include "env_common.gdshaderinc"
uniform float wind_speed = 1.3;
uniform vec2 wind_dir = vec2(0.8, 0.6);
uniform float translucency : hint_range(0.0, 1.0) = 0.12;

void vertex() {
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
	v_grain = UV2.x * grain_amount;
	vec3 wp = VERTEX;
	float ph = dot(wp.xz, vec2(0.9, 0.7)) + wp.y * 0.6;
	float s = sin(TIME * wind_speed + ph) + 0.5 * sin(TIME * wind_speed * 2.3 + ph * 1.7);
	vec3 off = vec3(wind_dir.x, 0.25, wind_dir.y) * (s * UV2.y);
	VERTEX += off;
	v_aux = 0.0;
}

void fragment() {
	float g = texture(grain_tex, UV).r * 2.0;
	vec3 a = COLOR.rgb * mix(1.0, g, v_grain);
	ALBEDO = a;
	ROUGHNESS = COLOR.a;
	SPECULAR = specular_amount * 0.6;
	EMISSION = a * translucency;
}
