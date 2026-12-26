shader_type spatial;
// Rocks, bark and wood: vertex colour with baked occlusion times a three-sided detail texture.
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float scale = 0.45;
uniform vec2 stretch = vec2(1.0);
uniform float gain = 1.9;
uniform vec3 glow : source_color = vec3(0.0);
varying vec3 lp; varying vec3 ln;
void vertex() { lp = VERTEX; ln = NORMAL; }
void fragment() {
	vec3 w = pow(abs(normalize(ln)), vec3(4.0)); w /= w.x + w.y + w.z;
	vec3 t = texture(tex, lp.zy * scale * stretch).rgb * w.x + texture(tex, lp.xz * scale).rgb * w.y + texture(tex, lp.xy * scale * stretch).rgb * w.z;
	ALBEDO = COLOR.rgb * mix(vec3(dot(t, vec3(0.33))), t, 0.5) * gain;
	EMISSION = glow;
	ROUGHNESS = 0.9; SPECULAR = 0.2;
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	EMISSION += ALBEDO * f * 0.25;
}
