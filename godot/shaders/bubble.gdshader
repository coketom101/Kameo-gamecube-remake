shader_type spatial;
// The shield some powers put round Fenna: clear in the middle, bright at the rim, with slow bands of light.
render_mode blend_add, unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform vec3 color : source_color = vec3(0.6, 0.85, 1.0);
void fragment() {
	float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float band = 0.5 + 0.5 * sin(UV.y * 26.0 - TIME * 3.0 + sin(UV.x * 12.566 + TIME) * 1.6);
	ALBEDO = color * (pow(f, 2.6) * 1.5 + 0.07 + 0.10 * band * f);
}
