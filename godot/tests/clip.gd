extends SceneTree
## Records gameplay frames, one scene per run: godot --rendering-method mobile --fixed-fps 24 -s tests/clip.gd -- outdir scene
## Scenes: run fight wall flame swim pouch catch evolve cling fly bomb boss. The game is played by steering the real player, nothing is faked.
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
		"pouch":
			g.enemies.clear(); await put(-2, 41, 0.0)
			for q in [["cinderling", -3.4, 32.5], ["rimeling", 0.4, 32.0]]: g.spawn_foe(q[0], g.world.ground(q[1], q[2])); g.caught[q[0]] = 1
			await rec(0.4); g.pouch_auto(); await rec(5.0)
		"catch":
			await put(-2, 40, 0.15); g.spawn_foe("rimeling", g.world.ground(-3.2, 35.8)); var e4: Thornling = g.enemies[-1]; e4.yaw = PI; e4.hp = 1; e4.state = "dazed"; e4.daze_t = 9; e4.stars.emitting = true
			await rec(0.5); g.try_catch(); await rec(1.2)
			for i in 26:
				if g.state != "vortex": break
				await rec(0.125, {"steer": (-g.hud.vortex.pos * 2.2).limit_length(1)})
			await rec(1.8); g.close_card()
		"evolve":
			await put(-2, 38, 0.0, "emberclaw"); g.cam_yaw = 0.7; g.grow["emberclaw"] = 3
			for x: float in [-0.8, 0.8]: g.spawn_bug(g.world.ground(-2 + x, 34.6) + Vector3.UP * 1.3)
			await rec(0.5); await rec(0.9, {"attack": true}); await rec(0.8, {"attack": true}); await rec(2.0)
		"cling": await put(-8, -25.5, 0.0, "clingtail"); g.cam_yaw = -0.35; await rec(2.6, way(0.0))
		"fly":
			await put(4, -4, 0.0, "galecrest"); await rec(0.4, way(0.0, {"jump": true, "hold": true}))
			for i in 3: await rec(0.4, way(0.0, {"jump": true, "hold": true}))
			await rec(1.4, way(0.0, {"hold": true}))
		"bomb":
			await put(-2, 37, 0.0, "magmaback"); g.spawn_foe("boulderling", g.world.ground(-2, 33.2)); g.enemies[-1].state = "rest"; g.enemies[-1].t = 9
			await rec(0.4); await rec(0.5, {"special": true}); await rec(1.0, way(PI)); await rec(1.2)
		"boss":
			await put(12, 25.5, 0.0); await rec(0.2, way(0.0)); g.boss.wake(); await rec(3.7); p.set_form("tidefin"); g.lock = g.boss.heads[1]
			for i in 5: await rec(0.6, {"attack": true})
			for i in 60:
				if g.boss.heads.any(func(h: MawHead) -> bool: return h.state == "slam"): break
				await rec(0.125)
			await rec(1.0)
	quit()
