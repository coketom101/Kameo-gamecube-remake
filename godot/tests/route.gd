extends SceneTree
## Plays the whole route headless by steering the real player: godot --headless --fixed-fps 60 -s tests/route.gd
var g: Game
var p: Player
var fails := 0
func ok(c: bool, m: String) -> void: print(("PASS " if c else "FAIL ") + m); if not c: fails += 1
func tick(n := 1) -> void:
	for i in n: await physics_frame
	while g and g.state == "scene": await physics_frame  # story scenes play out in full
func go(x: float, z: float, o := {}) -> bool:
	## Walk to a point; opts: jump (hop whenever stuck), r (radius), t (seconds), hold, forms
	var stuck := 0; var last := p.global_position
	for i in int(o.get("t", 14.0) * 60):
		while g.state == "scene": await physics_frame
		var d := Vector3(x - p.global_position.x, 0, z - p.global_position.z)
		if d.length() < o.get("r", 0.6): p.bot = {"move": Vector3.ZERO}; await tick(2); return true
		stuck = stuck + 1 if p.global_position.distance_to(last) < 0.03 else 0; last = p.global_position
		var j: bool = stuck > 4 and o.get("jump", true) and p.is_on_floor()
		var mv := d.normalized(); if stuck > 25: mv = mv.rotated(Vector3.UP, 1.2 if (i / 60) % 2 == 0 else -1.2)
		p.bot = {"move": mv, "jump": j or (o.get("hop", false) and p.is_on_floor()), "hold": o.get("hold", true)}
		p.invuln = 0.5 if o.get("safe", true) else p.invuln
		await physics_frame
	print("   stuck at ", p.global_position, " heading for ", Vector2(x, z)); p.bot = {"move": Vector3.ZERO}; return false
func press(o: Dictionary) -> void: o.move = o.get("move", Vector3.ZERO); p.bot = o; await physics_frame; p.bot = {"move": o.move}
func face(x: float, z: float) -> void: p.yaw = atan2(-(x - p.global_position.x), -(z - p.global_position.z))
func bolt_cage(id: String) -> void:
	for i in 8:
		if not g.world.cages.has(id): break
		var c: Vector3 = g.world.cages[id].position; face(c.x, c.z); await press({"attack": true}); await tick(40)
	ok(id in g.unlocked, "three bolts free " + id)
func _initialize() -> void:
	g = load("res://main.tscn").instantiate(); g.save_path = "user://route_test_%d.json" % OS.get_process_id(); DirAccess.remove_absolute(ProjectSettings.globalize_path(g.save_path)); root.add_child(g); await tick(5); p = g.player; p.bot = {"move": Vector3.ZERO}
	g.hud.title.visible = false; g.hud.play.visible = true; g.start(true); await tick(20)
	ok(p.is_on_floor(), "Fenna stands at the spawn point")
	# movement
	var y0 := p.global_position.y; await press({"jump": true, "hold": true}); var top := 0.0
	for i in 40: await physics_frame; top = maxf(top, p.global_position.y - y0)
	ok(top > 1.6 and top < 2.4, "jump height %.2f m" % top); await tick(40)
	# glide falls slower
	p.global_position = Vector3(0, 9, 44); p.velocity = Vector3.ZERO; p.bot = {"move": Vector3.ZERO, "hold": true}; await tick(50); ok(p.gliding and p.velocity.y > -2.2, "gliding falls at %.1f m/s" % p.velocity.y); await tick(200); p.bot = {"move": Vector3.ZERO}
	ok(await go(-1, 34) and await go(-5, 25), "walk to Stonehorn's cage"); await bolt_cage("stonehorn")
	# a thornling can hurt and be beaten
	var e := g.enemies[0]; var n := g.enemies.size(); p.global_position = e.global_position + Vector3(0, 0.5, -7); p.hp = 8; p.bot = {"move": Vector3.ZERO}
	for i in 420: p.invuln = 0.0 if p.hp == 8 else 1.0; await physics_frame; if p.hp < 8: break
	ok(p.hp < 8, "a Thornling's lunge costs health")
	var shots := 0
	while is_instance_valid(e) and e.state != "dead" and shots < 45:  # keep in range, as a player would
		shots += 1; p.invuln = 1; if e.global_position.distance_to(p.global_position) > 9: await go(e.global_position.x, e.global_position.z, {"r": 6.0, "t": 3.0})
		if is_instance_valid(e): face(e.global_position.x, e.global_position.z); await press({"attack": true}); await tick(34)
	ok(not is_instance_valid(e) or e.state == "dead", "Wisp Bolts beat a Thornling (%d shots)" % shots)
	# cracked wall: bolts fail, the charge works
	p.set_form("stonehorn"); ok(p.form == "stonehorn", "transform into Stonehorn"); await tick(20); p.set_form("fenna"); await tick(10)
	ok(await go(1, -10) and await go(9, -15) and await go(16.2, -18.3), "reach the ledges")
	ok(await go(20, -20, {"hop": true, "t": 6.0}) and p.global_position.y > 1.3, "first ledge (y %.1f)" % p.global_position.y)
	ok(await go(25.6, -23.8, {"hop": true, "t": 6.0}) and p.global_position.y > 2.8, "second ledge (y %.1f)" % p.global_position.y)
	ok(await go(31.4, -27.8, {"hop": true, "t": 6.0}) and p.global_position.y > 4.4, "third ledge (y %.1f)" % p.global_position.y)
	ok(await go(33, -36, {"hop": true, "t": 6.0}) and p.global_position.y > 5.5, "up on the plateau (y %.1f)" % p.global_position.y)
	ok(await go(22, -41) and await go(4, -43) and await go(-14, -40) and await go(-29, -38.6), "cross the plateau")
	face(-33.5, -42.3); await press({"attack": true}); await tick(50); ok(is_instance_valid(g.world.cracked), "a bolt does not break the cracked wall")
	p.set_form("stonehorn"); await tick(20); await go(-33.5, -38.3); face(-33.5, -44); p.energy = 1; await press({"special": true, "move": Vector3(0, 0, -1)}); await tick(70); ok(g.flags.has("wall"), "Boulder Charge breaks it"); p.set_form("fenna"); await tick(30)
	ok(await go(-33.5, -45.8), "walk into the hollow"); await bolt_cage("emberclaw")
	# ivy
	p.global_position = Vector3(0, 2.2, -27.0); p.velocity = Vector3.ZERO; await tick(20); p.bot = {"move": Vector3(0, 0, -1)}; var climbed := false
	for i in 400: await physics_frame; climbed = climbed or p.climbing; if climbed and not p.climbing and p.is_on_floor(): break
	ok(climbed and p.global_position.y > 5.8, "ivy leads up the cliff (y %.1f)" % p.global_position.y)
	# ice
	p.global_position = Vector3(-22, 3, 0.4); p.velocity = Vector3.ZERO; await tick(30); face(-31, 0); await press({"attack": true}); await tick(40); ok(is_instance_valid(g.world.ice), "a bolt does not melt the ice")
	await go(-26.8, 0.2); p.set_form("emberclaw"); await tick(20); face(-31, 0); p.energy = 1; p.bot = {"move": Vector3.ZERO, "special_hold": true}; await tick(140); p.bot = {"move": Vector3.ZERO}; ok(g.flags.has("ice"), "Flame Breath melts it"); p.set_form("fenna"); await tick(20)
	ok(await go(-31, 0) and await go(-40.5, 0), "through the gap to the shrine"); await bolt_cage("tidefin")
	# dive: Fenna cannot, Tidefin can
	p.global_position = Vector3(20, 2.5, 10); p.velocity = Vector3.ZERO; await tick(30); await go(41.5, 10, {"t": 14.0}); ok(p.swimming, "Fenna swims"); await go(50, 10, {"t": 6.0, "jump": false}); ok(p.global_position.x < 44.5, "Fenna cannot get past the drowned arch (x %.1f)" % p.global_position.x)
	p.set_form("tidefin"); await tick(5); await go(38, 10); await press({"special": true}); await tick(50); ok(p.diving and p.global_position.y < -1.5, "Tidefin dives (y %.1f)" % p.global_position.y); ok(await go(49, 10, {"t": 8.0, "hold": false}), "swims under the arch"); await press({"special": true}); await tick(30)
	ok(await go(53.6, 10, {"t": 8.0}), "reaches the island"); await tick(20); ok(g.flags.has("won"), "takes the Forest Heartstone")
	ok(g.got.size() >= 6, "motes collected on the way: %d" % g.got.size())
	g.save(); var g2: Game = load("res://main.tscn").instantiate(); g2.save_path = g.save_path; root.add_child(g2); await tick(3); g2.load_game(); print("   save: ", g2.unlocked, g2.flags, g2.got, " / ", g.got, " ice ", g2.world.ice); ok(g2.unlocked.size() == 4 and g2.flags.has("won") and g2.got.size() == g.got.size() and g2.world.ice == null, "progress survives save and load")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(g.save_path)); print("ROUTE %s (%d failed)" % ["PASSED" if fails == 0 else "FAILED", fails]); quit(fails)
