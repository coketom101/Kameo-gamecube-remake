extends "res://tests/canyon_route.gd"
## Walks every road in Rootholm and checks that no mote sits inside anything: godot --headless --fixed-fps 60 -s tests/village_route.gd
func _initialize() -> void:
	g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await tick(5); p = g.player; p.bot = {"move": Vector3.ZERO}; g.hud.title.visible = false; g.hud.play.visible = true; g.start_at("village"); await tick(40); g.gate_cd = 9999
	ok(g.world.region == "village" and p.is_on_floor(), "Fenna stands in the village")
	await way("up the south road to Olm", [[0, 40], [0, 27], [0, 14], [1.5, 6]]); await way("round the Great Tree", [[9, 4], [13, -5], [9.5, -15], [0, -19], [-9.5, -15], [-13, -5], [-9, 3]]); await way("west to the canyon gate", [[-20, -0.5], [-35, -1], [-48, -2]])
	await way("back and down to Tansy", [[-30, -1], [-14, 0.8], [-10.5, 9.5], [-16, 15], [-22, 14.5], [-24.6, 17], [-24.6, 25], [-29.5, 21]]); await way("to Nib's house", [[-24.6, 25], [-24.6, 17], [-22, 14.5], [-16, 15], [-10.5, 9.5], [-13, 1.5], [-13, -7], [-14.5, -17.5]])
	await way("across to the smithy", [[-9.5, -15], [0, -19], [9.5, -15], [13, -9.5], [19, -12.8]]); await way("east to the ruins gate", [[14.5, -9.5], [14, -3], [24, -5], [38, -5.4], [48, -6]]); await way("up the hill to the mill", [[38, -5.4], [24, -5], [14, -3], [12, -13], [13, -24], [17, -32.5]])
	await way("down to the pond", [[13, -24], [12, -13], [13, -3], [10.5, 8], [14, 13.5], [18, 17], [20, 20], [24.3, 20]]); await tick(60); ok(p.is_on_floor() and p.global_position.y > 0.3, "the jetty carries Fenna (%.1f)" % p.global_position.y); await way("to Pearl's house", [[20, 20], [19, 25.5], [13, 28.8]]); await way("and home", [[8, 29], [0, 34], [0, 48]])
	var found := 0
	for m in g.world.motes:
		if not is_instance_valid(m): found += 1; continue
		var s := PhysicsShapeQueryParameters3D.new(); var b := SphereShape3D.new(); b.radius = 0.25; s.shape = b; s.transform.origin = m.global_position; s.collision_mask = GladeWorld.SOLID
		if root.get_world_3d().direct_space_state.intersect_shape(s).is_empty(): found += 1
		else: print("   in rock: ", m.position)
	ok(found == g.world.motes.size(), "%d of %d motes are free" % [found, g.world.motes.size()])
	print("VILLAGE ROUTE %s (%d failed)" % ["PASSED" if fails == 0 else "FAILED", fails]); quit(fails)
