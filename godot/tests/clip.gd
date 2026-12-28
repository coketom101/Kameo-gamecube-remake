extends SceneTree
## Records gameplay frames, one scene per run: godot --rendering-method mobile --fixed-fps 24 -s tests/clip.gd -- outdir scene
## Scenes: run fight wall flame swim pouch catch evolve cling fly bomb boss giants morph powers golem guard book zoo h_a h_b h_c h_foes, and in the canyon: canyon dust dig plates frost floe karst roll, and in the ruins: night grow spark still volt dusk shade, and in the village: stroll olm forge mill parade, for any fusion: x_book x_tri x_fly x_powers x_king x_new1 x_new2 x_many, and for bonds: fuse blaze storm grove team tempest, and story scenes: s_open s_maw s_stone s_grow s_end. FPS in the environment must match --fixed-fps (24 if unset). The game is played by steering the real player, nothing is faked.
var g: Game
var p: Player
var dir := ""
var k := 0
var zoom := 0.0  # a narrower lens for close looks
var fps := float(OS.get_environment("FPS")) if OS.has_environment("FPS") else 24.0
func rec(secs: float, b := {}, turn := 0.0) -> void:
	for i in int(secs * fps):
		var o := b.duplicate(); if not o.has("move"): o.move = Vector3.ZERO
		p.bot = o; for key in ["attack", "special", "jump", "power", "ultra"]: b.erase(key)
		if turn != 0.0: g.cam_yaw += turn / fps
		g.mouse_idle = 0; p.invuln = 99; await process_frame
		await RenderingServer.frame_post_draw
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
	
	g.hud.black.color.a = 0; g.hud.title.visible = false; g.hud.play.visible = true; g.story.show = false; g.start(true); g.unlocked = ["fenna", "stonehorn", "emberclaw", "tidefin"]
	RenderingServer.frame_pre_draw.connect(func() -> void: if zoom != 0.0: g.cam.fov = zoom)
	if OS.has_environment("FAST"): g.world.quality(1); root.msaa_3d = Viewport.MSAA_DISABLED
	var foe := func(kd: String, x: float, z: float, hp := 0) -> Foe: g.spawn_foe(kd, g.world.ground(x, z)); var e: Foe = g.enemies[-1]; e.home = e.position; e.hp = hp if hp > 0 else e.hp; return e
	var grown := func(id: String) -> void: g.grow[id] = 38; if id not in g.unlocked: g.rescue(id, true)
	if a[1] in ["canyon", "dust", "dig", "plates", "frost", "floe", "karst", "roll", "h_foes"]:
		p.global_position = Vector3(0, 3, 54); g.move_to("canyon"); g.world.quality(1); g.flags.merge({"hint_stakestrue": true, "hint_sungatefalse": true, "hint_sungatetrue": true, "hint_vent0true": true, "hint_karst_seenfalse": true})
		for id: String in ["burrowfang", "frostmaw", "magmaback", "clingtail"]: g.rescue(id, true)
	if a[1] in ["stroll", "olm", "forge", "mill", "parade", "wear", "h_a", "h_b", "h_c"]:
		g.move_to("village"); g.world.quality(1); g.flags["won"] = true; g.flags["won2"] = true; g.flags["won3"] = true; g.flags.merge({"glow_hint": true, "hint_q_forge_readytrue": true, "hint_mill_ontrue": true}); var vw := g.world as VillageWorld
		for id: String in ["thornroot", "stormtail", "magmaback", "galecrest"]: g.rescue(id, true)
		g.hud.msg_t = 0; g.hud.ban.modulate.a = 0
		match a[1]:
			"stroll": await put(0.6, 47, 0.0, "fenna", -0.02); await rec(6.5, way(0.0, {"hold": true}))
			"wear":  # her three outfits, close up
				await put(0.6, 30, 0.0, "fenna", -0.02); p.yaw = PI; zoom = 26.0; await rec(1.4, {}, 0.12); g.next_outfit(); g.hud.msg_t = 0; await rec(1.4, {}, 0.12); g.next_outfit(); g.hud.msg_t = 0; await rec(1.4, {}, 0.12); zoom = 0.0
			"h_a", "h_b", "h_c":  # everybody with a human-like body: a look, then a blow
				for id: String in Array(a[2].split(",")) if a.size() > 2 else {"h_a": ["stonehorn", "emberclaw", "tidefin", "clingtail", "galecrest", "lumisprite"], "h_b": ["magmaback", "burrowfang", "frostmaw", "karstback", "thornroot", "stormtail"], "h_c": Bonds.FUSE.keys().slice(0, 7)}[a[1]]:
					if id not in g.unlocked: g.unlocked.append(id)
					g.grow[id] = 8; await put(0.6, 30, 0.0, id, -0.02); p.yaw = PI - 0.45; g.hud.ban.modulate.a = 0
					zoom = rad_to_deg(2.0 * atan(0.95 * float(Forms.s(id).h) * p.size() / float(Forms.s(id).cam))); await rec(0.95, {}, 0.2); await rec(0.55, {"attack": true}, 0.2)
				zoom = 0.0
			"olm":
				g.flags["q_tree"] = true; g.flags["tree"] = 2; vw.bloom(2, true); var o := g.villager("olm").position; await put(o.x - 1.2, o.z + 2.4, 0.4); await rec(0.4); g.act_on(); await rec(2.6); g.talk_next(); await rec(1.8)
				for i in 9: if g.state == "talk": g.talk_next()
				p.global_position = g.world.ground(0.5, 19) + Vector3.UP * 0.1; p.yaw = PI; g.cam_yaw = 0.0; g.cam_pitch = 0.20; p.reset_physics_interpolation(); g.cam_pos = p.global_position; await rec(4.5, {}, 0.06)
			"forge": g.flags["q_forge"] = true; var f: Vector3 = vw.forge.p; await put(f.x - 3.0, f.z + 4.2, 0.0, "emberclaw", -0.12); p.yaw = atan2(-(f.x - p.position.x), -(f.z - p.position.z)); g.cam_yaw = p.yaw + 0.35; await rec(0.5); await rec(3.6, {"special_hold": true})
			"mill": g.flags["q_mill"] = true; await put(11.5, -29.5, -0.55, "galecrest", 0.16); await rec(0.6); await rec(2.0, {"special": true, "hold": true}); await rec(2.8, {"hold": true}, -0.05)
			"parade": g.flags["q_bell_done"] = true; vw.bloom(3, true); await put(0.5, 30, 0.0, "fenna", -0.05); g.throw("stonehorn"); g.throw("emberclaw"); g.throw("stormtail"); await rec(1.0); await rec(4.0, way(0.0))
		quit(); return
	if a[1].begins_with("s_"):  # story scenes run by themselves; secs shortens each shot
		g.story.show = true; for e: Node in g.enemies: if e is Thornling: e.queue_free()
		g.enemies.assign(g.enemies.filter(func(e: Foe) -> bool: return e is not Thornling)); var tell := func(secs: float) -> void:
			while g.state == "scene":
				if g.story.t < 0.06: g.story.shots[g.story.i].secs = minf(g.story.shots[g.story.i].secs, secs)
				await rec(1.01 / fps)
		match a[1]:
			"s_open": g.unlocked.assign(["fenna"]); await put(0, 51, 0.0); g.story.opening(Callable()); await tell.call(2.9); await rec(0.8, way(0.0))
			"s_maw":
				await put(12, 25.2, 0.0); if g.state != "scene": g.boss.wake()
				await tell.call(2.6); await rec(1.8)
			"s_stone": await put(54, 10, PI / 2); g.win(); await tell.call(3.0)
			"s_grow": await put(-2, 38, 0.4); p.set_form("emberclaw", false); g.grow["emberclaw"] = Elements.GROW[1]; g.evolve("emberclaw", p); await tell.call(2.4)
			"s_end":
				for page: Array in Forms.PAGES: for id: String in page: if id not in g.unlocked: g.unlocked.append(id)
				g.state = "play"; g.move_to("village"); g.world.quality(1); g.flags["tree"] = 2; (g.world as VillageWorld).bloom(2, true); await put(2.2, 1.0, 0.0); g.quests._give_stone(3); await tell.call(3.4)
		quit(); return
	if a[1] in ["fuse", "blaze", "storm", "grove", "team", "tempest"]:
		for id: String in ["thornroot", "stormtail", "galecrest"]: g.rescue(id, true)
		for id: String in g.unlocked: g.grow[id] = 8
		g.flags.merge({"fusing": true, "bond_hint": true, "told_blazecrest": true, "told_grovehorn": true, "told_stormfin": true}); g.page = 4; g.hud.ban.modulate.a = 0; g.hud.msg_t = 0
		for e: Node in g.enemies: if e is Thornling: e.queue_free()
		g.enemies.assign(g.enemies.filter(func(e: Foe) -> bool: return e is not Thornling))
		var crowd := func(z: float, hp: int) -> void: for x: float in [-6.0, -2.5, 1.0]: var e: Foe = foe.call("thornling", x, z, hp); e.t = 2.0
		var as_ := func(id: String) -> void: g.bonds.fused = {"id": id, "by": "player", "from": "fenna", "warned": true}; g.bonds.fill = 0.9
		match a[1]:
			"fuse": await put(-3, 42, 0.0); g.throw("emberclaw", 0); g.throw("galecrest", 1); await rec(1.3); g.bonds.fill = 1.0; g.bonds.fuse(); await rec(3.2); g.bonds.fuse(); await rec(1.0)
			"blaze":
				await put(-3, 46, 0.0, "blazecrest"); as_.call("blazecrest"); crowd.call(35.0, 20); await rec(0.35, way(0.0, {"jump": true, "hold": true})); for i in 2: await rec(0.35, way(0.0, {"jump": true, "hold": true}))
				await rec(1.6, way(0.0, {"hold": true, "special_hold": true})); p.energy = 1; await rec(2.8, {"ultra": true, "hold": true})
			"storm": await put(-3, 42, 0.0, "stormfin"); as_.call("stormfin"); crowd.call(34.0, 34); await rec(0.4); for i in 3: await rec(0.4, {"attack": true})
			"grove": await put(-3, 42, 0.0, "grovehorn"); as_.call("grovehorn"); crowd.call(36.0, 40); await rec(0.4); await rec(2.4, {"ultra": true}); for i in 2: await rec(0.6, {"attack": true})
			"team": await put(-3, 42, 0.0); g.throw("stonehorn", 0); g.throw("emberclaw", 1); crowd.call(33.0, 24); await rec(1.0); g.bonds.fill = 1.0; await rec(0.2); g.bonds.team(); await rec(3.0)
			"tempest": await put(-3, 42, 0.0); g.throw("tidefin", 0); g.throw("stormtail", 1); crowd.call(33.0, 24); await rec(1.0); g.bonds.fill = 1.0; await rec(0.2); g.bonds.team(); await rec(3.4)
		if a[1] == "storm": p.energy = 1; p.pow_t = 0; await rec(3.4, {"ultra": true})
		quit(); return
	if a[1].begins_with("x_"):  # any two or three creatures as one
		g.unlocked.assign(["fenna"] + Mix.PART.keys())
		for id: String in g.unlocked: g.grow[id] = 38
		g.flags.merge({"fusing": true, "bond_hint": true, "q_bell_done": true}); for id: String in Bonds.FUSE: g.flags["told_" + id] = true
		g.hud.ban.modulate.a = 0; g.hud.msg_t = 0
		for e: Node in g.enemies: if e is Thornling: e.queue_free()
		g.enemies.assign(g.enemies.filter(func(e: Foe) -> bool: return e is not Thornling))
		var crowd := func(z: float, hp: int) -> void: for x: float in [-6.0, -3.0, 0.0]: var e: Foe = foe.call("thornling", x, z, hp); e.t = 2.0
		var be := func(id: String, z: float, pitch := -0.14) -> void: await put(-3, z, 0.0, id, pitch); g.bonds.fused = {"id": id, "by": "player", "from": "fenna", "warned": true}; g.bonds.fill = 0.9; g.hud.ban.modulate.a = 0; g.hud.msg_t = 0; p.energy = 1; p.pow_t = 0; p.ult_t = 0; p.ward_t = 0
		var show := func(id: String, secs: float) -> void: await be.call(id, 41.0, -0.08); g.cam_yaw = PI - 0.75; zoom = 27.0; await rec(secs, {}, 0.5); zoom = 0.0; g.cam.fov = 60.0
		match a[1]:
			"x_book":
				await put(-3, 42, 0.0); g.bonds.fill = 1.0; g.pause(true); g.hud.show_book(true); g.hud._mix_mode(true); g.hud.mix_l = []; await rec(0.5)
				for id: String in ["karstback", "emberclaw", "galecrest"]: g.hud._mix_pick(id); await rec(1.0)
				await rec(0.6); g.hud._mix_fuse(); await rec(4.0)
			"x_tri": await put(-3, 42, 0.0); g.throw("tidefin", 0); g.throw("thornroot", 1); g.throw("stormtail", 2); await rec(1.4); g.bonds.fill = 1.0; g.bonds.fuse(); await rec(4.0)
			"x_fly":
				await be.call(Mix.of(["galecrest", "tidefin"]), 47.0); crowd.call(33.0, 20); for i in 3: await rec(0.35, way(0.0, {"jump": true, "hold": true}))
				await rec(1.2, way(0.0, {"hold": true})); await rec(2.6, {"ultra": true, "hold": true})
			"x_powers":
				for q: Array in [["emberclaw", "thornroot", "Fire Pillars"], ["tidefin", "lumisprite", "Water Jet"], ["frostmaw", "stormtail", "Ice Ring"], ["karstback", "emberclaw", "Geode Beam"], ["galecrest", "burrowfang", ""]]:
					var id := Mix.of([q[0], q[1]]); await be.call(id, 42.0); g.cam_yaw = 0.55; crowd.call(35.5, 30); var ms := Forms.moves(id); var m: Dictionary = ms[-1]; for x: Dictionary in ms: if x.n == q[2]: m = x
					await rec(0.25); g.label(p.global_position + Vector3.UP * 2.6, m.n, Elements.color(id)); Powers.cast(g, m, p, p.forward(), 2); await rec(1.6)
			"x_king": await be.call(Mix.of(["bramblemaw", "stormtail", "prismgolem"]), 43.0); crowd.call(34.0, 40); await rec(0.5); await rec(0.6, {"attack": true}); await rec(3.2, {"ultra": true})
			"x_new1": for id: String in ["forgefang", "briardrake"]: await show.call(id, 1.3); g.cam_yaw = 0.0; crowd.call(35.0, 30); p.energy = 1; await rec(2.4, {"ultra": true})
			"x_new2": for id: String in ["auroramane", "bastionback", "stormwarden"]: await show.call(id, 1.3); g.cam_yaw = 0.0; crowd.call(35.0, 30); p.energy = 1; await rec(2.0, {"ultra": true})
			"x_many": for l: Array in [["clingtail", "magmaback"], ["emberclaw", "lumisprite"], ["burrowfang", "stormtail"], ["duskwarden", "thornroot"], ["tidefin", "prismgolem"], ["stonehorn", "galecrest"], ["frostmaw", "emberclaw", "thornroot"], ["lumisprite", "duskwarden", "frostmaw"], ["magmaback", "galecrest", "tidefin"], ["karstback", "clingtail", "stormtail"]].slice(int(OS.get_environment("SKIP"))): await show.call(Mix.of(l), 0.8)
		quit(); return
	if a[1].begins_with("w_"):  # everybody's motions, and Fenna's face
		for e: Node in g.enemies: if e is Thornling: e.queue_free()
		g.enemies.assign(g.enemies.filter(func(e: Foe) -> bool: return e is not Thornling)); g.unlocked.assign(["fenna"] + Mix.PART.keys()); g.hud.ban.modulate.a = 0; g.hud.msg_t = 0
		match a[1]:
			"w_walk": await put(-7, 28, PI + 0.7, "fenna", -0.06); g.cam_yaw = 0.95; zoom = 14.0; await rec(3.4, {"move": Vector3(0.27, 0, 0.32)}, -0.22); await rec(2.6, {"move": Vector3(0.27, 0, 0.32)}, -0.9)
			"w_run": await put(-3, 48, 0.0, "fenna", -0.08); g.cam_yaw = PI / 2; zoom = 46.0; await rec(2.6, way(0.0), -0.2); await rec(0.7, way(0.0, {"jump": true, "hold": true})); await rec(1.3, way(0.0), -0.5)
			"w_face": await put(-5.6, 29.8, PI + 0.7, "fenna", 0.02); g.cam_yaw = 1.0; g.hud.play.visible = false; zoom = -1.0; p.model.face.set("_wait", 0.8); await rec(2.2, {}, -0.12); p.model.once("cheer", 1.8); await rec(2.2, {}, -0.12)
			"w_fight":
				await put(-4, 33, 0.0, "fenna", -0.12); var e: Foe = foe.call("thornling", -4.0, 27.5, 90); e.t = 6.0; g.lock = e; zoom = 50.0; await rec(0.9, {"move": Vector3(0.8, 0, 0)}); await rec(0.9, {"move": Vector3(-0.8, 0, 0)}); await rec(0.7, {"move": Vector3(-1, 0, 0), "dodge": true})
				await rec(0.7, {"move": Vector3(0, 0, 0.7)}); 
				for i in 3: await rec(0.4, {"attack": true})
				await rec(0.9, {"move": Vector3(0, 0, -1)})
			"w_all":
				for id: String in ["stonehorn", "emberclaw", "tidefin", "thornroot", "stormtail", "frostmaw", "burrowfang", "magmaback", "bramblemaw", "duskwarden"]:
					await put(-3, 47, 0.0, id, -0.10); g.cam_yaw = PI / 2 + 0.5; zoom = 50.0; g.cam_dist = 5.0; await rec(1.5, way(0.0), -0.3)
		quit(); return
	if a[1] in ["night", "grow", "spark", "still", "volt", "dusk", "shade"]:
		p.global_position = Vector3(0, 3, 54); g.move_to("ruins"); g.world.quality(1); g.flags.merge({"still_hint": true, "volt_hint": true, "dusk_hint": true}); g.hud.msg_t = 0
		for id: String in ["thornroot", "stormtail", "magmaback", "galecrest"]: g.rescue(id, true)
		if a[1] not in ["night", "grow"]:
			for e: Node in g.enemies: e.queue_free()
			g.enemies.clear()
	var at := func(e: Node3D) -> float: return atan2(-(e.global_position.x - p.global_position.x), -(e.global_position.z - p.global_position.z))
	match a[1]:
		"night": await put(0.4, 50, 0.0); g.cam_pitch = -0.06; await rec(2.2, way(0.0)); await rec(1.4, way(-0.06, {"jump": true, "hold": true}))
		"grow": await put(0.4, 18.6, 0.0); g.page = 4; await rec(0.4); p.set_form("thornroot"); await rec(1.0); await rec(2.9, {"special": true}); await rec(1.9, way(0.0))
		"spark":
			await put(3.6, 8.2, 0.05); g.page = 4; g.cam_pitch = -0.1; await rec(0.3); p.set_form("stormtail"); await rec(0.8)
			for i: int in [2, 0, 1]: var rq: Vector3 = g.world.rods[i].p - p.global_position; p.yaw = atan2(-rq.x, -rq.z); g.cam_yaw = p.yaw; p.energy = 1; await rec(0.8, {"special": true})
			g.cam_yaw = 0.35; await rec(1.4)
		"still":
			await put(0, 40, 0.0); var st: Thornling = foe.call("stillstone", 0.6, 32.0); st.state = "chase"; await rec(1.0)
			for i in 2: g.cam_yaw = PI; await rec(0.85); g.cam_yaw = 0.0; await rec(0.85)
			p.set_form("stonehorn"); await rec(0.7); for i in 3: if is_instance_valid(st): p.yaw = at.call(st); await rec(0.6, {"attack": true})
		"volt":
			await put(0, 40, 0.0, "stormtail"); grown.call("stormtail"); g.grow.stormtail = 14; p.remodel(); var vs: Array[Foe] = []; for q in [[-1.8, 34.0], [1.8, 33.4], [0.2, 32.0]]: vs.append(foe.call("voltick", q[0], q[1], 40))
			await rec(0.7); await rec(1.0, {"power": true}); p.energy = 1; p.ult_t = 0; await rec(2.6, {"ultra": true})
		"dusk":
			g.world.storm_open(true); g.flags.storm = true; await put(0, -36.6, 0.0); g.cam_pitch = -0.08; g.dusk.wake(); await rec(3.7); await rec(1.2); p.set_form("emberclaw"); g.throw("magmaback"); var rz := g.world as RuinsWorld
			for i in 2:
				var bq: Vector3 = rz.braziers[i].p; p.global_position = rz.ground(bq.x * 0.62, bq.z + 1.2) + Vector3.UP * 0.2; p.reset_physics_interpolation(); var bv := bq - p.global_position; p.yaw = atan2(-bv.x, -bv.z); g.cam_yaw = p.yaw * 0.6; p.energy = 1; await rec(1.1, {"special_hold": true})
			for i in 30:
				if not g.dusk.shade: break
				await rec(0.2)
			p.set_form("stonehorn"); for i in 14: var dv := g.dusk.global_position - p.global_position; dv.y = 0; p.yaw = at.call(g.dusk); g.cam_yaw = p.yaw; await rec(0.3, {"move": dv.normalized() if dv.length() > 3.2 else Vector3.ZERO, "attack": i % 2 == 0 and dv.length() < 5.0})
		"shade":
			grown.call("duskwarden"); g.grow.duskwarden = 14; g.page = 4; await put(0, 41, 0.0, "duskwarden"); for q in [["thornling", -1.5, 33.5], ["thornling", 1.4, 33.0], ["stillstone", 0.0, 31.5]]: foe.call(q[0], q[1], q[2], 60)
			await rec(0.5); await rec(0.7, {"special": true}); await rec(0.5, {"attack": true}); p.energy = 1; p.pow_t = 0; await rec(0.9, {"power": true}); p.energy = 1; p.ult_t = 0; await rec(2.6, {"ultra": true})
		"canyon": await put(0.5, 52, 0.05); g.cam_pitch = -0.1; await rec(1.6, way(0.05)); await rec(1.3, way(0.12, {"jump": true, "hold": true})); await rec(0.8, way(0.0))
		"dust":
			for e: Node in g.enemies: e.queue_free()
			g.enemies.clear(); for bg in g.bugs: bg.queue_free()
			g.bugs.clear(); await put(0, 42, 0.0, "tidefin"); var ds: Thornling = foe.call("dustscale", 0.8, 33.5); ds.hp = 9; ds.state = "chase"
			for i in 40:
				if ds.state in ["lunge", "rest"]: break
				await rec(0.1)
			await rec(0.6); for i in 3: if is_instance_valid(ds): p.yaw = atan2(-(ds.global_position.x - p.global_position.x), -(ds.global_position.z - p.global_position.z)); await rec(0.5, {"attack": true})
			await rec(0.5)
		"dig":
			await put(1.4, 26.5, 0.0); g.page = 3; await rec(0.4); p.set_form("burrowfang"); await rec(0.9); await rec(0.1, {"special": true}); await rec(1.5, way(0.0)); await rec(0.8); await rec(1.3, way(0.0, {"attack": true}))
		"plates":
			g.flags.stakes = true; g.world.fell_stakes(); for e: Node in g.enemies: e.queue_free()
			g.enemies.clear(); await put(0, 3.5, 0.0); g.page = 1; await rec(0.4); g.throw("magmaback"); g.throw("clingtail")
			for i in 30:
				if g.flags.has("sungate"): break
				await rec(0.2)
			await rec(2.0); await rec(1.6, way(0.0))
		"frost":
			for e: Node in g.enemies: e.queue_free()
			g.enemies.clear(); await put(-2.2, -44.6, -0.65, "frostmaw"); g.page = 3; await rec(0.4); await rec(2.2, {"special_hold": true}); await rec(0.7)
		"floe": await put(11.3, -26, -PI / 2, "frostmaw", -0.25); g.page = 3; for i in 14: p.energy = 1; await rec(0.2, way(-PI / 2, {"special_hold": true}))
		"karst":
			await put(29.6, -46, -PI / 2); g.karst.wake(); await rec(3.7); p.set_form("stonehorn"); var kb := g.karst; kb.turn = 0
			for i in 60:  # wait behind the nearest pillar for it to come rolling
				if kb.state == "stun": break
				var best := p.global_position; var bd := 1e9
				for q in (g.world as CanyonWorld).pillars:
					var s: Vector3 = q.n.position + (q.n.position - kb.global_position).normalized() * 3.4; if q.t <= 0 and s.distance_to(p.global_position) < bd: bd = s.distance_to(p.global_position); best = s
				var m := best - p.global_position; m.y = 0; await rec(0.1, {"move": m.normalized() if m.length() > 0.7 else Vector3.ZERO})
			for i in 12: var to := kb.global_position - p.global_position; to.y = 0; p.yaw = atan2(-to.x, -to.z); await rec(0.25, {"move": to.normalized() if to.length() > 3.2 else Vector3.ZERO, "attack": i % 2 == 0 and to.length() < 4.5})
		"roll":
			grown.call("karstback"); g.grow.karstback = 8; await put(1, 44, 0.05, "karstback"); g.page = 3; for q in [["thornling", 0, 38], ["thornling", 1.6, 36]]: foe.call(q[0], q[1], q[2], 40)
			await rec(0.4); await rec(1.3, way(0.05, {"special": true})); await rec(0.4); g.grow.karstback = 38; p.remodel(); p.energy = 1; p.ult_t = 0; await rec(2.4, {"ultra": true})
		"zoo":  # the creatures one by one, close up
			g.enemies.clear(); for id: String in ["stonehorn", "emberclaw", "galecrest", "frostmaw", "gloomflit", "thornroot", "duskwarden", "grovehorn"]:
				if id not in g.unlocked: g.unlocked.append(id)
				await put(-2, 38, 0.0, id, -0.06); p.yaw = PI - 0.6; zoom = 48.0 if id in ["stonehorn", "duskwarden", "grovehorn"] else 32.0; await rec(1.2, {}, 0.25)
			zoom = 0.0
		"h_foes":  # the enemies in a row, then at her
			for e: Node in g.enemies: e.queue_free()
			g.enemies.clear(); g.hud.play.visible = false; await put(1, 44.0, 0.0, "fenna", -0.08); var row := ["thornling", "voltick", "cinderling", "dustscale", "rimeling", "gloomflit", "boulderling"]; var es: Array = []
			for i in row.size():
				var e: Foe = foe.call(row[i], 1.0 + (i - 3) * 1.5, 38.0 + 0.3 * absf(i - 3), 60)
				if e.get("buried"): e._bury(false)
				e.set_physics_process(false); e.yaw = PI; e.model.rotation.y = PI; es.append(e)
			p.visible = false; zoom = 34.0; await rec(2.2, {}, 0.05); p.visible = true; zoom = 0.0; g.hud.play.visible = true; p.set_form("emberclaw"); for e: Foe in es: e.set_physics_process(true)
			for i in 5: await rec(0.5, {"attack": true})
		"guard":
			g.enemies.clear(); await put(-2, 40, 0.0); var tg: Foe = foe.call("thornguard", -2.6, 33.5); await rec(1.3)
			for i in 6: if is_instance_valid(tg): p.yaw = atan2(-(tg.global_position.x - p.global_position.x), -(tg.global_position.z - p.global_position.z)); await rec(0.45, {"attack": true})
			await rec(0.6)
		"giants":
			grown.call("stonehorn"); grown.call("emberclaw"); await put(-3, 42, 0.0); g.cam_pitch = 0.0; for q in [["thornguard", -3.5, 32.0], ["thornling", -7.0, 32.0], ["thornling", 0.5, 31.0]]: foe.call(q[0], q[1], q[2], 14)
			await rec(0.4); g.throw("stonehorn"); g.throw("emberclaw"); await rec(5.0)
		"morph":
			grown.call("bramblemaw"); await put(-3, 42, 0.0); g.cam_pitch = -0.05; for q in [["boulderling", -4.5, 33.0], ["cinderling", -1.5, 32.5], ["rimeling", -6.5, 34.0]]: foe.call(q[0], q[1], q[2], 30)
			await rec(0.5); p.set_form("bramblemaw"); await rec(1.5); await rec(1.1, {"special": true}); p.energy = 1; p.pow_t = 0; await rec(2.2, {"ultra": true})
		"powers":
			for q in [["galecrest", "ultra", 2.6], ["prismgolem", "ultra", 2.4]]: grown.call(q[0]); await put(-3, 42, 0.0, q[0]); g.cam_pitch = -0.08; foe.call("thornling", -5.0, 35.0, 60); foe.call("thornling", -1.5, 34.5, 60); await rec(0.5); p.energy = 1; p.pow_t = 0; p.ult_t = 0; await rec(q[2], {q[1]: true})
		"golem":
			g.flags.maw = true; g.flags.golem_hint = true; await put(-46, 52.4, 0.0); g.golem.wake(); await rec(3.7); g.grow.tidefin = 14; p.set_form("tidefin"); g.lock = g.golem; p.global_position.z += 3
			for i in 4: await rec(0.55, {"attack": true})
			await rec(1.0)
		"book":
			for q in [["fenna", 0], ["stonehorn", 38], ["emberclaw", 20], ["tidefin", 6], ["bramblemaw", 38], ["prismgolem", 14]]: if q[0] != "fenna": grown.call(q[0]); g.grow[q[0]] = q[1]
			await put(-2, 38, 0.0); g.pause(true); g.hud.show_book(true); for id: String in ["bramblemaw", "stonehorn", "prismgolem"]: (g.hud.book_btn[id] as Button).grab_focus(); await rec(0.9)
			g.pause(false)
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
