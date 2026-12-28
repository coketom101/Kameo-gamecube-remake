shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
uniform vec3 pusher = vec3(0.0, -99.0, 0.0);
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float dry = 0.0;
varying vec3 col;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float h = UV.y;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float gust = texture(noise_tex, o.xz * 0.018 + TIME * vec2(0.035, 0.02)).r;
	vec2 sway = vec2(0.9, 0.5) * (gust - 0.35) * 0.55 + vec2(sin(TIME * 2.3 + o.x * 1.7), cos(TIME * 1.9 + o.z * 1.9)) * 0.045;
	vec3 d = w - pusher; float push = clamp(1.0 - length(d) / 1.1, 0.0, 1.0);
	w.xz += (sway + normalize(d.xz + 0.001) * push * 0.8) * h * h; w.y -= push * h * 0.35;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	NORMAL = normalize((inverse(MODEL_MATRIX) * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	float n = texture(noise_tex, o.xz * 0.021).r;
	vec3 base = mix(vec3(0.055, 0.115, 0.016), vec3(0.125, 0.185, 0.03), smoothstep(0.25, 0.75, n));
	vec3 tip = mix(vec3(0.24, 0.40, 0.055), vec3(0.50, 0.58, 0.11), smoothstep(0.25, 0.75, n));
	base = mix(base, mix(vec3(0.20, 0.10, 0.035), vec3(0.28, 0.15, 0.05), n), dry); tip = mix(tip, mix(vec3(0.66, 0.40, 0.10), vec3(0.84, 0.58, 0.18), n), dry);
	col = mix(mix(base, tip, h * h * 0.4 + h * 0.6) * (0.85 + 0.3 * INSTANCE_CUSTOM.x), COLOR.rgb, COLOR.a) * INSTANCE_CUSTOM.y;
}
void fragment() { ALBEDO = col; BACKLIGHT = col * 0.6; ROUGHNESS = 1.0; }
