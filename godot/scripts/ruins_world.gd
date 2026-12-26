class_name RuinsWorld
extends GladeWorld
## Moonfall Ruins (original design): a fallen city at night. Roots lift its barred gate, lightning opens the next one, and in
## the last court four cold braziers stand round a moon dial.

const MOON := Color(0.62, 0.74, 1.0)
const FIRE := Color(1.0, 0.58, 0.22)
const ARENA := [0, -44.5]
const BED := [0, 14.0]
const GATES := [9.0, -22.5]  # z of the barred gate and of the storm gate
const RODS := [[-8, -11], [8, -11], [3.8, 2.6]]
const COLD := [[-9.0, -38.0], [9.0, -38.0], [-9.0, -51.0], [9.0, -51.0]]  # the braziers of the last court
const BURNING := [[-4.4, 38], [4.4, 32], [-7, 23], [7, 23], [-29, 26.6], [29, 21.4], [-5.2, 5.4], [5.2, -17.5], [-5.2, -17.5], [-31, -5], [31, -15], [3.6, -27.5], [-3.6, -27.5]]
const ROD_TOP := 4.8
const ROD_TIME := 11.0
const BURN_TIME := 24.0
var bars: Array = []  # the two gates: [body, how high it opens]
var roots: Array[Node3D] = []
var _solid := {}

func _init() -> void:
	region = "ruins"; title = "Moonfall Ruins"; files = "ruins_"; mote_base = 200; won_flag = "won3"; pool = [36.0, 24.0, 8.0, 8.0]; prop_tint = Color(0.92, 0.96, 1.06); deep = 0.30
	wild = [["thornling", -3, 30], ["thornling", 4, 27], ["gloomflit", -24, 30], ["thornguard", -33, 24], ["stillstone", -40, 33], ["voltick", 29, 27], ["voltick", 42, 21], ["gloomflit", 35, 32], ["stillstone", 5.6, -6.5], ["voltick", -5, -5], ["gloomflit", -22, -8],
		["stillstone", -39, -5], ["cinderling", -33, -14], ["stillstone", 33, -7], ["stillstone", 40, -14], ["voltick", 25, -9], ["thornguard", 2, -27]]
	bugs_at = [[0, 44], [-9, 31], [10, 29], [-20, 31], [-38, 27], [23, 26], [40, 28], [-3, 1], [9, -5], [-26, -9], [-41, -12], [28, -10], [41, -7], [0, -33], [12, -44], [-12, -47]]
	winds = [[37, -11, 11.0], [-38, 34, 9.0]]; hold = {"thornroot": [-37, 29], "stormtail": [-37.5, -9.5]}

func _ready() -> void:
	d = JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/ruins.json")); d.cages = {}; super(); heartstone.position = ground(ARENA[0], ARENA[1]) + Vector3.UP * 1.5; heartstone.visible = false

func wake_at(p: Vector3) -> Vector3: return ground(0, -27) if p.z < GATES[1] else (ground(0, 3) if p.z < GATES[0] else v3(d.spawn))
func mood(_p: Vector3) -> String: return "ruins"
func eye_at(p: Vector3, _dt: float) -> void: _flicker(p)

func terrain_mat() -> ShaderMaterial:
	var m := super(); m.set_shader_parameter("path_tex", tex("ruin_floor")); m.set_shader_parameter("grass_tint", Color(0.72, 0.86, 0.92)); return m

func _light() -> void:
	super(); Fx.earth = Color(0.40, 0.45, 0.56); sun.rotation_degrees = Vector3(-34, 214, 0); sun.light_color = MOON; sun.light_energy = 1.45
	var sm: ShaderMaterial = env.sky.sky_material; sm.set_shader_parameter("top", Color(0.015, 0.035, 0.115)); sm.set_shader_parameter("mid", Color(0.06, 0.12, 0.29)); sm.set_shader_parameter("low", Color(0.17, 0.27, 0.45)); sm.set_shader_parameter("night", 1.0)
	env.ambient_light_color = Color(0.34, 0.46, 0.80); env.ambient_light_energy = 0.95; env.tonemap_exposure = 1.28
	env.fog_light_color = Color(0.12, 0.20, 0.38); env.fog_depth_begin = 12; env.fog_depth_end = 210; env.fog_density = 0.86; env.fog_sun_scatter = 0.10
	env.volumetric_fog_albedo = Color(0.55, 0.70, 1.0); env.volumetric_fog_density = 0.010; env.glow_intensity = 0.85; env.adjustment_saturation = 1.05; env.adjustment_contrast = 1.08

func _woods(_a: PackedFloat32Array, _m: int, _V: PackedVector3Array) -> void: pass

func _water() -> void:
	var pm := PlaneMesh.new(); pm.size = Vector2(16, 16); pm.subdivide_width = 16; pm.subdivide_depth = 16; var m := ShaderMaterial.new(); m.shader = load("res://shaders/water.gdshader"); m.set_shader_parameter("noise_tex", noise); m.set_shader_parameter("deep_tint", Vector3(0.01, 0.05, 0.13)); m.set_shader_parameter("own_light", Vector3(0.01, 0.03, 0.08)); pm.material = m
	var mi := MeshInstance3D.new(); mi.mesh = pm; mi.position = Vector3(pool[0], 0, pool[1]); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)

func _plants() -> void:
	var g := {}
	for key in ["rocks", "trees", "bushes", "build"]:
		for q in d[key]:
			var id: String = q[0]; var t := Transform3D(Basis(Vector3.UP, q[4]).scaled(Vector3.ONE * q[5]), Vector3(q[1], q[3], q[2])); var k := [id, floori(q[1] / 36.0), floori(q[2] / 36.0)]
			if not g.has(k): g[k] = [] as Array[Transform3D]
			g[k].append(t)
			if key == "rocks": _body(_hull(id), Transform3D(Basis.IDENTITY, t.origin), SOLID).get_child(0).transform.basis = t.basis
			elif key == "trees": var c := CylinderShape3D.new(); c.height = 6; c.radius = {"tree_c": 1.0}.get(id, 0.45) * q[5]; _body(c, Transform3D(Basis.IDENTITY, t.origin + Vector3.UP * 3), SOLID)
			elif key == "build": _stone(id, t)
			if id == "glowcap": _lamp(t.origin + Vector3.UP * 1.0, Color(0.35, 0.9, 1.0), 4.5, 0.9)
	for k in g: var id2: String = k[0]; _multi(id2, g[k], id2 not in ["bush", "mushroom", "glowcap", "moon_dial"], 60.0 if id2 in ["bush", "mushroom", "glowcap"] else 0.0)
	var gm := prop("glowcap"); for i in gm.get_surface_count(): var sm := gm.surface_get_material(i) as ShaderMaterial; if "crystal" in sm.shader.resource_path: sm.set_shader_parameter("glow", 0.8)
	for q2: Array in BURNING: _fire(_piece("brazier", ground(q2[0], q2[1]), q2[0], 0.72), 0.72, true); _post(ground(q2[0], q2[1]), 0.62, 1.5)

## Columns collide as cylinders, everything else as it is built.
func _stone(id: String, t: Transform3D) -> void:
	if id.begins_with("col"): var c := CylinderShape3D.new(); c.radius = 0.85 * t.basis.get_scale().x; c.height = 9.0 if id == "col_tall" else 3.6; _body(c, Transform3D(Basis.IDENTITY, t.origin + Vector3.UP * c.height * 0.5), SOLID); return
	if not _solid.has(id): _solid[id] = prop(id).create_trimesh_shape(); (_solid[id] as ConcavePolygonShape3D).backface_collision = true
	_body(_solid[id], Transform3D(Basis.IDENTITY, t.origin), SOLID).get_child(0).transform.basis = t.basis
func _post(p: Vector3, r: float, h: float) -> StaticBody3D: var c := CylinderShape3D.new(); c.radius = r; c.height = h; return _body(c, Transform3D(Basis.IDENTITY, p + Vector3.UP * h * 0.5), SOLID)

func _fire(at: Node3D, s: float, on: bool) -> Dictionary:
	var f := Fx.particles({"n": 34, "once": false, "life": 0.75, "c": Color(2.6, 1.5, 0.45, 0.9), "c2": Color(1.5, 0.35, 0.06, 0.6), "v": 2.4 * s, "dir": Vector3.UP, "spread": 16.0, "g": Vector3(0, 2.2, 0), "size": 1.15 * s, "end": 0.15, "r": 0.34 * s}); f.position.y = 1.75; at.add_child(f); f.emitting = on; f.preprocess = 0.8 if on else 0.0
	var l := _lamp(at.position + Vector3.UP * 2.6 * s, FIRE, 11.0, 2.7 if on else 0.0); return {"n": at, "p": at.position, "fire": f, "lamp": l, "t": 0.0}

func _puzzles() -> void:
	_gate("village", "", ""); _caged(); d.heartstone = [0, 0, 0]; _treasure()
	for i in 2:
		var gz: float = GATES[i]; var b := StaticBody3D.new(); b.collision_layer = SOLID; b.position = ground(0, gz) - Vector3(0, 0.15, 0); add_child(b); var m := MeshInstance3D.new(); m.mesh = prop("iron_gate"); m.scale = Vector3(1.06, 1.06, 1.0); b.add_child(m); _shape(b, Vector3(5.2, 6.2, 0.5), Vector3(0, 3, 0)); b.set_meta("kind", "bars"); bars.append(b)
	var p := ground(BED[0], BED[1]); _piece("seedbed", p, 0.4); bed = {"p": p, "grown": false}; bed.light = _lamp(p + Vector3.UP * 0.9, Color(0.5, 1.0, 0.35), 5.0, 1.1)
	var sp := Fx.particles({"n": 14, "once": false, "life": 1.8, "c": Color(0.8, 1.8, 0.5), "c2": Color(0.4, 1.0, 0.3), "v": 0.6, "g": Vector3(0, 0.6, 0), "size": 0.12, "r": 0.8}); sp.position = p + Vector3.UP * 0.4; add_child(sp); bed.motes = sp
	for q: Array in RODS:
		var rp := ground(q[0], q[1]); _piece("rod", rp, q[0]); _post(rp, 0.55, ROD_TOP); _post(rp, 1.0, 0.9); var s := Fx.particles({"n": 22, "once": false, "life": 0.4, "c": Color(1.4, 1.9, 2.6), "c2": Color(0.5, 0.8, 1.6), "v": 3.0, "g": Vector3.ZERO, "size": 0.24, "r": 0.3}); s.position = rp + Vector3.UP * 4.4; s.emitting = false; add_child(s)
		rods.append({"p": rp, "t": 0.0, "fx": s, "lamp": _lamp(rp + Vector3.UP * 4.6, Color(0.55, 0.8, 1.0), 13.0, 0.35), "zap": 0.0})
	for q3: Array in COLD: var cp := ground(q3[0], q3[1]); braziers.append(_fire(_piece("brazier", cp, q3[0]), 1.0, false)); _post(cp, 0.85, 1.6)

## Roots from the seed bed take the barred gate on their shoulders.
func grow(quick := false) -> void:
	if bed.grown: return
	bed.grown = true; (bed.motes as GPUParticles3D).emitting = false
	for sx: float in [-1.0, 1.0]:
		var m := _piece("tangle", ground(2.05 * sx, GATES[0] + 0.1) - Vector3(0, 0.1, 0), sx, 0.62); roots.append(m); m.scale = Vector3(0.50, 0.80, 0.50)
		if not quick: m.scale.y = 0.02; for i in 6: get_tree().create_timer(0.07 * i, false).timeout.connect(func() -> void: var q := (bed.p as Vector3).lerp(m.position, i / 5.0); Fx.dust(self, q, 8, 1.1))
		if not quick: m.create_tween().tween_property(m, "scale:y", 0.80, 1.9).set_delay(0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_lift(0, quick, 0.45, 1.9)
func storm_open(quick := false) -> void: _lift(1, quick, 0.5, 1.2)
func _lift(i: int, quick: bool, wait: float, secs: float) -> void:
	var b: StaticBody3D = bars[i]; if b == null: return
	bars[i] = null; var y := b.position.y + 4.2
	if quick: b.position.y = y
	else: var t := b.create_tween(); t.tween_interval(wait); t.tween_property(b, "position:y", y, secs).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)

## A rod keeps its charge for a few seconds; all three have to hold it together.
func charge_rod(i: int) -> void: var r: Dictionary = rods[i]; r.t = ROD_TIME; r.fx.emitting = true; Fx.zap(self, r.p + Vector3(2, 15, 1), r.p + Vector3.UP * ROD_TOP); Fx.burst(self, r.p + Vector3.UP * ROD_TOP, {"n": 40, "c": Color(1.4, 1.9, 2.6), "c2": Color(0.5, 0.8, 1.5), "v": 8.0, "size": 0.35, "life": 0.5, "light": 6.0})
func charged() -> int: return rods.filter(func(r: Dictionary) -> bool: return r.t > 0).size()

func kindle(c: Vector3, r: float) -> bool:
	var new := false
	for b: Dictionary in braziers:
		if Vector2(b.p.x - c.x, b.p.z - c.z).length() > r + 0.9 or absf(b.p.y + 1.2 - c.y) > 3.0: continue
		if b.t <= 0: new = true; b.fire.emitting = true; Fx.burst(self, b.p + Vector3.UP * 1.8, {"n": 40, "c": Color(2.8, 1.6, 0.5), "c2": Color(1.6, 0.4, 0.06), "v": 5.0, "dir": Vector3.UP, "spread": 35.0, "size": 0.7, "life": 0.6, "light": 6.0})
		b.t = BURN_TIME
	return new
func kindle_all() -> void: for b: Dictionary in braziers: b.t = 9999.0; b.fire.emitting = true
func lit() -> int: return braziers.filter(func(b: Dictionary) -> bool: return b.t > 0).size()
func snuff() -> void: for b: Dictionary in braziers: if b.t > 0: b.t = 0.0; b.fire.emitting = false; Fx.burst(self, b.p + Vector3.UP * 1.9, {"n": 16, "c": Color(0.3, 0.34, 0.45, 0.5), "add": false, "tex": "smoke", "v": 2.0, "dir": Vector3.UP, "spread": 25.0, "size": 1.0, "life": 1.3, "g": Vector3(0, 1.2, 0)})

func _process(dt: float) -> void:
	super(dt)
	for r: Dictionary in rods:
		if r.t > 0 and r.t < 900: r.t -= dt; if r.t <= 0: r.fx.emitting = false
		for l: Array in lamps: if l[0] == r.lamp: l[1] = move_toward(l[1], 3.4 if r.t > 0 else 0.35, dt * 8)
		if r.t > 0: r.zap -= dt; if r.zap <= 0: r.zap = randf_range(0.35, 0.9); var a: float = randf() * TAU; Fx.zap(self, r.p + Vector3.UP * ROD_TOP, r.p + Vector3(cos(a) * 1.6, randf_range(1.0, 4.0), sin(a) * 1.6), 0.035)
	for b: Dictionary in braziers:
		if b.t > 0: b.t -= dt; if b.t <= 0: b.fire.emitting = false
		for l2: Array in lamps: if l2[0] == b.lamp: l2[1] = move_toward(l2[1], 3.4 if b.t > 0 else 0.0, dt * 6)

func _blockers() -> void:
	var B := func(a: Vector3, b: Vector3) -> void: var bx := BoxShape3D.new(); bx.size = b - a; _body(bx, Transform3D(Basis.IDENTITY, (a + b) / 2), BLOCK)
	B.call(Vector3(-70, 17.5, -72), Vector3(70, 19.5, 72)); for s: float in [-1.0, 1.0]: B.call(Vector3(62 * s - 1, 0, -72), Vector3(62 * s + 1, 30, 72))
	B.call(Vector3(-70, 0, 65), Vector3(70, 30, 67)); B.call(Vector3(-70, 0, -68), Vector3(70, 30, -66))
	for z: float in GATES: var y := height(0, z); B.call(Vector3(-70, 0, z - 0.6), Vector3(-4.0, 30, z + 0.6)); B.call(Vector3(4.0, 0, z - 0.6), Vector3(70, 30, z + 0.6)); B.call(Vector3(-4.2, y + 7.5, z - 0.6), Vector3(4.2, 30, z + 0.6))

func _air() -> void:
	var p := Fx.particles({"n": 70, "once": false, "life": 7.0, "c": Color(1.0, 1.8, 0.7, 0.9), "c2": Color(0.6, 1.3, 0.5, 0.8), "v": 0.5, "g": Vector3(0.03, 0.02, 0.05), "damp": 0.0, "size": 0.075, "box": Vector3(15, 2.4, 15), "end": 0.2}); p.name = "Pollen"; p.preprocess = 6; add_child(p)

func _murk() -> void: _arena(ground(ARENA[0], ARENA[1]), 15.5, Color(0.20, 0.26, 0.62))
