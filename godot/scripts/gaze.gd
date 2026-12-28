class_name Gaze
extends SkeletonModifier3D
## Turns one bone, the head, on top of whatever clip is playing. turn is yaw and pitch in radians.

var bone := -1
var turn := Vector2.ZERO

func _process_modification() -> void:
	if bone < 0 or turn.length_squared() < 0.0004: return
	var sk := get_skeleton(); var g := sk.get_bone_global_pose(bone)
	sk.set_bone_global_pose(bone, Transform3D(Basis(Vector3.UP, turn.x) * Basis(Vector3.RIGHT, -turn.y) * g.basis, g.origin))
