extends SceneTree
## In-game screenshots with the HUD: godot --fixed-fps 60 -s tests/play_shots.gd -- outdir [name ...]
var g: Game
var p: Player
func sim(n: int) -> void:
	# only every 12th frame is drawn, which keeps particles moving without a GPU
	for i in n: RenderingServer.render_loop_enabled = i % 12 == 0; await physics_frame
	RenderingServer.render_loop_enabled = true
func shot(dir: String, n: String) -> void:
	for i in 3: await process_frame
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
	if OS.has_environment("FAST"): root.msaa_3d = Viewport.MSAA_DISABLED; root.anisotropic_filtering_level = Viewport.ANISOTROPY_DISABLED; root.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA  # drawing without a GPU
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
	quit()
