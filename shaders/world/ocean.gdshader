shader_type spatial;
// Cheap stylised sea: no SSR, no depth/screen textures, one tiling noise texture.
// Colour ramps from turquoise (near) to deep blue (far) and into the horizon haze; scrolling noise gives
// soft swell bands, thin foam squiggles and twinkling sun sparkles.
render_mode unshaded, cull_back, depth_draw_opaque, fog_disabled, world_vertex_coords;

uniform sampler2D noise_tex : hint_default_white, repeat_enable, filter_linear_mipmap;
uniform vec3 near_color : source_color = vec3(0.10, 0.72, 0.82);
uniform vec3 mid_color : source_color = vec3(0.05, 0.50, 0.85);
uniform vec3 far_color : source_color = vec3(0.04, 0.33, 0.74);
uniform vec3 horizon_color : source_color = vec3(0.55, 0.80, 0.95);
uniform vec3 foam_color : source_color = vec3(1.0, 1.0, 1.0);
uniform vec3 sparkle_color : source_color = vec3(1.0, 0.98, 0.9);
uniform float near_dist = 14.0;
uniform float mid_dist = 45.0;
uniform float far_dist = 160.0;
uniform float haze_start = 120.0;
uniform float haze_end = 420.0;
uniform float wave_scale = 0.045;
uniform float foam_amount : hint_range(0.0, 1.0) = 0.55;
uniform float sparkle_amount : hint_range(0.0, 2.0) = 1.0;
uniform float sparkle_scale = 1.0;                 // > 1 = smaller, denser glints
uniform float sparkle_threshold : hint_range(0.3, 0.9) = 0.5;   // higher = fewer glints
uniform float patch_contrast : hint_range(0.0, 1.0) = 0.26;      // light / dark swell patches
uniform float swell_height = 0.05;
uniform vec2 sun_xz = vec2(-0.6, 0.3);          // direction (on the water plane) towards the sun glitter path
uniform vec4 shore_a = vec4(0.0, 0.0, 0.0, 0.0); // xz centre, radius, strength : foam ring around an island
uniform vec4 shore_b = vec4(0.0, 0.0, 0.0, 0.0);

varying vec3 v_world;

void vertex() {
	vec3 wp = VERTEX;
	wp.y += sin(wp.x * 0.35 + TIME * 0.9) * cos(wp.z * 0.28 + TIME * 0.7) * swell_height;
	VERTEX = wp;
	v_world = wp;
}

float shore(vec4 s, vec2 p, float n) {
	float d = length(p - s.xy) - s.z;
	float ring = smoothstep(2.6, 0.0, d + n * 1.6 - 0.4 + 0.5 * sin(TIME * 0.8 - d * 1.5));
	return ring * s.w * step(0.001, s.w);
}

void fragment() {
	vec3 cam = CAMERA_POSITION_WORLD;
	vec2 p = v_world.xz;
	float dist = length(v_world - cam);
	float t = TIME;
	vec2 uv = p * wave_scale;
	float n1 = texture(noise_tex, uv + vec2(t * 0.012, t * 0.008)).r;
	float n2 = texture(noise_tex, uv * 1.9 + vec2(-t * 0.015, t * 0.011)).g;
	float n3 = texture(noise_tex, uv * 0.35 + vec2(t * 0.004, -t * 0.003)).b;
	float n = n1 * 0.6 + n2 * 0.4;

	vec3 c = mix(near_color, mid_color, smoothstep(near_dist, mid_dist, dist));
	c = mix(c, far_color, smoothstep(mid_dist, far_dist, dist));
	// broad swell patches: lighter / darker water
	c *= 1.0 - patch_contrast * 0.46 + patch_contrast * n3;
	c += (n - 0.5) * 0.10;

	// thin foam squiggles where the two noise layers cross (fade out with distance)
	float line = 1.0 - smoothstep(0.0, 0.035, abs(n1 - n2));
	float foam = line * smoothstep(0.42, 0.62, n3 + 0.15) * foam_amount;
	foam *= 1.0 - smoothstep(60.0, 150.0, dist);
	foam += shore(shore_a, p, n) + shore(shore_b, p, n);
	c = mix(c, foam_color, clamp(foam, 0.0, 1.0) * 0.85);

	// sparkles: tiny cells that light up briefly, denser along the sun path
	vec2 suv = p * 0.9 * sparkle_scale;
	float s1 = texture(noise_tex, suv * 0.21 + vec2(t * 0.05, 0.0)).r;
	float s2 = texture(noise_tex, suv * 0.17 - vec2(0.0, t * 0.06)).g;
	float sp = smoothstep(sparkle_threshold, sparkle_threshold + 0.06, s1 * s2 * 2.0);
	vec2 to_cam = normalize(p - cam.xz + vec2(0.0001));
	float path = pow(max(dot(to_cam, normalize(-sun_xz)), 0.0), 6.0);
	sp *= (0.35 + 1.6 * path) * sparkle_amount * smoothstep(6.0, 20.0, dist) * (1.0 - smoothstep(150.0, 300.0, dist));
	c += sparkle_color * sp;

	// horizon haze
	c = mix(c, horizon_color, smoothstep(haze_start, haze_end, dist) * 0.92);
	ALBEDO = c;
}
