shader_type sky;
// Stylised clear-day sky: zenith -> horizon gradient, soft horizon haze band, warm sun disc + glow.
// Cloud shapes are real meshes in the scene (see cloud.gdshader).
uniform vec3 zenith_color : source_color = vec3(0.10, 0.42, 0.90);
uniform vec3 mid_color : source_color = vec3(0.25, 0.62, 0.96);
uniform vec3 horizon_color : source_color = vec3(0.66, 0.87, 0.98);
uniform vec3 ground_color : source_color = vec3(0.35, 0.60, 0.80);
uniform vec3 sun_color : source_color = vec3(1.0, 0.95, 0.8);
uniform float sun_size = 0.035;
uniform float sun_glow = 0.35;
uniform float energy = 1.0;

void sky() {
	float y = EYEDIR.y;
	float t = clamp(y, 0.0, 1.0);
	vec3 c = mix(horizon_color, mid_color, smoothstep(0.0, 0.22, t));
	c = mix(c, zenith_color, smoothstep(0.15, 0.75, t));
	c = mix(c, ground_color, smoothstep(0.0, -0.25, y));
	if (LIGHT0_ENABLED) {
		float d = distance(EYEDIR, LIGHT0_DIRECTION);
		c += sun_color * smoothstep(sun_size, sun_size * 0.6, d) * 2.0;
		c += sun_color * sun_glow * exp(-d * 5.0);
	}
	COLOR = c * energy;
}
