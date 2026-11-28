shader_type spatial;
// Shared opaque material for every Snack Smash product (one draw call per product, no transparency).
// albedo atlas (sRGB) x vertex colour; mask atlas: R = gloss (fake glass / ice / jam depth), G = roughness, B = metallic.
// Works on Mobile and Compatibility renderers.
render_mode cull_back, depth_draw_opaque;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D mask_tex : hint_default_black, filter_linear_mipmap, repeat_disable;
uniform float rim_strength : hint_range(0.0, 2.0) = 0.5;
uniform float glow_strength : hint_range(0.0, 1.0) = 0.16;
uniform float saturation : hint_range(0.5, 1.6) = 1.08;

void fragment() {
	vec3 a = texture(albedo_tex, UV).rgb * COLOR.rgb;
	vec3 m = texture(mask_tex, UV).rgb;
	float l = dot(a, vec3(0.2126, 0.7152, 0.0722));
	a = max(mix(vec3(l), a, saturation), vec3(0.0));
	ALBEDO = a;
	ROUGHNESS = clamp(m.g, 0.16, 1.0);
	METALLIC = m.b;
	SPECULAR = 0.5 - 0.18 * m.r;   // glossy fakes: keep the sun glint, mute the broad sky reflection
	RIM = m.r * rim_strength;
	RIM_TINT = 0.6;
	// fake light transport through glass / ice / jam: a little self-colour so shadowed sides stay juicy
	EMISSION = a * m.r * glow_strength;
}
