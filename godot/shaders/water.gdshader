shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D depth : hint_depth_texture, filter_nearest;
uniform vec3 deep_tint = vec3(0.010, 0.13, 0.17);
uniform vec3 own_light = vec3(0.0);   // a pool that glows by itself
varying vec3 wp;
float hgt(vec2 p) { return texture(noise_tex, p * 0.075 + TIME * vec2(0.012, 0.008)).r + 0.6 * texture(noise_tex, p * 0.17 - TIME * vec2(0.014, 0.02)).r; }
float lin(vec2 uv, mat4 ip) { float d = texture(depth, uv).r; vec4 v = ip * vec4(uv * 2.0 - 1.0, d, 1.0); return -v.z / v.w; }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX.y += sin(TIME * 1.2 + wp.x * 0.6) * 0.025 + cos(TIME + wp.z * 0.7) * 0.025; }
void fragment() {
	float e = 0.12; float h = hgt(wp.xz);
	vec3 n = normalize(vec3(h - hgt(wp.xz + vec2(e, 0.0)), e * 3.4, h - hgt(wp.xz + vec2(0.0, e))));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz) * (FRONT_FACING ? 1.0 : -1.0);
	vec2 uv = SCREEN_UV + n.xz * 0.05;
	float here = -VERTEX.z;
	if (lin(uv, INV_PROJECTION_MATRIX) < here) uv = SCREEN_UV;
	float thick = max(lin(uv, INV_PROJECTION_MATRIX) - here, 0.0);
	vec3 bg = textureLod(screen, uv, 0.0).rgb;
	vec3 absorb = exp(-thick * vec3(0.62, 0.20, 0.17));
	vec3 deep = deep_tint;
	vec3 c = bg * absorb + deep * (1.0 - absorb.r);
	float edge = max(lin(SCREEN_UV, INV_PROJECTION_MATRIX) - here, 0.0);
	float foam = smoothstep(0.55, 0.0, edge + (h - 0.8) * 0.7) * 0.8;
	float glint = smoothstep(1.13, 1.24, h) * 0.35;
	if (!FRONT_FACING) { foam = 0.0; c = bg * vec3(0.6, 0.9, 0.95); }
	foam *= own_light.g > 0.0 ? 0.12 : 1.0;  // no daylight to whiten it
	c += own_light * (0.35 + 0.65 * (1.0 - absorb.r)) * (0.75 + 0.5 * h);
	ALBEDO = vec3(foam);
	EMISSION = c * (1.0 - foam) + vec3(0.5, 0.75, 0.75) * glint * 0.4;
	ROUGHNESS = 0.10; SPECULAR = 0.5; METALLIC = 0.0;
}
