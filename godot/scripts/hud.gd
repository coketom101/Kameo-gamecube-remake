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
var vortex := Vortex.new()
var white := ColorRect.new()
var card_box := PanelContainer.new()
var card_l := {}
var duel := Control.new()
var duel_v: Array[SubViewport] = []
var evo := PanelContainer.new(); var evo_l := {}
var book := Control.new(); var book_l := {}; var book_id := "fenna"; var book_btn := {}
var cred := Control.new()
const FRAME := {"fenna": [1.45, 0.0, 1.15], "stonehorn": [1.72, -0.45, 2.3], "emberclaw": [1.62, -0.05, 1.45], "tidefin": [1.54, -0.05, 1.40], "bramble": [0.98, -0.1, 1.5], "cinderling": [1.02, -0.1, 1.6], "rimeling": [1.02, -0.1, 1.6], "boulderling": [0.98, -0.1, 1.6],
	"clingtail": [1.36, -0.05, 1.35], "galecrest": [1.66, -0.05, 1.5], "magmaback": [2.08, -0.15, 2.3], "lumisprite": [1.22, 0.0, 1.5], "bramblemaw": [1.45, -0.9, 3.9], "prismgolem": [2.0, -0.35, 3.6], "thornguard": [1.95, -0.25, 3.9],
	"burrowfang": [1.24, -0.12, 1.5], "frostmaw": [1.72, -0.12, 1.7], "karstback": [1.84, -0.4, 2.4], "dustscale": [1.30, -0.05, 1.6], "gloomflit": [1.18, -0.05, 1.5],
	"thornroot": [1.86, -0.05, 1.9], "stormtail": [1.5, -0.05, 1.4], "duskwarden": [1.92, -0.2, 2.6], "stillstone": [1.45, -0.1, 2.9], "voltick": [1.28, -0.05, 1.7],
	"blazecrest": [1.72, -0.05, 1.75], "grovehorn": [1.90, -0.45, 3.0], "stormfin": [1.58, -0.05, 1.5],
	"forgefang": [1.28, -0.12, 1.7], "auroramane": [1.55, -0.05, 1.6], "briardrake": [1.40, -0.05, 1.6], "bastionback": [1.92, -0.4, 2.9], "stormwarden": [1.92, -0.2, 2.8]}

func setup(g: Game) -> void:
	game = g; layer = 5; body = load("res://assets/fonts/fredoka-latin-600-normal.woff2"); fancy = load("res://assets/fonts/berkshire-swash-latin-400-normal.woff2")
	root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root)
	for c: Control in [water, play, vortex, duel, title, menu, book, cred, white, black]: c.set_anchors_preset(Control.PRESET_FULL_RECT); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(c)
	water.color = Color(0.02, 0.32, 0.42, 0.38); water.visible = false; black.color = Color.BLACK
	white.color = Color(1, 1, 1, 0); duel.visible = false; vortex.setup(self)
	create_tween().tween_property(black, "color:a", 0.0, 1.2)
	_portrait_scene()
	disc = Control.new(); disc.set_anchors_preset(Control.PRESET_FULL_RECT); disc.mouse_filter = Control.MOUSE_FILTER_IGNORE; disc.draw.connect(_draw_hud); disc.draw.connect(_duo); play.add_child(disc)
	var st := StyleBoxFlat.new(); st.bg_color = Color(0.04, 0.09, 0.12, 0.72); st.set_corner_radius_all(18); st.set_border_width_all(2); st.border_color = Color(0.95, 0.78, 0.40, 0.8); st.content_margin_left = 26; st.content_margin_right = 26; st.content_margin_top = 12; st.content_margin_bottom = 12
	msg_box.add_theme_stylebox_override("panel", st); msg_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); msg_box.offset_left = -360; msg_box.offset_right = 360; msg_box.offset_top = -112; msg_box.offset_bottom = -28; msg_box.visible = false; play.add_child(msg_box)
	_lab(msg, 23, body); msg.autowrap_mode = TextServer.AUTOWRAP_WORD; msg.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; msg.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; msg_box.add_child(msg)
	_lab(card, 58, fancy); card.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); card.offset_left = -500; card.offset_right = 500; card.offset_top = 130; card.offset_bottom = 220; card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; card.modulate.a = 0; play.add_child(card)
	ban.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); ban.offset_left = -500; ban.offset_right = 500; ban.offset_top = 150; ban.modulate.a = 0; play.add_child(ban)
	_lab(ban_a, 48, fancy); _lab(ban_b, 24, body); for l in [ban_a, ban_b]: l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; ban.add_child(l)
	ban_b.autowrap_mode = TextServer.AUTOWRAP_WORD; ban_b.custom_minimum_size.x = 620; ban_b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	if game.touch_ui: _safe_area(); touch = TouchPad.new(); play.add_child(touch); touch.setup(game, self)
	_scene_ui(); _card_ui(); _evo_ui(); _title(); menu.visible = false; play.visible = false; _pause_ui(); _book_ui(); _credits_ui(); _chat_ui(); _tasks_ui()

func _lab(l: Label, size: int, f: Font, c := Color(1, 0.97, 0.88)) -> void:
	l.add_theme_font_override("font", f); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_outline_color", Color(0.05, 0.10, 0.12, 0.9)); l.add_theme_constant_override("outline_size", int(size * 0.28)); l.mouse_filter = Control.MOUSE_FILTER_IGNORE

func _portrait_scene() -> void:
	# creature heads are rendered once each into small textures
	for id: String in FRAME: _shoot(id)
## The small picture of a creature. Mixed fusions get theirs when they are first needed, and only the last few are kept.
var _mixed := []
func portrait(id: String) -> Texture2D:
	if not portraits.has(id):
		_shoot(id); _mixed.append(id); if _mixed.size() > 8: var old: String = _mixed.pop_front(); _shots[old].queue_free(); _shots.erase(old); portraits.erase(old)
	return portraits[id]
var _shots := {}
static func frame(id: String) -> Array: return FRAME["bramble" if id == "thornling" else Mix.base(id)]
func _shoot(id: String) -> void:
		var v := SubViewport.new(); _shots[id] = v; v.size = Vector2i(192, 192); v.own_world_3d = true; v.transparent_bg = true; v.msaa_3d = Viewport.MSAA_4X; v.render_target_update_mode = SubViewport.UPDATE_ONCE; add_child(v)
		var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(0, 0, 0, 0); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.7, 0.85, 1); e.environment.ambient_light_energy = 0.9; v.add_child(e)
		var s := DirectionalLight3D.new(); s.rotation_degrees = Vector3(-35, 150, 0); s.light_energy = 1.6; v.add_child(s)
		var m := CharModel.make(id); v.add_child(m); if Mix.is_mix(id): m.rotation.y = 0.35
		m.anim.seek(0.0, true); m.anim.pause()
		var c := Camera3D.new(); c.fov = 24; v.add_child(c); var o := frame(id).duplicate(); if Mix.is_mix(id): o[2] *= 1.3; o[0] *= 1.05
		c.look_at_from_position(Vector3(o[2] * 0.45, o[0] + 0.08, o[1] - o[2]), Vector3(0, o[0], o[1])); portraits["thornling" if id == "bramble" else id] = v.get_texture()

## A small live scene with one creature in it, drawn only while something shows it. Its light column is optional.
func podium(px: Vector2i, column := false) -> Dictionary:
	var v := SubViewport.new(); v.size = px; v.own_world_3d = true; v.transparent_bg = true; v.msaa_3d = Viewport.MSAA_2X; v.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(v)
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(0, 0, 0, 0); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.72, 0.85, 1); e.environment.ambient_light_energy = 0.8; v.add_child(e)
	var s := DirectionalLight3D.new(); s.rotation_degrees = Vector3(-38, 150, 0); s.light_energy = 1.7; v.add_child(s); var rim := DirectionalLight3D.new(); rim.rotation_degrees = Vector3(-20, -25, 0); rim.light_energy = 1.3; rim.light_color = Color(0.7, 0.9, 1); v.add_child(rim)
	var c := Camera3D.new(); c.fov = 28; v.add_child(c); var d := {"v": v, "cam": c, "m": null, "cols": []}
	if column:
		for i in 2: var m := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.height = 7; cy.top_radius = 1.5 - i * 0.5; cy.bottom_radius = 1.5 - i * 0.5; cy.cap_top = false; cy.cap_bottom = false; var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/updraft.gdshader"); sm.set_shader_parameter("noise_tex", game.world.noise); sm.set_shader_parameter("spin", 0.8 + i); cy.material = sm; m.mesh = cy; m.position = Vector3(0, 2, 0); v.add_child(m); d.cols.append(m)
	return d
func on_podium(d: Dictionary, id: String, st: int, clip := "idle") -> void:
	if d.m: d.m.queue_free()
	var m := CharModel.make(Elements.model(id), st); d.v.add_child(m); m.rotation.y = 0.55; d.m = m; if m.has_clip(clip): m.loop(clip)
	var o := frame(id); var h: float = o[0] * (1.45 if o[0] < 0.7 else 1.25); var far := maxf(h, 1.1) * 3.1 + 0.6; if Mix.is_mix(id): far *= 1.45 if Mix.extra(id).any(func(q: String) -> bool: return q in Mix.WINGED) else 1.15
	if Mix.base(id) in ["stonehorn", "bramblemaw", "magmaback", "karstback", "frostmaw", "burrowfang", "forgefang", "bastionback", "briardrake"]: far *= 1.15
	(d.cam as Camera3D).look_at_from_position(Vector3(0, h * 0.75 + 0.15, -far), Vector3(0, h * 0.5, 0)); (d.v as SubViewport).render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for c: MeshInstance3D in d.cols: ((c.mesh as CylinderMesh).material as ShaderMaterial).set_shader_parameter("tint", Elements.color(id)); c.scale = Vector3(h, 1.0, h) * 0.5
func off_podium(d: Dictionary) -> void:
	(d.v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED; if d.m: d.m.queue_free(); d.m = null
func flash(c: Color) -> void: white.color = Color(c.lightened(0.5), 0.38); create_tween().tween_property(white, "color:a", 0.0, 0.35)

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
	_round(Vector2(84, 80), 52, portrait(pl.form), gold)
	# energy ring round the portrait
	disc.draw_arc(Vector2(84, 80), 62, PI * 0.62, PI * 0.62 + TAU * 0.76, 48, Color(0.03, 0.08, 0.10, 0.75), 9, true); disc.draw_arc(Vector2(84, 80), 62, PI * 0.62, PI * 0.62 + TAU * 0.76 * maxf(pl.energy, 0.01), 48, Color(s.color).lightened(0.1), 6, true)
	for i in pl.max_hp / 2: _heart(Vector2(172 + i * 36, 56), 14.5, clampf((pl.hp - i * 2) / 2.0, 0, 1))
	if game.flags.has("q_nib_done"): _nose()
	_text(Vector2(158, 102), "%s   Lv %d" % [s.title if pl.form == "fenna" else Elements.rank(pl.form, game.stage(pl.form)), game.level(pl.form)], 25)
	# motes
	var k := 1 + pop * 0.5; var mc := Vector2(172, 126); disc.draw_circle(mc, 9 * k, Color(1, 0.75, 0.25, 0.35), true, -1, true); disc.draw_circle(mc, 6 * k, Color(1, 0.86, 0.45), true, -1, true); _text(Vector2(188, 134), "%d / %d" % [game.motes_here(), game.world.motes.size()], 21, Color(1, 0.9, 0.6))
	# creature slots, set out like a controller's face buttons
	_bond(); _pouch_row(); _marks()
	var c := Vector2(W - 124, 104); var held := game.pouch_t >= 0; var ids := game.slots(); var key := ["F", "Z", "X", "C"]; var at := [Vector2(0, 52), Vector2(-60, 0), Vector2(0, -52), Vector2(60, 0)]
	for i in 4:
		var id: String = ids[i]; if id == "": continue
		var have: bool = id in game.unlocked or game.caught.has(id); var on: bool = pl.form == id or game.companion(id) != null
		slots[i] = c + at[i] + Vector2(inset.x, 0)
		_round(c + at[i], 31 if on else 26, portrait(id), Color(1, 0.93, 0.6) if on else (Elements.color(id).darkened(0.1) if have else Color(0.25, 0.28, 0.3)), Color(0.10, 0.22, 0.26, 0.85), not have)
		if have: _glyph(c + at[i] + Vector2(-21, 20), 10, Elements.of(id))
		if game.touch_ui: continue
		disc.draw_circle(c + at[i] + Vector2(22, 21), 11, Color(0.05, 0.10, 0.12, 0.95), true, -1, true); _text(c + at[i] + Vector2(12, 28), key[i], 17, Color(1, 0.95, 0.8), HORIZONTAL_ALIGNMENT_CENTER, 20)
	if game.pages().size() > 1:
		var s2 := Color(1, 0.93, 0.6); disc.draw_circle(c, 17, Color(0.05, 0.12, 0.15, 0.85), true, -1, true); disc.draw_arc(c, 17, 0, TAU, 32, s2, 2.5, true)
		if game.touch_ui: for k2 in 2: var a0 := k2 * PI + 0.3; disc.draw_arc(c, 9, a0, a0 + 2.2, 12, s2, 3, true); var e2 := c + Vector2(cos(a0 + 2.2), sin(a0 + 2.2)) * 9; disc.draw_circle(e2, 4, s2, true, -1, true)
		else: _text(c + Vector2(-10, 7), "T", 18, s2, HORIZONTAL_ALIGNMENT_CENTER, 20)
	if held: _text(c + Vector2(-150, 122), "Throw from the pouch", 20, Color(1, 0.93, 0.6), HORIZONTAL_ALIGNMENT_CENTER, 300)
	if game.touch_ui: return
	var y := 246.0; var pw := pl.chosen(); var lv := game.level(pl.form); var rows := [["Left click   " + s.atk, Color(0.85, 1, 0.85)]]; if s.spc != "-": rows.append(["Right click   " + s.spc, Color(1, 0.85, 0.75)])
	var many := pl.powers().size(); var ul := Forms.ultimate(pl.form); rows.append(["V   " + str(pw.n), Color(0.8, 0.9, 1)] if not pw.is_empty() else ["%s   level 3" % Forms.moves(pl.form)[0].n, Color(0.6, 0.65, 0.7)]); if many > 1: rows.append(["N   Swap power (%d of %d)" % [int(pl.picked.get(pl.form, 0)) % many + 1, many], Color(0.7, 0.8, 0.95)])
	rows.append(["B   " + ul, Color(1, 0.92, 0.55)] if lv >= 6 else ["%s   level 6" % ul, Color(0.6, 0.65, 0.7)])
	for i in rows.size(): _text(Vector2(W - 380, y + i * 26), rows[i][0], 18, rows[i][1], HORIZONTAL_ALIGNMENT_RIGHT, 350)

## The bond: two linked rings and a bar that turns gold when it is full.
func _bond() -> void:
	var b := game.bonds; if b.fill <= 0 and not game.flags.has("bond_hint"): return
	var t := Time.get_ticks_msec() * 0.001; var on := b.full() or not b.fused.is_empty(); var c := Color(1.0, 0.55, 0.82) if not on else Color(1.0, 0.82, 0.38).lerp(Color(1, 0.6, 0.85), 0.5 + 0.5 * sin(t * 5)); var p := Vector2(168, 156)
	for i in 2: disc.draw_arc(p + Vector2(i * 9 - 4.5, 0), 7.5, 0, TAU, 24, Color(0.04, 0.08, 0.10, 0.9), 6, true); disc.draw_arc(p + Vector2(i * 9 - 4.5, 0), 7.5, 0, TAU, 24, c.lightened(0.15 * i), 3, true)
	var r := Rect2(188, 150, 150, 12); disc.draw_rect(r.grow(3), Color(0.03, 0.08, 0.10, 0.8)); disc.draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(b.fill, 0, 1), r.size.y)), c); disc.draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(b.fill, 0, 1), 4)), Color(1, 1, 1, 0.3))
	if not b.fused.is_empty(): _text(Vector2(350, 163), "%d" % ceili(b.fill * b.lasts()), 20, Color(1, 0.9, 0.6))
	elif b.full() and not game.touch_ui: _text(Vector2(350, 163), "G  Team" + ("    H  Fuse" if b.offer() == "Fuse" else ""), 20, Color(1, 0.9, 0.6))

## Two partners slide in from the sides with the name of what they do together.
var duo_t := 0.0
var duo_l := {}
func duo(a: String, b: String, nm: String, secs := 1.5, c := "") -> void: duo_l = {"a": a, "b": b, "c": c, "n": nm, "s": secs}; duo_t = secs; msg_t = minf(msg_t, 0.2)  # a hint must not cover the names
func _duo() -> void:
	if duo_t <= 0: return
	var k: float = duo_l.s - duo_t; var i := clampf(k / 0.22, 0, 1); i = 1 - pow(1 - i, 3); var o := clampf(duo_t / 0.25, 0, 1); var S := disc.size; var y := S.y * 0.80; var ca := Elements.color(duo_l.a); var cb := Elements.color(duo_l.b); disc.draw_set_transform(Vector2.ZERO)
	var h := 62.0 * i * o; disc.draw_colored_polygon(PackedVector2Array([Vector2(0, y - h), Vector2(S.x, y - h - 24), Vector2(S.x, y + h - 24), Vector2(0, y + h)]), Color(0.03, 0.07, 0.10, 0.62 * o))
	for q: Array in [[0.0, 0.5, ca], [0.5, 1.0, cb]]: for s: float in [-1.0, 1.0]: disc.draw_line(Vector2(S.x * q[0], y + s * h - 24 * q[0]), Vector2(S.x * q[1], y + s * h - 24 * q[1]), Color(Color(q[2]), o), 5, true)
	var w := fancy.get_string_size(duo_l.n, HORIZONTAL_ALIGNMENT_LEFT, -1, 66).x; var gap := w * 0.5 + 92; var mid := S.x * 0.5
	for q: Array in [[duo_l.a, -1.0, ca], [duo_l.b, 1.0, cb]]: _round(Vector2(mid + q[1] * lerpf(S.x * 0.6, gap, i), y - 12 - q[1] * 4), 54 * maxf(o, 0.05), portrait(q[0]), q[2])
	if duo_l.c != "": _round(Vector2(mid + lerpf(S.x * 0.7, gap + 118, i), y - 24), 48 * maxf(o, 0.05), portrait(duo_l.c), Elements.color(duo_l.c))
	var at := Vector2(mid - w * 0.5, y + 10); disc.draw_string_outline(fancy, at, duo_l.n, HORIZONTAL_ALIGNMENT_LEFT, -1, 66, 16, Color(0.05, 0.08, 0.1, 0.95 * i * o)); disc.draw_string(fancy, at, duo_l.n, HORIZONTAL_ALIGNMENT_LEFT, -1, 66, Color(ca.lerp(cb, 0.5).lightened(0.55), i * o))

## Creatures that are out, how far each has grown, and the glow still to be eaten.
func _pouch_row() -> void:
	var y := 214.0; var x := 60.0
	for c in game.out:
		if not is_instance_valid(c): continue
		var k := progress(c.id); var st := game.stage(c.id)
		_round(Vector2(x, y), 27, portrait(c.id), Elements.color(c.id)); disc.draw_arc(Vector2(x, y), 34, -PI / 2, -PI / 2 + TAU * maxf(k, 0.01), 40, Color(0.6, 0.9, 1.0), 4, true)
		for i in st: disc.draw_circle(Vector2(x - 7 * (st - 1) + i * 14, y + 34), 5, Color(0.7, 0.95, 1), true, -1, true)
		_text(Vector2(x - 40, y - 34), "Lv %d" % game.level(c.id), 16, Color(0.85, 0.97, 1), HORIZONTAL_ALIGNMENT_CENTER, 80); x += 78
	var g := game.trail()
	if g > 0: var hue := Color.from_hsv(fmod(Time.get_ticks_msec() * 0.0002, 1.0), 0.6, 1); disc.draw_circle(Vector2(x - 10, y), 10, Color(hue, 0.4), true, -1, true); disc.draw_circle(Vector2(x - 10, y), 6, hue, true, -1, true); _text(Vector2(x + 6, y + 8), "x%d" % g, 21)

## How far through its current level a creature is, 0 to 1.
func progress(id: String) -> float:
	if Bonds.is_fused(id): return game.bonds.fill if game.bonds.fused.get("id", "") == id else 1.0
	var steps: Array = Elements.MOTES if id == "fenna" else Elements.LEVELS; var n: int = game.got.size() if id == "fenna" else int(game.grow.get(id, 0)); var l := game.level(id); if l > steps.size(): return 1.0
	var lo: int = 0 if l == 1 else steps[l - 2]; return float(n - lo) / float(steps[l - 1] - lo)

## A small badge for an element: stone block, flame, drop, leaf or star.
func _glyph(c: Vector2, r: float, el: String) -> void:
	disc.draw_circle(c, r * 1.25, Color(0.04, 0.08, 0.10, 0.92), true, -1, true); var p := PackedVector2Array(); var k: Color = Elements.COL[el]
	match el:
		"stone": for i in 6: p.append(c + Vector2(cos(i * TAU / 6 + 0.3), sin(i * TAU / 6 + 0.3)) * r * (0.95 if i % 2 else 0.8))
		"fire": for q in [[0, -1.05], [0.35, -0.4], [0.72, -0.35], [0.62, 0.5], [0, 0.9], [-0.62, 0.5], [-0.6, -0.1], [-0.2, -0.3]]: p.append(c + Vector2(q[0], q[1]) * r)
		"water": p.append(c + Vector2(0, -1.05) * r); for i in 9: var a := -0.55 + i * (PI + 1.1) / 8; p.append(c + Vector2(cos(a) * 0.68, 0.25 + sin(a) * 0.68) * r)
		"leaf": for i in 12: var a := i * TAU / 12; p.append(c + Vector2(cos(a) * 0.95, sin(a) * 0.95).rotated(0.0) * r * (1.0 if i % 6 == 0 else 0.62)); p = Transform2D(-0.8, Vector2.ZERO) * (Transform2D(0, -c) * p); p = Transform2D(0, c) * p
		"prism": for q in [[0, -1.1], [0.7, -0.3], [0.45, 0.9], [-0.45, 0.9], [-0.7, -0.3]]: p.append(c + Vector2(q[0], q[1]) * r)
		_: for i in 10: p.append(c + Vector2(sin(i * TAU / 10), -cos(i * TAU / 10)) * r * (1.0 if i % 2 == 0 else 0.45))
	disc.draw_colored_polygon(p, k)

## Marks over foes: the element that gets through a shell, daze stars and the lock.
func _marks() -> void:
	var cam := game.cam; var at := func(p: Vector3) -> Vector2: return cam.unproject_position(p) - Vector2(inset.x, 0)
	for e in game.enemies:
		if not is_instance_valid(e) or e.state in ["dead", "asleep", "held"] or cam.is_position_behind(e.centre()): continue
		var boss_: bool = e is not Thornling; if boss_ and game.foe_boss == null: continue
		var d: float = e.centre().distance_to(cam.global_position); if d > (40.0 if boss_ else 17.0): continue
		var p: Vector2 = at.call(e.centre() + Vector3.UP * e.mark_y()); if not Rect2(-60, -60, disc.size.x + 120, disc.size.y + 120).has_point(p): continue
		var f: Dictionary = Elements.FOES[e.kind]; var r := clampf(150.0 / d, 9, 17)
		if e.shelled(): var nd: Array = e.need(); for i in nd.size(): _glyph(p + Vector2((i - (nd.size() - 1) * 0.5) * r * 2.9, 0), r, nd[i])
		if boss_ or e == game.lock: var w := r * 5; var q := p + Vector2(-w / 2, r * 2); disc.draw_rect(Rect2(q - Vector2(2, 2), Vector2(w + 4, 9)), Color(0.04, 0.08, 0.1, 0.85)); disc.draw_rect(Rect2(q, Vector2(w * clampf(float(e.hp) / f.hp, 0, 1), 5)), Color(1, 0.45, 0.4) if not e.shelled() else Color(0.7, 0.75, 0.8))
		if e.catchable() and not game.touch_ui and game.can_catch() == e: _text(p + Vector2(-60, 4), "E  Catch", 22, Color(1, 0.93, 0.5), HORIZONTAL_ALIGNMENT_CENTER, 120)
	var v := game.who_near() if game.state == "play" else null
	if v and not game.touch_ui and not cam.is_position_behind(v.global_position): _text(at.call(v.global_position + Vector3.UP * Villager.WHO[v.id].tall * 0.45) + Vector2(-60, 0), "E  Talk", 22, Color(1, 0.93, 0.5), HORIZONTAL_ALIGNMENT_CENTER, 120)
	if game.lock and is_instance_valid(game.lock) and not cam.is_position_behind(game.lock.centre()):
		var p2: Vector2 = at.call(game.lock.centre()); var a := Time.get_ticks_msec() * 0.002; var R := 34.0 + 3 * sin(a * 3)
		for i in 4: var b := a + i * PI / 2; disc.draw_arc(p2, R, b, b + 0.9, 12, Color(1, 0.9, 0.45, 0.95), 4, true); disc.draw_colored_polygon(PackedVector2Array([p2 + Vector2(cos(b + 0.45), sin(b + 0.45)) * (R - 6), p2 + Vector2(cos(b + 0.3), sin(b + 0.3)) * (R + 9), p2 + Vector2(cos(b + 0.6), sin(b + 0.6)) * (R + 9)]), Color(1, 0.9, 0.45, 0.95))

func _card_ui() -> void:
	var st := StyleBoxFlat.new(); st.bg_color = Color(0.05, 0.10, 0.16, 0.94); st.set_corner_radius_all(26); st.set_border_width_all(4); st.border_color = Color(0.95, 0.78, 0.40); st.set_content_margin_all(26)
	card_box.add_theme_stylebox_override("panel", st); card_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER); card_box.offset_left = -400; card_box.offset_right = 400; card_box.offset_top = -190; card_box.offset_bottom = 170; card_box.visible = false; play.add_child(card_box)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 30); card_box.add_child(h); var pic := TextureRect.new(); pic.custom_minimum_size = Vector2(270, 270); pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; h.add_child(pic); card_l.pic = pic; card_l.pod = podium(Vector2i(400, 400), true)
	var v := VBoxContainer.new(); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_theme_constant_override("separation", 8); h.add_child(v)
	for q in [["top", 24, body], ["name", 50, fancy], ["el", 24, body], ["size", 21, body], ["about", 21, body], ["use", 19, body]]: var l := Label.new(); _lab(l, q[1], q[2]); l.autowrap_mode = TextServer.AUTOWRAP_WORD; v.add_child(l); card_l[q[0]] = l

func show_card(kind: String, fresh: bool) -> void:
	var f: Dictionary = Elements.FOES[kind]; var el := Elements.of(kind); on_podium(card_l.pod, kind, 0, "idle"); card_l.pic.texture = card_l.pod.v.get_texture(); card_l.top.text = "Well caught!" if fresh else "Another one! The first grows from it."; card_l.name.text = f.title; card_l.name.add_theme_color_override("font_color", Elements.COL[el].lightened(0.35))
	card_l.el.text = "Element: %s" % el.capitalize(); card_l.size.text = f.size; card_l.about.text = f.about; card_l.use.text = "Hold the Pouch button and tap the bottom portrait to throw it." if game.touch_ui else "Hold Q and press F to throw it from the pouch."
	card_box.visible = true; card_box.pivot_offset = Vector2(400, 180); card_box.scale = Vector2.ONE * 0.6; create_tween().tween_property(card_box, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
func hide_card() -> void: card_box.visible = false; off_podium(card_l.pod)
func flash_white() -> void: white.color = Color.WHITE; create_tween().tween_property(white, "color:a", 0.0, 0.7)

## Face-off: Fenna on one side of a slanted split, the boss on the other, both drawn live from the glade.
func versus(b: Node3D) -> void:
	for c in duel.get_children(): c.queue_free()
	duel_v.clear(); duel.visible = true; play.visible = false; var W := root.size; get_viewport().disable_3d = true
	var pl := game.player; var pf := pl.forward(); var views := [[pl.global_position + pf * 1.9 + Vector3.UP * 1.25 + Vector3(-pf.z, 0, pf.x) * 0.5, pl.global_position + Vector3.UP * 1.32, 38.0], b.view()]
	for i in 2:
		var v := SubViewport.new(); v.size = Vector2i(int(W.x * 0.62), int(W.y)); v.world_3d = game.get_viewport().world_3d; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(v); duel_v.append(v); var c := Camera3D.new(); c.fov = views[i][2]; v.add_child(c); c.look_at_from_position(views[i][0], views[i][1]); c.make_current()
		create_tween().tween_property(c, "position", c.position.lerp(views[i][1], 0.16), 3.6)
		var w := W.x * 0.62; var sl := W.x * 0.12; var pts := PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w - sl * 2, W.y), Vector2(0, W.y)]) if i == 0 else PackedVector2Array([Vector2(sl * 2, 0), Vector2(w, 0), Vector2(w, W.y), Vector2(0, W.y)])
		var g := Polygon2D.new(); g.polygon = pts; g.uv = pts; g.texture = v.get_texture(); duel.add_child(g); var home := 0.0 if i == 0 else W.x - w; g.position.x = -w if i == 0 else W.x; create_tween().tween_property(g, "position:x", home, 0.35).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	var ln := Line2D.new(); ln.points = PackedVector2Array([Vector2(W.x * 0.62, -10), Vector2(W.x * 0.38, W.y + 10)]); ln.width = 12; ln.default_color = Color(1, 0.9, 0.55); duel.add_child(ln); ln.modulate.a = 0; var t := create_tween(); t.tween_interval(0.3); t.tween_property(ln, "modulate:a", 1.0, 0.1)
	for q in [["Fenna", Vector2(50, W.y - 150), HORIZONTAL_ALIGNMENT_LEFT, Color(0.75, 0.95, 1)], [b.title, Vector2(W.x - 750, 40), HORIZONTAL_ALIGNMENT_RIGHT, Color(1, 0.7, 0.75)]]: var l := Label.new(); _lab(l, 76, fancy, q[3]); l.text = q[0]; l.position = q[1]; l.size = Vector2(700, 100); l.horizontal_alignment = q[2]; duel.add_child(l)

func end_versus() -> void:
	get_viewport().disable_3d = false; duel.visible = false; play.visible = true; flash_white()
	for v in duel_v: v.queue_free()
	duel_v.clear()

func _title() -> void:
	var a := Label.new(); _lab(a, 118, fancy, Color(1, 0.93, 0.70)); a.text = "Shapebloom"; a.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); a.offset_left = -600; a.offset_right = 600; a.offset_top = 96; a.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; title.add_child(a); a.add_theme_color_override("font_outline_color", Color(0.10, 0.22, 0.12, 0.95))
	var b := Label.new(); _lab(b, 32, body); b.text = "Fenna and the Great Tree"; b.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); b.offset_left = -600; b.offset_right = 600; b.offset_top = 244; b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; title.add_child(b)
	var v := VBoxContainer.new(); v.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); v.offset_left = -347; v.offset_right = 347; v.offset_top = -330; v.offset_bottom = -30; v.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_theme_constant_override("separation", 12); title.add_child(v)
	var sv := game.has_save()
	if sv: v.add_child(_mid("Continue", func() -> void: _begin(false)))
	v.add_child(_mid("New game" if sv else "Play", func() -> void: _begin(true)))
	var h := HBoxContainer.new(); h.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_theme_constant_override("separation", 14); v.add_child(h)
	for q: Array in [["Sunfall Canyon", "canyon"], ["Moonfall Ruins", "ruins"], ["Rootholm", "village"]]: h.add_child(_btn(q[0], func() -> void: if game.state == "title": title.visible = false; play.visible = true; game.start_at(q[1])))
	v.add_child(_mid("Credits", func() -> void: show_credits(true)))
	(v.get_child(0) as Button).grab_focus.call_deferred()

func _mid(t: String, f: Callable) -> Button: var b := _btn(t, f); b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; return b
func _begin(fresh: bool) -> void:
	if game.state != "title": return
	title.visible = false; play.visible = true; game.start(fresh)
	if fresh: var first := msg_full; game.story.opening(func() -> void: msg_box.visible = false; title_card(game.world.title); say(first))

func _btn(t: String, f: Callable) -> Button:
	var b := Button.new(); b.text = t; b.custom_minimum_size = Vector2(340, 62); b.add_theme_font_override("font", body); b.add_theme_font_size_override("font_size", 27); b.add_theme_color_override("font_color", Color(1, 0.97, 0.88))
	for k in [["normal", Color(0.05, 0.16, 0.18, 0.82), Color(0.95, 0.78, 0.40, 0.55)], ["hover", Color(0.10, 0.28, 0.28, 0.9), Color(1, 0.86, 0.5)], ["pressed", Color(0.20, 0.40, 0.32, 0.95), Color(1, 0.95, 0.7)], ["focus", Color(0, 0, 0, 0), Color(1, 0.9, 0.55)]]:
		var st := StyleBoxFlat.new(); st.bg_color = k[1]; st.border_color = k[2]; st.set_border_width_all(3); st.set_corner_radius_all(31); st.draw_center = k[0] != "focus"; b.add_theme_stylebox_override(k[0], st)
	b.pressed.connect(func() -> void: game.sfx("menuselect")); b.pressed.connect(f); return b

func _pause_ui() -> void:
	var bg := ColorRect.new(); bg.color = Color(0.02, 0.06, 0.08, 0.66); bg.set_anchors_preset(Control.PRESET_FULL_RECT); menu.add_child(bg)
	var l := Label.new(); _lab(l, 56, fancy); l.text = "Paused"; l.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); l.offset_left = -300; l.offset_right = 300; l.offset_top = 28; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; menu.add_child(l)
	var v := VBoxContainer.new(); v.name = "V"; v.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); v.offset_left = -170; v.offset_right = 170; v.offset_top = 120; v.add_theme_constant_override("separation", 8); menu.add_child(v)
	v.add_child(_btn("Resume", func() -> void: game.pause(false)))
	v.add_child(_btn("Creatures", func() -> void: show_book(true)))
	v.add_child(_btn("Tasks", func() -> void: show_tasks(true)))
	var gb: Button = _btn("Graphics", func() -> void: game.set_quality((game.quality + 1) % 3)); gb.name = "G"; v.add_child(gb)
	var ob: Button = _btn("Outfit", func() -> void: game.next_outfit()); ob.name = "O"; v.add_child(ob)
	v.add_child(_btn("Credits", func() -> void: show_credits(true)))
	v.add_child(_btn("Save and quit", func() -> void: game.save(); get_tree().quit()))
	var t := Label.new(); _lab(t, 18, body); t.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); t.offset_left = -560; t.offset_right = 560; t.offset_top = -214; t.offset_bottom = -14; t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; menu.add_child(t)
	t.text = "Left thumb moves, dragging the right side turns the camera.\nHold Jump in the air to glide. Tap a portrait to become that creature.\nHold a portrait to throw it from the pouch, or tap Pouch for the best two. Lock keeps you facing a foe.\nPower opens at level 3 and Ultimate at level 6. Creatures grow by eating glow, Fenna by finding glimmer motes.\nHits fill the pink bond. When it is full, Team lets two partners strike together and Fuse makes one creature of two." if game.touch_ui else "Move  WASD / left stick        Camera  mouse / right stick\nJump, hold to glide  Space / A        Dodge  Shift / RB\nAttack  left click / X        Special  right click / B\nCreatures  Z X C, Fenna  F (D-pad)        More creatures  T / Back\nPouch  tap Q / LB for the best two, hold it with a creature key to choose\nLock on  Tab / right stick        Catch a dazed creature  E / Y\nPower  V / RT        Ultimate  B / LT        Creature book  M\nTeam attack  G / left stick        Fuse  H / hold left stick"

func _process(dt: float) -> void:
	if not get_tree().paused: duo_t = maxf(0, duo_t - dt)
	pop = maxf(0, pop - dt * 4); _chat_step(dt); _scene_step(dt)
	(menu.get_node("V/O") as Button).text = CharModel.OUTFITS[CharModel.outfit]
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
	menu.visible = v; if not v: show_book(false); cred.visible = false; tasks.visible = false
	if v: (menu.get_node("V").get_child(0) as Button).grab_focus()
func underwater(v: bool) -> void: water.visible = v
func fade(mid: Callable) -> void: var t := create_tween(); t.tween_property(black, "color:a", 1.0, 0.6); t.tween_callback(mid); t.tween_interval(0.3); t.tween_property(black, "color:a", 0.0, 0.7)

func _safe_area() -> void:
	var w := DisplayServer.window_get_size(); var a := DisplayServer.get_display_safe_area(); if w.x <= 0 or a.size.x <= 0: return
	var k := get_viewport().get_visible_rect().size.x / w.x; inset = Vector2(clampf(a.position.x * k, 0, 90), clampf((w.x - a.end.x) * k, 0, 90))

## "Has become": a panel that slides in with the new shape turning in a column of light. Play goes on behind it.
func _evo_ui() -> void:
	var st := StyleBoxFlat.new(); st.bg_color = Color(0.05, 0.10, 0.16, 0.82); st.set_corner_radius_all(22); st.set_border_width_all(3); st.border_color = Color(0.95, 0.78, 0.40); st.set_content_margin_all(14)
	evo.add_theme_stylebox_override("panel", st); evo.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT); evo.offset_left = 30; evo.offset_right = 290; evo.offset_top = -130; evo.offset_bottom = 190; evo.visible = false; evo.mouse_filter = Control.MOUSE_FILTER_IGNORE; play.add_child(evo)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 2); evo.add_child(v); evo_l.st = st; evo_l.pod = podium(Vector2i(360, 360), true)
	var a := Label.new(); _lab(a, 18, body); v.add_child(a); evo_l.from = a; var pic := TextureRect.new(); pic.custom_minimum_size = Vector2(232, 210); pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; pic.texture = evo_l.pod.v.get_texture(); v.add_child(pic)
	var b := Label.new(); _lab(b, 30, fancy); v.add_child(b); evo_l.to = b; for l in [a, b]: l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
func evolved(id: String, st: int) -> void:
	evo_l.from.text = "%s has become" % Elements.rank(id, st - 1); evo_l.to.text = Elements.rank(id, st); evo_l.to.add_theme_color_override("font_color", Elements.color(id).lightened(0.4)); evo_l.st.border_color = Elements.color(id)
	on_podium(evo_l.pod, id, st, "idle"); if evo_l.pod.m.has_clip("roar"): evo_l.pod.m.once("roar", 1.2)
	evo.visible = true; evo.modulate.a = 0; if evo_l.has("tw") and evo_l.tw: evo_l.tw.kill()
	evo_l.tw = create_tween(); evo_l.tw.tween_property(evo, "modulate:a", 1.0, 0.3); evo_l.tw.tween_interval(4.0); evo_l.tw.tween_property(evo, "modulate:a", 0.0, 0.5); evo_l.tw.tween_callback(func() -> void: evo.visible = false; off_podium(evo_l.pod))

func _sheet(into: Control, t: String) -> void:
	var bg := ColorRect.new(); bg.color = Color(0.03, 0.08, 0.11, 0.97); bg.set_anchors_preset(Control.PRESET_FULL_RECT); into.add_child(bg); into.visible = false
	var l := Label.new(); _lab(l, 44, fancy, Color(1, 0.93, 0.7)); l.text = t; l.position = Vector2(60, 22); into.add_child(l)

## The creature book: every form, how far it has grown and its four moves.
func _book_ui() -> void:
	_sheet(book, "Creatures"); var g := GridContainer.new(); g.columns = 6; g.position = Vector2(56, 104); g.add_theme_constant_override("h_separation", 8); g.add_theme_constant_override("v_separation", 12); book.add_child(g)
	for id: String in Forms.S:
		var b := _btn("", func() -> void: if mixing: _mix_pick(id) else: _book_pick(id)); b.custom_minimum_size = Vector2(88, 104); b.icon = portraits[id]; b.expand_icon = true; b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER; b.add_theme_constant_override("icon_max_width", 76); b.focus_entered.connect(func() -> void: if not mixing: _book_pick(id)); g.add_child(b); book_btn[id] = b
	var back := _btn("Back", func() -> void: show_book(false)); back.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT); back.offset_left = 56; back.offset_top = -86; back.offset_bottom = -24; back.offset_right = 206; book.add_child(back)
	var mb := _btn("Mix", func() -> void: _mix_mode(not mixing)); book_l.mix = mb; mb.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT); mb.offset_left = 218; mb.offset_top = -86; mb.offset_bottom = -24; mb.offset_right = 396; book.add_child(mb)
	var fb := _btn("Fuse now", _mix_fuse); book_l.fuse = fb; fb.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT); fb.offset_left = 408; fb.offset_top = -86; fb.offset_bottom = -24; fb.offset_right = 624; fb.visible = false; book.add_child(fb)
	for q: Array in [[back, 150], [mb, 178], [fb, 216]]: q[0].custom_minimum_size.x = 0; q[0].size.x = q[1]
	book_l.pod = podium(Vector2i(560, 560), true); var pic := TextureRect.new(); pic.texture = book_l.pod.v.get_texture(); pic.set_anchors_preset(Control.PRESET_TOP_RIGHT); pic.offset_left = -650; pic.offset_right = -290; pic.offset_top = 30; pic.offset_bottom = 390; pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; book.add_child(pic); book_l.pic = pic
	for q in [["name", 36, fancy, -280, 50, 260], ["lv", 23, body, -280, 170, 260], ["grow", 18, body, -280, 236, 260], ["moves", 21, body, -640, 396, 610]]:
		var l := Label.new(); _lab(l, q[1], q[2]); l.set_anchors_preset(Control.PRESET_TOP_RIGHT); l.offset_left = q[3]; l.offset_right = q[3] + q[5]; l.offset_top = q[4]; l.autowrap_mode = TextServer.AUTOWRAP_WORD; book.add_child(l); book_l[q[0]] = l
	var bar := ProgressBar.new(); bar.max_value = 1; bar.show_percentage = false; bar.set_anchors_preset(Control.PRESET_TOP_RIGHT); bar.offset_left = -280; bar.offset_right = -40; bar.offset_top = 212; bar.offset_bottom = 226; book.add_child(bar); book_l.bar = bar
	for q in [["fill", Color(0.6, 0.9, 1.0)], ["background", Color(0.02, 0.05, 0.08)]]: var st := StyleBoxFlat.new(); st.bg_color = q[1]; st.set_corner_radius_all(7); bar.add_theme_stylebox_override(q[0], st)
func show_book(v: bool) -> void:
	if book.visible == v: return
	book.visible = v; mixing = false; book_l.fuse.visible = false; book_l.mix.text = "Mix"; book_l.mix.visible = game.bonds.taught() and game.bonds._mine().size() > 1; for id: String in book_btn: book_btn[id].modulate = Color.WHITE
	if v:
		for id: String in book_btn: (book_btn[id] as Button).disabled = not _known(id); (book_btn[id] as Button).add_theme_color_override("icon_disabled_color", Color(0.03, 0.07, 0.1))
		(book_btn[Mix.base(game.player.form)] as Button).grab_focus(); _book_pick(Mix.base(game.player.form))
	else: off_podium(book_l.pod); if menu.visible: (menu.get_node("V").get_child(1) as Button).grab_focus()
## Mix: choose two creatures or three. The first one leads and keeps its body. The choice is remembered for the Fuse button.
var mixing := false
var mix_l: Array = []
func _mix_mode(on: bool) -> void:
	mixing = on; book_l.mix.text = "Mix" if not on else "Done"; book_l.fuse.visible = on; var mine := game.bonds._mine(); mix_l = Array(str(game.flags.get("mix", "")).split("+", false)).filter(func(q: String) -> bool: return q in mine) if on else []
	for id: String in book_btn: (book_btn[id] as Button).disabled = id not in mine if on else not _known(id)
	if on: _mix_show()
	else:
		for id: String in book_btn: book_btn[id].modulate = Color.WHITE
		var was := Mix.base(game.player.form); book_id = ""; _book_pick(was)
func _mix_pick(id: String) -> void:
	if id in mix_l: mix_l.erase(id)
	elif mix_l.size() < Mix.MOST: mix_l.append(id)
	else: mix_l[-1] = id
	game.sfx("menumove"); _mix_show()
func _mix_show() -> void:
	for id: String in book_btn: book_btn[id].modulate = Color(1.35, 1.2, 0.7) if id in mix_l else Color(0.72, 0.78, 0.82)
	var id := Mix.of(mix_l); var b := game.bonds; book_l.bar.value = b.fill; (book_l.pic as TextureRect).modulate = Color.WHITE; (book_l.fuse as Button).disabled = id == "" or not b.full()
	if mix_l.size() > 1: game.flags.mix = "+".join(PackedStringArray(mix_l))
	if id == "":
		if mix_l.is_empty(): off_podium(book_l.pod)
		else: on_podium(book_l.pod, mix_l[0], game.stage(mix_l[0]))
		book_l.name.text = "Mix"; book_l.lv.text = ""; book_l.grow.text = "%s leads. Now choose who joins." % Forms.S[mix_l[0]].title if not mix_l.is_empty() else "%d fusions to find" % Mix.count(); book_l.moves.text = "Choose two creatures, or three.\nThe first one leads and keeps its body.\nThe others lend it their horns, wings, colours and powers."; return
	on_podium(book_l.pod, id, b.stage(id)); var s := Forms.s(id); book_l.name.text = s.title; book_l.name.add_theme_color_override("font_color", Color(s.color).lightened(0.35)); book_l.lv.text = "Level %d" % b.level(id)
	book_l.grow.text = ", ".join(PackedStringArray(Elements.all(id).map(func(e: String) -> String: return e.capitalize()))) + "\n" + ("The bond is full." if b.full() else ("Fused now." if not b.fused.is_empty() else "The bond is %d%% full." % int(b.fill * 100)))
	book_l.moves.text = "%s.\nPowers      %s\nUltimate   %s" % [s.hint, ", ".join(PackedStringArray(Forms.moves(id).map(func(m: Dictionary) -> String: return m.n))), Forms.ultimate(id)]
func _mix_fuse() -> void:
	var l := mix_l.duplicate(); show_book(false); if game.state == "pause" or menu.visible: game.pause(false)
	game.bonds.fuse(l)
func _known(id: String) -> bool: return id == "fenna" or id in game.unlocked or game.flags.has("fused_" + id)
func _book_pick(id: String) -> void:
	if not book.visible or (id == book_id and book_l.pod.m): return
	book_id = id; var known: bool = _known(id); var st := game.stage(id); on_podium(book_l.pod, id, st); (book_l.pic as TextureRect).modulate = Color.WHITE if known else Color(0.02, 0.05, 0.08)
	if not known: book_l.name.text = "?"; book_l.lv.text = "Still out there" if not Bonds.is_fused(id) else "Not fused yet"; book_l.grow.text = "%s and %s could become one." % Bonds.FUSE[id].map(func(q: String) -> String: return Elements.title(q) if q in game.unlocked else "someone else") if Bonds.is_fused(id) else "Beat the boss that holds this shape." if Forms.S[id].get("boss", false) else "Free it from its bramble cage."; book_l.moves.text = ""; book_l.bar.value = 0; return
	var s := Forms.s(id); var lv := game.level(id); book_l.name.text = Elements.rank(id, st); book_l.name.add_theme_color_override("font_color", Color(s.color).lightened(0.35)); book_l.lv.text = "Level %d   %s" % [lv, " and ".join(PackedStringArray(Elements.all(id).map(func(e: String) -> String: return e.capitalize())))]; book_l.bar.value = progress(id)
	var steps: Array = Elements.MOTES if id == "fenna" else Elements.LEVELS; var n: int = game.got.size() if id == "fenna" else int(game.grow.get(id, 0)); var what := "glimmer motes" if id == "fenna" else "glow"
	book_l.grow.text = ("%d more %s to level %d" % [steps[lv - 1] - n, what, lv + 1] if lv <= steps.size() else "Fully grown") + ("\nNext shape: %s" % Elements.rank(id, st + 1) if st < 3 and id != "fenna" else "")
	if Bonds.is_fused(id): book_l.grow.text = "%s and %s fused.\nIt grows as they do." % Bonds.FUSE[id].map(func(q: String) -> String: return Elements.title(q))
	book_l.moves.text = "Attack      %s\nSpecial     %s\nPowers     %s\nUltimate   %s%s\n%s" % [s.atk, s.spc if s.spc != "-" else "Glide and climb" if id == "fenna" else "Climbs cliffs", ", ".join(PackedStringArray(Forms.moves(id).map(func(m: Dictionary) -> String: return m.n if lv >= m.lv else "%s (level %d)" % [m.n, m.lv]))), Forms.ultimate(id), "" if lv >= 6 else "   (level 6)", s.hint]

func _credits_ui() -> void:
	_sheet(cred, "Credits"); var l := Label.new(); _lab(l, 18, body); l.position = Vector2(60, 92); l.text = CREDITS; cred.add_child(l)
	var back := _btn("Back", func() -> void: show_credits(false)); back.name = "Back"; back.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT); back.offset_left = 56; back.offset_top = -80; back.offset_bottom = -18; back.offset_right = 396; cred.add_child(back)
func show_credits(v: bool) -> void:
	cred.visible = v; if v: (cred.get_node("Back") as Button).grab_focus()
	elif menu.visible: (menu.get_node("V").get_child(0) as Button).grab_focus()
	elif title.visible: for c in title.get_children(): if c is VBoxContainer: (c.get_child(0) as Button).grab_focus()
const CREDITS := """Shapebloom is an original fan-made game. Characters, creatures, story and models are our own.

Music, cut into loops and levelled:
"Heroes Theme", "Mystical Theme", "Heroic Minority" and "Steeps of Destiny" by Alexandr Zhelanov, CC-BY 3.0
"Mystical Caverns" by MichaelTheCrow and "Lazy Day" by FoxSynergy, CC-BY 3.0
"Battle in the winter" by Johan Brodd, CC-BY 3.0
"Danza del bosque" by xXUnderTowerXx and "Ruinous Laments" by Eliot Corley, CC-BY-SA 3.0
All first published on opengameart.org.  Licences: creativecommons.org/licenses/by/3.0 and /by-sa/3.0

Ground, bark, rock and prop scans: Poly Haven, CC0
Sound effects: made for this game, and CC0 sounds from the fastmotion sfx pack
Fonts: Fredoka and Berkshire Swash, SIL Open Font License
Engine: Godot, MIT licence"""


# ---- talking and tasks ------------------------------------------------------------------------------------------------
var chat_box := PanelContainer.new()
var chat_txt := Label.new()
var chat_tab := PanelContainer.new()
var chat_name := Label.new()
var chat_n := 0.0
var chat_go := Label.new()
var bars: Array[ColorRect] = []
var chat_root := Control.new()
func _chat_ui() -> void:
	chat_root.set_anchors_preset(Control.PRESET_FULL_RECT); chat_root.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(chat_root); root.move_child(chat_root, play.get_index() + 1); chat_root.visible = false
	for i in 2: var b := ColorRect.new(); b.color = Color(0.02, 0.03, 0.04); b.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.set_anchors_preset(Control.PRESET_TOP_WIDE if i == 0 else Control.PRESET_BOTTOM_WIDE); chat_root.add_child(b); bars.append(b)
	var st := StyleBoxFlat.new(); st.bg_color = Color(0.98, 0.93, 0.80, 0.97); st.set_corner_radius_all(26); st.set_border_width_all(5); st.border_color = Color(0.55, 0.36, 0.18); st.content_margin_left = 38; st.content_margin_right = 38; st.content_margin_top = 28; st.content_margin_bottom = 20; st.shadow_color = Color(0, 0, 0, 0.35); st.shadow_size = 8
	chat_box.add_theme_stylebox_override("panel", st); chat_box.mouse_filter = Control.MOUSE_FILTER_IGNORE; chat_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); chat_box.offset_left = -480; chat_box.offset_right = 480; chat_box.offset_top = -196; chat_box.offset_bottom = -34; chat_root.add_child(chat_box)
	_lab(chat_txt, 28, body, Color(0.24, 0.16, 0.10)); chat_txt.add_theme_constant_override("outline_size", 0); chat_txt.autowrap_mode = TextServer.AUTOWRAP_WORD; chat_txt.vertical_alignment = VERTICAL_ALIGNMENT_TOP; chat_box.add_child(chat_txt)
	var tb := StyleBoxFlat.new(); tb.set_corner_radius_all(18); tb.set_border_width_all(4); tb.border_color = Color(0.55, 0.36, 0.18); tb.content_margin_left = 24; tb.content_margin_right = 24; tb.content_margin_top = 2; tb.content_margin_bottom = 4
	chat_tab.add_theme_stylebox_override("panel", tb); chat_tab.mouse_filter = Control.MOUSE_FILTER_IGNORE; chat_tab.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); chat_tab.offset_left = -450; chat_tab.offset_right = -450; chat_tab.offset_top = -222; chat_tab.offset_bottom = -176; chat_tab.grow_horizontal = Control.GROW_DIRECTION_END; chat_root.add_child(chat_tab)
	_lab(chat_name, 30, fancy); chat_tab.add_child(chat_name)
	_lab(chat_go, 20, body, Color(0.55, 0.36, 0.18)); chat_go.add_theme_constant_override("outline_size", 0); chat_go.text = "Tap to go on" if game.touch_ui else "E"; chat_go.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); chat_go.offset_left = 260; chat_go.offset_right = 446; chat_go.offset_top = -72; chat_go.offset_bottom = -44; chat_go.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; chat_root.add_child(chat_go)
func chat_open(n: String, c: Color) -> void:
	chat_root.visible = true; play.visible = false; chat_name.text = n; (chat_tab.get_theme_stylebox("panel") as StyleBoxFlat).bg_color = c.darkened(0.35); chat_box.pivot_offset = Vector2(480, 160); chat_box.scale = Vector2(0.9, 0.7); create_tween().tween_property(chat_box, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for i in 2: var b := bars[i]; b.offset_top = 0; b.offset_bottom = 0; create_tween().tween_property(b, "offset_bottom" if i == 0 else "offset_top", 44.0 if i == 0 else -26.0, 0.3)
func chat_line(t: String) -> void: chat_txt.text = t; chat_n = 0; chat_txt.visible_characters = 0
func chat_typing() -> bool: return chat_n < chat_txt.text.length()
func chat_all() -> void: chat_n = chat_txt.text.length(); chat_txt.visible_characters = -1
func chat_close() -> void: chat_root.visible = false; play.visible = true
func _chat_step(dt: float) -> void:
	if not chat_root.visible: return
	if chat_typing(): var was := int(chat_n); chat_n += dt * 48; chat_txt.visible_characters = int(chat_n); if was / 4 != int(chat_n) / 4: game.sfx("menumove", -20)
	chat_go.modulate.a = 0.0 if chat_typing() else 0.6 + 0.4 * sin(Time.get_ticks_msec() * 0.006)

## Nib's gift: an arrow by the mote counter that points to the nearest mote left here.
func _nose() -> void:
	var p := game.player.global_position; var best := INF; var at_ := Vector3.ZERO
	for m in game.world.motes: if is_instance_valid(m) and not m.is_queued_for_deletion() and m.global_position.distance_to(p) < best: best = m.global_position.distance_to(p); at_ = m.global_position
	if best == INF: return
	var d := at_ - p; var a := atan2(d.x, -d.z) + game.cam_yaw; var c := Vector2(290, 126); var f := Vector2(sin(a), -cos(a)); var s := Vector2(-f.y, f.x)
	disc.draw_circle(c, 17, Color(0.05, 0.12, 0.15, 0.8), true, -1, true); disc.draw_colored_polygon(PackedVector2Array([c + f * 13, c - f * 8 + s * 8, c - f * 4, c - f * 8 - s * 8]), Color(1, 0.86, 0.45)); _text(c + Vector2(24, 8), "%d m" % roundi(best), 18, Color(1, 0.9, 0.6))

var tasks := Control.new()
var task_list := VBoxContainer.new()
func _tasks_ui() -> void:
	tasks.set_anchors_preset(Control.PRESET_FULL_RECT); tasks.mouse_filter = Control.MOUSE_FILTER_STOP; root.add_child(tasks); root.move_child(tasks, book.get_index()); _sheet(tasks, "Tasks")
	var sc := ScrollContainer.new(); sc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); sc.offset_left = 60; sc.offset_right = -60; sc.offset_top = 96; sc.offset_bottom = -96; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; tasks.add_child(sc); task_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL; task_list.add_theme_constant_override("separation", 10); sc.add_child(task_list)
	var back := _btn("Back", func() -> void: show_tasks(false)); back.name = "Back"; back.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT); back.offset_left = -280; back.offset_right = -40; back.offset_top = -82; back.offset_bottom = -20; back.custom_minimum_size = Vector2(240, 58); tasks.add_child(back)
func show_tasks(v: bool) -> void:
	tasks.visible = v
	if not v: if menu.visible: (menu.get_node("V").get_child(2) as Button).grab_focus()
	if not v: return
	for c in task_list.get_children(): c.queue_free()
	var l := game.quests.log_(); l.sort_custom(func(a: Array, b: Array) -> bool: return [1, 0, 2][a[2]] < [1, 0, 2][b[2]])
	if l.is_empty(): l = [["Nothing yet", "The people of Rootholm are sure to have something for Fenna to do.", 0]]
	for q: Array in l:
		var row := HBoxContainer.new(); row.add_theme_constant_override("separation", 18); task_list.add_child(row); var dot := Label.new(); _lab(dot, 34, fancy, [Color(1, 0.86, 0.5), Color(0.6, 1.0, 0.6), Color(0.55, 0.65, 0.68)][q[2]]); dot.text = ["!", "?", "*"][q[2]]; dot.custom_minimum_size = Vector2(34, 0); dot.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; row.add_child(dot)
		var v2 := VBoxContainer.new(); v2.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v2.add_theme_constant_override("separation", -2); row.add_child(v2); var a := Label.new(); _lab(a, 27, fancy, Color(1, 0.93, 0.7) if q[2] < 2 else Color(0.65, 0.72, 0.74)); a.text = q[0] + ("   done" if q[2] == 2 else ""); v2.add_child(a); var b := Label.new(); _lab(b, 20, body, Color(0.92, 0.95, 0.95) if q[2] < 2 else Color(0.65, 0.72, 0.74)); b.text = q[1]; b.autowrap_mode = TextServer.AUTOWRAP_WORD; v2.add_child(b)
	(tasks.get_node("Back") as Button).grab_focus()

# ---- story scenes ----------------------------------------------------------------------------------------------------
var scene_root := Control.new()
var scene_bars: Array[ColorRect] = []
var scene_txt := Label.new()
var scene_go := Label.new()
var scene_n := 0.0
var _scene_tw: Tween
func _scene_ui() -> void:
	scene_root.set_anchors_preset(Control.PRESET_FULL_RECT); scene_root.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(scene_root); root.move_child(scene_root, white.get_index()); scene_root.visible = false
	for i in 2: var b := ColorRect.new(); b.color = Color(0.02, 0.03, 0.04); b.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.set_anchors_preset(Control.PRESET_TOP_WIDE if i == 0 else Control.PRESET_BOTTOM_WIDE); scene_root.add_child(b); scene_bars.append(b)
	_lab(scene_txt, 30, body); scene_txt.autowrap_mode = TextServer.AUTOWRAP_WORD; scene_txt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; scene_txt.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; scene_txt.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); scene_txt.offset_left = -470; scene_txt.offset_right = 470; scene_txt.offset_top = -98; scene_txt.offset_bottom = -8; scene_root.add_child(scene_txt)
	_lab(scene_go, 20, body, Color(0.85, 0.88, 0.85)); scene_go.text = "Skip" if game.touch_ui else "Space  Next     Esc  Skip"; scene_go.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT); scene_go.offset_left = -330 - inset.y; scene_go.offset_right = -34 - inset.y; scene_go.offset_top = 20; scene_go.offset_bottom = 56; scene_go.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; scene_root.add_child(scene_go)
func scene_open() -> void:
	scene_root.visible = true; play.visible = false; if _scene_tw: _scene_tw.kill()
	_scene_tw = create_tween().set_parallel(); for i in 2: var b := scene_bars[i]; b.offset_top = 0; b.offset_bottom = 0; _scene_tw.tween_property(b, "offset_bottom" if i == 0 else "offset_top", 72.0 if i == 0 else -106.0, 0.35).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
func scene_line(t: String) -> void: scene_txt.text = t; scene_n = 0; scene_txt.visible_characters = 0
func scene_typing() -> bool: return scene_n < scene_txt.text.length()
func scene_all() -> void: scene_n = scene_txt.text.length(); scene_txt.visible_characters = -1
func scene_close() -> void: scene_root.visible = false; play.visible = true
func _scene_step(dt: float) -> void: if scene_root.visible and scene_typing(): scene_n += dt * 42; scene_txt.visible_characters = int(scene_n)
