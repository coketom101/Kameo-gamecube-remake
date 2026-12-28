class_name Mix
extends Object
## Any two or three creatures can fuse (original design). Eight pairs have a body of their own (Bonds.FUSE). In every other
## fusion one leads: it keeps its body, and wears the horns, wings, shells and colours of the ones that joined it.
## The id of such a fusion is the leader's, then the others: "stonehorn+tidefin", "blazecrest+frostmaw", "clingtail+galecrest+karstback".

const MOST := 3
## First half and second half of a name, colour of the coat, colour of the light.
const PART := {
	"stonehorn": ["Stone", "horn", Color(0.62, 0.52, 0.42), Color(1.0, 0.72, 0.35)], "emberclaw": ["Ember", "claw", Color(0.95, 0.36, 0.10), Color(1.0, 0.45, 0.10)], "tidefin": ["Tide", "fin", Color(0.14, 0.52, 0.86), Color(0.35, 0.85, 1.0)],
	"clingtail": ["Moss", "climber", Color(0.36, 0.60, 0.18), Color(0.65, 1.0, 0.30)], "galecrest": ["Gale", "crest", Color(0.46, 0.70, 0.95), Color(0.75, 0.95, 1.0)], "magmaback": ["Magma", "back", Color(0.26, 0.17, 0.16), Color(1.0, 0.38, 0.06)],
	"lumisprite": ["Lumi", "sprite", Color(0.98, 0.84, 0.66), Color(1.0, 0.88, 0.45)], "bramblemaw": ["Bramble", "maw", Color(0.62, 0.12, 0.32), Color(1.0, 0.40, 0.60)], "prismgolem": ["Prism", "golem", Color(0.46, 0.42, 0.66), Color(0.80, 0.60, 1.0)],
	"burrowfang": ["Dune", "fang", Color(0.74, 0.52, 0.30), Color(1.0, 0.76, 0.40)], "frostmaw": ["Frost", "bite", Color(0.78, 0.90, 1.0), Color(0.55, 0.90, 1.0)], "karstback": ["Geode", "shell", Color(0.42, 0.46, 0.52), Color(0.35, 0.95, 1.0)],
	"thornroot": ["Thorn", "root", Color(0.40, 0.30, 0.18), Color(0.60, 1.0, 0.35)], "stormtail": ["Storm", "tail", Color(0.32, 0.38, 0.66), Color(1.0, 0.88, 0.30)], "duskwarden": ["Dusk", "warden", Color(0.16, 0.16, 0.34), Color(0.66, 0.76, 1.0)]}
const WINGED := ["galecrest", "lumisprite", "duskwarden"]
const GIFTS := {"glide": "glides", "flap": "flies", "light": "lights up the dark", "cling": "climbs cliffs", "swim": "swims", "armor": "shrugs off blows", "seeds": "wakes seed beds"}

static func is_mix(id: String) -> bool: return "+" in id
static func base(id: String) -> String: return id.get_slice("+", 0)
static func extra(id: String) -> Array: return Array(id.split("+")).slice(1)
## The plain creatures in it, leader first.
static func parts(id: String) -> Array:
	var l := []; for q: String in id.split("+"): l.append_array(Bonds.FUSE[q] if Bonds.FUSE.has(q) else [q])
	return l
static func named(a: String, b: String) -> String:
	for k: String in Bonds.FUSE: if a != b and a in Bonds.FUSE[k] and b in Bonds.FUSE[k]: return k
	return ""
## The fusion these make, the first one leading. Empty if there are too few, too many or two of a kind.
static func of(ids: Array) -> String:
	var l := []; for q: String in ids: for p: String in parts(q): l.append(p)
	for i in l.size(): if not PART.has(l[i]) or l.find(l[i]) != i: return ""
	if l.size() < 2 or l.size() > MOST: return ""
	var rest := l.slice(1); rest.sort(); var lead: String = l[0]
	for q: String in rest: var n := named(lead, q); if n != "": lead = n; rest.erase(q); break
	return "+".join(PackedStringArray([lead] + rest))
## How many different ones there are, counting who leads.
static func count() -> int:
	var seen := {}; var all := PART.keys()
	for a: String in all: for b: String in all: if a != b: seen[of([a, b])] = true; for c: String in all: if c != a and c != b: seen[of([a, b, c])] = true
	return seen.size()

static var _s := {}
## What Forms.S holds for a plain creature, worked out from its parts.
static func s(id: String) -> Dictionary:
	if _s.has(id): return _s[id]
	var b := base(id); var d: Dictionary = Forms.S[b].duplicate(); var ex := extra(id); d.erase("boss"); d.title = title(id)
	var col: Color = d.color; for q: String in ex: col = col.lerp(Color(PART[q][3]), 0.4)
	d.color = col; for q: String in ex: var o: Dictionary = Forms.S[q]; d.glide = d.glide or o.glide; if o.glide: d.grav = minf(d.grav, 24.0); d.walk = maxf(d.walk, lerpf(d.walk, o.walk, 0.4)); d.run = maxf(d.run, lerpf(d.run, o.run, 0.4)); d.jump = maxf(d.jump, lerpf(d.jump, o.jump, 0.4))
	d.run += 0.4 * ex.size(); d.scale = float(d.get("scale", 1.0)) * (1.0 + 0.05 * ex.size()); d.cam += 0.5 * ex.size()
	var g := []; for k: String in GIFTS: if (d.glide if k == "glide" else Forms.can(id, k)) and not (k == "glide" and Forms.can(id, "flap")): g.append(GIFTS[k])
	d.hint = "%s leads, with %s" % [Forms.S[b].title, " and ".join(PackedStringArray(ex.map(func(q: String) -> String: return Forms.S[q].title)))] + ("" if g.is_empty() else ". It " + (g[0] if g.size() == 1 else ", ".join(PackedStringArray(g.slice(0, -1))) + " and " + g[-1]))
	_s[id] = d; return d
static func title(id: String) -> String:
	var b := base(id); var ex := extra(id)
	if Bonds.FUSE.has(b): return "%s %s" % [PART[ex[0]][0], Forms.S[b].title]
	return "%s%s" % [PART[ex[0]][0], PART[b][1]] if ex.size() == 1 else "%s %s%s" % [PART[ex[0]][0], PART[ex[1]][0], PART[b][1]]

# ---- how it looks --------------------------------------------------------------------------------------------------

static var _fit := {}  # where things go on each body, measured once
static var _cloth := {}  # each body's meshes with every point's place at rest, so a pattern can stay put on the skin
static var _shaders := {}

static func _pct(a: Array, k: float) -> float: a.sort(); return a[clampi(int(a.size() * k), 0, a.size() - 1)] if not a.is_empty() else 0.0

## Imported models face +Z. Head, back and tail of a body: where a piece goes, how big and which way up.
const NUDGE := {}  # heads with feelers or a crest of their own
static func fit(b: String, sk: Skeleton3D, meshes: Array) -> Dictionary:
	if _fit.has(b): return _fit[b]
	var by := {}  # points by bone
	for mi: MeshInstance3D in meshes:
		for i in mi.mesh.get_surface_count():
			if "stage" in mi.mesh.surface_get_material(i).resource_name: continue
			var ar := mi.mesh.surface_get_arrays(i); var v: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]; var bo: PackedInt32Array = ar[Mesh.ARRAY_BONES]; var we: PackedFloat32Array = ar[Mesh.ARRAY_WEIGHTS]; var n := bo.size() / v.size()
			for j in range(0, v.size(), 2):
				var top := 0; for k in n: if we[j * n + k] > we[j * n + top]: top = k
				var nm := String(mi.skin.get_bind_name(bo[j * n + top])); if nm == "": nm = sk.get_bone_name(mi.skin.get_bind_bone(bo[j * n + top]))
				if not by.has(nm): by[nm] = []
				by[nm].append(v[j])
	var out := {}; var h: Array = by.get("head", [])
	var mid := func(l: Array) -> Vector3: return Vector3(0, _pct(l.map(func(q: Vector3) -> float: return q.y), 0.5), _pct(l.map(func(q: Vector3) -> float: return q.z), 0.5))
	var c: Vector3 = mid.call(h); var r := _pct(h.map(func(q: Vector3) -> float: return q.distance_to(c)), 0.55)
	var slice := h.filter(func(q: Vector3) -> bool: return absf(q.x) < r * 0.35 and q.z < c.z + r * 0.25 and q.z > c.z - r * 0.65); var crown := _pct(slice.map(func(q: Vector3) -> float: return q.y), 0.80) if slice.size() > 12 else c.y + r * 0.92
	out.head = {"bone": "head", "t": Transform3D(Basis.from_scale(Vector3.ONE * r * 2.0), Vector3(0, minf(crown, c.y + r * 1.1), c.z - r * 0.15))}
	var body := []; for q: String in ["chest", "spine", "hips"]: body.append_array(by.get(q, []))
	c = mid.call(body); var hw := _pct(body.map(func(q: Vector3) -> float: return absf(q.x)), 0.72); var ys := body.map(func(q: Vector3) -> float: return q.y); var zs := body.map(func(q: Vector3) -> float: return q.z)
	var y0 := _pct(ys, 0.08); var y1 := _pct(ys, 0.92); var z0 := _pct(zs, 0.08); var z1 := _pct(zs, 0.92); var tall := (y1 - y0) > (z1 - z0) * 1.15; var at := "chest" if sk.find_bone("chest") >= 0 else "hips"
	var spine := body.filter(func(q: Vector3) -> bool: return absf(q.x) < hw * 0.4)
	if tall:
		var up := spine.filter(func(q: Vector3) -> bool: return q.y > lerpf(y0, y1, 0.45)); var zb := _pct(up.map(func(q: Vector3) -> float: return q.z), 0.14); var L := (y1 - y0) / 1.7
		out.back = {"bone": at, "t": Transform3D(Basis(Vector3(hw * 1.8, 0, 0), Vector3(0, 0.30, -0.95) * hw * 1.8, Vector3(0, 0.95, 0.30) * L * 0.9), Vector3(0, lerpf(y0, y1, 0.74), zb))}
		out.wing = {"bone": at, "x": hw * 0.40, "k": maxf(hw * 1.7, (y1 - y0) * 0.62), "p": Vector3(0, lerpf(y0, y1, 0.82), zb)}
	else:
		var top := _pct(spine.filter(func(q: Vector3) -> bool: return q.z > lerpf(z0, z1, 0.4)).map(func(q: Vector3) -> float: return q.y), 0.86); var L := (z1 - z0) / 1.75
		# the back slopes: lay the piece along the line from the shoulders to the rump
		var hi := func(u: float, v: float) -> Vector3: var l := spine.filter(func(q: Vector3) -> bool: return q.z > lerpf(z0, z1, u) and q.z < lerpf(z0, z1, v)); return Vector3(0, _pct(l.map(func(q: Vector3) -> float: return q.y), 0.86), lerpf(z0, z1, (u + v) * 0.5)) if l.size() > 6 else Vector3(0, top, lerpf(z0, z1, (u + v) * 0.5))
		var fr: Vector3 = hi.call(0.60, 0.92); var re: Vector3 = hi.call(0.04, 0.30); var al := (fr - re).normalized()
		out.back = {"bone": at, "t": Transform3D(Basis(Vector3(hw * 2.0, 0, 0), al.cross(Vector3.RIGHT).normalized() * hw * 1.9, al * L), fr - Vector3(0, hw * 0.14, 0))}
		out.wing = {"bone": at, "x": hw * 0.45, "k": maxf(hw * 1.7, (z1 - z0) * 0.55), "p": Vector3(0, top - hw * 0.10, lerpf(z0, z1, 0.74))}
	var tails := by.keys().filter(func(q: String) -> bool: return q.begins_with("tail")); tails.sort()
	if not tails.is_empty():
		var last: String = tails[-1]; var root_ := sk.get_bone_global_rest(sk.find_bone(tails[0])).origin; var l: Array = by[last]; l.sort_custom(func(p: Vector3, q: Vector3) -> bool: return p.distance_squared_to(root_) > q.distance_squared_to(root_)); l = l.slice(0, maxi(4, l.size() / 12)); var tip := Vector3.ZERO
		for q: Vector3 in l: tip += q / l.size()
		var j := sk.get_bone_global_rest(sk.find_bone(last)).origin; if j.distance_to(tip) < 0.05: j = root_
		var d := (tip - j).normalized(); tip.x = 0; out.tail = {"bone": last, "t": Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.BACK).scaled_local(Vector3.ONE * hw * 1.7), tip - d * hw * 0.10)}
	elif not tall:
		var ty := lerpf(y0, y1, 0.42); var rump := body.filter(func(q: Vector3) -> bool: return absf(q.x) < hw * 0.35 and absf(q.y - ty) < (y1 - y0) * 0.12).map(func(q: Vector3) -> float: return q.z)
		out.tail = {"bone": "hips", "t": Transform3D(Basis.from_scale(Vector3.ONE * hw * 1.4), Vector3(0, ty, _pct(rump, 0.10) + hw * 0.08))}
	for k: String in NUDGE.get(b, {}): out[k].t.origin += NUDGE[b][k]
	out.h = maxf(y1, c.y + r); _fit[b] = out; return out

static func _patterned(sh: Shader) -> Shader:
	if _shaders.has(sh): return _shaders[sh]
	var n := Shader.new(); n.code = sh.code.replace("uniform float flash = 0.0;", "uniform float flash = 0.0;\nuniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;\nuniform vec3 coat_a : source_color; uniform vec3 coat_b : source_color; uniform vec3 light_a : source_color; uniform vec3 light_b : source_color; uniform float tall = 1.0; uniform float top_k = 0.8;\nvarying vec3 rest;\nvoid vertex() { rest = CUSTOM0.xyz; }").replace("ALBEDO = c;", "float n1 = texture(noise_tex, rest.zy * 0.55 + rest.x * 0.13).r * 0.6 + texture(noise_tex, rest.zy * 1.7 + rest.x * 0.31).r * 0.4; float hgt = rest.y / tall + (n1 - 0.5) * 0.75; float lum = 0.34 + 1.25 * dot(c, vec3(0.3, 0.55, 0.15)); float low = smoothstep(0.46, 0.34, hgt); float high = smoothstep(0.66, 0.78, hgt); c = mix(c, coat_a * lum, low * 0.88); c = mix(c, coat_b * lum, high * top_k); float vein = smoothstep(0.90, 0.985, 1.0 - abs(texture(noise_tex, rest.zy * 0.42 + vec2(rest.x * 0.21, 0.37)).r - 0.5) * 2.6) * m.r; vec3 lit = mix(light_a, light_b, smoothstep(0.35, 0.65, hgt)) * vein;\n\tALBEDO = c;").replace("+ vec3(flash);", "+ lit * (0.55 + 0.25 * sin(TIME * 2.4 + rest.z * 5.0)) + vec3(flash);")
	if sh.resource_path.ends_with("toon.gdshader"): n.code = n.code.replace("smoothstep(0.46, 0.34, hgt)", "smoothstep(0.405, 0.395, hgt)").replace("smoothstep(0.66, 0.78, hgt)", "smoothstep(0.715, 0.725, hgt)").replace("smoothstep(0.90, 0.985,", "smoothstep(0.955, 0.965,").replace("float lum = 0.34 + 1.25 * dot(c, vec3(0.3, 0.55, 0.15));", "float lum = dot(c, vec3(0.3, 0.55, 0.15)); lum = smoothstep(0.004, 0.03, lum) * (0.55 + 0.8 * lum);")  # cartoons have hard edges and keep their ink
	_shaders[sh] = n; return n

static func _dyed(b: String, mi: MeshInstance3D) -> ArrayMesh:
	var key := b + mi.name; if _cloth.has(key): return _cloth[key]
	var am := ArrayMesh.new(); for i in mi.get_blend_shape_count(): am.add_blend_shape((mi.mesh as ArrayMesh).get_blend_shape_name(i))
	for i in mi.mesh.get_surface_count():
		var ar := mi.mesh.surface_get_arrays(i); var v: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]; var f := PackedFloat32Array(); f.resize(v.size() * 3)
		for j in v.size(): f[j * 3] = v[j].x; f[j * 3 + 1] = v[j].y; f[j * 3 + 2] = v[j].z
		ar[Mesh.ARRAY_CUSTOM0] = f; var fl := Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT; if (ar[Mesh.ARRAY_BONES] as PackedInt32Array).size() == v.size() * 8: fl |= Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar, mi.mesh.surface_get_blend_shape_arrays(i), {}, fl); am.surface_set_material(i, mi.mesh.surface_get_material(i))
	_cloth[key] = am; return am

## Turns the leader's model into the fusion.
static func dress(m: CharModel, id: String) -> void:
	var b := base(id); var ex := extra(id); var sk: Skeleton3D = m.find_children("*", "Skeleton3D", true, false)[0]; var ms := m.find_children("*", "MeshInstance3D", true, false).filter(func(q: MeshInstance3D) -> bool: return q.skin != null); var f := fit(b, sk, ms)
	var first: Array = PART[ex[0]]; var second: Array = PART[ex[-1]]
	for mi: MeshInstance3D in ms:
		var keep := range(mi.mesh.get_surface_count()).map(func(i: int) -> Material: return mi.get_surface_override_material(i)); mi.mesh = _dyed(b, mi)
		for i in keep.size(): mi.set_surface_override_material(i, keep[i])
	for sm in m.mats:
		if sm in m.glow: continue
		sm.shader = _patterned(sm.shader); sm.set_shader_parameter("noise_tex", load("res://assets/textures/detail.png")); sm.set_shader_parameter("coat_a", first[2]); sm.set_shader_parameter("coat_b", second[2]); sm.set_shader_parameter("light_a", first[3]); sm.set_shader_parameter("light_b", second[3]); sm.set_shader_parameter("tall", f.h); sm.set_shader_parameter("top_k", 0.8 if ex.size() > 1 else 0.3)
	# two that join share the places out: wings and backs for one, head and tail for the other
	var who := {"head": ex[0], "tail": ex[0], "back": ex[-1]}
	if ex.size() == 2 and ex[0] in WINGED and ex[1] not in WINGED: who = {"head": ex[1], "tail": ex[1], "back": ex[0]}
	for k: String in who: if f.has(k): _wear(m, sk, "%s_%s" % [who[k], k], f[k].bone, f[k].t)
	for q: String in ex:
		if q in WINGED and (q == who.back or ex.size() == 1): for x: float in [-1.0, 1.0]: _wear(m, sk, "%s_%s" % [q, "wl" if x > 0 else "wr"], f.wing.bone, Transform3D(Basis.from_scale(Vector3.ONE * f.wing.k), f.wing.p + Vector3(x * f.wing.x, 0, 0)), x)
	for i in ex.size():
		var c: Color = PART[ex[i]][3]; var p := Fx.particles({"n": 12, "once": false, "life": 1.5, "c": Color(c * 1.3, 0.8), "c2": Color(c, 0.35), "v": 0.5, "g": Vector3(0, 0.7 if Elements.of(ex[i]) in ["fire", "light", "storm"] else -0.35, 0), "size": 0.12, "box": Vector3(f.wing.k * 0.45, f.h * 0.35, f.wing.k * 0.5)}); m.add_child(p); p.position.y = f.h * 0.6; p.emitting = true

static func _wear(m: CharModel, sk: Skeleton3D, piece: String, bone: String, at: Transform3D, wing := 0.0) -> void:
	var a := BoneAttachment3D.new(); a.bone_name = bone; sk.add_child(a); var h := Node3D.new(); a.add_child(h); h.transform = sk.get_bone_global_rest(sk.find_bone(bone)).affine_inverse() * at
	var g: Node = load("res://assets/kits/%s.glb" % piece).instantiate(); var src: MeshInstance3D = g.find_children("*", "MeshInstance3D", true, false)[0]; var mi := MeshInstance3D.new(); mi.mesh = src.mesh
	for i in mi.mesh.get_surface_count():
		var nm: String = mi.mesh.surface_get_material(i).resource_name; var sm := ShaderMaterial.new(); var from := piece.get_slice("_", 0)
		if "glow" in nm and from in ["emberclaw", "magmaback"]: sm.shader = load("res://shaders/flame.gdshader"); sm.set_shader_parameter("noise_tex", load("res://assets/textures/detail.png"))
		elif "glow" in nm and from in ["prismgolem", "karstback"]: sm.shader = load("res://shaders/crystal.gdshader"); sm.set_shader_parameter("color", Color.WHITE); sm.set_shader_parameter("glow", 0.5)
		elif from == "frostmaw" and "glow" not in nm: sm.shader = load("res://shaders/crystal.gdshader"); sm.set_shader_parameter("color", Color.WHITE); sm.set_shader_parameter("glow", 0.15)
		else: sm.shader = load("res://shaders/creature.gdshader"); sm.set_shader_parameter("rim_strength", 0.35); if "glow" in nm: sm.set_shader_parameter("emit", 0.9)
		if sm.shader == load("res://shaders/creature.gdshader"):
			m.mats.append(sm)
			if m.base in CharModel.TOON: sm.shader = load("res://shaders/toon.gdshader"); sm.next_pass = CharModel.ink()
		mi.set_surface_override_material(i, sm)
	h.add_child(mi); g.free()
	if wing != 0.0: m.wings.append([h, h.transform, wing])
