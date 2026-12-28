class_name Fx
extends Object
## Particle and light effects, all built in code.

static func tex(n: String) -> Texture2D: return load("res://assets/textures/%s.png" % n)

static func mat(additive := true, t := "soft") -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if additive else BaseMaterial3D.BLEND_MODE_MIX
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = tex(t)
	return m

static func particles(o: Dictionary) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	var pm := ParticleProcessMaterial.new()
	p.amount = o.get("n", 24); p.lifetime = o.get("life", 0.8); p.one_shot = o.get("once", true)
	p.explosiveness = o.get("burst", 0.95 if p.one_shot else 0.0)
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; pm.emission_sphere_radius = o.get("r", 0.2)
	if o.has("box"): pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; pm.emission_box_extents = o.box
	pm.direction = o.get("dir", Vector3.UP); pm.spread = o.get("spread", 180.0)
	pm.initial_velocity_min = o.get("v", 3.0) * 0.4; pm.initial_velocity_max = o.get("v", 3.0)
	pm.gravity = o.get("g", Vector3(0, -3, 0)); pm.damping_min = o.get("damp", 1.0); pm.damping_max = pm.damping_min
	pm.scale_min = 0.5; pm.scale_max = 1.2
	pm.angle_min = -180; pm.angle_max = 180
	var c := Curve.new(); c.add_point(Vector2(0, 0.35)); c.add_point(Vector2(0.15, 1)); c.add_point(Vector2(1, o.get("end", 0.0)))
	var ct := CurveTexture.new(); ct.curve = c; pm.scale_curve = ct
	var g := Gradient.new(); var col: Color = o.get("c", Color(1, 0.9, 0.5)); var c2: Color = o.get("c2", col)
	g.set_color(0, col); g.set_color(1, Color(c2, 0.0)); g.add_point(0.55, c2)
	var gt := GradientTexture1D.new(); gt.gradient = g; pm.color_ramp = gt
	p.process_material = pm
	var q := QuadMesh.new(); var s: float = o.get("size", 0.25); q.size = Vector2(s, s); q.material = mat(o.get("add", true), o.get("tex", "soft"))
	p.draw_pass_1 = q
	p.visibility_aabb = AABB(Vector3(-12, -8, -12), Vector3(24, 16, 24))
	return p

static func burst(parent: Node, pos: Vector3, o: Dictionary) -> void:
	var p := particles(o)
	parent.add_child(p); p.global_position = pos; p.emitting = true
	parent.get_tree().create_timer(p.lifetime + 0.4).timeout.connect(p.queue_free)
	if o.has("light"):
		# particle colours go far above 1; as light that would bleach the ground white, so keep the hue and cap the strength
		var c: Color = o.get("c", Color.WHITE); var top := maxf(maxf(c.r, c.g), maxf(c.b, 0.01))
		var l := OmniLight3D.new(); l.light_color = Color(pow(c.r / top, 1.5), pow(c.g / top, 1.5), pow(c.b / top, 1.5)); l.omni_range = 6; l.light_energy = minf(float(o.light) * 0.6 * minf(top, 1.6), 4.5)
		parent.add_child(l); l.global_position = pos + Vector3.UP * 0.5
		var t := l.create_tween(); t.tween_property(l, "light_energy", 0.0, 0.45); t.tween_callback(l.queue_free)

static func sparkle(parent: Node, pos: Vector3, c: Color, n := 26) -> void:
	burst(parent, pos, {"n": n, "c": Color(c.r * 1.8, c.g * 1.8, c.b * 1.8), "c2": c, "v": 5.0, "damp": 5.0, "size": 0.22, "life": 0.7, "light": 2.0})

## A crooked thread of lightning that is there for a blink.
static func zap(parent: Node, a: Vector3, b: Vector3, w := 0.09, c := Color(1.6, 2.2, 3.2)) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var l := a.distance_to(b); if l < 0.05: return
	var n := clampi(int(l * 1.2), 4, 14); var dir := (b - a) / l; var s := dir.cross(Vector3(0.3, 0.2, 0.93)).normalized(); var u := dir.cross(s); var q := a
	for i in range(1, n + 1):
		var e := b if i == n else a + dir * l * i / n + (s * randf_range(-1, 1) + u * randf_range(-1, 1)) * l * 0.055
		for k: Vector3 in [s * w, u * w]: for v: Vector3 in [q - k, q + k, e + k, q - k, e + k, e - k]: st.add_vertex(v - a)
		if i in [n / 3, n / 2] and l > 4.0: var g := e + (dir * 0.6 + s * randf_range(-1, 1) + u * randf_range(-1, 1)).normalized() * l * 0.16; for k2: Vector3 in [s * w * 0.6, u * w * 0.6]: for v2: Vector3 in [e - k2, e + k2, g]: st.add_vertex(v2 - a)
		q = e
	var m := MeshInstance3D.new(); m.mesh = st.commit(); var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; sm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; sm.cull_mode = BaseMaterial3D.CULL_DISABLED; sm.albedo_color = c; m.material_override = sm; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; parent.add_child(m); m.global_position = a
	var t := m.create_tween(); t.tween_property(sm, "albedo_color:a", 0.35, 0.06); t.tween_property(sm, "albedo_color:a", 1.0, 0.04); t.tween_property(sm, "albedo_color:a", 0.0, 0.16); t.tween_callback(m.queue_free)

static var earth := Color(0.72, 0.62, 0.46)  # what the ground of this region is made of
static func dust(parent: Node, pos: Vector3, n := 6, s := 0.6) -> void:
	var big := maxf(0, s - 0.6)  # a giant's dust spreads out in a thin ring, so it never hides the giant
	burst(parent, pos, {"n": mini(n, 14), "c": Color(earth, 0.55 / (1.0 + big * 2.2)), "add": false, "tex": "smoke", "v": 1.6 + big * 2.4, "dir": Vector3.UP, "spread": 80.0, "g": Vector3(0, 0.6, 0), "size": s, "life": 0.7, "end": 1.4, "r": 0.15 + big * 0.9})

static func ring(parent: Node, pos: Vector3, c: Color, radius := 2.4) -> void:
	var m := MeshInstance3D.new(); var t := TorusMesh.new(); t.inner_radius = 0.92; t.outer_radius = 1.0; t.rings = 32
	var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; sm.albedo_color = c; t.material = sm; m.mesh = t; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(m); m.global_position = pos; m.scale = Vector3(0.2, 0.2, 0.2)
	var tw := m.create_tween().set_parallel(); tw.tween_property(m, "scale", Vector3(radius, 0.4, radius), 0.45).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tw.tween_property(sm, "albedo_color:a", 0.0, 0.45); tw.chain().tween_callback(m.queue_free)
