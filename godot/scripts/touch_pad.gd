class_name TouchPad
extends Control
## On-screen controls for phones: a floating stick on the left, camera drag on the right, action buttons, tappable portraits.

var game: Game
var hud: Hud
var move := Vector2.ZERO
var look := Vector2.ZERO
var stick_id := -1
var look_id := -1
var origin := Vector2.ZERO
var slot_id := -1  # a finger resting on a portrait: tap changes, holding throws
var slot_i := 0
var slot_t := 0.0
var held := {}  # finger index -> action

func setup(g: Game, h: Hud) -> void:
	game = g; hud = h; set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE; draw.connect(_paint)

func buttons() -> Array:
	var r := size.x - hud.inset.y; var b := size.y; var f := game.player.kind if game.player else "fenna"; var full_ := game.player.form if game.player else "fenna"
	var a := [["jump", Vector2(r - 100, b - 104), 62.0, "Jump", Color(0.45, 0.85, 0.55)], ["attack", Vector2(r - 236, b - 82), 50.0, {"fenna": "Bolt", "stonehorn": "Fists", "emberclaw": "Claw", "tidefin": "Bubble", "clingtail": "Tongue", "galecrest": "Dart", "magmaback": "Fist", "lumisprite": "Glint", "bramblemaw": "Bite", "prismgolem": "Fists", "burrowfang": "Claws", "frostmaw": "Claws", "karstback": "Slam", "thornroot": "Fists", "stormtail": "Shock", "duskwarden": "Glaive", "blazecrest": "Talons", "grovehorn": "Slam", "stormfin": "Spit", "forgefang": "Claws", "auroramane": "Claws", "briardrake": "Snap", "bastionback": "Fists", "stormwarden": "Glaive"}[f], Color(1, 0.82, 0.4)], ["dodge", Vector2(r - 84, b - 236), 40.0, "Dodge", Color(0.6, 0.8, 1)]]
	a.append(["pouch", Vector2(r - 350, b - 92), 42.0, "Recall" if game.out.size() > 0 else "Pouch", Color(0.85, 0.6, 1)]); a.append(["lock", Vector2(r - 70, b - 340), 32.0, "Lock", Color(1, 0.9, 0.45)])
	if game.who_near(): a.append(["catch", Vector2(r - 340, b - 206), 54.0, "Talk", Color(0.75, 1, 0.75)])
	if game.can_catch(): a.append(["catch", Vector2(r - 340, b - 206), 54.0, "Catch!", Color(1, 0.93, 0.5)])
	if f not in ["fenna", "clingtail"]: a.append(["special", Vector2(r - 212, b - 206), 50.0, {"stonehorn": "Charge", "emberclaw": "Flame", "tidefin": "Dive", "galecrest": "Soar", "magmaback": "Bomb", "lumisprite": "Flare", "bramblemaw": "Breath", "prismgolem": "Row", "burrowfang": "Rise" if game.player.burrow > 0 else "Burrow", "frostmaw": "Frost", "karstback": "Roll", "thornroot": "Grow", "stormtail": "Spark", "duskwarden": "Step", "blazecrest": "Breath", "grovehorn": "Charge", "stormfin": "Surge", "forgefang": "Rise" if game.player.burrow > 0 else "Burrow", "auroramane": "Breath", "briardrake": "Breath", "bastionback": "Charge", "stormwarden": "Step"}[f], Color(1, 0.5, 0.4)])
	var lv := game.level(full_); if lv >= 3: a.append(["power", Vector2(r - 440, b - 176), 38.0, "Power", Color(0.55, 0.8, 1)])
	if game.player and game.player.powers().size() > 1: a.append(["swap", Vector2(r - 440, b - 250), 27.0, "Swap", Color(0.7, 0.85, 1)])
	if lv >= 6: a.append(["ultra", Vector2(r - 160, b - 318), 40.0, "Ultra", Color(1, 0.85, 0.35) if game.player.energy >= 0.95 else Color(0.5, 0.5, 0.5)])
	if game.bonds.full() and (not game.out.is_empty() or not game.pouch().is_empty()): a.append(["team", Vector2(r - 456, b - 74), 42.0, "Team!", Color(1, 0.6, 0.85)])
	var of := game.bonds.offer(); if of != "": a.append(["fuse", Vector2(r - 545, b - 146), 44.0, of, Color(1, 0.78, 0.35)])
	a.append(["pause", Vector2(size.x * 0.5, 34), 26.0, "II", Color(0.8, 0.85, 0.9)])
	return a

func _input(e: InputEvent) -> void:
	if game.state == "card" and e is InputEventScreenTouch and e.pressed: game.close_card(); return
	if game.state == "talk":
		_release_all(); if e is InputEventScreenTouch and e.pressed: game.talk_next()
		return
	if game.state == "scene":
		_release_all()
		if e is InputEventScreenTouch and e.pressed:
			if e.position.x > size.x - 210 - hud.inset.y and e.position.y < 80: game.story.skip()
			else: game.story.press()
		return
	if game.state != "play" and game.state != "vortex": _release_all(); return
	if game.state == "vortex" and e is InputEventScreenTouch and e.pressed and stick_id < 0: stick_id = e.index; origin = e.position; move = Vector2.ZERO; return
	if e is InputEventScreenTouch:
		if e.pressed:
			for b in buttons():
				if e.position.distance_to(b[1]) < b[2] * 1.18: held[e.index] = b[0]; Input.action_press(b[0]); return
			for i in 4:
				if e.position.distance_to(hud.slots[i]) < 36:
					if game.pouch_t >= 0: game.pouch_t = 99.0; game.throw_slot(i)
					else: slot_id = e.index; slot_i = i; slot_t = 0.0
					return
			if game.pages().size() > 1 and e.position.distance_to((hud.slots[0] + hud.slots[2]) / 2) < 24: game.turn_page(); return
			if e.position.x < size.x * 0.45 and stick_id < 0: stick_id = e.index; origin = e.position; move = Vector2.ZERO
			elif look_id < 0: look_id = e.index
		else:
			if e.index == slot_id: slot_id = -1; if slot_t < 0.35: game.change(slot_i)
			if held.has(e.index): Input.action_release(held[e.index]); held.erase(e.index)
			if e.index == stick_id: stick_id = -1; move = Vector2.ZERO
			if e.index == look_id: look_id = -1
	elif e is InputEventScreenDrag:
		if e.index == stick_id:
			var d: Vector2 = e.position - origin; if d.length() > 74: origin = e.position - d.normalized() * 74; d = e.position - origin
			move = d / 74 if d.length() > 9 else Vector2.ZERO
		elif e.index == look_id: look += e.relative

func _release_all() -> void:
	for k in held: Input.action_release(held[k])
	held.clear(); stick_id = -1; look_id = -1; slot_id = -1; move = Vector2.ZERO

func _process(dt: float) -> void:
	queue_redraw(); if slot_id < 0 or slot_t >= 0.35: return
	slot_t += dt; if slot_t >= 0.35: game.throw_slot(slot_i)

func _paint() -> void:
	var c := origin if stick_id >= 0 else Vector2(150 + hud.inset.x, size.y - 140); var a := 1.0 if stick_id >= 0 else 0.55
	draw_circle(c, 78, Color(0.05, 0.12, 0.15, 0.30 * a), true, -1, true); draw_arc(c, 78, 0, TAU, 48, Color(1, 0.95, 0.8, 0.45 * a), 3, true); draw_circle(c + move * 62, 34, Color(1, 0.95, 0.8, 0.55 * a), true, -1, true)
	if game.player and game.player.powers().size() > 1: var nm: String = game.player.chosen().n; var nw := hud.body.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x; var np := Vector2(size.x - hud.inset.y - 440 - nw / 2, size.y - 286); draw_string_outline(hud.body, np, nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 6, Color(0.04, 0.08, 0.1, 0.9)); draw_string(hud.body, np, nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Color(0.8, 0.92, 1))
	for b in buttons():
		var on: bool = b[0] in held.values(); var k: Color = b[4]
		draw_circle(b[1], b[2], Color(0.05, 0.12, 0.15, 0.42) if not on else Color(k, 0.65), true, -1, true); draw_arc(b[1], b[2], 0, TAU, 48, Color(k, 0.9), 4, true)
		var fs := 22 if b[2] > 45 else 18; var w := hud.body.get_string_size(b[3], HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string_outline(hud.body, b[1] + Vector2(-w / 2, fs * 0.36), b[3], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 6, Color(0.04, 0.08, 0.1, 0.9)); draw_string(hud.body, b[1] + Vector2(-w / 2, fs * 0.36), b[3], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 0.98, 0.9))
