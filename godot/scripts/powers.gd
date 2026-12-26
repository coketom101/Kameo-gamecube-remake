class_name Powers
extends Object
## What each creature's Power and Ultimate do. Fenna's own form and creatures thrown from the pouch share this.

## user: who does it. f: the way it faces. n: extra damage from its level.
static func use(g: Game, id: String, user: Node3D, f: Vector3, ultra: bool, n: int) -> void:
	var p := user.global_position; var c := Elements.color(id); var foe := near(g, p, 15.0); var at := foe.global_position if foe else p + f * 5.0; at.y = g.world.height(at.x, at.z) if absf(g.world.height(at.x, at.z) - at.y) < 2.5 else at.y
	if ultra: g.sfx("ultra", 2); g.shake(0.35); g.hud.flash(c); Fx.burst(g.world, p + Vector3.UP, {"n": 80, "c": c * 2.2, "c2": c, "v": 10.0, "damp": 6.0, "size": 0.4, "life": 0.9, "light": 7.0})
	match [id, ultra]:
		["fenna", false]: g.sfx("shimmer", -4); fan(g, user, f, 5, 0.26, 2 + n, id)
		["fenna", true]: wave(g, p, 9.0, 6 + n, id, Color(0.75, 0.88, 1.0)); rain(g, p, 7.0, 6, 3 + n, id, "star")
		["stonehorn", false]: g.sfx("quake", 0); wave(g, p, 5.5, 4 + n, id, c, 6.0)
		["stonehorn", true]: rain(g, at, 6.0, 9, 5 + n, id, "rock")
		["emberclaw", false]: g.sfx("flame", 0); dash(g, user, f, 3 + n)
		["emberclaw", true]: for i in 3: g.after(i * 0.22, func() -> void: g.sfx("blast", -2); wave(g, p, 5.0 + i * 2.2, 4 + n, id, Color(1.0, 0.42, 0.12), 4.0, true))
		["tidefin", false]: g.sfx("splash", 0); wave(g, p, 5.5, 3 + n, id, c, 8.0)
		["tidefin", true]: whirl(g, at, Vector3.ZERO, 4.6, 4.0, 2 + n, id, c, false)
		["clingtail", false]: g.sfx("spit", 0); snare(g, p, 6.5, 2 + n)
		["clingtail", true]: rain(g, at, 6.0, 16, 3 + n, id, "thorn")
		["galecrest", false]: g.sfx("whirl", 0); wave(g, p, 6.0, 2 + n, id, Color(0.85, 0.97, 1.0), 9.0); g.gust(p, 6.5)
		["galecrest", true]: whirl(g, p + f * 2.5, f * 4.5, 3.4, 4.0, 2 + n, id, Color(0.85, 0.97, 1.0), true)
		["magmaback", false]: row(g, p, f, 6, 4 + n, "bomb", "flame")
		["magmaback", true]: rain(g, at, 6.5, 8, 6 + n, "bomb", "magma")
		["lumisprite", false]: g.sfx("heal", 2); heal(g, p, 2 + n / 2); wave(g, p, 4.5, 1 + n, id, Color(1.0, 0.92, 0.6), 1.0)
		["lumisprite", true]: rain(g, at, 6.5, 14, 3 + n, id, "star"); heal(g, p, 4)
		["bramblemaw", false]: for i in 3: g.after(0.12 + i * 0.2, func() -> void: g.sfx("quake", -4); wave(g, p + (f * 2.4).rotated(Vector3.UP, (i - 1) * 0.7), 3.4, 3 + n, id, Elements.COL[["fire", "stone", "water"][i]], 5.0))
		["bramblemaw", true]: for k in 5: row(g, p, f.rotated(Vector3.UP, k * TAU / 5), 5, 5 + n, id, "thorn")
		["burrowfang", false]: g.sfx("quake", -2); row(g, p, f, 6, 4 + n, id, "sand"); row(g, p, f.rotated(Vector3.UP, 0.5), 4, 3 + n, id, "sand"); row(g, p, f.rotated(Vector3.UP, -0.5), 4, 3 + n, id, "sand")
		["burrowfang", true]: whirl(g, at, Vector3.ZERO, 5.0, 4.0, 3 + n, id, Color(1.0, 0.74, 0.42), false); rain(g, at, 4.0, 5, 4 + n, id, "rock")
		["frostmaw", false]: for k in 3: row(g, p, f.rotated(Vector3.UP, (k - 1) * 0.42), 5, 3 + n, id, "ice")
		["frostmaw", true]: whirl(g, p, f * 1.5, 6.0, 4.0, 2 + n, id, Color(0.8, 0.95, 1.0), true); rain(g, at, 6.5, 12, 3 + n, id, "ice")
		["karstback", false]: g.sfx("whirl", 2); for i in 3: g.after(i * 0.2, func() -> void: if is_instance_valid(user): wave(g, user.global_position, 3.4 + i * 0.6, 3 + n, id, c, 7.0))
		["karstback", true]: for i in 3: g.after(i * 0.3, func() -> void: g.sfx("quake", 0); wave(g, p, 5.0 + i * 2.4, 4 + n, id, Color(0.5, 0.9, 1.0), 6.0)); for k in 8: row(g, p, f.rotated(Vector3.UP, k * TAU / 8), 4, 4 + n, id, "crystal")
		["thornroot", false]: for k in 3: row(g, p, f.rotated(Vector3.UP, (k - 1) * 0.36), 6, 3 + n, id, "thorn")
		["thornroot", true]: g.sfx("heal", 2); heal(g, p, 4); wave(g, p, 7.0, 4 + n, id, Color(1.0, 0.62, 0.80), 6.0); snare(g, p, 8.0, 2 + n); rain(g, at, 6.0, 10, 3 + n, id, "thorn")
		["stormtail", false]: chain(g, p + Vector3.UP * 0.8, f, 5, 3 + n)
		["stormtail", true]: thunder(g, at, 6.5, 11, 5 + n)
		["duskwarden", false]: for i in 3: g.after(i * 0.16, func() -> void: if is_instance_valid(user): g.sfx("swing", 2); fan(g, user, f.rotated(Vector3.UP, (i - 1) * 0.2), 3, 0.34, 2 + n, id)); g.strike(user.global_position + f * 1.8 + Vector3.UP, 2.4, 2 + n, f, id)
		["duskwarden", true]: whirl(g, at, Vector3.ZERO, 5.5, 3.6, 2 + n, id, Color(0.62, 0.58, 1.2), false); rain(g, at, 6.5, 14, 4 + n, id, "star")
		["blazecrest", false]: g.sfx("flame", 2); dash(g, user, f, 4 + n); g.after(0.42, func() -> void: if is_instance_valid(user): g.sfx("blast", 0); wave(g, user.global_position, 5.5, 4 + n, id, Color(1.0, 0.55, 0.15), 6.0, true); g.gust(user.global_position, 6.0))
		["blazecrest", true]: whirl(g, at, Vector3.ZERO, 4.2, 3.6, 3 + n, id, Color(1.7, 0.85, 0.25), true); rain(g, at, 7.0, 14, 4 + n, id, "star"); for i in 3: g.after(0.3 + i * 0.3, func() -> void: g.sfx("blast", -2); wave(g, at, 5.0 + i * 2.2, 4 + n, id, Color(1.0, 0.55, 0.15), 5.0, true))
		["grovehorn", false]: g.sfx("quake", 0); wave(g, p, 6.0, 4 + n, id, c, 7.0); for k in 8: row(g, p, f.rotated(Vector3.UP, k * TAU / 8), 3, 4 + n, id, "thorn")
		["grovehorn", true]: g.sfx("heal", 2); heal(g, p, 6); snare(g, p, 9.0, 3 + n); rain(g, at, 7.0, 10, 5 + n, id, "rock"); for i in 2: g.after(0.25 + i * 0.45, func() -> void: g.sfx("quake", 0); wave(g, p, 6.0 + i * 3.0, 5 + n, id, Color(0.62, 1.0, 0.42), 7.0)); for k in 10: row(g, p, f.rotated(Vector3.UP, k * TAU / 10), 5, 4 + n, id, "thorn")
		["stormfin", false]: g.sfx("splash", 2); wave(g, p, 7.0, 4 + n, id, Color(0.35, 0.8, 1.0), 9.0); chain(g, p + Vector3.UP * 1.2, f, 6, 4 + n)
		["stormfin", true]: whirl(g, at, Vector3.ZERO, 6.0, 4.0, 3 + n, id, Color(0.35, 0.75, 1.2), false); thunder(g, at, 7.0, 14, 5 + n); g.after(1.4, func() -> void: g.sfx("splash", 2); wave(g, at, 8.0, 5 + n, id, Color(0.35, 0.8, 1.0), 9.0))
		["forgefang", false]: g.sfx("quake", 0); for k in 3: row(g, p, f.rotated(Vector3.UP, (k - 1) * 0.42), 6, 5 + n, id, "flame"); wave(g, p, 4.5, 3 + n, id, Color(1.0, 0.45, 0.12), 6.0, true)
		["forgefang", true]: g.sfx("quake", 2); for k in 9: row(g, at, f.rotated(Vector3.UP, k * TAU / 9), 4, 4 + n, id, "flame"); rain(g, at, 6.5, 12, 6 + n, id, "magma"); for i in 2: g.after(0.3 + i * 0.5, func() -> void: g.sfx("blast", 0); wave(g, at, 6.0 + i * 2.5, 5 + n, id, Color(1.0, 0.42, 0.10), 7.0, true))
		["auroramane", false]: g.sfx("crystal", 2); heal(g, p, 2); for k in 5: row(g, p, f.rotated(Vector3.UP, (k - 2) * 0.32), 6, 4 + n, id, "ice")
		["auroramane", true]: heal(g, p, 5); whirl(g, at, Vector3.ZERO, 5.6, 4.0, 3 + n, id, Color(0.45, 1.25, 1.0), true); rain(g, at, 7.0, 14, 5 + n, id, "star"); rain(g, at, 7.0, 10, 4 + n, id, "ice"); for i in 3: g.after(0.4 + i * 0.4, func() -> void: g.sfx("shimmer", 0); wave(g, at, 5.0 + i * 2.2, 3 + n, id, [Color(0.4, 1.0, 0.7), Color(0.35, 0.85, 1.0), Color(0.8, 0.55, 1.0)][i], 5.0))
		["briardrake", false]: g.sfx("quake", -2); snare(g, p, 7.5, 3 + n); for k in 7: row(g, p, f.rotated(Vector3.UP, k * TAU / 7), 4, 4 + n, id, "thorn")
		["briardrake", true]: heal(g, p, 4); snare(g, at, 9.0, 4 + n); rain(g, at, 7.0, 16, 5 + n, id, "thorn"); for i in 3: g.after(0.25 + i * 0.35, func() -> void: g.sfx("blast", -3); wave(g, at, 5.0 + i * 2.2, 5 + n, id, Elements.COL[["leaf", "fire", "water"][i]], 6.0, i == 1))
		["bastionback", false]: g.sfx("quake", 1); wave(g, p, 6.0, 4 + n, id, c, 7.0); for k in 10: row(g, p, f.rotated(Vector3.UP, k * TAU / 10), 2, 5 + n, id, "crystal")
		["bastionback", true]: g.sfx("quake", 3); rain(g, at, 7.0, 12, 7 + n, id, "crystal"); rain(g, at, 6.0, 9, 6 + n, id, "rock"); for i in 3: g.after(0.3 + i * 0.4, func() -> void: g.sfx("quake", 0); wave(g, p, 6.0 + i * 2.8, 5 + n, id, Color(0.72, 0.80, 1.0), 8.0))
		["stormwarden", false]: for i in 3: g.after(i * 0.16, func() -> void: if is_instance_valid(user): g.sfx("swing", 2); fan(g, user, f.rotated(Vector3.UP, (i - 1) * 0.2), 3, 0.34, 3 + n, id)); chain(g, p + Vector3.UP * 1.4, f, 6, 4 + n); g.strike(user.global_position + f * 1.8 + Vector3.UP, 2.6, 4 + n, f, id)
		["stormwarden", true]: whirl(g, at, Vector3.ZERO, 6.0, 4.0, 3 + n, id, Color(0.42, 0.50, 1.2), false); thunder(g, at, 7.0, 16, 6 + n); rain(g, at, 6.5, 10, 5 + n, id, "star")
		["prismgolem", false]: g.sfx("crystal", 2); for k in 8: g.shoot(p + Vector3.UP * 1.1 + f.rotated(Vector3.UP, k * TAU / 8) * 1.2, f.rotated(Vector3.UP, k * TAU / 8), id, Vector3.INF, 3 + n, Color.from_hsv(k / 8.0, 0.55, 1.0))
		["prismgolem", true]: rain(g, at, 7.0, 14, 5 + n, id, "crystal")

## One of the powers in Forms.moves.
static func cast(g: Game, m: Dictionary, user: Node3D, f: Vector3, n: int) -> void:
	if m.k == 0: use(g, m.src, user, f, false, n)
	elif m.k == 3: _bonus(g, m, user, f, n)
	else: more(g, m.src, user, f, m.k, n)

## The bonus power of a fusion: the team attack of two that are in it, at full strength and without the bond.
static func _bonus(g: Game, m: Dictionary, user: Node3D, f: Vector3, n: int) -> void:
	var p := user.global_position; var foe := near(g, p, 15.0); var at := foe.global_position if foe else p + f * 5.0; if absf(g.world.height(at.x, at.z) - at.y) < 2.5: at.y = g.world.height(at.x, at.z)
	var a: String = m.src; var b: String = m.with; if Elements.of(a) > Elements.of(b): var s := a; a = b; b = s
	var ca := Elements.color(a); var cb := Elements.color(b); g.sfx("gather", 2); for i in 3: Fx.ring(g.world, p + Vector3.UP * (0.2 + 0.4 * i), ca if i % 2 == 0 else cb, 3.4 - i * 0.6)
	g.after(0.15, func() -> void: g.bonds._strike(m.n, a, b, at, 3 + n, ca, cb))

## A fusion's ultimate is everyone's, one after the other, and all at once at the end.
static func ultimate(g: Game, id: String, user: Node3D, f: Vector3, n: int) -> void:
	var b := Mix.base(id); use(g, b, user, f, true, n + (1 if b != id else 0)); var ex := Mix.extra(id)
	for i in ex.size(): g.after(0.7 * (i + 1), func() -> void: if is_instance_valid(user): use(g, ex[i], user, f, true, n))
	if not ex.is_empty(): g.after(0.7 * (ex.size() + 1), func() -> void: if is_instance_valid(user): for q: String in Mix.parts(id): wave(g, user.global_position, 7.0, 3 + n, q, Mix.PART[q][3], 6.0))

## The powers of levels 5 (k = 1) and 8 (k = 2).
static func more(g: Game, id: String, user: Node3D, f: Vector3, k: int, n: int) -> void:
	var p := user.global_position; var c := Elements.color(id); var foe := near(g, p, 15.0); var at := foe.global_position if foe else p + f * 5.0; if absf(g.world.height(at.x, at.z) - at.y) < 2.5: at.y = g.world.height(at.x, at.z)
	var d := (foe.centre() - (p + Vector3.UP)).normalized() if foe else f
	match [id, k]:
		["fenna", 1]: orbit(g, user, "star", 6, 6.0, 2 + n, id, c)
		["fenna", 2]: beam(g, user, d, 13.0, 3 + n, id, Color(0.75, 0.90, 1.3))
		["stonehorn", 1]: ward(g, user, id, 4, 12.0); wave(g, p, 4.0, 3 + n, id, c, 5.0)
		["stonehorn", 2]: orbit(g, user, "rock", 5, 7.0, 4 + n, id, c)
		["emberclaw", 1]: orbit(g, user, "flame", 6, 6.0, 3 + n, id, c)
		["emberclaw", 2]: for i in 6: row(g, at, f.rotated(Vector3.UP, i * TAU / 6), 4, 4 + n, id, "flame")
		["tidefin", 1]: ward(g, user, id, 4, 12.0); heal(g, p, 1); wave(g, p, 4.5, 2 + n, id, c, 8.0)
		["tidefin", 2]: g.sfx("splash", 2); beam(g, user, d, 13.0, 3 + n, id, Color(0.25, 0.75, 1.3))
		["clingtail", 1]: hop(g, user, at, 4 + n, id, c, 4.0); g.after(0.62, func() -> void: if is_instance_valid(user): snare(g, user.global_position, 4.5, 1 + n))
		["clingtail", 2]: orbit(g, user, "thorn", 7, 7.0, 3 + n, id, c)
		["galecrest", 1]: g.sfx("whirl", 0); for i in 3: g.after(i * 0.18, func() -> void: if is_instance_valid(user): fan(g, user, f, 7, 0.20, 2 + n, id))
		["galecrest", 2]: hop(g, user, at, 6 + n, id, Color(0.85, 0.97, 1.0), 6.0); g.after(0.62, func() -> void: if is_instance_valid(user): g.gust(user.global_position, 6.5))
		["magmaback", 1]: ward(g, user, id, 4, 12.0); wave(g, p, 4.5, 4 + n, "bomb", Color(1.0, 0.42, 0.12), 5.0, true)
		["magmaback", 2]: rain(g, at, 1.0, 3, 6 + n, "bomb", "magma"); g.after(0.55, func() -> void: g.sfx("blast", 3); g.shake(0.7); wave(g, at, 7.0, 6 + n, "bomb", Color(1.0, 0.42, 0.12), 7.0, true))
		["lumisprite", 1]: beam(g, user, d, 13.0, 3 + n, id, Color(1.4, 1.15, 0.5))
		["lumisprite", 2]: heal(g, p, 2); orbit(g, user, "star", 8, 7.0, 3 + n, id, c)
		["bramblemaw", 1]: for i in 3: beam(g, user, d.rotated(Vector3.UP, (i - 1) * 0.30), 11.0, 2 + n, id, Color(Elements.COL[["stone", "fire", "water"][i]]) * 1.2)
		["bramblemaw", 2]: whirl(g, p + f * 2.5, Vector3.ZERO, 4.2, 1.6, 2 + n, id, c, false); g.after(1.5, func() -> void: if is_instance_valid(user): g.sfx("roar", 2); g.shake(0.4); g.strike(p + f * 2.5 + Vector3.UP * 0.8, 3.4, 9 + n * 2, f, id); Fx.burst(g.world, p + f * 2.5 + Vector3.UP, {"n": 60, "c": c * 1.6, "v": 10.0, "size": 0.4, "life": 0.5, "light": 6.0}); heal(g, p, 2))
		["prismgolem", 1]: beam(g, user, d, 14.0, 4 + n, id, Color(1.1, 0.7, 1.3))
		["prismgolem", 2]: ward(g, user, id, 5, 14.0); for i in 8: row(g, p, f.rotated(Vector3.UP, i * TAU / 8), 2, 4 + n, id, "crystal")
		["burrowfang", 1]: rain(g, at, 0.8, 3, 5 + n, id, "rock")
		["burrowfang", 2]: hop(g, user, at, 6 + n, id, c, 5.5); g.after(0.62, func() -> void: if is_instance_valid(user): for i in 6: row(g, user.global_position, f.rotated(Vector3.UP, i * TAU / 6), 3, 3 + n, id, "sand"))
		["frostmaw", 1]: ward(g, user, id, 4, 12.0); for i in 6: row(g, p, f.rotated(Vector3.UP, i * TAU / 6), 2, 3 + n, id, "ice")
		["frostmaw", 2]: orbit(g, user, "ice", 7, 7.0, 3 + n, id, c)
		["karstback", 1]: orbit(g, user, "crystal", 6, 7.0, 5 + n, id, c)
		["karstback", 2]: beam(g, user, d, 14.0, 5 + n, id, Color(0.45, 1.1, 1.3))
		["thornroot", 1]: snare(g, p, 5.0, 1 + n); for i in 4: g.after(i * 1.2, func() -> void: if is_instance_valid(user): heal(g, user.global_position, 1); Fx.ring(g.world, user.global_position + Vector3.UP * 0.2, Color(1.0, 0.62, 0.80), 4.0))
		["thornroot", 2]: snare(g, at, 8.0, 3 + n); for i in 8: row(g, at + f.rotated(Vector3.UP, i * TAU / 8) * 5.0, f.rotated(Vector3.UP, i * TAU / 8 + PI), 3, 4 + n, id, "thorn")
		["stormtail", 1]: orbit(g, user, "spark", 6, 6.0, 3 + n, id, c)
		["stormtail", 2]: hop(g, user, at, 4 + n, id, c, 4.5); g.after(0.65, func() -> void: if is_instance_valid(user): thunder(g, user.global_position, 4.5, 6, 4 + n))
		["duskwarden", 1]: ward(g, user, id, 5, 14.0); orbit(g, user, "star", 4, 6.0, 3 + n, id, Color(0.66, 0.62, 1.0))
		["duskwarden", 2]: beam(g, user, d, 14.0, 4 + n, id, Color(0.60, 0.52, 1.4))

static func bubble() -> MeshInstance3D:
	var m := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 1.0; s.height = 2.0; m.mesh = s; var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/bubble.gdshader"); m.material_override = sm; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return m
## A shield round Fenna, whoever makes it.
static func ward(g: Game, user: Node3D, id: String, blows: int, secs: float) -> void:
	var c: Color = Mix.PART[id][3] if Mix.PART.has(id) else Elements.color(id); g.player.shield(c, blows, secs); g.sfx("shimmer", 0); g.sfx("gather", -4)
	for q: Node3D in [user, g.player]: Fx.ring(g.world, q.global_position + Vector3.UP * 0.3, c, 2.8); Fx.sparkle(g.world, q.global_position + Vector3.UP, c, 40)

## Things that circle whoever made them and hit what they pass.
static func orbit(g: Game, user: Node3D, kind: String, n: int, secs: float, dmg: int, src: String, c: Color) -> void:
	var was: Variant = user.get_meta("orbit") if user.has_meta("orbit") else null; if is_instance_valid(was): was.queue_free()  # one ring at a time
	var hub := Node3D.new(); user.set_meta("orbit", hub); g.world.add_child(hub); hub.global_position = user.global_position; g.sfx("whirl", 0); g.sfx("summon", -4); var r := 2.7
	for i in n:
		var h := Node3D.new(); hub.add_child(h); var a := i * TAU / n; h.position = Vector3(cos(a) * r, 0.9 + 0.25 * sin(i * 2.4), sin(a) * r)
		if kind in ["flame", "spark"]: h.add_child(Fx.particles({"n": 26, "once": false, "life": 0.45, "c": Color(2.6, 1.4, 0.4) if kind == "flame" else Color(1.5, 2.0, 3.0), "c2": Color(1.5, 0.3, 0.05) if kind == "flame" else Color(0.5, 0.8, 1.6), "v": 0.8, "g": Vector3(0, 2, 0), "size": 0.75 if kind == "flame" else 0.45, "r": 0.16}))
		else: var m := _drop(g, kind); m.scale *= {"star": 0.8, "rock": 0.5}.get(kind, 0.62); m.rotation = Vector3(0, -a, 0.5 if kind != "rock" else randf() * 3.0); h.add_child(m)
	var st := {"t": 0.0, "hit": 0.0}; var tw := hub.create_tween()
	tw.tween_method(func(t: float) -> void:
		var dt: float = t - st.t; st.t = t; if not is_instance_valid(user) or (user is Player and g.state not in ["play", "vortex"]): hub.visible = false; return
		hub.visible = true; hub.global_position = user.global_position; hub.rotation.y = -t * 4.4; hub.scale = Vector3.ONE * clampf(minf(t * 3.0, (secs - t) * 2.5), 0.05, 1.0); st.hit -= dt
		if st.hit > 0: return
		var any := false
		for e in g.enemies.duplicate():
			if not is_instance_valid(e) or e.state in ["dead", "held", "asleep"]: continue
			var q: Vector3 = e.centre() - hub.global_position; if absf(q.y) > 3.0 + e.rad or Vector2(q.x, q.z).length() > r + 0.8 + e.rad: continue
			any = true; q.y = 0; Fx.burst(g.world, e.centre(), {"n": 12, "c": c * 1.6, "v": 6.0, "size": 0.3, "life": 0.3}); if kind == "spark": Fx.zap(g.world, hub.global_position + Vector3.UP, e.centre(), 0.07)
			e.damage(dmg, q.normalized(), src)
		if any: st.hit = 0.55; g.sfx("hit", -8), 0.0, secs, secs)
	tw.tween_callback(hub.queue_free)

## A ray that burns for a moment along a line and then thins out.
static func beam(g: Game, user: Node3D, f: Vector3, l: float, dmg: int, src: String, c: Color) -> void:
	var a := user.global_position + Vector3.UP * 1.1 + f * 0.7; var h := g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, a + f * l, GladeWorld.SOLID)); if h: l = maxf(1.5, a.distance_to(h.position))
	g.sfx("ultra", -4); g.sfx("shimmer", 0); g.shake(0.3); var n := Node3D.new(); g.world.add_child(n); n.global_position = a; var side := f.cross(Vector3.UP if absf(f.y) < 0.95 else Vector3.RIGHT).normalized(); n.basis = Basis(side, f, side.cross(f))
	for i in 3:
		var m := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.height = l; cy.top_radius = [0.10, 0.22, 0.42][i]; cy.bottom_radius = cy.top_radius * 0.8; cy.radial_segments = 14; cy.cap_top = false; cy.cap_bottom = false; var mt := Fx.mat(true); mt.vertex_color_use_as_albedo = false; mt.albedo_texture = null; mt.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; mt.albedo_color = [Color(1.6, 1.6, 1.6, 1.0), Color(c * 1.3, 0.55), Color(c, 0.22)][i]; cy.material = mt; m.mesh = cy; m.position.y = l * 0.5; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(m)
	var lt := OmniLight3D.new(); lt.light_color = Color(c.r, c.g, c.b).clamp(); lt.light_energy = 4.0; lt.omni_range = 9.0; lt.position.y = minf(l * 0.6, 4.0); n.add_child(lt)
	n.scale = Vector3(0.1, 1, 0.1); var tw := n.create_tween(); tw.tween_property(n, "scale", Vector3(1.2, 1, 1.2), 0.08); tw.tween_property(n, "scale", Vector3(0.9, 1, 0.9), 0.5); tw.tween_property(n, "scale", Vector3(0.02, 1, 0.02), 0.18); tw.tween_callback(n.queue_free)
	Fx.burst(g.world, a + f * l, {"n": 50, "c": c * 1.6, "c2": c, "v": 8.0, "size": 0.45, "life": 0.6, "light": 6.0}); Fx.ring(g.world, a - Vector3.UP * 0.8, c, 2.2)
	for k in 3: g.after(k * 0.2, func() -> void: _along(g, a, f, l, dmg, src))
static func _along(g: Game, a: Vector3, f: Vector3, l: float, dmg: int, src: String) -> void:
	for e in g.enemies.duplicate():
		if not is_instance_valid(e) or e.state in ["dead", "held", "asleep"]: continue
		var q: Vector3 = e.centre(); var t := clampf((q - a).dot(f), 0.0, l); if q.distance_to(a + f * t) < e.rad + 0.75: Fx.burst(g.world, q, {"n": 14, "c": Elements.color(src) * 1.6, "v": 6.0, "size": 0.3, "life": 0.3}); e.damage(dmg, f, src)
	var c := 0.0
	while c < l: g.hit_cages(a + f * c, 1.0, dmg); c += 1.5

## A great leap that comes down on a foe.
static func hop(g: Game, user: Node3D, to: Vector3, dmg: int, src: String, c: Color, r: float) -> void:
	var d := to - user.global_position; d.y = 0; d = d.limit_length(9.0); g.sfx("jump", 0); Fx.dust(g.world, user.global_position, 14, 1.4); var up := 9.5
	if user is Player: user.velocity.y = up; user.air_t = 1.0; user.leap = d / 0.62; user.invuln = maxf(user.invuln, 0.8)
	elif user is CharacterBody3D: user.velocity = d / 0.62 + Vector3.UP * up
	g.after(0.36, func() -> void: if is_instance_valid(user): user.velocity.y = -20.0)
	g.after(0.56, func() -> void:
		if not is_instance_valid(user): return
		if user is Player: user.leap = Vector3.ZERO
		g.sfx("quake", 0); g.shake(0.45); wave(g, user.global_position, r, dmg, src, c, 6.0))

static func near(g: Game, p: Vector3, r: float) -> Foe:
	if g.lock and is_instance_valid(g.lock): return g.lock
	var best: Foe = null; var bd := r
	for e in g.enemies: if is_instance_valid(e) and e.state not in ["dead", "held", "asleep"] and e.centre().distance_to(p) < bd: bd = e.centre().distance_to(p); best = e
	return best

## Lightning that jumps from one foe to the next.
static func chain(g: Game, from: Vector3, f: Vector3, jumps: int, dmg: int) -> void:
	g.sfx("blast", -4); var hit: Array = []; var a := from
	for i in jumps:
		var best: Foe = null; var bd := 11.0 if i == 0 else 8.0
		for e in g.enemies: if is_instance_valid(e) and e not in hit and e.state not in ["dead", "held", "asleep"] and e.centre().distance_to(a) < bd: bd = e.centre().distance_to(a); best = e
		if best == null: break
		hit.append(best); var b := best.centre(); var s := a; a = b
		g.after(i * 0.09, func() -> void: Fx.zap(g.world, s, b, 0.10); Fx.burst(g.world, b, {"n": 22, "c": Color(1.4, 1.9, 2.8), "c2": Color(0.5, 0.8, 1.6), "v": 7.0, "size": 0.35, "life": 0.4, "light": 5.0}); g.sfx("crystal", -4); if is_instance_valid(best) and best.state != "dead": best.damage(dmg, f, "stormtail"))
	if hit.is_empty(): for k in 3: Fx.zap(g.world, from, from + f.rotated(Vector3.UP, (k - 1) * 0.5) * 6.0 - Vector3.UP * 0.6, 0.07)
## Bolts out of the sky, aimed at whatever is still standing there.
static func thunder(g: Game, p: Vector3, r: float, n: int, dmg: int) -> void:
	for i in n:
		g.after(0.12 + i * 0.16, func() -> void:
			var t := p + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).limit_length(1) * r; t.y = g.world.height(t.x, t.z)
			var foes := g.enemies.filter(func(e: Variant) -> bool: return is_instance_valid(e) and e.state not in ["dead", "asleep"] and e.global_position.distance_to(p) < r + 3.0)
			if not foes.is_empty() and i % 4 != 3: t = foes[i % foes.size()].global_position
			for k in 2: Fx.zap(g.world, t + Vector3(randf_range(-3, 3), 15, randf_range(-3, 3)), t, 0.16 - 0.06 * k)
			g.sfx("blast", -4); g.shake(0.25); Fx.burst(g.world, t + Vector3.UP * 0.3, {"n": 30, "c": Color(1.5, 2.0, 3.0), "c2": Color(0.5, 0.8, 1.6), "v": 9.0, "size": 0.45, "life": 0.45, "light": 9.0}); Fx.ring(g.world, t + Vector3.UP * 0.15, Color(0.8, 1.1, 1.8), 2.8); g.strike(t + Vector3.UP * 0.7, 1.7, dmg, Vector3.ZERO, "stormtail"))

static func fan(g: Game, user: Node3D, f: Vector3, n: int, spread: float, dmg: int, id: String) -> void:
	for i in n: var d := f.rotated(Vector3.UP, (i - (n - 1) * 0.5) * spread); g.shoot(user.global_position + Vector3.UP * 1.1 + d * 0.6, d, id, Vector3.INF, dmg)

## A ring that spreads over the ground and hits each foe as it reaches it.
static func wave(g: Game, p: Vector3, r: float, dmg: int, src: String, c: Color, lift := 4.0, fire := false) -> void:
	for i in 3: Fx.ring(g.world, p + Vector3.UP * (0.15 + i * 0.28), Color(c * 1.5, 0.9), r * (1.0 - i * 0.14))
	Fx.dust(g.world, p, 22, 1.8); g.shake(0.3)
	for i in 14: var a := i * TAU / 14; Fx.burst(g.world, p + Vector3(cos(a), 0.05, sin(a)) * r * 0.55, {"n": 9, "c": c * 1.9, "c2": c, "v": 7.0 if fire else 5.0, "dir": Vector3(cos(a) * 0.7, 1, sin(a) * 0.7), "spread": 18.0, "size": 0.75 if fire else 0.4, "life": 0.55, "damp": 4.0})
	for e in g.enemies.duplicate():
		if not is_instance_valid(e) or e.state == "dead" or Vector2(e.centre().x - p.x, e.centre().z - p.z).length() > r + e.rad or absf(e.centre().y - p.y) > 4.0: continue
		var d: Vector3 = e.centre() - p; d.y = 0; g.after(d.length() / 20.0, func() -> void: if is_instance_valid(e) and e.state != "dead": e.damage(dmg, d.normalized(), src); if is_instance_valid(e) and e is Thornling: e.velocity.y = lift)
	g.hit_cages(p, r * 0.6, 3)

static func _drop(g: Game, kind: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	match kind:
		"rock", "magma":
			m.mesh = g.world.prop("rock_a"); m.scale = Vector3.ONE * randf_range(0.75, 1.15)
			if kind == "magma": var sm := StandardMaterial3D.new(); sm.albedo_texture = g.world.tex("rock"); sm.uv1_triplanar = true; sm.albedo_color = Color(0.5, 0.3, 0.25); sm.emission_enabled = true; sm.emission = Color(1, 0.35, 0.05); sm.emission_energy_multiplier = 1.4; m.material_override = sm
		"thorn": var c := CylinderMesh.new(); c.top_radius = 0.17; c.bottom_radius = 0.0; c.height = 1.5; c.radial_segments = 7; var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.80, 0.68, 0.42); sm.roughness = 0.5; c.material = sm; m.mesh = c
		"ice": m.mesh = g.world.prop("heartstone"); m.scale = Vector3(0.65, 1.6, 0.65); var im := ShaderMaterial.new(); im.shader = load("res://shaders/crystal.gdshader"); im.set_shader_parameter("color", Color(0.72, 0.93, 1.0)); im.set_shader_parameter("glow", 0.45); m.material_override = im
		"crystal": m.mesh = g.world.prop("heartstone"); m.scale = Vector3(0.7, 1.3, 0.7); var cm := ShaderMaterial.new(); cm.shader = load("res://shaders/crystal.gdshader"); cm.set_shader_parameter("color", Color.from_hsv(randf(), 0.55, 1.0)); cm.set_shader_parameter("glow", 1.0); m.material_override = cm
		_: var q := QuadMesh.new(); q.size = Vector2(1.5, 1.5); var mt := Fx.mat(true); mt.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; mt.vertex_color_use_as_albedo = false; mt.albedo_color = Color(2.2, 2.0, 1.3); q.material = mt; m.mesh = q
	return m

## Things falling out of the sky, aimed at whatever is still standing there.
static func rain(g: Game, p: Vector3, r: float, n: int, dmg: int, src: String, kind: String) -> void:
	var c: Color = {"rock": Color(1.0, 0.85, 0.6), "magma": Color(1.0, 0.5, 0.15), "thorn": Color(0.7, 1.0, 0.45), "crystal": Color(0.9, 0.8, 1.2), "ice": Color(0.7, 0.92, 1.15)}.get(kind, Color(1.0, 0.95, 0.65))
	for i in n:
		g.after(0.12 + i * 0.11, func() -> void:
			var t := p + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).limit_length(1) * r
			var foes := g.enemies.filter(func(e: Variant) -> bool: return is_instance_valid(e) and e.state not in ["dead", "asleep"] and e.global_position.distance_to(p) < r + 3.0)
			if not foes.is_empty() and i % 3 != 2:
				var e: Foe = foes[i % foes.size()]; t = e.global_position + Vector3(randf_range(-0.5, 0.5), 0, randf_range(-0.5, 0.5)); if e is MawHead: t = e.centre()
			else: t.y = g.world.height(t.x, t.z)
			var m := _drop(g, kind); g.world.add_child(m); var top := t + Vector3(randf_range(-2, 2), 10, randf_range(-2, 2)); m.global_position = top
			var tr := MeshInstance3D.new(); var tq := QuadMesh.new(); tq.size = Vector2(1.1 if kind != "star" else 0.7, 6.5); tq.center_offset = Vector3(0, 2.6, 0); var tm := Fx.mat(true); tm.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y; tm.vertex_color_use_as_albedo = false; tm.albedo_color = Color(c * 1.7, 0.85); tq.material = tm; tr.mesh = tq; tr.top_level = true; tr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.add_child(tr); tr.global_position = top
			var tw := m.create_tween(); tw.set_parallel(); tw.tween_property(m, "global_position", t, 0.34).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); tw.tween_property(tr, "global_position", t, 0.34).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			if kind in ["rock", "magma", "crystal"]: tw.tween_property(m, "rotation", Vector3(randf() * 5, randf() * 5, 0) if kind != "crystal" else Vector3(0.2, 1, 0.2), 0.34)
			tw.chain().tween_callback(func() -> void:
				g.sfx("thud" if kind in ["rock", "magma"] else ("crystal" if kind in ["crystal", "ice"] else "hit"), -6); g.shake(0.2); Fx.burst(g.world, t + Vector3.UP * 0.2, {"n": 22, "c": c * 1.8, "c2": c, "v": 9.0, "size": 0.35, "life": 0.45, "light": 5.0}); Fx.burst(g.world, t + Vector3.UP * 0.4, {"n": 2, "c": c * 1.4, "c2": c, "v": 0.1, "size": 2.6, "life": 0.22}); Fx.ring(g.world, t + Vector3.UP * 0.15, Color(c, 0.8), 2.8)
				if kind in ["rock", "magma"]: Fx.dust(g.world, t, 8, 1.2)
				g.strike(t + Vector3.UP * 0.7, 1.5, dmg, Vector3.ZERO, src); tr.queue_free()
				if kind in ["thorn", "crystal", "ice"]: var k := m.create_tween(); k.tween_interval(0.7); k.tween_property(m, "scale", Vector3.ONE * 0.01, 0.2); k.tween_callback(m.queue_free)
				else: m.queue_free()))

## Spikes or fire bursting out of the ground one after another.
static func row(g: Game, p: Vector3, f: Vector3, n: int, dmg: int, src: String, kind: String) -> void:
	for i in n:
		g.after(0.10 + i * 0.09, func() -> void:
			var t := p + f * (1.9 + i * 1.45); var y := g.world.height(t.x, t.z); if absf(y - p.y) > 3.0: return
			t.y = y; g.shake(0.15); Fx.dust(g.world, t, 6, 1.1)
			if kind == "flame": g.sfx("flame", -6); Fx.burst(g.world, t, {"n": 40, "c": Color(2.8, 1.5, 0.4), "c2": Color(1.6, 0.3, 0.05), "v": 13.0, "dir": Vector3.UP, "spread": 12.0, "size": 0.9, "life": 0.6, "damp": 5.0, "light": 4.0})
			elif kind == "sand": g.sfx("thud", -10); Fx.burst(g.world, t, {"n": 34, "c": Color(0.90, 0.68, 0.40, 0.9), "c2": Color(0.72, 0.50, 0.30, 0.6), "add": false, "tex": "smoke", "v": 11.0, "dir": Vector3.UP, "spread": 14.0, "g": Vector3(0, -14, 0), "size": 0.9, "life": 0.7, "damp": 1.0})
			else:
				g.sfx("crystal" if kind in ["crystal", "ice"] else "hit", -8)
				for k in 3:
					var m := _drop(g, kind); g.world.add_child(m); var h := 0.9 + 0.4 * (k % 2); m.global_position = t + Vector3(randf_range(-0.5, 0.5), -0.9, randf_range(-0.5, 0.5)); m.rotation = Vector3(randf_range(-0.3, 0.3) + (PI if kind == "thorn" else 0.0), randf() * TAU, randf_range(-0.3, 0.3))
					var tw := m.create_tween(); tw.tween_property(m, "global_position:y", t.y + h * 0.55, 0.09).set_ease(Tween.EASE_OUT); tw.tween_interval(0.5); tw.tween_property(m, "global_position:y", t.y - 1.4, 0.25); tw.tween_callback(m.queue_free)
			g.strike(t + Vector3.UP * 0.7, 1.35, dmg, f, src))

## A spinning column that drags foes in; it can travel.
static func whirl(g: Game, p: Vector3, go: Vector3, r: float, secs: float, dmg: int, src: String, c: Color, tall: bool) -> void:
	var n := Node3D.new(); g.world.add_child(n); n.global_position = p; g.sfx("whirl", 3)
	for i in 3:
		var m := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.height = 6.5 if tall else 1.5; cy.top_radius = r * (0.95 - i * 0.22) if tall else r * (1.0 - i * 0.2); cy.bottom_radius = (0.5 + i * 0.12) if tall else r * (0.55 - i * 0.15); cy.cap_top = false; cy.cap_bottom = false; cy.radial_segments = 24
		var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/updraft.gdshader"); sm.set_shader_parameter("noise_tex", g.world.noise); sm.set_shader_parameter("tint", c); sm.set_shader_parameter("spin", 1.4 + i * 0.5); sm.set_shader_parameter("gain", 3.0); cy.material = sm; m.mesh = cy; m.position.y = cy.height * 0.5; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(m)
	n.add_child(Fx.particles({"n": 40, "once": false, "life": 0.9, "c": c * 1.5, "c2": c, "v": 4.0, "dir": Vector3.UP, "spread": 60.0, "g": Vector3(0, 2, 0), "size": 0.4, "r": r * 0.6}))
	var st := {"t": 0.0}; n.scale = Vector3.ONE * 0.1; var tw := n.create_tween()
	tw.tween_method(func(t: float) -> void:
		var dt: float = t - st.t; st.t = t; n.scale = Vector3.ONE * clampf(minf(t * 3.0, (secs - t) * 2.5), 0.05, 1.0); n.global_position += go * dt; n.global_position.y = lerpf(n.global_position.y, g.world.height(n.global_position.x, n.global_position.z), 0.3)
		var tick: bool = int(t / 0.45) != int((t - dt) / 0.45)
		for e in g.enemies.duplicate():
			if not is_instance_valid(e) or e.state in ["dead", "held", "asleep"]: continue
			var d: Vector3 = n.global_position - e.centre(); var flat := Vector3(d.x, 0, d.z); if flat.length() > r + 1.5 + e.rad: continue
			if e is Thornling: e.velocity += (flat.normalized() * 34 + Vector3(-flat.z, 0, flat.x).normalized() * 22) * dt; if tall and e.global_position.y - n.global_position.y < 2.4: e.velocity.y = maxf(e.velocity.y, 3.5)
			if tick: e.damage(dmg, flat.normalized() * 0.2, src), 0.0, secs, secs)
	tw.tween_callback(n.queue_free)

## Vines hold every foe near by for a few seconds.
static func snare(g: Game, p: Vector3, r: float, dmg: int) -> void:
	Fx.ring(g.world, p + Vector3.UP * 0.2, Color(0.6, 1.2, 0.4), r)
	for e in g.enemies.duplicate():
		if not is_instance_valid(e) or e.state in ["dead", "held", "asleep"] or e.centre().distance_to(p) > r + e.rad: continue
		e.damage(dmg, Vector3.ZERO, "clingtail"); if not is_instance_valid(e) or e is not Thornling or e.state in ["dead", "dazed"]: continue
		e.state = "hurt"; e.t = 4.0; e.velocity = Vector3.ZERO; var q: Vector3 = e.global_position
		for k in 5:
			var a := k * TAU / 5; var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 0.03; c.bottom_radius = 0.11; c.height = 1.7; c.radial_segments = 6; var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.25, 0.5, 0.16); c.material = sm; m.mesh = c; g.world.add_child(m)
			m.global_position = q + Vector3(cos(a) * 0.62, -0.8, sin(a) * 0.62); m.rotation = Vector3(-sin(a) * 0.45, 0, cos(a) * 0.45)
			var tw := m.create_tween(); tw.tween_property(m, "global_position:y", q.y + 0.65, 0.18).set_ease(Tween.EASE_OUT); tw.tween_interval(3.4); tw.tween_property(m, "global_position:y", q.y - 1.2, 0.3); tw.tween_callback(m.queue_free)

static func dash(g: Game, user: Node3D, f: Vector3, dmg: int) -> void:
	if user is Player: user.rush = 0.38; user.invuln = maxf(user.invuln, 0.5)
	elif user is CharacterBody3D: user.velocity += f * 14
	for i in 7: g.after(i * 0.055, func() -> void: if is_instance_valid(user): var q: Vector3 = user.global_position; Fx.burst(g.world, q + Vector3.UP * 0.4, {"n": 22, "c": Color(2.6, 1.4, 0.4), "c2": Color(1.5, 0.3, 0.05), "v": 3.0, "dir": Vector3.UP, "spread": 40.0, "g": Vector3(0, 3, 0), "size": 0.8, "life": 0.6, "light": 2.5}); g.strike(q + f * 0.6 + Vector3.UP * 0.7, 1.7, dmg, f, "emberclaw"))

static func heal(g: Game, p: Vector3, n: int) -> void:
	if g.player.global_position.distance_to(p) < 14: g.player.hp = mini(g.player.max_hp, g.player.hp + n); Fx.sparkle(g.world, g.player.global_position + Vector3.UP, Color(1.0, 0.9, 0.55), 40); Fx.ring(g.world, g.player.global_position + Vector3.UP * 0.3, Color(1.0, 0.9, 0.55), 1.8)
