class_name VillageWorld
extends GladeWorld
## Rootholm (original design): the village round the Great Tree, where the waygates meet. Its people live in villager.gd,
## what they ask for in quests.gd.

const TREE := Vector2(0, -6)
const SMITHY := Vector2(24.5, -18)
const MILL := Vector2(18, -39)
const BED := Vector2(-31.5, 21.0)
const BELL := Vector2(31.5, 22.5)
const GARDEN := [Vector2(-31.5, 14.5), Vector2(-29.5, 23.5), Vector2(-25.0, 11.5)]  # where the Thornlings dig
const STONES := [Color(0.35, 0.95, 0.45), Color(0.40, 0.85, 1.0), Color(0.62, 0.70, 1.0)]
const HOLLOWS := [Vector3(1.55, 5.0, 4.15), Vector3(0, 5.45, 4.3), Vector3(-1.55, 5.0, 4.15)]
var forge := {}
var sails: Node3D
var briars: Node3D
var mill_on := false
var bell: Node3D
var blossoms: MultiMeshInstance3D
var petals: GPUParticles3D
var stones: Array[Node3D] = []
var _spin := 0.0
var _solid := {}

func _init() -> void:
	region = "village"; title = "Rootholm"; files = "village_"; mote_base = 300; prop_tint = Color(1.12, 1.0, 0.86); won_flag = "village"; pool = [30.0, 20.0, 11.0, 11.0]
	wild = []; winds = []; hold = {}; bugs_at = [[-6, 4], [7, 1], [-11, -11], [10, -14], [-24, 27], [26, 27], [-34, -4], [34, -9], [14, -30], [2, 38]]

func _ready() -> void:
	d = JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/village.json")); d.cages = {}; super()
func mood(_p: Vector3) -> String: return "village"
func eye_at(p: Vector3, _dt: float) -> void: _flicker(p)
func _murk() -> void: pass

func terrain_mat() -> ShaderMaterial: var m := super(); m.set_shader_parameter("path_tex", tex("canyon_path")); m.set_shader_parameter("grass_tint", Color(1.06, 1.0, 0.82)); return m

## Late afternoon: a low golden sun and long shadows.
func _light() -> void:
	super(); Fx.earth = Color(0.66, 0.52, 0.34); sun.rotation_degrees = Vector3(-27, 38, 0); sun.light_color = Color(1.0, 0.80, 0.52); sun.light_energy = 2.0
	var sm: ShaderMaterial = env.sky.sky_material; sm.set_shader_parameter("top", Color(0.18, 0.36, 0.66)); sm.set_shader_parameter("mid", Color(0.62, 0.66, 0.74)); sm.set_shader_parameter("low", Color(1.0, 0.74, 0.46))
	env.ambient_light_color = Color(0.62, 0.66, 0.86); env.ambient_light_energy = 0.66; env.tonemap_exposure = 1.10; env.fog_light_color = Color(0.94, 0.74, 0.54); env.fog_depth_begin = 30; env.fog_density = 0.74; env.fog_sun_scatter = 0.30; env.volumetric_fog_albedo = Color(1.0, 0.88, 0.66); env.glow_intensity = 0.65

func _water() -> void:
	var pm := PlaneMesh.new(); pm.size = Vector2(26, 26); pm.subdivide_width = 24; pm.subdivide_depth = 24; var m := ShaderMaterial.new(); m.shader = load("res://shaders/water.gdshader"); m.set_shader_parameter("noise_tex", noise); pm.material = m
	var mi := MeshInstance3D.new(); mi.mesh = pm; mi.position = Vector3(pool[0], 0, pool[1]); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)

func _plants() -> void:
	var g := {}
	for key in ["rocks", "trees", "bushes", "build"]:
		for q in d[key]:
			var id: String = q[0]; var t := Transform3D(Basis(Vector3.UP, q[4]).scaled(Vector3.ONE * q[5]), Vector3(q[1], q[3], q[2])); var k := [id, floori(q[1] / 36.0), floori(q[2] / 36.0)]
			if not g.has(k): g[k] = [] as Array[Transform3D]
			g[k].append(t)
			if key == "rocks": _body(_hull(id), Transform3D(Basis.IDENTITY, t.origin), SOLID).get_child(0).transform.basis = t.basis
			elif key == "trees": var c := CylinderShape3D.new(); c.height = 6; c.radius = {"tree_a": 0.5, "tree_b": 0.45, "tree_c": 1.0}[id] * q[5]; _body(c, Transform3D(Basis.IDENTITY, t.origin + Vector3.UP * 3), SOLID)
			elif key == "build": _built(id, t)
	for k in g: var id2: String = k[0]; _multi(id2, g[k], id2 not in ["bush", "mushroom"], 60.0 if id2 in ["bush", "mushroom"] else 0.0)

func _built(id: String, t: Transform3D) -> void:
	match id:
		"lantern": _post(t.origin, 0.3, 3.2); _lamp(t * Vector3(0.85, 2.7, 0), Color(1.0, 0.72, 0.36), 7.5, 1.5); return
		"bunting": for sx: float in [-4.0, 4.0]: _post(t * Vector3(sx, 0, 0), 0.2, 4.5)
		"garden": var b := BoxShape3D.new(); b.size = Vector3(4.2, 0.5, 2.0); _body(b, t.translated_local(Vector3(0, 0.2, 0)), SOLID)
		"fence": var f := BoxShape3D.new(); f.size = Vector3(3.1, 1.6, 0.25); _body(f, t.translated_local(Vector3(0, 0.6, 0)), SOLID)
		_:
			if not _solid.has(id): _solid[id] = _hard(prop(id))
			_body(_solid[id], Transform3D(Basis.IDENTITY, t.origin), SOLID).get_child(0).transform.basis = t.basis
			if id.begins_with("cottage"): _lamp(t * Vector3(0, 1.9, -4.2), Color(1.0, 0.70, 0.36), 6.5, 1.1)
## The walls of a prop without its leaves.
func _hard(m: Mesh) -> ConcavePolygonShape3D:
	var f := PackedVector3Array()
	for i in m.get_surface_count():
		if "leaves" in (m.surface_get_material(i) as ShaderMaterial).shader.resource_path if m.surface_get_material(i) is ShaderMaterial else true: continue
		var a := m.surface_get_arrays(i); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; for j: int in a[Mesh.ARRAY_INDEX]: f.append(v[j])
	var s := ConcavePolygonShape3D.new(); s.set_faces(f); s.backface_collision = true; return s
func _post(p: Vector3, r: float, h: float) -> void: var c := CylinderShape3D.new(); c.radius = r; c.height = h; _body(c, Transform3D(Basis.IDENTITY, p + Vector3.UP * h * 0.5), SOLID)
## Where a prop from the layout stands.
func spot(id: String) -> Transform3D:
	for q in d.build: if q[0] == id: return Transform3D(Basis(Vector3.UP, q[4]).scaled(Vector3.ONE * q[5]), Vector3(q[1], q[3], q[2]))
	return Transform3D.IDENTITY

func _puzzles() -> void:
	add_gate(ground(0, 57.5), 0.0, Vector3(0, 0, -1), "glade", "", ""); add_gate(ground(-52.5, -2), PI / 2, Vector3(1, 0, 0), "canyon", "won", "This waygate sleeps. The glade's Heartstone would wake it."); add_gate(ground(52.5, -6), PI / 2, Vector3(-1, 0, 0), "ruins", "won2", "This waygate sleeps. A Heartstone from the canyon would wake it.")
	for q in d.motes: motes.append(_mote(v3(q)))
	var s := spot("smithy"); var fp := s * Vector3(0, 1.25, 1.15)
	var f := Fx.particles({"n": 34, "once": false, "life": 0.7, "c": Color(2.6, 1.5, 0.45, 0.9), "c2": Color(1.5, 0.35, 0.06, 0.6), "v": 1.8, "dir": Vector3.UP, "spread": 14.0, "g": Vector3(0, 2.0, 0), "size": 0.75, "end": 0.15, "r": 0.4}); add_child(f); f.position = fp; f.emitting = false
	forge = {"p": fp, "lit": false, "fire": f, "lamp": _lamp(fp + Vector3.UP * 0.5, Color(1.0, 0.55, 0.2), 9.0, 0.0)}
	sails = _piece("sails", Vector3.ZERO); sails.transform = spot("mill") * Transform3D(Basis.IDENTITY, Vector3(0, 7.0, -2.95)); sails.rotate_object_local(Vector3.BACK, 0.35)
	briars = Node3D.new(); add_child(briars); briars.transform = spot("mill") * Transform3D(Basis.IDENTITY, Vector3(0, 7.0, -3.05))
	for i in 5: var b := MeshInstance3D.new(); b.mesh = prop("bush"); b.scale = Vector3.ONE * (0.75 if i == 0 else 0.5); b.position = Vector3(cos(i * 1.6) * 1.1, sin(i * 1.6) * 1.1, 0) if i > 0 else Vector3(0, -0.4, 0); b.rotation = Vector3(0.6, i, 0); briars.add_child(b)
	bell = _piece("bell", ground(BELL.x, BELL.y) + Vector3.UP * 0.1, 0.6); bell.rotation.x = 0.5; var bl := OmniLight3D.new(); bl.light_color = Color(1, 0.85, 0.45); bl.omni_range = 5; bl.light_energy = 1.6; bl.position.y = 0.6; bell.add_child(bl); bell.visible = false
	var bp := ground(BED.x, BED.y); _piece("seedbed", bp, 0.4); bed = {"p": bp, "grown": false}; bed.light = _lamp(bp + Vector3.UP * 0.9, Color(0.5, 1.0, 0.35), 4.0, 0.8)
	var sp := Fx.particles({"n": 12, "once": false, "life": 1.8, "c": Color(0.8, 1.8, 0.5), "c2": Color(0.4, 1.0, 0.3), "v": 0.6, "g": Vector3(0, 0.6, 0), "size": 0.12, "r": 0.8}); sp.position = bp + Vector3.UP * 0.4; add_child(sp); bed.motes = sp
	_tree()

## The three hollows of the Great Tree, its blossom and the petals that fall from it.
func _tree() -> void:
	var t := spot("great_tree")
	for i in 3:
		var n := Node3D.new(); add_child(n); n.position = Vector3(TREE.x, t.origin.y, TREE.y) + HOLLOWS[i]; var h := MeshInstance3D.new(); h.mesh = prop("heartstone"); h.scale = Vector3.ONE * 0.62; var m := (h.mesh.surface_get_material(0) as ShaderMaterial).duplicate() as ShaderMaterial; m.set_shader_parameter("color", STONES[i]); m.set_shader_parameter("glow", 1.5); h.material_override = m; n.add_child(h)
		var l := OmniLight3D.new(); l.light_color = STONES[i]; l.omni_range = 7; l.light_energy = 2.4; n.add_child(l); n.visible = false; stones.append(n)
	var gm := prop("great_tree"); var pts := PackedVector3Array(); var nrm := PackedVector3Array()
	for i in gm.get_surface_count(): if "leaves" in (gm.surface_get_material(i) as ShaderMaterial).shader.resource_path: pts = gm.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]; nrm = gm.surface_get_arrays(i)[Mesh.ARRAY_NORMAL]
	var r := RandomNumberGenerator.new(); r.seed = 4; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = _blossom(); mm.instance_count = 900
	for i in 900:
		var k := r.randi() % pts.size(); var y := (nrm[k] + Vector3(r.randf() - 0.5, r.randf() - 0.3, r.randf() - 0.5)).normalized(); var x := y.cross(Vector3(0.3, 0.2, 0.9)).normalized()
		mm.set_instance_transform(i, t * Transform3D(Basis(x, y, x.cross(y)).scaled(Vector3.ONE * r.randf_range(0.28, 0.55)), pts[k] + y * 0.25))
	mm.visible_instance_count = 0; blossoms = MultiMeshInstance3D.new(); blossoms.multimesh = mm; blossoms.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(blossoms)
	petals = Fx.particles({"n": 90, "once": false, "life": 9.0, "c": Color(1.0, 0.72, 0.84, 0.95), "c2": Color(1.0, 0.86, 0.9, 0.9), "add": false, "v": 0.4, "dir": Vector3.DOWN, "spread": 60.0, "g": Vector3(0.12, -0.42, 0.08), "damp": 0.0, "size": 0.16, "box": Vector3(11, 3, 11), "end": 1.0}); add_child(petals); petals.position = Vector3(TREE.x, t.origin.y + 15.0, TREE.y); petals.preprocess = 8.0; petals.emitting = false; petals.visible = false
	bloom(0, true)
func _blossom() -> Mesh:  # five petals round a yellow heart
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 5:
		var a := i * TAU / 5; var o := Vector3(cos(a), 0.28, sin(a)); var u := Vector3(cos(a - 0.52), 0.14, sin(a - 0.52)) * 0.72; var v := Vector3(cos(a + 0.52), 0.14, sin(a + 0.52)) * 0.72
		for q: Array in [[Vector3.ZERO, Color(1.0, 0.80, 0.35)], [u, Color(1.0, 0.58, 0.76)], [o, Color(1.0, 0.80, 0.90)], [Vector3.ZERO, Color(1.0, 0.80, 0.35)], [o, Color(1.0, 0.80, 0.90)], [v, Color(1.0, 0.58, 0.76)]]: st.set_color(q[1]); st.set_normal(Vector3.UP); st.add_vertex(q[0])
	var m := StandardMaterial3D.new(); m.vertex_color_use_as_albedo = true; m.vertex_color_is_srgb = true; m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.roughness = 0.8; m.emission_enabled = true; m.emission = Color(0.35, 0.16, 0.22); st.set_material(m); return st.commit()

## How far the Great Tree has come back to life: 0 to 3 Heartstones.
func bloom(n: int, quick := false) -> void:
	for i in 3: stones[i].visible = i < n
	petals.emitting = n > 0; petals.visible = n > 0; petals.amount_ratio = [0.0, 0.3, 0.6, 1.0][n]
	var want: Color = [Color(0.86, 0.72, 0.42), Color(0.90, 0.92, 0.58), Color(0.92, 1.04, 0.70), Color(1.0, 1.08, 0.80)][n]; var gm := prop("great_tree"); var mm := blossoms.multimesh; var from := mm.visible_instance_count; var to := 300 * n
	for i in gm.get_surface_count():
		var m := gm.surface_get_material(i) as ShaderMaterial; if "leaves" not in m.shader.resource_path: continue
		var was: Variant = m.get_shader_parameter("tint"); if quick or not was is Color: m.set_shader_parameter("tint", want)
		else: create_tween().tween_method(func(k: float) -> void: m.set_shader_parameter("tint", (was as Color).lerp(want, k)), 0.0, 1.0, 2.5)
	if quick: mm.visible_instance_count = to
	else: create_tween().tween_method(func(k: float) -> void: mm.visible_instance_count = int(lerpf(from, to, k)), 0.0, 1.0, 3.0)

func kindle(c: Vector3, r: float) -> bool:
	if forge.lit or Vector2(forge.p.x - c.x, forge.p.z - c.z).length() > r + 1.6 or absf(forge.p.y - c.y) > 3.0: return false
	light_forge(); Fx.burst(self, forge.p, {"n": 50, "c": Color(2.8, 1.6, 0.5), "c2": Color(1.6, 0.4, 0.06), "v": 5.0, "dir": Vector3.UP, "spread": 40.0, "size": 0.7, "life": 0.7, "light": 6.0}); return true
func light_forge() -> void:
	forge.lit = true; forge.fire.emitting = true
	for l: Array in lamps: if l[0] == forge.lamp: l[1] = 3.2
	var m := spot("smithy") * Vector3(0, 6.2, 1.15); var s := Fx.particles({"n": 18, "once": false, "life": 4.0, "c": Color(0.75, 0.72, 0.72, 0.35), "c2": Color(0.6, 0.6, 0.66, 0.2), "add": false, "tex": "smoke", "v": 1.0, "dir": Vector3.UP, "spread": 10.0, "g": Vector3(0.25, 0.35, 0), "damp": 0.0, "size": 1.5, "end": 2.2, "r": 0.2}); add_child(s); s.position = m

func turn_mill(quick := false) -> void:
	if mill_on: return
	mill_on = true; winds.append([12.0, -37.0, 15.0]); _wind(winds[0])
	if quick: briars.visible = false; _spin = 0.7
	else: Fx.burst(self, briars.global_position, {"n": 60, "c": Color(0.5, 0.75, 0.3), "c2": Color(0.35, 0.5, 0.2), "add": false, "v": 9.0, "size": 0.35, "life": 1.2, "g": Vector3(0, -7, 0)}); briars.visible = false

func grow(quick := false) -> void:
	if bed.grown: return
	bed.grown = true; (bed.motes as GPUParticles3D).emitting = false
	for i in 7:
		var a := i * TAU / 7; var p := (bed.p as Vector3) + Vector3(cos(a) * 1.5, 0, sin(a) * 1.5) * (0.0 if i == 0 else 1.0); p.y = height(p.x, p.z) - 0.05; var m := _piece("glowcap" if i % 2 == 0 else "mushroom", p, a, 0.9 if i == 0 else 0.6)
		if not quick: var s := m.scale; m.scale = Vector3.ONE * 0.02; m.create_tween().tween_property(m, "scale", s, 1.1).set_delay(0.12 * i).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _process(dt: float) -> void:
	super(dt)
	_spin = move_toward(_spin, 0.7 if mill_on else 0.0, dt * 0.25); if _spin > 0: sails.rotate_object_local(Vector3.BACK, -_spin * dt)
	elif sails: sails.rotate_object_local(Vector3.BACK, sin(_t * 1.3) * 0.0006)
	for i in 3: if stones[i].visible: stones[i].get_child(0).rotation.y = _t * 0.7 + i

func _blockers() -> void:
	var B := func(a: Vector3, b: Vector3) -> void: var bx := BoxShape3D.new(); bx.size = b - a; _body(bx, Transform3D(Basis.IDENTITY, (a + b) / 2), BLOCK)
	for s: float in [-1.0, 1.0]: B.call(Vector3(64 * s - 1, -5, -72), Vector3(64 * s + 1, 60, 72)); B.call(Vector3(-72, -5, 64 * s - 1), Vector3(72, 60, 64 * s + 1))

func _air() -> void:
	var p := Fx.particles({"n": 90, "once": false, "life": 9.0, "c": Color(1.5, 1.2, 0.6, 0.75), "c2": Color(1.2, 0.9, 0.45, 0.6), "v": 0.35, "g": Vector3(0.05, 0.03, 0.02), "damp": 0.0, "size": 0.05, "box": Vector3(16, 4, 16), "end": 0.6}); p.name = "Pollen"; p.preprocess = 6; add_child(p)
