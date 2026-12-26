class_name Companion
extends CharacterBody3D
## A creature thrown out of the pouch. It follows Fenna, picks fights its element can win, and eats glow it finds.

const GEAR := {  # damage, reach, seconds between blows, run speed
	"stonehorn": [3, 2.3, 1.3, 7.2], "emberclaw": [2, 1.9, 0.8, 9.5], "tidefin": [1, 9.0, 0.9, 6.4],
	"clingtail": [2, 3.4, 1.0, 8.5], "galecrest": [2, 1.9, 0.9, 8.5], "magmaback": [4, 2.2, 1.6, 6.2], "lumisprite": [1, 8.0, 1.1, 7.2],
	"thornling": [2, 1.6, 1.1, 6.8], "boulderling": [3, 1.7, 1.5, 6.0], "cinderling": [2, 1.6, 0.9, 7.6], "rimeling": [2, 1.6, 1.1, 6.6], "thornguard": [4, 2.6, 1.5, 6.0], "bramblemaw": [4, 2.6, 1.2, 7.0], "prismgolem": [5, 2.6, 1.6, 6.2],
	"burrowfang": [2, 2.1, 0.95, 8.0], "frostmaw": [2, 2.1, 1.0, 7.8], "karstback": [5, 2.6, 1.7, 5.8], "dustscale": [2, 1.9, 0.9, 8.0], "gloomflit": [2, 1.8, 0.9, 8.4],
	"thornroot": [3, 2.3, 1.1, 8.6], "stormtail": [2, 2.0, 0.8, 10.2], "duskwarden": [5, 3.0, 1.5, 7.4], "stillstone": [4, 2.0, 1.5, 6.0], "voltick": [2, 1.8, 1.0, 6.8],
	"blazecrest": [5, 2.4, 0.75, 11.0], "grovehorn": [7, 2.9, 1.3, 7.8], "stormfin": [3, 10.0, 0.7, 10.0],
	"forgefang": [7, 2.7, 1.2, 8.2], "auroramane": [5, 2.4, 0.8, 11.0], "briardrake": [6, 2.8, 1.0, 9.6], "bastionback": [8, 3.0, 1.5, 6.6], "stormwarden": [6, 3.2, 1.1, 9.4]}
static func gear(id_: String) -> Array:
	if not Mix.is_mix(id_): return GEAR[id_]
	var g: Array = GEAR[Mix.base(id_)].duplicate(); var ex := Mix.extra(id_); g[0] += 1 + ex.size(); for q: String in ex: g[3] = maxf(g[3], lerpf(g[3], GEAR[q][3], 0.5))
	return g
var game: Game
var id := ""
var model: CharModel
var yaw := 0.0
var cd := 0.6
var stuck := 0.0
var foe: Foe
var bug: GlowBug
var flinch := 0.0
var _think := 0.0
var _scale := 1.0
var blows := 0
var powers_used := 0  # it goes through its powers in turn
var pow_t := 3.0  # until its Power is ready
var ult_t := 8.0
var _shape: CapsuleShape3D
var _col: CollisionShape3D
var _idle := 0.0

func setup(g: Game, who: String, p: Vector3) -> void:
	game = g; id = who; position = p; collision_layer = 0; collision_mask = GladeWorld.SOLID | GladeWorld.BLOCK; floor_max_angle = deg_to_rad(55); floor_snap_length = 0.5; yaw = g.player.yaw
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 0.4; s.height = 1.1; c.shape = s; c.position.y = 0.58; add_child(c); _shape = s; _col = c
	remodel()

func pop() -> void:
	var b := Vector3.ONE * _scale; model.scale = b * 0.05
	if Forms.can(id, "light") and not has_node("Lamp"): var l := OmniLight3D.new(); l.name = "Lamp"; l.light_color = Color(1, 0.9, 0.6); l.omni_range = 11; l.light_energy = 2.4; l.position.y = 1.2; add_child(l)
	var t := create_tween(); t.tween_property(model, "scale", b * 1.15, 0.28).set_ease(Tween.EASE_OUT); t.tween_property(model, "scale", b, 0.14); create_tween().tween_method(model.flash, 2.0, 0.0, 0.5); model.once("roar", 0.9); if game.stage(id) > 2: game.shake(0.4); game.sfx("roar", 2); Fx.dust(game.world, global_position, 24, 2.4)

func remodel() -> void:
	if model: model.queue_free()
	var st := game.stage(id); model = CharModel.make(Elements.model(id), st); _scale = (Forms.s(id).get("scale", 1.0) if Forms.has(id) else 1.0) * Elements.SIZE[st]; model.scale = Vector3.ONE * _scale; add_child(model); model.rotation.y = yaw
	_shape.radius = 0.4 * (1.0 + 0.6 * (Elements.SIZE[st] - 1.0)); _shape.height = 1.1 * Elements.SIZE[st]; _col.position.y = _shape.height * 0.5 + 0.03

func hurt(_n: int, from := Vector3.INF) -> void:  # companions are only knocked about
	if flinch > 0: return
	flinch = 0.8; model.once("hurt", 0.4); game.sfx("hit", -12); var d := global_position - from; d.y = 0; velocity = d.normalized() * 6 + Vector3.UP * 4

func _choose() -> void:
	foe = null; bug = null; var ranged: bool = gear(id)[1] > 5; var best := 15.0
	for e in game.enemies:
		if not is_instance_valid(e) or not e.touchable() or (e is Thornling and e.charged() and not Elements.has(id, ["stone", "storm"]) and gear(id)[1] < 5) or e.state in ["dead", "held", "asleep"] or (e.state == "dazed" and not game.caught.has(e.kind)) or (e.shelled() and not Elements.gets(id, e.need())): continue
		if not ranged and e.centre().y - global_position.y > 2.6 * Elements.SIZE[game.stage(id)] + 0.6: continue
		var d := e.centre().distance_to(game.player.global_position) * 0.6 + e.centre().distance_to(global_position) * 0.4 - (6.0 if e == game.lock else 0.0) - (3.0 if e.shelled() else 0.0)
		if e.centre().distance_to(game.player.global_position) < 15 and d < best: best = d; foe = e
	if foe: return
	best = 8.0
	for b in game.bugs: if is_instance_valid(b) and b.state == "free" and absf(b.position.y - global_position.y) < 3 and b.position.distance_to(global_position) < best: best = b.position.distance_to(global_position); bug = b

func _physics_process(dt: float) -> void:
	if game.state in ["fuse", "scene"]: model.rotation = Vector3(0, yaw, 0); velocity = Vector3(0, minf(velocity.y, 0) - 28 * dt, 0); move_and_slide(); return
	var pl := game.player; cd -= dt; flinch = maxf(0, flinch - dt); _think -= dt; if _think <= 0: _think = 0.25; _choose()
	if foe and not is_instance_valid(foe): foe = null
	var g := gear(id).duplicate(); var big: float = Elements.SIZE[game.stage(id)]; if g[1] < 5: g[1] *= 0.55 + 0.45 * big
	pow_t -= dt; ult_t -= dt; var i := game.out.find(self); var busy := game.state != "play"
	var side := Basis(Vector3.UP, pl.yaw) * Vector3([-1.5, 1.5, 0.0][clampi(i, 0, 2)] * (0.4 + 0.6 * big), 0, (1.5 if i < 2 else 2.6) * big); var goal := pl.global_position + side; var near := 0.7 * big; var top: float = g[3]
	if foe and not busy: goal = foe.centre(); near = g[1] * (0.8 if g[1] < 5 else 0.75) + foe.rad - 0.5
	elif bug and is_instance_valid(bug) and bug.state == "free" and not busy: goal = bug.global_position; near = 0.4
	else:
		top = maxf(top, pl.speed_now * 1.05); var j: Variant = _job()
		if j is Vector3: goal = j; near = 0.5; job = 0.6
	job = maxf(0, job - dt)
	var d := goal - global_position; d.y = 0; var l := d.length()
	var want := d / l * minf(top, l * 4) if l > near and flinch < 0.5 else Vector3.ZERO
	var wet := game.world.wet(global_position) and global_position.y < -0.3
	if wet and Elements.has(id, ["stone"]) and not Forms.can(id, "swim"): game.hud.say("%s sinks like a rock, so it goes back in the pouch." % Elements.title(id)); game.recall(self); return
	var hv := Vector3(velocity.x, 0, velocity.z).move_toward(want, 34 * dt); velocity = Vector3(hv.x, (-0.5 - global_position.y) * 6 if wet else velocity.y - 28 * dt, hv.z)
	if is_on_wall() and want.length() > 1 and is_on_floor(): velocity.y = 9.0
	move_and_slide()
	stuck = stuck + dt if (l > 4 and hv.length() < 1.0) or job > 0 and l > 0.8 and hv.length() < 0.6 or absf(global_position.y - pl.global_position.y) > 5 else 0.0
	if (global_position.distance_to(pl.global_position) > 21 or stuck > 1.6) and pl.is_on_floor() and (job <= 0 or stuck > 4): hop_back()
	if foe and not busy:
		d = foe.centre() - global_position; yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-12 * dt))
		if cd <= 0 and Vector2(d.x, d.z).length() < g[1] + foe.rad and (g[1] > 5 or absf(d.y) < 2.6 * big + 0.6) and flinch <= 0: _strike(g)
	elif hv.length() > 0.4: yaw = lerp_angle(yaw, atan2(-hv.x, -hv.z), 1 - exp(-10 * dt))
	model.rotation = Vector3(0, yaw, 0); var sp := Vector2(velocity.x, velocity.z).length(); var stride: float = Forms.s(id).stride if Forms.has(id) else 3.4
	if wet: model.loop("swim" if model.has_clip("swim") else "walk", 1.0)
	elif sp > stride * 0.6: model.loop("run", sp / stride)
	elif sp > 0.35: model.loop("walk", sp / (stride * 0.42))
	else: _idle += dt; model.loop("idle"); if _idle > 7.0: _idle = randf_range(-6, 0); model.once("fidget", 2.4)
	model.look(foe.centre() if foe else pl.global_position + Vector3.UP * 1.2, dt)
	if big > 1.8 and sp > 1.5: _step += dt; if _step > 0.42: _step = 0; Fx.dust(game.world, global_position, 4, 1.2); game.shake(0.05); game.sfx("stepheavy", -12)
var _step := 0.0

func _strike(g: Array) -> void:
	cd = g[2]; var lv := game.level(id); var n: int = g[0] + lv / 3; var f := Vector3(-sin(yaw), 0, -cos(yaw)); blows += 1
	if Forms.has(id):  # its powers, as soon as it has grown into them
		if lv >= 6 and ult_t <= 0: ult_t = 16.0; pow_t = maxf(pow_t, 4.0); cd = 1.4; model.once("roar", 1.0); Powers.ultimate(game, id, self, f, lv / 3); game.label(global_position + Vector3.UP * 2.4, Forms.ultimate(id), Elements.color(id)); return
		if lv >= 3 and pow_t <= 0: pow_t = 7.0; cd = 1.1; model.once("special", 0.7); var ms := Forms.moves(id).filter(func(m: Dictionary) -> bool: return lv >= m.lv); var m1: Dictionary = ms[powers_used % ms.size()]; powers_used += 1; Powers.cast(game, m1, self, f, lv / 3); game.label(global_position + Vector3.UP * 2.2, m1.n, Elements.color(id)); return
	model.once("attack2" if blows % 2 == 0 and model.has_clip("attack2") else "attack", 0.5)
	if g[1] > 5: game.sfx("spit" if Mix.base(id) in ["tidefin", "stormfin"] else "bolt", -12); game.shoot(global_position + Vector3.UP * 0.75 + f * 0.6, f, id, foe.centre(), n); return
	velocity += f * 4 + Vector3.UP * 2.5; game.sfx("swing2", -12); var tgt := foe
	get_tree().create_timer(0.2, false).timeout.connect(func() -> void:
		if is_instance_valid(tgt) and tgt.state != "dead" and is_instance_valid(self): Fx.burst(game.world, tgt.centre(), {"n": 14, "c": Elements.color(id) * 1.6, "v": 6.0, "size": 0.3, "life": 0.3}); tgt.damage(n, f, id); game.bonds.gain(0.045); if game.stage(id) > 2: game.shake(0.15); game.sfx("thud", -8))

## Things a helper does by itself when Fenna stands near them: hold down a plate, dig out the stockade, freeze a vent.
var job := 0.0
func _job() -> Variant:
	var w := game.world; var pl := game.player.global_position; if game.state != "play": return null
	if not game.flags.has("sungate") and w.plates.size() == 2 and Vector2(pl.x, pl.z + 2.0).length() < 9.0 and pl.y < 4.0:
		for i in 2:
			var k := (game.out.find(self) + i) % 2; var q: Dictionary = w.plates[k]; if Vector2(pl.x - q.p.x, pl.z - q.p.z).length() < 1.35: continue
			var taken := false; for c in game.out: if c != self and is_instance_valid(c) and Vector2(c.global_position.x - q.p.x, c.global_position.z - q.p.z).length() < 1.3: taken = true
			if not taken: return q.p
	if Forms.can(id, "seeds") and game.at_bed(pl + (w.bed.p - pl).limit_length(3.0) if not w.bed.is_empty() else pl):
		var bd: Vector3 = w.bed.p - global_position; bd.y = 0; if bd.length() < 2.6: model.once("roar", 1.0); game.grown(); return null
		return w.bed.p - bd.normalized() * 1.8
	if Forms.can(id, "rods") and not w.rods.is_empty() and not game.flags.has("storm") and absf(pl.z + 7.0) < 13 and absf(pl.x) < 14:
		var near_i := -1; var nd := 99.0
		for i in w.rods.size(): var l: float = w.rods[i].p.distance_to(global_position); if w.rods[i].t <= 0 and l < nd: nd = l; near_i = i
		if near_i >= 0:
			if nd < 2.6 and cd <= 0: cd = 0.5; model.once("special", 0.5); Fx.zap(game.world, global_position + Vector3.UP * 0.7, w.rods[near_i].p + Vector3.UP * 4.4); game.rod_lit(near_i)
			return w.rods[near_i].p + (global_position - w.rods[near_i].p).normalized() * 1.6
	if Elements.has(id, ["fire"]) and game.dusk and game.foe_boss == game.dusk and game.dusk.shade:
		var best := {}; var bl := 40.0
		for b: Dictionary in w.braziers: if b.t <= 0 and b.p.distance_to(global_position) < bl: bl = b.p.distance_to(global_position); best = b
		if not best.is_empty():
			if bl < 2.7 and cd <= 0: cd = 0.6; model.once("special", 0.6); Fx.burst(game.world, global_position + Vector3.UP, {"n": 30, "c": Color(2.6, 1.5, 0.5), "c2": Color(1.5, 0.3, 0.05), "v": 8.0, "dir": (best.p - global_position).normalized() + Vector3.UP * 0.5, "spread": 14.0, "size": 0.7, "life": 0.5}); game.strike(best.p + Vector3.UP * 1.2, 0.5, 1, Vector3.ZERO, id)
			return best.p + (global_position - best.p).normalized() * 1.9
	if Forms.can(id, "burrow") and is_instance_valid(w.palisade) and w.palisade.position.distance_to(pl) < 8.0:
		if w.palisade.position.distance_to(global_position) < 3.4: model.once("charge", 0.8); game.undermine(); return null
		return w.palisade.position + (pl - w.palisade.position).normalized() * 1.8
	if Forms.can(id, "frost"):
		for i in w.vents.size():
			var v: Dictionary = w.vents[i]; if v.shut or v.p.distance_to(pl) > 9.0: continue
			var d: Vector3 = v.p - global_position; d.y = 0; if d.length() < 5.4: yaw = atan2(-d.x, -d.z); if cd <= 0: cd = 1.5; model.once("special", 0.9); Fx.burst(game.world, global_position + Vector3.UP * 0.8 + d.normalized(), {"n": 40, "c": Color(1.4, 1.9, 2.2), "c2": Color(0.6, 0.9, 1.2), "v": 9.0, "dir": d.normalized(), "spread": 12.0, "size": 0.7, "life": 0.6}); game.after(0.5, func() -> void: if not v.shut: game.vent_shut(i))
			return v.p - d.normalized() * 4.6
	return null

func hop_back() -> void:
	stuck = 0; Fx.sparkle(game.world, global_position + Vector3.UP * 0.7, Elements.color(id), 16); global_position = game.player.global_position + Basis(Vector3.UP, game.player.yaw) * Vector3(randf_range(-0.8, 0.8), 0.3, 1.0); velocity = Vector3.ZERO; reset_physics_interpolation(); Fx.sparkle(game.world, global_position + Vector3.UP * 0.7, Elements.color(id), 16)
