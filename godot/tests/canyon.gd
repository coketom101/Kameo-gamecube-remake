extends "res://tests/mechanics.gd"
## The canyon and the cave, mechanic by mechanic: godot --headless --fixed-fps 60 -s tests/canyon.gd [-- name ...]
var cw: CanyonWorld
func wait(f: Callable, n: int) -> bool:
	for i in n:
		if f.call(): return true
		p.invuln = maxf(p.invuln, 0.5); await physics_frame
	return f.call()

func gate() -> void:
	ok(g.world.region == "glade", "starts in the glade"); await put(-10, 53.5); g.flags.erase("won"); g.gate_cd = 0; p.global_position = g.world.v3(g.world.d.gate) + Vector3.UP * 0.3; await tick(20); ok(g.world.region == "glade", "the waygate sleeps until the Heartstone is back")
	g.flags["won"] = true; g.move_to("village"); await tick(5); var w: Dictionary = g.world.gates.filter(func(q: Dictionary) -> bool: return q.to == "canyon")[0]; g.gate_cd = 0; p.global_position = w.p + Vector3.UP * 0.3
	ok(await wait(func() -> bool: return g.world.region == "canyon" and g.state == "play", 400), "the village's west gate leads to the canyon"); cw = g.world as CanyonWorld; await tick(30); ok(p.is_on_floor() and p.global_position.y > -1, "Fenna stands on the canyon floor")
	g.gate_cd = 0; p.global_position = g.world.v3(g.world.d.gate) + Vector3.UP * 0.3; ok(await wait(func() -> bool: return g.world.region == "village" and g.state == "play", 400), "and back again"); g.move_to("glade"); ok(g.boss != null and g.karst == null, "the glade still has its bosses"); g.move_to("canyon"); cw = g.world as CanyonWorld; await tick(20)

func burrow() -> void:
	await clear(); await put(1.4, 25, "burrowfang"); face(Vector3(1.4, 0, 18)); p.bot = {"move": Vector3(0, 0, -1)}; await tick(120); ok(p.global_position.z > 18.8, "the stockade blocks the way (z %.1f)" % p.global_position.z)
	await put(1.4, 25, "burrowfang"); await press({"special": true}); await tick(20); ok(p.burrow > 0 and not p.model.visible, "Burrowfang goes underground"); var hp := p.hp; p.invuln = 0; p.hurt(2); ok(p.hp == hp, "nothing hurts it there")
	p.bot = {"move": Vector3(0, 0, -1)}; ok(await wait(func() -> bool: return g.flags.has("stakes"), 200), "digging under the stockade brings it down"); await press({"special": true}); await tick(5); ok(p.burrow <= 0 and p.model.visible, "it comes up again"); await tick(150); await put(1.4, 22, "burrowfang"); p.bot = {"move": Vector3(0, 0, -1)}; await tick(120); ok(p.global_position.z < 16, "the way north is open (z %.1f)" % p.global_position.z)
	var e := still("thornling", 2, 8); e.hp = 6; await put(2, 11, "burrowfang"); await press({"special": true}); await tick(12); p.global_position = e.global_position + Vector3(0.6, 0, 0); await press({"attack": true}); await tick(4); ok(not is_instance_valid(e) or e.state == "dead" or e.hp < 6, "bursting out hurts what stands above")

func plates() -> void:
	await clear(); await put(4.6, -2.2); await tick(20); ok(not g.flags.has("sungate") and cw.plates[1].on > 0.9, "one plate alone does nothing"); await put(0, 1.5); g.throw("stonehorn"); g.throw("tidefin")
	ok(await wait(func() -> bool: return g.flags.has("sungate"), 900), "two creatures from the pouch hold both plates and the gate opens"); await tick(170); await put(0, -5); p.bot = {"move": Vector3(0, 0, -1)}; await tick(200); ok(p.global_position.z < -14, "Fenna walks into the cave (z %.1f)" % p.global_position.z); ok(cw.mood(p.global_position) == "deep", "which has its own music")

func helpers() -> void:  # the same jobs, done by creatures at Fenna's side
	g.flags.erase("stakes"); g.move_to("canyon"); cw = g.world as CanyonWorld; await clear(); await put(1.4, 23); g.throw("burrowfang"); ok(await wait(func() -> bool: return g.flags.has("stakes"), 600), "a Burrowfang at her side digs out the stockade")
	for i in 2: g.flags.erase("vent%d" % i)
	g.move_to("canyon"); cw = g.world as CanyonWorld; await clear(); await put(-2.4, -44); g.throw("frostmaw"); ok(await wait(func() -> bool: return g.flags.has("vent0"), 700), "a Frostmaw at her side freezes a vent")

func frost() -> void:
	for i in 2: g.flags.erase("vent%d" % i)
	g.move_to("canyon"); cw = g.world as CanyonWorld; await clear(); await put(-2, -44, "frostmaw"); p.bot = {"move": Vector3(0.55, 0, -0.84)}; await tick(200); ok(p.global_position.distance_to(cw.vents[0].p) > 3.6 and p.global_position.z < -45, "steam blocks the tunnel (%.1f m away)" % p.global_position.distance_to(cw.vents[0].p)); await put(-1.6, -46.4, "frostmaw"); face(cw.vents[0].p)
	p.bot = {"move": Vector3.ZERO, "special_hold": true}; ok(await wait(func() -> bool: p.energy = 1; return g.flags.has("vent0"), 300), "frost breath shuts the vent"); p.bot = {"move": Vector3.ZERO}
	await put(11.5, -26, "frostmaw"); face(Vector3(20, 0, -26)); var t := 0; var low := 9.0; while p.global_position.x < 19.5 and t < 900: t += 1; p.energy = 1; p.bot = {"move": Vector3(0.9, 0, 0), "special_hold": true}; low = minf(low, p.global_position.y); await physics_frame
	ok(not g.floes.is_empty() and low > -0.35 and p.global_position.x > 19, "it freezes floes and walks over the pool (x %.1f, lowest %.2f, %d floes)" % [p.global_position.x, low, g.floes.size()])

func foes() -> void:
	await clear(); await put(0, 44); var e := still("dustscale", 0, 34) as Thornling; await tick(5); ok(e.buried and not e.model.visible, "a Dustscale waits under the sand"); var hp := e.hp; e.damage(3, Vector3.FORWARD, "stonehorn"); ok(e.hp == hp, "and can't be hit there")
	await put(0, 38); ok(await wait(func() -> bool: return e.state == "lunge", 500), "it bursts out at Fenna"); await wait(func() -> bool: return e.state == "rest", 120); await tick(3); ok(not e.buried, "then lies on the sand for a moment"); e.damage(2, Vector3.FORWARD, "stonehorn"); ok(e.hp < hp, "and can be hit")
	await clear(); await put(-6, -33); var b := still("gloomflit", -6, -37) as Thornling; await tick(60); ok(b.global_position.y - cw.height(b.global_position.x, b.global_position.z) > 0.4, "a Gloomflit flies (%.1f m up)" % (b.global_position.y - cw.height(b.global_position.x, b.global_position.z)))
	hp = b.hp; b.damage(4, Vector3.FORWARD, "stonehorn"); ok(b.hp == hp, "claws and horns go through it"); g.caught.erase("gloomflit"); b.damage(2, Vector3.FORWARD, "fenna"); await tick(30); ok(b.hp < hp, "light does not"); ok(b.state == "dazed", "it falls dazed"); await tick(60); ok(b.global_position.y - cw.height(b.global_position.x, b.global_position.z) < 0.3, "to the ground")
	for k in ["dustscale", "gloomflit"]:
		await clear(); g.caught[k] = 1; await put(-4, -33); var th := still("thornling", -4, -38); th.hp = 6; await tick(4); g.throw(k); await tick(30); ok(g.companion(k) != null, "%s can be thrown from the pouch" % k); ok(await wait(func() -> bool: return not is_instance_valid(th) or th.state == "dead" or th.hp < 6, 700), "and fights")

func karst() -> void:
	await clear(); await put(29.6, -46, "stonehorn"); var k := g.karst; ok(await wait(func() -> bool: return k.state not in ["asleep", "versus"], 900), "Karstback wakes up"); var hp := k.hp; k.damage(5, Vector3.FORWARD, "stonehorn"); ok(k.hp == hp, "its shell turns every blow")
	var seen := {}; var hurt := false; var t := 0; var start := p.max_hp
	while not k.done and t < 14000:
		t += 1; p.hp = p.max_hp; p.invuln = 1; seen[k.state] = true; var to := k.global_position - p.global_position; to.y = 0
		if k.state == "stun": face(k.global_position); p.bot = {"move": to.normalized() if to.length() > 3.0 else Vector3.ZERO, "attack": t % 30 == 0}; hurt = hurt or k.hp < hp
		elif not seen.has("stomp"): p.bot = {"move": to.normalized() if to.length() > 4.4 else Vector3.ZERO}
		else:  # stand behind the nearest pillar
			var best := Vector3.ZERO; var bd := 1e9
			for q in cw.pillars: if q.t <= 0: var s: Vector3 = q.n.position + (q.n.position - k.global_position).normalized() * 3.4; var dd := s.distance_to(p.global_position); if dd < bd: bd = dd; best = s
			var m := best - p.global_position; m.y = 0; p.bot = {"move": m.normalized() if m.length() > 0.7 else Vector3.ZERO}
		await physics_frame
	p.bot = {"move": Vector3.ZERO}; ok(seen.has("roll") and seen.has("stomp") and seen.has("shards"), "it rolls, stomps and throws shards"); ok(hurt, "a roll into a crystal pillar puts it on its back, and then it can be hurt"); ok(k.done, "it can be beaten (%d s)" % (t / 60))
	await tick(620); ok("karstback" in g.unlocked and p.max_hp == start + 2 and cw.heartstone.visible, "Fenna gains its shape, a heart and sees the Heartstone"); await put(38, -44, "karstback"); await press({"special": true}); await tick(10); ok(p.charge_t > 0 and p.model.position.length() > 0.1, "Geode Roll"); await tick(120); ok(p.charge_t <= 0 and p.model.position.length() < 0.1, "ends on its feet")
	g.state = "play"; p.set_form("fenna"); p.global_position = cw.ground(38, -44) + Vector3.UP * 0.3; ok(await wait(func() -> bool: return g.flags.has("won2"), 60), "taking the Glowdeep Heartstone finishes the canyon"); await tick(300)

func moves() -> void:
	for id in ["burrowfang", "frostmaw", "karstback"]:
		if id not in g.unlocked: g.rescue(id, true)
		g.grow[id] = 38
		for u in 2:
			await clear(); await put(-4, -33, id); var e := still("thornling", -4, -37.5); e.hp = 80; face(e.global_position); p.pow_t = 0; p.ult_t = 0; p.energy = 1; await press({"ultra" if u else "power": true}); await tick(150); ok(is_instance_valid(e) and e.hp < 80, "%s: %s does %d" % [id, Forms.POWER[id][u], 80 - e.hp if is_instance_valid(e) else 80])
		await clear(); await put(-4, -33, id); var e2 := still("thornling", -4, -35.2); e2.hp = 30; await hit(e2, 1); ok(is_instance_valid(e2) and e2.hp < 30, "%s: %s hits" % [id, Forms.S[id].atk])
		g.throw(id); p.set_form("fenna"); await tick(20); g.throw(id); await tick(30); ok(g.companion(id) != null, "%s can be thrown from the pouch" % id)

func saves() -> void:
	g.flags["stakes"] = true; g.flags["sungate"] = true; g.flags["vent0"] = true; await put(-4, -33); p.safe = p.global_position; g.save_path = "user://canyon_test.json"; g.save(); var g2: Game = load("res://main.tscn").instantiate(); g2.save_path = g.save_path; root.add_child(g2); await tick(3); g2.load_game(); await tick(5)
	var w := g2.world as CanyonWorld; ok(w != null and w.door_body == null and w.vents[0].shut and not is_instance_valid(w.palisade) and g2.player.global_position.distance_to(p.global_position) < 1.5, "a save brings Fenna back to the cave with everything as it was"); g2.queue_free(); await tick(3); g.save_path = ""
	var g3: Game = load("res://main.tscn").instantiate(); g3.save_path = ""; root.add_child(g3); await tick(3); g3.start_canyon(); await tick(5); ok(g3.world.region == "canyon" and "prismgolem" in g3.unlocked and "burrowfang" not in g3.unlocked, "the title's Sunfall Canyon button starts there"); g3.queue_free(); await tick(3)

func _initialize() -> void:
	g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await tick(5); p = g.player; p.bot = {"move": Vector3.ZERO}; g.hud.title.visible = false; g.hud.play.visible = true; g.story.show = false; g.start(true); await tick(10); var want := OS.get_cmdline_user_args()
	for id in Forms.S: if id not in ["fenna", "karstback"] and not Bonds.is_fused(id): g.rescue(id, true)
	if not want.is_empty() and "gate" not in want: g.flags["won"] = true; g.move_to("canyon"); cw = g.world as CanyonWorld; await tick(5)
	for n in ["gate", "burrow", "plates", "helpers", "frost", "foes", "karst", "moves", "saves"]:
		if want.is_empty() or n in want: print("-- " + n); await call(n); g.state = "play"
	print("CANYON %s (%d failed)" % ["PASSED" if fails == 0 else "FAILED", fails]); quit(fails)
