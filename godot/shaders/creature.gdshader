shader_type spatial;
// Characters: vertex-painted colour with baked occlusion, a detail layer that sticks to the rest pose,
// wrapped diffuse and a soft rim, the way hand-tuned console materials looked.
render_mode diffuse_burley, specular_schlick_ggx;
uniform float detail_scale = 9.0;
uniform float detail_strength = 0.28;
uniform float fur = 0.0;
uniform float gloss = 0.35;
uniform float rim_power = 3.0;
uniform vec3 rim_color : source_color = vec3(0.75, 0.9, 1.0);
uniform float rim_strength = 0.30;
uniform float emit = 0.0;
uniform float flash = 0.0;
uniform sampler2D detail_tex : source_color, filter_linear_mipmap, repeat_enable;
varying vec3 rest;
void vertex() { rest = vec3(UV.x, 1.0 - UV.y, UV2.x); }
void fragment() {
	vec3 n = normalize(cross(dFdx(rest), dFdy(rest)) + vec3(1e-9));
	vec3 w = pow(abs(n), vec3(3.0)); w /= max(w.x + w.y + w.z, 1e-4);
	vec3 p = rest * detail_scale;
	vec2 st = mix(vec2(1.0), vec2(2.6, 0.6), fur);
	float d = texture(detail_tex, p.zy * st).r * w.x + texture(detail_tex, p.xz * st).r * w.y + texture(detail_tex, p.xy * st).r * w.z;
	vec3 c = COLOR.rgb * (1.0 + (d - 0.5) * 2.0 * detail_strength);
	ALBEDO = c;
	ROUGHNESS = clamp(1.0 - gloss * (0.6 + d * 0.8), 0.15, 1.0);
	SPECULAR = 0.35;
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), rim_power);
	float up = 0.35 + 0.65 * clamp((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y * 0.5 + 0.5, 0.0, 1.0);
	EMISSION = rim_color * f * rim_strength * up * (0.25 + c) + c * emit + vec3(flash);
}
