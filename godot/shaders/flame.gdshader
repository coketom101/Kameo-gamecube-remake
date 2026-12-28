shader_type spatial;
// Living fire on Emberclaw's mane and tail: the solid flame shapes are eaten away by rising noise and glow from the core.
render_mode unshaded, cull_back, shadows_disabled;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
varying vec3 wp;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float s = sin(TIME * 9.0 + wp.y * 14.0 + wp.x * 6.0) * 0.5 + sin(TIME * 14.0 + wp.z * 17.0) * 0.5;
	VERTEX += NORMAL * (0.012 + 0.022 * s);
}
void fragment() {
	float core = pow(clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 1.3);
	vec2 q = vec2(wp.x + wp.z, wp.y);
	float n = texture(noise_tex, q * vec2(1.1, 0.55) - vec2(0.0, TIME * 0.75)).r * 0.6 + texture(noise_tex, q * vec2(2.6, 1.3) - vec2(0.1, TIME * 1.35)).r * 0.4;
	float heat = core * 1.15 + (n - 0.5) * 1.3;
	if (heat < 0.30) discard;
	vec3 c = mix(vec3(0.95, 0.10, 0.01), vec3(1.0, 0.42, 0.04), smoothstep(0.30, 0.62, heat));
	c = mix(c, vec3(1.0, 0.86, 0.42), smoothstep(0.65, 1.15, heat));
	ALBEDO = c * (1.1 + 1.1 * smoothstep(0.4, 1.2, heat));
}
