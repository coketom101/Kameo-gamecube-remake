class_name Karstback
extends Foe
## The Glowdeep's boss (original design): a cave tortoise in a geode shell that turns every blow. It rolls itself up and
## charges; run into one of the crystal pillars it ends up on its back, and only then can it be hurt.

const SCALE := 2.1
var title := "Karstback"
var flag := "karst"
var form := "karstback"
var model: CharModel
var home := Vector3.ZERO
var yaw := PI
var t := 0.0
var done := false
var turn := 0
var told := 0.0
var spin := 0.0
var flip := 0.0  # 0 on its feet, 1 on its back
var bounces := 0
var _step := 0.0

func setup(g: Game, p: Vector3) -> void:
	game = g; kind = "karstback"; state = "asleep"; home = p; position = p; aim = 2.0; rad = 2.1; collision_layer = 4; collision_mask = GladeWorld.SOLID | GladeWorld.BLOCK; hp = Elements.FOES[kind].hp; floor_max_angle = deg_to_rad(55); floor_snap_length = 0.6
	var c := CollisionShape3D.new(); var s := SphereShape3D.new(); s.radius = 1.9; c.shape = s; c.position.y = 1.95; add_child(c)
	model = CharModel.make(kind, 1); model.scale = Vector3.ONE * SCALE; add_child(model); model.loop("charge", 0.2); yaw = PI * 0.5; _pose(0)

func mark_y() -> float: return 2.6
func centre() -> Vector3: return global_position + Vector3.UP * aim
func shelled() -> bool: return state != "stun"
func need() -> Array: return []
func view() -> Array: var f := Vector3(-sin(yaw), 0, -cos(yaw)); return [global_position + f * 8.2 + Vector3(f.z, 0, -f.x) * 1.6 + Vector3.UP * 1.9, global_position + f * 1.4 + Vector3.UP * 2.1, 52.0]

func wake() -> void:
	state = "versus"; var d := game.player.global_position - global_position; yaw = atan2(-d.x, -d.z); if self not in game.enemies: game.enemies.append(self)
	model.loop("idle"); model.once("roar", 2.2); _pose(0); game.versus(self)
func begin() -> void: _go("walk")
func reset() -> void: state = "asleep"; hp = Elements.FOES[kind].hp; flip = 0; velocity = Vector3.ZERO; game.enemies.erase(self); global_position = home; model.loop("charge", 0.2); _pose(0)
func finish() -> void: done = true; state = "dead"; visible = false; collision_layer = 0; game.enemies.erase(self)
func _go(s: String) -> void: state = s; t = 0; turn += 1 if s in ["stomp", "roll", "shards"] else 0
func _once(at_: float, dt: float) -> bool: return t >= at_ and t - dt < at_

## Stands the model up, spins it like a wheel or lays it on its back, always round the middle of the shell.
func _pose(roll: float) -> void:
	var b := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, -roll) * Basis(Vector3(0, 0, 1), flip * PI * 0.94); var hub := Vector3(0, 0.86, 0.06) * SCALE; var lift := lerpf(0.86, 0.98, minf(1.0, flip + float(roll != 0.0))) * SCALE
	model.basis = b.scaled(Vector3.ONE * SCALE); model.position = Vector3.UP * lift - b * hub if roll != 0 or flip > 0 else Vector3.ZERO

func _physics_process(dt: float) -> void:
	if done or game.state == "title": return
	t += dt; told -= dt; var pl := game.player.global_position; var d := pl - global_position; var far := Vector2(d.x, d.z).length()
	if state == "asleep":
		if game.state == "play" and absf(d.y) < 6 and far < 9.5: wake()
		return
	if state == "dead": return
	if game.state != "play": velocity = Vector3.ZERO; return
	if far > 32: game.hud.say("Karstback pulls its head in and goes back to sleep."); reset(); return
	burn = maxf(0, burn - dt); var f := Vector3(-sin(yaw), 0, -cos(yaw)); var go := Vector3.ZERO; var roll := 0.0; var under: bool = game.player.burrow > 0
	match state:
		"walk":
			yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-1.9 * dt)); go = f * (2.6 if far > 4.6 else 0.0); if far > 4.6: model.move(Vector2(velocity.x, velocity.z).length())
			else: model.loop("idle", 0.9)
			_step += dt; if go != Vector3.ZERO and _step > 0.62: _step = 0; game.shake(0.12); game.sfx("stepheavy", 0); Fx.dust(game.world, global_position + f, 6, 1.3)
			if t > 1.6:
				_go("stomp" if far < 6.0 and turn % 3 != 0 else ("roll" if turn % 2 == 0 else "shards"))
				match state:
					"stomp": model.once("roar", 1.5); game.sfx("roar", -4)
					"roll": model.loop("charge"); game.sfx("charge", 4); game.sfx("roar", 0); bounces = 0; spin = 0
					"shards": model.once("special", 1.8); game.sfx("gather", 0)
		"stomp":  # rears up and drops: a ring runs over the floor that has to be jumped
			if _once(0.35, dt): game.warn(global_position, 4.0)
			if _once(0.95, dt):
				game.shake(0.8); game.sfx("quake", 3); Fx.dust(game.world, global_position, 36, 2.6); if Vector2(d.x, d.z).length() < 3.8 and d.y < 2: game.player.hurt(2, global_position)
			if t > 0.95 and t < 1.9:
				var r := (t - 0.95) * 13.0; if int(t * 20) != int((t - dt) * 20): for i in 12: var a := i * TAU / 12 + t; var q := global_position + Vector3(cos(a), 0, sin(a)) * r; q.y = game.world.height(q.x, q.z) + 0.2; if q.y < 3: Fx.burst(game.world, q, {"n": 5, "c": Color(0.5, 1.4, 1.8), "c2": Color(0.3, 0.8, 1.2), "v": 4.0, "dir": Vector3.UP, "spread": 20.0, "size": 0.5, "life": 0.35})
				if absf(far - r) < 0.7 and d.y < 0.75 and not under: game.player.hurt(1, global_position)
			if t > 2.3: _go("walk")
		"shards":
			for q: Array in [[0.8, 0.0], [1.2, 0.35], [1.6, -0.35]]:
				if _once(q[0], dt): game.sfx("crystal", 3); for i in 7: var a: float = yaw + q[1] + (i - 3) * 0.26; game.spit(global_position + Vector3(-sin(a), 0, -cos(a)) * 2.4 + Vector3.UP, Vector3(-sin(a), 0, -cos(a)) * 10.0, Color(0.45, 1.2, 1.6), 0.9)
			if t > 2.3: _go("walk")
		"roll":
			spin += dt * minf(t * 14.0, 15.0); roll = maxf(spin, 0.001)
			if t < 1.0:
				yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-7 * dt)); if int(t * 12) != int((t - dt) * 12): Fx.dust(game.world, global_position - f * 1.5, 8, 1.8)
			else:
				yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-0.7 * dt)); go = f * 14.5; _step += dt; if _step > 0.12: _step = 0; Fx.dust(game.world, global_position - f, 8, 1.8); game.shake(0.14); game.sfx("stepheavy", -4)
				if far < 2.7 and absf(d.y) < 2.6 and not under: game.player.hurt(2, global_position)
				for c in game.out: if is_instance_valid(c) and c.global_position.distance_to(global_position) < 2.8: c.hurt(1, global_position)
				var hit := _pillar_ahead(f)
				if hit >= 0: _topple(hit); return
				if is_on_wall() and t > 1.2 and get_wall_normal().dot(f) < -0.4:
					bounces += 1; game.shake(0.6); game.sfx("break", 0); Fx.dust(game.world, global_position + f * 2, 24, 2.2); var n := get_wall_normal(); n.y = 0; var rf := f.bounce(n.normalized()); yaw = atan2(-rf.x, -rf.z); t = 1.0
				if bounces > 2 or t > 3.4 or global_position.distance_to(home) > 17: _go("walk"); model.once("land", 0.6)
		"stun":
			flip = move_toward(flip, 1.0 if t < 6.4 else 0.0, dt * 3.4); model.loop("stun"); if t > 6.8: flip = 0; _go("walk"); model.once("roar", 1.3); game.sfx("roar", 0)
	velocity = Vector3(move_toward(velocity.x, go.x, 34 * dt), velocity.y - 30 * dt, move_toward(velocity.z, go.z, 34 * dt)); move_and_slide(); _pose(roll)
	if far < 2.3 and absf(d.y) < 3 and state not in ["stun", "roll"] and not under: game.player.velocity += Vector3(d.x, 0, d.z).normalized() * 45 * dt
	model.look(pl + Vector3.UP if state == "walk" else Vector3.INF, dt)

func _pillar_ahead(f: Vector3) -> int:
	var ps: Array = (game.world as CanyonWorld).pillars
	for i in ps.size(): var v: Vector3 = ps[i].n.position - global_position; v.y = 0; if ps[i].t <= 0 and v.length() < 3.8 and v.normalized().dot(f) > 0.3: return i
	return -1

func _topple(i: int) -> void:
	(game.world as CanyonWorld).shatter(i); _go("stun"); velocity = Vector3.ZERO; aim = 1.6; game.sfx("crystal", 6); game.sfx("break", 4); game.sfx("roar", 2); game.shake(1.0); game.hitstop(0.1)
	if not game.flags.has("karst_hint"): game.flags.karst_hint = true; game.hud.say("It is on its back! Hit it with everything before it rights itself.")

func damage(n: int, dir: Vector3, src: String) -> void:
	if state in ["asleep", "dead", "versus"] or done or game.state != "play": return
	if state != "stun":
		game.sfx("clang", -4); Fx.burst(game.world, centre() - dir * 1.6, {"n": 10, "c": Color(1.0, 1.7, 2.0), "v": 6.0, "size": 0.2, "life": 0.3})
		if told <= 0: told = 11.0; game.hud.say("The geode shell turns every blow. When it rolls, stand in front of a crystal pillar and jump aside.")
		return
	n *= 2 if Elements.has(src, ["leaf", "water"]) or src == "bomb" else 1; hp -= n
	create_tween().tween_method(model.flash, 0.9, 0.0, 0.18); game.sfx("hit"); game.hitstop(0.04); Fx.burst(game.world, centre() + Vector3(randf_range(-1, 1), randf_range(0, 1.4), randf_range(-1, 1)), {"n": 18, "c": Elements.color(src) * 1.8, "v": 8.0, "size": 0.35, "life": 0.4})
	if hp <= 0: _fall()

func _fall() -> void:
	state = "dead"; collision_layer = 0; game.enemies.erase(self); if game.lock == self: game.lock = null
	game.sfx("enemydie", 2); game.shake(0.8); game.drop_glow(global_position + Vector3.UP, 7); var tw := create_tween()
	for i in 6: tw.tween_callback(func() -> void: Fx.burst(game.world, centre() + Vector3(randf_range(-1.8, 1.8), randf_range(-1, 1.5), randf_range(-1.8, 1.8)), {"n": 30, "c": [Color(0.5, 1.6, 2.0), Color(1.3, 0.8, 2.0)][i % 2], "v": 9.0, "size": 0.5, "life": 0.7, "light": 5.0}); game.sfx("crystal", 2)); tw.tween_interval(0.22)
	tw.tween_property(model, "scale", Vector3.ONE * 0.05, 0.4); tw.tween_callback(finish); game.boss_won(self)
