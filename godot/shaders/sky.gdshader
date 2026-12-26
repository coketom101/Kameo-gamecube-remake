shader_type sky;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 top : source_color = vec3(0.16, 0.42, 0.80);
uniform vec3 mid : source_color = vec3(0.46, 0.72, 0.92);
uniform vec3 low : source_color = vec3(0.90, 0.92, 0.80);
float fb(vec2 p) { return texture(noise_tex, p).r * 0.55 + texture(noise_tex, p * 2.3 + 0.2).r * 0.28 + texture(noise_tex, p * 5.1).r * 0.17; }
void sky() {
	float y = max(EYEDIR.y, 0.0);
	vec3 c = mix(low, mid, smoothstep(0.0, 0.22, y)); c = mix(c, top, smoothstep(0.15, 0.75, y));
	vec2 p = EYEDIR.xz / (y + 0.16) * 0.10;
	float n = fb(p), l = fb(p + LIGHT0_DIRECTION.xz * 0.018);
	float k = smoothstep(0.47, 0.66, n) * smoothstep(0.0, 0.16, y);
	vec3 cl = mix(vec3(0.66, 0.74, 0.86), vec3(1.0, 0.98, 0.93), clamp(0.55 + (n - l) * 5.0, 0.0, 1.0));
	c = mix(c, cl, k * 0.92);
	float s = max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0);
	c += vec3(1.0, 0.85, 0.55) * (pow(s, 900.0) * 6.0 + pow(s, 12.0) * 0.22);
	COLOR = c;
}
