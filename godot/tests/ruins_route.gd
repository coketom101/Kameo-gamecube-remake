extends "res://tests/canyon_route.gd"
## Walks the ruins from the waygate to the Heartstone, using only what the way itself gives: godot --headless --fixed-fps 60 -s tests/ruins_route.gd
func _initialize() -> void:
	g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await tick(5); p = g.player; p.bot = {"move": Vector3.ZERO}; g.hud.title.visible = false; g.hud.play.visible = true; g.start_at("ruins"); await tick(40); calm(); var rw := g.world as RuinsWorld
	ok(g.world.region == "ruins" and p.is_on_floor(), "Fenna stands in the ruins"); ok("thornroot" not in g.unlocked and "stormtail" not in g.unlocked, "without the creatures that live there")
	await way("through the arches to the garden", [[0, 45], [0, 36], [-4, 30], [-12, 30], [-20, 30], [-28, 30], [-34, 29]]); await bolt_cage("thornroot")
	await way("back to the seed bed", [[-28, 30], [-20, 30], [-12, 30], [-3, 27], [1.5, 17.4]]); await become("thornroot"); await press({"special": true}); await tick(30); ok(g.flags.has("grown"), "Thornroot wakes it"); await tick(200); await become("fenna")
	await way("under the gate into the city", [[2.6, 14], [0, 11], [0, 6], [-3, -2]]); await way("west to the tower yard", [[-10, -6.5], [-20, -7], [-28, -8], [-34.5, -9.2]]); await bolt_cage("stormtail")
	await way("back among the rods", [[-28, -8], [-20, -7], [-10, -6.5], [-3, 0], [0.5, 6]]); await become("stormtail")
	for i: int in [2, 0, 1]: var q: Vector3 = rw.rods[i].p; p.energy = 1; face(q.x, q.z); await press({"special": true}); await tick(45)
	ok(g.flags.has("storm"), "Stormtail leaps across them and the storm gate opens"); await tick(150); await become("fenna"); await way("into the last court", [[3, -14], [0, -18], [0, -24], [0, -30], [0, -37]])
	for i in 600: p.invuln = 1; await physics_frame; if g.dusk.state not in ["asleep", "versus"]: break
	ok(g.dusk.state not in ["asleep", "versus"], "where the Duskwarden wakes"); await become("emberclaw")
	for i in 3:
		var q2: Vector3 = rw.braziers[i].p; p.global_position = rw.ground(q2.x * 0.72, q2.z) + Vector3.UP * 0.3; await tick(5)
		for n in 200: p.invuln = 1; p.energy = 1; face(q2.x, q2.z); p.bot = {"move": Vector3.ZERO, "special_hold": true}; await physics_frame; if rw.braziers[i].t > 0: break
	p.bot = {"move": Vector3.ZERO}; await tick(5); ok(not g.dusk.shade, "fire breath in three braziers pulls it into the light"); g.dusk.vanish = 0; g.dusk.hp = 1; g.dusk.damage(5, Vector3.FORWARD, "stonehorn"); await tick(700); g.state = "play"; ok(rw.heartstone.visible, "beating it reveals the Heartstone"); await become("fenna"); await way("Fenna reaches it", [[0, -44.5]]); await tick(30); ok(g.flags.has("won3"), "and the ruins are done")
	var found := 0  # every mote can be reached by something: none may sit inside rock
	for m in g.world.motes:
		if not is_instance_valid(m): found += 1; continue
		var s := PhysicsShapeQueryParameters3D.new(); var b := SphereShape3D.new(); b.radius = 0.25; s.shape = b; s.transform.origin = m.global_position; s.collision_mask = GladeWorld.SOLID
		if root.get_world_3d().direct_space_state.intersect_shape(s).is_empty(): found += 1
		else: print("   in rock: ", m.position)
	ok(found == g.world.motes.size(), "%d of %d motes are free of rock" % [found, g.world.motes.size()])
	print("RUINS ROUTE %s (%d failed)" % ["PASSED" if fails == 0 else "FAILED", fails]); quit(fails)
