shader_type spatial;
// Polished (varnished) plank deck, e.g. the Alpine station platform. Same vertex-colour conventions as env_vcol
// (COLOR = sRGB albedo, alpha = roughness, UV = grain coords, UV2.x = grain strength, UV2.y = emission) plus a
// clear-coat style gloss: the grain modulates the roughness and a view-dependent sheen (strongest at grazing
// angles, broken into soft streaks that run away from the camera) fakes the reflections of the bright sky.
// No screen / depth textures: works on Mobile and Compatibility.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert, specular_schlick_ggx;
#include "env_common.gdshaderinc"
uniform vec3 sheen_color : source_color = vec3(1.0, 0.93, 0.82);
uniform float sheen_amount : hint_range(0.0, 2.0) = 0.4;
uniform float sheen_power : hint_range(1.0, 8.0) = 3.5;
uniform float streak_scale = 1.0;
uniform float streak_amount : hint_range(0.0, 1.0) = 0.65;
varying vec3 v_world;

void vertex() {
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
	v_grain = UV2.x * grain_amount;
	v_aux = UV2.y;
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float g = texture(grain_tex, UV).r * 2.0;
	vec3 a = COLOR.rgb * mix(1.0, g, v_grain);
	ALBEDO = a;
	ROUGHNESS = clamp(COLOR.a * mix(0.8, 1.25, clamp(g * 0.5, 0.0, 1.0)), 0.04, 1.0);
	SPECULAR = specular_amount;
	float ndv = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	float fres = pow(1.0 - ndv, sheen_power);
	// broad soft streaks that run away from the camera (the grain texture is stretched along U)
	float streak = texture(grain_tex, vec2(v_world.z * 0.012, v_world.x * 0.075) * streak_scale).r;
	float streak2 = texture(grain_tex, vec2(v_world.z * 0.02 + 0.37, v_world.x * 0.19 + 0.2) * streak_scale).r;
	streak = smoothstep(0.38, 0.62, streak * 0.6 + streak2 * 0.4);
	EMISSION = a * v_aux * emission_gain + sheen_color * fres * sheen_amount * mix(1.0, streak, streak_amount);
}
