class_name PrismGolem
extends Foe
## The glade's second boss (original design). Its crystals change element, and only what beats the colour they show cracks
## them. Cracked, it drops to one knee and everything hurts it for a few seconds.

const SHELL := {"fire": ["water"], "water": ["fire"], "stone": ["stone", "leaf"]}  # what the crystals are -> what cracks them
const TINT := {"fire": Color(1.6, 0.42, 0.12), "water": Color(0.30, 0.95, 1.7), "stone": Color(1.5, 1.05, 0.35), "": Color(1.1, 1.0, 1.3)}
const SCALE := 2.3
var title := "The Prism Golem"
var flag := "golem"
var form := "prismgolem"
var model: CharModel
var home := Vector3.ZERO
var yaw := PI
var t := 0.0
var shell := "fire"
var shell_t := 9.0
var to := Vector3.ZERO
var done := false
var turn := 0
var body: StaticBody3D
var told := 0.0
var _tint := Color.WHITE
var _step := 0.0

func setup(g: Game, p: Vector3) -> void:
	game = g; kind = "prismgolem"; state = "asleep"; home = p; position = p; aim = 3.2; rad = 1.7; collision_layer = 4; collision_mask = GladeWorld.SOLID | GladeWorld.BLOCK; hp = Elements.FOES[kind].hp; floor_max_angle = deg_to_rad(55); floor_snap_length = 0.6
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 1.5; s.height = 4.6; c.shape = s; c.position.y = 2.32; add_child(c)
	model = CharModel.make(kind, 1); model.scale = Vector3.ONE * SCALE; model.rotation.y = yaw; add_child(model); model.loop("stun", 0.25); _tint = Color(0.12, 0.13, 0.18); model.tint(_tint)

func need() -> Array: return SHELL[shell]
func mark_y() -> float: return 2.9
func centre() -> Vector3: return global_position + Vector3.UP * (aim if state != "stun" else 2.0)
func eye() -> Vector3: return global_position + Vector3.UP * 4.2

## Where the camera stands and looks for the face-off.
func view() -> Array: var f := Vector3(-sin(yaw), 0, -cos(yaw)); return [global_position + f * 7.6 + Vector3(f.z, 0, -f.x) * 2.0 + Vector3.UP * 2.0, global_position + Vector3.UP * 3.9, 60.0]

func wake() -> void:
	state = "versus"; var d := game.player.global_position - global_position; yaw = atan2(-d.x, -d.z); if self not in game.enemies: game.enemies.append(self)
	model.loop("idle"); model.once("roar", 2.2); game.versus(self)
func begin() -> void: _state("walk")
func reset() -> void:
	state = "asleep"; hp = Elements.FOES[kind].hp; open_t = 0; velocity = Vector3.ZERO; game.enemies.erase(self); global_position = home; model.loop("stun", 0.25)
func finish() -> void: done = true; state = "dead"; visible = false; collision_layer = 0; game.enemies.erase(self)

func _state(s: String) -> void: state = s; t = 0; turn += 1 if s in ["smash", "sweep", "shards", "charge"] else 0

func _physics_process(dt: float) -> void:
	if done or game.state == "title": return
	t += dt; told -= dt; var pl := game.player.global_position; var d := pl - global_position; var far := Vector2(d.x, d.z).length()
	var want_c: Color = Color(0.12, 0.13, 0.18) if state == "asleep" else (TINT[shell] * (1.0 + 0.35 * sin(Time.get_ticks_msec() * 0.005)) if open_t <= 0 else Color(0.35, 0.36, 0.42)); _tint = _tint.lerp(want_c, 1 - exp(-5 * dt)); model.tint(_tint)
	if state == "asleep":
		if game.state != "play" or absf(d.y) > 5: return
		if far < 10.0 and game.flags.has("maw"): wake()
		elif far < 9.0 and told <= 0: told = 25; game.hud.say("A hill of slate, with crystals growing out of it. It is humming. It will not stir while the Bramblemaw rules the glade.")
		return
	if state == "dead": return
	if game.state != "play": velocity = Vector3.ZERO; return
	if far > 34: game.hud.say("The Prism Golem settles back into its sleep."); reset(); return
	open_t = maxf(0, open_t - dt); burn = maxf(0, burn - dt); shell_t -= dt
	if open_t <= 0 and shell_t <= 0: _reshell()
	var f := Vector3(-sin(yaw), 0, -cos(yaw)); var go := Vector3.ZERO
	match state:
		"walk":
			yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-2.6 * dt)); go = f * (3.4 if far > 4.5 else 0.0); if far > 4.5: model.move(Vector2(velocity.x, velocity.z).length())
			else: model.loop("idle")
			_step += dt; if go != Vector3.ZERO and _step > 0.70: _step = 0; game.shake(0.14); game.sfx("stepheavy", 0); Fx.dust(game.world, global_position + f, 7, 1.3)
			if t > 1.3: _state("smash" if far < 6.5 and turn % 3 != 2 else ("sweep" if far < 6.0 else ("charge" if far > 11 and turn % 2 == 0 else "shards")))
			if state in ["smash", "sweep"]: model.once("attack" if state == "smash" else "attack2", 1.9 if state == "smash" else 1.4); to = pl; game.sfx("roar", -4)
			elif state == "shards": model.once("special", 1.8); game.sfx("gather", 0)
			elif state == "charge": model.once("roar", 0.8); game.sfx("roar", 0)
		"smash":  # both fists come down where the ground glows
			if t < 0.8: to = pl; yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-5 * dt))
			elif _once(0.8, dt): to = global_position + (to - global_position).limit_length(6.2); to.y = game.world.height(to.x, to.z); game.warn(to, 3.0)
			if _once(1.19, dt): _crash(to, 3.0, 2)
			if t > 2.1: _state("walk")
		"sweep":
			if _once(0.35, dt): game.warn(global_position + f * 3.2, 3.6)
			if _once(0.75, dt): _crash(global_position + f * 3.2, 3.6, 1)
			if t > 1.7: _state("walk")
		"shards":  # a ring of splinters, then a second one between the first
			for q: Array in [[0.9, 0.0], [1.35, 0.5]]:
				if _once(q[0], dt): game.sfx("crystal", 3); for i in 12: var a: float = (i + q[1]) * TAU / 12; game.spit(global_position + Vector3(sin(a) * 1.6, 0.9, cos(a) * 1.6), Vector3(sin(a), 0, cos(a)) * 8.5, TINT[shell], 0.9)
			if t > 2.3: _state("walk")
		"charge":
			if t < 0.8: yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-6 * dt))
			else:
				go = f * 12.0; model.loop("charge", 1.2); _step += dt; if _step > 0.16: _step = 0; Fx.dust(game.world, global_position - f, 9, 1.7); game.shake(0.12)
				if far < 2.9 and absf(d.y) < 3: game.player.hurt(2, global_position); t = 9
				if t > 2.1 or is_on_wall() or global_position.distance_to(home) > 17: _state("walk"); model.once("land", 0.6)
		"stun":
			model.loop("stun"); if open_t <= 0.05: _state("walk"); model.once("roar", 1.4); game.sfx("roar", 0); shell_t = 0
	velocity = Vector3(move_toward(velocity.x, go.x, 30 * dt), velocity.y - 30 * dt, move_toward(velocity.z, go.z, 30 * dt)); move_and_slide(); model.rotation = Vector3(0, yaw, 0)
	if far < 1.9 and absf(d.y) < 4 and state != "stun": game.player.velocity += Vector3(d.x, 0, d.z).normalized() * 40 * dt
	model.look(pl + Vector3.UP if state == "walk" else Vector3.INF, dt)

func _once(at_: float, dt: float) -> bool: return t >= at_ and t - dt < at_
func _reshell() -> void:
	var ks := SHELL.keys(); shell = ks[(ks.find(shell) + 1) % ks.size()]; shell_t = 11.0; game.sfx("shimmer", -2); Fx.sparkle(game.world, centre(), TINT[shell], 60); Fx.ring(game.world, global_position + Vector3.UP * 0.3, TINT[shell], 5.0)

func _crash(p: Vector3, r: float, n: int) -> void:
	game.shake(0.7); game.sfx("quake", 3); Fx.dust(game.world, p, 30, 2.4); for i in 3: Fx.ring(game.world, p + Vector3.UP * (0.2 + i * 0.3), Color(1, 0.9, 0.75, 0.9), r * (1.5 - i * 0.3))
	Fx.burst(game.world, p, {"n": 26, "c": TINT[shell], "v": 10.0, "dir": Vector3.UP, "spread": 50.0, "size": 0.4, "life": 0.6, "light": 4.0})
	var d := game.player.global_position - p; if Vector2(d.x, d.z).length() < r and d.y < 1.8: game.player.hurt(n, p)
	for c in game.out: if is_instance_valid(c) and c.global_position.distance_to(p) < r: c.hurt(1, p)

func damage(n: int, _dir: Vector3, src: String) -> void:
	if state in ["asleep", "dead", "versus"] or done or game.state != "play": return
	var was := open_t > 0; n = resolve(n, src); if n == 0: return
	if not was:
		open_t = 6.0; _state("stun"); game.shake(0.5)
		if not game.flags.has("golem_hint"): game.flags.golem_hint = true; game.hud.say("Its crystals cracked! Hit it with everything while it is down.")
	else: open_t = minf(open_t, 6.0)
	hp -= n; if state != "stun": model.once("hurt", 0.3)
	create_tween().tween_method(model.flash, 0.9, 0.0, 0.18); game.sfx("hit"); game.hitstop(0.04); Fx.burst(game.world, centre() + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)), {"n": 18, "c": Elements.color(src) * 1.8, "v": 8.0, "size": 0.35, "life": 0.4})
	if hp <= 0: _fall()

func _fall() -> void:
	state = "dead"; collision_layer = 0; game.enemies.erase(self); if game.lock == self: game.lock = null
	model.loop("stun"); game.sfx("enemydie", 2); game.shake(0.8); game.drop_glow(global_position + Vector3.UP, 6)
	var tw := create_tween()
	for i in 6: tw.tween_callback(func() -> void: Fx.burst(game.world, centre() + Vector3(randf_range(-1.5, 1.5), randf_range(-1.5, 1.5), randf_range(-1.5, 1.5)), {"n": 30, "c": Color.from_hsv(i / 6.0, 0.6, 1.0) * 2.0, "v": 9.0, "size": 0.5, "life": 0.7, "light": 5.0}); game.sfx("crystal", 2)); tw.tween_interval(0.22)
	tw.tween_property(model, "scale", Vector3(SCALE * 1.2, 0.05, SCALE * 1.2), 0.5); tw.tween_callback(finish)
	game.boss_won(self)
