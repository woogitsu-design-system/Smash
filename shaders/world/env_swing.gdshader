shader_type spatial;
// Hanging lanterns and strings of lights: env_vcol shading (no grain) + the shared pendulum sway.
// Meshes: UV.x = drop below the hook (m), UV.y = phase (see env_sway.gdshaderinc), UV2.y = emission.
// MultiMesh instances (bulbs): the mesh UVs are 0 and INSTANCE_CUSTOM.xy carries (drop, phase) of the instance.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert, specular_schlick_ggx, world_vertex_coords;
#include "env_sway.gdshaderinc"
uniform float specular_amount : hint_range(0.0, 1.0) = 0.5;
uniform float emission_gain = 1.0;
varying float v_emit;

vec3 srgb_to_linear(vec3 c) {
	return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}

void vertex() {
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
	v_emit = UV2.y;
	VERTEX += sway_offset(UV.x + INSTANCE_CUSTOM.x, UV.y + INSTANCE_CUSTOM.y, TIME);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = COLOR.a;
	SPECULAR = specular_amount;
	EMISSION = COLOR.rgb * v_emit * emission_gain;
}
