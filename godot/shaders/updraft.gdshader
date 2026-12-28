shader_type spatial;
// A column of rising wind: soft white streaks that climb and turn.
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 tint : source_color = vec3(0.85, 0.97, 1.0);
uniform float spin = 0.18;
uniform float gain = 1.2;
void fragment() {
	float n = texture(noise_tex, vec2(UV.x * 2.0 + UV.y * 0.7 - TIME * spin, UV.y * 0.55 + TIME * 0.55)).r;
	float s = smoothstep(0.52, 0.95, n) * 0.55 + 0.05;
	float ends = smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.86, UV.y);
	float edge = pow(clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 1.6);
	ALBEDO = tint * s * ends * edge * gain;
}
