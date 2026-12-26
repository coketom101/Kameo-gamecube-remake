class_name CharModel
extends Node3D
## Loads a sculpted character, gives it game materials and plays its clips.

const LOOPS := ["idle", "walk", "run", "jump", "fall", "glide", "swim", "climb", "charge"]
const LOOK := {
	"fenna": {"scale": 14.0, "strength": 0.10, "fur": 0.0, "gloss": 0.35, "rim": 0.45},
	"stonehorn": {"scale": 2.2, "strength": 0.55, "fur": 0.0, "gloss": 0.25, "rim": 0.3},
	"emberclaw": {"scale": 5.0, "strength": 0.5, "fur": 1.0, "gloss": 0.2, "rim": 0.5, "rimc": Color(1.0, 0.72, 0.4)},
	"tidefin": {"scale": 3.0, "strength": 0.2, "fur": 0.0, "gloss": 0.75, "rim": 0.5},
	"bramble": {"scale": 4.0, "strength": 0.5, "fur": 0.0, "gloss": 0.2, "rim": 0.35},
}
static var detail: Texture2D
var anim: AnimationPlayer
var mats: Array[ShaderMaterial] = []
var stage := 0
var _busy := 0.0

static func detail_texture() -> Texture2D:
	if detail == null:
		detail = load("res://assets/textures/detail.png")
	return detail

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
			else:
				sm.shader = load("res://shaders/creature.gdshader")
				sm.set_shader_parameter("detail_tex", detail_texture())
				sm.set_shader_parameter("detail_scale", look.scale)
				sm.set_shader_parameter("detail_strength", look.strength)
				sm.set_shader_parameter("fur", look.fur)
				sm.set_shader_parameter("gloss", look.gloss)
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
