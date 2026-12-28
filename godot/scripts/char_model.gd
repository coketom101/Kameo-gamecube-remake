class_name CharModel
extends Node3D
## Loads a sculpted character, gives it game materials and plays its clips.

const LOOPS := ["idle", "run", "fall", "glide", "swim", "climb", "charge", "stun", "dead", "talk", "work", "sad", "stand", "sit", "sneak", "walk", "back", "left", "right"]
const STRIDES := ["walk", "run", "charge", "back", "left", "right", "sneak"]  # clips that share one rhythm of steps
const LOOK := {
	"fenna": {"rim": 0.42}, "stonehorn": {"rim": 0.30}, "emberclaw": {"rim": 0.42, "rimc": Color(1.0, 0.72, 0.4)},
	"tidefin": {"rim": 0.5}, "clingtail": {"rim": 0.4}, "galecrest": {"rim": 0.4}, "lumisprite": {"rim": 0.6, "rimc": Color(1.0, 0.9, 0.7)}, "magmaback": {"rim": 0.35, "rimc": Color(1.0, 0.65, 0.4)}, "bramble": {"rim": 0.35}, "cinderling": {"rim": 0.4, "rimc": Color(1.0, 0.6, 0.3)}, "rimeling": {"rim": 0.6},
	"boulderling": {"rim": 0.28}, "bramblemaw": {"rim": 0.34}, "prismgolem": {"rim": 0.32}, "thornguard": {"rim": 0.30, "rimc": Color(1.0, 0.85, 0.6)}, "maw_body": {"rim": 0.3}, "maw_stone": {"rim": 0.3}, "maw_fire": {"rim": 0.4, "rimc": Color(1.0, 0.6, 0.3)}, "maw_frost": {"rim": 0.6}, "burrowfang": {"rim": 0.36, "rimc": Color(1.0, 0.85, 0.6)}, "frostmaw": {"rim": 0.55}, "karstback": {"rim": 0.34}, "dustscale": {"rim": 0.34, "rimc": Color(1.0, 0.8, 0.55)}, "gloomflit": {"rim": 0.6, "rimc": Color(0.8, 0.6, 1.0)},
	"olm": {"rim": 0.36, "emit": 0.9}, "tansy": {"rim": 0.38}, "grumble": {"rim": 0.36}, "nib": {"rim": 0.42}, "pearl": {"rim": 0.40},
	"thornroot": {"rim": 0.38, "emit": 0.35}, "stormtail": {"rim": 0.45, "rimc": Color(0.7, 0.85, 1.0), "emit": 1.4}, "duskwarden": {"rim": 0.55, "rimc": Color(0.6, 0.7, 1.0), "emit": 1.1}, "stillstone": {"rim": 0.30, "emit": 1.3}, "voltick": {"rim": 0.45, "emit": 1.3},
	"blazecrest": {"rim": 0.42, "rimc": Color(1.0, 0.78, 0.45)}, "grovehorn": {"rim": 0.32, "emit": 0.5}, "stormfin": {"rim": 0.48, "rimc": Color(0.7, 0.88, 1.0), "emit": 1.0},
	"forgefang": {"rim": 0.38, "rimc": Color(1.0, 0.66, 0.38)}, "auroramane": {"rim": 0.50, "rimc": Color(0.70, 1.0, 0.95), "emit": 0.9}, "briardrake": {"rim": 0.36, "rimc": Color(1.0, 0.86, 0.80), "emit": 0.9}, "bastionback": {"rim": 0.34, "rimc": Color(0.85, 0.90, 1.0)}, "stormwarden": {"rim": 0.48, "rimc": Color(0.66, 0.76, 1.0), "emit": 1.3},
}
## Drawn as cartoons: plain colours, light in steps and an ink line around the shape.
const TOON := ["stonehorn", "emberclaw", "tidefin"]
static var _inked: ShaderMaterial
static func ink() -> ShaderMaterial:
	if _inked == null: _inked = ShaderMaterial.new(); _inked.shader = load("res://shaders/ink.gdshader")
	return _inked
var anim: AnimationPlayer
var mats: Array[ShaderMaterial] = []
var glow: Array[ShaderMaterial] = []
var gaze: Gaze
var upper: Upper
var face: Face
var stage := 0
var base := ""  # whose skeleton and clips it has
var _busy := 0.0
var _last := {}  # the clips played last, so that the same one does not come twice in a row

## A little light of their own, so that skin stays warm and eyes stay bright in the shade.
const FILL := {"set_skin": 0.17, "set_eye": 0.22, "set_hair": 0.08, "set_cloth": 0.06}
static var _none: ShaderMaterial
## One shared material that draws nothing, for the parts of later shapes.
static func _hidden() -> ShaderMaterial:
	if _none == null: _none = ShaderMaterial.new(); _none.shader = Shader.new(); _none.shader.code = "shader_type spatial;render_mode shadows_disabled;void vertex(){VERTEX=vec3(0.0);}void fragment(){discard;}"
	return _none

static var _ghost: Shader
## The creature shader with a way to fade out grain by grain, only for those that need it.
static func _ghostly() -> Shader:
	if _ghost == null: _ghost = Shader.new(); _ghost.code = (load("res://shaders/creature.gdshader") as Shader).code.replace("uniform float flash = 0.0;", "uniform float flash = 0.0; uniform float fade = 0.0;").replace("void fragment() {", "void fragment() {\n\tif (fade > 0.0) { vec3 mg = vec3(0.06711056, 0.00583715, 52.9829189); if (fract(mg.z * fract(dot(FRAGCOORD.xy, mg.xy))) < fade) discard; }")
	return _ghost
func fade(v: float) -> void: for m in mats: m.set_shader_parameter("fade", v)

## Wings a fusion borrowed beat faster while it is in the air.
var wings: Array = []
var _beat := 0.0
func _flap(dt: float) -> void:
	var c := String(anim.current_animation); var up := c in ["glide", "jump", "fall"]; _beat += dt * (9.0 if up else (5.0 if c == "run" else 1.8)); var a := sin(_beat) * (0.42 if up else 0.12) + (0.10 if up else -0.18)
	for w: Array in wings: (w[0] as Node3D).transform = w[1] * Transform3D(Basis(Vector3(0, 0, 1), a * w[2]), Vector3.ZERO)

## What Fenna wears: "trail" is the traveller's coat she starts in, "" the leaf tunic, "dawn" the festival tunic.
const OUTFITS := {"": "Leaf Tunic", "trail": "Trail Coat", "dawn": "Dawn Festival"}
static var outfit := "trail"
var glass: ShaderMaterial  # her wings, there only while she is in the air
var _wings := 0.0
func _spread(dt: float) -> void:
	var up := String(anim.current_animation) in ["jump", "fall", "glide"]; _wings = move_toward(_wings, 1.0 if up else 0.0, dt * (6.0 if up else 2.5)); glass.set_shader_parameter("show", _wings)

static func make(id: String, stage_ := 0) -> CharModel:
	if Mix.is_mix(id): var x := make(Mix.base(id), stage_); x.name = id; Mix.dress(x, id); return x
	var m := CharModel.new()
	m.name = id; m.base = id
	m.stage = stage_
	var suit := id + ("_" + outfit if id == "fenna" and outfit != "" else "")
	var s: Node3D = load("res://assets/models/%s.glb" % suit).instantiate()
	s.rotation.y = PI
	m.add_child(s)
	var look: Dictionary = LOOK.get(id, LOOK["stonehorn"])
	for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var n: String = mi.mesh.surface_get_material(i).resource_name
			var sm := ShaderMaterial.new()
			if "glass" in n:
				sm.shader = load("res://shaders/wing.gdshader"); m.glass = sm
			elif "glow" in n and (id in ["blazecrest", "emberclaw", "cinderling", "maw_fire", "magmaback", "forgefang"] or (id == "bramblemaw" and "stage2" in n)):
				sm.shader = load("res://shaders/flame.gdshader"); sm.set_shader_parameter("noise_tex", load("res://assets/textures/detail.png"))
			elif "glow" in n and id == "prismgolem":
				sm.shader = load("res://shaders/crystal.gdshader"); sm.set_shader_parameter("color", Color(0.70, 0.52, 1.0)); sm.set_shader_parameter("glow", 0.25); m.glow.append(sm)
			elif "glow" in n and id in ["karstback", "gloomflit", "bastionback"]:
				sm.shader = load("res://shaders/crystal.gdshader"); sm.set_shader_parameter("color", Color.WHITE); sm.set_shader_parameter("glow", 0.55 if id != "gloomflit" else 1.1); m.glow.append(sm)
			else:
				sm.shader = load("res://shaders/creature.gdshader") if id != "duskwarden" else _ghostly()
				if id in TOON: sm.shader = load("res://shaders/toon.gdshader"); sm.next_pass = ink()
				if n.begins_with("set_"):  # remade characters: one set of pictures for each kind of surface
					for t: String in ["a", "n", "m"]: sm.set_shader_parameter("tex_" + t, load("res://assets/models/%s_%s_%s.png" % [suit if "cloth" in n else id, n.substr(4), t]))
				if "vane" in n or n == "lid": sm.set_shader_parameter("gloss", 0.62)
				if "clay" in n:
					var st := 2 if "stage2" in n else (1 if "stage1" in n else 0)
					for t: String in ["a", "n", "m"]: sm.set_shader_parameter("tex_" + t, load("res://assets/models/%s_%d_%s.png" % [id, st, t]))
				sm.set_shader_parameter("rim_strength", look.rim)
				if look.has("rimc"): sm.set_shader_parameter("rim_color", look.rimc)
				if FILL.has(n): sm.set_shader_parameter("emit", FILL[n]); if n == "set_skin": sm.set_shader_parameter("rim_strength", look.rim * 0.55); sm.set_shader_parameter("rim_color", Color(1.0, 0.80, 0.66))
				if "glow" in n: sm.set_shader_parameter("emit", look.get("emit", 1.6)); m.glow.append(sm)
				m.mats.append(sm)
			var hidden := ("stage1" in n and stage_ < 1) or ("stage2" in n and stage_ < 2)
			if hidden:
				sm = _hidden()
			mi.set_surface_override_material(i, sm)
	m.anim = s.find_child("AnimationPlayer", true, false)
	for a in m.anim.get_animation_list():
		if a in LOOPS: m.anim.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	for q: String in ["body", "lids"]: # what blinks and smiles
		var mi := s.find_child(q, true, false) as MeshInstance3D
		if mi and mi.get_blend_shape_count() > 0: m.face = Face.new(); m.face.of(mi); m.add_child(m.face)
	m.anim.play("idle"); m._secondary(id)
	return m

const SWAY := {"forgefang": [["tail1", "tail2", 0.2]], "auroramane": [["tail1", "tail3", 0.3]], "briardrake": [["tail1", "tail4", 0.22]], "bastionback": [["tail1", "tail2", 0.2]], "stormwarden": [["tail1", "tail3", 0.3]], "blazecrest": [["tail1", "tail3", 0.3]], "grovehorn": [["tail1", "tail2", 0.25]], "stormfin": [["tail2", "tail3", 0.3]], "fenna": [["hair_l1", "hair_l2", 0.10], ["hair_r1", "hair_r2", 0.10], ["hair_b1", "hair_b2", 0.10], ["lantern", "lantern", 0.09], ["sprig", "sprig", 0.12]], "stonehorn": [["tail1", "tail2", 0.2]], "emberclaw": [["tail1", "tail3", 0.25]], "clingtail": [["tail1", "tail3", 0.25]], "tidefin": [["tail1", "tail2", 0.25]], "bramblemaw": [["tail1", "tail2", 0.4]], "bramble": [["crown", "crown", 0.3]], "burrowfang": [["tail1", "tail2", 0.2]], "dustscale": [["tail1", "tail3", 0.3]], "karstback": [["tail1", "tail2", 0.25]], "stormtail": [["tail1", "tail3", 0.3]]}
## Weight the clips cannot know about: hair and tails trail behind the movement, and the head turns to look at things.
func _secondary(id: String) -> void:
	var sk: Skeleton3D = find_children("*", "Skeleton3D", true, false)[0]; var hd := sk.find_bone("head")
	if sk.find_bone("hand_r") >= 0: upper = Upper.new(); sk.add_child(upper)
	if hd >= 0: gaze = Gaze.new(); gaze.bone = hd; sk.add_child(gaze)
	if id == "prismgolem":  # two lights in the dark of its visor, the colour of its crystals
		var rest := sk.get_bone_global_rest(hd); var at_ := BoneAttachment3D.new(); at_.bone_name = "head"; sk.add_child(at_)
		var em := ShaderMaterial.new(); em.shader = load("res://shaders/crystal.gdshader"); em.set_shader_parameter("color", Color.WHITE); em.set_shader_parameter("glow", 2.4); glow.append(em)
		for x: float in [-0.1, 0.1]: var e := MeshInstance3D.new(); var sp_ := SphereMesh.new(); sp_.radius = 0.05; sp_.height = 0.07; sp_.radial_segments = 12; sp_.rings = 6; sp_.material = em; e.mesh = sp_; at_.add_child(e); e.transform = rest.affine_inverse() * Transform3D(Basis.IDENTITY, Vector3(x, 2.08, signf(rest.origin.z) * 0.81))
	if not SWAY.has(id): return
	var sp := SpringBoneSimulator3D.new(); sp.setting_count = SWAY[id].size(); var i := 0
	for q: Array in SWAY[id]:
		if sk.find_bone(q[0]) < 0 or sk.find_bone(q[1]) < 0: continue
		sp.set_root_bone_name(i, q[0]); sp.set_end_bone_name(i, q[1]); sp.set_extend_end_bone(i, true); sp.set_end_bone_length(i, q[2]); sp.set_stiffness(i, 2.2); sp.set_drag(i, 0.45); sp.set_gravity(i, 0.6); i += 1
	sk.add_child(sp)

## Points the head at something in the world; pass INF to look ahead again.
func look(at_: Vector3, dt: float) -> void:
	if gaze == null: return
	var want := Vector2.ZERO
	if at_ != Vector3.INF:
		var d := global_transform.affine_inverse() * at_ - Vector3(0, 1.1, 0); var y := atan2(-d.x, -d.z)
		if absf(y) < 1.9: want = Vector2(clampf(y, -1.0, 1.0), clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.5, 0.6))
	gaze.turn = gaze.turn.lerp(want, 1 - exp(-6 * dt))

func tint(c: Color) -> void: for g in glow: g.set_shader_parameter("tint", c); g.set_shader_parameter("color", c)

func has_clip(c: String) -> bool:
	return anim.has_animation(c)

func loop(c: String, speed := 1.0) -> void:
	if _busy > 0.0: return
	if not anim.has_animation(c): c = "walk" if c in ["climb", "swim"] and anim.has_animation("walk") else ("jump" if c in ["glide", "fall"] and anim.has_animation("jump") else "idle")
	var was := String(anim.assigned_animation)
	if was != c or (not anim.is_playing() and c in LOOPS):
		var step := anim.current_animation_position / maxf(anim.current_animation_length, 0.01) if was in STRIDES and c in STRIDES and anim.is_playing() else -1.0
		anim.play(c, 0.12 if c in ["jump", "fall"] else 0.2)
		if step >= 0.0: anim.seek(step * anim.current_animation_length)
	anim.speed_scale = speed

## Walks or runs with feet that keep up with the ground. v: metres a second; way: the direction of the movement as the body sees it (x right, y ahead).
func move(v: float, way := Vector2(0, 1), stride := 4.0) -> void:
	var p: Dictionary = Pace.P.get(base, {}); var grow := maxf(global_basis.get_scale().y, 0.05); var u := v / grow
	if way.y < -0.7 and p.has("back"): loop("back", clampf(u / absf(p.back), 0.5, 2.2)); return
	if absf(way.x) > 0.7 and p.has("left"): var side := "right" if way.x > 0 else "left"; loop(side, clampf(u / absf(p[side]), 0.5, 2.2)); return
	if float(p.get("walk", 0.0)) < 0.05 or float(p.get("run", 0.0)) < 0.05: loop("run" if v > stride * 0.6 else "walk", clampf(v / (stride if v > stride * 0.6 else stride * 0.42), 0.6, 2.2)); return  # fliers and swimmers
	var turn := sqrt(float(p.walk) * float(p.run)) * (0.9 if anim.assigned_animation == "run" else 1.15)
	if u > maxf(turn, float(p.walk) * 1.3): loop("run", clampf(u / float(p.run), 0.55, 2.2))
	else: loop("walk", clampf(u / float(p.walk), 0.4, 2.0))

## One of the takes there are of a move: attack, attack_2, ...
func take(c: String) -> String:
	if not anim.has_animation(c + "_2"): return c
	var all := [c]; var i := 2
	while anim.has_animation("%s_%d" % [c, i]): all.append("%s_%d" % [c, i]); i += 1
	all.erase(_last.get(c, "")); var t: String = all.pick_random(); _last[c] = t; return t

func once(c: String, dur: float) -> void:
	if not anim.has_animation(c): return
	var t := take(c); if face: face.react(c, dur)
	if upper and c in ["attack", "attack2", "throw", "hurt", "wave"] and _busy <= 0.0 and String(anim.assigned_animation) in STRIDES and anim.is_playing(): upper.play(anim.get_animation(t), dur); return  # the legs run on
	if anim.assigned_animation == t: anim.stop(true)
	anim.play(t, minf(0.09, dur * 0.2))
	anim.speed_scale = anim.get_animation(t).length / dur
	_busy = dur

func _process(dt: float) -> void:
	_busy = maxf(0.0, _busy - dt)
	if glass and base == "fenna": _spread(dt)
	if not wings.is_empty(): _flap(dt)

func flash(v: float) -> void:
	for m in mats: m.set_shader_parameter("flash", v)
