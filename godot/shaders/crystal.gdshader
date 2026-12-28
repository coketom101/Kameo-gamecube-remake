shader_type spatial;
uniform vec3 color : source_color = vec3(0.5, 0.8, 1.0);
uniform float glow = 0.4;
uniform float melt = 0.0;
void vertex() { VERTEX.y *= 1.0 - melt * 0.92; VERTEX.xz *= 1.0 + melt * 0.25; }
void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = COLOR.rgb * color; ROUGHNESS = 0.08; SPECULAR = 0.8; METALLIC = 0.1;
	EMISSION = COLOR.rgb * color * (glow * (0.45 + f * 1.6)) + vec3(f * 0.12);
}
