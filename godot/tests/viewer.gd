extends SceneTree
## godot --path godot -s tests/viewer.gd -- out.png id[:clip[:time[:yaw]]] ...
func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.42, 0.52, 0.5)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(0.62, 0.74, 0.85); e.ambient_light_energy = 0.75
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.environment = e; root.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-42, 35, 0); sun.light_energy = 1.7; sun.light_color = Color(1, 0.94, 0.82); sun.shadow_enabled = true
	root.add_child(sun)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(40, 40); fl.mesh = pm
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.32, 0.42, 0.22); fl.material_override = fm; root.add_child(fl)
	var n := a.size() - 1
	var sp := float(OS.get_environment("GAP")) if OS.has_environment("GAP") else 1.15 if "fenna" in a[1] else 2.6
	for i in n:
		var p := a[i + 1].split(":")
		if p[0].begins_with("fenna"): CharModel.outfit = p[0].substr(6); p[0] = "fenna"
		var m := CharModel.make(p[0], int(p[4]) if p.size() > 4 else 0)
		root.add_child(m)
		if OS.has_environment("FACE") and m.face: # FACE=smile,open/blink/...: one set for each model
			for k in OS.get_environment("FACE").split("/")[i].split(","): m.face.mesh.set_blend_shape_value(m.face.mesh.find_blend_shape_by_name(k), 1.0)
			m.face.process_mode = Node.PROCESS_MODE_DISABLED
		if OS.has_environment("LIFT"): m.position.y = float(OS.get_environment("LIFT"))
		m.position.x = (i - (n - 1) * 0.5) * sp
		m.rotation_degrees.y = 180 + (float(p[3]) if p.size() > 3 else 25.0)
		if p.size() > 1: m.anim.play(p[1]); m.anim.seek(float(p[2]) if p.size() > 2 else 0.0, true); m.anim.pause()
	var cam := Camera3D.new(); cam.fov = 28
	root.add_child(cam)
	var w := n * sp
	cam.look_at_from_position(Vector3(0, 1.1 if sp < 2 else 1.6, maxf(w * 1.35, 4.0)), Vector3(0, 0.82, 0))
	if OS.has_environment("CLOSE"): var c := OS.get_environment("CLOSE").split_floats(","); cam.look_at_from_position(Vector3(c[0], c[1], c[2]), Vector3(c[0], c[3], 0))
	for i in 4: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(a[0])
	quit()
