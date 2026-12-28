class_name Quests
extends RefCounted
## What the people of Rootholm say and ask for (original story). Everything a quest remembers is a flag in the save:
## q_x taken, q_x_ready done but not yet reported, q_x_done rewarded.

const NIB_AT := [Vector2(27.6, -21.4), Vector2(19.4, -43.4), Vector2(-1.2, -14.4)]
const NIB_CLUE := ["Somewhere that ought to smell of hot iron!", "Somewhere high, behind the big arms!", "Right behind the old lady's back!"]
const GIFTS := {"q_garden": "Tansy's honey cake: energy comes back faster", "q_seeds": "A garden where glow gathers", "q_forge": "Tempered lantern: Wisp Bolts hit harder", "q_mill": "A heart, and a rising wind by the mill", "q_nib": "Nib's nose: an arrow to the nearest glimmer mote", "q_bell": "Pearl's whistle: three creatures out at once", "q_tree": "The Great Tree in full blossom, and a heart"}
var game: Game

func _init(g: Game) -> void: game = g
func has(f: String) -> bool: return game.flags.has(f)
func set_(f: String) -> void: game.flags[f] = true
func carried() -> int: return int(has("won")) + int(has("won2")) + int(has("won3"))
func placed() -> int: return int(game.flags.get("tree", 0))
func nib_n() -> int: return int(game.flags.get("nib", 0))
func _open(q: String) -> bool: return has(q) and not has(q + "_done")

## "!" when somebody has something new to ask, "?" when they are waiting for Fenna to come back.
func mark(id: String) -> String:
	match id:
		"olm": return "!" if not has("q_tree") or (placed() >= 3 and not has("fusing")) else ("?" if carried() > placed() else "")
		"tansy": return "!" if not has("q_garden") or (has("q_garden_done") and not has("q_seeds")) else ("?" if (has("q_garden_ready") and not has("q_garden_done")) or (_open("q_seeds") and has("q_seeds_ready")) else "")
		"grumble": return "!" if not has("q_forge") or (has("q_forge_done") and not has("q_mill")) else ("?" if (_open("q_forge") and has("q_forge_ready")) or (_open("q_mill") and has("q_mill_ready")) else "")
		"nib": return "!" if not has("q_nib") else ""
		"pearl": return "!" if not has("q_bell") else ("?" if has("q_bell_ready") and not has("q_bell_done") else "")
	return ""

func made() -> int: return game.flags.keys().filter(func(k: String) -> bool: return k.begins_with("fused_")).size()
## The list on the Tasks page: [title, what to do, state] with state 0 open, 1 ready to report, 2 done.
func log_() -> Array:
	var l := []; var row := func(q: String, t: String, todo: String, ready: String) -> void:
		if has(q + "_done"): l.append([t, GIFTS[q], 2])
		elif has(q): l.append([t, ready if has(q + "_ready") else todo, 1 if has(q + "_ready") else 0])
	if has("q_tree_done"): l.append(["The Great Tree", GIFTS.q_tree, 2])
	elif has("q_tree"): l.append(["The Great Tree", "Show Olm the Heartstone you carry." if carried() > placed() else ["Bring Olm the Heartstone of Whisperwood Glade.", "Find the Heartstone of Sunfall Canyon, through the west gate.", "Find the Heartstone of Moonfall Ruins, through the east gate.", ""][clampi(placed(), 0, 3)], 1 if carried() > placed() else 0])
	if has("fusing"): var n := Bonds.FUSE.keys().filter(func(k: String) -> bool: return has("fused_" + k)).size(); l.append(["Two shapes, one heart", "Every great fusion found, and %d fusions made in all." % made() if n == Bonds.FUSE.size() else "Fill the bond and fuse two creatures or three. %d of %d great fusions found, %d made in all." % [n, Bonds.FUSE.size(), made()], 2 if n == Bonds.FUSE.size() else 0])
	row.call("q_garden", "Thorns in the pumpkins", "Beat the three Thornlings in Tansy's garden, in the south west.", "Tell Tansy that the garden is safe.")
	row.call("q_seeds", "The stubborn seeds", "Use Thornroot's Grow by the seed bed at the back of Tansy's garden.", "Show Tansy what has come up.")
	row.call("q_forge", "The cold forge", "Light Grumble's forge with fire. Emberclaw's Flame would do it.", "Tell Grumble that the forge is burning.")
	row.call("q_mill", "The stuck mill", "Blow the briars off the mill's sails with wind. Stand near the mill as Galecrest and use Soar.", "Tell Grumble that the mill is turning.")
	row.call("q_nib", "Hide and seek", "Find Nib. \"%s\"" % NIB_CLUE[mini(nib_n(), 2)], "")
	row.call("q_bell", "The bell in the pond", "Dive to the bottom of the pond as Tidefin and bring up the bell.", "Take the bell back to Pearl.")
	return l

## What someone says now, line by line, and what happens when they have said it.
func talk(id: String) -> Dictionary:
	match id:
		"olm": return _olm()
		"tansy": return _tansy()
		"grumble": return _grumble()
		"nib": return _nib()
	return _pearl()
func _say(id: String, lines: Array, then := Callable()) -> Dictionary: return {"id": id, "lines": lines, "then": then}

func _olm() -> Dictionary:
	if not has("q_tree"): return _say("olm", [["wave", "Ah, Fenna! Come here where I can see you. You have smoke in your hair and moss on your boots, so I take it the glade is free."], ["talk", "This is Rootholm, and the old lady behind me is the Great Tree. Three Heartstones used to sit in her trunk. The blight took them, and her leaves have been turning ever since."], ["cheer", "And you have brought one of them home! Come and talk to me again when you are ready to give it back to her."]] if carried() > 0 else [["wave", "Fenna! The Great Tree is fading. Bring me the glade's Heartstone, if you can find it."]], func() -> void: set_("q_tree"))
	if carried() > placed():
		var n := placed() + 1; var l := [["cheer", ["That green light! It is the glade's own Heartstone. Look up, look up!", "Blue as deep water. This one lit the Glowdeep before I was born.", "The moon's own stone. Now all three of them are home."][n - 1]]]
		if n == 3: l.append(["talk", "I have waited sixty years to see her in blossom. Thank you, Fenna."]); l.append(["talk", "I will tell you something odd. Before the blight, when two creatures stood close beneath this tree, their lights would lean together until you could not say where one ended. Two shapes, one heart. I wonder if she remembers how."])
		else: l.append(["talk", ["She is stirring already. The gate in the west leads to Sunfall Canyon. It should let you through now.", "Can you hear the bees? One stone is left. The gate in the east goes up to Moonfall Ruins, where it is always night."][n - 1]])
		return _say("olm", l, func() -> void: _give_stone(n))
	if placed() >= 3 and not has("fusing"):
		return _say("olm", [["talk", "Remember what I said, about two lights leaning together? I sat up all night with it, and she let me see. Stonehorn and Thornroot. Emberclaw and Galecrest. Tidefin and Stormtail. And there are more: your book of creatures knows who leans towards whom."], ["talk", "When your bond with them is full, do not send them out as two. Hold them both in one thought and let go."], ["cheer", "Two shapes, one heart! She has filled your bond so you can try it. It will not hold for ever, and that is as it should be."]], func() -> void: set_("fusing"); game.bonds.fill = 1.0; game.sfx("levelup", 0); game.hud.banner("Fusion", "With a full bond, %s turns two creatures into one." % ("the Fuse button" if game.touch_ui else "H"), Color(1, 0.78, 0.5)))
	if placed() >= 3: return _say("olm", [["idle", "Sit with me a while. The petals never land in the same place twice."]] if game.level("fenna") > 3 else [["talk", "Those glimmer motes you collect are old lantern light. The more of it you carry, the stronger your own magic grows."]])
	return _say("olm", [["talk", ["", "Sunfall Canyon lies through the western gate. Something heavy is said to sleep under it.", "The eastern gate goes up to Moonfall Ruins. Do not turn your back on the statues there."][placed()]], ["idle", "And talk to the others before you go. They all have their hands full, and they pay in useful things."]])
func _give_stone(n: int) -> void:
	game.flags.tree = n; var w := game.world as VillageWorld; w.bloom(n); var p: Vector3 = w.stones[n - 1].global_position; var c: Color = VillageWorld.STONES[n - 1]; game.sfx("heartstone", 0); game.sfx("levelup", -4); game.shake(0.3); Fx.sparkle(w, p, c, 90); Fx.ring(w, p, c, 6.0)
	for i in 4: game.spawn_bug(game.player.global_position + Vector3.UP).state = "trail"
	if n == 3: set_("q_tree_done"); game._hearts(); game.player.hp = game.player.max_hp; game.story.ending(func() -> void: game.hud.banner("The Great Tree is in blossom!", "All three Heartstones are home. Fenna gains a heart.", Color(1, 0.7, 0.85)))
	else: game.hud.banner("A Heartstone is home", "The Great Tree turns a little greener, and glow gathers round Fenna.", c)

func _tansy() -> Dictionary:
	if not has("q_garden"): return _say("tansy", [["sad", "Oh, not the pumpkins! Shoo! Fenna, there are three Thornlings digging up my garden, and they do not care one bit about my broom."], ["talk", "Could you chase them off? I will bake you something for the road."]], func() -> void: set_("q_garden"); game.sfx("menuselect"); guests())
	if _open("q_garden"):
		if not has("q_garden_ready"): return _say("tansy", [["sad", "They are still at it! Up by the fence, down by the big pumpkin bed, and one right behind the trees."]])
		return _say("tansy", [["cheer", "Listen to that. No digging!"], ["talk", "Here is a honey cake. It is my grandmother's recipe, and it puts the spring back in your step like nothing else."]], func() -> void: _reward("q_garden", "Honey cake!", "Fenna's energy comes back faster from now on."))
	if not has("q_seeds"): return _say("tansy", [["talk", "Since you are here: see that bed of old seeds behind my house? I water them, I sing to them, and they do nothing."], ["idle", "They came from the ruins up in the night country. I think they are waiting for a creature that makes things grow."]], func() -> void: set_("q_seeds"); if (game.world as VillageWorld).bed.grown: set_("q_seeds_ready"))
	if _open("q_seeds"):
		if not has("q_seeds_ready"): return _say("tansy", [["idle", "The seeds are still asleep. A creature from the ruins might know what they want."]])
		return _say("tansy", [["cheer", "Glowcaps! I have not seen glowcaps since I was as small as Nib."], ["talk", "The glow will come to them now, every day. Bring your creatures here whenever they are hungry."]], func() -> void: _reward("q_seeds", "Glow garden!", "Glow gathers in Tansy's garden now, ready to be eaten."); glow_garden())
	return _say("tansy", [["work", "Pumpkins on the left, turnips on the right, and not a thorn in sight."]])

func _grumble() -> Dictionary:
	if not has("q_forge"): return _say("grumble", [["talk", "Hmph. A smith with a cold forge. You may as well be a fish with a ladder."], ["sad", "The blight put it out, and my flint only makes it sulk. It wants real fire. The kind that comes out of something with teeth."]], func() -> void: set_("q_forge"); if (game.world as VillageWorld).forge.lit: set_("q_forge_ready"))
	if _open("q_forge"):
		if not has("q_forge_ready"): return _say("grumble", [["idle", "Still cold. You do have a fire creature, do you not? Point it at the forge and mind the thatch."]])
		return _say("grumble", [["cheer", "HA! Feel that! That is what a forge should sound like!"], ["work", "Hand me your lantern. A new collar here, a harder rim there. Now it will bite."]], func() -> void: _reward("q_forge", "Tempered lantern!", "Fenna's Wisp Bolts hit harder."))
	if not has("q_mill"): return _say("grumble", [["talk", "One more thing. The mill on the hill drives my big hammer, and its sails have not moved in weeks. Briars have grown all over them."], ["idle", "I am not climbing up there. A proper gust of wind would do it."]], func() -> void: set_("q_mill"); if (game.world as VillageWorld).mill_on: set_("q_mill_ready"))
	if _open("q_mill"):
		if not has("q_mill_ready"): return _say("grumble", [["idle", "It is quiet up on that hill. Too quiet. Have you got anything with wings?"]])
		return _say("grumble", [["cheer", "Hear that hammer? Boom. Boom. Like a heartbeat."], ["talk", "Speaking of which, I made you something. Wear it close."]], func() -> void: _reward("q_mill", "A heart of iron!", "Fenna gains a heart, and a wind rises beside the mill."))
	return _say("grumble", [["work", "Can not talk. Hammering."]] if randf() < 0.5 else [["idle", "If that lantern ever goes blunt, you know where I am."]])

func _nib() -> Dictionary:
	if not has("q_nib"): return _say("nib", [["cheer", "Fenna! Fenna! Fenna! Play hide and seek with me! Nobody here ever has time!"], ["talk", "You close your eyes and I hide. Three times, all right? First clue: %s" % NIB_CLUE[0]]], func() -> void: set_("q_nib"); hide_nib())
	if _open("q_nib"):
		var n := nib_n() + 1
		if n < 3: return _say("nib", [["cheer", ["You found me! It was my tail, was it not? It always sticks out.", "Again! How do you do that? I did not even giggle. Not much."][n - 1]], ["talk", "Close your eyes! Next clue: %s" % NIB_CLUE[n]]], func() -> void: game.flags.nib = n; hide_nib())
		return _say("nib", [["cheer", "Three times! You are the best seeker in all of Rootholm!"], ["talk", "I am good at finding things too. I can smell glimmer motes, you know. I will teach you how!"]], func() -> void: game.flags.nib = 3; _reward("q_nib", "Nib's nose!", "An arrow beside the mote counter points to the nearest glimmer mote."); nib_home())
	return _say("nib", [["fidget", "Did you know that Olm snores standing up?"]] if randf() < 0.5 else [["cheer", "Sniff, sniff. Motes! I can smell them from here!"]])

func _pearl() -> Dictionary:
	if not has("q_bell"): return _say("pearl", [["sad", "That is my bell down there, love. It slid off the jetty the night the blight came, and I am far too old to go in after it."], ["talk", "Every creature for miles used to come when it rang. If you know something that can breathe down there, I would be ever so grateful."]], func() -> void: set_("q_bell"); (game.world as VillageWorld).bell.visible = true)
	if _open("q_bell"):
		if not has("q_bell_ready"): return _say("pearl", [["idle", "It lies out in the deep part, past the end of the jetty. You can see it shining when the sun is right."]])
		return _say("pearl", [["cheer", "Oh, listen to it! Not a crack in it."], ["talk", "Take my old whistle, then. It has the same note. Two creatures at your side is well enough, but with this, a third will come."]], func() -> void: _reward("q_bell", "Pearl's whistle!", "Three creatures can be out of the pouch at once."))
	return _say("pearl", [["talk", "One at each side and one behind you. You look like a proper parade, love."]])

func _reward(q: String, a: String, b: String) -> void:
	set_(q + "_done"); game._hearts(); game.player.hp = game.player.max_hp; game.sfx("victory", 4); game.player.act("cheer", 1.4); Fx.sparkle(game.world, game.player.global_position + Vector3.UP, Color(1, 0.85, 0.45), 60); game.hud.banner(a, b, Color(1, 0.85, 0.45))

## The Thornlings in the garden. They do not come back once they are gone.
func guests() -> void:
	for q: Vector2 in VillageWorld.GARDEN: game.spawn_foe("thornling", game.world.ground(q.x, q.y)); game.enemies[-1].set_meta("guest", true)
func guest_down() -> void:
	if game.enemies.any(func(e: Variant) -> bool: return is_instance_valid(e) and e.has_meta("guest")): return
	ready_("q_garden", "The garden is safe. Tansy will want to know.")
func ready_(q: String, s: String) -> void:
	if has(q + "_ready"): return
	set_(q + "_ready"); game.save(); if has(q): game.sfx("rescue"); game.hud.say(s)

func hide_nib() -> void: game.hud.fade(func() -> void: put_nib())
func put_nib() -> void:
	var v := game.villager("nib"); if v == null: return
	var q: Vector2 = NIB_AT[mini(nib_n(), 2)]; v.place(q.x, q.y); v.state = "hide"; v.t = 3.0
func nib_home() -> void: var v := game.villager("nib"); if v: v.state = "walk"; v.stop = 0; v.place(-1.2 if v.position.z < -12 else v.position.x, v.position.z)
func glow_garden() -> void:
	for i in 5: var a := i * TAU / 5; var p: Vector3 = game.world.bed.p + Vector3(cos(a) * 1.5, 1.2, sin(a) * 1.5); game.world.bugs_at.append([p.x, p.z]); game.spawn_bug(p, game.world.bugs_at.size() - 1)

## What happens in the village while Fenna walks about.
func tick(_dt: float) -> void:
	var w := game.world as VillageWorld; var p := game.player.global_position
	if w.bell.visible and w.bell.global_position.distance_to(p + Vector3.UP * 0.4) < 1.7: w.bell.visible = false; Fx.sparkle(w, w.bell.global_position, Color(1, 0.85, 0.45), 40); ready_("q_bell", "Fenna has the bell! Pearl is waiting by the jetty.")
## A gust of wind; near the mill it frees the sails.
func wind(p: Vector3) -> void:
	var w := game.world as VillageWorld; if w.mill_on or Vector2(p.x, p.z).distance_to(VillageWorld.MILL) > 11.0: return
	w.turn_mill(); game.sfx("whirl", 0); game.shake(0.25); set_("mill_on"); ready_("q_mill", "The mill is turning again!"); game.save()
func forge_lit() -> void: game.sfx("flame", 2); set_("forge_on"); ready_("q_forge", "The forge is roaring! Grumble will want to hear about this."); game.save()

## A village fresh from the disk, as the save says it should be.
func restore() -> void:
	var w := game.world as VillageWorld; w.bloom(placed(), true)
	if has("forge_on"): w.light_forge()
	if has("mill_on"): w.turn_mill(true)
	if has("q_seeds_ready"): w.grow(true)
	if has("q_seeds_done"): glow_garden()
	if _open("q_bell") and not has("q_bell_ready"): w.bell.visible = true
	if _open("q_garden") and not has("q_garden_ready"): guests()
	if _open("q_nib"): put_nib()
