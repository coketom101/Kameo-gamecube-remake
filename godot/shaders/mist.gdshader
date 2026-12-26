shader_type spatial;
// Mist that lies over a boss's arena and thickens when the fight starts.
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, depth_draw_never;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 tint : source_color = vec3(0.25, 0.75, 0.70);
uniform float rise = 0.0;
uniform float layer = 0.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 q = wp.xz * 0.055 + vec2(layer * 0.37);
	float n = texture(noise_tex, q + vec2(TIME * 0.010, TIME * 0.006)).r * 0.6 + texture(noise_tex, q * 2.7 - vec2(TIME * 0.016, 0.0)).r * 0.4;
	float edge = smoothstep(1.0, 0.45, length(UV - 0.5) * 2.0);
	float near = smoothstep(1.0, 5.0, distance(wp, CAMERA_POSITION_WORLD));
	ALBEDO = mix(tint * 0.55, tint * 1.25 + vec3(0.12), n);
	ALPHA = smoothstep(0.34, 0.80, n + 0.04 * rise) * edge * near * (0.20 + 0.20 * rise) * (1.0 - layer * 0.18);
}
