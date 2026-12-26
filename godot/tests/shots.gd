extends SceneTree
## Scenery shots: godot -s tests/shots.gd -- outdir [name ...]
const V := {
	"spawn": [Vector3(0.6, 3.4, 57), Vector3(0, 1.6, 40)], "meadow": [Vector3(12, 5, 30), Vector3(-14, 1.5, 10)], "cliff": [Vector3(5, 3.6, -14), Vector3(0, 4, -32)],
	"pond": [Vector3(20, 4.2, 18), Vector3(48, 1, 8)], "ice": [Vector3(-14, 3.6, 4), Vector3(-34, 2.5, 0)], "wall": [Vector3(-28, 10.2, -31.5), Vector3(-34, 8.5, -44)],
	"ledges": [Vector3(11, 3.4, -11), Vector3(30, 4, -30)], "top": [Vector3(0, 95, 62), Vector3(0, 0, 0)], "shrine": [Vector3(-36, 3.8, 7), Vector3(-47, 1, -2)], "grotto": [Vector3(49, 3.6, 22), Vector3(54, 1, 8)]}
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var names: Array = a.slice(1) if a.size() > 1 else V.keys()
	var w := GladeWorld.new(); root.add_child(w); var cam := Camera3D.new(); cam.fov = 62; cam.far = 900; root.add_child(cam); cam.make_current()
	await process_frame
	var f: CharModel
	for k: String in names:
		cam.look_at_from_position(V[k][0], V[k][1]); var p: Vector3 = V[k][0].lerp(V[k][1], 0.0) + (V[k][1] - V[k][0]).normalized() * 5.0; p.y = w.height(p.x, p.z)
		if k != "top":
			if f == null: f = CharModel.make("fenna"); root.add_child(f)
			f.position = p; f.rotation.y = cam.rotation.y + 0.3
		for i in 5: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s.png" % [a[0], k])
	quit()
