extends SceneTree
## Pictures of every shot of the story scenes: godot --rendering-method mobile --fixed-fps 60 -s tests/story_shots.gd -- outdir [opening friend maw golem karst dusk freed stone evolve ending ...]
var g: Game
var p: Player
func step(n: int) -> void:
	RenderingServer.render_loop_enabled = false
	for i in n: await physics_frame
	RenderingServer.render_loop_enabled = true
func put(x: float, z: float, yaw := 0.0) -> void: p.global_position = g.world.ground(x, z) + Vector3.UP * 0.1; p.velocity = Vector3.ZERO; p.yaw = yaw; p.reset_physics_interpolation(); g.cam_yaw = yaw; await step(30)
## One picture two thirds into each shot of the scene that is playing.
func film(dir: String, n: String) -> void:
	var i := 0
	while g.state == "scene":
		var at_ := float(g.story.shots[g.story.i].secs) * 0.66; while g.state == "scene" and g.story.t < at_: await step(1)
		g.hud.scene_all(); for k in 2: await process_frame
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_jpg("%s/%s%d.jpg" % [dir, n, i], 0.93); print("shot ", n, i); var was := g.story.i; i += 1
		while g.state == "scene" and g.story.i == was: await step(1)
	await step(20)
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var dir := a[0]; DirAccess.make_dir_recursive_absolute(dir); g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await process_frame; p = g.player; p.bot = {"move": Vector3.ZERO}
	if OS.has_environment("FAST"): root.msaa_3d = Viewport.MSAA_DISABLED; root.anisotropic_filtering_level = Viewport.ANISOTROPY_DISABLED; root.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA
	g.hud.black.color.a = 0; g.hud.title.visible = false; g.hud.play.visible = true; g.start(true); await step(20)
	var quality := func() -> void: if OS.has_environment("FAST"): g.world.quality(1); root.msaa_3d = Viewport.MSAA_DISABLED
	quality.call()
	for n: String in a.slice(1):
		var region: String = {"karst": "canyon", "dusk": "ruins", "stone_canyon": "canyon", "stone_ruins": "ruins", "ending": "village"}.get(n, "glade"); if g.world.region != region: g.state = "play"; g.move_to(region); quality.call()
		g.state = "play"; p.set_form("fenna", false); for e: Node in g.enemies: if e is Thornling: e.queue_free()
		g.enemies.assign(g.enemies.filter(func(e: Foe) -> bool: return e is not Thornling)); g.unlocked.assign(["fenna", "stonehorn", "emberclaw", "tidefin"])
		match n:
			"opening": g.unlocked.assign(["fenna"]); g.story.opening(Callable())
			"friend": await put(-9.0, 25.5, 0.8); g.unlocked.erase("stonehorn"); g.rescue("stonehorn")
			"maw", "golem", "karst", "dusk":
				var q: Array = {"maw": [12, 25.2, 0.0], "golem": [-46, 34.6, PI], "karst": [29.6, -46, -PI / 2], "dusk": [0, -36.8, 0.0]}[n]; await put(q[0], q[1], q[2]); var b: Node3D = {"maw": g.boss, "golem": g.golem, "karst": g.karst, "dusk": g.dusk}[n]; if g.state != "scene": b.wake()
			"freed": await put(-10, 38, 0.6); g.golem.finish(); g.story.freed(g.golem, Callable())
			"freed_maw": await put(-2, 40, 0.3); g.story.freed(g.boss, Callable())
			"evolve": await put(-2, 38, 0.4); p.set_form("emberclaw", false); g.grow["emberclaw"] = Elements.GROW[1]; g.evolve("emberclaw", p)
			"stone": p.set_form("fenna", false); await put(54.0, 10.0, PI / 2); g.win()
			"stone_canyon": g.karst.finish(); await put(38, -44, 0.0); g.win()
			"stone_ruins": g.dusk.finish(); await put(0, -44.5, 0.0); g.win()
			"ending": for page: Array in Forms.PAGES: for id: String in page: if id not in g.unlocked: g.unlocked.append(id)
		if n == "ending": g.flags["tree"] = 2; (g.world as VillageWorld).bloom(2, true); await put(2.2, 1.0, 0.0); g.quests._give_stone(3)
		await film(dir, n)
		if g.state == "versus": p.global_position = g.world.v3(g.world.d.spawn) + Vector3.UP; g.foe_boss.reset(); g.hud.end_versus(); g.foe_boss = null; g.state = "play"
	quit()
