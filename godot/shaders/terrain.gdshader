shader_type spatial;
// Splat terrain: COLOR = path, rock, sand, occlusion. Rock is projected from three sides so cliffs do not stretch.
uniform sampler2D grass_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D path_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 grass_tint : source_color = vec3(1.0);
uniform vec3 rock_tint : source_color = vec3(1.0);
uniform vec3 path_tint : source_color = vec3(1.0);
uniform float far_blend = 0.0;
uniform float strata = 0.0;   // bands of harder and softer stone, for the canyon
uniform float moss = 1.0;
uniform float cave = 0.0;     // 1: the third paint channel means cave stone instead of sand
varying vec3 wp;
varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; }
vec3 two(sampler2D t, vec2 uv) { return mix(texture(t, uv).rgb, texture(t, uv * 0.31 + 0.37).rgb, 0.45); }
void fragment() {
	float n1 = texture(noise_tex, wp.xz * 0.021).r;
	float n2 = texture(noise_tex, wp.xz * 0.11).r;
	vec3 g = two(grass_tex, wp.xz * 0.24) * grass_tint;
	g *= mix(vec3(0.72, 0.84, 0.62), vec3(1.28, 1.16, 0.86), smoothstep(0.25, 0.75, n1));
	vec3 w = pow(abs(normalize(wn)), vec3(4.0)); w /= w.x + w.y + w.z;
	vec3 r = two(rock_tex, wp.zy * vec2(0.17, 0.15)) * w.x + two(rock_tex, wp.xz * 0.17) * w.y + two(rock_tex, wp.xy * vec2(0.17, 0.15)) * w.z;
	r *= rock_tint * mix(0.78, 1.18, texture(noise_tex, vec2(wp.x + wp.z, wp.y * 2.2) * 0.035).r);
	r = mix(r, r * vec3(0.72, 0.92, 0.46) * 1.15, smoothstep(0.45, 0.8, wn.y + n2 * 0.35) * 0.85 * moss);
	if (strata > 0.0) {
		float y = wp.y * 0.62 + n1 * 1.5 + n2 * 0.25; float b = texture(noise_tex, vec2(y * 0.115, 0.37)).r;
		vec3 band = mix(vec3(0.74, 0.52, 0.46), vec3(1.22, 1.08, 0.94), smoothstep(0.34, 0.66, b)); band = mix(band, vec3(1.30, 1.22, 1.10), smoothstep(0.80, 0.97, sin(y * 2.7) * 0.5 + 0.5) * 0.6);
		r *= mix(vec3(1.0), band, strata * smoothstep(1.2, 3.0, wp.y));
	}
	vec3 p = two(path_tex, wp.xz * 0.27) * path_tint * mix(0.85, 1.12, n1);
	vec3 s = two(sand_tex, wp.xz * 0.2);
	float kp = smoothstep(0.32, 0.62, COLOR.r + (n2 - 0.5) * 0.55);
	float kr = smoothstep(0.35, 0.65, COLOR.g + (n2 - 0.5) * 0.35);
	vec3 c = mix(g, s, smoothstep(0.3, 0.75, COLOR.b + (n2 - 0.5) * 0.3));
	if (cave > 0.0) c = g;
	c = mix(c, p, kp);
	c = mix(c, r, kr);
	if (cave > 0.0) {
		vec3 k = two(sand_tex, wp.zy * 0.16) * w.x + two(sand_tex, wp.xz * 0.19) * w.y + two(sand_tex, wp.xy * 0.16) * w.z;
		k *= mix(vec3(0.70, 0.86, 1.0), vec3(1.05, 1.18, 1.10), n1) * mix(0.8, 1.15, n2);
		c = mix(c, k, clamp(COLOR.b * 1.3 - 0.15 + (n2 - 0.5) * 0.3 * COLOR.b, 0.0, 1.0)); kr = max(kr, COLOR.b * 0.7);
	}
	if (wp.y < 0.12) c *= mix(vec3(1.0), vec3(0.62, 0.72, 0.70), smoothstep(0.12, -0.25, wp.y));
	float ao = COLOR.a;
	ALBEDO = c * mix(vec3(0.50, 0.60, 0.66), vec3(1.0), ao);
	float hb = dot(c, vec3(0.5)) ; float near = clamp(1.4 - length(VERTEX) * 0.035, 0.0, 1.0);   // relief from the paint itself
	vec3 dpx = dFdx(VERTEX), dpy = dFdy(VERTEX); float hx = dFdx(hb), hy = dFdy(hb);
	vec3 r1 = cross(dpy, NORMAL), r2 = cross(NORMAL, dpx); float det = dot(dpx, r1);
	NORMAL = normalize(abs(det) * NORMAL - sign(det) * (hx * r1 + hy * r2) * mix(0.05, 0.22, kr) * near);
	ROUGHNESS = mix(0.95, 0.8, kr);
	SPECULAR = 0.2;
	AO = ao; AO_LIGHT_AFFECT = 0.25;
}
