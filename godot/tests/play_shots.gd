extends SceneTree
## In-game screenshots with the HUD: godot --fixed-fps 60 -s tests/play_shots.gd -- outdir [name ...]
var g: Game
var tick_n := 0
var p: Player
func sim(n: int) -> void:
	# only every 12th frame is drawn, which keeps particles moving without a GPU
	for i in n: tick_n += 1; RenderingServer.render_loop_enabled = tick_n % 40 == 0 or (n > 9 and i > n - 4); await physics_frame
	RenderingServer.render_loop_enabled = true
func shot(dir: String, n: String) -> void:
	for i in 2: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [dir, n]); print("shot ", n)
func put(x: float, z: float, yaw: float, form := "fenna", pitch := -0.16) -> void:
	p.climbing = false; p.global_position = Vector3(x, g.world.height(x, z) + 0.3, z); p.velocity = Vector3.ZERO; p.yaw = yaw; g.cam_yaw = yaw; g.cam_pitch = pitch; g.mouse_idle = 0; p.invuln = 99; p.hurt_t = 0
	if p.form != form: p.set_form(form)
	p.reset_physics_interpolation(); p.bot = {"move": Vector3.ZERO}
func run(yaw: float, n: int, o := {}) -> void:
	var b := {"move": Vector3(-sin(yaw), 0, -cos(yaw))}; b.merge(o); p.bot = b; g.mouse_idle = 0; await sim(n)
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var want := Array(a.slice(1)).filter(func(s: String) -> bool: return not s.begins_with("--")); g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await process_frame; p = g.player
	if OS.has_environment("FAST"): g.world.quality(0); root.scaling_3d_scale = 0.75; root.msaa_3d = Viewport.MSAA_DISABLED; root.anisotropic_filtering_level = Viewport.ANISOTROPY_DISABLED; root.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA  # drawing without a GPU
	p.bot = {"move": Vector3.ZERO}
	var w := func(n: String) -> bool: return want.is_empty() or n in want
	if w.call("title"): await sim(90); await shot(a[0], "title")
	g.hud.black.color.a = 0; g.hud.title.visible = false; g.hud.play.visible = true; g.start(true); g.unlocked = ["fenna", "stonehorn", "emberclaw", "tidefin"]
	if w.call("run"): put(0.6, 50, 0.0); await run(0.0, 55); await shot(a[0], "run")
	g.hud.card.visible = false; g.hud.msg_t = 0
	if w.call("fight"):
		var e := g.enemies[0]; put(9, 15, 0.1); e.position = Vector3(8.2, g.world.height(8.2, 11.4) + .2, 11.4); await sim(12); p.bot = {"move": Vector3.ZERO, "attack": true}; await sim(1); p.bot = {"move": Vector3.ZERO}; await sim(9); await shot(a[0], "fight")
	if w.call("charge"): put(-4, 34, 0.35, "stonehorn"); await sim(30); p.bot = {"move": Vector3.ZERO, "special": true}; await sim(1); await run(0.35, 22); await shot(a[0], "charge")
	if w.call("flame"): put(-24.2, 0.4, PI / 2 + 0.05, "emberclaw", -0.12); g.cam_yaw = PI / 2 - 0.55; await sim(30); p.energy = 1; p.bot = {"move": Vector3.ZERO, "special_hold": true}; await sim(45); await shot(a[0], "flame")
	if w.call("glide"): put(4, -34, PI + 0.2); await sim(5); p.global_position.y += 3; await run(PI + 0.2, 45, {"hold": true}); await shot(a[0], "glide")
	if w.call("swim"): put(33, 14, -1.3, "tidefin", -0.25); await run(-1.3, 40); await shot(a[0], "swim")
	if w.call("dive"): put(30, 12, -1.45, "tidefin", 0.0); await sim(20); p.bot = {"move": Vector3.ZERO, "special": true}; await sim(1); await run(-1.45, 55); await shot(a[0], "dive")
	if w.call("grotto"): put(50, 16, -0.6, "fenna", -0.1); await sim(40); await shot(a[0], "grotto")
	if w.call("face"): put(3, 26, 0.0); await sim(30); g.cam_yaw = PI - 0.5; g.cam_pitch = -0.05; await sim(20); g.mouse_idle = 0; await shot(a[0], "face")
	if w.call("vine"): put(0, -26.5, 0.0); await run(0.0, 85); g.cam_yaw = 0.7; await sim(20); await shot(a[0], "vine")
	# mechanics
	for id in Forms.S: if id != "fenna" and id not in g.unlocked: g.rescue(id, true)
	g.page = 0
	var foe := func(k: String, x: float, z: float) -> Thornling: g.spawn_foe(k, g.world.ground(x, z)); return g.enemies[-1]
	if w.call("foes"): put(-2, 40, 0.0); for q in [["boulderling", -4.2], ["cinderling", -2], ["rimeling", 0.2]]: var e2: Thornling = foe.call(q[0], q[1], 34.5); e2.state = "rest"; e2.t = 99; e2.yaw = PI
	if w.call("foes"): await sim(20); g.throw("tidefin"); g.throw("emberclaw"); await sim(38); await shot(a[0], "foes")
	if w.call("catch"): put(-2, 40, 0.0); var e3: Thornling = foe.call("rimeling", -2, 35.5); e3.yaw = PI; e3.hp = 1; await sim(6); e3.state = "dazed"; e3.daze_t = 9; e3.stars.emitting = true; await sim(12); await shot(a[0], "dazed"); g.try_catch(); await sim(44); await shot(a[0], "aim"); await sim(30); g.hud.vortex.pos = Vector2(0.42, -0.3); g.hud.vortex.hold = 0.4; await sim(3); await shot(a[0], "vortex"); g.hud.vortex.pos = Vector2.ZERO; g.hud.vortex.hold = 1.2; await sim(60); await shot(a[0], "card"); g.close_card()
	if w.call("evolve"): put(-2, 38, 0.0, "emberclaw"); await sim(20); g.cam_yaw = 0.7; g.grow["emberclaw"] = 4; g.feed("emberclaw", p); await sim(14); await shot(a[0], "evolve"); await sim(100); await shot(a[0], "evolved")
	if w.call("boss"):
		put(12, 27, 0.0); p.bot = {"move": Vector3(0, 0, -1)}
		for i in 200: await sim(1); if g.state == "versus": break
		p.bot = {"move": Vector3.ZERO}; await sim(60); await shot(a[0], "versus"); await sim(200); p.invuln = 99; await sim(40); await shot(a[0], "boss"); for i in 400: await sim(1); if g.boss.heads.any(func(h: MawHead) -> bool: return h.state == "stuck"): break
		await sim(12); await shot(a[0], "slam"); g.boss.reset()
	if w.call("giants"): put(-3, 41, 0.0); g.grow.stonehorn = 38; g.grow.emberclaw = 38; g.throw("stonehorn"); g.throw("emberclaw"); for x: float in [-6.0, -1.0, 2.5]: foe.call("thornling", x, 31.0)
	if w.call("giants"): await sim(50); g.cam_pitch = 0.02; g.cam_yaw = 0.25; await sim(8); await shot(a[0], "giants"); await sim(45); await shot(a[0], "giants2")
	if w.call("giant"): g.grow.bramblemaw = 38; g.rescue("bramblemaw", true); put(-3, 41, 0.0, "bramblemaw"); foe.call("thornguard", -3, 33.0); await sim(70); await shot(a[0], "giant")
	for id: String in Forms.S:
		for u in 2:
			if not w.call(id + str(u)): continue
			g.grow[id] = 38; g.got.assign(range(24)); if id not in g.unlocked: g.rescue(id, true)
			put(-3, 41, 0.0, id); for x: float in [-5.0, -1.5]: var e4: Thornling = foe.call("thornling", x, 35.0); e4.hp = 60
			await sim(12); p.invuln = 9; p.energy = 1; p.pow_t = 0; p.ult_t = 0; p.bot = {"move": Vector3.ZERO, "ultra" if u else "power": true}; await sim(1); p.bot = {"move": Vector3.ZERO}; await sim(34 if u == 0 else 48); await shot(a[0], id + str(u)); await sim(26); await shot(a[0], id + str(u) + "b")
	if w.call("golem"): g.flags.maw = true; put(-46, 52.2, 0.0); await sim(8); await sim(70); await shot(a[0], "golem_vs"); await sim(170); p.invuln = 99; await sim(50); await shot(a[0], "golem"); for i in 700: await sim(1); if g.golem.state in ["smash", "shards"] and g.golem.t > 1.28: break
	if w.call("golem"): await shot(a[0], "golem_hit"); g.golem.damage(6, Vector3.FORWARD, {"fire": "tidefin", "water": "emberclaw", "stone": "stonehorn"}[g.golem.shell]); await sim(60); await shot(a[0], "golem_down")
	if w.call("guard"): put(-3, 39, 0.0); foe.call("thornguard", -3, 33.5); await sim(75); await shot(a[0], "guard"); await sim(50); await shot(a[0], "guard2")
	if w.call("book"): for q in [["fenna", 12], ["stonehorn", 30], ["emberclaw", 9], ["tidefin", 3], ["bramblemaw", 14]]: g.grow[q[0]] = q[1]; if q[0] not in g.unlocked and q[0] != "fenna": g.rescue(q[0], true)
	if w.call("book"): put(-2, 36, 0.0, "stonehorn"); g.pause(true); await sim(2); await shot(a[0], "pause"); g.hud.show_book(true); await sim(6); await shot(a[0], "book"); g.hud.show_book(false); g.hud.show_credits(true); await sim(2); await shot(a[0], "credits"); g.pause(false)
	if w.call("cling"): put(-8, -26, 0.0, "clingtail"); p.bot = {"move": Vector3(0, 0, -1)}; await sim(66); g.cam_yaw = -0.5; g.cam_pitch = 0.1; g.mouse_idle = 0; await sim(10); await shot(a[0], "cling")
	if w.call("fly"): put(4, -4, 0.0, "galecrest"); p.bot = {"move": Vector3(0, 0, -1), "jump": true, "hold": true}; await sim(1); p.bot.jump = false; for i in 4: await sim(16); p.bot.jump = true; await sim(1); p.bot.jump = false
	if w.call("fly"): g.cam_pitch = -0.05; await sim(12); await shot(a[0], "fly")
	if w.call("bomb"): put(-2, 38, 0.2, "magmaback"); await sim(20); p.bot = {"move": Vector3.ZERO, "special": true}; await sim(1); p.bot = {"move": Vector3(0, 0, 1)}; await sim(70); await shot(a[0], "bomb"); p.bot = {"move": Vector3.ZERO}; p.yaw = 0; await sim(28); await shot(a[0], "blast")
	if w.call("gloom"): put(-54, -39.5, 0.0); await sim(30); await shot(a[0], "gloom"); g.throw("lumisprite"); await sim(90); await shot(a[0], "gloom_lit")
	quit()
