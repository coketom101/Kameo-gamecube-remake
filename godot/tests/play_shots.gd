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
	g.hud.black.color.a = 0; g.hud.title.visible = false; g.hud.play.visible = true; g.story.show = false; g.start(true); g.unlocked = ["fenna", "stonehorn", "emberclaw", "tidefin"]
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
	for id in Forms.S: if id != "fenna" and id not in g.unlocked and not Bonds.is_fused(id): g.rescue(id, true)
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
	if want.is_empty() or want.any(func(n: String) -> bool: return n.begins_with("f_") or n.get_slice("_", 0) in ["m", "mfuse", "mbook"]): await fusions(a[0], w, foe)
	if want.is_empty() or want.any(func(n: String) -> bool: return n.begins_with("r_")): await ruins(a[0], w, foe)
	if want.is_empty() or want.any(func(n: String) -> bool: return n.begins_with("c_")): await canyon(a[0], w, foe)
	if want.is_empty() or want.any(func(s: String) -> bool: return s.begins_with("v_")):  # Rootholm
		g.move_to("village"); for id: String in ["thornroot", "stormtail"]: if id not in g.unlocked: g.rescue(id, true)
		if OS.has_environment("FAST"): g.world.quality(0)
		g.hud.black.color.a = 0; g.hud.ban.modulate.a = 0; g.flags.tree = int(OS.get_environment("TREE")) if OS.has_environment("TREE") else 0; (g.world as VillageWorld).bloom(g.flags.tree, true)
		for q: Array in [["v_road", 0, 44, 0.0, -0.05], ["v_square", 1, 21, 0.0, 0.08], ["v_tree", 3, 9, 0.2, 0.05], ["v_smithy", 17, -9, -0.75, -0.08], ["v_pond", 16.5, 16, -1.9, -0.18], ["v_mill", 13, -24, -0.3, 0.05], ["v_tansy", -20, 11, 2.2, -0.14], ["v_nibhome", -14, -13, 0.6, -0.05], ["v_pearl", 9, 26, -2.3, -0.08], ["v_west", -30, 1, -1.2, -0.05], ["v_gate", -44, -2, 1.57, -0.08], ["v_hill", 14, -34, 2.9, -0.2]]:
			if w.call(q[0]): put(q[1], q[2], q[3], "fenna", q[4]); await sim(24); g.cam_yaw = q[3]; g.cam_pitch = q[4]; await sim(12); g.hud.msg_t = 0; await shot(a[0], q[0])
		for id: String in Villager.WHO:
			if not w.call("v_talk_" + id): continue
			var v := g.villager(id); put(v.position.x + 1.6, v.position.z + 1.6, 0.8); await sim(20); g.act_on(); await sim(95); await shot(a[0], "v_talk_" + id); for i in 12: g.talk_next()
			await sim(5)
		if w.call("v_tasks"): for f: String in ["q_garden", "q_forge", "q_nib", "q_bell", "q_bell_ready", "q_seeds", "q_mill", "q_mill_done", "q_tree"]: g.flags[f] = true
		if w.call("v_tasks"): g.pause(true); g.hud.show_tasks(true); await process_frame; await process_frame; await shot(a[0], "v_tasks"); g.pause(false)
	quit()

## The second region.
func canyon(dir: String, w: Callable, foe: Callable) -> void:
	p.global_position = Vector3(0, 3, 54); g.move_to("canyon"); var cw := g.world as CanyonWorld; if OS.has_environment("FAST"): cw.quality(0)
	g.hud.card.visible = false; g.caught = {"dustscale": 1, "gloomflit": 1}; for q in [["c_spawn", 0.5, 50, 0.1], ["c_arch", 0, 36, PI - 0.05], ["c_stakes", 0.6, 27, -0.05], ["c_east", 20, 32, -PI / 2], ["c_ribs", 20, 7, -PI / 2], ["c_plaza", -1.5, 9, -0.15], ["c_hall", -1, -16, 0.35], ["c_hall2", -6, -40, PI + 0.5], ["c_pool", 9.5, -27, -PI / 2], ["c_cage", -34, -31, PI / 2], ["c_arena", 27, -46, -PI / 2 - 0.1]]:
		if w.call(q[0]): put(q[1], q[2], q[3]); await sim(70); await shot(dir, q[0])
	if w.call("c_dust"): put(0, 44, 0.0, "stonehorn"); var e: Thornling = foe.call("dustscale", 0.6, 36.5); e.state = "chase"
	if w.call("c_dust"): await sim(20); await shot(dir, "c_dust0"); for i in 300: await sim(1); if g.enemies[-1].state == "lunge": break
	if w.call("c_dust"): await sim(12); await shot(dir, "c_dust1")
	if w.call("c_burrow"): put(1.4, 26, 0.0, "burrowfang"); await sim(45); await shot(dir, "c_burrow0"); await sim(2); p.bot = {"move": Vector3.ZERO, "special": true}; await sim(1); await run(0.0, 30); await shot(dir, "c_burrow1"); await run(0.0, 40); await shot(dir, "c_burrow2")
	if w.call("c_plates"): put(0, 4, 0.0); await sim(10); g.throw("magmaback"); g.throw("clingtail"); for i in 700: await sim(1); if g.flags.has("sungate"): break
	if w.call("c_plates"): await sim(95); await shot(dir, "c_plates")
	if w.call("c_gloom"): put(-4, -30, 0.3); for x: float in [-6.5, -3.5]: var b: Thornling = foe.call("gloomflit", x, -36); b.state = "chase"
	if w.call("c_gloom"): await sim(70); await shot(dir, "c_gloom")
	if w.call("c_frost"): put(-1.6, -45.4, -0.7, "frostmaw"); await sim(20); await shot(dir, "c_vent"); p.energy = 1; p.bot = {"move": Vector3.ZERO, "special_hold": true}; await sim(24); await shot(dir, "c_frost"); await sim(60); p.bot = {"move": Vector3.ZERO}; await sim(20); await shot(dir, "c_frozen")
	if w.call("c_floe"): put(11.3, -26, -PI / 2, "frostmaw"); p.bot = {"move": Vector3(0.9, 0, 0), "special_hold": true}; for i in 170: p.energy = 1; await sim(1)
	if w.call("c_floe"): await sim(3); await shot(dir, "c_floe")
	if w.call("c_boss"):
		put(24.5, -48.6, -PI / 2 - 0.3); await sim(30); p.bot = {"move": Vector3(0.92, 0, 0.38)}
		for i in 200: await sim(1); if g.state == "versus": break
		p.bot = {"move": Vector3.ZERO}; await sim(70); await shot(dir, "c_versus"); await sim(230); var k := g.karst; for i in 900: p.invuln = 9; await sim(1); if k.state == "roll" and k.t > 0.8: break
		await shot(dir, "c_roll"); for i in 2500: p.invuln = 9; await sim(1); if k.state == "stun" and k.t > 0.6: break
		put(k.global_position.x - 5, k.global_position.z + 1, -PI / 2, "stonehorn"); await sim(10); await shot(dir, "c_stun")
	if w.call("c_karst"): g.rescue("karstback", true); put(2, 42, PI - 0.4, "karstback"); await sim(20); await shot(dir, "c_karst"); await sim(2); p.bot = {"move": Vector3.ZERO, "special": true}; await sim(1); p.bot = {"move": Vector3(0, 0, 1)}; await sim(24); await shot(dir, "c_kroll")

## Moonfall Ruins.
func ruins(dir: String, w: Callable, foe: Callable) -> void:
	for id: String in Forms.PAGES[4]: if id not in g.unlocked: g.unlocked.append(id); g.grow[id] = 8
	g.move_to("ruins"); if OS.has_environment("FAST"): g.world.quality(0)
	g.page = 4; g.hud.card.visible = false; var rw := g.world as RuinsWorld
	for q in [["r_spawn", 0, 51, 0.0], ["r_back", 0, 30, PI + 0.1], ["r_court", 1, 35, -0.1], ["r_garden", -22, 30, PI / 2 + 0.05], ["r_bath", 23, 26, -PI / 2], ["r_gate", 0.5, 18, 0.0], ["r_city", 0, 6, 0.0], ["r_west", -22, -8, PI / 2], ["r_east", 23, -10, -PI / 2], ["r_storm", 0, -14, 0.0], ["r_last", 0, -30, 0.0]]:
		if w.call(q[0]): put(q[1], q[2], q[3]); await sim(24); await shot(dir, q[0])
	if w.call("r_stag"): put(2, 30, PI - 0.5, "thornroot"); await sim(24); await shot(dir, "r_stag")
	if w.call("r_grow"): put(0.8, 16.5, 0.05, "thornroot"); await sim(10); p.bot = {"move": Vector3.ZERO, "special": true}; await sim(1); p.bot = {"move": Vector3.ZERO}; await sim(130); await shot(dir, "r_grow")
	if w.call("r_spark"): put(-1, -4, -2.2, "stormtail"); await sim(10); p.bot = {"move": Vector3.ZERO, "special": true}; await sim(1); p.bot = {"move": Vector3.ZERO}; await sim(12); await shot(dir, "r_spark0"); await sim(20); await shot(dir, "r_spark1")
	if w.call("r_still"): put(4, 24, 0.3); var e: Thornling = foe.call("stillstone", 1.5, 18.5); e.yaw = PI; e.model.rotation.y = PI; await sim(16); await shot(dir, "r_still")
	if w.call("r_volt"): put(4, 27, 0.4, "stormtail"); var e2: Thornling = foe.call("voltick", 2.0, 23.2); e2.bob = 0.2; await sim(20); await shot(dir, "r_volt")
	if w.call("r_boss"):
		g.flags.storm = true; rw.storm_open(true); put(0, -37, 0.0); await sim(40); await shot(dir, "r_versus"); await sim(230); await shot(dir, "r_shade")
		for b: Dictionary in rw.braziers.slice(0, 3): rw.kindle(b.p + Vector3.UP, 0.5)
		await sim(20); await shot(dir, "r_flesh"); var k := g.dusk; for i in 900: p.invuln = 9; await sim(1); if k.state == "sweep" and k.t > 0.5: break
		await shot(dir, "r_sweep")
	if w.call("r_dusk"): put(-2, 34, PI - 0.4, "duskwarden"); await sim(24); await shot(dir, "r_dusk")

## Team attacks and fused creatures.
func fusions(dir: String, w: Callable, foe: Callable) -> void:
	g.flags.fusing = true; var grown := int(OS.get_environment("GROW")) if OS.has_environment("GROW") else 8; for id: String in g.unlocked: g.grow[id] = grown
	var crowd := func(z: float) -> void: for x: float in [-5.5, -2.0, 1.0]: var e: Thornling = foe.call("thornling", x, z); e.hp = 90
	for id: String in Bonds.FUSE:
		var pair: Array = Bonds.FUSE[id]
		if w.call("f_fuse_" + id):
			put(-3, 41, 0.0); g.throw(pair[0], 0); g.throw(pair[1], 1); await sim(50); g.bonds.fill = 1.0; g.bonds.fuse(); await sim(40); await shot(dir, "f_fuse_" + id + "0"); await sim(28); await shot(dir, "f_fuse_" + id + "1"); await sim(50); await shot(dir, "f_fuse_" + id + "2"); await sim(60)
		for k: String in ["look", "run", "attack", "special", "power", "ultra"]:
			if not w.call("f_%s_%s" % [id, k]): continue
			for c in g.out.duplicate(): g.recall(c)
			put(-3, 41, 0.0, id); g.bonds.fused = {"id": id, "by": "player", "from": "fenna", "warned": true}; g.bonds.fill = 0.8; p.energy = 1; p.pow_t = 0; p.ult_t = 0; if k in ["attack", "power", "ultra"]: crowd.call(34.0 if k != "attack" else 37.5)
			await sim(14); p.invuln = 9
			if k == "look": g.cam_yaw = PI - 0.6; g.cam_pitch = -0.08; g.mouse_idle = 0; await sim(30)
			elif k == "run": g.cam_yaw = 0.8; await run(0.0, 40)
			elif k == "special": p.bot = {"move": Vector3.ZERO, "special": true, "special_hold": true}; await sim(1); p.bot.special = false; g.cam_yaw = 0.6; await sim(28)
			else: p.bot = {"move": Vector3.ZERO, k: true}; await sim(1); p.bot = {"move": Vector3.ZERO}; await sim({"attack": 11, "power": 36, "ultra": 60}[k])
			await shot(dir, "f_%s_%s" % [id, k]); g.bonds.reset()
	# mixed fusions by name: m_<ids joined by a plus>_<look, run, fly, attack, ultra or the number of a power>, mfuse_<ids>, and the Mix page: mbook_<ids>
	for n: String in OS.get_cmdline_user_args().slice(1):
		var q := n.split("_"); if q[0] not in ["m", "mfuse", "mbook"]: continue
		var who := Array(q[1].split("+")); var id := Mix.of(who) if who.size() > 1 else q[1]; for c in g.out.duplicate(): g.recall(c)
		g.flags.q_bell_done = true; put(-3, 41, 0.0); for e in g.enemies.duplicate(): if e.global_position.distance_to(p.global_position) < 25: g.enemies.erase(e); e.queue_free()
		if q[0] == "mfuse":
			for i in who.size(): g.throw(who[i], i)
			await sim(50); g.bonds.fill = 1.0; g.bonds.fuse(); await sim(40); await shot(dir, n + "0"); await sim(28); await shot(dir, n + "1"); await sim(50); await shot(dir, n + "2"); await sim(60); continue
		if q[0] == "mbook": g.bonds.fill = 1.0; g.pause(true); g.hud.show_book(true); g.hud._mix_mode(true); g.hud.mix_l = []; for x: String in who: g.hud._mix_pick(x)
		if q[0] == "mbook": await sim(8); await shot(dir, n); g.hud.show_book(false); g.pause(false); continue
		var k := q[2]; put(-3, 41, 0.0, id); if who.size() > 1: g.bonds.fused = {"id": id, "by": "player", "from": "fenna", "warned": true}; g.bonds.fill = 0.8
		p.energy = 1; p.pow_t = 0; p.ult_t = 0; p.ward_t = 0; if k not in ["look", "run", "fly"]: crowd.call(35.5 if k != "attack" else 37.5)
		await sim(14); p.invuln = 9; g.hud.ban.modulate.a = 0
		if k == "look": g.cam_yaw = PI - 0.6; g.cam_pitch = -0.08; g.mouse_idle = 0; await sim(30)
		elif k == "run": g.cam_yaw = 0.8; await run(0.0, 40)
		elif k == "fly":
			for i in 4: p.bot = {"move": Vector3(0, 0, -1), "jump": true, "hold": true}; await sim(1); p.bot.jump = false; g.cam_yaw = 0.9; await sim(16)
		elif k.is_valid_int(): Powers.cast(g, Forms.moves(id)[int(k)], p, p.forward(), 2); await sim(int(OS.get_environment("LATE")) if OS.has_environment("LATE") else 34)
		else: p.bot = {"move": Vector3.ZERO, k: true}; await sim(1); p.bot = {"move": Vector3.ZERO}; await sim({"attack": 11, "ultra": 120}[k])
		await shot(dir, n); g.bonds.reset()
	for q: Array in [["meteor", "stonehorn", "emberclaw"], ["tempest", "tidefin", "stormtail"], ["bloom", "thornroot", "galecrest"], ["wildfire", "emberclaw", "thornroot"]]:
		if not w.call("f_team_" + q[0]): continue
		put(-3, 41, 0.0); g.throw(q[1], 0); g.throw(q[2], 1); crowd.call(33.5); await sim(50); g.bonds.fill = 1.0; await sim(3); g.bonds.team(); await sim(26); await shot(dir, "f_team_%s0" % q[0]); await sim(62); await shot(dir, "f_team_%s1" % q[0]); await sim(60)
