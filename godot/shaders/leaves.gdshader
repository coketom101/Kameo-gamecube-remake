shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha, diffuse_lambert_wrap, specular_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 back : source_color = vec3(0.55, 0.75, 0.18);
varying float seed;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	seed = fract(sin(dot(MODEL_MATRIX[3].xz, vec2(12.98, 78.23))) * 43758.5);
	float t = TIME * 1.1 + seed * 6.28;
	VERTEX += vec3(sin(t + w.x * 0.5 + w.y * 0.4), 0.5 * sin(t * 1.3 + w.z * 0.6), cos(t * 0.9 + w.z * 0.5)) * 0.055;
}
void fragment() {
	vec4 t = texture(tex, UV);
	ALPHA = t.a; ALPHA_SCISSOR_THRESHOLD = 0.45;
	vec3 hue = mix(vec3(0.88, 1.0, 0.72), vec3(1.22, 1.06, 0.72), seed);
	ALBEDO = t.rgb * COLOR.r * tint * hue;
	if (!FRONT_FACING) NORMAL = NORMAL;
	BACKLIGHT = back * COLOR.r * 0.55;
	ROUGHNESS = 1.0;
	AO = COLOR.r; AO_LIGHT_AFFECT = 0.3;
}
