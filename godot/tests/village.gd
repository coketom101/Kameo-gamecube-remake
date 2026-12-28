extends "res://tests/mechanics.gd"
## Rootholm, mechanic by mechanic: godot --headless --fixed-fps 60 -s tests/village.gd [-- name ...]
var vw: VillageWorld
func wait(f: Callable, n: int) -> bool:
	for i in n:
		if f.call(): return true
		p.invuln = maxf(p.invuln, 0.5); await physics_frame
	return f.call()
func fresh(keep := {}) -> void:  # the village as it is before anybody has asked for anything
	for f: String in g.flags.keys(): if f.begins_with("q_") or f in ["tree", "nib", "mill_on", "forge_on"]: g.flags.erase(f)
	g.flags.merge(keep, true); g.move_to("village"); vw = g.world as VillageWorld; g.state = "play"; await tick(5)
func enter(to: String) -> void: var q: Dictionary = g.world.gates.filter(func(o: Dictionary) -> bool: return o.to == to)[0]; g.gate_cd = 0; p.global_position = q.p + Vector3.UP * 0.3; p.velocity = Vector3.ZERO; p.bot = {"move": Vector3.ZERO}
func arrives(id: String) -> bool: return await wait(func() -> bool: return g.world.region == id and g.state == "play", 400)
func meet(id: String) -> void: var v := g.villager(id); p.global_position = g.world.ground(v.position.x + 1.3, v.position.z + 1.3) + Vector3.UP * 0.3; p.velocity = Vector3.ZERO; await tick(12)
func say(id: String) -> int:  # walk up, talk to the end; how many lines there were
	await meet(id); g.act_on(); if g.state != "talk": return 0
	var n: int = g.chat.lines.size()
	for i in 40:
		if g.state != "talk": break
		g.talk_next(); await tick(2)
	await tick(3); return n

func gates() -> void:
	g.flags.erase("won"); g.flags.erase("won2"); g.move_to("glade"); await tick(5); enter("village"); await tick(20); ok(g.world.region == "glade", "the glade's waygate sleeps without its Heartstone"); g.flags["won"] = true; enter("village"); ok(await arrives("village"), "then it leads to Rootholm"); await tick(30)
	ok(p.is_on_floor() and p.global_position.distance_to(g.world.gates[0].p) < 6, "Fenna steps out of the south gate"); ok(g.folk.size() == 5 and g.boss == null and g.karst == null, "five people live here and no boss does"); await tick(400); ok(g.tune == "village", "the village has its own tune (%s)" % g.tune)
	enter("ruins"); await tick(20); ok(g.world.region == "village", "the east gate sleeps"); enter("canyon"); ok(await arrives("canyon"), "the west gate leads to the canyon"); await tick(20); ok(g.folk.is_empty() and g.karst != null, "where Karstback is and the villagers are not"); enter("village"); ok(await arrives("village"), "and back")
	await tick(20); ok(p.global_position.distance_to(g.world.gates[1].p) < 6, "through the same gate"); g.flags["won2"] = true; enter("ruins"); ok(await arrives("ruins"), "the east gate leads to the ruins"); enter("village"); ok(await arrives("village"), "and back"); await tick(20); ok(p.global_position.distance_to(g.world.gates[2].p) < 6, "through the same gate"); enter("glade"); ok(await arrives("glade"), "the south gate leads to the glade")

func talk() -> void:
	await fresh(); var v := g.villager("tansy"); await meet("tansy"); ok(g.who_near() == v, "Tansy is close enough to talk to"); await press({}); Input.action_press("catch"); await tick(3); Input.action_release("catch"); await tick(2); ok(g.state == "talk" and g.hud.chat_root.visible and not g.hud.play.visible, "the Catch button starts a talk"); ok(g.hud.chat_typing(), "the words are typed out"); var at := p.global_position
	p.bot = {}; Input.action_press("right"); await tick(40); ok(p.global_position.distance_to(at) < 0.3, "Fenna stands still while they talk"); Input.action_release("right"); p.bot = {"move": Vector3.ZERO}; var d := p.global_position - v.global_position; ok(absf(wrapf(v.yaw - atan2(-d.x, -d.z), -PI, PI)) < 0.4, "and Tansy turns to her")
	g.talk_next(); ok(not g.hud.chat_typing() and g.chat.i == 0, "a press finishes the line"); Input.action_press("jump"); await tick(3); Input.action_release("jump"); ok(g.chat.get("i", 0) == 1, "the next press goes on"); for i in 6: g.talk_next()
	ok(g.state == "play" and g.hud.play.visible and not g.hud.chat_root.visible, "and at the end play goes on"); await put(0, 30); ok(g.who_near() == null, "nobody is near on the road"); await meet("grumble"); p.set_form("stonehorn"); g.act_on(); ok(p.form == "fenna" and g.state == "talk", "a creature turns back into Fenna to talk"); for i in 9: g.talk_next()
	var far := g.villager("nib").position; await put(0, 45); ok(await wait(func() -> bool: return g.villager("nib").position.distance_to(far) > 1.5, 1500), "Nib runs about when left alone")
	for id: String in Villager.WHO: ok(CharModel.make(id).has_clip("talk") and g.villager(id).position.y > 0.3, "%s has moves of their own and stands on dry land" % id)

func garden() -> void:
	await fresh(); await clear(); ok(g.quests.mark("tansy") == "!", "Tansy has something to ask"); await say("tansy"); ok(g.flags.has("q_garden") and g.enemies.size() == 3, "three Thornlings dig in her garden"); ok(g.quests.mark("tansy") == "", "nothing to report yet"); await say("tansy"); ok(not g.flags.has("q_garden_done"), "she is not fooled")
	g.caught["thornling"] = 1; for e in g.enemies.duplicate(): e.damage(99, Vector3.FORWARD, "stonehorn")
	await tick(5); ok(g.flags.has("q_garden_ready") and g.quests.mark("tansy") == "?", "beating them is noticed"); ok(g.respawn.is_empty(), "and they do not come back"); await say("tansy"); ok(g.flags.has("q_garden_done"), "Tansy pays with a honey cake"); await put(0, 30); p.energy = 0; await tick(60); var fast := p.energy; g.flags.erase("q_garden_done"); p.energy = 0; await tick(60); ok(fast > p.energy * 1.3, "energy comes back faster (%.2f against %.2f)" % [fast, p.energy]); g.flags["q_garden_done"] = true

func seeds() -> void:
	await fresh({"q_garden": true, "q_garden_ready": true, "q_garden_done": true}); await clear(); await say("tansy"); ok(g.flags.has("q_seeds"), "Tansy tells of her seed bed"); await put(-30, 23.5, "thornroot"); await press({"special": true}); await tick(20); ok(vw.bed.grown and g.flags.has("q_seeds_ready"), "Grow wakes it"); await clear(); await say("tansy"); await tick(5); ok(g.flags.has("q_seeds_done") and g.bugs.size() == 5, "glow comes to live there (%d)" % g.bugs.size())

func forge() -> void:
	await fresh(); await say("grumble"); ok(g.flags.has("q_forge"), "Grumble wants fire"); var f: Vector3 = vw.forge.p; await put(f.x - 2.4, f.z - 3.0, "emberclaw"); face(f)
	for i in 200: p.energy = 1; face(f); p.bot = {"move": Vector3.ZERO, "special_hold": true}; await physics_frame; if vw.forge.lit: break
	p.bot = {"move": Vector3.ZERO}; ok(vw.forge.lit and g.flags.has("q_forge_ready"), "Emberclaw's breath lights the forge"); await put(0, 40); face(Vector3(0, 0, 20)); g.bolts.clear(); await press({"attack": true}); await tick(12); var n: int = g.bolts[0].d if not g.bolts.is_empty() else -1
	await say("grumble"); ok(g.flags.has("q_forge_done"), "Grumble tempers the lantern"); await put(0, 40); face(Vector3(0, 0, 20)); g.bolts.clear(); await press({"attack": true}); await tick(12); ok(not g.bolts.is_empty() and g.bolts[0].d == n + 1, "bolts hit for %d instead of %d" % [n + 1, n])

func mill() -> void:
	await fresh({"q_forge": true, "q_forge_ready": true, "q_forge_done": true}); g._hearts(); var h := p.max_hp; await say("grumble"); ok(g.flags.has("q_mill"), "Grumble tells of the mill"); var a := vw.sails.rotation.z; await tick(60); ok(absf(vw.sails.rotation.z - a) < 0.05 and vw.lift(vw.ground(12, -37)) == 0.0, "its sails hang still and there is no wind")
	await put(15, -33, "galecrest"); p.energy = 1; await press({"special": true}); await tick(30); ok(vw.mill_on, "Soar blows the briars off"); var b := vw.sails.transform.basis; await tick(200); ok(b.x.angle_to(vw.sails.transform.basis.x) > 0.2, "the sails turn"); await put(12, -37); p.bot = {"move": Vector3.ZERO, "hold": true}; var y := p.global_position.y; await press({"jump": true, "hold": true})
	for i in 150: p.bot = {"move": Vector3.ZERO, "hold": true}; await physics_frame
	ok(p.global_position.y > y + 5, "the rising wind carries a gliding Fenna %.1f m up" % (p.global_position.y - y)); await say("grumble"); ok(g.flags.has("q_mill_done") and p.max_hp == h + 2, "and Grumble gives her a heart")

func nib() -> void:
	await fresh(); await say("nib"); ok(await wait(func() -> bool: return g.villager("nib").state == "hide", 200), "Nib hides")
	for i in 3:
		await tick(120); var v := g.villager("nib"); ok(Vector2(v.position.x, v.position.z).distance_to(Quests.NIB_AT[i]) < 0.1, "hiding place %d" % (i + 1)); ok(not v.mark.visible, "with nothing to give him away"); var n := await say("nib"); ok(n == 2, "Fenna finds him")
	ok(g.flags.has("q_nib_done") and g.villager("nib").state != "hide", "after three times he teaches her his trick"); await put(0, 30); await tick(5); ok(await wait(func() -> bool: var o: Vector3 = g.villager("nib").position; return Vector2(o.x + 9.6, o.z - 6.4).length() < 1.0, 1800), "and he runs home to the well")

func bell() -> void:
	await fresh(); await say("pearl"); ok(vw.bell.visible, "the bell lies in the pond"); var q := vw.bell.global_position; ok(q.y < -2.0, "in the deep part (%.1f m)" % q.y); p.set_form("fenna"); p.global_position = Vector3(q.x, 0.2, q.z); await tick(60); ok(not g.flags.has("q_bell_ready"), "out of reach for Fenna at the surface")
	p.set_form("tidefin"); p.global_position = Vector3(q.x, -0.2, q.z + 1.5); await tick(20); await press({"special": true})
	for i in 400: var d := q - p.global_position; d.y = 0; p.bot = {"move": d.limit_length(1.0)}; await physics_frame; if g.flags.has("q_bell_ready"): break
	p.bot = {"move": Vector3.ZERO}; ok(g.flags.has("q_bell_ready"), "Tidefin dives down to it"); await say("pearl"); ok(g.flags.has("q_bell_done"), "Pearl gives her the whistle"); await put(0, 38); await clear()
	for id: String in ["emberclaw", "tidefin", "clingtail"]: g.throw(id); await tick(30)
	ok(g.out.size() == 3, "three creatures are out at once (%d)" % g.out.size()); p.bot = {"move": Vector3(0, 0, 1)}; await tick(100); p.bot = {"move": Vector3.ZERO}; await tick(90); ok(g.out.all(func(c: Companion) -> bool: return c.global_position.distance_to(p.global_position) < 6), "and all follow her"); var s := g.out[0].global_position.distance_to(g.out[2].global_position); ok(s > 0.8, "each in its own place (%.1f m apart)" % s)
	await clear(); g.pouch_auto(); await tick(40); ok(g.out.size() == 3, "one tap on Pouch throws three"); await clear()

func tree() -> void:
	for k: String in ["won", "won2", "won3", "fusing"]: g.flags.erase(k)
	await fresh({"won": true}); g._hearts(); var h := p.max_hp; await say("olm"); ok(g.quests.mark("olm") == "?" and vw.blossoms.multimesh.visible_instance_count == 0, "Olm waits for the first Heartstone and the tree is bare of blossom")
	for i in 3:
		g.flags[["won", "won2", "won3"][i]] = true; await say("olm"); await tick(200); ok(g.quests.placed() == i + 1 and vw.stones[i].visible and vw.blossoms.multimesh.visible_instance_count == 300 * (i + 1), "Heartstone %d brings %d blossoms" % [i + 1, 300 * (i + 1)])
	ok(p.max_hp == h + 2 and g.flags.has("q_tree_done"), "the last one gives a heart"); ok(g.quests.mark("olm") == "!", "and Olm has something to teach"); await say("olm"); ok(g.flags.has("fusing"), "which is how to fuse"); ok(g.quests.mark("olm") == "" and await say("olm") == 1, "and then Olm is content")

func tasks() -> void:
	await fresh(); g.flags.erase("fusing"); g.pause(true); g.hud.show_tasks(true); ok(g.hud.task_list.get_child_count() == 1, "the Tasks page starts empty"); g.pause(false); await tick(2)
	for id: String in ["tansy", "grumble", "pearl"]: await say(id)
	g.flags["q_bell_ready"] = true; g.pause(true); g.hud.show_tasks(true); await process_frame; await process_frame; ok(g.hud.task_list.get_child_count() == 3 and g.quests.log_().any(func(q: Array) -> bool: return q[2] == 1), "it lists three tasks, one of them ready to report"); g.pause(false); ok(not g.hud.tasks.visible, "it closes with the menu"); await clear()

func touch() -> void:
	await fresh(); await put(0, 40); var t := TouchPad.new(); g.hud.play.add_child(t); t.setup(g, g.hud); await tick(2); ok(not t.buttons().any(func(b: Array) -> bool: return b[3] == "Talk"), "no Talk button on the road"); await meet("pearl"); ok(t.buttons().any(func(b: Array) -> bool: return b[3] == "Talk" and b[0] == "catch"), "one appears beside Pearl")
	g.act_on(); await tick(3); for i in 8: var e := InputEventScreenTouch.new(); e.pressed = true; e.position = Vector2(300, 300); t._input(e); await tick(2)
	ok(g.state == "play" and g.flags.has("q_bell"), "tapping anywhere goes through the talk"); t.queue_free(); await tick(2)

func saves() -> void:
	for f: String in ["won", "won2", "won3", "q_tree", "q_tree_done", "q_garden", "q_forge", "q_forge_ready", "forge_on", "q_mill", "mill_on", "q_seeds", "q_seeds_ready", "q_seeds_done", "q_nib", "q_bell"]: g.flags[f] = true
	g.flags["tree"] = 2; g.flags["nib"] = 1; for f: String in ["q_garden_ready", "q_garden_done", "q_bell_ready", "q_bell_done"]: g.flags.erase(f)
	g.move_to("village"); await put(-8, 12); p.safe = p.global_position; g.save_path = "user://village_test_%d.json" % OS.get_process_id(); p.set_form("fenna", false); ok(CharModel.outfit == "trail", "Fenna starts in her green trail coat"); g.next_outfit(); await tick(2); ok(CharModel.outfit == "dawn" and p.model.anim.has_animation("run"), "she changes into her festival tunic"); g.save(); CharModel.outfit = "trail"; var g2: Game = load("res://main.tscn").instantiate(); g2.save_path = g.save_path; root.add_child(g2); await tick(3); g2.load_game(); await tick(5); ok(CharModel.outfit == "dawn", "and still wears it after loading"); var w := g2.world as VillageWorld
	ok(w != null and w.forge.lit and w.mill_on and w.bed.grown and w.bell.visible and w.stones[1].visible and not w.stones[2].visible, "a save brings the village back as it was"); ok(g2.enemies.filter(func(e: Foe) -> bool: return e.has_meta("guest")).size() == 3 and g2.villager("nib").state == "hide", "with the Thornlings in the garden and Nib in hiding"); g2.queue_free(); await tick(3); DirAccess.remove_absolute(ProjectSettings.globalize_path(g.save_path)); g.save_path = ""
	var g3: Game = load("res://main.tscn").instantiate(); g3.save_path = ""; root.add_child(g3); await tick(3); g3.start_at("village"); await tick(5); ok(g3.world.region == "village" and "duskwarden" in g3.unlocked and g3.flags.has("won3"), "the title's Rootholm button starts there with every creature"); g3.queue_free(); await tick(3)

func _initialize() -> void:
	g = load("res://main.tscn").instantiate(); g.save_path = ""; root.add_child(g); await tick(5); p = g.player; p.bot = {"move": Vector3.ZERO}; g.hud.title.visible = false; g.hud.play.visible = true; g.story.show = false; g.start(true); await tick(10); var want := OS.get_cmdline_user_args()
	for id: String in Forms.S: if id != "fenna" and not Bonds.is_fused(id): g.rescue(id, true)
	for k: String in ["won", "won2", "won3"]: g.flags[k] = true
	for n in ["gates", "talk", "garden", "seeds", "forge", "mill", "nib", "bell", "tree", "tasks", "touch", "saves"]:
		if want.is_empty() or n in want: print("-- " + n); await call(n); g.state = "play"
	print("VILLAGE %s (%d failed)" % ["PASSED" if fails == 0 else "FAILED", fails]); quit(fails)
