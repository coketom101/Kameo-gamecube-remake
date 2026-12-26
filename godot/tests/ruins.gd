extends "res://tests/mechanics.gd"
## Moonfall Ruins, mechanic by mechanic: godot --headless --fixed-fps 60 -s tests/ruins.gd [-- name ...]
var rw: RuinsWorld
func wait(f: Callable, n: int) -> bool:
	for i in n:
		if f.call(): return true
		p.invuln = maxf(p.invuln, 0.5); await physics_frame
	return f.call()
func fresh(drop: Array) -> void:  # the ruins again, with some of the puzzles unsolved
	for f: String in drop: g.flags.erase(f)
	g.move_to("ruins"); rw = g.world as RuinsWorld; g.state = "play"; await clear()
func enter(q: Dictionary) -> void: g.gate_cd = 0; p.global_position = q.p + Vector3.UP * 0.3; p.velocity = Vector3.ZERO; p.bot = {"move": Vector3.ZERO}

func gate() -> void:
	g.flags["won"] = true; g.move_to("canyon"); await clear(); g.flags.erase("won2"); g.world.gates_awake(g.flags); var q: Dictionary = g.world.gates.filter(func(o: Dictionary) -> bool: return o.to == "ruins")[0]
	enter(q); await tick(20); ok(g.world.region == "canyon", "the second waygate sleeps until Karstback's Heartstone is found"); g.flags["won2"] = true; g.world.gates_awake(g.flags); enter(q)
	ok(await wait(func() -> bool: return g.world.region == "ruins" and g.state == "play", 400), "then it leads to the ruins"); rw = g.world as RuinsWorld; await tick(40); ok(p.is_on_floor() and g.dusk != null and g.karst == null, "Fenna stands in the ruins, where the Duskwarden waits"); ok(rw.mood(p.global_position) == "ruins", "which have their own music")
	enter(g.world.gates[0]); ok(await wait(func() -> bool: return g.world.region == "canyon" and g.state == "play", 400), "and the gate leads back"); await tick(40); var c: Dictionary = g.world.gates.filter(func(o: Dictionary) -> bool: return o.to == "ruins")[0]
	ok(p.is_on_floor() and p.global_position.distance_to(c.p) < 6, "to the same waygate in the hall (%.1f m from it)" % p.global_position.distance_to(c.p)); await fresh([])

func roots() -> void:
	await fresh(["grown"]); await put(0, 11.6); p.bot = {"move": Vector3(0, 0, -1)}; await tick(120); ok(p.global_position.z > 9.2, "bars close the way into the city (z %.1f)" % p.global_position.z)
	await put(1.2, 17.0, "thornroot"); await press({"special": true}); await tick(20); ok(g.flags.has("grown"), "Grow wakes the seed bed"); await tick(200); await put(0, 11.6); p.bot = {"move": Vector3(0, 0, -1)}; await tick(150); ok(p.global_position.z < 6, "the roots lift the gate and Fenna walks through (z %.1f)" % p.global_position.z)
	await put(0, 34, "thornroot"); var y := p.global_position.y; await press({"special": true}); await tick(120); ok(p.is_on_floor() and p.global_position.y > y + 3.0, "elsewhere Grow raises a pillar under its feet (%.1f m)" % (p.global_position.y - y)); await tick(900); ok(p.global_position.y < y + 0.5, "which sinks back after a while")

func rods() -> void:
	await fresh(["storm"]); await put(0, -20); p.bot = {"move": Vector3(0, 0, -1)}; await tick(100); ok(p.global_position.z > -22.4, "the storm gate is shut (z %.1f)" % p.global_position.z)
	await put(3.8, 7, "stormtail"); face(rw.rods[2].p); await press({"special": true}); ok(not p.zip.is_empty(), "Spark Dash goes for a rod"); await tick(50); ok(rw.charged() == 1 and p.is_on_floor() and p.global_position.y > rw.rods[2].p.y + 4, "Stormtail stands on top and the rod is charged")
	await tick(int(RuinsWorld.ROD_TIME * 60)); ok(rw.charged() == 0 and not g.flags.has("storm"), "a rod loses its charge again")
	await put(3.8, 7, "stormtail")
	for i: int in [2, 0, 1]:
		p.energy = 1; face(rw.rods[i].p); await press({"special": true}); await tick(45)
	ok(g.flags.has("storm"), "leaping across all three opens the gate (%d charged)" % rw.charged()); await tick(120); await put(0, -20); p.bot = {"move": Vector3(0, 0, -1)}; await tick(120); ok(p.global_position.z < -25, "and Fenna walks through (z %.1f)" % p.global_position.z)

func helpers() -> void:  # the same jobs, done by creatures at Fenna's side
	await fresh(["grown", "storm"]); await put(0, 17); g.throw("thornroot"); ok(await wait(func() -> bool: return g.flags.has("grown"), 600), "a Thornroot at her side wakes the seed bed")
	await tick(200); await put(0, -4); g.throw("stormtail"); ok(await wait(func() -> bool: return g.flags.has("storm"), 900), "a Stormtail at her side charges the three rods")

func foes() -> void:
	await clear(); await put(0, 38); var e := still("stillstone", 0, 26) as Thornling; g.cam_yaw = 0; await tick(30); e.state = "chase"; var at := e.global_position; await tick(90); ok(e.frozen and e.global_position.distance_to(at) < 0.1, "a Stillstone stands still while it is seen")
	g.cam_yaw = PI; p.yaw = PI; await tick(30); at = e.global_position; ok(await wait(func() -> bool: g.cam_yaw = PI; return e.global_position.distance_to(at) > 1.5, 300), "and creeps up when it is not"); g.cam_yaw = 0; p.yaw = 0; await tick(50)
	var hp := e.hp; e.damage(2, Vector3.FORWARD, "emberclaw"); ok(e.hp == hp, "claws bounce off"); e.damage(4, Vector3.FORWARD, "stonehorn"); ok(e.hp < hp or not e.shelled(), "stone breaks it")
	await clear(); await put(0, 34, "emberclaw"); var v := still("voltick", 0, 32.4) as Thornling; g.caught.erase("voltick"); await tick(3); v.bob = 0.2; v.state = "rest"; v.t = 9; p.invuln = 0; p.hp = p.max_hp; hp = v.hp; var mine := p.hp; v.damage(2, Vector3.FORWARD, "emberclaw"); ok(v.hp == hp and p.hp < mine, "a charged Voltick shocks whoever claws it")
	v.bob = 3.6; v.damage(2, Vector3.FORWARD, "emberclaw"); ok(v.hp < hp, "between charges it can be hit"); await tick(40)
	await clear(); v = still("voltick", 0, 30) as Thornling; await tick(3); v.bob = 0.2; hp = v.hp; v.damage(2, Vector3.FORWARD, "fenna"); ok(v.hp < hp, "bolts hurt it at any time")
	for k in ["stillstone", "voltick"]:
		await clear(); g.caught[k] = 1; await put(0, 36); var th := still("thornling", 0, 31); th.hp = 6; await tick(4); g.throw(k); await tick(30); ok(g.companion(k) != null, "%s can be thrown from the pouch" % k); ok(await wait(func() -> bool: return not is_instance_valid(th) or th.state == "dead" or th.hp < 6, 700), "and fights")

func dusk() -> void:
	g.flags["storm"] = true; await fresh(["dusk", "won3"]); await put(0, -37.5); var k := g.dusk; ok(await wait(func() -> bool: return k.state not in ["asleep", "versus"], 900), "the Duskwarden wakes up"); var hp := k.hp; k.damage(5, Vector3.FORWARD, "stonehorn"); ok(k.hp == hp and k.shade, "every blow goes through the shade")
	await put(-9, -40.6, "emberclaw"); face(rw.braziers[0].p); p.bot = {"move": Vector3.ZERO, "special_hold": true}; ok(await wait(func() -> bool: p.energy = 1; return rw.lit() == 1, 200), "Emberclaw's breath lights a brazier"); await tick(10); ok(k.shade, "one is not enough"); p.bot = {"move": Vector3.ZERO}
	await put(0, -44, "fenna"); g.throw("emberclaw"); ok(await wait(func() -> bool: return rw.lit() >= 2, 900), "a fire creature from the pouch lights them too"); for c in g.out.duplicate(): g.recall(c)
	var seen := {}; var t := 0; var start := p.max_hp; var solid := 0; var was := true; var out := false; p.set_form("stonehorn"); p.energy = 1
	while not k.done and t < 16000:
		t += 1; p.hp = p.max_hp; p.invuln = 1; seen[k.state] = true; var to := k.global_position - p.global_position; to.y = 0; if was and not k.shade: solid += 1
		if not was and k.shade: out = rw.lit() == 0
		was = k.shade; if k.shade and rw.lit() < 3 and t % 500 == 0: for b: Dictionary in rw.braziers.slice(0, 3): g.strike(b.p + Vector3.UP * 1.2, 0.5, 1, Vector3.ZERO, "emberclaw")
		if not k.shade: face(k.global_position); p.bot = {"move": to.normalized() if to.length() > 3.0 else Vector3.ZERO, "attack": t % 40 == 0}
		else: p.bot = {"move": to.normalized() if to.length() > 5 else Vector3.ZERO}
		if g.state != "play" and k.state != "dead": break
		await physics_frame
	p.bot = {"move": Vector3.ZERO}; ok(seen.has("sweep") and seen.has("blink") and seen.has("orbs"), "it sweeps, vanishes and throws orbs: %s" % [seen.keys()]); ok(solid > 1 and out, "it blows the fires out and has to be lit again (%d times solid)" % solid); ok(k.done, "it can be beaten (%d s)" % (t / 60))
	await tick(620); ok("duskwarden" in g.unlocked and p.max_hp == start + 2 and rw.heartstone.visible, "Fenna gains its shape, a heart and sees the Heartstone")
	g.state = "play"; p.set_form("fenna"); p.global_position = rw.ground(0, -44.5) + Vector3.UP * 0.3; ok(await wait(func() -> bool: return g.flags.has("won3"), 60), "taking the Moonfall Heartstone finishes the ruins"); await tick(300)

func moves() -> void:
	for id in ["thornroot", "stormtail", "duskwarden"]:
		if id not in g.unlocked: g.rescue(id, true)
		g.grow[id] = 38
		for u in 2:
			await clear(); await put(0, 36, id); var e := still("thornling", 0, 31.5); e.hp = 80; face(e.global_position); p.pow_t = 0; p.ult_t = 0; p.energy = 1; await press({"ultra" if u else "power": true}); await tick(150); ok(is_instance_valid(e) and e.hp < 80, "%s: %s does %d" % [id, Forms.POWER[id][u], 80 - e.hp if is_instance_valid(e) else 80])
		await clear(); await put(0, 36, id); var e2 := still("thornling", 0, 33.8); e2.hp = 30; await hit(e2, 1); ok(is_instance_valid(e2) and e2.hp < 30, "%s: %s hits" % [id, Forms.S[id].atk])
		g.throw(id); p.set_form("fenna"); await tick(20); g.throw(id); await tick(30); ok(g.companion(id) != null, "%s can be thrown from the pouch" % id)
	await clear(); await put(0, 38, "duskwarden"); face(Vector3(0, 0, 20)); var z := p.global_position.z; p.energy = 1; await press({"special": true}); await tick(40); ok(p.global_position.z < z - 3.0, "Shade Step carries it %.1f m" % (z - p.global_position.z))
	await clear(); await put(0, 38, "stormtail"); face(Vector3(0, 0, 20)); z = p.global_position.z; p.energy = 1; await press({"special": true}); await tick(40); ok(p.global_position.z < z - 3.0, "away from rods Spark Dash is a rush of %.1f m" % (z - p.global_position.z))

func book() -> void:
	for id: String in Forms.S: ok(g.hud.book_btn.has(id) and g.hud.portraits.has(id), "the creature book has a page for %s" % id)
	await put(0, 38, "thornroot"); g.pause(true); g.hud.show_book(true); await tick(3); ok(g.hud.book.visible and g.hud.book_id == "thornroot" and "Grow" in g.hud.book_l.moves.text, "opened as Thornroot it shows Thornroot"); g.hud.show_book(false); g.pause(false)

func saves() -> void:
	for f in ["won", "won2", "grown", "storm", "dusk"]: g.flags[f] = true
	await fresh([]); await put(0, -28); p.safe = p.global_position; g.save_path = "user://ruins_test.json"; g.save(); var g2: Game = load("res://main.tscn").instantiate(); g2.save_path = g.save_path; root.add_child(g2); await tick(3); g2.load_game(); await tick(5)
	var w := g2.world as RuinsWorld; ok(w != null and w.bars[0] == null and w.bars[1] == null and w.heartstone.visible and w.lit() == 4 and g2.dusk.done and g2.player.global_position.distance_to(p.global_position) < 1.5, "a save brings Fenna back to the ruins with everything as it was"); g2.queue_free(); await tick(3); g.save_path = ""
	var g3: Game = load("res://main.tscn").instantiate(); g3.save_path = ""; root.add_child(g3); await tick(3); g3.start_at("ruins"); await tick(5); ok(g3.world.region == "ruins" and "karstback" in g3.unlocked and "thornroot" not in g3.unlocked, "the title's Moonfall Ruins button starts there"); g3.queue_free(); await tick(3)

func _initialize() -> void:
	g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await tick(5); p = g.player; p.bot = {"move": Vector3.ZERO}; g.hud.title.visible = false; g.hud.play.visible = true; g.start(true); await tick(10); var want := OS.get_cmdline_user_args()
	for id in Forms.S: if id not in ["fenna", "duskwarden"]: g.rescue(id, true)
	if not want.is_empty() and "gate" not in want: g.flags["won"] = true; g.flags["won2"] = true; await fresh([])
	for n in ["gate", "roots", "rods", "helpers", "foes", "dusk", "moves", "book", "saves"]:
		if want.is_empty() or n in want: print("-- " + n); await call(n); g.state = "play"
	print("RUINS %s (%d failed)" % ["PASSED" if fails == 0 else "FAILED", fails]); quit(fails)
