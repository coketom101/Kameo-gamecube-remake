extends SceneTree
## Records gameplay frames, one scene per run: godot --rendering-method mobile --fixed-fps 24 -s tests/clip.gd -- outdir scene
## Scenes: run fight wall flame swim. The game is played by steering the real player, nothing is faked.
var g: Game
var p: Player
var dir := ""
var k := 0
func rec(secs: float, b := {}, turn := 0.0) -> void:
	for i in int(secs * 24):
		var o := b.duplicate(); if not o.has("move"): o.move = Vector3.ZERO
		p.bot = o; for key in ["attack", "special", "jump"]: b.erase(key)
		if turn != 0.0: g.cam_yaw += turn / 24.0
		g.mouse_idle = 0; p.invuln = 99; await process_frame; await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [dir, k], 0.93); k += 1
func way(yaw: float, extra := {}) -> Dictionary:
	var b := {"move": Vector3(-sin(yaw), 0, -cos(yaw))}; b.merge(extra); return b
func put(x: float, z: float, yaw: float, form := "fenna", pitch := -0.16) -> void:
	p.global_position = Vector3(x, g.world.height(x, z) + 0.2, z); p.velocity = Vector3.ZERO; p.yaw = yaw; g.cam_yaw = yaw; g.cam_pitch = pitch
	if p.form != form: p.set_form(form)
	p.bot = {"move": Vector3.ZERO}; RenderingServer.render_loop_enabled = false
	for i in 24: await process_frame
	RenderingServer.render_loop_enabled = true; g.hud.card.visible = false; g.hud.msg_t = 0; p.energy = 1
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); dir = a[0] + "/" + a[1]; DirAccess.make_dir_recursive_absolute(dir)
	g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await process_frame; p = g.player
	if OS.has_environment("FAST"): root.msaa_3d = Viewport.MSAA_DISABLED; root.anisotropic_filtering_level = Viewport.ANISOTROPY_DISABLED; root.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA  # drawing without a GPU
	
	g.hud.black.color.a = 0; g.hud.title.visible = false; g.hud.play.visible = true; g.start(true); g.unlocked = ["fenna", "stonehorn", "emberclaw", "tidefin"]
	match a[1]:
		"run":
			await put(0.6, 50, 0.0); await rec(2.4, way(0.0)); await rec(1.5, way(0.05, {"jump": true, "hold": true})); await rec(0.8, way(0.1))
		"fight":
			await put(9, 17, 0.1); await rec(0.7, way(0.1))
			for i in 4:
				var e: Node3D = g.enemies[0] if g.enemies.size() > 0 else null
				if e: p.yaw = atan2(-(e.global_position.x - p.global_position.x), -(e.global_position.z - p.global_position.z))
				await rec(0.75, {"attack": true})
			await rec(0.4)
		"wall":
			await put(-32.8, -36.6, 0.05, "fenna"); await rec(0.6); p.set_form("stonehorn"); await rec(0.9); await rec(1.5, way(0.05, {"special": true})); await rec(0.8)
		"flame":
			await put(-26.0, 0.3, PI / 2, "fenna", -0.12); g.cam_yaw = PI / 2 - 0.5; await rec(0.5); p.set_form("emberclaw"); await rec(0.7); await rec(2.6, {"special_hold": true}); await rec(0.4)
		"swim":
			await put(34, 10, -PI / 2, "tidefin", -0.2); await rec(1.4, way(-PI / 2)); await rec(3.2, way(-PI / 2, {"special": true}))
	quit()
