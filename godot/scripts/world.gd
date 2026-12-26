class_name GladeWorld
extends Node3D
## Whisperwood Glade: builds terrain, plants, water, light and the puzzle pieces from the generated layout.
## Other places extend this and replace the parts that differ (see canyon_world.gd).

static func make(region_: String) -> GladeWorld: return {"canyon": CanyonWorld, "ruins": RuinsWorld, "village": VillageWorld}.get(region_, GladeWorld).new()

const SOLID := 1
const BLOCK := 8  # invisible walls that stop bodies but not the camera
const WILD := [["boulderling", 8, -19], ["boulderling", 6, -43], ["cinderling", 24, 25], ["cinderling", -44, 14], ["rimeling", -20, 4], ["rimeling", -14, -41], ["thornguard", 20, -11], ["thornguard", 36, -42], ["thornguard", -38, 38]]  # elemental foes
const BUGS := [[4, 38], [-6, 14], [3, 1], [17, -13], [-22, -2], [-45, 10], [-12, -41], [12, -44], [-35, -48], [22, 22]]  # where glow gathers
const BOSS := [12, 15]
const GOLEM := [-46, 43]
const WINDS := [[16, -25, 13.0], [25, 1, 11.0], [-16, 8, 10.0]]  # x, z, height of the rising wind
const HOLD := {"clingtail": [22, -2], "galecrest": [24, -46], "magmaback": [-19, -38], "lumisprite": [-46, 22]}  # cages added after the first layout
const GLOOM := [-54, -49, 7.0]
# what a region puts where; other regions set their own in _init
var region := "glade"
var title := "Whisperwood Glade"
var wild: Array = WILD
var bugs_at: Array = BUGS
var winds: Array = WINDS
var hold: Dictionary = HOLD
var pool := [42.0, 10.0, 23.0, 25.0]  # middle and half size of the water
var files := ""  # what the layout's file names start with
var mote_base := 0  # motes are saved by number, a hundred to a region
var won_flag := "won"
var deep := 0.0  # 0 in the sun, 1 in the dark of a cave: how much Fenna's own light is needed
var lamps: Array = []  # [light, strength, phase]
var gates: Array = []  # {p, to, need, asleep, veil, out}
var braziers: Array = []
var rods: Array = []
var bed := {}
var plates: Array = []
var vents: Array = []
var palisade: StaticBody3D
var mists: Array = []  # [centre, material list, how thick]
var gloom_open := 0.0
var gloom_at := Vector3.ZERO
var gloom: ShaderMaterial
var moon: Node3D
var d: Dictionary
var n := 0
var step := 0.5
var half := 72.0
var hgt: PackedFloat32Array
var paint: PackedFloat32Array
var sun: DirectionalLight3D
var env: Environment
var grass_mat: ShaderMaterial
var noise: Texture2D
var cracked: StaticBody3D
var ice: StaticBody3D
var ice_mat: ShaderMaterial
var ice_hp := 1.0
var cages := {}
var motes: Array[Node3D] = []
var heartstone: Node3D
var leaf_mats: Array[ShaderMaterial] = []
var _mesh_cache := {}
var _t := 0.0
var fields: Array = []

func tex(name_: String) -> Texture2D:
	var free := "res://assets/textures/free/%s.png" % name_
	return load(free) if ResourceLoader.exists(free) else load("res://assets/textures/%s.png" % name_)

func _ready() -> void:
	if d.is_empty(): d = JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/%s.json" % region))
	n = int(d.size); step = d.step; half = d.half
	hgt = FileAccess.get_file_as_bytes("res://assets/world/%sheight.bin" % files).to_float32_array()
	paint = FileAccess.get_file_as_bytes("res://assets/world/%spaint.bin" % files).to_float32_array()
	noise = load("res://assets/textures/detail.png")
	_light(); _terrain(); _far(); _water(); _plants(); _grass(); _puzzles(); _blockers(); _air(); _winds(); _murk()

## Is there water deep enough to swim in here?
func wet(p: Vector3) -> bool: return in_pool(p) and height(p.x, p.z) < -0.35
func in_pool(p: Vector3) -> bool: return absf(p.x - pool[0]) < pool[2] and absf(p.z - pool[1]) < pool[3]
## Where Fenna wakes up after fainting, and which music suits a place.
func wake_at(_p: Vector3) -> Vector3: return v3(d.spawn)
func mood(p: Vector3) -> String: return "quiet" if p.y > 5.5 or p.x < -38 else "glade"
## Called every frame with the camera's place, so a region can change its light.
func eye_at(_p: Vector3, _dt: float) -> void: pass

func height(x: float, z: float) -> float:
	var fx := clampf((x + half) / step, 0, n - 1.001); var fz := clampf((z + half) / step, 0, n - 1.001)
	var i := int(fx); var j := int(fz); var a := fx - i; var b := fz - j
	return lerpf(lerpf(hgt[j * n + i], hgt[j * n + i + 1], a), lerpf(hgt[(j + 1) * n + i], hgt[(j + 1) * n + i + 1], a), b)

func pnt(x: float, z: float, k: int) -> float:
	var i := clampi(roundi((x + half) / step), 0, n - 1); var j := clampi(roundi((z + half) / step), 0, n - 1)
	return paint[(j * n + i) * 4 + k]

func ground(x: float, z: float) -> Vector3: return Vector3(x, height(x, z), z)

## How strongly the wind lifts at a point, 0 outside the columns.
func lift(p: Vector3) -> float:
	for w in winds: if Vector2(p.x - w[0], p.z - w[1]).length() < 2.1 and p.y < height(w[0], w[1]) + w[2]: return 1.0
	return 0.0

func _murk() -> void:
	_arena(ground(BOSS[0], BOSS[1]), 17.0, Color(0.22, 0.72, 0.66)); _arena(ground(GOLEM[0], GOLEM[1]), 14.0, Color(0.55, 0.50, 0.95)); _shafts()
	var c := ground(GLOOM[0], GLOOM[1]); gloom = ShaderMaterial.new(); gloom.shader = load("res://shaders/gloom.gdshader"); gloom.set_shader_parameter("noise_tex", noise); gloom.set_shader_parameter("centre", c)
	for i in 5: var m := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = GLOOM[2] * (1.12 - i * 0.17); s.height = s.radius * 1.5; s.radial_segments = 32; s.rings = 14; s.material = gloom; m.mesh = s; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.position = c + Vector3.UP * 0.6; add_child(m)
	moon = Node3D.new(); moon.position = c + Vector3.UP * 1.3; add_child(moon); var h := MeshInstance3D.new(); h.mesh = prop("heartstone"); h.scale = Vector3.ONE * 0.7; var hm := (h.mesh.surface_get_material(0) as ShaderMaterial).duplicate() as ShaderMaterial; hm.set_shader_parameter("color", Color(0.75, 0.8, 1.6)); hm.set_shader_parameter("glow", 1.4); h.material_override = hm; moon.add_child(h); var l := OmniLight3D.new(); l.light_color = Color(0.75, 0.8, 1); l.omni_range = 7; l.light_energy = 1.6; moon.add_child(l)

func _winds() -> void: for w in winds: _wind(w)
func _wind(w: Array) -> void:
	var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 2.3; c.bottom_radius = 1.7; c.height = w[2]; c.cap_top = false; c.cap_bottom = false; c.radial_segments = 20; var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/updraft.gdshader"); sm.set_shader_parameter("noise_tex", noise); c.material = sm; m.mesh = c; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); m.position = ground(w[0], w[1]) + Vector3.UP * w[2] * 0.5
	var p := Fx.particles({"n": 26, "once": false, "life": 2.0, "c": Color(1.3, 1.5, 1.4, 0.8), "c2": Color(0.8, 1, 0.9, 0.5), "v": w[2] * 0.55, "dir": Vector3.UP, "spread": 4.0, "damp": 0.0, "g": Vector3.ZERO, "size": 0.14, "box": Vector3(1.4, 0.2, 1.4), "end": 0.6}); add_child(p); p.position = ground(w[0], w[1]) + Vector3.UP * 0.3

func v3(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])

func _light() -> void:
	Fx.earth = Color(0.72, 0.62, 0.46); sun = DirectionalLight3D.new(); add_child(sun)
	sun.rotation_degrees = Vector3(-44, 52, 0); sun.light_color = Color(1.0, 0.92, 0.74); sun.light_energy = 1.75
	sun.shadow_enabled = true; sun.directional_shadow_max_distance = 85; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.shadow_blur = 1.3; sun.light_angular_distance = 0.6; sun.directional_shadow_split_1 = 0.09; sun.directional_shadow_split_2 = 0.24
	sun.light_volumetric_fog_energy = 1.8
	var we := WorldEnvironment.new(); add_child(we); env = Environment.new(); we.environment = env
	var sky := Sky.new(); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/sky.gdshader"); sm.set_shader_parameter("noise_tex", noise)
	sky.sky_material = sm; sky.radiance_size = Sky.RADIANCE_SIZE_128
	env.background_mode = Environment.BG_SKY; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.56, 0.72, 0.86); env.ambient_light_energy = 0.62
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_exposure = 1.08; env.tonemap_white = 3.2
	env.glow_enabled = true; env.glow_intensity = 0.55; env.glow_strength = 1.05; env.glow_bloom = 0.10; env.glow_hdr_threshold = 0.95; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_light_color = Color(0.66, 0.80, 0.86); env.fog_depth_begin = 24; env.fog_depth_end = 330; env.fog_depth_curve = 0.75; env.fog_density = 0.80; env.fog_sky_affect = 0.0; env.fog_sun_scatter = 0.18
	env.adjustment_enabled = true; env.adjustment_saturation = 1.08; env.adjustment_contrast = 1.05
	quality(2)

## 0 low, 1 medium, 2 high
func quality(q: int) -> void:
	var fwd := RenderingServer.get_current_rendering_method() == "forward_plus"
	env.ssao_enabled = q >= 1 and fwd; env.ssao_radius = 1.3; env.ssao_intensity = 2.2; env.ssao_light_affect = 0.15
	env.volumetric_fog_enabled = q >= 2 and fwd; env.volumetric_fog_density = 0.0065; env.volumetric_fog_albedo = Color(0.95, 0.96, 0.85); env.volumetric_fog_length = 60; env.volumetric_fog_ambient_inject = 0.25; env.volumetric_fog_anisotropy = 0.55; env.volumetric_fog_sky_affect = 0.0
	sun.directional_shadow_max_distance = [45.0, 65.0, 85.0][q]
	var phone := OS.has_feature("mobile") or "--touch" in OS.get_cmdline_user_args()
	if phone: sun.directional_shadow_max_distance = [32.0, 45.0, 60.0][q]; env.volumetric_fog_enabled = false; env.ssao_enabled = false
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if q == 0 or phone else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	for f in fields: f[0].visibility_range_end = f[1] * ([0.45, 0.65, 0.9][q] if phone else [0.6, 0.85, 1.0][q]); (f[0] as MultiMeshInstance3D).multimesh.visible_instance_count = int((f[0] as MultiMeshInstance3D).multimesh.instance_count * ([0.5, 0.7, 1.0][q] if phone else [0.65, 1.0, 1.0][q]))
	if is_inside_tree():
		get_viewport().anisotropic_filtering_level = Viewport.ANISOTROPY_2X if phone or q == 0 else Viewport.ANISOTROPY_4X
		get_viewport().msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][q]
		get_viewport().scaling_3d_scale = [0.7, 0.85, 1.0][q] if phone else 1.0

func terrain_mat() -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/terrain.gdshader")
	for k in ["grass", "path", "rock", "sand"]: m.set_shader_parameter(k + "_tex", tex(k))
	m.set_shader_parameter("noise_tex", noise)
	return m

func _terrain() -> void:
	var mat := terrain_mat(); var c := 36
	for cz in range(0, n - 1, c):
		for cx in range(0, n - 1, c):
			var V := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var I := PackedInt32Array(); var F := PackedVector3Array()
			for j in range(cz, cz + c + 1):
				for i in range(cx, cx + c + 1):
					var k := j * n + i
					V.append(Vector3(i * step - half, hgt[k], j * step - half))
					var l := hgt[k - 1 if i > 0 else k]; var r := hgt[k + 1 if i < n - 1 else k]; var u := hgt[k - n if j > 0 else k]; var b := hgt[k + n if j < n - 1 else k]
					N.append(Vector3(l - r, 2 * step, u - b).normalized())
					C.append(Color(paint[k * 4], paint[k * 4 + 1], paint[k * 4 + 2], paint[k * 4 + 3]))
			var w := c + 1
			for j in c:
				for i in c:
					var a := j * w + i
					# split along the flatter diagonal so cliffs stay clean
					if absf(V[a].y - V[a + w + 1].y) < absf(V[a + 1].y - V[a + w].y): I.append_array([a, a + 1, a + w + 1, a, a + w + 1, a + w])
					else: I.append_array([a, a + 1, a + w, a + 1, a + w + 1, a + w])
			for q in I: F.append(V[q])
			var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = V; arr[Mesh.ARRAY_NORMAL] = N; arr[Mesh.ARRAY_COLOR] = C; arr[Mesh.ARRAY_INDEX] = I
			var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); m.surface_set_material(0, mat)
			var mi := MeshInstance3D.new(); mi.mesh = m; add_child(mi)
			var sh := ConcavePolygonShape3D.new(); sh.set_faces(F); sh.backface_collision = true
			_body(sh, Transform3D.IDENTITY, SOLID)

func _body(sh: Shape3D, t: Transform3D, layer: int, parent: Node = self) -> StaticBody3D:
	var b := StaticBody3D.new(); var cs := CollisionShape3D.new(); cs.shape = sh; b.add_child(cs); b.transform = t; b.collision_layer = layer; b.collision_mask = 0; parent.add_child(b); return b

func _far() -> void:
	var a := FileAccess.get_file_as_bytes("res://assets/world/%sfar.bin" % files).to_float32_array(); var m := int(a[0])
	var V := PackedVector3Array(); var C := PackedColorArray(); var I := PackedInt32Array()
	for j in m:
		for i in m:
			V.append(Vector3(a[1 + i], a[1 + m + j * m + i], a[1 + j])); C.append(Color(0, 0, 0, 1))
	for j in m - 1:
		for i in m - 1:
			var k := j * m + i
			if absf(V[k].x + V[k + 1].x) < 144 and absf(V[k].z + V[k + m].z) < 144: continue
			I.append_array([k, k + 1, k + m, k + 1, k + m + 1, k + m])
	var st := SurfaceTool.new(); var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = V; arr[Mesh.ARRAY_COLOR] = C; arr[Mesh.ARRAY_INDEX] = I
	st.create_from_arrays(arr); st.generate_normals(); st.set_material(terrain_mat())
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); _woods(a, m, V)

## Distant woods.
func _woods(a: PackedFloat32Array, m: int, V: PackedVector3Array) -> void:
	var ring := {}; var rng := RandomNumberGenerator.new(); rng.seed = 9
	for i in 900:
		var ang := rng.randf() * TAU; var r := rng.randf_range(82, 250); var x := cos(ang) * r; var z := sin(ang) * r
		if maxf(absf(x), absf(z)) < 74: continue
		var fi := 0; while fi < m - 2 and a[2 + fi] < x: fi += 1
		var fj := 0; while fj < m - 2 and a[2 + fj] < z: fj += 1
		var u := (x - a[1 + fi]) / (a[2 + fi] - a[1 + fi]); var v := (z - a[1 + fj]) / (a[2 + fj] - a[1 + fj])
		var y := lerpf(lerpf(V[fj * m + fi].y, V[fj * m + fi + 1].y, u), lerpf(V[(fj + 1) * m + fi].y, V[(fj + 1) * m + fi + 1].y, u), v)
		var k := int(ang / TAU * 12)  # twelve slices, so the ones behind the camera are skipped
		if not ring.has(k): ring[k] = [] as Array[Transform3D]
		ring[k].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(1.0, 1.7)), Vector3(x, y - 0.6, z)))
	for k in ring: _multi("tree_far", ring[k], false)

func _water() -> void:
	var pm := PlaneMesh.new(); pm.size = Vector2(46, 50); pm.subdivide_width = 40; pm.subdivide_depth = 40
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/water.gdshader"); m.set_shader_parameter("noise_tex", noise); pm.material = m
	var mi := MeshInstance3D.new(); mi.mesh = pm; mi.position = Vector3(42, d.water, 10); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)

## Texture, brightness and grain size of the canyon and cave props.
const PROPS := {"pillar": ["canyon_rock", 2.0, 0.22], "spire": ["canyon_rock", 2.0, 0.22], "slab": ["canyon_rock", 2.0, 0.24], "canyon_arch": ["canyon_rock", 2.0, 0.17], "stone_gate": ["canyon_path", 1.45, 0.4], "stone_door": ["canyon_path", 1.4, 0.4], "plate": ["canyon_path", 1.45, 0.5], "aloe": ["detail", 1.7, 0.6], "deadbush": ["bark", 1.5, 0.8], "palisade": ["bark", 1.5, 0.5], "ribs": ["detail", 1.75, 0.4],
	"cottage_a": ["detail", 1.75, 0.45], "cottage_b": ["detail", 1.75, 0.45], "cottage_c": ["bark", 1.6, 0.45], "smithy": ["detail", 1.75, 0.45], "mill": ["detail", 1.75, 0.4], "sails": ["detail", 1.8, 0.6], "stall": ["detail", 1.8, 0.6], "well": ["detail", 1.75, 0.6], "lantern": ["detail", 1.7, 0.8], "fence": ["bark", 1.6, 0.7], "signpost": ["bark", 1.6, 0.7], "stores": ["detail", 1.75, 0.8], "bench": ["bark", 1.6, 0.8], "garden": ["detail", 1.75, 0.8],
	"bunting": ["detail", 1.85, 0.8], "boat": ["bark", 1.6, 0.7], "jetty": ["bark", 1.6, 0.7], "great_tree": ["bark", 1.6, 0.35], "bell": ["detail", 1.9, 0.9],
	"iron_gate": ["detail", 1.7, 0.5], "rod": ["detail", 1.75, 0.5], "ghost_tree": ["bark", 1.7, 0.6], "tangle": ["bark", 1.6, 0.6], "stalagmite": ["cave_rock", 2.7, 0.35], "vent": ["cave_rock", 2.7, 0.4], "glowcap": ["detail", 1.8, 0.8], "crystal_a": ["cave_rock", 2.4, 0.5], "crystal_b": ["cave_rock", 2.4, 0.5], "crystal_c": ["cave_rock", 2.4, 0.5]}
var prop_tint := Color.WHITE  # the glade's grey rocks take on the colour of the region
## Mesh of a prop with game materials.
func prop(id: String) -> Mesh:
	if _mesh_cache.has(id): return _mesh_cache[id]
	var s: Node = load("res://assets/props/%s.glb" % id).instantiate()
	var mesh: ArrayMesh = (s.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh.duplicate(); s.free()
	for i in mesh.get_surface_count():
		var nm: String = mesh.surface_get_material(i).resource_name; var m := ShaderMaterial.new()
		if "window" in nm: var wm := StandardMaterial3D.new(); wm.albedo_color = Color(1.0, 0.75, 0.40); wm.emission_enabled = true; wm.emission = Color(1.0, 0.62, 0.26); wm.emission_energy_multiplier = 1.5; mesh.surface_set_material(i, wm); continue
		if "leaves" in nm:
			m.shader = load("res://shaders/leaves.gdshader"); m.set_shader_parameter("tex", tex("leaves"))
			if id != "tree_far": leaf_mats.append(m)
			m.set_shader_parameter("tint", {"tree_a": Color(1.0, 1.0, 0.95), "tree_far": Color(1.0, 1.0, 0.95), "tree_b": Color(0.82, 0.98, 0.72), "tree_c": Color(0.80, 0.92, 0.78), "bush": Color(0.92, 1.0, 0.8)}.get(id, Color.WHITE))
		elif "crystal" in nm:
			m.shader = load("res://shaders/crystal.gdshader"); m.set_shader_parameter("color", Color.WHITE)
		else:
			m.shader = load("res://shaders/prop.gdshader")
			if PROPS.has(id): var q: Array = PROPS[id]; m.set_shader_parameter("tex", tex(q[0])); m.set_shader_parameter("gain", q[1]); m.set_shader_parameter("scale", q[2]); mesh.surface_set_material(i, m); continue
			if prop_tint != Color.WHITE and id.begins_with("rock"): m.set_shader_parameter("tint", prop_tint)
			if region == "canyon" and id.begins_with("rock"): m.set_shader_parameter("bare", 1.0); m.set_shader_parameter("tex", tex("canyon_rock")); m.set_shader_parameter("gain", 2.6); m.set_shader_parameter("scale", 0.24); mesh.surface_set_material(i, m); continue
			var wood := id.begins_with("tree") or id in ["bush", "cage", "vine_wall"]
			m.set_shader_parameter("tex", tex("bark" if wood else ("detail" if id == "mushroom" else "rock"))); m.set_shader_parameter("gain", 1.55 if wood else (2.0 if id == "mushroom" else 2.1))
			m.set_shader_parameter("scale", 0.55 if wood else 0.33); m.set_shader_parameter("stretch", Vector2(1.0, 0.45) if wood else Vector2.ONE)
		mesh.surface_set_material(i, m)
	_mesh_cache[id] = mesh
	return mesh

func _multi(id: String, xs: Array[Transform3D], shadow := true, vis := 0.0) -> void:
	if xs.is_empty(): return
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = prop(id); mm.instance_count = xs.size()
	for i in xs.size(): mm.set_instance_transform(i, xs[i])
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if vis > 0: mi.visibility_range_end = vis
	add_child(mi)

var _hulls := {}
## A prop's collision shape is worked out once and shared, which saves many seconds of loading.
func _hull(id: String) -> ConvexPolygonShape3D:
	if not _hulls.has(id): _hulls[id] = prop(id).create_convex_shape(true, true)
	return _hulls[id]

func _plants() -> void:
	# group by 48 m cells so off-screen groups are culled
	var g := {}
	for key in ["trees", "rim", "rocks", "cliffs", "bushes", "deco"]:
		for q in d[key]:
			var t := Transform3D(Basis(Vector3.UP, q[4]).scaled(Vector3.ONE * q[5]), Vector3(q[1], q[3], q[2]))
			var k := [q[0], floori(q[1] / 48.0), floori(q[2] / 48.0), key != "rim"]
			if not g.has(k): g[k] = [] as Array[Transform3D]
			g[k].append(t)
			if key == "trees":
				var c := CylinderShape3D.new(); c.height = 6; c.radius = {"tree_a": 0.5, "tree_b": 0.45, "tree_c": 1.0}[q[0]] * q[5]; _body(c, Transform3D(Basis.IDENTITY, t.origin + Vector3.UP * 3), SOLID)
			elif key == "rocks":
				var h := _hull(q[0]); _body(h, Transform3D(Basis.IDENTITY, t.origin), SOLID).get_child(0).transform.basis = t.basis
			elif key == "cliffs":
				var h2 := _hull(q[0]); _body(h2, Transform3D(Basis.IDENTITY, t.origin), SOLID).get_child(0).transform.basis = t.basis
	for k in g: _multi(k[0], g[k], k[3])

func _grass() -> void:
	grass_mat = ShaderMaterial.new(); grass_mat.shader = load("res://shaders/grass.gdshader"); grass_mat.set_shader_parameter("noise_tex", noise)
	var tuft := _tuft(); var fl: Array[Mesh] = [_flower(Color(1.0, 0.82, 0.25)), _flower(Color(0.95, 0.95, 1.0)), _flower(Color(0.80, 0.42, 0.95))]
	var rng := RandomNumberGenerator.new(); rng.seed = 21; var cell := 12.0
	for cz in range(-6, 6):
		for cx in range(-6, 6):
			var xs: Array[Transform3D] = []; var cu: Array[Color] = []; var fx: Array = [[], [], []]
			for i in 900:
				var x := (cx + rng.randf()) * cell; var z := (cz + rng.randf()) * cell; var y := height(x, z)
				if y < 0.25 or maxf(absf(x), absf(z)) > 66: continue
				var pa := pnt(x, z, 0); var slope := absf(height(x + 0.4, z) - y) + absf(height(x, z + 0.4) - y)
				if pa > 0.42 or pnt(x, z, 1) > 0.4 or slope > 0.55: continue
				var img := noise.get_width()
				var patch := sin(x * 0.31 + sin(z * 0.23) * 2.0) * cos(z * 0.27 + sin(x * 0.19) * 2.0)  # tall patches and short lawn
				var edge := clampf(pa * 3.0, 0, 1)  # taller fringe along the path
				if patch < -0.15 and edge < 0.1 and rng.randf() < 0.62: continue
				var s := rng.randf_range(0.7, 1.15) * (0.72 + 0.55 * smoothstep(-0.2, 0.7, patch) + 0.35 * edge)
				xs.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s, s)), Vector3(x, y - 0.03, z)))
				cu.append(Color(rng.randf(), 0.45 + 0.55 * pnt(x, z, 3), 0, 0))
				if rng.randf() < 0.035 + 0.05 * float(patch > 0.4): fx[absi(floori(x / 9.0) + floori(z / 7.0)) % 3].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.8, 1.3)), Vector3(x, y, z)))
			_field(tuft, xs, cu, 62.0)
			for k in 3:
				var fc: Array[Color] = []; var ft: Array[Transform3D] = []; ft.assign(fx[k])
				for q in ft: fc.append(Color(0.5, 1, 0, 0))
				_field(fl[k], ft, fc, 48.0)

func _field(mesh: Mesh, xs: Array[Transform3D], cu: Array[Color], vis: float) -> void:
	if xs.is_empty(): return
	var c := Vector3.ZERO
	for t in xs: c += t.origin
	c /= xs.size()
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = mesh; mm.instance_count = xs.size()
	for i in xs.size(): mm.set_instance_transform(i, xs[i].translated(-c)); mm.set_instance_custom_data(i, cu[i])
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.position = c; mi.material_override = grass_mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = vis; mi.visibility_range_end_margin = 6; add_child(mi); fields.append([mi, vis])

func _tuft() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var rng := RandomNumberGenerator.new(); rng.seed = 2
	for b in 9:
		var a := rng.randf() * TAU; var o := Vector3(rng.randf_range(-0.17, 0.17), 0, rng.randf_range(-0.17, 0.17)); var h := rng.randf_range(0.26, 0.5); var lean := rng.randf_range(0.08, 0.26); var w := rng.randf_range(0.018, 0.030)
		var side := Vector3(cos(a), 0, sin(a)); var dir := Vector3(-sin(a), 0, cos(a)); var p: Array[Vector3] = []; var u: Array[float] = []
		for s in 3:
			var t := s / 3.0; var c := o + dir * lean * t * t + Vector3.UP * h * t; p.append(c - side * w * (1 - t * 0.6)); p.append(c + side * w * (1 - t * 0.6)); u.append(t); u.append(t)
		p.append(o + dir * lean + Vector3.UP * h); u.append(1.0)
		for f in [[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4], [4, 5, 6]]:
			for k in f: st.set_color(Color(0, 0, 0, 0)); st.set_uv(Vector2(0, u[k])); st.set_normal(Vector3.UP); st.add_vertex(p[k])
	return st.commit()

func _flower(c: Color) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var add := func(p: Vector3, col: Color, t: float) -> void: st.set_color(col); st.set_uv(Vector2(0, t)); st.set_normal(Vector3.UP); st.add_vertex(p)
	for f in 3:
		var o := Vector3(cos(f * 2.1) * 0.14, 0, sin(f * 2.1) * 0.14) * float(f > 0); var h := 0.42 - f * 0.08; var g := Color(0.10, 0.22, 0.04, 1)
		for q in [Vector3(-0.012, 0, 0), Vector3(0.012, 0, 0), Vector3(0, h, 0)]: add.call(o + q, g, q.y)
		for i in 6:
			var a := i * TAU / 6; var b := a + 0.62; var top := o + Vector3(0, h, 0); var r := 0.085; var lin := c.srgb_to_linear()
			for q in [[top, 0.6], [top + Vector3(cos(a) * r, 0.03, sin(a) * r), 1.0], [top + Vector3(cos(b) * r, 0.03, sin(b) * r), 1.0]]: add.call(q[0], Color(lin.r * q[1], lin.g * q[1], lin.b * q[1], 1), h)
	return st.commit()

func _piece(id: String, pos: Vector3, yaw := 0.0, scale_ := 1.0) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = prop(id); m.position = pos; m.rotation.y = yaw; m.scale = Vector3.ONE * scale_; add_child(m); return m

func _puzzles() -> void:
	# cracked wall
	cracked = StaticBody3D.new(); cracked.collision_layer = SOLID; cracked.position = v3(d.cracked) + Vector3(0, -0.4, 0); add_child(cracked)
	var cm := MeshInstance3D.new(); cm.mesh = prop("cracked_wall"); cm.scale = Vector3(1.12, 1.1, 1.0); cracked.add_child(cm); cracked.set_meta("kind", "cracked")
	_shape(cracked, Vector3(7.6, 7, 1.3), Vector3(0, 3, 0))
	# ice wall
	ice = StaticBody3D.new(); ice.collision_layer = SOLID; ice.position = v3(d.ice) - Vector3(0, 0.1, 0); add_child(ice); ice.set_meta("kind", "ice")
	var im := MeshInstance3D.new(); im.mesh = prop("ice_wall"); im.scale = Vector3(1.15, 1.15, 1.22); ice.add_child(im); ice_mat = im.mesh.surface_get_material(0); ice_mat.set_shader_parameter("glow", 0.32)
	_shape(ice, Vector3(1.6, 14, 8.6), Vector3(0, 5, 0))
	# drowned arch
	var a := _piece("arch", v3(d.arch)); var tm := StaticBody3D.new(); tm.collision_layer = SOLID; var cs := CollisionShape3D.new(); cs.shape = a.mesh.create_trimesh_shape(); tm.add_child(cs); a.add_child(tm)
	_piece("vine_wall", Vector3(d.vine[0], d.vine[1], d.vine[2] + 0.12))
	for c in d.columns: _piece("column", v3(c), c[0], 1.0); var cy := CylinderShape3D.new(); cy.radius = 0.55; cy.height = 4.4; _body(cy, Transform3D(Basis.IDENTITY, v3(c) + Vector3.UP * 2.2), SOLID)
	var pd := _piece("pedestal", v3(d.cages.tidefin)); var ps := CylinderShape3D.new(); ps.radius = 2.5; ps.height = 1.1; _body(ps, Transform3D(Basis.IDENTITY, pd.position + Vector3.UP * 0.25), SOLID)
	_gate(); _caged(); _treasure()

## The waygate between regions. Its veil stays dim until it is awake.
func _gate(to := "village", need := "won", asleep := "The waygate is asleep. A Heartstone would wake it. One shines on the island in the pond, behind the cliff.") -> void: var s := v3(d.spawn) - v3(d.gate); s.y = 0; add_gate(v3(d.gate), 0.0, s.normalized(), to, need, asleep)
func add_gate(p: Vector3, yaw: float, out: Vector3, to: String, need: String, asleep: String) -> void:
	var gt := _piece("waygate", p, yaw); var b := Basis(Vector3.UP, yaw); for sx: float in [-1.95, 1.95]: var bx := BoxShape3D.new(); bx.size = Vector3(1.1, 5, 1.2); _body(bx, Transform3D(b, gt.position + b * Vector3(sx, 2, 0)), SOLID)
	var veil := MeshInstance3D.new(); veil.rotation.y = yaw; gates.append({"p": p, "to": to, "need": need, "asleep": asleep, "veil": veil, "out": out})
	var q := QuadMesh.new(); q.size = Vector2(3.9, 4.0); q.material = Fx.mat(true); q.material.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; q.material.cull_mode = BaseMaterial3D.CULL_DISABLED; q.material.albedo_color = Color(0.4, 0.9, 1.0, 0.55); veil.mesh = q; veil.position = gt.position + Vector3(0, 1.8, 0); veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(veil)
func gates_awake(flags: Dictionary) -> void: for g: Dictionary in gates: (g.veil.mesh.surface_get_material(0) as StandardMaterial3D).albedo_color = Color(0.4, 0.9, 1.0, 0.55) if g.need == "" or flags.has(g.need) else Color(0.25, 0.4, 0.55, 0.16)

func _lamp(p: Vector3, c: Color, r: float, e: float) -> OmniLight3D:
	var l := OmniLight3D.new(); l.light_color = c; l.omni_range = r; l.light_energy = e; l.omni_attenuation = 1.3; l.light_specular = 0.3; l.position = p; add_child(l); lamps.append([l, e, p.x + p.z]); return l
func _flicker(p: Vector3) -> void:
	for l: Array in lamps: var far: float = l[0].position.distance_to(p); l[0].visible = far < 46.0; l[0].light_energy = l[1] * (1.0 + 0.12 * sin(_t * 1.3 + l[2]))  # only the near ones cost anything
## Fire lights whatever can burn near by; true when something new has caught.
func kindle(_c: Vector3, _r: float) -> bool: return false

func _caged() -> void:
	for id: String in hold: var hp0 := ground(hold[id][0], hold[id][1]); d.cages[id] = [hp0.x, hp0.y, hp0.z]
	for id: String in d.cages:
		var p := v3(d.cages[id]) + Vector3(0, 0.75 if id == "tidefin" else 0.0, 0)
		var body := StaticBody3D.new(); body.collision_layer = SOLID; body.position = p; body.set_meta("kind", "cage"); body.set_meta("form", id); body.set_meta("hp", 3); add_child(body)
		var mi := MeshInstance3D.new(); mi.mesh = prop("cage"); mi.scale = Vector3.ONE * (1.0 if id in ["stonehorn", "magmaback"] else 0.78); body.add_child(mi)
		var cy := CylinderShape3D.new(); cy.radius = 2.1 * mi.scale.x; cy.height = 3.4; var c2 := CollisionShape3D.new(); c2.shape = cy; c2.position.y = 1.6; body.add_child(c2)
		var m := CharModel.make(id); m.scale = Vector3.ONE * (0.8 if id == "stonehorn" else (0.62 if id == "magmaback" else 0.95)); m.rotation.y = {"stonehorn": PI, "emberclaw": PI, "tidefin": -PI / 2}.get(id, PI); body.add_child(m); cages[id] = body

## Motes and the region's Heartstone.
func _treasure() -> void:
	for q2 in d.motes: motes.append(_mote(v3(q2)))
	heartstone = Node3D.new(); heartstone.position = v3(d.heartstone); add_child(heartstone)
	var hm := MeshInstance3D.new(); hm.mesh = prop("heartstone"); (hm.mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter("glow", 1.5); heartstone.add_child(hm)
	var hl := OmniLight3D.new(); hl.light_color = Color(0.4, 1, 0.5); hl.omni_range = 9; hl.light_energy = 2.5; heartstone.add_child(hl)
	var hp := Fx.particles({"n": 26, "once": false, "life": 2.2, "c": Color(0.6, 1.8, 0.7), "c2": Color(0.3, 1.0, 0.4), "v": 0.7, "g": Vector3(0, 0.5, 0), "size": 0.13, "r": 0.7}); heartstone.add_child(hp)

func _shape(b: Node, size: Vector3, off: Vector3) -> void:
	var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = size; cs.shape = bx; cs.position = off; b.add_child(cs)

func _mote(p: Vector3) -> Node3D:
	var r := Node3D.new(); r.position = p; add_child(r)
	var s := MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 0.12; sp.height = 0.24; sp.radial_segments = 12; sp.rings = 6
	var m := StandardMaterial3D.new(); m.albedo_color = Color(1, 0.8, 0.3); m.emission_enabled = true; m.emission = Color(1, 0.72, 0.2); m.emission_energy_multiplier = 2.6; sp.material = m; s.mesh = sp; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; r.add_child(s)
	var h := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(0.95, 0.95); q.material = Fx.mat(true); (q.material as StandardMaterial3D).billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; q.material.albedo_color = Color(1, 0.75, 0.3, 0.55); h.mesh = q; h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; r.add_child(h)
	return r

func _blockers() -> void:
	var B := func(x0: float, x1: float, z0: float, z1: float, y0: float) -> void:
		var bx := BoxShape3D.new(); bx.size = Vector3(x1 - x0, 60 - y0, z1 - z0); _body(bx, Transform3D(Basis.IDENTITY, Vector3((x0 + x1) / 2, (60 + y0) / 2, (z0 + z1) / 2)), BLOCK)
	for s: float in [-1.0, 1.0]:
		B.call(64.5 * s - 2, 64.5 * s + 2, -70.0, 70.0, 1.0); B.call(-70.0, 70.0, 64.5 * s - 2, 64.5 * s + 2, 1.0)
	B.call(-32.0, -29.4, -34.0, 62.0, 8.5); B.call(-62.0, -29.0, -34.5, -31.0, 11.0)
	B.call(44.0, 46.0, -18.0, 38.0, 7.5); B.call(44.0, 62.0, -16.5, -14.5, 8.0); B.call(44.0, 62.0, 33.5, 35.5, 8.0)
	for i in 28:
		var a := i * TAU / 28; var p := Vector3(-34 + sin(a) * 8.8, 0, -50.5 + cos(a) * 8.8)
		B.call(p.x - 1.1, p.x + 1.1, p.z - 1.1, p.z + 1.1, 12.0)

func _air() -> void:
	var p := Fx.particles({"n": 130, "once": false, "life": 9.0, "c": Color(1.3, 1.25, 0.7, 0.7), "c2": Color(1.0, 0.95, 0.5, 0.6), "v": 0.35, "g": Vector3(0.04, 0.03, 0.02), "damp": 0.0, "size": 0.05, "box": Vector3(16, 4, 16), "end": 0.6})
	p.name = "Pollen"; p.preprocess = 6; add_child(p)

func _process(dt: float) -> void:
	_t += dt
	if gloom: gloom.set_shader_parameter("open", gloom_open); gloom.set_shader_parameter("light_at", gloom_at); moon.get_child(0).rotation.y = _t
	for i in motes.size():
		if is_instance_valid(motes[i]): motes[i].get_child(0).position.y = sin(_t * 2.2 + i) * 0.09; motes[i].get_child(1).position.y = motes[i].get_child(0).position.y
	if is_instance_valid(heartstone): heartstone.get_child(0).rotation.y = _t * 0.9; heartstone.get_child(0).position.y = sin(_t * 1.6) * 0.12

func break_wall() -> void:
	if not is_instance_valid(cracked): return
	var p := cracked.position; cracked.queue_free(); cracked = null
	Fx.dust(self, p + Vector3.UP * 2, 40, 2.6); Fx.burst(self, p + Vector3.UP * 2, {"n": 40, "c": Color(1.4, 1.1, 0.7), "v": 9.0, "size": 0.2, "life": 0.6})
	for i in 26:
		var m := MeshInstance3D.new(); m.mesh = prop("chunk"); var s := randf_range(0.5, 1.5); m.scale = Vector3.ONE * s; add_child(m); m.position = p + Vector3(randf_range(-3, 3), randf_range(0.5, 5.5), randf_range(-0.5, 0.5))
		var q := m.position + Vector3(randf_range(-3, 3), 0, randf_range(-6, 3)); q.y = height(q.x, q.z) + 0.05; var top := maxf(m.position.y, q.y) + randf_range(0.5, 2.0); var t := randf_range(0.55, 0.9)
		var tw := m.create_tween(); tw.tween_method(func(k: float) -> void: m.position = Vector3(lerpf(p.x + (m.get_meta("o") as Vector3).x, q.x, k), lerpf(lerpf((m.get_meta("o") as Vector3).y, top, k), lerpf(top, q.y, k), k), lerpf(p.z + (m.get_meta("o") as Vector3).z, q.z, k)); m.rotation = Vector3(k * 5, k * 3, k * 4), 0.0, 1.0, t)
		m.set_meta("o", Vector3(m.position.x - p.x, m.position.y, m.position.z - p.z)); tw.tween_interval(3.0); tw.tween_property(m, "scale", Vector3.ONE * 0.01, 0.5); tw.tween_callback(m.queue_free)

## Returns true when the wall has just melted.
func melt_ice(dt: float) -> bool:
	if not is_instance_valid(ice): return false
	ice_hp -= dt / 1.5; ice_mat.set_shader_parameter("melt", clampf(1 - ice_hp, 0, 1) ** 1.6)
	if ice_hp > 0: return false
	Fx.burst(self, ice.position + Vector3.UP, {"n": 50, "c": Color(0.9, 0.97, 1, 0.7), "add": false, "tex": "smoke", "v": 3.0, "size": 2.2, "life": 1.4, "g": Vector3(0, 1.5, 0), "end": 1.5, "r": 2.0}); ice.queue_free(); ice = null; return true

func open_cage(id: String) -> void:
	if not cages.has(id): return
	var b: Node3D = cages[id]; cages.erase(id); Fx.sparkle(self, b.position + Vector3.UP * 1.2, Color(1, 0.55, 0.85), 60); Fx.dust(self, b.position, 14, 1.4); Fx.ring(self, b.position + Vector3.UP * 0.3, Color(1, 0.7, 0.4, 0.8), 4.0); b.queue_free()

## Layers of drifting mist over a boss's arena.
func _arena(c: Vector3, r: float, tint: Color) -> void:
	var ms := []
	for i in 3:
		var m := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2.ONE * r * 2.0; var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/mist.gdshader"); sm.set_shader_parameter("noise_tex", noise); sm.set_shader_parameter("tint", tint); sm.set_shader_parameter("layer", float(i)); q.material = sm
		m.mesh = q; m.position = c + Vector3.UP * (0.35 + i * 0.55); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); ms.append(sm)
	mists.append([c, ms, 0.0])
func mist(at_: Vector3, dt: float) -> void:
	for a in mists: var want := 1.0 if at_ != Vector3.INF and at_.distance_to(a[0]) < 18 else 0.0; a[2] = move_toward(a[2], want, dt * 0.5); for sm: ShaderMaterial in a[1]: sm.set_shader_parameter("rise", a[2])

## Beams of sun coming down through the leaves.
func _shafts() -> void:
	var r := RandomNumberGenerator.new(); r.seed = 5; var dir := sun.basis.z.normalized()
	for q in [[-6, 34], [4, 24], [-14, 18], [10, 44], [-26, 6], [26, 30], [-4, 4], [18, -16], [-46, 40], [8, 12], [-20, 44]]:
		for i in 2:
			var m := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(r.randf_range(2.0, 4.2), 15.0); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/shaft.gdshader"); sm.set_shader_parameter("seed", r.randf() * 9); sm.set_shader_parameter("power", r.randf_range(0.10, 0.19)); qm.material = sm; m.mesh = qm; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.visibility_range_end = 55
			var up := dir; var side := up.cross(Vector3(cos(i * PI / 2 + r.randf()), 0, sin(i * PI / 2 + r.randf()))).normalized(); m.basis = Basis(side, up, side.cross(up)); m.position = ground(q[0] + r.randf_range(-1.5, 1.5), q[1] + r.randf_range(-1.5, 1.5)) + up * 6.6; add_child(m)
