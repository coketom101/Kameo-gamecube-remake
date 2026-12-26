class_name Story
extends RefCounted
## Story scenes, played with the game's own models in the place where Fenna stands. An original reconstruction: the words
## and the events are ours. A scene is a list of shots. Every shot ends by itself, a press goes on to the next one, and
## what a scene changes in the game happens in `then`, so skipping never loses anything.

const WORDS := {
	"opening": ["Every creature in the Vale carries a light of its own, and the Great Tree keeps them all burning.", "Then the Hollow Bloom crept in, and closed its thorns round them one by one.", "It pulled the three Heartstones out of the tree, and set guards over them.", "But it missed one small light."],
	"maw": ["That was never a flower.", "Three heads, and not one of them asleep."],
	"golem": ["That heap of crystal was not lying there yesterday.", "It is looking for something to stand on."],
	"karst": ["The floor of the Glowdeep is moving.", "No. The floor is a shell."],
	"dusk": ["Nobody has lit these braziers for a hundred years.", "It wears the dark like a coat, and it has seen her."],
	"free_maw": "Without the thorns in it, it is only a flower that wanted some company.",
	"free_golem": "The light inside it was never angry. It was lost.",
	"free_karst": "It has carried a mountain for a hundred years. It would like to see the sky.",
	"free_dusk": "It kept watch over an empty city. Now it has someone to walk with.",
	"stone_glade": ["The Forest Heartstone is warm, like something that has just been let out of a drawer.", "Down the path, an old gate opens its eye."],
	"stone_canyon": ["The Glowdeep Heartstone. She can hear water in it.", "Another gate is waking. The air that comes through it smells of night."],
	"stone_ruins": ["The Moonfall Heartstone, the last of the three.", "Far away, in Rootholm, a leaf turns green."],
	"ending": ["Three stones, back where they grew.", "She has been holding her breath for sixty years.", "And everyone Fenna set free has come to see it.", "Under the roots, where nobody is looking, one black flower folds itself shut."],
}

var game: Game
var show := true  # off for tests that are about something else
var shots: Array = []
var i := -1
var t := 0.0
var then := Callable()
var lamp: OmniLight3D  # a soft light from beside the camera, for faces in the shade
var cast: Array[Node3D] = []  # models that are only here for the scene

func _init(g: Game) -> void: game = g
func on() -> bool: return game.state == "scene"

## Shot: secs, a and b (camera from and to), la and lb (looks from and to), fov, text, act (a Callable, only for show).
func play(list: Array, after := Callable()) -> void:
	if not show or game.state not in ["play", "versus"]:
		if after.is_valid(): after.call()
		return
	game.state = "scene"; game.lock = null; game.pouch_t = -1.0; game.player.velocity = Vector3.ZERO; game.player.invuln = maxf(game.player.invuln, 60.0); shots = list; then = after; i = -1; game.hud.scene_open(); lamp = OmniLight3D.new(); lamp.light_color = Color(1.0, 0.93, 0.82); lamp.light_specular = 0.2; lamp.omni_attenuation = 0.8; game.add_child(lamp); cast.append(lamp); _next()

func _next() -> void:
	i += 1; t = 0
	if i >= shots.size(): _end(); return
	var s: Dictionary = shots[i]; game.hud.scene_line(s.get("text", "")); if s.has("act"): s.act.call()
	_frame(0.0)

## Everything that is left is dropped at once; `then` still happens.
func skip() -> void: if on(): _end()
func _end() -> void:
	for n in cast: if is_instance_valid(n): n.queue_free()
	cast.clear(); shots = []; game.hud.scene_close(); game.state = "play"; game.mouse_idle = 0; game.cam_pos = game.player.global_position + Vector3.UP * 1.3; game.cam_yaw = game.player.yaw; game.cam_pitch = -0.18; game.player.invuln = 1.2
	var f := then; then = Callable(); if f.is_valid(): f.call()

func press() -> void:
	if not on() or t < 0.35: return
	if game.hud.scene_typing(): game.hud.scene_all()
	else: _next()

func tick(dt: float) -> void:
	t += dt
	if Input.is_action_just_pressed("pause"): skip(); return
	if Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("attack") or Input.is_action_just_pressed("catch"): press()
	if on() and t > float(shots[i].secs): _next()

## Called by the camera every frame.
func frame() -> void: _frame(clampf(t / float(shots[i].secs), 0, 1))
func _frame(k: float) -> void:
	var s: Dictionary = shots[i]; k = smoothstep(0.0, 1.0, k); var a: Vector3 = s.a; var la: Vector3 = s.la; var eye := a.lerp(s.get("b", a), k); var to := la.lerp(s.get("lb", la), k); var w := game.world
	eye.y = maxf(eye.y, w.height(eye.x, eye.z) + 0.35)
	if not s.get("free", false):
		var h := game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(to, eye, GladeWorld.SOLID)); if h: eye = to + (h.position - to) * 0.92
	game.cam.fov = lerpf(s.get("fov", 45.0), s.get("fov2", s.get("fov", 45.0)), k); game.cam.look_at_from_position(eye, to)
	var far := eye.distance_to(to); lamp.position = eye + game.cam.basis * Vector3(-0.8, 0.7, 0); lamp.omni_range = far * 2.0 + 1.0; lamp.light_energy = 0.0 if s.get("dark", false) else 0.9 * clampf((9.0 - far) / 4.0, 0.0, 1.0)
	if game.shake_v > 0: game.cam.position += Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * game.shake_v * 0.35

## A creature that takes part in the scene and leaves with it.
func actor(id: String, p: Vector3, yaw: float, clip := "idle", big := 1.0) -> CharModel:
	var m := CharModel.make(Elements.model(id), game.stage(id) if Forms.S.has(id) else 0); game.add_child(m); m.global_position = game.world.ground(p.x, p.z) if absf(game.world.height(p.x, p.z) - p.y) < 3.0 else p; m.rotation.y = yaw; m.scale *= big * (float(Forms.S[id].get("scale", 1.0)) * minf(Elements.SIZE[game.stage(id)], 1.5) if Forms.S.has(id) else 1.0); m.loop(clip); cast.append(m); return m

## How tall and how long a creature stands, measured on its meshes.
func _size(m: CharModel) -> Vector2:
	var v := Vector2(1.0, 0.5)
	for n: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		if not n.visible: continue
		var b := n.global_transform * n.get_aabb(); v.x = maxf(v.x, b.end.y - m.global_position.y); v.y = maxf(v.y, maxf(b.size.x, b.size.z) * 0.5)
	return v

## Points round someone: `out` metres away at an angle from where they face, `up` metres above their feet.
func round_(p: Vector3, yaw: float, ang: float, out: float, up: float) -> Vector3: var a := yaw + ang; return p + Vector3(-sin(a) * out, up, -cos(a) * out)

## Fenna in her own shape, whatever she was in the middle of.
func _herself() -> void:
	var pl := game.player; pl.rush = 0; pl.charge_t = 0; pl.burrow = 0; pl.zip = {}; if pl.form != "fenna": pl.set_form("fenna", false)

# ---- the scenes ----------------------------------------------------------------------------------------------------------
func _seen(k: String) -> bool:
	if game.flags.has("scene_" + k): return true
	game.flags["scene_" + k] = true; return false

## Before a new game, in the glade.
func opening(after: Callable) -> void:
	var w := game.world; var W: Array = WORDS.opening; var p := game.player.global_position; var yaw := game.player.yaw; var cage := w.v3(w.d.cages.stonehorn); var maw := w.ground(GladeWorld.BOSS[0], GladeWorld.BOSS[1])
	play([
		{"secs": 6.0, "a": Vector3(-7, 19, 60), "b": Vector3(1, 12, 40), "la": Vector3(0, 5, 10), "lb": Vector3(2, 3, -8), "fov": 56.0, "text": W[0], "free": true},
		{"secs": 5.2, "a": cage + Vector3(5.0, 2.4, 5.6), "b": cage + Vector3(2.4, 1.2, 4.0), "la": cage + Vector3.UP * 1.1, "fov": 44.0, "text": W[1]},
		{"secs": 5.2, "a": maw + Vector3(-9.5, 1.2, 13.0), "b": maw + Vector3(-5.0, 1.8, 11.0), "la": maw + Vector3.UP * 2.4, "lb": maw + Vector3.UP * 3.4, "fov": 50.0, "text": W[2], "act": func() -> void: game.sfx("roar", -14); game.shake(0.12)},
		{"secs": 4.6, "a": round_(p, yaw, 0.55, 2.6, 0.45), "b": round_(p, yaw, 0.2, 1.9, 1.35), "la": p + Vector3.UP * 0.5, "lb": p + Vector3.UP * 1.3, "fov": 42.0, "text": W[3], "act": func() -> void: game.player.act("cast", 1.8); game.after(0.7, func() -> void: if on(): Fx.sparkle(game.world, p + Vector3.UP * 1.3 + game.player.forward() * 0.5, Color(1, 0.85, 0.45), 30); game.sfx("shimmer", -4))},
		{"secs": 2.0, "a": round_(p, yaw, PI - 0.5, 2.8, 2.3), "b": round_(p, yaw, PI, 4.8, 1.95), "la": p + Vector3.UP * 1.2, "fov": 48.0, "fov2": 60.0},
	], after)

const BIG := {"maw": [7.6, 17.0], "golem": [4.4, 11.0], "karst": [3.2, 10.5], "dusk": [4.4, 10.0]}  # how tall, and how far away to stand

## The first time Fenna comes face to face with a boss.
func boss(b: Node3D, after: Callable) -> void:
	if _seen(b.flag): after.call(); return
	var W: Array = WORDS[b.flag]; var q := b.global_position; var p := game.player.global_position; var d := p - q; var yaw := atan2(-d.x, -d.z); var h: float = BIG[b.flag][0]; var r: float = BIG[b.flag][1]
	play([
		{"secs": 3.4, "a": round_(p, yaw + PI, PI - 0.45, 3.4, 1.9), "b": round_(p, yaw + PI, PI - 0.25, 2.7, 1.5), "la": q + Vector3.UP * h * 0.5, "fov": 64.0 if h > 6 else 52.0, "text": W[0]},
		{"secs": 3.4, "a": round_(q, yaw, 0.7, r, 0.7), "b": round_(q, yaw, 0.15, r * 0.78, 1.1), "la": q + Vector3.UP * h * 0.55, "lb": q + Vector3.UP * h * (0.75 if h > 6 else 0.6), "fov": 56.0 if h > 6 else 48.0, "text": W[1], "act": func() -> void: game.sfx("roar", 2); game.shake(0.35); Fx.dust(game.world, q, 24, 2.4); var m: Variant = b.get("model"); if m is CharModel: m.once("roar", 2.2)},
	], after)

## The boss without its thorns, meeting Fenna.
func freed(b: Node3D, after: Callable) -> void:
	if not show: after.call(); return
	var pl := game.player; _herself()
	if pl.global_position.y < game.world.height(pl.global_position.x, pl.global_position.z) - 0.3 or not pl.is_on_floor(): after.call(); return
	var p := pl.global_position; var yaw := pl.yaw; var o := round_(p, yaw, 0.0, 2.7, 0.0); var m := actor(b.form, o, yaw + PI, "idle"); var z := _size(m); o = round_(p, yaw, 0.0, 1.5 + minf(z.y, 2.0), 0.0); o.y = game.world.height(o.x, o.z); m.global_position = o; var mid := (p + o) * 0.5; var h := maxf(z.x, 1.7); var r := maxf(4.4, h * 1.75)
	play([
		{"secs": 4.4, "a": round_(mid, yaw, PI / 2 + 0.35, r * 1.2, h * 0.65), "b": round_(mid, yaw, PI / 2 - 0.1, r, h * 0.6), "la": mid + Vector3.UP * h * 0.5, "fov": 46.0, "text": WORDS["free_" + b.flag], "act": func() -> void: Fx.sparkle(game.world, o + Vector3.UP, Elements.color(b.form), 60); m.once("fidget", 2.4); game.sfx("shimmer", 0)},
		{"secs": 1.7, "a": round_(o, yaw, 2.5, r * 0.95, h * 0.55), "la": o + Vector3.UP * h * 0.55, "fov": 44.0, "act": func() -> void: m.once("roar", 1.4); game.sfx("roar", -8)},
	], after)

## The very first creature that comes out of a cage.
func friend(id: String, after: Callable) -> void:
	var pl := game.player; if _seen("friend") or pl.form != "fenna" or not pl.is_on_floor(): after.call(); return
	var p := pl.global_position; var yaw := pl.yaw; var o := round_(p, yaw, 0.0, 2.3, 0.0); if absf(game.world.height(o.x, o.z) - p.y) > 0.6: after.call(); return
	var m := actor(id, o, yaw + PI, "idle"); var mid := (p + o) * 0.5
	play([
		{"secs": 3.6, "a": round_(mid, yaw, -PI / 2 - 0.3, 4.6, 1.2), "b": round_(mid, yaw, -PI / 2 + 0.1, 3.9, 1.1), "la": mid + Vector3.UP * 0.85, "fov": 42.0, "text": "%s shakes off the last of the thorns, and looks her over." % Forms.S[id].title, "act": func() -> void: Fx.sparkle(game.world, o + Vector3.UP, Elements.color(id), 40); m.once("fidget", 2.2)},
		{"secs": 2.8, "a": round_(p, yaw, 1.35, 2.3, 1.3), "b": round_(p, yaw, 1.1, 1.8, 1.35), "la": p + Vector3.UP * 1.25, "fov": 40.0, "text": "Then it makes up its mind to stay.", "act": func() -> void: pl.act("cheer", 1.6); game.sfx("rescue", -4)},
	], after)

## Taking a Heartstone: Fenna holds it up, and somewhere a gate wakes.
func heartstone(c: Color, after: Callable) -> void:
	if not show: after.call(); return
	var w := game.world; var W: Array = WORDS["stone_" + w.region]; var pl := game.player; _herself()
	var p := pl.global_position; var yaw := pl.yaw; var s := MeshInstance3D.new(); s.mesh = w.prop("heartstone"); s.scale = Vector3.ONE * 0.28; var tone: Color = VillageWorld.STONES[["glade", "canyon", "ruins"].find(w.region)]; var sm := (s.mesh.surface_get_material(0) as ShaderMaterial).duplicate() as ShaderMaterial; sm.set_shader_parameter("color", tone); sm.set_shader_parameter("glow", 1.5); s.material_override = sm; game.add_child(s); s.global_position = p + Vector3.UP * 2.05; cast.append(s)
	var l := OmniLight3D.new(); l.light_color = tone; l.omni_range = 7; l.light_energy = 2.0; s.add_child(l); s.create_tween().tween_property(s, "rotation:y", TAU * 2, 12.0)
	var list := [{"secs": 5.0, "a": round_(p, yaw, 0.7, 3.4, 0.7), "b": round_(p, yaw, -0.25, 2.8, 1.3), "la": p + Vector3.UP * 1.3, "lb": p + Vector3.UP * 1.55, "fov": 44.0, "text": W[0], "act": func() -> void: pl.act("cheer", 2.2)}]
	var g: Array = w.gates.filter(func(q: Dictionary) -> bool: return q.need == w.won_flag)
	if not g.is_empty():
		var q: Vector3 = g[0].p; var to: Vector3 = g[0].out; var side := Vector3(-to.z, 0, to.x)
		list.append({"secs": 4.6, "a": q + to * 8.0 - side * 3.0 + Vector3.UP * 3.0, "b": q + to * 6.0 - side * 1.2 + Vector3.UP * 2.8, "la": q + Vector3.UP * 1.8, "fov": 46.0, "text": W[1], "act": func() -> void: w.gates_awake(game.flags); game.sfx("gate", 2); Fx.ring(w, q + Vector3.UP * 1.6, Color(0.4, 0.9, 1.0), 4.0); Fx.sparkle(w, q + Vector3.UP * 1.8, Color(0.4, 0.9, 1.0), 70)})
	else: list.append({"secs": 4.4, "a": round_(p, yaw, PI - 0.4, 3.6, 0.9), "b": round_(p, yaw, PI - 0.1, 4.6, 0.7), "la": p + Vector3.UP * 1.7, "lb": p + Vector3.UP * 2.7, "fov": 52.0, "text": W[1]})
	play(list, after)

## A creature grows into its next shape, when nothing is attacking.
func evolve(id: String, who: Node3D, after: Callable) -> void:
	var p := who.global_position; var yaw: float = who.yaw; var big: float = Elements.SIZE[game.stage(id)]; var h := 1.0 * big; var c := Elements.color(id); var m: CharModel = who.model
	var glow := func() -> void:
		m.flash(1.6); game.sfx("gather", 2)
		for k in 6: game.after(k * 0.2, func() -> void: if on(): Fx.ring(game.world, p + Vector3.UP * (0.2 + k * 0.32 * big), c, 3.0 - k * 0.3))
	var reveal := func() -> void:
		game.sfx("evolve", 0); game.shake(0.3); game.hud.flash(c); m.once("roar" if m.has_clip("roar") else "cheer", 1.4); game.create_tween().tween_method(func(v: float) -> void: if is_instance_valid(m): m.flash(v), 1.6, 0.0, 0.5)
		Fx.burst(game.world, p + Vector3.UP * h, {"n": 90, "c": Color(c * 1.6, 0.9), "c2": c, "v": 9.0, "damp": 6.0, "size": 0.35, "life": 1.0, "light": 4.0})
	play([
		{"secs": 1.4, "a": round_(p, yaw, 0.9, 5.2 * big, 0.9), "b": round_(p, yaw, 0.4, 3.9 * big, 0.8), "la": p + Vector3.UP * h * 0.8, "fov": 46.0, "act": glow},
		{"secs": 2.6, "a": round_(p, yaw, 0.4, 3.9 * big, 0.5), "b": round_(p, yaw, -0.35, 4.3 * big, 0.7), "la": p + Vector3.UP * h * 0.9, "fov": 46.0, "text": "%s has become %s!" % [Elements.rank(id, game.stage(id) - 1), Elements.rank(id, game.stage(id))] if Elements.NAMES.has(id) else "", "act": reveal},
	], _calm.bind(m, after))
func _calm(m: Variant, after: Callable) -> void:
	if is_instance_valid(m): m.flash(0.0)
	after.call()

## One long pointed petal, standing up from the origin and bending outwards; dark, with violet at its edges.
func _petal(mt: Material) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var P := []; var N := 9
	for a in N + 1:
		var u := float(a) / N; var wide := 0.052 * pow(sin(PI * clampf(pow(u, 0.75), 0.0, 1.0)), 0.8) + 0.004 * (1.0 - u); var y := 0.27 * u; var z := 0.075 * u * u
		for b in 5: var v := b / 2.0 - 1.0; P.append([Vector3(wide * v, y, z - 0.018 * v * v * sin(PI * u)), Color(0.02, 0.012, 0.03).lerp(Color(0.42, 0.06, 0.40), pow(absf(v), 3.0) * 0.8)])
	for a in N: for b in 4: for q: int in [a * 5 + b, a * 5 + b + 1, (a + 1) * 5 + b, a * 5 + b + 1, (a + 1) * 5 + b + 1, (a + 1) * 5 + b]: st.set_color(P[q][1]); st.add_vertex(P[q][0])
	st.generate_normals(); st.set_material(mt); return st.commit()

## All three stones are home.
func ending(after: Callable) -> void:
	var w := game.world as VillageWorld; var W: Array = WORDS.ending; var tr := w.ground(VillageWorld.TREE.x, VillageWorld.TREE.y); var pl := game.player; var ids := game.unlocked.filter(func(k: String) -> bool: return k != "fenna"); if game.touch_ui: ids = ids.slice(0, 9)
	var crowd := func() -> void:
		pl.act("cheer", 1.8); game.sfx("victory", 4)
		for n in ids.size():  # two rows in front of the tree
			var a := lerpf(-0.95, 0.95, (n + 0.5) / ids.size()); var r := 10.5 if n % 2 == 0 else 13.0; var o := tr + Vector3(sin(a) * r, 0, cos(a) * r); var m := actor(ids[n], o, atan2(-(tr.x - o.x), -(tr.z - o.z)) + PI + a * 0.4, "idle", 0.9)
			game.after(0.3 + n * 0.17, func() -> void: if is_instance_valid(m): m.once("roar" if n % 3 == 0 else "fidget", 1.6))
		for v in game.folk: v.act("cheer", 1.7)
	var petal := func() -> void:  # a black flower that shuts
		var mt := StandardMaterial3D.new(); mt.albedo_color = Color(0.4, 0.4, 0.4); mt.vertex_color_use_as_albedo = true; mt.cull_mode = BaseMaterial3D.CULL_DISABLED; mt.roughness = 0.45; mt.metallic_specular = 0.3; var f := Node3D.new(); game.add_child(f); cast.append(f); f.global_position = w.ground(tr.x + 4.4, tr.z + 5.0) + Vector3.UP * 0.22; f.scale = Vector3.ONE * 1.25; var leafy := _petal(mt)
		var stem := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 0.008; cy.bottom_radius = 0.014; cy.height = 0.26; var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.03, 0.03, 0.03); cy.material = sm; stem.mesh = cy; stem.position.y = -0.13; f.add_child(stem)
		for ring in 2:
			for k in 6:
				var hinge := Node3D.new(); f.add_child(hinge); hinge.rotation.y = (k + ring * 0.5) * TAU / 6; var m := MeshInstance3D.new(); m.mesh = leafy; m.scale = Vector3.ONE * (1.0 - ring * 0.22); hinge.add_child(m); m.rotation.x = 1.35 - ring * 0.45
				m.create_tween().tween_property(m, "rotation:x", 0.42 - ring * 0.22, 3.6).set_trans(Tween.TRANS_SINE).set_delay(0.6)
		game.sfx("roar", -22)
	var leaf := w.ground(tr.x + 4.4, tr.z + 5.0)
	play([
		{"secs": 5.0, "a": tr + Vector3(4.0, 3.2, 11.5), "b": tr + Vector3(0.8, 5.2, 9.6), "la": tr + Vector3(0, 4.4, 3.5), "lb": tr + Vector3(0, 5.4, 3.5), "fov": 46.0, "text": W[0], "free": true},
		{"secs": 5.4, "a": tr + Vector3(-6.0, 2.0, 27.0), "b": tr + Vector3(4.0, 7.0, 33.0), "la": tr + Vector3(0, 9.0, 0), "lb": tr + Vector3(0, 11.0, 0), "fov": 58.0, "text": W[1], "free": true, "act": func() -> void: Fx.sparkle(w, tr + Vector3.UP * 11, Color(1, 0.7, 0.85), 90)},
		{"secs": 6.4, "a": tr + Vector3(-9.0, 2.6, 21.5), "b": tr + Vector3(7.0, 3.6, 22.5), "la": tr + Vector3(0, 1.8, 8.0), "lb": tr + Vector3(0, 2.4, 8.0), "fov": 54.0, "text": W[2], "free": true, "act": crowd},
		{"secs": 5.4, "a": leaf + Vector3(1.0, 0.95, 1.9), "b": leaf + Vector3(0.5, 0.62, 1.15), "la": leaf + Vector3.UP * 0.24, "fov": 38.0, "text": W[3], "free": true, "dark": true, "act": petal},
	], after)
