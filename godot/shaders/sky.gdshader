shader_type sky;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 top : source_color = vec3(0.16, 0.42, 0.80);
uniform vec3 mid : source_color = vec3(0.46, 0.72, 0.92);
uniform vec3 moon_dir = vec3(-0.30, 0.31, -0.90);
uniform float night = 0.0;  // 1: stars and a big moon where the light comes from
uniform vec3 low : source_color = vec3(0.90, 0.92, 0.80);
float fb(vec2 p) { return texture(noise_tex, p).r * 0.55 + texture(noise_tex, p * 2.3 + 0.2).r * 0.28 + texture(noise_tex, p * 5.1).r * 0.17; }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
// Stars on the faces of a cube, one at most in each cell.
float stars(vec3 d, float n) {
	vec3 a = abs(d); vec2 uv; float f = 0.0;
	if (a.x > a.y && a.x > a.z) { uv = d.yz / a.x; f = 1.0 + step(0.0, d.x); } else if (a.y > a.z) { uv = d.xz / a.y; f = 3.0 + step(0.0, d.y); } else { uv = d.xy / a.z; f = 5.0 + step(0.0, d.z); }
	vec2 g = floor(uv * n), q = fract(uv * n) - 0.5; float r = h2(g + f * 17.0); vec2 o = vec2(h2(g + 3.1 + f), h2(g + 7.7 + f)) - 0.5;
	return smoothstep(0.86, 1.0, r) * smoothstep(0.10 + 0.10 * r * r, 0.0, length(q - o * 0.7)) * (0.75 + 0.25 * sin(TIME * (1.0 + r * 3.0) + r * 40.0));
}
void sky() {
	float y = max(EYEDIR.y, 0.0);
	vec3 c = mix(low, mid, smoothstep(0.0, 0.22, y)); c = mix(c, top, smoothstep(0.15, 0.75, y));
	vec2 p = EYEDIR.xz / (y + 0.16) * 0.10;
	float n = fb(p), l = fb(p + LIGHT0_DIRECTION.xz * 0.018);
	float k = smoothstep(0.47, 0.66, n) * smoothstep(0.0, 0.16, y);
	if (night > 0.0) { c += (vec3(0.80, 0.88, 1.0) * stars(EYEDIR, 42.0) * 1.5 + vec3(1.0, 0.92, 0.80) * stars(EYEDIR.zxy, 90.0) * 0.6) * smoothstep(0.02, 0.25, y); c += vec3(0.10, 0.13, 0.26) * smoothstep(0.42, 0.72, fb(vec2(EYEDIR.x + EYEDIR.y * 0.7, EYEDIR.z * 0.5) * 0.22)) * smoothstep(0.5, 0.0, abs(EYEDIR.x * 0.6 + EYEDIR.z * 0.5 - 0.1)) * smoothstep(0.05, 0.4, y); }
	vec3 cl = mix(vec3(0.66, 0.74, 0.86), vec3(1.0, 0.98, 0.93), clamp(0.55 + (n - l) * 5.0, 0.0, 1.0));
	vec3 ld = night > 0.0 ? normalize(moon_dir) : LIGHT0_DIRECTION; float s = max(dot(EYEDIR, ld), 0.0);
	if (night > 0.0) {
		vec3 mu = normalize(cross(ld, vec3(0.0, 1.0, 0.0))), mv = cross(mu, ld); vec2 mp = vec2(dot(EYEDIR, mu), dot(EYEDIR, mv)) / 0.105; float mr = length(mp);
		if (mr < 1.05) { float z = sqrt(max(1.0 - mr * mr, 0.0)); vec2 q = mp * (1.3 - 0.3 * z); float cr = texture(noise_tex, q * 0.16 + 0.3).r * 0.65 + texture(noise_tex, q * 0.55).r * 0.35; vec3 mc = mix(vec3(0.62, 0.70, 0.88), vec3(1.12, 1.10, 1.02), smoothstep(0.36, 0.60, cr)) * (0.72 + 0.5 * z); c = mix(c, mc * 1.25, smoothstep(1.03, 0.97, mr)); }
		c += vec3(0.35, 0.50, 0.95) * (pow(s, 90.0) * 0.40 + pow(s, 9.0) * 0.20);
		c = mix(c, mix(vec3(0.05, 0.08, 0.17), vec3(0.34, 0.44, 0.70), clamp(0.35 + (n - l) * 5.0, 0.0, 1.0) * (0.4 + 0.6 * pow(s, 3.0))), k * 0.55);
	} else {
		c = mix(c, cl, k * 0.92);
		c += vec3(1.0, 0.85, 0.55) * (pow(s, 900.0) * 6.0 + pow(s, 12.0) * 0.22);
	}
	COLOR = c;
}
