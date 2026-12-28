shader_type spatial;
// The cartoon look: light falls in hard steps on plain colours. The ink around the shape is shaders/ink.gdshader.
render_mode specular_disabled;
uniform sampler2D tex_a : source_color, filter_linear_mipmap_anisotropic, hint_default_white;
uniform sampler2D tex_n : filter_linear_mipmap_anisotropic, hint_default_white;
uniform sampler2D tex_m : filter_linear_mipmap, hint_default_white;
uniform vec3 rim_color : source_color = vec3(0.75, 0.9, 1.0);
uniform float rim_strength = 0.30;
uniform float gloss = 0.18;
uniform float emit = 0.0;
uniform float flash = 0.0;
uniform vec3 tint : source_color = vec3(1.0);
void fragment() {
	vec3 c = texture(tex_a, UV).rgb * COLOR.rgb * tint;
	vec3 m = texture(tex_m, UV).rgb;
	vec3 n = texture(tex_n, UV).rgb;
	if (min(n.r, n.g) < 0.99) { NORMAL_MAP = n; NORMAL_MAP_DEPTH = 1.0; }
	ALBEDO = c; ROUGHNESS = 1.0;
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	float f = smoothstep(0.66, 0.70, 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0)) * smoothstep(0.0, 0.25, up);
	EMISSION = c * (0.20 + emit) + (0.12 + c) * rim_color * f * rim_strength * 0.9 * m.r + vec3(flash);
}
void light() {
	float d = dot(NORMAL, LIGHT);
	float a = LIGHT_IS_DIRECTIONAL ? smoothstep(0.35, 0.60, ATTENUATION) : ATTENUATION;
	DIFFUSE_LIGHT += LIGHT_COLOR / PI * a * (0.62 * smoothstep(0.02, 0.07, d) + 0.30 * smoothstep(0.52, 0.57, d));
}
