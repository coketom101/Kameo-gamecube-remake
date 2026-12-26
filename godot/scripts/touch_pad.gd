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
var held := {}  # finger index -> action

func setup(g: Game, h: Hud) -> void:
	game = g; hud = h; set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE; draw.connect(_paint)

func buttons() -> Array:
	var r := size.x - hud.inset.y; var b := size.y; var f := game.player.form if game.player else "fenna"
	var a := [["jump", Vector2(r - 100, b - 104), 62.0, "Jump", Color(0.45, 0.85, 0.55)], ["attack", Vector2(r - 236, b - 82), 50.0, {"fenna": "Bolt", "stonehorn": "Horn", "emberclaw": "Claw", "tidefin": "Bubble"}[f], Color(1, 0.82, 0.4)], ["dodge", Vector2(r - 84, b - 236), 40.0, "Dodge", Color(0.6, 0.8, 1)]]
	if f != "fenna": a.append(["special", Vector2(r - 212, b - 206), 50.0, {"stonehorn": "Charge", "emberclaw": "Flame", "tidefin": "Dive"}[f], Color(1, 0.5, 0.4)])
	a.append(["pause", Vector2(size.x * 0.5, 34), 26.0, "II", Color(0.8, 0.85, 0.9)])
	return a

func _input(e: InputEvent) -> void:
	if game.state != "play": _release_all(); return
	if e is InputEventScreenTouch:
		if e.pressed:
			for b in buttons():
				if e.position.distance_to(b[1]) < b[2] * 1.18: held[e.index] = b[0]; Input.action_press(b[0]); return
			for i in 4:
				if e.position.distance_to(hud.slots[i]) < 36: game.change(i); return
			if e.position.x < size.x * 0.45 and stick_id < 0: stick_id = e.index; origin = e.position; move = Vector2.ZERO
			elif look_id < 0: look_id = e.index
		else:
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
	held.clear(); stick_id = -1; look_id = -1; move = Vector2.ZERO

func _process(_dt: float) -> void: queue_redraw()

func _paint() -> void:
	var c := origin if stick_id >= 0 else Vector2(150 + hud.inset.x, size.y - 140); var a := 1.0 if stick_id >= 0 else 0.55
	draw_circle(c, 78, Color(0.05, 0.12, 0.15, 0.30 * a), true, -1, true); draw_arc(c, 78, 0, TAU, 48, Color(1, 0.95, 0.8, 0.45 * a), 3, true); draw_circle(c + move * 62, 34, Color(1, 0.95, 0.8, 0.55 * a), true, -1, true)
	for b in buttons():
		var on: bool = b[0] in held.values(); var k: Color = b[4]
		draw_circle(b[1], b[2], Color(0.05, 0.12, 0.15, 0.42) if not on else Color(k, 0.65), true, -1, true); draw_arc(b[1], b[2], 0, TAU, 48, Color(k, 0.9), 4, true)
		var fs := 22 if b[2] > 45 else 18; var w := hud.body.get_string_size(b[3], HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string_outline(hud.body, b[1] + Vector2(-w / 2, fs * 0.36), b[3], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 6, Color(0.04, 0.08, 0.1, 0.9)); draw_string(hud.body, b[1] + Vector2(-w / 2, fs * 0.36), b[3], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 0.98, 0.9))
