class_name Duskwarden
extends Foe
## The watchman of the ruins (original design). In the dark it is only a shade that blows pass through. While three of the
## four braziers round the moon dial burn, it has to stand there in the flesh; then it gathers itself and blows them out.

const SCALE := 1.95
const SOLID_TIME := 14.0
var title := "Duskwarden"
var flag := "dusk"
var form := "duskwarden"
var model: CharModel
var home := Vector3.ZERO
var yaw := PI
var t := 0.0
var done := false
var turn := 0
var told := 0.0
var shade := true
var flesh := 0.0  # seconds it stays solid
var fade := 0.0
var vanish := 0.0  # 1 while it is nowhere at all
var bob := 0.0

func setup(g: Game, p: Vector3) -> void:
	game = g; kind = "duskwarden"; state = "asleep"; home = p; position = p; aim = 2.1; rad = 1.3; collision_layer = 0; collision_mask = GladeWorld.SOLID | GladeWorld.BLOCK; hp = Elements.FOES[kind].hp; motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 1.0; s.height = 3.6; c.shape = s; c.position.y = 1.9; add_child(c)
	model = CharModel.make(kind, 1); model.scale = Vector3.ONE * SCALE; add_child(model); model.loop("stun", 0.4); fade = 0.35; model.fade(fade); model.rotation.y = yaw

func mark_y() -> float: return 2.9
func shelled() -> bool: return shade
func touchable() -> bool: return not shade
func need() -> Array: return []
func view() -> Array: var f := Vector3(-sin(yaw), 0, -cos(yaw)); return [global_position + f * 7.4 + Vector3(f.z, 0, -f.x) * 1.2 + Vector3.UP * 1.7, global_position + Vector3.UP * 2.9, 50.0]

func wake() -> void:
	state = "versus"; var d := game.player.global_position - global_position; yaw = atan2(-d.x, -d.z); if self not in game.enemies: game.enemies.append(self)
	model.loop("idle"); model.once("roar", 2.2); model.rotation.y = yaw; game.versus(self)
func begin() -> void: shade = true; _go("drift"); if not game.flags.has("dusk_hint"): game.flags.dusk_hint = true; game.hud.say("Only a shade: there is nothing there to hit. Its four braziers are cold. Fire might make it stay in one place.")
func reset() -> void: state = "asleep"; hp = Elements.FOES[kind].hp; shade = true; flesh = 0; vanish = 0; velocity = Vector3.ZERO; game.enemies.erase(self); global_position = home; model.loop("stun", 0.4); collision_layer = 0; game.world.snuff()
func finish() -> void: done = true; state = "dead"; visible = false; collision_layer = 0; game.enemies.erase(self)
func _go(s: String) -> void: state = s; t = 0; turn += 1 if s in ["sweep", "blink", "orbs"] else 0
func _once(at_: float, dt: float) -> bool: return t >= at_ and t - dt < at_

func _physics_process(dt: float) -> void:
	if done or game.state == "title": return
	t += dt; told -= dt; bob += dt; var w := game.world as RuinsWorld; var pl := game.player.global_position; var d := pl - global_position; var far := Vector2(d.x, d.z).length()
	fade = move_toward(fade, 0.0 if state in ["asleep", "versus", "dead"] or not shade else 0.62, dt * 1.6); model.fade(maxf(fade, vanish))
	if state == "asleep":
		if game.state == "play" and absf(d.y) < 6 and far < 9.0: wake()
		return
	if state == "dead": return
	if game.state != "play": velocity = Vector3.ZERO; return
	if far > 34: game.hud.say("The Duskwarden folds its robes and goes back to its watch."); reset(); return
	burn = maxf(0, burn - dt); var f := Vector3(-sin(yaw), 0, -cos(yaw)); var go := Vector3.ZERO; var hidden: bool = game.player.burrow > 0; var quick := 1.25 if hp < Elements.FOES[kind].hp / 2 else 1.0
	if shade and w.lit() >= 3 and state not in ["gather", "caught"]: _take_shape()
	if not shade and state != "gather":
		flesh -= dt; if flesh <= 0 and state in ["drift", "caught"]: _go("gather"); model.once("special", 1.7); game.sfx("gather", 4); game.sfx("roar", -2)
	match state:
		"drift":
			yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-3.0 * dt)); var side := Vector3(f.z, 0, -f.x) * sin(bob * 0.7)
			go = (f * (3.4 if far > 5.5 else (-1.5 if far < 3.0 else 0.0)) + side * 1.8) * quick; model.loop("walk" if go.length() > 1 else "idle")
			if t > 1.5 / quick:
				_go("sweep" if far < 5.6 and turn % 3 != 2 else ("blink" if turn % 2 == 0 else "orbs"))
				match state:
					"sweep": model.once("attack", 1.15); game.sfx("roar", -8)
					"blink": game.sfx("dodge", 2); game.sfx("shimmer", -4); _wisps(40)
					"orbs": model.once("special", 1.9); game.sfx("gather", 0)
		"caught":  # pulled into the light: it reels for a moment
			model.loop("stun"); if t > 3.0: _go("drift")
		"sweep":  # a slow, wide cut with the glaive
			if _once(0.05, dt): game.warn(global_position + f * 2.4, 3.4)
			if t < 0.45: yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-6 * dt))
			elif t < 0.75: go = f * 7.0
			if _once(0.55, dt): game.sfx("swing", 4); game.shake(0.25); _arc(f)
			if _once(0.62, dt) and far < 5.0 and d.normalized().dot(f) > 0.05 and absf(d.y) < 2.4 and not hidden: game.player.hurt(2, global_position)
			if _once(0.62, dt): for c in game.out: if is_instance_valid(c) and c.global_position.distance_to(global_position) < 4.6: c.hurt(1, global_position)
			if t > 1.25: _go("drift")
		"blink":  # it is gone, and then it is behind her
			vanish = clampf(t * 4.0, 0, 1) if t < 0.55 else clampf(1.0 - (t - 0.55) * 4.0, 0, 1)
			if _once(0.5, dt):
				var pf := game.player.forward(); var q := pl - pf * 3.0; if Vector2(q.x - home.x, q.z - home.z).length() > 14.0: q = pl + pf * 3.0
				global_position = Vector3(q.x, w.height(q.x, q.z), q.z); reset_physics_interpolation(); d = pl - q; yaw = atan2(-d.x, -d.z); _wisps(40); model.once("attack2", 1.15); game.warn(pl, 2.4); game.sfx("roar", -6); _at = pl
			if _once(1.05, dt):
				game.shake(0.45); game.sfx("thud", 4); game.sfx("swing", 2); Fx.dust(w, _at, 20, 1.6); Fx.ring(w, _at + Vector3.UP * 0.2, Color(0.7, 0.8, 1.6), 2.8)
				if Vector2(pl.x - _at.x, pl.z - _at.z).length() < 2.1 and absf(d.y) < 2.2 and not hidden: game.player.hurt(2, global_position)
			if t > 1.8: vanish = 0; _go("drift")
		"orbs":
			yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-3 * dt))
			for q2: Array in [[0.8, 0.0], [1.15, 0.3], [1.5, -0.3]]: if _once(q2[0], dt): _volley(yaw + q2[1], 5 if quick < 1.1 else 7)
			if t > 2.1: _go("drift")
		"gather":  # draws breath, and the fires go out
			yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-2 * dt))
			if _once(0.85, dt):
				w.snuff(); shade = true; collision_layer = 0; game.sfx("whirl", 4); game.shake(0.5); for i in 4: Fx.ring(w, global_position + Vector3.UP * (0.3 + i * 0.6), Color(0.55, 0.65, 1.4), 13.0 - i * 2)
				if far < 12 and not hidden: game.player.velocity += Vector3(d.x, 0, d.z).normalized() * 14 + Vector3.UP * 4
			if t > 1.8: _go("drift")
	var gy := w.height(global_position.x, global_position.z) + 0.25 + sin(bob * 1.7) * 0.12; velocity = Vector3(move_toward(velocity.x, go.x, 30 * dt), (gy - global_position.y) * 6.0, move_toward(velocity.z, go.z, 30 * dt)); move_and_slide()
	var o := global_position - home; o.y = 0; if o.length() > 13.5: global_position -= o.normalized() * (o.length() - 13.5)
	if far < 1.6 and not shade and vanish <= 0 and not hidden: game.player.velocity += Vector3(d.x, 0, d.z).normalized() * 40 * dt
	model.rotation = Vector3(0, yaw, 0); model.look(pl + Vector3.UP if state == "drift" else Vector3.INF, dt)
var _at := Vector3.ZERO

func _take_shape() -> void:
	shade = false; flesh = SOLID_TIME; vanish = 0; collision_layer = 4; _go("caught"); game.sfx("break", 2); game.sfx("roar", 2); game.shake(0.6); game.hitstop(0.08); model.once("hurt", 0.5); create_tween().tween_method(model.flash, 1.6, 0.0, 0.5)
	Fx.burst(game.world, centre(), {"n": 80, "c": Color(2.4, 1.4, 0.5), "c2": Color(1.3, 0.5, 0.2), "v": 9.0, "size": 0.5, "life": 0.8, "light": 7.0}); game.label(centre() + Vector3.UP * 2.4, "In the light!", Color(1, 0.75, 0.35))
func _wisps(n: int) -> void: Fx.burst(game.world, centre(), {"n": n, "c": Color(0.5, 0.45, 1.2, 0.9), "c2": Color(0.15, 0.12, 0.45, 0.5), "v": 5.0, "size": 0.9, "life": 0.7, "r": 1.0})
func _volley(a0: float, n: int) -> void:
	game.sfx("bolt", 2); for i in n: var a: float = a0 + (i - (n - 1) * 0.5) * 0.30; var v := Vector3(-sin(a), 0, -cos(a)); game.spit(global_position + v * 1.6 + Vector3.UP, v * 9.0, Color(0.75, 0.6, 1.8), 0.9)
func _arc(f: Vector3) -> void: for i in 9: var v := f.rotated(Vector3.UP, (i - 4) * 0.32); Fx.burst(game.world, global_position + v * 4.2 + Vector3.UP * 1.0, {"n": 7, "c": Color(1.0, 1.3, 2.4), "c2": Color(0.4, 0.5, 1.4), "v": 2.0, "size": 0.7, "life": 0.35})

func damage(n: int, dir: Vector3, src: String) -> void:
	if state in ["asleep", "dead", "versus"] or done or game.state != "play" or vanish > 0.3: return
	if shade:
		Fx.burst(game.world, centre() - dir, {"n": 10, "c": Color(0.5, 0.5, 1.2, 0.7), "v": 3.0, "size": 0.5, "life": 0.4})
		if told <= 0: told = 10.0; game.hud.say("It goes straight through the shade. Light three of the braziers with fire: Emberclaw's breath, or a fire creature from the pouch.")
		return
	n *= 2 if Elements.has(src, ["storm"]) or src == "bomb" else 1; hp -= n
	create_tween().tween_method(model.flash, 0.9, 0.0, 0.18); game.sfx("hit"); game.hitstop(0.04); Fx.burst(game.world, centre() + Vector3(randf_range(-0.8, 0.8), randf_range(-0.6, 1.4), randf_range(-0.8, 0.8)), {"n": 18, "c": Elements.color(src) * 1.8, "v": 8.0, "size": 0.35, "life": 0.4})
	if hp <= 0: _fall()

func _fall() -> void:
	state = "dead"; vanish = 0; fade = 0; model.fade(0.0); collision_layer = 0; game.enemies.erase(self); if game.lock == self: game.lock = null
	model._busy = 0; model.loop("stun"); for b: Dictionary in game.world.braziers: b.t = 9999.0; b.fire.emitting = true
	game.sfx("enemydie", 2); game.shake(0.8); game.drop_glow(global_position + Vector3.UP, 7); var tw := create_tween()
	for i in 6: tw.tween_callback(func() -> void: _wisps(30); game.sfx("shimmer", 0)); tw.tween_interval(0.24)
	tw.tween_method(model.fade, 0.0, 1.0, 0.9); tw.tween_callback(finish); game.boss_won(self)
