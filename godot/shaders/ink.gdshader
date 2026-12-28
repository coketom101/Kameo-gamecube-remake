shader_type spatial;
// The dark line around a cartoon character: the shape once more, a little fatter and inside out.
render_mode unshaded, cull_front, shadows_disabled;
uniform vec3 color : source_color = vec3(0.03, 0.03, 0.05);
uniform float width = 1.0;
void vertex() {
	float far = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
	float size = length(MODELVIEW_MATRIX[0].xyz);
	VERTEX += NORMAL * clamp(far * 0.0022, 0.004, 0.022) * width / max(size, 0.05);
}
void fragment() { ALBEDO = color; }
