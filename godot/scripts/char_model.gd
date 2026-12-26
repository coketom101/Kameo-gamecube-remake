class_name CharModel
extends Node3D
## Loads a sculpted character, gives it game materials and plays its clips.

const LOOPS := ["idle", "walk", "run", "jump", "fall", "glide", "swim", "climb", "charge"]
const LOOK := {
	"fenna": {"rim": 0.42}, "stonehorn": {"rim": 0.30}, "emberclaw": {"rim": 0.42, "rimc": Color(1.0, 0.72, 0.4)},
	"tidefin": {"rim": 0.5}, "clingtail": {"rim": 0.4}, "galecrest": {"rim": 0.4}, "lumisprite": {"rim": 0.6, "rimc": Color(1.0, 0.9, 0.7)}, "magmaback": {"rim": 0.35, "rimc": Color(1.0, 0.65, 0.4)}, "bramble": {"rim": 0.35}, "cinderling": {"rim": 0.4, "rimc": Color(1.0, 0.6, 0.3)}, "rimeling": {"rim": 0.6},
	"boulderling": {"rim": 0.28}, "maw_body": {"rim": 0.3}, "maw_stone": {"rim": 0.3}, "maw_fire": {"rim": 0.4, "rimc": Color(1.0, 0.6, 0.3)}, "maw_frost": {"rim": 0.6},
}
var anim: AnimationPlayer
var mats: Array[ShaderMaterial] = []
var stage := 0
var _busy := 0.0

static func make(id: String, stage_ := 0) -> CharModel:
	var m := CharModel.new()
	m.name = id
	m.stage = stage_
	var s: Node3D = load("res://assets/models/%s.glb" % id).instantiate()
	s.rotation.y = PI
	m.add_child(s)
	var look: Dictionary = LOOK.get(id, LOOK["stonehorn"])
	for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var n: String = mi.mesh.surface_get_material(i).resource_name
			var sm := ShaderMaterial.new()
			if "glass" in n:
				sm.shader = load("res://shaders/wing.gdshader")
			elif "glow" in n and id in ["emberclaw", "cinderling", "maw_fire", "magmaback"]:
				sm.shader = load("res://shaders/flame.gdshader"); sm.set_shader_parameter("noise_tex", load("res://assets/textures/detail.png"))
			else:
				sm.shader = load("res://shaders/creature.gdshader")
				if "clay" in n:
					var st := 2 if "stage2" in n else (1 if "stage1" in n else 0)
					for t: String in ["a", "n", "m"]: sm.set_shader_parameter("tex_" + t, load("res://assets/models/%s_%d_%s.png" % [id, st, t]))
				sm.set_shader_parameter("rim_strength", look.rim)
				if look.has("rimc"): sm.set_shader_parameter("rim_color", look.rimc)
				if "glow" in n: sm.set_shader_parameter("emit", 1.6)
				m.mats.append(sm)
			var hidden := ("stage1" in n and stage_ < 1) or ("stage2" in n and stage_ < 2)
			if hidden:
				sm = ShaderMaterial.new()
				sm.shader = Shader.new()
				sm.shader.code = "shader_type spatial;render_mode shadows_disabled;void vertex(){VERTEX=vec3(0.0);}void fragment(){discard;}"
			mi.set_surface_override_material(i, sm)
	m.anim = s.find_child("AnimationPlayer", true, false)
	for a in m.anim.get_animation_list():
		if a in LOOPS: m.anim.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	m.anim.play("idle")
	return m

func has_clip(c: String) -> bool:
	return anim.has_animation(c)

func loop(c: String, speed := 1.0) -> void:
	if _busy > 0.0: return
	if not anim.has_animation(c): c = "idle"
	if anim.current_animation != c: anim.play(c, 0.15)
	anim.speed_scale = speed

func once(c: String, dur: float) -> void:
	if not anim.has_animation(c): return
	anim.stop(true)
	anim.play(c, 0.06)
	anim.speed_scale = anim.get_animation(c).length / dur
	_busy = dur

func _process(dt: float) -> void:
	_busy = maxf(0.0, _busy - dt)

func flash(v: float) -> void:
	for m in mats: m.set_shader_parameter("flash", v)
