class_name CanyonWorld
extends GladeWorld
## Sunfall Canyon and the Glowdeep (original design): sandstone in stepped walls, a door two creatures open together, and
## behind it a cave with its own roof, lit only by crystals, mushrooms and whatever Fenna brings along.

const DOOR := -9.0
const SUN := Color(1.0, 0.80, 0.52)
const LIGHTS := [Color(0.35, 0.85, 1.0), Color(0.72, 0.48, 1.0), Color(0.35, 1.0, 0.65)]
const ARENA := [38, -44]
var deep := 0.0  # 0 in the sun, 1 inside the cave
var doors: Array[Node3D] = []
var door_body: StaticBody3D
var pillars: Array = []  # the crystal pillars Karstback can be made to run into
var lamps: Array = []
var pool_mat: ShaderMaterial

func _init() -> void:
	region = "canyon"; title = "Sunfall Canyon"; files = "canyon_"; mote_base = 100; won_flag = "won2"; pool = [20.0, -25.0, 11.0, 11.0]; prop_tint = Color(1.0, 0.86, 0.74)
	wild = [["dustscale", -4, 41], ["dustscale", 5, 35], ["dustscale", -33, 43], ["dustscale", 27, 3], ["dustscale", 32, 8], ["thornguard", 26, 30], ["thornguard", 36, 36], ["cinderling", -30, 5], ["boulderling", -38, 36], ["thornguard", 3, 5],
		["gloomflit", -5, -28], ["gloomflit", -14, -36], ["rimeling", -1, -37], ["gloomflit", -38, -28], ["gloomflit", -44, -34], ["gloomflit", 7, -52], ["boulderling", 9, -28], ["cinderling", -11, -30]]
	bugs_at = [[4, 46], [-20, 41], [-36, 34], [22, 32], [33, 40], [-5, 8], [-25, 5], [30, 3], [-10, -26], [2, -34], [25, -20], [-24, -32], [-45, -28], [18, -53]]
	winds = [[-27, 1, 10.5], [-37, 41, 10.0]]; hold = {"burrowfang": [33, 34], "frostmaw": [-42.5, -31]}

func _ready() -> void:
	d = JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/canyon.json")); d.cages = {}; d.heartstone = [ARENA[0], 2.6, ARENA[1]]
	super()

func wake_at(p: Vector3) -> Vector3: return ground(0, -13) if p.z < DOOR else v3(d.spawn)
func mood(p: Vector3) -> String: return "deep" if p.z < DOOR - 2 else "canyon"
func inside(p: Vector3) -> bool: return p.z < DOOR - 1

func terrain_mat() -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/terrain.gdshader"); var t := {"grass": "canyon_ground", "path": "canyon_path", "rock": "canyon_rock", "sand": "cave_rock"}
	for k: String in t: m.set_shader_parameter(k + "_tex", tex(t[k]))
	m.set_shader_parameter("noise_tex", noise); m.set_shader_parameter("strata", 1.0); m.set_shader_parameter("moss", 0.0); m.set_shader_parameter("cave", 1.0); return m

func _light() -> void:
	super(); sun.rotation_degrees = Vector3(-33, 38, 0); sun.light_color = SUN; sun.light_energy = 2.1
	var sm: ShaderMaterial = env.sky.sky_material; sm.set_shader_parameter("top", Color(0.20, 0.42, 0.72)); sm.set_shader_parameter("mid", Color(0.66, 0.74, 0.78)); sm.set_shader_parameter("low", Color(0.98, 0.80, 0.56))
	env.fog_depth_begin = 18; env.fog_depth_end = 300; env.tonemap_exposure = 1.0; _mix(0.0)

## Daylight and cave light are the two ends of one scale.
func _mix(k: float) -> void:
	Fx.earth = Color(0.56, 0.36, 0.20).lerp(Color(0.20, 0.27, 0.30), k)
	deep = k; sun.light_energy = lerpf(2.1, 0.0, k); sun.visible = k < 0.98
	env.ambient_light_color = Color(0.70, 0.66, 0.72).lerp(Color(0.24, 0.42, 0.55), k); env.ambient_light_energy = lerpf(0.78, 0.95, k)
	env.fog_light_color = Color(0.93, 0.75, 0.56).lerp(Color(0.02, 0.09, 0.13), k); env.fog_depth_begin = lerpf(18, 6, k); env.fog_depth_end = lerpf(300, 62, k); env.fog_density = lerpf(0.72, 0.92, k); env.fog_sun_scatter = lerpf(0.25, 0.0, k)
	env.volumetric_fog_albedo = Color(1.0, 0.88, 0.70).lerp(Color(0.35, 0.75, 0.9), k); env.volumetric_fog_density = lerpf(0.005, 0.016, k); env.glow_intensity = lerpf(0.5, 0.9, k); env.adjustment_saturation = lerpf(0.98, 1.14, k)
func eye_at(p: Vector3, dt: float) -> void:
	var want := smoothstep(DOOR - 1.0, DOOR - 9.0, p.z) if p.y < 17 else 0.0
	if absf(want - deep) > 0.002: _mix(want if absf(want - deep) > 0.6 else move_toward(deep, want, dt * 0.9))
	for l: Array in lamps: var far: float = l[0].position.distance_to(p); l[0].visible = far < 46.0; l[0].light_energy = l[1] * (1.0 + 0.12 * sin(_t * 1.3 + l[2]))  # only the near ones cost anything

func _terrain() -> void: super(); _roof()

## The cave ceiling, and the mesa that stands on top of it.
func _roof() -> void:
	var a := FileAccess.get_file_as_bytes("res://assets/world/canyon_roof.bin").to_float32_array(); var x0 := a[0]; var z0 := a[1]; var nx := int(a[2]); var nz := int(a[3]); var m := nx * nz; var mat := terrain_mat()
	for top in 2:
		var V := PackedVector3Array(); var C := PackedColorArray(); var I := PackedInt32Array(); var F := PackedVector3Array(); V.resize(m); C.resize(m)
		for j in nz:
			for i in nx: var k := j * nx + i; V[k] = Vector3(x0 + i, a[4 + m * top + k], z0 + j); C[k] = Color(0, 1, 0, 1) if top else Color(0, 1, 1, clampf(1.25 - (a[4 + k] - 4.0) * 0.06, 0.55, 1.0))
		for j in nz - 1:
			for i in nx - 1:
				var k := j * nx + i
				if top == 0 and minf(minf(a[4 + 2 * m + k], a[5 + 2 * m + k]), minf(a[4 + 2 * m + k + nx], a[5 + 2 * m + k + nx])) > 2.6: continue
				if top: I.append_array([k, k + 1, k + nx, k + 1, k + nx + 1, k + nx])
				else: I.append_array([k, k + nx, k + 1, k + 1, k + nx, k + nx + 1])
		if top:  # the lip above the door
			var e := (nz - 1) * nx
			for i in nx:
				for y in 2: V.append(Vector3(x0 + i, a[4 + m * y + e + i], z0 + nz - 1)); C.append(Color(0, 1, 0, 1))
			for i in nx - 1: var k := m + i * 2; I.append_array([k, k + 1, k + 2, k + 1, k + 3, k + 2])
		for q in I: F.append(V[q])
		var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = V; arr[Mesh.ARRAY_COLOR] = C; arr[Mesh.ARRAY_INDEX] = I
		var st := SurfaceTool.new(); st.create_from_arrays(arr); st.generate_normals(); st.set_material(mat)
		var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if top else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
		var sh := ConcavePolygonShape3D.new(); sh.set_faces(F); sh.backface_collision = true; _body(sh, Transform3D.IDENTITY, SOLID)

func _woods(_a: PackedFloat32Array, _m: int, _V: PackedVector3Array) -> void: pass

func _water() -> void:
	var pm := PlaneMesh.new(); pm.size = Vector2(22, 22); pm.subdivide_width = 20; pm.subdivide_depth = 20; pool_mat = ShaderMaterial.new(); pool_mat.shader = load("res://shaders/water.gdshader"); pool_mat.set_shader_parameter("noise_tex", noise); pool_mat.set_shader_parameter("deep_tint", Vector3(0.01, 0.17, 0.13)); pool_mat.set_shader_parameter("own_light", Vector3(0.01, 0.17, 0.12)); pm.material = pool_mat
	var mi := MeshInstance3D.new(); mi.mesh = pm; mi.position = Vector3(pool[0], 0, pool[1]); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); _lamp(Vector3(pool[0], 1.6, pool[1]), Color(0.3, 1.0, 0.75), 12.0, 1.5)

func _lamp(p: Vector3, c: Color, r: float, e: float) -> OmniLight3D:
	var l := OmniLight3D.new(); l.light_color = c; l.omni_range = r; l.light_energy = e; l.omni_attenuation = 1.3; l.light_specular = 0.3; l.position = p; add_child(l); lamps.append([l, e, p.x + p.z]); return l

func _plants() -> void:
	var g := {}
	for key in ["rocks", "cliffs", "pillars", "deco", "hang"]:
		for q in d[key]:
			var in_cave: bool = q[2] < DOOR; var id: String = q[0]
			if key == "cliffs" and in_cave: id = "rock_c"
			var b := Basis(Vector3.UP, q[4]).scaled(Vector3.ONE * q[5]); if key == "hang": b = Basis(Vector3.RIGHT, PI) * b
			var t := Transform3D(b, Vector3(q[1], q[3], q[2])); var k := [id, floori(q[1] / 36.0), floori(q[2] / 36.0), in_cave]
			if not g.has(k): g[k] = [] as Array[Transform3D]
			g[k].append(t)
			if key in ["rocks", "cliffs"]: _body(_hull(id), Transform3D(Basis.IDENTITY, t.origin), SOLID).get_child(0).transform.basis = b
			elif key == "pillars": var c := CylinderShape3D.new(); c.height = 12; c.radius = 1.45 * q[5]; _body(c, Transform3D(Basis.IDENTITY, t.origin + Vector3.UP * 5), SOLID)
			elif id == "stalagmite" and key == "deco": var c2 := CylinderShape3D.new(); c2.height = 3; c2.radius = 0.42 * q[5]; _body(c2, Transform3D(Basis.IDENTITY, t.origin + Vector3.UP), SOLID)
			if id == "glowcap" and q[5] > 1.05: _lamp(t.origin + Vector3.UP * 1.1, Color(0.35, 1.0, 0.8), 5.0, 0.8)
	for k in g:
		var id: String = k[0]
		if id.begins_with("rock"): _multi(id + ("#" if k[3] else ""), g[k], not k[3], 0.0)
		else: _multi(id, g[k], not k[3] and id != "deadbush", 70.0 if id in ["aloe", "deadbush", "glowcap"] else 0.0)
	for q in d.glow:  # crystals, each with its own light
		var id2: String = ["crystal_a", "crystal_b", "crystal_c"][int(q[3])]; var m := _piece(id2, Vector3(q[0], q[2], q[1]), q[0] + q[1], q[4]); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; for i in m.mesh.get_surface_count(): var sm := m.mesh.surface_get_material(i) as ShaderMaterial; if "crystal" in sm.shader.resource_path: sm.set_shader_parameter("glow", 0.85)
		_lamp(m.position + Vector3.UP * 1.5 * q[4], LIGHTS[int(q[3])], 10.0 + 2.5 * q[4], 3.2); var cy := CylinderShape3D.new(); cy.radius = 0.55 * q[4]; cy.height = 3; _body(cy, Transform3D(Basis.IDENTITY, m.position + Vector3.UP), SOLID)
	for id3 in ["glowcap"]: var gm := prop(id3); for i in gm.get_surface_count(): var sm2 := gm.surface_get_material(i) as ShaderMaterial; if "crystal" in sm2.shader.resource_path: sm2.set_shader_parameter("glow", 0.75)
	var solid := func(id4: String, p: Vector3, yaw: float, s: float) -> void: var m2 := _piece(id4, p, yaw, s); var b2 := StaticBody3D.new(); b2.collision_layer = SOLID; var cs := CollisionShape3D.new(); cs.shape = m2.mesh.create_trimesh_shape(); b2.add_child(cs); m2.add_child(b2)
	solid.call("canyon_arch", ground(-1.2, 45.5), 0.12, 1.0); solid.call("ribs", ground(30, 6.5), 0.5, 1.0); solid.call("canyon_arch", ground(14, 32) - Vector3(0, 1.0, 0), PI / 2 + 0.1, 0.62)

func prop(id: String) -> Mesh:  # a name that ends in # is the same rock in cave colours
	if not id.ends_with("#") or _mesh_cache.has(id): return super(id)
	var src := super(id.trim_suffix("#")) as ArrayMesh; var m: ArrayMesh = src.duplicate()
	for i in m.get_surface_count(): var sm: ShaderMaterial = m.surface_get_material(i).duplicate(); sm.set_shader_parameter("tint", Color(0.55, 0.74, 0.90)); sm.set_shader_parameter("tex", tex("cave_rock")); m.surface_set_material(i, sm)
	_mesh_cache[id] = m; return m

func _grass() -> void:
	grass_mat = ShaderMaterial.new(); grass_mat.shader = load("res://shaders/grass.gdshader"); grass_mat.set_shader_parameter("noise_tex", noise); grass_mat.set_shader_parameter("dry", 1.0)
	var tuft := _tuft(); var rng := RandomNumberGenerator.new(); rng.seed = 23; var cell := 12.0
	for cz in range(-1, 6):
		for cx in range(-5, 5):
			var xs: Array[Transform3D] = []; var cu: Array[Color] = []
			for i in 520:
				var x := (cx + rng.randf()) * cell; var z := (cz + rng.randf()) * cell; var y := height(x, z); if z < DOOR + 4 or y > 3.2: continue
				var pa := pnt(x, z, 0); if pa > 0.3 or pnt(x, z, 1) > 0.5 or absf(height(x + 0.4, z) - y) + absf(height(x, z + 0.4) - y) > 0.5: continue
				if sin(x * 0.47 + sin(z * 0.31) * 2.0) * cos(z * 0.41 + sin(x * 0.27) * 2.0) < 0.12 + rng.randf() * 0.2: continue  # dry patches with bare ground between
				var s := rng.randf_range(0.75, 1.45); xs.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s, s)), Vector3(x, y - 0.03, z))); cu.append(Color(rng.randf(), 0.5 + 0.5 * pnt(x, z, 3), 0, 0))
			_field(tuft, xs, cu, 60.0)

func _puzzles() -> void:
	_gate(); _caged(); _treasure(); heartstone.visible = false; _stakes(); _sun_gate()
	for q in [[2.2, -50.0], [15.0, -53.0]]: _vent(q[0], q[1])
	for i in 4: var a := i * TAU / 4 + 0.6; _pillar(i, ground(ARENA[0] + cos(a) * 8.2, ARENA[1] + sin(a) * 8.2))

## A stockade across the neck of the canyon. Only something that goes under it can bring it down.
func _stakes() -> void:
	palisade = StaticBody3D.new(); palisade.collision_layer = SOLID; palisade.position = ground(1.4, 18.5) - Vector3(0, 0.2, 0); palisade.rotation.y = 0.05; add_child(palisade); palisade.set_meta("kind", "stakes")
	var m := MeshInstance3D.new(); m.mesh = prop("palisade"); m.scale = Vector3(1.28, 1.2, 1.2); palisade.add_child(m); _shape(palisade, Vector3(9.8, 12, 1.3), Vector3(0, 5, 0))
func fell_stakes() -> void:
	if not is_instance_valid(palisade): return
	var p := palisade; palisade = null; p.get_child(1).queue_free(); Fx.dust(self, p.position + Vector3.UP, 40, 2.6); Fx.burst(self, p.position + Vector3.UP, {"n": 50, "c": Color(Fx.earth, 0.5), "c2": Color(Fx.earth, 0.2), "add": false, "tex": "smoke", "v": 5.0, "size": 1.7, "life": 1.1, "r": 2.6})
	var t := p.create_tween(); t.tween_property(p, "rotation:x", -1.35, 0.75).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); t.parallel().tween_property(p, "position:y", p.position.y - 0.5, 0.75); t.tween_interval(1.6); t.tween_property(p, "position:y", p.position.y - 3.0, 1.2); t.tween_callback(p.queue_free)

## The door to the cave: both plates in front of it have to be held down at the same time.
func _sun_gate() -> void:
	var y := height(0, DOOR); var fr := _piece("stone_gate", Vector3(0, y - 0.35, DOOR)); fr.scale = Vector3(1.0, 1.0, 1.1); for sx: float in [-3.2, 3.2]: var bx := BoxShape3D.new(); bx.size = Vector3(2.2, 8, 2.2); _body(bx, Transform3D(Basis.IDENTITY, Vector3(sx, y + 3.5, DOOR)), SOLID)
	var lin := BoxShape3D.new(); lin.size = Vector3(9.5, 9, 2.0); _body(lin, Transform3D(Basis.IDENTITY, Vector3(0, y + 9.7, DOOR)), SOLID)
	for s: float in [1.0, -1.0]: var hinge := Node3D.new(); hinge.position = Vector3(-2.26 * s, y - 0.3, DOOR + 0.1); hinge.scale = Vector3(s, 1, 1); add_child(hinge); var l := MeshInstance3D.new(); l.mesh = prop("stone_door"); hinge.add_child(l); doors.append(hinge)
	door_body = _body(BoxShape3D.new(), Transform3D(Basis.IDENTITY, Vector3(0, y + 2.6, DOOR)), SOLID); ((door_body.get_child(0) as CollisionShape3D).shape as BoxShape3D).size = Vector3(4.6, 6.0, 0.8); door_body.set_meta("kind", "sungate")
	for sx2: float in [-4.6, 4.6]:
		var p := ground(sx2, -2.2); var m := _piece("plate", p); var g := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 0.95; c.bottom_radius = 0.95; c.height = 0.03; var gm := StandardMaterial3D.new(); gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; gm.albedo_color = Color(0.55, 0.36, 0.2); c.material = gm; g.mesh = c; g.position.y = 0.27; m.add_child(g)
		var l2 := OmniLight3D.new(); l2.light_color = Color(1, 0.8, 0.4); l2.omni_range = 5; l2.light_energy = 0; l2.position.y = 1; m.add_child(l2); plates.append({"n": m, "p": p, "mat": gm, "light": l2, "on": 0.0, "y": p.y})
	for i in 5: var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/shaft.gdshader"); sm.set_shader_parameter("seed", i * 1.7); sm.set_shader_parameter("power", 0.11); var qm := QuadMesh.new(); qm.size = Vector2(2.4, 15); qm.material = sm; var q := MeshInstance3D.new(); q.mesh = qm; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var up := sun.basis.z.normalized(); var side := up.cross(Vector3(cos(i * 1.3), 0, sin(i * 1.3))).normalized(); q.basis = Basis(side, up, side.cross(up)); q.position = ground([0, 3, -30, 28, 0][i], [40, 16, 36, 30, 4][i]) + up * 6.4; q.visibility_range_end = 55; add_child(q)
func open_gate(quick := false) -> void:
	if door_body: door_body.queue_free(); door_body = null
	for i in 2:
		var h := doors[i]; var a := -1.75 * h.scale.x
		if quick: h.rotation.y = a
		else: var t := h.create_tween(); t.tween_interval(0.35); t.tween_property(h, "rotation:y", a, 2.2).set_trans(Tween.TRANS_SINE); t.parallel().tween_callback(func() -> void: Fx.dust(self, h.position + Vector3(0, 0.3, 0.5), 20, 1.8))

## A hot vent that fills the passage with steam until something freezes it shut.
func _vent(x: float, z: float) -> void:
	var p := ground(x, z); _piece("vent", p, x, 1.25); var cy := CylinderShape3D.new(); cy.radius = 3.5; cy.height = 9; var b := _body(cy, Transform3D(Basis.IDENTITY, p + Vector3.UP * 4), BLOCK)
	var s := Fx.particles({"n": 70, "once": false, "life": 1.5, "c": Color(0.42, 0.54, 0.56, 0.24), "c2": Color(0.26, 0.38, 0.42, 0.10), "add": false, "tex": "smoke", "v": 5.2, "dir": Vector3.UP, "spread": 24.0, "g": Vector3(0, 1.5, 0), "size": 2.6, "end": 1.7, "r": 0.7}); s.position = p + Vector3.UP * 0.4; add_child(s); s.preprocess = 2.0
	var l := _lamp(p + Vector3.UP * 0.6, Color(1.0, 0.45, 0.2), 6.0, 1.8); vents.append({"p": p, "wall": b, "steam": s, "light": l, "hp": 1.0, "shut": false})
func shut_vent(i: int, quick := false) -> void:
	var v: Dictionary = vents[i]; if v.shut: return
	v.shut = true; v.wall.queue_free(); v.steam.emitting = false; v.light.light_color = Color(0.5, 0.85, 1.0); lamps = lamps.filter(func(l: Array) -> bool: return l[0] != v.light); v.light.light_energy = 0.9
	for k in 5: var c := MeshInstance3D.new(); c.mesh = prop("heartstone"); var cm := ShaderMaterial.new(); cm.shader = load("res://shaders/crystal.gdshader"); cm.set_shader_parameter("color", Color(0.7, 0.92, 1.0)); cm.set_shader_parameter("glow", 0.25); c.material_override = cm; var a := k * TAU / 5; c.position = v.p + Vector3(cos(a) * 0.45, 0.1, sin(a) * 0.45); c.rotation = Vector3(sin(a) * 0.4, a, -cos(a) * 0.4); c.scale = Vector3(1.5, 1.3, 1.5); add_child(c); if not quick: c.scale *= 0.05; c.create_tween().tween_property(c, "scale", Vector3(1.5, 1.3, 1.5), 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if not quick: Fx.sparkle(self, v.p + Vector3.UP, Color(0.6, 0.9, 1.0), 60)

func _pillar(i: int, p: Vector3) -> void:
	var b := StaticBody3D.new(); b.collision_layer = SOLID; b.position = p - Vector3(0, 0.3, 0); b.set_meta("kind", "pillar"); add_child(b); var m := MeshInstance3D.new(); m.mesh = prop(["crystal_a", "crystal_c", "crystal_b", "crystal_a"][i]); m.scale = Vector3(1.9, 2.5, 1.9); m.rotation.y = i; b.add_child(m)
	var cy := CylinderShape3D.new(); cy.radius = 1.25; cy.height = 7; var cs := CollisionShape3D.new(); cs.shape = cy; cs.position.y = 3; b.add_child(cs); pillars.append({"n": b, "t": 0.0})
## Karstback has run into a pillar. It grows back after a while.
func shatter(i: int) -> void:
	var q: Dictionary = pillars[i]; var b: StaticBody3D = q.n; q.t = 14.0; b.visible = false; b.collision_layer = 0; Fx.burst(self, b.position + Vector3.UP * 2, {"n": 90, "c": LIGHTS[i % 3] * 2.0, "c2": LIGHTS[i % 3], "v": 11.0, "size": 0.5, "life": 0.9, "light": 7.0, "r": 1.0}); Fx.dust(self, b.position, 30, 2.4)
func _process(dt: float) -> void:
	super(dt)
	for q: Dictionary in pillars:
		if q.t <= 0: continue
		q.t -= dt; if q.t <= 0: q.n.visible = true; q.n.collision_layer = SOLID; q.n.scale = Vector3.ONE * 0.1; q.n.create_tween().tween_property(q.n, "scale", Vector3.ONE, 0.8).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); Fx.sparkle(self, q.n.position + Vector3.UP, LIGHTS[0], 40)

func _blockers() -> void:
	var B := func(a: Vector3, b: Vector3) -> void: var bx := BoxShape3D.new(); bx.size = b - a; _body(bx, Transform3D(Basis.IDENTITY, (a + b) / 2), BLOCK)
	B.call(Vector3(-70, 15.5, DOOR), Vector3(70, 17.5, 72)); for s: float in [-1.0, 1.0]: B.call(Vector3(66 * s - 1, 0, -72), Vector3(66 * s + 1, 30, 72))
	B.call(Vector3(-70, 0, 66), Vector3(70, 30, 68)); B.call(Vector3(-70, 9, DOOR - 1), Vector3(70, 17, DOOR + 0.5))

func _air() -> void:
	var p := Fx.particles({"n": 110, "once": false, "life": 8.0, "c": Color(1.2, 0.95, 0.6, 0.55), "c2": Color(1.0, 0.75, 0.45, 0.45), "v": 0.6, "g": Vector3(0.10, 0.02, 0.03), "damp": 0.0, "size": 0.05, "box": Vector3(16, 4, 16), "end": 0.6}); p.name = "Pollen"; p.preprocess = 6; add_child(p)

func _murk() -> void: _arena(ground(ARENA[0], ARENA[1]), 15.0, Color(0.15, 0.44, 0.50))
