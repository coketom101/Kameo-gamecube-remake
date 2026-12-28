extends "res://tests/mechanics.gd"
## The bond, team attacks and fusions: godot --headless --fixed-fps 60 -s tests/bonds.gd [-- name ...]
func wait(f: Callable, n: int) -> bool:
	for i in n:
		if f.call(): return true
		p.invuln = maxf(p.invuln, 0.5); await physics_frame
	return f.call()
func key(a: String, n := 3) -> void: Input.action_press(a); await tick(n); Input.action_release(a); await tick(2)
func all_in() -> void: for page: Array in Forms.PAGES: for id: String in page: if id not in g.unlocked: g.unlocked.append(id)
func alone() -> void: g.bonds.reset(true); g.state = "play"; await clear(); p.set_form("fenna", false); p.rush = 0
func two(a: String, b: String) -> void: g.throw(a, 0); g.throw(b, 1); await tick(45)
## Fuses and waits for the scene to end.
func fused(id: String, form := "fenna") -> bool:
	await alone(); await put(-2, 38, form); g.flags.fusing = true; g.bonds.fill = 1.0; if form == "fenna": await two(Bonds.FUSE[id][0], Bonds.FUSE[id][1])
	var y := g.bonds.fuse(); await wait(func() -> bool: return g.state == "play", 260); return y and g.bonds.fused.get("id", "") == id

func bond() -> void:
	await alone(); await put(-2, 38); g.caught.thornling = 1; var e := still("thornling", -2, 33); await tick(5); await hit(e, 2); ok(g.bonds.fill > 0.03, "bolts that land fill the bond (%.2f)" % g.bonds.fill)
	var was := g.bonds.fill; await clear(); e = still("cinderling", -2, 33); await tick(5); await hit(e, 2); ok(g.bonds.fill == was, "blows that bounce off a shell do not"); await clear()
	e = still("thornling", -2, 32); e.hp = 60; was = g.bonds.fill; g.throw("stonehorn"); p.bot = {"move": Vector3.ZERO}; await wait(func() -> bool: return g.bonds.fill > was + 0.08, 900); ok(g.bonds.fill > was + 0.08, "and so do blows by a creature from the pouch")
	g.flags.erase("bond_hint"); g.bonds.fill = 0.99; g.bonds.gain(0.05); ok(g.bonds.full() and "bond is full" in g.hud.msg.text, "Fenna hears about it the first time it is full")
	await alone(); await put(-2, 38); await key("team"); ok(g.out.is_empty() and g.bonds.fill == 0, "nothing happens while it is empty")

func team() -> void:
	await alone(); await put(-2, 38); g.caught.thornling = 1; var e := still("thornling", -2, 32); e.hp = 30; var s := still("boulderling", 0, 32); s.hp = 60; await tick(5); await two("stonehorn", "emberclaw"); for c in g.out: c.cd = 99.0
	var h := e.hp; var h2 := s.hp; g.bonds.fill = 1.0; await key("team"); ok(g.bonds.fill < 0.1 and g.hud.duo_l.n == "Meteor Fall" and g.hud.duo_t > 0, "a tap on Team spends the bond on Meteor Fall"); await tick(260)
	ok(not is_instance_valid(e) or e.hp < h - 8, "it hits hard"); ok(not is_instance_valid(s) or s.hp < h2 - 8, "and stone gets through a stone shell")
	await alone(); await put(-2, 38); g.throw("tidefin"); await tick(45); g.bonds.fill = 1.0; ok(g.bonds.partners() == [p, g.out[0]], "with one creature out Fenna is the other partner"); ok(g.bonds.team() and g.hud.duo_l.n == "Moon Tide", "light and water make Moon Tide"); await tick(120)
	await alone(); await put(-2, 38, "emberclaw"); g.throw("stormtail"); await tick(45); g.bonds.fill = 1.0; ok(g.bonds.team() and g.hud.duo_l.n == "Firestorm", "the form she wears counts too"); await tick(120)
	await alone(); await put(-2, 38); g.bonds.fill = 1.0; ok(g.bonds.team(), "with nobody out she throws two first"); await tick(75); ok(g.out.size() == 2 and g.bonds.fill < 0.1, "and they strike at once"); await tick(120)
	var none := []; for a: String in Elements.COL: for b: String in Elements.COL: var ia: String = Elements.OF.find_key(a); var ib: String = Elements.OF.find_key(b); if Bonds.move(ia, ib) == "": none.append(a + b)
	ok(none.is_empty(), "every pair of elements has a move of its own")
	await alone(); await put(-2, 38); var bad := []; var ids := {"fire": "emberclaw", "leaf": "thornroot", "light": "galecrest", "stone": "stonehorn", "storm": "stormtail", "water": "tidefin", "prism": "prismgolem"}
	for k: String in Bonds.MOVES.keys() + ["prism+fire"]:
		var q := k.split("+"); await clear(); g.caught.thornling = 1; p.set_form("fenna", false); var t := still("thornling", -2, 32); t.hp = 400; g.bonds._strike(Bonds.move(ids[q[0]], ids[q[1]]), ids[q[0]], ids[q[1]], t.global_position, 6, Color.RED, Color.BLUE); await tick(150); if is_instance_valid(t) and t.hp > 388: bad.append("%s %d" % [k, 400 - t.hp])
	ok(bad.is_empty(), "all of them hurt a Thornling %s" % str(bad))

func fusing() -> void:
	await alone(); await put(-2, 38); g.flags.erase("fusing"); g.bonds.fill = 1.0; ok(not g.bonds.fuse() and "Olm" in g.hud.msg.text and g.bonds.offer() == "", "before Olm has told her she cannot fuse")
	g.flags.fusing = true; await two("emberclaw", "galecrest"); ok(g.bonds.offer() == "Fuse" and g.bonds.next() == "blazecrest", "then the button offers it"); await key("fuse", 2); ok(g.state == "fuse" and g.out.is_empty(), "the two become lights"); await tick(80); ok(g.out.size() == 1 and g.out[0].id == "blazecrest", "and the lights become Blazecrest"); await tick(110); ok(g.state == "play" and g.bonds.fill > 0.9, "play goes on")
	ok(g.companion("blazecrest").model.stage == g.bonds.stage("blazecrest") and g.level("blazecrest") >= 6, "it is at least level 6 (%d)" % g.level("blazecrest")); ok(g.bonds.offer() == "Become", "now the button lets Fenna become it"); g.bonds.fuse(); await tick(5); ok(p.form == "blazecrest" and g.out.is_empty(), "she does"); ok(g.bonds.offer() == "Part", "and can part them"); g.bonds.fuse(); await tick(50); ok(p.form == "fenna" and g.out.size() == 2 and g.bonds.fused.is_empty(), "back come Emberclaw and Galecrest"); ok(g.bonds.fill > 0.3 and g.bonds.fill < 0.6, "with half of what was left in the bond")
	ok(await fused("grovehorn", "stonehorn") and p.form == "grovehorn", "as Stonehorn she fuses with Thornroot herself"); g.bonds.fill = 0.12; await tick(60); ok(g.bonds.fused.warned, "a sound warns when the bond wears thin"); await tick(400); ok(p.form == "stonehorn" and g.companion("thornroot") != null, "when it runs out she is Stonehorn again and Thornroot is beside her")
	ok(await fused("stormfin"), "Tidefin and Stormtail make Stormfin"); var gr: Dictionary = g.grow.duplicate(); g.feed("stormfin", g.out[0]); g.feed("stormfin", g.out[0]); ok(int(g.grow.get("tidefin", 0)) + int(g.grow.get("stormtail", 0)) == int(gr.get("tidefin", 0)) + int(gr.get("stormtail", 0)) + 2 and not g.grow.has("stormfin"), "glow it eats feeds its two halves")
	g.recall(g.out[0]); await tick(3); ok(g.bonds.fused.is_empty(), "calling it back ends the fusion"); await fused("blazecrest", "emberclaw"); g.change(0); await tick(3); ok(p.form == "fenna" and g.bonds.fused.is_empty(), "and so does turning back into Fenna")
	await alone(); await put(-2, 38); g.flags.fusing = true; g.bonds.fill = 1.0; ok(g.bonds.fuse(), "with nobody out she takes a pair from the pouch"); await wait(func() -> bool: return g.state == "play", 260); ok(g.out.size() == 1 and Bonds.is_fused(g.out[0].id), "and one new creature stands there"); ok(not g.pouch().any(func(i: String) -> bool: return Bonds.is_fused(i)), "fusions do not live in the pouch")

func powers() -> void:
	ok(Elements.gets("grovehorn", ["stone"]) and Elements.gets("grovehorn", ["leaf"]) and not Elements.gets("grovehorn", ["fire"]), "a fused creature carries both elements")
	for id: String in Bonds.FUSE:
		await fused(id); await clear(); g.bonds.reset(true); p.set_form(id, false); p.bot = {"move": Vector3.ZERO}; await tick(5); var got := []
		for k: String in ["attack", "power", "ultra"]:
			await clear(); g.caught.thornling = 1; p.energy = 1; p.pow_t = 0; p.ult_t = 0; p.atk_t = 0; p.global_position = g.world.ground(-2, 38) + Vector3.UP * 0.3; p.velocity = Vector3.ZERO; await tick(10); var e := still("thornling", -2, 35.4); e.hp = 200; await tick(4); face(e.global_position); g.bonds.fused = {"id": id, "by": "player", "from": "fenna", "warned": true}; g.bonds.fill = 1.0
			await press({k: true}); await wait(func() -> bool: return not is_instance_valid(e) or e.hp < 200, 200); await tick(20); got.append(200 - (e.hp if is_instance_valid(e) else 0))
		ok(got.all(func(n: int) -> bool: return n > 2), "%s: attack, power and ultimate all land %s" % [id, str(got)])
		for c in ["idle", "walk", "run", "jump", "fall", "attack", "special", "roar", "hurt", "swim"]: if not p.model.has_clip(c) and not (c == "swim" and id in Forms.HEAVY): ok(false, "%s has no %s" % [id, c])
	await alone(); await put(-2, 38); var c := Companion.new(); g.out.append(c); g.add_child(c); c.setup(g, "blazecrest", p.global_position + Vector3(1.5, 0.2, 0)); var r := still("rimeling", -2, 32); g.caught.rimeling = 1; r.hp = 6; await wait(func() -> bool: return not is_instance_valid(r) or r.state == "dead", 900); ok(not is_instance_valid(r) or r.state == "dead", "out of the pouch Blazecrest melts a Rimeling by itself")

func flying() -> void:
	await alone(); await put(-2, 38, "blazecrest"); g.bonds.fused = {"id": "blazecrest", "by": "player", "from": "fenna", "warned": true}; g.bonds.fill = 1.0; var y0 := p.global_position.y; var top := y0; await press({"jump": true, "hold": true})
	for i in 5: p.bot = {"move": Vector3.ZERO, "hold": true}; await tick(18); await press({"jump": true, "hold": true}); top = maxf(top, p.global_position.y)
	ok(top > y0 + 5.0, "Blazecrest climbs on its wings (%.1f m)" % (top - y0)); p.bot = {"move": Vector3.ZERO, "hold": true, "special": true, "special_hold": true}; await tick(20); ok(p.flame_t > 0 and not p.is_on_floor(), "and breathes fire in the air"); p.bot = {"move": Vector3.ZERO, "hold": true}; await tick(90); ok(p.gliding or p.is_on_floor(), "then glides down")

func charging() -> void:
	await alone(); await put(-2, 38, "grovehorn"); g.bonds.fused = {"id": "grovehorn", "by": "player", "from": "fenna", "warned": true}; g.bonds.fill = 1.0; var at := p.global_position; p.yaw = 0; await press({"special": true}); await tick(70); ok(p.global_position.distance_to(at) > 8, "Root Charge covers ground (%.1f m)" % p.global_position.distance_to(at))
	var w: Array = g.world.d.cracked; await tick(60); p.charge_t = 0; if g.world.cracked: g.flags.erase("wall"); p.global_position = g.world.v3(w) + Vector3(0, 0.5, 5.5); p.velocity = Vector3.ZERO; p.energy = 1; await tick(20); face(g.world.v3(w)); await press({"special": true}); await tick(80); ok(g.flags.has("wall"), "it breaks cracked rock like Stonehorn")
	g.move_to("ruins"); g.flags.erase("grown"); g.state = "play"; await tick(5); if not g.world.bed.is_empty(): p.set_form("grovehorn", false); p.global_position = g.world.bed.p + Vector3(0, 0.5, 2.5); p.velocity = Vector3.ZERO; p.energy = 1; g.world.bed.grown = false; await tick(20); await press({"special": true}); await tick(5); ok(g.flags.has("grown"), "and wakes seed beds like Thornroot")
	p.set_form("stormfin", false); p.charge_t = 0; g.flags.erase("storm"); var rp: Vector3 = g.world.rods[0].p; p.global_position = g.world.ground(rp.x, rp.z + 7.0) + Vector3.UP * 0.3; p.velocity = Vector3.ZERO; p.energy = 1; await tick(20); face(rp); await press({"special": true}); await tick(40); ok(p.global_position.y > rp.y + 3.0 and g.world.rods[0].t > 0, "Stormfin rides the lightning rods like Stormtail"); g.move_to("glade"); g.state = "play"; await tick(5)

## The five that give every creature a partner: what each keeps from its two halves.
func gifts() -> void:
	var paired := {}; for k: String in Bonds.FUSE: for q: String in Bonds.FUSE[k]: paired[q] = true
	var left := Forms.S.keys().filter(func(q: String) -> bool: return q != "fenna" and not Bonds.is_fused(q) and not paired.has(q)); ok(left.is_empty(), "every creature and boss has a partner %s" % str(left))
	var on := func(id: String) -> void: await alone(); p.charge_t = 0; p.zip = {}; await put(-2, 38, id); g.bonds.fused = {"id": id, "by": "player", "from": "fenna", "warned": true}; g.bonds.fill = 1.0; p.energy = 1; p.yaw = 0; await tick(3)
	await on.call("forgefang"); g.caught.thornling = 1; var e := still("thornling", -2, 31); e.hp = 200; await press({"special": true}); ok(p.burrow > 0, "Forgefang digs in"); p.bot = {"move": Vector3(0, 0, -1)}; await tick(45); ok(p.invuln > 0 and not p.model.visible, "nothing can touch it down there"); p.bot = {"move": Vector3.ZERO}; p.global_position = Vector3(e.global_position.x, p.global_position.y, e.global_position.z + 1.0); await press({"special": true}); await tick(30); ok(p.burrow <= 0 and e.hp < 185, "and it comes up in a burst of fire (%d damage)" % (200 - e.hp))
	await on.call("auroramane"); ok(p.lamp.light_energy > 1.0, "Auroramane lights the dark"); var y0 := p.global_position.y; var top := y0; await press({"jump": true, "hold": true})
	for i in 4: p.bot = {"move": Vector3.ZERO, "hold": true}; await tick(18); await press({"jump": true, "hold": true}); top = maxf(top, p.global_position.y)
	ok(top > y0 + 4.0, "it climbs on its moth wings (%.1f m)" % (top - y0)); await on.call("auroramane"); g.caught.cinderling = 1; e = still("cinderling", -2, 35.4); e.hp = 60; e.set_physics_process(false); p.bot = {"move": Vector3.ZERO, "special": true, "special_hold": true}; await tick(60); ok(e.hp < 60, "its breath freezes a Cinderling (%d damage)" % (60 - e.hp))
	await on.call("bastionback"); var hp := p.hp; p.invuln = 0; p.hurt(2); ok(hp - p.hp == 1, "Bastionback's walls take half the blow"); await on.call("bastionback"); var at := p.global_position; await press({"special": true}); await tick(70); ok(p.global_position.distance_to(at) > 8, "and it charges (%.1f m)" % p.global_position.distance_to(at))
	await on.call("stormwarden"); at = p.global_position; await press({"special": true}); await tick(3); ok(p.global_position.distance_to(at) > 5, "Stormwarden steps through the air as lightning (%.1f m)" % p.global_position.distance_to(at))
	g.move_to("ruins"); g.state = "play"; await tick(5); p.set_form("stormwarden", false); g.flags.erase("storm"); var rp: Vector3 = g.world.rods[0].p; p.global_position = g.world.ground(rp.x, rp.z + 7.0) + Vector3.UP * 0.3; p.velocity = Vector3.ZERO; p.energy = 1; await tick(20); face(rp); await press({"special": true}); await tick(40); ok(p.global_position.y > rp.y + 3.0 and g.world.rods[0].t > 0, "and rides the rods like Stormtail"); g.move_to("glade"); g.state = "play"; await tick(5)
	await on.call("briardrake"); await press({"special": true}); await tick(25); ok(g.bolts.size() == 3, "Briardrake breathes three elements at once (%d)" % g.bolts.size())

## Any two or three creatures: names, bodies, gifts, a third that joins later, and parting again.
func view() -> void:
	await alone(); var seen := 0; var all := 0; g.flags.fusing = true  # the camera's swing round a fusion, from many places on the path
	for z: float in [46.0, 42.0, 38.0, 34.0]:
		for yaw: float in [0.0, 1.5, 3.0]:
			await put(-3, z); g.cam_yaw = yaw; await tick(2); var c := p.global_position; var id := "karstback+emberclaw+galecrest"; var a: float = yaw + g.bonds._open(id, c)
			all += 1; if g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(c + Vector3.UP * 1.2, c + Vector3(sin(a), 0.30, cos(a)) * 5.2 * Bonds.room(id) * (0.6 + 0.4 * Elements.SIZE[g.bonds.stage(id)]), GladeWorld.SOLID)).is_empty(): seen += 1
	ok(seen == all, "the camera finds a clear side to show a fusion from (%d of %d)" % [seen, all]); ok(Bonds.room("bastionback") > 1.3 and Bonds.room("stonehorn+tidefin") >= 1.0, "and stands further back for a giant")

func mixes() -> void:
	var all := Mix.PART.keys(); var n := Mix.count(); ok(n > 1000, "%d different fusions can be made" % n); ok(Mix.of(["burrowfang", "magmaback"]) == "forgefang" and Mix.of(["galecrest", "frostmaw", "emberclaw"]) == "blazecrest+frostmaw", "the eight great pairs keep the body they share"); ok(Mix.of(["stonehorn", "tidefin"]) != Mix.of(["tidefin", "stonehorn"]) and Mix.of(["stonehorn", "tidefin", "galecrest"]) == Mix.of(["stonehorn", "galecrest", "tidefin"]), "it matters who leads"); ok(Mix.of(["stonehorn"]) == "" and Mix.of(["stonehorn", "stonehorn"]) == "" and Mix.of(["stonehorn", "tidefin", "frostmaw", "karstback"]) == "", "one, two of a kind or four do not fuse")
	var titles := {}; var twice := []; var ids := {}; for a: String in all: for b: String in all: if a != b: ids[Mix.of([a, b])] = true; for c: String in all: if c != a and c != b: ids[Mix.of([a, b, c])] = true
	for id: String in ids: var t: String = Forms.s(id).title; if titles.has(t): twice.append([t, id, titles[t]]); titles[t] = id
	ok(twice.is_empty(), "each has a name of its own %s" % str(twice.slice(0, 4))); var poor := ids.keys().filter(func(id: String) -> bool: return Forms.moves(id).size() < 5 or Forms.moves(id).any(func(m: Dictionary) -> bool: return m.n == "")); ok(poor.is_empty(), "and at least five powers")
	var bad := []; for i in all.size(): var a: String = all[i]; var b: String = all[(i + 4) % 15]; var c: String = all[(i + 9) % 15]; var id := Mix.of([a, b, c]); var m := CharModel.make(id, i % 3); g.add_child(m); await process_frame; if m.find_children("*", "BoneAttachment3D", true, false).size() < 2: bad.append(id); m.queue_free()
	ok(bad.is_empty(), "every body can wear what the others bring %s" % str(bad))
	ok(await fuse_of(["stonehorn", "tidefin"]) and g.out[0].id == "stonehorn+tidefin", "Stonehorn and Tidefin fuse out of the pouch"); g.bonds.fuse(); await tick(5); ok(p.form == "stonehorn+tidefin" and p.kind == "stonehorn", "Fenna becomes it"); ok(Forms.can(p.form, "swim") and Elements.gets(p.form, ["water"]) and Elements.gets(p.form, ["stone"]), "it swims and carries both elements")
	g.throw("galecrest"); await tick(45); ok(g.bonds.offer() == "Add", "with a third creature out the button reads Add"); g.bonds.fill = 0.4; ok(g.bonds.fuse(), "it joins"); await wait(func() -> bool: return g.state == "play", 260); ok(p.form == "stonehorn+galecrest+tidefin" and g.out.is_empty() and g.bonds.fill > 0.6, "now there are three in one (%s)" % Forms.s(p.form).title); ok(Forms.can(p.form, "flap"), "and it can fly"); await put(-2, 38, p.form); var y0 := p.global_position.y; var top := y0; await press({"jump": true, "hold": true})
	for i in 4: p.bot = {"move": Vector3.ZERO, "hold": true}; await tick(18); await press({"jump": true, "hold": true}); top = maxf(top, p.global_position.y)
	ok(top > y0 + 3.0, "a flying Stonehorn (%.1f m)" % (top - y0)); g.flags.erase("q_bell_done"); g.bonds.fuse(); await tick(50); ok(p.form == "fenna" and g.out.size() == 2 and g.bonds.fused.is_empty() and p.models.keys().all(func(k: String) -> bool: return not Mix.is_mix(k)), "they part again")
	g.flags.q_bell_done = true; ok(await fuse_of(["frostmaw", "duskwarden", "bramblemaw"]) and g.bonds.fused.id == "frostmaw+bramblemaw+duskwarden", "with the bell rung three fuse at once, bosses too"); g.flags.erase("q_bell_done"); var gr := 0; for q: String in Mix.parts(g.bonds.fused.id): gr += int(g.grow.get(q, 0))
	g.feed(g.bonds.fused.id, g.out[0]); var gr2 := 0; for q: String in Mix.parts(g.bonds.fused.id): gr2 += int(g.grow.get(q, 0)); ok(gr2 == gr + 1, "glow it eats feeds one of the three"); g.caught.thornling = 1; var e := still("thornling", -2, 32); e.hp = 60; await wait(func() -> bool: return not is_instance_valid(e) or e.hp < 40, 900); ok(not is_instance_valid(e) or e.hp < 40, "and it fights by itself")
	await alone(); await put(-2, 38, "clingtail"); g.flags.fusing = true; g.flags.mix = "karstback+clingtail"; g.bonds.fill = 1.0; ok(g.bonds.ready() == ["clingtail", "karstback"], "alone, the form she wears leads the mix she keeps in the book"); g.flags.erase("mix")
	await alone(); p.set_form("galecrest+clingtail", false); await put(-2, 38, "galecrest+clingtail"); ok(Forms.can(p.form, "cling") and not Forms.can("galecrest+burrowfang", "burrow"), "a partner passes on what it is, not its own special move")

func fuse_of(ids: Array) -> bool:
	await alone(); await put(-2, 38); g.flags.fusing = true; g.flags.erase("mix"); g.bonds.fill = 1.0; for i in ids.size(): g.throw(ids[i], i)
	await tick(45); var y := g.bonds.fuse(); await wait(func() -> bool: return g.state == "play", 260); return y and not g.bonds.fused.is_empty()

## Three powers for everyone, the Swap button, shields, and what a mixed fusion can do.
func moves() -> void:
	await alone(); var none := []
	for id: String in ["fenna"] + Mix.PART.keys():
		if Forms.moves(id).size() != 3: none.append(id); continue
		for k in 3:
			await clear(); await put(-2, 38, id); p.ward_t = 0; p.leap = Vector3.ZERO; g.caught.thornling = 1; var e := still("thornling", -2, 35.6); e.hp = 200; await tick(4); face(e.global_position); Powers.cast(g, Forms.moves(id)[k], p, p.forward(), 2); await wait(func() -> bool: return p.ward > 0 or not is_instance_valid(e) or e.hp < 198, 240); if p.ward <= 0 and is_instance_valid(e) and e.hp >= 198: none.append("%s %s" % [id, Forms.moves(id)[k].n])
	ok(none.is_empty(), "all 48 powers hit something or shield her %s" % str(none))
	await put(-2, 38, "stonehorn"); await clear(); g.grow.stonehorn = 0; ok(p.powers().is_empty() and p.chosen().is_empty(), "a young Stonehorn has none"); p.power(false); ok("level 3" in g.hud.msg.text, "and is told when they come"); g.grow.stonehorn = Elements.LEVELS[6]; ok(p.powers().size() == 3, "at level 8 it has three"); p.picked.clear(); await press({"swap": true}); ok(p.chosen().n == "Stone Skin", "Swap goes on to the next"); p.energy = 1; p.pow_t = 0; await press({"power": true}); await tick(20); ok(p.ward == 4 and p.ward_n.visible, "Stone Skin puts a shield round it"); var hp := p.hp; p.invuln = 0; p.hurt(2, p.global_position + Vector3(0, 0, -1)); ok(p.hp == hp and p.ward == 3, "which takes the blow"); p.ward_t = 0.01; await tick(3); ok(p.ward == 0 and not p.ward_n.visible, "and wears off")
	var weak := []
	for l: Array in [["stonehorn", "tidefin"], ["lumisprite", "karstback"], ["clingtail", "magmaback", "stormtail"], ["prismgolem", "galecrest", "frostmaw"], ["emberclaw", "galecrest", "thornroot"], ["tidefin", "duskwarden", "bramblemaw"]]:
		var id := Mix.of(l); await alone(); await put(-2, 38, id); g.bonds.fused = {"id": id, "by": "player", "from": "fenna", "warned": true}; g.bonds.fill = 1.0; var got := []
		for k: String in ["attack", "power", "bonus", "ultra"]:
			await clear(); g.bonds.fill = 1.0; g.caught.thornling = 1; p.leap = Vector3.ZERO; p.energy = 1; p.pow_t = 0; p.ult_t = 0; p.atk_t = 0; p.global_position = g.world.ground(-2, 38) + Vector3.UP * 0.3; p.velocity = Vector3.ZERO; p.picked[id] = p.powers().size() - 1 if k == "bonus" else 0; await tick(10); var e := still("thornling", -2, 35.4); e.hp = 300; await tick(4); face(e.global_position); if k == "bonus" and p.chosen().k != 3: weak.append(id + " no bonus")
			await press({"power" if k == "bonus" else k: true}); await wait(func() -> bool: return not is_instance_valid(e) or e.hp < 300, 200); await tick(20 if k != "ultra" else 170); got.append(300 - (e.hp if is_instance_valid(e) else 0))
		print("   ", Forms.s(id).title, " ", got); if got.any(func(v: int) -> bool: return v < 3): weak.append([id, got])
	ok(weak.is_empty(), "mixed fusions land attack, power, bonus power and ultimate %s" % str(weak))

func swimming() -> void:
	await alone(); var pool: Vector3 = Vector3(38, 0, 14); p.set_form("stormfin", false); g.bonds.fused = {"id": "stormfin", "by": "player", "from": "fenna", "warned": true}; g.bonds.fill = 1.0
	for q: Vector2 in [Vector2(38, 14), Vector2(36, 18), Vector2(34, 16), Vector2(30, 20), Vector2(38, 20)]: if g.world.wet(Vector3(q.x, 0, q.y)) and g.world.height(q.x, q.y) < -2.0: pool = Vector3(q.x, -0.8, q.y); break
	p.global_position = pool; p.velocity = Vector3.ZERO; p.bot = {"move": Vector3.ZERO}; await tick(40); ok(p.swimming, "Stormfin swims"); var at := p.global_position; p.bot = {"move": Vector3(-1, 0, 0)}; await tick(50); ok(p.speed_now > 6.5 or p.global_position.distance_to(at) > 5, "fast (%.1f m/s)" % p.speed_now); p.global_position = pool; await press({"special": true}); await tick(60); ok(p.diving and p.global_position.y < -1.4, "and dives like Tidefin (%.1f)" % p.global_position.y)
	p.set_form("fenna", false); g.bonds.reset(true); await tick(10); g.flags.fusing = true; g.bonds.fill = 1.0; for id: String in ["stormtail", "tidefin"]: g.unlocked.erase(id)
	ok(not g.bonds.fuse() and g.state == "play", "a land creature is not made in the water"); await all_in()

func touch() -> void:
	await alone(); await put(-2, 38); g.touch_ui = true; var t := TouchPad.new(); g.hud.play.add_child(t); t.setup(g, g.hud); g.hud.touch = t; t.size = Vector2(1280, 720); g.flags.fusing = true; var names := func() -> Array: return t.buttons().map(func(b: Array) -> String: return b[3])
	ok("Team!" not in names.call() and "Fuse" not in names.call(), "no Team or Fuse button while the bond fills"); g.bonds.fill = 1.0; await two("stonehorn", "thornroot"); ok("Team!" in names.call() and "Fuse" in names.call(), "both show up when it is full")
	var bs := t.buttons(); var tight := []; for i in bs.size(): for j in i: if bs[i][1].distance_to(bs[j][1]) < bs[i][2] + bs[j][2] - 2: tight.append([bs[i][3], bs[j][3]])
	ok(tight.is_empty(), "no two buttons overlap %s" % str(tight)); await key("fuse"); await wait(func() -> bool: return g.state == "play", 260); ok("Become" in names.call() and "Team!" not in names.call(), "then it reads Become"); await key("fuse"); ok("Part" in names.call() and "Slam" in names.call() and "Charge" in names.call(), "and as Grovehorn: Part, Slam, Charge")
	for id: String in Bonds.FUSE.keys() + ["stonehorn+tidefin", "blazecrest+karstback"]: p.set_form(id, false); t.buttons()
	bs = t.buttons(); tight = []; for i in bs.size(): for j in i: if bs[i][1].distance_to(bs[j][1]) < bs[i][2] + bs[j][2] - 2: tight.append([bs[i][3], bs[j][3]])
	ok("Swap" in names.call() and tight.is_empty(), "a mixed fusion has a Swap button that covers nothing %s" % str(tight))
	g.touch_ui = false; t.queue_free(); g.hud.touch = null; await alone(); await put(-2, 38, "emberclaw"); g.flags.fusing = true; g.bonds.fill = 1.0; await key("team", 40); ok(g.state == "fuse", "holding the left stick fuses"); await wait(func() -> bool: return g.state == "play", 260); ok(p.form == "blazecrest", "as Emberclaw she becomes Blazecrest")

func book() -> void:
	await alone(); await put(-2, 38); g.flags.erase("fused_stormfin"); g.pause(true); g.hud.show_book(true); await process_frame; g.hud._book_pick("stormfin"); ok(g.hud.book_l.name.text == "?" and "Tidefin and Stormtail" in g.hud.book_l.grow.text, "the creature book hints at a fusion she has not made"); g.flags.fused_stormfin = true; g.hud.show_book(false); g.hud.show_book(true); g.hud.book_id = ""; g.hud._book_pick("stormfin"); ok(g.hud.book_l.name.text != "?" and "Thunder Spit" in g.hud.book_l.moves.text and "Storm and Water" in g.hud.book_l.lv.text, "and shows one she has"); g.hud.show_book(false); g.pause(false)
	g.flags.fusing = true; g.flags.erase("mix"); g.bonds.fill = 1.0; g.pause(true); g.hud.show_book(true); ok(g.hud.book_l.mix.visible, "once she can fuse the book has a Mix button"); g.hud._mix_mode(true); ok(g.hud.book_btn.fenna.disabled and g.hud.book_btn.blazecrest.disabled and not g.hud.book_btn.karstback.disabled and g.hud.book_l.fuse.disabled, "it takes creatures, not fusions"); for q: String in ["karstback", "clingtail", "lumisprite"]: g.hud._mix_pick(q)
	await process_frame; ok(g.hud.book_l.name.text == "Moss Lumishell" and not g.hud.book_l.fuse.disabled, "it shows what three would become (%s)" % g.hud.book_l.name.text); g.hud._mix_pick("lumisprite"); ok(g.hud.mix_l == ["karstback", "clingtail"] and g.flags.mix == "karstback+clingtail", "a second tap takes one out, and the choice is kept"); g.hud._mix_fuse(); ok(g.state == "fuse" and not g.hud.book.visible and not paused, "Fuse now closes the book and starts"); await wait(func() -> bool: return g.state == "play", 260); ok(g.bonds.fused.get("id", "") == "karstback+clingtail" and g.quests.made() > 0, "and there it is"); g.flags.erase("mix")

func olm() -> void:
	await alone(); g.move_to("village"); g.state = "play"; for f: String in ["won", "won2", "won3", "q_tree", "q_tree_done"]: g.flags[f] = true
	g.flags.tree = 3; g.flags.erase("fusing"); g.bonds.fill = 0; await tick(5); ok(g.quests.mark("olm") == "!", "with the tree in blossom Olm has news"); var v := g.villager("olm"); p.global_position = g.world.ground(v.position.x + 1.3, v.position.z + 1.3) + Vector3.UP * 0.3; await tick(12); g.act_on(); for i in 20: if g.state == "talk": g.talk_next(); await tick(2)
	ok(g.flags.has("fusing") and g.bonds.full(), "he teaches her to fuse and the tree fills the bond"); ok(g.quests.log_().any(func(r: Array) -> bool: return r[0] == "Two shapes, one heart"), "a task counts the fusions")
	g.throw("stonehorn"); g.throw("thornroot"); await tick(50); g.bonds.fuse(); await wait(func() -> bool: return g.state == "play", 260); ok(g.companion("grovehorn") != null, "under the tree Grovehorn is made"); g.travel("glade"); await wait(func() -> bool: return g.world.region == "glade" and g.state == "play", 400); ok(g.bonds.fused.is_empty() and g.out.is_empty(), "a waygate parts them")
	await two("emberclaw", "galecrest"); g.bonds.fill = 1.0; g.bonds.fuse(); await wait(func() -> bool: return g.state == "play", 260); g.fainted(); await wait(func() -> bool: return g.state == "play", 400); ok(p.form == "fenna" and g.bonds.fused.is_empty(), "fainting ends it cleanly")
	g.save_path = "user://bond_test.json"; g.flags.fused_blazecrest = true; g.save(); g.flags.erase("fused_blazecrest"); g.flags.erase("fusing"); g.load_game(); ok(g.flags.has("fused_blazecrest") and g.bonds.taught(), "the save remembers what she has learned"); DirAccess.remove_absolute(ProjectSettings.globalize_path(g.save_path)); g.save_path = ""

func _initialize() -> void:
	g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await tick(5); p = g.player; p.bot = {"move": Vector3.ZERO}; g.hud.title.visible = false; g.hud.play.visible = true; g.story.show = false; g.start(true); await tick(10); await all_in(); var want := OS.get_cmdline_user_args()
	for n in ["bond", "team", "fusing", "powers", "flying", "charging", "gifts", "view", "mixes", "moves", "swimming", "touch", "book", "olm"]:
		if want.is_empty() or n in want: print("-- " + n); await call(n); g.state = "play"
	print("BONDS %s (%d failed)" % ["PASSED" if fails == 0 else "FAILED", fails]); quit(fails)
