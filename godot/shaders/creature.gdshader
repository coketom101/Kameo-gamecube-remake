shader_type spatial;
// Characters. Clay parts use the maps baked by tools/sculpt/bake.py; small crisp parts are white-textured with vertex colour.
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D tex_a : source_color, filter_linear_mipmap_anisotropic, hint_default_white;
uniform sampler2D tex_n : filter_linear_mipmap_anisotropic, hint_default_white;
uniform sampler2D tex_m : filter_linear_mipmap, hint_default_white;
uniform float rim_power = 3.0;
uniform vec3 rim_color : source_color = vec3(0.75, 0.9, 1.0);
uniform float rim_strength = 0.30;
uniform float gloss = 0.18; // of the small parts without pictures
uniform float emit = 0.0;
uniform float flash = 0.0;
uniform vec3 tint : source_color = vec3(1.0);
void fragment() {
	vec3 c = texture(tex_a, UV).rgb * COLOR.rgb * tint;
	vec3 m = texture(tex_m, UV).rgb;
	vec3 n = texture(tex_n, UV).rgb;
	bool baked = min(n.r, n.g) < 0.99;
	if (baked) { NORMAL_MAP = n; NORMAL_MAP_DEPTH = 1.0; } else { m = vec3(0.3, gloss, 0.0); }
	ALBEDO = c; ROUGHNESS = m.g; METALLIC = m.b; SPECULAR = 0.45;
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), rim_power);
	float up = 0.35 + 0.65 * clamp((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y * 0.5 + 0.5, 0.0, 1.0);
	EMISSION = rim_color * f * rim_strength * 1.7 * m.r * up * (0.15 + c) + c * emit + vec3(flash);
}
