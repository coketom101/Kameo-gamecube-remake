class_name Hud
extends CanvasLayer
## Portrait, hearts, energy ring, creature slots, messages, title and pause.

var game: Game
var root := Control.new()
var play := Control.new()
var title := Control.new()
var menu := Control.new()
var portraits := {}
var vp: SubViewport
var body: Font
var fancy: Font
var msg := Label.new(); var msg_box := PanelContainer.new(); var msg_t := 0.0; var msg_full := ""; var msg_n := 0.0
var card := Label.new()
var ban := VBoxContainer.new(); var ban_a := Label.new(); var ban_b := Label.new()
var black := ColorRect.new()
var water := ColorRect.new()
var disc: Control
var pop := 0.0
var hearts: Texture2D = preload("res://assets/textures/hearts.png")
var touch: TouchPad
var inset := Vector2.ZERO  # notch / rounded corner margin
var slots: Array[Vector2] = [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]
var _tw: Tween

func setup(g: Game) -> void:
	game = g; layer = 5; body = load("res://assets/fonts/fredoka-latin-600-normal.woff2"); fancy = load("res://assets/fonts/berkshire-swash-latin-400-normal.woff2")
	root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root)
	for c: Control in [water, play, title, menu, black]: c.set_anchors_preset(Control.PRESET_FULL_RECT); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(c)
	water.color = Color(0.02, 0.32, 0.42, 0.38); water.visible = false; black.color = Color.BLACK
	create_tween().tween_property(black, "color:a", 0.0, 1.2)
	_portrait_scene()
	disc = Control.new(); disc.set_anchors_preset(Control.PRESET_FULL_RECT); disc.mouse_filter = Control.MOUSE_FILTER_IGNORE; disc.draw.connect(_draw_hud); play.add_child(disc)
	var st := StyleBoxFlat.new(); st.bg_color = Color(0.04, 0.09, 0.12, 0.72); st.set_corner_radius_all(18); st.set_border_width_all(2); st.border_color = Color(0.95, 0.78, 0.40, 0.8); st.content_margin_left = 26; st.content_margin_right = 26; st.content_margin_top = 12; st.content_margin_bottom = 12
	msg_box.add_theme_stylebox_override("panel", st); msg_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); msg_box.offset_left = -360; msg_box.offset_right = 360; msg_box.offset_top = -112; msg_box.offset_bottom = -28; msg_box.visible = false; play.add_child(msg_box)
	_lab(msg, 23, body); msg.autowrap_mode = TextServer.AUTOWRAP_WORD; msg.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; msg.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; msg_box.add_child(msg)
	_lab(card, 58, fancy); card.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); card.offset_left = -500; card.offset_right = 500; card.offset_top = 130; card.offset_bottom = 220; card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; card.modulate.a = 0; play.add_child(card)
	ban.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); ban.offset_left = -500; ban.offset_right = 500; ban.offset_top = 150; ban.modulate.a = 0; play.add_child(ban)
	_lab(ban_a, 48, fancy); _lab(ban_b, 24, body); for l in [ban_a, ban_b]: l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; ban.add_child(l)
	if game.touch_ui: _safe_area(); touch = TouchPad.new(); play.add_child(touch); touch.setup(game, self)
	_title(); menu.visible = false; play.visible = false; _pause_ui()

func _lab(l: Label, size: int, f: Font, c := Color(1, 0.97, 0.88)) -> void:
	l.add_theme_font_override("font", f); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_outline_color", Color(0.05, 0.10, 0.12, 0.9)); l.add_theme_constant_override("outline_size", int(size * 0.28)); l.mouse_filter = Control.MOUSE_FILTER_IGNORE

func _portrait_scene() -> void:
	# creature heads are rendered once each into small textures
	for id in Forms.ORDER:
		var v := SubViewport.new(); v.size = Vector2i(192, 192); v.own_world_3d = true; v.transparent_bg = true; v.msaa_3d = Viewport.MSAA_4X; v.render_target_update_mode = SubViewport.UPDATE_ONCE; add_child(v)
		var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(0, 0, 0, 0); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.7, 0.85, 1); e.environment.ambient_light_energy = 0.9; v.add_child(e)
		var s := DirectionalLight3D.new(); s.rotation_degrees = Vector3(-35, 150, 0); s.light_energy = 1.6; v.add_child(s)
		var m := CharModel.make(id); v.add_child(m); m.anim.seek(0.0, true); m.anim.pause()
		var c := Camera3D.new(); c.fov = 24; v.add_child(c); var o: Array = {"fenna": [1.45, 0.0, 1.15], "stonehorn": [1.12, -1.2, 3.1], "emberclaw": [1.12, -0.55, 1.75], "tidefin": [0.80, -0.55, 1.65]}[id]
		c.look_at_from_position(Vector3(o[2] * 0.45, o[0] + 0.08, o[1] - o[2]), Vector3(0, o[0], o[1])); portraits[id] = v.get_texture()

func _round(c: Vector2, r: float, tex: Texture2D, edge: Color, back := Color(0.10, 0.22, 0.26, 0.85), dim := false) -> void:
	disc.draw_circle(c + Vector2(0, 3), r + 5, Color(0, 0, 0, 0.35), true, -1, true); disc.draw_circle(c, r + 4, edge, true, -1, true); disc.draw_circle(c, r, back, true, -1, true)
	if tex:
		var pts := PackedVector2Array(); var uv := PackedVector2Array()
		for i in 40: var a := i * TAU / 40; pts.append(c + Vector2(cos(a), sin(a)) * (r - 1)); uv.append(Vector2(0.5 + cos(a) * 0.5, 0.5 + sin(a) * 0.5))
		disc.draw_colored_polygon(pts, Color(0.02, 0.05, 0.07, 0.8) if dim else Color.WHITE, uv, tex)

func _heart(c: Vector2, s: float, fill: float) -> void:
	var t := hearts; var r := Rect2(c - Vector2(s, s) * 1.2, Vector2(s, s) * 2.4)
	disc.draw_texture_rect_region(t, r, Rect2(128, 0, 128, 128))
	if fill > 0: disc.draw_texture_rect_region(t, Rect2(r.position, Vector2(r.size.x * fill, r.size.y)), Rect2(0, 0, 128 * fill, 128))

func _text(p: Vector2, t: String, size: int, c := Color(1, 0.97, 0.88), al := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void:
	disc.draw_string_outline(body, p, t, al, w, size, 7, Color(0.04, 0.08, 0.10, 0.9)); disc.draw_string(body, p, t, al, w, size, c)

func _draw_hud() -> void:
	disc.draw_set_transform(Vector2(inset.x, 0)); var pl := game.player; var W := disc.size.x - inset.x - inset.y; var s := pl.S(); var gold := Color(0.95, 0.78, 0.40)
	_round(Vector2(84, 80), 52, portraits[pl.form], gold)
	# energy ring round the portrait
	disc.draw_arc(Vector2(84, 80), 62, PI * 0.62, PI * 0.62 + TAU * 0.76, 48, Color(0.03, 0.08, 0.10, 0.75), 9, true); disc.draw_arc(Vector2(84, 80), 62, PI * 0.62, PI * 0.62 + TAU * 0.76 * maxf(pl.energy, 0.01), 48, Color(s.color).lightened(0.1), 6, true)
	for i in pl.max_hp / 2: _heart(Vector2(172 + i * 36, 56), 14.5, clampf((pl.hp - i * 2) / 2.0, 0, 1))
	_text(Vector2(158, 102), s.title, 25)
	# motes
	var k := 1 + pop * 0.5; var mc := Vector2(172, 126); disc.draw_circle(mc, 9 * k, Color(1, 0.75, 0.25, 0.35), true, -1, true); disc.draw_circle(mc, 6 * k, Color(1, 0.86, 0.45), true, -1, true); _text(Vector2(188, 134), "%d / %d" % [game.got.size(), game.world.motes.size()], 21, Color(1, 0.9, 0.6))
	# creature slots, set out like a controller's face buttons
	var c := Vector2(W - 124, 104); var key := ["F", "Z", "X", "C"]; var at := [Vector2(0, 52), Vector2(-60, 0), Vector2(0, -52), Vector2(60, 0)]
	for i in 4:
		var id: String = Forms.ORDER[i]; var have: bool = id in game.unlocked; var on: bool = pl.form == id
		slots[i] = c + at[i] + Vector2(inset.x, 0)
		_round(c + at[i], 31 if on else 26, portraits[id], Color(1, 0.93, 0.6) if on else (Color(Forms.S[id].color).darkened(0.25) if have else Color(0.25, 0.28, 0.3)), Color(0.10, 0.22, 0.26, 0.85), not have)
		if game.touch_ui: continue
		disc.draw_circle(c + at[i] + Vector2(22, 21), 11, Color(0.05, 0.10, 0.12, 0.95), true, -1, true); _text(c + at[i] + Vector2(12, 28), key[i], 17, Color(1, 0.95, 0.8), HORIZONTAL_ALIGNMENT_CENTER, 20)
	if game.touch_ui: return
	var y := 226.0
	_text(Vector2(W - 330, y), "Left click   " + s.atk, 18, Color(0.85, 1, 0.85), HORIZONTAL_ALIGNMENT_RIGHT, 300); if s.spc != "-": _text(Vector2(W - 330, y + 26), "Right click   " + s.spc, 18, Color(1, 0.85, 0.75), HORIZONTAL_ALIGNMENT_RIGHT, 300)

func _title() -> void:
	var a := Label.new(); _lab(a, 118, fancy, Color(1, 0.93, 0.70)); a.text = "Shapebloom"; a.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); a.offset_left = -600; a.offset_right = 600; a.offset_top = 96; a.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; title.add_child(a); a.add_theme_color_override("font_outline_color", Color(0.10, 0.22, 0.12, 0.95))
	var b := Label.new(); _lab(b, 32, body); b.text = "Fenna and the Great Tree"; b.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); b.offset_left = -600; b.offset_right = 600; b.offset_top = 244; b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; title.add_child(b)
	var v := VBoxContainer.new(); v.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); v.offset_left = -170; v.offset_right = 170; v.offset_top = -236; v.offset_bottom = -60; v.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_theme_constant_override("separation", 12); title.add_child(v)
	var sv := game.has_save()
	if sv: v.add_child(_btn("Continue", func() -> void: _begin(false)))
	v.add_child(_btn("New game" if sv else "Play", func() -> void: _begin(true)))
	(v.get_child(0) as Button).grab_focus.call_deferred()

func _begin(fresh: bool) -> void:
	if game.state != "title": return
	title.visible = false; play.visible = true; game.start(fresh)

func _btn(t: String, f: Callable) -> Button:
	var b := Button.new(); b.text = t; b.custom_minimum_size = Vector2(340, 62); b.add_theme_font_override("font", body); b.add_theme_font_size_override("font_size", 27); b.add_theme_color_override("font_color", Color(1, 0.97, 0.88))
	for k in [["normal", Color(0.05, 0.16, 0.18, 0.82), Color(0.95, 0.78, 0.40, 0.55)], ["hover", Color(0.10, 0.28, 0.28, 0.9), Color(1, 0.86, 0.5)], ["pressed", Color(0.20, 0.40, 0.32, 0.95), Color(1, 0.95, 0.7)], ["focus", Color(0, 0, 0, 0), Color(1, 0.9, 0.55)]]:
		var st := StyleBoxFlat.new(); st.bg_color = k[1]; st.border_color = k[2]; st.set_border_width_all(3); st.set_corner_radius_all(31); st.draw_center = k[0] != "focus"; b.add_theme_stylebox_override(k[0], st)
	b.pressed.connect(func() -> void: game.sfx("menuselect")); b.pressed.connect(f); return b

func _pause_ui() -> void:
	var bg := ColorRect.new(); bg.color = Color(0.02, 0.06, 0.08, 0.66); bg.set_anchors_preset(Control.PRESET_FULL_RECT); menu.add_child(bg)
	var l := Label.new(); _lab(l, 56, fancy); l.text = "Paused"; l.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); l.offset_left = -300; l.offset_right = 300; l.offset_top = 48; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; menu.add_child(l)
	var v := VBoxContainer.new(); v.name = "V"; v.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); v.offset_left = -170; v.offset_right = 170; v.offset_top = 150; v.add_theme_constant_override("separation", 12); menu.add_child(v)
	v.add_child(_btn("Resume", func() -> void: game.pause(false)))
	var gb: Button = _btn("Graphics", func() -> void: game.set_quality((game.quality + 1) % 3)); gb.name = "G"; v.add_child(gb)
	v.add_child(_btn("Save and quit", func() -> void: game.save(); get_tree().quit()))
	var t := Label.new(); _lab(t, 21, body); t.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); t.offset_left = -560; t.offset_right = 560; t.offset_top = -270; t.offset_bottom = -40; t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; menu.add_child(t)
	t.text = "Left thumb moves, dragging the right side turns the camera.\nHold Jump in the air to glide. Tap a creature's portrait to become it." if game.touch_ui else "Move  WASD / left stick        Camera  mouse / right stick\nJump, hold to glide  Space / A        Dodge  Shift / RB\nAttack  left click / X        Special  right click / B\nFenna  F        Stonehorn  Z        Emberclaw  X        Tidefin  C        (D-pad on a gamepad)"

func _process(dt: float) -> void:
	pop = maxf(0, pop - dt * 4)
	(menu.get_node("V/G") as Button).text = "Graphics: " + ["Low", "Medium", "High"][game.quality]
	if play.visible: disc.queue_redraw()
	if msg_box.visible:
		msg_n += dt * 55; msg.visible_characters = int(msg_n); msg_t -= dt; msg_box.modulate.a = clampf(msg_t * 3, 0, 1); if msg_t <= 0: msg_box.visible = false

func say(t: String) -> void:
	if msg_box.visible and msg_full == t: msg_t = maxf(msg_t, 2.5); return
	msg_full = t; msg.text = t; msg_n = 0; msg_t = 2.6 + t.length() * 0.055; msg_box.visible = true
func title_card(t: String) -> void: card.text = t; var tw := create_tween(); tw.tween_property(card, "modulate:a", 1.0, 0.7); tw.tween_interval(2.0); tw.tween_property(card, "modulate:a", 0.0, 0.9)
func banner(a: String, b: String, c: Color) -> void:
	ban_a.text = a; ban_b.text = b; ban_a.add_theme_color_override("font_color", c.lightened(0.45)); card.modulate.a = 0; if _tw: _tw.kill()
	_tw = create_tween(); _tw.tween_property(ban, "modulate:a", 1.0, 0.25); _tw.tween_interval(4.2); _tw.tween_property(ban, "modulate:a", 0.0, 0.7)
func mote_pop() -> void: pop = 1
func show_pause(v: bool) -> void:
	menu.visible = v
	if v: (menu.get_node("V").get_child(0) as Button).grab_focus()
func underwater(v: bool) -> void: water.visible = v
func fade(mid: Callable) -> void: var t := create_tween(); t.tween_property(black, "color:a", 1.0, 0.6); t.tween_callback(mid); t.tween_interval(0.3); t.tween_property(black, "color:a", 0.0, 0.7)

func _safe_area() -> void:
	var w := DisplayServer.window_get_size(); var a := DisplayServer.get_display_safe_area(); if w.x <= 0 or a.size.x <= 0: return
	var k := get_viewport().get_visible_rect().size.x / w.x; inset = Vector2(clampf(a.position.x * k, 0, 90), clampf((w.x - a.end.x) * k, 0, 90))
