shader_type spatial;
// Fluffy toy clouds: unshaded, lit by a wrapped sun term + sky tint from below. Vertex alpha = haze amount.
render_mode unshaded, cull_back, depth_draw_opaque, fog_disabled;
uniform vec3 lit_color : source_color = vec3(1.0, 1.0, 1.0);
uniform vec3 shade_color : source_color = vec3(0.72, 0.84, 0.97);
uniform vec3 haze_color : source_color = vec3(0.66, 0.87, 0.98);
uniform vec3 sun_dir = vec3(-0.5, 0.7, 0.4);
uniform float drift_speed = 0.15;
varying vec3 v_n;
varying float v_haze;

void vertex() {
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	v_haze = COLOR.a;
	VERTEX.x += TIME * drift_speed;
}

void fragment() {
	vec3 n = normalize(v_n);
	float l = dot(n, normalize(sun_dir)) * 0.5 + 0.5;
	l = smoothstep(0.15, 0.85, l * 0.75 + (n.y * 0.5 + 0.5) * 0.35);
	vec3 c = mix(shade_color, lit_color, l) * COLOR.rgb;
	ALBEDO = mix(c, haze_color, v_haze);
}
