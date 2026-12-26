shader_type spatial;
// A beam of light through the leaves, brightest down its middle.
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
uniform vec3 tint : source_color = vec3(1.0, 0.92, 0.65);
uniform float power = 0.16;
uniform float seed = 0.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float side = pow(1.0 - abs(UV.x - 0.5) * 2.0, 1.6), streaks = 0.65 + 0.35 * sin(UV.x * 21.0 + seed * 7.0 + TIME * 0.25) * sin(UV.x * 9.0 - TIME * 0.17);
	float ends = smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.55, UV.y);
	ALBEDO = tint; ALPHA = side * ends * streaks * power * (0.75 + 0.25 * sin(TIME * 0.6 + seed)) * smoothstep(1.5, 7.0, distance(wp, CAMERA_POSITION_WORLD));
}
