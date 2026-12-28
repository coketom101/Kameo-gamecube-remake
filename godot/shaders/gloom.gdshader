shader_type spatial;
// The gloom: rolling violet murk that parts round a light.
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, depth_draw_never;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 centre;
uniform vec3 light_at;
uniform float open = 0.0;
varying vec3 wp;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX += NORMAL * 0.35 * sin(TIME * 0.9 + wp.x * 1.3 + wp.z * 0.9);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec2 q = wp.xz * 0.11 + vec2(wp.y * 0.09);
	float n = texture(noise_tex, q + vec2(TIME * 0.018, 0.0)).r * 0.6 + texture(noise_tex, q * 2.3 - vec2(0.0, TIME * 0.03)).r * 0.4;
	float low = smoothstep(centre.y + 6.0, centre.y + 1.0, wp.y);
	float a = clamp(low * (0.45 + 0.75 * n), 0.0, 1.0) * 0.62;
	float d = distance(wp, light_at);
	a *= 1.0 - open * smoothstep(12.0, 5.0, d + n * 2.0);
	ALBEDO = mix(vec3(0.05, 0.02, 0.10), vec3(0.30, 0.16, 0.42), n) + vec3(1.0, 0.8, 0.45) * open * smoothstep(9.5, 7.0, d) * smoothstep(5.0, 7.0, d) * 0.35;
	ALPHA = a * smoothstep(0.02, 0.65, abs(dot(NORMAL, VIEW)));
}
