extends "res://tests/mechanics.gd"
## The story scenes: godot --headless --fixed-fps 60 -s tests/story.gd [-- name ...]
func wait(f: Callable, n: int) -> bool:
	for i in n:
		if f.call(): return true
		await physics_frame
	return f.call()
func on() -> bool: return g.state == "scene"
## Lets a scene run by itself and counts its shots and the lines that were shown.
func watch() -> Dictionary:
	var r := {"shots": 0, "lines": [], "t": 0, "inside": 0, "far": 0.0}; var was := -1
	while on() and r.t < 3000:
		if g.story.i != was: was = g.story.i; r.shots += 1; if g.hud.scene_txt.text != "": r.lines.append(g.hud.scene_txt.text)
		var c := g.cam.global_position; if c.y < g.world.height(c.x, c.z) - 0.05 and g.world.region != "canyon": r.inside += 1
		r.t += 1; await physics_frame
	return r
func clean(what: String) -> void:
	await tick(3); ok(g.state == "play" and g.story.cast.is_empty() and g.hud.play.visible and not g.hud.scene_root.visible and p.invuln <= 1.2, what + " leaves nothing behind")
func reset_() -> void: g.story.skip(); g.state = "play"; await clear(); p.set_form("fenna", false); p.hp = p.max_hp

func opening() -> void:
	g.state = "title"; g.hud.title.visible = true; g.hud._begin(true); await tick(2); ok(on() and not g.hud.play.visible, "a new game opens with a scene"); var at_ := p.global_position; p.bot = {"move": Vector3(0, 0, -1)}
	var r := await watch(); ok(r.shots == 5 and r.lines == Story.WORDS.opening, "five shots and four lines play by themselves (%d s)" % (r.t / 60)); ok(r.inside == 0, "the camera stays above the ground"); p.bot = {"move": Vector3.ZERO}; await clean("the opening"); ok(p.global_position.distance_to(at_) < 0.6, "Fenna stays where she is"); ok("Thorn cages" in g.hud.msg.text and g.hud.msg_box.visible, "then the first hint appears")
	g.save_path = "user://story_test0.json"; g.save(); g.state = "title"; g.hud._begin(false); await tick(2); ok(g.state == "play", "carrying on a saved game does not show it"); DirAccess.remove_absolute(ProjectSettings.globalize_path(g.save_path)); g.save_path = ""

func skipping() -> void:
	await reset_(); await put(0, 48); var n := [0]; g.story.opening(func() -> void: n[0] += 1); await tick(30); ok(on() and g.story.i == 0, "a scene is playing"); g.story.press(); ok(g.story.i == 0 and not g.hud.scene_typing(), "the first press writes out the line"); g.story.press(); ok(g.story.i == 1, "the next one goes on"); await tick(30)
	Input.action_press("pause"); await tick(2); Input.action_release("pause"); ok(not on() and n[0] == 1, "Esc drops the rest, and what follows still happens once"); await tick(4); ok(g.state == "play", "Esc does not open the pause menu as well")
	g.story.show = false; g.story.opening(func() -> void: n[0] += 1); ok(n[0] == 2 and not on(), "with scenes off the game goes straight on"); g.story.show = true

func touching() -> void:
	await reset_(); await put(0, 48); var pad := TouchPad.new(); g.hud.play.add_child(pad); pad.setup(g, g.hud); g.hud.touch = pad; g.touch_ui = true; await tick(3); g.story.opening(Callable()); await tick(30)
	var tap := func(at_: Vector2) -> void: var e := InputEventScreenTouch.new(); e.pressed = true; e.position = at_; pad._input(e); e = InputEventScreenTouch.new(); e.position = at_; pad._input(e)
	tap.call(Vector2(400, 300)); tap.call(Vector2(400, 300)); ok(g.story.i == 1, "two taps go to the next shot"); tap.call(Vector2(pad.size.x - 60, 34)); ok(not on(), "a tap on Skip ends it"); g.touch_ui = false; pad.queue_free(); await tick(2); g.hud.touch = null

func friend() -> void:
	await reset_(); g.flags.erase("scene_friend"); g.unlocked.erase("stonehorn"); await put(0, 48); g.rescue("stonehorn"); ok("stonehorn" in g.unlocked, "the creature is hers at once"); await tick(2); ok(on() and g.story.cast.size() == 2, "the first one freed steps up to Fenna"); var r := await watch(); ok(r.shots == 2 and r.inside == 0, "in two shots"); await clean("meeting it"); ok("joins you" in g.hud.ban_a.text, "then it joins")
	g.unlocked.erase("emberclaw"); g.rescue("emberclaw"); await tick(2); ok(not on(), "the second one joins without a scene"); await tick(5)

func bosses() -> void:
	for q: Array in [["glade", "maw", 12, 24.5], ["glade", "golem", -46, 35], ["canyon", "karst", 29.6, -46], ["ruins", "dusk", 0, -37.5]]:
		await reset_(); if g.world.region != q[0]: g.move_to(q[0]); g.state = "play"; await clear()
		for k: String in [q[1], "scene_" + q[1]]: g.flags.erase(k)
		if g.world.region == "canyon": g.flags.merge({"stakes": true, "sungate": true, "vent0": true, "vent1": true})
		if g.world.region == "ruins": g.flags.merge({"grown": true, "storm": true})
		for id: String in ["stonehorn", "emberclaw", "tidefin"]: if id not in g.unlocked: g.unlocked.append(id)
		await put(q[2], q[3]); var b: Node3D = {"maw": g.boss, "golem": g.golem, "karst": g.karst, "dusk": g.dusk}[q[1]]
		if not await wait(on, 200): b.wake(); await tick(2)
		ok(on() and g.foe_boss == b, "%s is met in a scene" % b.title); var r := await watch(); ok(r.shots == 2 and r.lines == Story.WORDS[q[1]] and r.inside == 0, "with its own two lines"); ok(g.state == "versus", "that leads into the face-off")
		ok(await wait(func() -> bool: return g.state == "play" and g.foe_boss == b and b.state not in ["asleep", "versus", "sleep"], 400), "and the fight starts"); await put(q[2], q[3] + 22 if q[0] != "canyon" else q[3]); g.state = "scene"; b.reset(); g.foe_boss = null; g.state = "play"; g.story.boss(b, func() -> void: g.state = "play"); ok(not on(), "a second try goes straight to the fight")

func freed() -> void:
	await reset_(); if g.world.region != "glade": g.move_to("glade"); g.state = "play"; await clear()
	g.unlocked.erase("prismgolem"); await put(-6, 44, "stonehorn"); g.golem.finish(); g.boss_won(g.golem); ok(await wait(on, 500), "after the fight the Prism Golem comes back without its thorns"); ok(p.form == "fenna" and g.story.cast.size() == 2, "and meets Fenna herself"); var r := await watch(); ok(r.shots == 2 and r.inside == 0, "in two shots"); await clean("meeting it"); ok("prismgolem" in g.unlocked, "then it joins her")

func stones() -> void:
	for q: Array in [["glade", "won", 2], ["canyon", "won2", 2], ["ruins", "won3", 2]]:
		await reset_(); g.flags.erase(q[1]); g.move_to(q[0]); g.state = "play"; await clear(); await tick(20); if q[0] == "canyon": p.set_form("karstback", false); await press({"special": true}); await tick(6); ok(p.charge_t > 0, "in the middle of a roll")
		g.win(); ok(p.form == "fenna" and p.charge_t <= 0, "Fenna is herself again"); ok(g.flags.has(q[1]), "the %s stone counts at once" % q[0]); await tick(2); ok(on(), "and Fenna holds it up"); var gate := g.story.shots.size() > 1 and g.world.region != "ruins"; if gate: var sh: Dictionary = g.story.shots[1]; ok(not g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(sh.la, sh.a, GladeWorld.SOLID)) and not g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(sh.la, sh.b, GladeWorld.SOLID)), "nothing stands before the gate")
		var r := await watch(); ok(r.shots == q[2] and r.lines == Story.WORDS["stone_" + q[0]] and r.inside == 0, "in %d shots" % r.shots); await clean("the stone"); ok("Heartstone recovered" in g.hud.ban_a.text, "then the news")

func growing() -> void:
	await reset_(); if g.world.region != "glade": g.move_to("glade"); g.state = "play"; await clear()
	g.grow["emberclaw"] = Elements.GROW[1] - 1 if Elements.GROW.size() > 1 else 3; await put(-2, 38, "emberclaw"); g._heat = 0; var s := g.stage("emberclaw"); var k := 0
	while g.stage("emberclaw") == s and k < 60: g.feed("emberclaw", p); k += 1
	await tick(2); ok(on(), "a creature that grows into a new shape gets a scene"); var r := await watch(); ok(r.shots == 2 and "has become" in r.lines[0], "with its new name: " + str(r.lines)); await clean("growing"); ok(p.form == "emberclaw", "Fenna still wears it")
	g._heat = 5.0; s = g.stage("emberclaw"); k = 0
	while g.stage("emberclaw") == s and k < 60: g.feed("emberclaw", p); k += 1
	await tick(1); ok(not on() and g.stage("emberclaw") > s, "in a fight it grows without one"); g._heat = 0

func ending() -> void:
	await reset_(); all_in_(); g.move_to("village"); g.state = "play"; for f: String in ["won", "won2", "won3", "q_tree"]: g.flags[f] = true
	g.flags.tree = 2; g.flags.erase("q_tree_done"); await clear(); await put(2, 1); await tick(10); g.quests._give_stone(3); await tick(2); ok(on(), "the last Heartstone brings the ending"); ok(g.flags.has("q_tree_done"), "and counts at once")
	var most := 0; var r := {"t": 0, "lines": [], "inside": 0}; var was := -1
	while on() and r.t < 3000:
		if g.story.i != was: was = g.story.i; r.lines.append(g.hud.scene_txt.text)
		most = maxi(most, g.story.cast.size()); var c := g.cam.global_position; if c.y < g.world.height(c.x, c.z): r.inside += 1
		r.t += 1; await physics_frame
	ok(r.lines == Story.WORDS.ending and r.inside == 0, "four lines round the tree (%d s)" % (r.t / 60)); ok(most >= g.unlocked.size(), "every creature she has freed is there (%d)" % (most - 1)); await clean("the ending"); ok("in blossom" in g.hud.ban_a.text, "then the news")
func all_in_() -> void: for page: Array in Forms.PAGES: for id: String in page: if id not in g.unlocked: g.unlocked.append(id)

func saving() -> void:
	await reset_(); g.flags.scene_maw = true; g.save_path = "user://story_test.json"; g.save(); g.flags.erase("scene_maw"); g.load_game(); ok(g.flags.has("scene_maw"), "the save remembers which scenes were seen"); DirAccess.remove_absolute(ProjectSettings.globalize_path(g.save_path)); g.save_path = ""

func _initialize() -> void:
	g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await tick(5); p = g.player; p.bot = {"move": Vector3.ZERO}; g.hud.title.visible = false; g.hud.play.visible = true; g.start(true); await tick(10); var want := OS.get_cmdline_user_args()
	for n in ["opening", "skipping", "touching", "friend", "bosses", "freed", "stones", "growing", "ending", "saving"]:
		if want.is_empty() or n in want: print("-- " + n); await call(n); g.state = "play"
	print("STORY %s (%d failed)" % ["PASSED" if fails == 0 else "FAILED", fails]); quit(fails)
