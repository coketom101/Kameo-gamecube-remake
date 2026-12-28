shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
uniform float show = 1.0;
void fragment() {
	float f = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0);
	vec3 irid = 0.5 + 0.5 * cos(6.2831 * (f * 1.2 + vec3(0.0, 0.33, 0.67)));
	ALBEDO = mix(COLOR.rgb, COLOR.rgb * 0.6 + irid * 0.5, 0.45);
	EMISSION = COLOR.rgb * 0.16 + irid * f * 0.25;
	ALPHA = clamp(COLOR.a + f * 0.35, 0.0, 0.95) * show;
	ROUGHNESS = 0.15;
}
