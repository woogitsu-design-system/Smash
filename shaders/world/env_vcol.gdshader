shader_type spatial;
// Static scenery: one material for (almost) everything opaque in a world.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert, specular_schlick_ggx;
#include "env_common.gdshaderinc"

void vertex() {
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
	v_grain = UV2.x * grain_amount;
	v_aux = UV2.y;
}

void fragment() {
	float g = texture(grain_tex, UV).r * 2.0;
	vec3 a = COLOR.rgb * mix(1.0, g, v_grain);
	ALBEDO = a;
	ROUGHNESS = COLOR.a;
	SPECULAR = specular_amount;
	EMISSION = a * v_aux * emission_gain;
}
