shader_type spatial;
// Things riding a conveyor (sweets, belt cleats, lift trays): env_vcol shading without grain + a straight run that
// wraps round. The geometry is modelled at the START of the run; every vertex of one item carries the same numbers:
//   UV.x = phase 0..1 (where on the run the item is at TIME = 0), UV.y = hop height (m, 0 = none), UV2.y = emission.
// `travel` = start -> end of the run (world space, the mesh instance sits at the origin), `rate` = runs per second
// (belt speed / run length). Both ends of the run must be hidden inside a hood: that is where an item wraps.
// Only TIME, fract and sin: works on Mobile and Compatibility, one draw call per run direction.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert, specular_schlick_ggx, world_vertex_coords;
uniform vec3 travel = vec3(1.0, 0.0, 0.0);
uniform float rate = 0.07;
uniform float specular_amount : hint_range(0.0, 1.0) = 0.5;
uniform float emission_gain = 1.0;
varying float v_emit;

vec3 srgb_to_linear(vec3 c) {
	return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}

void vertex() {
	COLOR.rgb = srgb_to_linear(COLOR.rgb);
	v_emit = UV2.y;
	float f = fract(UV.x + TIME * rate);
	VERTEX += travel * f;
	VERTEX.y += UV.y * abs(sin(TIME * 3.0 + UV.x * 40.0));
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = COLOR.a;
	SPECULAR = specular_amount;
	EMISSION = COLOR.rgb * v_emit * emission_gain;
}
