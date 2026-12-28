extends SceneTree
## Checks each mechanic by playing it headless: godot --headless --fixed-fps 60 -s tests/mechanics.gd [-- name ...]
var g: Game
var p: Player
var fails := 0
func ok(c: bool, m: String) -> void: print(("PASS " if c else "FAIL ") + m); if not c: fails += 1
func tick(n := 1) -> void: for i in n: await physics_frame
func put(x: float, z: float, form := "fenna", up := 0.3) -> void:
	p.global_position = g.world.ground(x, z) + Vector3.UP * up; p.velocity = Vector3.ZERO; p.bot = {"move": Vector3.ZERO}; if p.form != form: p.set_form(form)
	p.energy = 1; p.reset_physics_interpolation(); await tick(25)
func face(t: Vector3) -> void: p.yaw = atan2(-(t.x - p.global_position.x), -(t.z - p.global_position.z))
func press(o: Dictionary) -> void: o.move = o.get("move", Vector3.ZERO); p.bot = o; await physics_frame; p.bot = {"move": o.move}
func hit(e: Foe, n := 1, gap := 42) -> void: for i in n: if is_instance_valid(e) and e.state != "dead": p.invuln = 1; face(e.global_position); await press({"attack": true}); await tick(gap)
func still(kind: String, x: float, z: float) -> Foe:  # a fresh foe that stays put
	g.spawn_foe(kind, g.world.ground(x, z)); var e: Foe = g.enemies[-1]; e.home = e.position; return e
func clear() -> void:
	for e in g.enemies.duplicate(): if e is Thornling: g.enemies.erase(e); e.queue_free()
	for c in g.out.duplicate(): g.recall(c)
	for b in g.bugs: if is_instance_valid(b): b.queue_free()
	g.bugs.clear(); g.respawn.clear(); g.lock = null; await tick(3)

func elements() -> void:
	for q in [["boulderling", "fenna", "stonehorn"], ["cinderling", "emberclaw", "tidefin"], ["rimeling", "tidefin", "emberclaw"], ["boulderling", "emberclaw", "clingtail"]]:
		await clear(); await put(-2, 36, q[1]); g.caught[q[0]] = 1; var e := still(q[0], -2, 34); await tick(10); var hp := e.hp; await hit(e, 3)
		ok(e.hp == hp and e.shelled(), "%s: %s bounces off its shell" % [q[0], q[1]])
		p.set_form(q[2]); await tick(10)
		if is_instance_valid(e): p.global_position = e.global_position + Vector3(0, 0.1, 1.9)
		await hit(e, 1); ok(not is_instance_valid(e) or e.hp < hp, "%s: %s gets through" % [q[0], q[2]])
		if is_instance_valid(e) and e.state != "dead" and q[2] == "stonehorn": var h2 := e.hp; p.set_form("fenna"); await tick(5); await hit(e, 2); ok(not is_instance_valid(e) or e.hp < h2, "with the shell broken a bolt hurts it too")
	g.caught.clear()

func pouch() -> void:
	await clear(); await put(-2, 38); var e := still("cinderling", -2, 30); var r := still("rimeling", 1, 30); await tick(5); g.caught["cinderling"] = 1; g.caught["rimeling"] = 1
	Input.action_press("pouch"); await tick(3); Input.action_release("pouch"); await tick(40)
	ok(g.out.size() == 2, "a tap on Pouch throws two creatures"); var ids := g.out.map(func(c: Companion) -> String: return c.id); ok(ids.any(func(i: String) -> bool: return Elements.through(Elements.of(i), ["water"])) and ids.filter(func(i: String) -> bool: return Elements.of(i) == "prism").size() < 2, "one that beats fire is among them: %s" % [ids])
	p.bot = {"move": Vector3.ZERO}; for i in 900: p.invuln = 1; await physics_frame; if not is_instance_valid(e) and not is_instance_valid(r): break
	ok(not is_instance_valid(e) and not is_instance_valid(r), "the two of them beat a Cinderling and a Rimeling on their own"); await tick(60)
	var c0: Companion = g.out[0]; p.bot = {"move": Vector3(0, 0, 1)}; await tick(150); p.bot = {"move": Vector3.ZERO}; await tick(60); ok(c0.global_position.distance_to(p.global_position) < 5, "they follow Fenna (%.1f m)" % c0.global_position.distance_to(p.global_position))
	Input.action_press("pouch"); await tick(3); Input.action_release("pouch"); await tick(5); ok(g.out.is_empty(), "another tap calls them back")
	Input.action_press("pouch"); await tick(2); Input.action_press("form1"); await tick(2); Input.action_release("form1"); await tick(2); Input.action_release("pouch"); await tick(30); ok(g.out.size() == 1 and g.out[0].id == "stonehorn", "holding Pouch and pressing a creature key throws that one")
	Input.action_press("form1"); await tick(2); Input.action_release("form1"); await tick(4); ok(p.form == "stonehorn" and g.out.is_empty(), "becoming a creature that is out takes it back"); g.caught.clear()

func growing() -> void:
	await clear(); await put(-2, 36); g.grow.clear(); for i in 3: g.spawn_bug(p.global_position + Vector3(0, 1, 0)); await tick(5)
	ok(g.trail() == 3, "Fenna gathers glow"); p.set_form("emberclaw"); await tick(150); ok(g.grow.get("emberclaw", 0) == 3, "a creature eats it when she changes")
	g.spawn_bug(g.world.ground(-2, 32.5) + Vector3.UP * 1.2); await tick(3); await press({"attack": true}); await tick(90); ok(g.grow.emberclaw == 4, "a creature leaps at glow to eat it (%d)" % g.grow.emberclaw)
	g.spawn_bug(p.global_position + Vector3.UP); await tick(60); ok(g.stage("emberclaw") == 1 and p.model.stage == 1 and p.model.scale.x > Forms.s("emberclaw").scale * 1.1, "five make it evolve"); g.grow.emberclaw = 13; g.feed("emberclaw", p); ok(p.model.stage == 2, "fourteen reach the third shape"); g.grow.emberclaw = 29; g.feed("emberclaw", p); await tick(5); ok(g.stage("emberclaw") == 3 and p.model.scale.x > 2.2 and p.size() == 2.5, "thirty make it fully grown, two and a half times the size")
	await clear(); p.set_form("fenna"); var e := still("thornling", -2, 33); g.caught["thornling"] = 1; await tick(4); await hit(e, 7); ok(g.bugs.size() == 2, "a beaten foe drops glow (%d)" % g.bugs.size())
	g.throw("stonehorn"); await tick(240); ok(g.grow.get("stonehorn", 0) >= 1, "a companion finds glow and eats it"); g.caught.clear()

func catching() -> void:
	await clear(); await put(-2, 38); var e := still("thornling", -2, 33); await tick(4); await hit(e, 4); if is_instance_valid(e) and e.state != "dazed": await hit(e, 1)
	ok(is_instance_valid(e) and e.state == "dazed" and g.can_catch() == e, "a worn-down foe is dazed"); g.try_catch(); ok(g.state == "aim", "the lantern takes hold"); await tick(70); ok(g.state == "vortex" and g.hud.vortex.visible, "the tunnel opens")
	for i in 800:
		if g.state != "vortex": break
		p.bot = {"move": Vector3.ZERO, "steer": (-g.hud.vortex.pos * 4).limit_length(1)}; await physics_frame
	ok(g.state == "card" and g.caught.has("thornling"), "steering into the heart catches it"); g.close_card(); ok(g.state == "play", "the card closes"); p.bot = {"move": Vector3.ZERO}
	Input.action_press("pouch"); await tick(2); Input.action_press("form0"); await tick(2); Input.action_release("form0"); Input.action_release("pouch"); await tick(30); ok(g.out.size() == 1 and g.out[0].id == "thornling", "the caught Thornling can be thrown")
	await clear(); e = still("rimeling", -2, 33); await tick(3); e.hp = 1; e.state = "dazed"; (e as Thornling).daze_t = 6; g.try_catch(); await tick(70)
	for i in 800:
		if g.state != "vortex": break
		p.bot = {"move": Vector3.ZERO, "steer": g.hud.vortex.pos.normalized()}; await physics_frame
	ok(g.state == "play" and not g.caught.has("rimeling") and is_instance_valid(e) and e.state != "dazed", "steering away lets it break free"); p.bot = {"move": Vector3.ZERO}

func locking() -> void:
	await clear(); await put(-2, 38); var e := still("thornling", 3, 33); await tick(3); Input.action_press("lock"); await tick(3); Input.action_release("lock"); ok(g.lock == e, "Lock picks the foe in view")
	p.bot = {"move": Vector3(1, 0, 0)}; await tick(30); p.invuln = 1; var d := e.global_position - p.global_position; ok(absf(angle_difference(p.yaw, atan2(-d.x, -d.z))) < 0.25, "Fenna keeps facing it while she circles"); e.state = "dead"; await tick(3); ok(g.lock == null, "the lock lets go when it falls")

func wind() -> void:
	await clear(); var w: Array = GladeWorld.WINDS[0]; await put(w[0], w[1]); await press({"jump": true, "hold": true}); p.bot = {"move": Vector3.ZERO, "hold": true}; var top := 0.0
	for i in 200: await physics_frame; top = maxf(top, p.global_position.y)
	ok(top > 11, "rising wind lifts the gliding Fenna to %.1f m" % top); p.bot = {"move": Vector3(0, 0, -1), "hold": true}; for i in 400: await physics_frame; if p.is_on_floor(): break
	ok(p.global_position.y > 5.5, "and she can glide on to the plateau (y %.1f)" % p.global_position.y)

func climbing() -> void:
	await clear(); var best := 0.0
	for x: float in [-8.0, 6.0, -14.0]:
		await put(x, -26, "clingtail"); p.bot = {"move": Vector3(0, 0, -1)}; var clung := false
		for i in 420: await physics_frame; clung = clung or p.wall_n != Vector3.ZERO; if clung and p.wall_n == Vector3.ZERO and p.is_on_floor() and p.global_position.y > 5: break
		best = maxf(best, p.global_position.y); print("   from x %.0f: clung %s, y %.1f" % [x, clung, p.global_position.y])
		ok(clung and p.global_position.y > 5.5, "Clingtail runs up the cliff at x %.0f" % x)
	await put(6, -26, "clingtail"); p.bot = {"move": Vector3(0, 0, -1)}; for i in 200: await physics_frame; if p.wall_n != Vector3.ZERO and p.global_position.y > 3: break
	await press({"jump": true, "move": Vector3(0, 0, -1)}); p.bot = {"move": Vector3.ZERO}; await tick(5); ok(p.wall_n == Vector3.ZERO and p.velocity.z > 0, "it can leap off")

func flying() -> void:
	await clear(); await put(-2, 36, "galecrest"); var y := p.global_position.y; var top := 0.0; await press({"jump": true, "hold": true})
	for i in 5: await tick(18); await press({"jump": true, "hold": true})
	for i in 40: await physics_frame; top = maxf(top, p.global_position.y - y)
	ok(top > 6, "Galecrest beats its wings up to %.1f m" % top); p.bot = {"move": Vector3.ZERO, "hold": true}; await tick(60); ok(p.gliding, "and glides down")
	await put(-2, 36, "galecrest"); y = p.global_position.y; await press({"special": true}); top = 0; for i in 60: await physics_frame; top = maxf(top, p.global_position.y - y)
	ok(top > 4, "Soar throws it %.1f m up" % top)

func bombing() -> void:
	await clear(); await put(-2, 38, "magmaback"); var e := still("cinderling", -2, 34); g.caught["cinderling"] = 1; await tick(3); e.state = "rest"; (e as Thornling).t = 9; face(e.global_position); await press({"special": true}); ok(g.bomb != null, "Magmaback lays a bomb"); await tick(110)
	ok(g.bomb == null and (not is_instance_valid(e) or e.hp < 6), "the blast hurts a foe right through its shell"); g.caught.clear()
	if g.world.cracked: await put(-33.5, -39.5, "magmaback"); face(Vector3(-33.5, 0, -46)); await tick(2); await press({"special": true}); await tick(120); ok(g.world.cracked == null, "and breaks the cracked wall")

func light() -> void:
	await clear(); var q: Array = GladeWorld.GLOOM; await put(q[0] + 9.5, q[1] + 6); for i in 260: var d := Vector3(q[0] - p.global_position.x, 0, q[1] - p.global_position.z); p.bot = {"move": d.normalized()}; await physics_frame
	ok(not g.flags.has("gloom"), "the gloom turns Fenna back"); p.bot = {"move": Vector3.ZERO}; await put(q[0] + 9.5, q[1] + 6); g.throw("lumisprite"); await tick(90)
	for i in 500: var d := Vector3(q[0] - p.global_position.x, 0, q[1] - p.global_position.z); p.bot = {"move": d.limit_length(1), "jump": p.is_on_wall() and p.is_on_floor(), "hold": true}; await physics_frame; if g.flags.has("gloom"): break
	ok(g.flags.has("gloom"), "with Lumisprite beside her she reaches the Moonseed")
	var e := still("thornling", q[0] + 3, q[1] + 2); await tick(30); g.flare(e.global_position + Vector3.UP); ok(e.state == "hurt" and (e as Thornling).t > 2, "Flare stuns foes")

func boss() -> void:
	await clear(); var b := g.boss; p.max_hp = 8; p.hp = 8; await put(b.position.x, b.position.z + 12); p.bot = {"move": Vector3(0, 0, -1)}
	for i in 200: await physics_frame; if g.state == "versus": break
	ok(g.state == "versus" and g.hud.duel.visible, "walking up starts the face-off"); p.bot = {"move": Vector3.ZERO}; await tick(240); ok(g.state == "play" and b.state == "fight", "then the fight starts")
	var hurt := false; p.invuln = 0; for i in 900: await physics_frame; if p.hp < 8: hurt = true; break
	ok(hurt, "standing still gets Fenna hit"); var h0: MawHead = b.heads[1]; var was := h0.hp; g.lock = h0; await hit(h0, 3); ok(h0.hp == was, "bolts bounce off a head")
	for h: MawHead in b.heads.duplicate():
		var form: String = {"maw_stone": "stonehorn", "maw_fire": "tidefin", "maw_frost": "emberclaw"}[h.kind]; var guard := 0
		while is_instance_valid(h) and h.state != "dead" and guard < 5400:
			guard += 1; p.invuln = 1; p.hp = 8
			if p.form != form: p.set_form(form)
			var d := h.global_position - p.global_position; d.y = 0; var o := {"move": Vector3.ZERO}; g.lock = h
			if form == "tidefin": o.attack = guard % 30 == 0; var bd := b.position - p.global_position; bd.y = 0; o.move = bd.normalized() * (0.6 if bd.length() > 9 else (-0.6 if bd.length() < 6 else 0.0))
			elif h.state == "stuck": o.move = d.normalized() if d.length() > 1.6 else Vector3.ZERO; o.attack = d.length() < 2.6 and guard % 12 == 0
			else: var bd := b.position - p.global_position; bd.y = 0; o.move = bd.normalized() * (0.6 if bd.length() > 7 else (-0.6 if bd.length() < 5 else 0.0))
			p.bot = o; await physics_frame
		ok(not is_instance_valid(h) or h.state == "dead", "%s beats the %s in %.0f s" % [form, Elements.FOES[h.kind].title if is_instance_valid(h) else "head", guard / 60.0])
	p.bot = {"move": Vector3.ZERO}; ok(g.flags.has("maw") and b.state == "done", "with three heads down the boss is beaten"); await tick(200); ok(b.heads.is_empty() and is_instance_valid(b.body), "and it withers")

## Levels come from glow eaten; Fenna's come from glimmer motes.
func levels() -> void:
	await clear(); await put(-2, 36, "stonehorn"); g.grow.clear(); var seen: Array[int] = []
	for i in 40: g.feed("stonehorn", p); if g.level("stonehorn") not in seen: seen.append(g.level("stonehorn"))
	ok(seen.size() == 10 and seen[-1] == 10, "a creature climbs through ten levels: %s" % [seen]); ok(g.grow.stonehorn == 38, "and stops at the top"); await tick(10); ok(p.shape.height > 1.7 and p.shape.radius <= 0.95, "its body grew but still fits through the glade (%.2f m wide)" % (p.shape.radius * 2))
	var was := g.got.duplicate(); g.got.assign(range(7)); ok(g.level("fenna") == 4, "seven motes make Fenna level 4"); g.got.assign(was); g.grow.clear()

func powers() -> void:
	var was := g.got.duplicate()
	var only: Array = Array(OS.get_cmdline_user_args()).filter(func(a: String) -> bool: return Forms.S.has(a))
	for id: String in Forms.S:
		if not only.is_empty() and id not in only: continue
		for ultra in [false, true]:
			await clear(); g.grow[id] = 0; g.got.clear(); await put(-2, 38, id); if not ultra and not Bonds.is_fused(id): await press({"power": true}); ok(p.energy > 0.95, "%s: no power at level 1" % id)
			g.grow[id] = 38; g.got.assign(range(24)); await put(-2, 38, id); p.pow_t = 0; p.ult_t = 0; var foes: Array = []; for x: float in [-3.4, -0.8]: var e := still("thornling", x, 35.2); e.hp = 60; e.set_physics_process(false); foes.append(e)
			await tick(3); face(foes[0].global_position); p.energy = 1; await press({"ultra" if ultra else "power": true}); ok(p.energy < (0.2 if ultra else 0.8), "%s spends energy on %s" % [id, Forms.POWER[id][1 if ultra else 0]])
			for i in 330: p.invuln = 1; await physics_frame
			var lost := 0; for e in foes: lost += 60 - (e.hp if is_instance_valid(e) else 0)
			ok(lost > (6 if ultra else 1), "%s: %s does %d damage" % [id, Forms.POWER[id][1 if ultra else 0], lost])
	g.got.assign(was); g.grow.clear(); p.set_form("fenna")

func combo() -> void:
	await clear(); await put(-2, 38); var e := still("thornling", -2, 33); e.hp = 60; e.set_physics_process(false); await tick(3); var most := 0; var clips := {}
	for i in 3:
		face(e.global_position); await press({"attack": true}); for k in 26: await physics_frame; most = maxi(most, g.bolts.size()); clips[p.model.anim.assigned_animation.trim_suffix("_2")] = true
	ok(clips.has("attack") and clips.has("attack2") and clips.has("attack3"), "three blows run together, each with its own swing: %s" % [clips.keys()]); ok(most >= 3, "the third throws three bolts at once (%d)" % most)

func guard() -> void:
	await clear(); await put(-2, 38); var e: Thornling = still("thornguard", -2, 33); await tick(5); e.yaw = PI; var hp := e.hp; face(e.global_position); await hit(e, 2); ok(e.hp == hp and e.guard < 4, "a Thornguard's shield stops blows from the front (%d left)" % e.guard)
	var front := -Vector3(-sin(e.yaw), 0, -cos(e.yaw)); for i in 4: if e.guard > 0: e.state = "chase"; front = -Vector3(-sin(e.yaw), 0, -cos(e.yaw)); e.damage(1, front, "fenna")
	ok(e.guard == 0 and e.state == "hurt", "enough blows break it and it reels"); e.state = "chase"; e.damage(1, front, "fenna"); ok(e.hp < hp, "and then blows from the front hurt it")
	await clear(); await put(-2, 38); e = still("thornguard", -2, 33); await tick(5); hp = e.hp; e.damage(2, Vector3(-sin(e.yaw), 0, -cos(e.yaw)), "fenna"); ok(e.hp < hp, "a blow from behind gets past the shield")

## The glade's second boss sleeps until the first is beaten.
func golem() -> void:
	await clear(); var b := g.golem; g.flags.erase("maw"); g.flags.erase("golem"); await put(b.home.x + 7, b.home.z); await tick(60); ok(b.state == "asleep" and g.state == "play", "the Prism Golem sleeps while the Bramblemaw rules")
	g.flags.maw = true; p.max_hp = 60; p.hp = 60; g.grow.stonehorn = 14; g.grow.emberclaw = 14; g.grow.tidefin = 14; await tick(10); ok(g.state == "versus" and g.hud.duel.visible, "then it wakes with a face-off"); await tick(225); ok(g.state == "play" and g.foe_boss == b, "the fight begins"); await tick(60); ok(g.tune == "boss", "with the boss music")
	var hp := b.hp; b.damage(5, Vector3.FORWARD, "charge" if b.shell != "stone" else "fire"); ok(b.hp == hp, "the wrong element bounces off its crystals"); var time := 0; var shells := {}; var took := p.hp
	while is_instance_valid(b) and b.state != "dead" and time < 60 * 100:
		time += 1; shells[b.shell] = true; var want: String = {"fire": "tidefin", "water": "emberclaw", "stone": "stonehorn"}[b.shell]; if b.state == "stun": want = p.form
		if p.form != want and p.dodge_t <= 0: p.set_form(want)
		p.hp = maxi(p.hp, 20); var d := b.global_position - p.global_position; d.y = 0; var near_ := 6.0 if want == "tidefin" else 2.8; p.bot = {"move": d.normalized() if d.length() > near_ else Vector3.ZERO, "attack": time % 40 == 0 and d.length() < near_ + 2}; await physics_frame
	p.bot = {"move": Vector3.ZERO}; ok(g.flags.has("golem"), "the right elements beat it in %.0f s (%d shells seen, %d hits taken)" % [time / 60.0, shells.size(), took - p.hp]); await tick(420); ok("prismgolem" in g.unlocked, "and Fenna can become it"); g.grow.clear(); if g.state != "play": g.state = "play"

func bossforms() -> void:
	for id: String in ["bramblemaw", "prismgolem"]:
		if id not in g.unlocked: g.rescue(id, true)
		g.grow[id] = 5; await clear(); await put(-2, 38, id); ok(p.form == id, "Fenna becomes the %s" % Elements.title(id))
		for q in [["boulderling", "stone"], ["cinderling", "fire"], ["rimeling", "ice"]]: var e := still(q[0], -2, 35.6); e.set_physics_process(false); await tick(4); var hp := e.hp; await hit(e, 2); ok(not is_instance_valid(e) or e.hp < hp, "%s gets through %s shells" % [id, q[1]]); await clear(); await put(-2, 38, id)
		var e2 := still("thornling", -2, 33.5); e2.hp = 40; e2.set_physics_process(false); await tick(3); face(e2.global_position); await press({"special": true}); await tick(110); ok(e2.hp < 40, "%s: %s hits (%d damage)" % [id, p.S().spc, 40 - e2.hp])
		await clear(); await put(-2, 38); g.throw(id); await tick(40); ok(g.out.size() == 1 and g.out[0].id == id, "and can throw it from the pouch"); g.caught["thornling"] = 1; var e3 := still("thornling", -2, 32); for i in 900: p.invuln = 1; await physics_frame; if not is_instance_valid(e3): break
		ok(not is_instance_valid(e3), "where it fights by itself")
	g.grow.clear(); await clear()

func music() -> void:
	await clear(); await put(-2, 38); await tick(400); var calm := g.tune; ok(calm in ["glade", "quiet"], "calm music in the open (%s)" % calm); ok(g.tunes[calm].playing and g.tunes[calm].volume_db > -20, "and it can be heard"); ok(g.tunes.values().all(func(a: AudioStreamPlayer) -> bool: return a.stream.loop), "every tune loops")
	still("thornling", -2, 33); var t := 0; while g.tune != "battle" and t < 200: p.invuln = 1; t += 1; await physics_frame
	ok(g.tune == "battle", "a fight changes the music"); await clear(); await tick(420); ok(g.tune == calm and g.tunes.battle.volume_db < -50, "and it calms down after")

func book() -> void:
	await clear(); await put(-2, 38); g.pause(true); g.hud.show_book(true); await tick(3); ok(g.hud.book.visible, "the creature book opens")
	for id: String in g.hud.book_btn: g.hud._book_pick(id); await process_frame; ok(g.hud.book_l.name.text == ("?" if id != "fenna" and id not in g.unlocked else Elements.rank(id, g.stage(id))), "%s has a page" % id)
	g.pause(false); await tick(2); ok(not g.hud.book.visible and g.state == "play", "and closes with the pause menu"); g.hud.show_credits(true); ok(g.hud.cred.visible, "the credits open"); g.hud.show_credits(false)

func saving() -> void:
	g.caught = {"thornling": 1}; g.grow = {"emberclaw": 6}; g.flags["maw"] = true; for i in 2: g.spawn_bug(Vector3.ZERO).state = "trail"
	g.save_path = "user://mech_test.json"; g.save(); var g2: Game = load("res://main.tscn").instantiate(); g2.save_path = g.save_path; root.add_child(g2); await tick(3); g2.load_game()
	ok(g2.caught.has("thornling") and g2.stage("emberclaw") == 1 and g2.boss.state == "done" and g2.trail() == 2 and "magmaback" in g2.unlocked, "caught creatures, growth, glow and the boss survive a save"); g2.queue_free(); await tick(2)

func tap(t: TouchPad, at_: Vector2, hold: int) -> void:
	var e := InputEventScreenTouch.new(); e.index = 3; e.position = at_; e.pressed = true; t._input(e); await tick(hold)
	e = InputEventScreenTouch.new(); e.index = 3; e.position = at_; t._input(e); await tick(3)
func at(t: TouchPad, n: String) -> Vector2:
	for b in t.buttons(): if b[0] == n: return b[1]
	return Vector2.INF

func touch() -> void:
	await clear(); await put(-2, 36); var t := TouchPad.new(); g.hud.play.add_child(t); t.setup(g, g.hud); g.hud.touch = t; g.touch_ui = true; await tick(3); t.size = Vector2(1280, 720); g.hud.disc.size = Vector2(1280, 720); for i in 4: g.hud.slots[i] = Vector2(1156, 104) + [Vector2(0, 52), Vector2(-60, 0), Vector2(0, -52), Vector2(60, 0)][i]
	g.page = 0; await tap(t, g.hud.slots[2], 4); ok(p.form == "emberclaw", "tapping a portrait changes form"); await tap(t, g.hud.slots[0], 4); await tap(t, g.hud.slots[3], 40); ok(p.form == "fenna" and g.companion("tidefin") != null, "holding a portrait throws that creature")
	await tick(30); await tap(t, at(t, "pouch"), 5); ok(g.out.is_empty(), "the Recall button works"); var e2 := still("thornling", -2, 33); await tick(4); await tap(t, at(t, "lock"), 4); ok(g.lock == e2, "the Lock button works")
	ok(at(t, "catch") == Vector2.INF, "no Catch button until something is dazed"); e2.state = "dazed"; (e2 as Thornling).daze_t = 6; e2.hp = 1; await tap(t, at(t, "catch"), 4); ok(g.state == "aim", "the Catch button appears and works"); g.state = "play"; var pg := g.page; await tap(t, Vector2(1156, 104), 3); ok(g.page != pg, "tapping the middle turns the page")
	e2.state = "dazed"; g.grow.stonehorn = 38; p.set_form("stonehorn"); await tick(3); ok(at(t, "power") != Vector2.INF and at(t, "ultra") != Vector2.INF and at(t, "catch") != Vector2.INF, "Power and Ultra buttons appear once learned")
	p.energy = 1; p.bot = {}; await tap(t, at(t, "power"), 3); p.bot = {"move": Vector3.ZERO}; ok(p.energy < 0.8, "the Power button works"); var clash := ""
	for a in t.buttons():
		for sl in g.hud.slots: if a[1].distance_to(sl) < a[2] + 30: clash += "%s/portrait " % a[0]
		for b in t.buttons(): if a[0] < b[0] and a[1].distance_to(b[1]) < a[2] + b[2]: clash += "%s/%s " % [a[0], b[0]]
	ok(clash == "", "no buttons overlap " + clash)
	g.touch_ui = false; t.queue_free(); g.hud.touch = null

func _initialize() -> void:
	g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await tick(5); p = g.player; p.bot = {"move": Vector3.ZERO}; g.hud.title.visible = false; g.hud.play.visible = true; g.story.show = false; g.start(true); await tick(10)
	for id in Forms.S: if id != "fenna" and not Bonds.is_fused(id): g.rescue(id, true)
	g.page = 0; var want := OS.get_cmdline_user_args()
	for n in ["elements", "pouch", "growing", "catching", "locking", "wind", "climbing", "flying", "bombing", "light", "boss", "levels", "powers", "combo", "guard", "golem", "bossforms", "music", "book", "saving", "touch"]:
		if want.is_empty() or n in want: print("-- " + n); await call(n); g.state = "play"
	print("MECHANICS %s (%d failed)" % ["PASSED" if fails == 0 else "FAILED", fails]); quit(fails)
