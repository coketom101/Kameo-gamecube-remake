class_name Face
extends Node
## Gives a remade character a living face: it blinks, smiles, frowns and moves its lips.

const FACES := {"attack": {"fierce": 0.9}, "attack2": {"fierce": 0.9}, "attack3": {"fierce": 1.0, "open": 0.5}, "throw": {"fierce": 0.6, "smile": 0.3}, "hurt": {"wow": 0.8, "blink": 0.6}, "death": {"blink": 1.0}, "cheer": {"smile": 1.0, "open": 0.5}, "wave": {"smile": 0.9, "open": 0.25},
	"cast": {"fierce": 0.5}, "special": {"fierce": 0.5}, "roar": {"fierce": 0.7, "open": 0.6}, "land": {"wow": 0.3}, "take": {"smile": 0.7}, "fidget": {"smile": 0.5}}
var mesh: MeshInstance3D
var talking := false
var mood := {"smile": 0.22}
var _now := {}
var _for := 0.0
var _act := {}
var _wait := 1.5
var _lid := -1.0
var _t := 0.0

func of(m: MeshInstance3D) -> void:
	mesh = m
	for i in m.get_blend_shape_count(): _now[String(m.mesh.get_blend_shape_name(i))] = 0.0

## Talking to someone: lips move while the words come, and the face fits what is said.
const MOODS := {"sad": {"sad": 0.9}, "cheer": {"smile": 1.0}, "wave": {"smile": 0.8}, "talk": {"smile": 0.35}}
func speak(on: bool, clip: String) -> void: talking = on; mood = MOODS.get(clip, {"smile": 0.22})
func hush() -> void: talking = false; mood = {"smile": 0.22}

func react(c: String, dur: float) -> void: if FACES.has(c): _act = FACES[c]; _for = dur

func _process(dt: float) -> void:
	if mesh == null or not mesh.is_visible_in_tree(): return
	_t += dt; _for -= dt; _wait -= dt
	if _wait <= 0.0: _lid = 0.0; _wait = randf_range(1.8, 5.0) if randf() > 0.15 else 0.25
	if _lid >= 0.0: _lid += dt / 0.16; if _lid > 1.0: _lid = -1.0
	var want: Dictionary = _act if _for > 0.0 else mood
	for k: String in _now:
		var v: float = want.get(k, 0.0)
		if k == "open" and talking: v = 0.25 + 0.55 * absf(sin(_t * 11.0) * sin(_t * 6.3 + 1.0))
		_now[k] = lerpf(_now[k], v, 1.0 - exp(-(24.0 if k == "open" else 12.0) * dt))
		var out: float = _now[k]
		if k == "blink" and _lid >= 0.0: out = maxf(out, sin(_lid * PI))
		mesh.set("blend_shapes/" + k, out)
