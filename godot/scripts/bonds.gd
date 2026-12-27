class_name Bonds
extends RefCounted
## The bond between Fenna and her creatures (original design). Hits fill it, and a full bond buys one of two things:
## a team attack by any two partners, or, once Olm has taught her how, a fusion of any two or three (see Mix).

const FUSE := {"blazecrest": ["emberclaw", "galecrest"], "grovehorn": ["stonehorn", "thornroot"], "stormfin": ["tidefin", "stormtail"],
	"forgefang": ["magmaback", "burrowfang"], "auroramane": ["frostmaw", "lumisprite"], "briardrake": ["clingtail", "bramblemaw"], "bastionback": ["karstback", "prismgolem"], "stormwarden": ["duskwarden", "stormtail"]}
## Element pairs, in alphabetical order, and what the two do together.
const MOVES := {
	"fire+fire": "Twin Blaze", "fire+leaf": "Wildfire", "fire+light": "Sunflare", "fire+stone": "Meteor Fall", "fire+storm": "Firestorm", "fire+water": "Steam Burst",
	"leaf+leaf": "Bramble Waltz", "leaf+light": "Spring Bloom", "leaf+stone": "Rootquake", "leaf+storm": "Thunderthorn", "leaf+water": "Overgrowth",
	"light+light": "Twin Stars", "light+stone": "Starquake", "light+storm": "Daybreak", "light+water": "Moon Tide",
	"stone+stone": "Avalanche", "stone+storm": "Thunderstone", "stone+water": "Mudslide", "storm+storm": "Sky Splitter", "storm+water": "Tempest", "water+water": "Great Wave"}
const LASTS := 45.0  # seconds a full bond holds a fusion together
var game: Game
var fill := 0.0
var fused := {}  # id, by ("player" or "pouch"), from (the form Fenna was in), warned
var show := {}  # the fusing scene: id, a, b (where the two lights start), c, t, by, done
var turn := 0  # which pair comes next when several would do
var _calls := false

func _init(g: Game) -> void: game = g
static func is_fused(id: String) -> bool: return FUSE.has(id) or Mix.is_mix(id)
static func fusion_of(a: String, b: String) -> String:
	for k: String in FUSE: if a != b and a in FUSE[k] and b in FUSE[k]: return k
	return ""
func full() -> bool: return fused.is_empty() and fill >= 1.0
func taught() -> bool: return game.flags.has("fusing")

## A fused creature is as grown as those in it, a little more for each that joined, and never weaker than level 6.
func level(id: String) -> int: var p := Mix.parts(id); var n: float = p.reduce(func(t: float, q: String) -> float: return t + game.level(q), 0.0); return clampi(ceili(n / p.size()) + p.size() - 1, 6, 10)
func stage(id: String) -> int: return Mix.parts(id).map(func(q: String) -> int: return game.stage(q)).max()
## Three hold together a little less long than two.
func lasts() -> float: return LASTS if fused.is_empty() or Mix.parts(fused.id).size() < 3 else LASTS - 5.0

func gain(x: float) -> void:
	if not fused.is_empty(): fill = minf(1.0, fill + x * 0.25); return
	var was := fill; fill = minf(1.0, fill + x); if was >= 1.0 or fill < 1.0: return
	game.sfx("shimmer", 0); game.sfx("lockon", -4); Fx.sparkle(game.world, game.player.global_position + Vector3.UP, Color(1, 0.6, 0.85), 40)
	if not game.flags.has("bond_hint"): game.flags.bond_hint = true; game.hud.say("The bond is full! With a creature out of the pouch, use %s for a team attack." % ("the Team button" if game.touch_ui else "G"))

## The two who would act together now: two creatures that are out, or the form Fenna is in and one creature.
func partners() -> Array:
	var l := []; for c in game.out: if is_instance_valid(c) and c.visible: l.append(c)
	if game.player.form != "fenna" and not l.is_empty(): return [game.player, l[0]]
	if l.size() >= 2: return [l[0], l[1]]
	return [game.player, l[0]] if l.size() == 1 else []
func id_of(n: Node3D) -> String: return game.player.form if n == game.player else (n as Companion).id

# ---- team attacks --------------------------------------------------------------------------------------------------

static func move(a: String, b: String) -> String:
	var e := [Elements.of(a), Elements.of(b)]; if "prism" in e: return "Prism Chorus"
	e.sort(); return MOVES["%s+%s" % e]

func team() -> bool:
	if game.state != "play" or _calls: return false
	if not fused.is_empty(): game.sfx("menumove"); game.hud.say("They are already one. The bond is holding them together."); return false
	if fill < 1.0: game.sfx("menumove"); game.hud.say("The bond is not full yet. Every hit fills it, and hits by your creatures fill it faster."); return false
	var p := partners()
	if p.is_empty():
		if game.pouch().is_empty(): game.sfx("menumove"); game.hud.say("A team attack takes two. Free a creature first."); return false
		_calls = true; game.pouch_auto(); game.after(0.8, func() -> void: _calls = false; if not partners().is_empty(): team())
		return true
	fill = 0.0; _together(p[0], p[1]); return true

func _together(x: Node3D, y: Node3D) -> void:
	var g := game; var a := id_of(x); var b := id_of(y); if Elements.of(a) > Elements.of(b): var s := a; a = b; b = s; var n_ := x; x = y; y = n_
	var ca := Elements.color(a); var cb := Elements.color(b); var nm := move(a, b); var n := 4 + (g.level(a) + g.level(b)) / 3; var pl := g.player
	var foe := Powers.near(g, pl.global_position, 17.0); var at: Vector3 = foe.global_position if foe else pl.global_position + pl.forward() * 5.0; at.y = g.world.height(at.x, at.z) if absf(g.world.height(at.x, at.z) - at.y) < 2.5 else at.y
	pl.invuln = maxf(pl.invuln, 2.0); if foe: var d := at - pl.global_position; pl.yaw = atan2(-d.x, -d.z)
	g.hud.duo(a, b, nm); g.sfx("gather", 2); g.sfx("summon", 0); g.hitstop(0.10)
	for q: Array in [[x, ca], [y, cb]]:
		var u: Node3D = q[0]; var c: Color = q[1]
		if u == pl: pl.atk_t = 0.7; pl.atk_hit = true; pl.act("cast" if pl.form == "fenna" else "roar", 1.0)
		else: var k := u as Companion; k.cd = 1.8; k.model.once("roar", 1.0); if k.is_on_floor(): k.velocity.y = 8.0
		Fx.ring(g.world, u.global_position + Vector3.UP * 0.2, c, 3.2); Fx.burst(g.world, u.global_position + Vector3.UP, {"n": 40, "c": Color(c * 1.3, 0.9), "c2": Color(c, 0.6), "v": 7.0, "damp": 5.0, "size": 0.4, "life": 0.8, "light": 5.0})
	_lights([x.global_position + Vector3.UP * 1.2, y.global_position + Vector3.UP * 1.2], at + Vector3.UP * 4.5, [ca, cb], 0.75, 1.5)
	g.after(0.8, func() -> void:
		g.sfx("ultra", 3); g.shake(0.6); g.hud.flash(ca.lerp(cb, 0.5)); var top := at + Vector3.UP * 4.5
		Fx.burst(g.world, top, {"n": 110, "c": Color(ca * 1.4, 0.9), "c2": Color(cb, 0.7), "v": 15.0, "damp": 6.0, "size": 0.45, "life": 1.0, "light": 11.0}); for i in 3: Fx.ring(g.world, at + Vector3.UP * (0.15 + i * 0.5), ca if i % 2 == 0 else cb, 5.0 + i * 1.6)
		_strike(nm, a, b, at, n, ca, cb))

## Lights that wind round each other on the way to a point.
func _lights(at: Array, to: Vector3, cs: Array, secs: float, wide: float) -> void:
	var g := game
	for i in at.size():
		var c: Color = cs[i]; var from: Vector3 = at[i]; var s := Fx.particles({"n": 46, "once": false, "life": 0.6, "c": Color(c * 0.95, 0.8), "c2": Color(c * 0.6, 0.4), "v": 0.7, "g": Vector3.ZERO, "size": 0.55, "r": 0.14}); g.add_child(s); s.global_position = from; var l := OmniLight3D.new(); l.light_color = c; l.light_energy = 3.0; l.omni_range = 8; s.add_child(l)
		var tw := s.create_tween(); tw.tween_method(func(t: float) -> void: var an := t * TAU * 1.75 + i * TAU / at.size(); s.global_position = from.lerp(to, t * t * (3 - 2 * t)) + Vector3(cos(an), 0, sin(an)) * wide * sin(t * PI), 0.0, 1.0, secs)
		tw.tween_callback(func() -> void: s.emitting = false; l.queue_free()); tw.tween_interval(0.7); tw.tween_callback(s.queue_free)

func _strike(nm: String, a: String, b: String, at: Vector3, n: int, ca: Color, cb: Color) -> void:
	var g := game; var f := g.player.forward(); var ring := func(k: int, src: String, dmg: int, kind: String, l := 5) -> void: for i in k: Powers.row(g, at - Vector3(0, 0, 0), f.rotated(Vector3.UP, i * TAU / k), l, dmg, src, kind)
	match nm:
		"Twin Blaze": for i in 3: g.after(i * 0.25, func() -> void: g.sfx("blast", -2); Powers.wave(g, at, 4.5 + i * 2.2, n, a, ca, 4.0, true)); ring.call(6, b, n, "flame")
		"Wildfire": ring.call(8, a, n, "flame", 6); Powers.snare(g, at, 8.0, n / 2); Powers.rain(g, at, 6.0, 10, n / 2, b, "thorn")
		"Sunflare": Powers.whirl(g, at, Vector3.ZERO, 3.4, 2.6, n / 2, a, Color(1.6, 0.8, 0.25), true); Powers.wave(g, at, 8.0, n, a, ca, 6.0, true); Powers.rain(g, at, 7.0, 12, n, b, "star")
		"Meteor Fall": Powers.rain(g, at, 6.5, 12, n + 2, a, "magma"); g.after(1.3, func() -> void: Powers.wave(g, at, 8.0, n, b, cb, 7.0))
		"Firestorm": Powers.whirl(g, at, f * 1.5, 4.0, 3.4, n / 2, a, Color(1.7, 0.65, 0.2), true); Powers.thunder(g, at, 6.5, 9, n)
		"Steam Burst": g.sfx("melt", 4); g.sfx("splash", 0); for i in 3: g.after(i * 0.22, func() -> void: Powers.wave(g, at, 4.5 + i * 2.2, n, [a, b, a][i], [ca, cb, Color(1, 1, 1)][i], 9.0)); Fx.dust(g.world, at, 90, 4.0)
		"Bramble Waltz": Powers.snare(g, at, 9.0, n); Powers.wave(g, at, 7.0, n, b, cb, 5.0); ring.call(8, a, n, "thorn")
		"Spring Bloom": g.sfx("heal", 3); Powers.heal(g, g.player.global_position, 6); Powers.snare(g, at, 9.0, n / 2); Powers.rain(g, at, 6.5, 14, n, b, "star")
		"Rootquake": g.sfx("quake", 2); ring.call(10, a, n, "thorn", 6); for i in 2: g.after(0.2 + i * 0.4, func() -> void: Powers.wave(g, at, 6.0 + i * 3.0, n, b, cb, 8.0))
		"Thunderthorn": Powers.snare(g, at, 9.0, n / 2); Powers.thunder(g, at, 6.5, 14, n)
		"Overgrowth": Powers.whirl(g, at, Vector3.ZERO, 5.0, 3.0, n / 2, b, cb, false); ring.call(8, a, n, "thorn"); Powers.heal(g, g.player.global_position, 3)
		"Twin Stars": Powers.rain(g, at, 7.5, 24, n, a, "star"); Powers.wave(g, at, 7.0, n, b, cb, 4.0)
		"Starquake": Powers.rain(g, at, 6.5, 10, n, a, "star"); Powers.rain(g, at, 6.5, 8, n, b, "rock"); g.sfx("quake", 0)
		"Daybreak": Powers.thunder(g, at, 7.0, 10, n); for i in 2: g.after(i * 0.4, func() -> void: Powers.wave(g, at, 5.5 + i * 3.0, n, a, ca, 5.0))
		"Moon Tide": g.sfx("splash", 2); for i in 3: g.after(i * 0.28, func() -> void: Powers.wave(g, at, 4.5 + i * 2.4, n, b, cb, 8.0)); Powers.rain(g, at, 6.5, 8, n, a, "star"); Powers.heal(g, g.player.global_position, 3)
		"Avalanche": Powers.rain(g, at, 7.0, 16, n, a, "rock"); g.after(0.9, func() -> void: Powers.wave(g, at, 8.0, n, b, cb, 7.0))
		"Thunderstone": Powers.rain(g, at, 6.0, 8, n, a, "rock"); g.after(0.4, func() -> void: Powers.thunder(g, at, 6.0, 9, n))
		"Mudslide": Powers.whirl(g, at, Vector3.ZERO, 5.5, 3.2, n / 2, b, Color(0.72, 0.52, 0.32), false); ring.call(8, a, n, "sand", 6)
		"Sky Splitter": Powers.thunder(g, at, 7.5, 20, n)
		"Tempest": Powers.whirl(g, at, Vector3.ZERO, 5.5, 3.6, n / 2, b, cb, false); Powers.thunder(g, at, 6.5, 12, n)
		"Great Wave": g.sfx("splash", 3); for i in 4: g.after(i * 0.25, func() -> void: Powers.wave(g, at, 4.0 + i * 2.0, n, a, ca, 9.0)); ring.call(6, b, n, "ice")
		_: Powers.rain(g, at, 7.0, 16, n, a, "crystal"); Powers.wave(g, at, 7.5, n, b, cb, 6.0); ring.call(6, b, n, "crystal")

# ---- fusions -------------------------------------------------------------------------------------------------------

func can_pair(id: String) -> bool: return Mix.parts(id).all(func(q: String) -> bool: return q in game.unlocked)
func known() -> Array: return FUSE.keys().filter(can_pair)
func _mine() -> Array: return Mix.PART.keys().filter(func(q: String) -> bool: return q in game.unlocked)
func _out() -> Array: return game.out.filter(func(c: Companion) -> bool: return is_instance_valid(c) and c.visible and Mix.PART.has(c.id)).map(func(c: Companion) -> String: return c.id)
## Who would fuse now, the leader first: the form she wears, then those that are out. One alone takes its closest partner along,
## and with nobody out it is the mix kept in the creature book, or the pair that suits the foes nearby.
func ready() -> Array:
	var l := []; if Mix.PART.has(game.player.form): l.append(game.player.form)
	for q: String in _out(): if q not in l and l.size() < Mix.MOST: l.append(q)
	if l.size() >= 2: return l
	var mine := _mine(); var kept: Array = Array(str(game.flags.get("mix", "")).split("+", false)).filter(func(q: String) -> bool: return q in mine)
	if l.size() == 1:
		if l[0] in kept and kept.size() > 1: return [l[0]] + kept.filter(func(q: String) -> bool: return q != l[0])
		for k: String in known(): if l[0] in FUSE[k]: return [l[0]] + FUSE[k].filter(func(q: String) -> bool: return q != l[0])
		var rest := mine.filter(func(q: String) -> bool: return q != l[0]); return [l[0], rest[turn % rest.size()]] if not rest.is_empty() else []
	if kept.size() > 1: return kept
	var ks := known(); if ks.is_empty(): return [mine[turn % mine.size()], mine[(turn + 1) % mine.size()]] if mine.size() > 1 else []
	var best := ""; var bs := -1.0
	for i in ks.size():
		var k: String = ks[(i + turn) % ks.size()]; var s := 0.0
		for e in game.enemies: if is_instance_valid(e) and e.state not in ["dead", "asleep"] and e.shelled() and e.global_position.distance_to(game.player.global_position) < 18 and Elements.gets(k, e.need()): s += 1.0
		if s > bs: bs = s; best = k
	return FUSE[best].duplicate()
## The fusion the button would make now.
func next() -> String: return Mix.of(ready())
## With a fusion of two about, a third creature that is out can still join it.
func joiner() -> String:
	if fused.is_empty() or Mix.parts(fused.id).size() >= Mix.MOST: return ""
	for q: String in _out(): if q not in Mix.parts(fused.id): return q
	return ""
## What the button says and does at this moment; empty when there is nothing to offer.
func offer() -> String:
	if not taught() or game.state != "play": return ""
	if not fused.is_empty(): return "Add" if joiner() != "" else ("Part" if fused.by == "player" else "Become")
	return "Fuse" if full() and next() != "" else ""

func _busy() -> bool: var pl := game.player; return pl.climbing or pl.wall_n != Vector3.ZERO or pl.charge_t > 0 or pl.burrow > 0 or not pl.zip.is_empty()
## these: who, chosen in the creature book. Without them it is up to ready().
func fuse(these: Array = []) -> bool:
	var g := game; var pl := g.player; if g.state != "play" or _calls: return false
	if not fused.is_empty():
		if _busy(): return false
		var third := joiner(); var c := g.companion(fused.id)
		if third != "":
			var id2 := Mix.of([fused.id, third]); var at: Vector3 = pl.global_position if fused.by == "player" else (c.global_position if c else pl.global_position); var by_: String = fused.by; var from_: String = fused.from; var left := fill
			if pl.swimming and not Forms.can(id2, "swim"): return false
			if c: g.recall(c, false)
			fused = {}; _begin(id2, [Mix.base(id2), third], [at, g.companion(third).global_position], by_, from_, minf(1.0, left + 0.35)); return true
		if fused.by == "player": part(); return true
		if c == null: return false
		fused.by = "player"; fused.from = pl.form if pl.form != fused.id else "fenna"; var p := c.global_position; g.recall(c, false); pl.global_position = p + Vector3.UP * 0.2; pl.velocity = Vector3.ZERO; pl.reset_physics_interpolation(); pl.set_form(fused.id); g.label(p + Vector3.UP * 3.0, "One heart", Elements.color(fused.id)); return true
	if not taught(): g.sfx("menumove"); g.hud.say("Two shapes, one heart. Olm in Rootholm may know more about that."); return false
	var l := these if not these.is_empty() else ready(); var id := Mix.of(l)
	if id == "": g.sfx("menumove"); g.hud.say("A fusion takes two creatures or three. Free some more first."); return false
	if fill < 1.0: g.sfx("menumove"); g.hud.say("The bond is not full yet. Every hit fills it."); return false
	if _busy(): return false
	if pl.swimming and not Forms.can(id, "swim"): g.sfx("menumove"); g.hud.say("%s cannot swim. Get back to land first." % Forms.s(id).title); return false
	turn += 1; var by := "player" if pl.form in l else "pouch"; var side := Vector3(-pl.forward().z, 0, pl.forward().x)
	var c0 := pl.global_position if by == "player" else pl.global_position + pl.forward() * 3.0; var outs := l.map(func(q: String) -> Companion: return g.companion(q))
	if by == "pouch" and outs.all(func(q: Variant) -> bool: return q != null): c0 = outs.reduce(func(s: Vector3, q: Companion) -> Vector3: return s + q.global_position, Vector3.ZERO) / outs.size()
	elif by == "pouch":  # never inside a wall
		var h := g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(pl.global_position + Vector3.UP, c0 + Vector3.UP, GladeWorld.SOLID | GladeWorld.BLOCK)); if h: c0 = pl.global_position
	var from := []; for i in l.size(): from.append(outs[i].global_position if outs[i] else (pl.global_position if pl.form == l[i] else c0 + side.rotated(Vector3.UP, i * TAU / l.size() + PI) * 2.4))
	_begin(id, l, from, by, pl.form, 1.0, c0); return true

## The lights go up from where each one stood and wind together over c.
## How much further back the camera stands for a big fusion.
static func room(id: String) -> float: return clampf(Forms.s(id).cam / 5.6, 1.0, 1.7)
## How far the camera swings round a fusion: the first swing with no tree or wall in the way, or the one with the fewest.
func _open(id: String, c: Vector3) -> float:
	var best := 0.9; var least := INF; var r: float = 5.2 * room(id) * (0.6 + 0.4 * Elements.SIZE[stage(id)]); var sp := game.get_world_3d().direct_space_state; var from := c + Vector3.UP * 1.2
	for turn_: float in [0.9, -0.9, 0.6, -0.6, 0.3, -0.3, 1.6, -1.6, 2.3, -2.3, 3.1]:
		var bad := 0.0
		for k: float in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
			var a: float = game.cam_yaw + turn_ * k; var to := c + Vector3(sin(a), 0.30, cos(a)) * r; var side := Vector3(cos(a), 0, -sin(a)) * 0.9
			for o: Vector3 in [Vector3.ZERO, side, -side]: if sp.intersect_ray(PhysicsRayQueryParameters3D.create(from, to + o, GladeWorld.SOLID)): bad += 0.4 + k
		if bad < least - 0.01: least = bad; best = turn_
	return best
func _begin(id: String, who: Array, from: Array, by: String, was: String, then: float, c := Vector3.INF) -> void:
	var g := game; var pl := g.player; if c == Vector3.INF: c = from[0]
	c.y = maxf(c.y, g.world.height(c.x, c.z)) if absf(c.y - g.world.height(c.x, c.z)) < 2.0 else pl.global_position.y
	show = {"id": id, "c": c, "t": 0.0, "by": by, "from": was, "done": false, "yaw": g.cam_yaw, "was": pl.yaw, "then": then, "turn": _open(id, c)}; var up := Vector3.UP * 0.9; var side := Vector3(-pl.forward().z, 0, pl.forward().x)
	var at := from.map(func(p: Vector3) -> Vector3: return p + up); for i in range(1, at.size()): if at[i].distance_to(at[0]) < 0.8: at[i] = at[0] + side.rotated(Vector3.UP, i) * 1.6
	for q: String in who: var k := g.companion(q); if k: g.recall(k, false)
	var cs := who.map(func(q: String) -> Color: return Elements.color(q)); for i in at.size(): Fx.sparkle(g.world, at[i], cs[i], 50); Fx.ring(g.world, at[i], cs[i], 2.2)
	if by == "player": pl.model.visible = false
	pl.velocity = Vector3.ZERO; pl.invuln = maxf(pl.invuln, 4.0); if by == "pouch": var d := c - pl.global_position; if d.length() > 0.3: pl.yaw = atan2(-d.x, -d.z); if pl.form == "fenna": pl.act("cast", 1.2)
	g.state = "fuse"; g.lock = null; g.pouch_t = -1.0; g.sfx("gather", 4); g.sfx("summon", 2); g.hud.duo(who[0], who[1], Forms.s(id).title, 2.1, who[2] if who.size() > 2 else "")
	_lights(at, c + Vector3.UP * 1.7, cs, 1.05, 2.1)

func scene(dt: float) -> void:
	show.t += dt; var g := game; var c: Vector3 = show.c; var id: String = show.id; var pair := Mix.parts(id)
	if show.t > 1.05 and not show.done:
		show.done = true; g.hud.flash_white(); g.sfx("evolve", 2); g.sfx("ultra", 2); g.sfx("roar", 2); g.shake(0.6); fill = show.then; fused = {"id": id, "by": show.by, "from": show.from, "warned": false}; g.flags["fused_" + id] = true
		if show.by == "player": g.player.set_form(id, false); g.player.model.visible = true; g.player.energy = 1.0; g.player.model.once("roar", 1.2)
		else:
			var k := Companion.new(); g.out.append(k); k.id = id; g.add_child(k); k.process_mode = Node.PROCESS_MODE_PAUSABLE; k.setup(g, id, c + Vector3.UP * 0.1); k.cd = 1.4; k.pow_t = 1.0; k.ult_t = 4.0; k.pop()
			while g.out.size() > g.most_out(): g.recall(g.out[0], false)
		for i in 6: var q: String = pair[i % pair.size()]; g.after(i * 0.07, func() -> void: Fx.ring(g.world, c + Vector3.UP * (0.2 + i * 0.4), Elements.color(q), 5.0 - i * 0.5))
		for q: String in pair: Fx.burst(g.world, c + Vector3.UP * 1.2, {"n": 80, "c": Color(Elements.color(q) * 1.3, 0.9), "c2": Color(Elements.color(q), 0.6), "v": 12.0, "damp": 6.0, "size": 0.5, "life": 1.1, "light": 8.0})
		Powers.wave(g, c, 5.0, 4, id, Elements.color(id), 6.0)
	if show.done:  # it roars at us first, then turns to whatever is waiting
		var who: Node3D = g.player if show.by == "player" else g.companion(id); if who: who.yaw = lerp_angle(float(show.yaw) + 0.9 + PI - 0.45, show.was, smoothstep(2.05, 2.6, show.t))
	if show.t > 2.7: show = {}; g.state = "play"; g.mouse_idle = 0; g.player.invuln = maxf(g.player.invuln, 1.0); _first(id); g.save()

## The first time, say what the new creature can do.
func _first(id: String) -> void:
	if game.flags.has("told_" + id): return
	game.flags["told_" + id] = true; var h: String = game.act("Fuse") if game.touch_ui else "H"
	var s := Forms.s(id); game.hud.banner(s.title, "%s. %s" % [s.hint, ("%s parts them again." % ("The Part button" if game.touch_ui else h)) if fused.get("by", "") == "player" else "%s lets Fenna become it." % ("The Become button" if game.touch_ui else h)], s.color)

func tick(dt: float) -> void:
	if fused.is_empty(): return
	if (fused.by == "player" and game.player.form != fused.id) or (fused.by == "pouch" and game.companion(fused.id) == null): fused = {}; fill *= 0.5; return  # she changed, or called it back
	fill -= dt / lasts()
	if fill < 5.0 / lasts() and not fused.warned: fused.warned = true; game.sfx("lockon", -2); game.hud.say("The bond is wearing thin.")
	if fill <= 0: part()

## Back to what they were: Fenna in the form she had, and the others beside her.
func part() -> void:
	if fused.is_empty(): return
	var g := game; var pl := g.player; var f := fused; var pair := Mix.parts(f.id); fused = {}; fill = maxf(0.0, fill * 0.5); g.sfx("transform", 2); g.sfx("dodge", 0)
	var p := pl.global_position
	if f.by == "player":
		pl.rush = 0; pl.charge_t = 0; pl.zip = {}; pl.set_form(f.from, false); pl.invuln = maxf(pl.invuln, 1.0)
		for q: String in pair: if q != pl.form and g.companion(q) == null and not (pl.swimming and Elements.of(q) == "stone"): g.throw(q)
	else:
		var c := g.companion(f.id); if c: p = c.global_position; g.recall(c, false)
		for i in pair.size(): if pair[i] != pl.form and g.companion(pair[i]) == null: g.throw(pair[i], i)
	for q: String in pair: Fx.sparkle(g.world, p + Vector3.UP, Elements.color(q), 50); Fx.ring(g.world, p + Vector3.UP * 0.3, Elements.color(q), 3.0)

## Leaving a region, fainting or loading ends it without a scene.
func reset(empty := false) -> void: fused = {}; show = {}; _calls = false; if empty: fill = 0.0
