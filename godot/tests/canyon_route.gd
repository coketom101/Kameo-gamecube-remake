extends "res://tests/route.gd"
## Walks the canyon and the cave from the waygate to the Heartstone, using only what the way itself gives: godot --headless --fixed-fps 60 -s tests/canyon_route.gd
func way(what: String, pts: Array) -> void:
	for q: Array in pts:
		if not await go(q[0], q[1], {"t": 20.0}): ok(false, what); return
	ok(true, what)
func become(id: String) -> void: p.set_form(id); await tick(20)
func calm() -> void: for e in g.enemies.duplicate(): if e is Thornling: g.enemies.erase(e); e.queue_free()  # fights have their own test
func _initialize() -> void:
	g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await tick(5); p = g.player; p.bot = {"move": Vector3.ZERO}; g.hud.title.visible = false; g.hud.play.visible = true; g.start_canyon(); await tick(40); calm()
	ok(g.world.region == "canyon" and p.is_on_floor(), "Fenna stands in the canyon")
	await way("through the arch to the east arena", [[0, 45], [-1, 38], [2, 32], [12, 32], [24, 32], [30, 33]]); await bolt_cage("burrowfang")
	await way("back to the stockade", [[24, 32], [12, 32], [2, 31], [1.4, 24]]); await become("burrowfang"); await press({"special": true}); p.bot = {"move": Vector3(0, 0, -1)}
	for i in 200: await physics_frame; if g.flags.has("stakes"): break
	ok(g.flags.has("stakes"), "Burrowfang digs it out"); p.bot = {"move": Vector3.ZERO}; await tick(200); await become("fenna"); await way("on to the sun gate", [[1, 13], [0, 1]]); g.throw("stonehorn"); g.throw("magmaback")
	for i in 900: await physics_frame; if g.flags.has("sungate"): break
	ok(g.flags.has("sungate"), "two creatures on the plates open it"); await tick(180); await way("into the hall", [[0, -7], [0, -13], [-3, -24], [-6, -30]]); await way("the west tunnel", [[-14, -32], [-24, -32], [-32, -31], [-39.5, -31]]); await bolt_cage("frostmaw")
	await way("back through the hall to the steam", [[-32, -31], [-24, -32], [-14, -32], [-6, -34], [-3, -41], [-1.4, -46]]); await become("frostmaw"); face(2.2, -50); p.bot = {"move": Vector3.ZERO, "special_hold": true}
	for i in 300: p.energy = 1; await physics_frame; if g.flags.has("vent0"): break
	ok(g.flags.has("vent0"), "Frostmaw freezes the first vent"); await way("round it to the second", [[0.5, -50.8], [4, -52], [10.3, -52.3]]); face(15, -53); p.bot = {"move": Vector3.ZERO, "special_hold": true}
	for i in 300: p.energy = 1; await physics_frame; if g.flags.has("vent1"): break
	ok(g.flags.has("vent1"), "and the second"); await way("up to the arena", [[13.5, -51.5], [18, -52.2], [24, -49], [29.6, -46]])
	for i in 600: p.invuln = 1; await physics_frame; if g.karst.state not in ["asleep", "versus"]: break
	ok(g.karst.state not in ["asleep", "versus"], "where Karstback wakes"); g.karst.hp = 1; g.karst._go("stun"); g.karst.damage(5, Vector3.FORWARD, "stonehorn"); await tick(700); g.state = "play"; ok(g.world.heartstone.visible, "beating it reveals the Heartstone"); await become("fenna"); await way("Fenna reaches it", [[37.6, -44]]); await tick(30); ok(g.flags.has("won2"), "and the canyon is done")
	var found := 0  # every mote can be reached by something: none may sit inside rock
	for m in g.world.motes:
		if not is_instance_valid(m): found += 1; continue
		var s := PhysicsShapeQueryParameters3D.new(); var b := SphereShape3D.new(); b.radius = 0.25; s.shape = b; s.transform.origin = m.global_position; s.collision_mask = GladeWorld.SOLID
		if root.get_world_3d().direct_space_state.intersect_shape(s).is_empty(): found += 1
		else: print("   in rock: ", m.position)
	ok(found == g.world.motes.size(), "%d of %d motes are free of rock" % [found, g.world.motes.size()])
	print("CANYON ROUTE %s (%d failed)" % ["PASSED" if fails == 0 else "FAILED", fails]); quit(fails)
