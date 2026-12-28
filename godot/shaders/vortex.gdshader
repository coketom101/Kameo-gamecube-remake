shader_type canvas_item;
// The tunnel a wild creature is pulled into: rainbow bands swirling round a dark heart.
uniform float aspect = 1.78;
uniform float pull = 0.0;
uniform float open = 1.0;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
void fragment() {
	vec2 p = (UV - 0.5) * vec2(aspect, 1.0) * 2.0;
	float d = length(p), a = atan(p.y, p.x);
	float z = 0.55 / (d + 0.06);
	float t = TIME * (1.0 + pull);
	float n = texture(noise_tex, vec2(a / 6.2832 * 3.0 + z * 0.15, z * 0.35 - t * 0.35)).r;
	float band = a * 3.0 + z * 4.5 - t * 3.2 + n * 2.2;
	vec3 c = 0.5 + 0.5 * cos(band + vec3(0.0, 2.1, 4.2));
	c = mix(c, vec3(0.80, 0.70, 1.0), 0.18 + 0.25 * n);
	float streak = pow(0.5 + 0.5 * sin(a * 9.0 + z * 9.0 - t * 5.0 + n * 5.0), 6.0);
	c += streak * 0.35;
	float heart = smoothstep(0.46, 0.16, d);
	c = mix(c, vec3(0.03, 0.0, 0.07), heart);
	c += vec3(1.0, 0.92, 0.6) * smoothstep(0.05, 0.0, abs(d - 0.44)) * (0.35 + 0.65 * pull);
	c *= 1.0 - 0.25 * smoothstep(0.9, 1.9, d);
	COLOR = vec4(c, smoothstep(d * 0.5 + 0.1, d * 0.5 - 0.1, open * 1.3) < 0.5 ? 1.0 : 0.0);
}
