// Shared by env_swing (meshes, bulb instances) and halo (glow sprites) so a lantern, its bulb and its glow can
// never drift apart. A hanging thing is described by two numbers:
//   drop  = metres below its hook (0 at the hook; for a string of lights: how far the wire sags below the chord)
//   phase = k + f : k = 0..15 picks the swing direction (k * 22.5 deg around Y), f = 0..1 the time offset / tempo
// The swing is a small-angle pendulum written as a shear, so no pivot position is needed. Plain sines of TIME:
// works on Mobile and Compatibility, costs nothing measurable.
const float SWAY_ANGLE = 0.075;   // radians at the widest point (~4 deg): "slightly"
const float SWAY_SPEED = 1.5;

vec3 sway_offset(float drop, float phase, float t) {
	float k = floor(phase);
	float f = phase - k;
	float w = SWAY_SPEED * (0.85 + 0.3 * fract(f * 7.31));
	float a = SWAY_ANGLE * (0.72 * sin(t * w + f * 6.2832) + 0.28 * sin(t * w * 1.83 + f * 17.0));
	float h = k * 0.3927;
	return vec3(cos(h) * sin(a), 1.0 - cos(a), sin(h) * sin(a)) * drop;
}
