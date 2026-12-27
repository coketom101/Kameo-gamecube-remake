class_name Upper
extends SkeletonModifier3D
## Plays a move with the upper body only, so that somebody who runs can strike, throw or flinch without the legs standing still.

const BONES := ["spine", "chest", "neck", "clav_l", "clav_r", "arm_l", "arm_r", "fore_l", "fore_r", "hand_l", "hand_r"]
var clip: Animation
var t := 0.0
var dur := 1.0
var _tracks: Array = []

func play(a: Animation, secs: float) -> void:
	clip = a; dur = secs; t = 0.0; active = true; _tracks.clear(); var sk := get_skeleton()
	for i in a.get_track_count():
		if a.track_get_type(i) != Animation.TYPE_ROTATION_3D: continue
		var b := String(a.track_get_path(i).get_concatenated_subnames())
		if b in BONES: _tracks.append([i, sk.find_bone(b)])

func _process(dt: float) -> void:
	if clip == null: return
	t += dt
	if t >= dur: clip = null; active = false

func _process_modification() -> void:
	if clip == null: return
	var sk := get_skeleton(); var k := t / dur; var w := smoothstep(0.0, 0.14, k) * (1.0 - smoothstep(0.78, 1.0, k))
	for q: Array in _tracks: sk.set_bone_pose_rotation(q[1], sk.get_bone_pose_rotation(q[1]).slerp(clip.rotation_track_interpolate(q[0], k * clip.length), w))
