extends SceneTree
## Nobody walks backwards: while a foot carries the weight it must move towards the tail, at the pace the game counts on.
## godot --headless --path . -s tests/gait.gd

const MIN_CLIPS := 14
const NO_STEPS := {"gloomflit": ["walk", "run", "back", "charge"], "lumisprite": ["walk", "run", "back", "charge"], "burrowfang": ["charge"], "forgefang": ["charge"], "karstback": ["charge"]}  # they hover; they dig; it rolls in its shell
var bad := 0
func ok(c: bool, what: String) -> void: print(("  ok   " if c else "  FAIL ") + what); if not c: bad += 1

func _initialize() -> void:
	await process_frame
	for id: String in Pace.P:
		var m := CharModel.make(id, 0); root.add_child(m); m.set_process(false); await process_frame
		if m.upper: m.upper.active = false
		var sk: Skeleton3D = m.find_children("*", "Skeleton3D", true, false)[0]; var feet: Array = []
		for b in ["foot_l", "foot_r", "foot_fl", "foot_fr", "foot_bl", "foot_br"]: if sk.find_bone(b) >= 0: feet.append(sk.find_bone(b))
		if feet.is_empty(): for b in ["shin_l", "shin_r"]: if sk.find_bone(b) >= 0: feet.append(sk.find_bone(b))
		var said: Array = []
		for c: String in ["walk", "run", "charge", "back"]:
			if feet.is_empty() or not m.has_clip(c) or c in NO_STEPS.get(id, []): continue
			var v := _pace(m, sk, feet, c); said.append("%s %.2f" % [c, v])
			if c == "back": ok(v < -0.3, "%s steps backwards on purpose" % id)
			elif v < 0.08: ok(false, "%s: %s goes at %.2f, the wrong way" % [id, c, v])
		if not feet.is_empty(): ok(true, "%s steps forward (%s)" % [id, ", ".join(said)])
		if not id.begins_with("maw_"): var n := m.anim.get_animation_list().size(); if n < MIN_CLIPS and not feet.is_empty() and id not in ["bramble", "cinderling", "rimeling", "boulderling"]: ok(false, "%s has only %d moves" % [id, n])
		m.free()
	await _face()
	print("gait: ", "PASS" if bad == 0 else "%d FAILED" % bad); quit(1 if bad else 0)

## Fenna's face: she blinks by herself, looks fierce when she strikes and moves her lips when she talks.
func _face() -> void:
	var m := CharModel.make("fenna"); root.add_child(m); await process_frame
	var f := m.face; ok(f != null and f.mesh.get_blend_shape_count() == 5, "Fenna has a face with five expressions")
	if f == null: return
	f.process_mode = Node.PROCESS_MODE_DISABLED; f.set("_wait", 0.5); var top := {}
	var run := func(t: float, f: Face) -> void:
		for k: String in ["blink", "fierce", "open"]: top[k] = 0.0
		for i in int(t * 60): f._process(1.0 / 60); for k: String in top: if f.mesh.find_blend_shape_by_name(k) >= 0: top[k] = maxf(top[k], f.mesh.get("blend_shapes/" + k))
	run.call(1.0, f); ok(top.blink > 0.9 and top.fierce < 0.1 and f.mesh.get("blend_shapes/blink") < 0.1, "she blinks and opens her eyes again")
	f.react("attack", 0.5); run.call(0.4, f); ok(top.fierce > 0.7, "she looks fierce when she strikes")
	run.call(1.0, f); ok(f.mesh.get("blend_shapes/fierce") < 0.1, "and calms down afterwards")
	f.talking = true; run.call(1.0, f); ok(top.open > 0.4, "her lips move when she talks"); m.free()
	for id: String in Villager.WHO:
		m = CharModel.make(id); root.add_child(m); await process_frame; f = m.face; ok(f != null and f.mesh.get_blend_shape_count() == 6, "%s has a face with six expressions" % id); if f == null: continue
		f.process_mode = Node.PROCESS_MODE_DISABLED; f.set("_wait", 0.5); f.speak(true, "sad"); run.call(1.0, f); ok(top.blink > 0.9 and top.open > 0.4 and f.mesh.get("blend_shapes/sad") > 0.7, "%s blinks, speaks and looks sad" % id)
		f.hush(); run.call(1.0, f); ok(f.mesh.get("blend_shapes/open") < 0.05 and f.mesh.get("blend_shapes/sad") < 0.05, "and is quiet again"); m.free()
	for id: String in ["stonehorn", "emberclaw", "tidefin", "clingtail", "galecrest", "lumisprite", "magmaback", "burrowfang", "frostmaw", "gloomflit", "karstback", "stormtail", "thornroot", "voltick", "dustscale", "stonehorn+galecrest+tidefin"]:
		m = CharModel.make(id); root.add_child(m); await process_frame; f = m.face; ok(f != null and f.mesh.name == "lids", "%s has eyelids" % id); if f == null: continue
		f.process_mode = Node.PROCESS_MODE_DISABLED; f.set("_wait", 0.5); run.call(1.0, f); ok(top.blink > 0.9 and f.mesh.get("blend_shapes/blink") < 0.1, "and blinks"); m.free()
	for k: String in CharModel.OUTFITS:
		CharModel.outfit = k; m = CharModel.make("fenna"); root.add_child(m); await process_frame; m.anim.play("idle"); m._spread(1.0); var low: float = m.glass.get_shader_parameter("show"); m.anim.play("jump"); m._spread(1.0)
		ok(m.anim.get_animation_list().size() > 30 and low == 0.0 and m.glass.get_shader_parameter("show") == 1.0, "%s: every move, and wings only in the air" % CharModel.OUTFITS[k]); m.free()
	CharModel.outfit = "trail"

func _pace(m: CharModel, sk: Skeleton3D, feet: Array, c: String) -> float:
	var len_ := m.anim.get_animation(c).length; var n := 40; var all: Array[float] = []
	var tracks := {}
	for f: int in feet:
		var pos: Array[Vector3] = []
		for i in n + 1:
			m.anim.play(c); m.anim.seek(len_ * i / n * 0.9999, true)
			var g := sk.get_bone_global_pose(f); var rest := sk.get_bone_global_rest(f)
			pos.append(g.origin if sk.get_bone_name(f).begins_with("foot") else g * Vector3(0, 0.03 - rest.origin.y, 0))
		tracks[f] = pos
	for f: int in tracks:
		var pos: Array = tracks[f]; var hs: Array[float] = []
		for i in n: hs.append((pos[i].y + pos[i + 1].y) / 2)
		var s := hs.duplicate(); s.sort()
		for i in n: if hs[i] <= s[int(n * 0.3)] + 0.03 * (s[-1] - s[0]): all.append(-(pos[i + 1].z - pos[i].z) * n / len_)
	all.sort(); return all[all.size() / 2]
