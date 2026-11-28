// Shared by env_vcol / env_wind.
// Vertex colour = sRGB albedo (baked colour + AO), alpha = roughness.
// UV = wood-grain coordinates, UV2.x = grain strength, UV2.y = emission (vcol) or sway weight (wind).
uniform sampler2D grain_tex : hint_default_white, repeat_enable, filter_linear_mipmap;
uniform float grain_amount : hint_range(0.0, 2.0) = 1.0;
uniform float specular_amount : hint_range(0.0, 1.0) = 0.5;
uniform float emission_gain = 1.0;

varying float v_grain;
varying float v_aux;

vec3 srgb_to_linear(vec3 c) {
	return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}
