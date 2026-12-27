class_name Thornling
extends Foe
## A blighted seed-bulb: potters about, then chases and lunges. Its elemental cousins wear a shell that only the right
## element breaks. Worn down far enough it is dazed for a while, and can be caught.

var model: CharModel
var home: Vector3
var yaw := 0.0
var t := 0.0
var goal: Vector3
var hit_done := false
var daze_t := 0.0
var stars: GPUParticles3D
var size := 1.12
var guard := 0  # blows the Thornguard's shield still takes
var act := "attack"
var roared := false
var buried := false  # a Dustscale under the sand cannot be touched
var flies := false
var mound: GPUParticles3D
var bob := randf() * 9.0

func setup(g: Game, p: Vector3, k := "thornling") -> void:
	game = g; kind = k; hp = Elements.FOES[k].hp; home = p; goal = p; position = p + Vector3.UP * 0.3; collision_layer = 4; collision_mask = GladeWorld.SOLID | GladeWorld.BLOCK | 4
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); var big := k == "thornguard"; s.radius = 0.72 if big else 0.42; s.height = 2.3 if big else 1.2; c.shape = s; c.position.y = s.height * 0.5 + 0.02; add_child(c)
	model = CharModel.make(Elements.FOES[k].model); size = {"boulderling": 1.25, "thornguard": 1.22, "dustscale": 1.0, "gloomflit": 1.0, "stillstone": 1.12, "voltick": 1.15}.get(k, 1.12); if big: aim = 1.4; rad = 0.9; guard = 4
	model.scale = Vector3.ONE * size; add_child(model); floor_max_angle = deg_to_rad(50); t = randf() * 2
	for m: GeometryInstance3D in model.find_children("*", "GeometryInstance3D", true, false): m.visibility_range_end = 55.0
	if k == "stillstone": s.radius = 0.55; s.height = 2.1; c.position.y = 1.07; aim = 1.15; rad = 0.7; model.loop("stand")
	if k == "voltick": aim = 0.55; rad = 0.75
	flies = k == "gloomflit"; if flies: aim = 0.55; rad = 0.7
	if k == "dustscale":
		aim = 0.5; rad = 0.7; mound = Fx.particles({"n": 40, "once": false, "life": 0.7, "c": Color(0.60, 0.40, 0.22, 0.8), "c2": Color(0.48, 0.31, 0.17, 0.3), "add": false, "tex": "smoke", "v": 2.6, "dir": Vector3.UP, "spread": 55.0, "size": 0.8, "r": 0.4}); mound.local_coords = false; add_child(mound); _bury(true)
	stars = Fx.particles({"n": 14, "once": false, "life": 0.8, "c": Color(2.0, 1.7, 0.6), "v": 0.8, "g": Vector3.ZERO, "size": 0.22, "r": 0.45}); stars.position.y = 1.65 * (1.8 if big else 1.0); stars.emitting = false; add_child(stars)

func mark_y() -> float: return 1.35 if kind not in ["thornguard", "stillstone"] else 1.75
## A Stillstone is only a statue for as long as somebody sees it.
var frozen := false
func watched() -> bool: return kind == "stillstone" and open_t <= 0 and state in ["idle", "chase", "rest", "lunge"] and game.cam.global_position.distance_to(global_position) < 34 and game.cam.is_position_in_frustum(centre())
## A Voltick shines for three seconds out of six. Touching it then is a bad idea.
func charged() -> bool: return kind == "voltick" and state not in ["dazed", "dead", "held"] and fmod(bob, 6.0) < 3.0
var _spark := 0.0
func _volt(dt: float) -> void:
	bob += dt; var on := charged(); for g in model.glow: g.set_shader_parameter("emit", lerpf(g.get_shader_parameter("emit"), 2.6 if on else 0.05, 0.12)); g.set_shader_parameter("tint", Color.WHITE if on else Color(0.35, 0.40, 0.45))
	_spark -= dt; if on and _spark <= 0 and global_position.distance_to(game.player.global_position) < 24: _spark = randf_range(0.18, 0.5); var a := randf() * TAU; Fx.zap(game.world, centre() + Vector3.UP * 0.3, centre() + Vector3(cos(a), randf_range(-0.4, 0.7), sin(a)) * 1.1, 0.025)
func blocking() -> bool: return guard > 0 and state in ["idle", "chase", "rest"]
func catchable() -> bool: return state == "dazed"

## Goes for whoever is nearest: Fenna or a companion.
func _bury(on: bool) -> void:
	buried = on; model.visible = not on; mound.emitting = on; collision_layer = 0 if on else 4

func quarry() -> Node3D:
	var pl := game.player; var best: Node3D = pl if pl.hp > 0 and not pl.diving and pl.burrow <= 0 else null; var bd := global_position.distance_to(pl.global_position) if best else 1e9
	for c in game.out:
		if is_instance_valid(c) and c.global_position.distance_to(global_position) < bd * 0.8: best = c; bd = c.global_position.distance_to(global_position)
	return best

func _physics_process(dt: float) -> void:
	if state == "dead" or state == "held": return
	var pl := quarry(); var d := (pl.global_position - global_position) if pl else Vector3(99, 0, 0); var dist := Vector2(d.x, d.z).length(); t -= dt; burn = maxf(0, burn - dt); open_t = maxf(0, open_t - dt)
	if kind == "voltick": _volt(dt)
	if watched():
		if not frozen: frozen = true; model.anim.pause()
		if state == "lunge": state = "rest"; t = 0.4
		velocity = Vector3(0, velocity.y - 28 * dt, 0); move_and_slide(); if dist < 6 and not game.flags.has("still_hint"): game.flags.still_hint = true; game.hud.say("A Stillstone only moves when nobody is looking. Keep it in sight, and break it with stone or storm.")
		return
	if frozen: frozen = false; model.anim.play()
	var want := Vector3.ZERO; var active := game.state == "play" and pl != null; var top: float = Elements.FOES[kind].speed
	match state:
		"idle":
			if t <= 0: goal = home + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4)); t = randf_range(2, 5)
			var g := goal - global_position; g.y = 0
			if g.length() > 0.5: want = g.normalized() * 1.5
			if active and dist < (12.0 if kind in ["thornguard", "stillstone"] else 9.5) and absf(d.y) < 3: state = "chase"; game.sfx("roar", -14 if kind != "thornguard" else -4); if not roared: roared = true; model.once("roar", 0.9); state = "rest" if kind != "dustscale" else "chase"; t = 0.8; yaw = atan2(-d.x, -d.z)
		"chase":
			want = Vector3(d.x, 0, d.z).normalized() * top if game.state == "play" else Vector3.ZERO
			if kind == "dustscale":  # comes on under the sand, then stops and bursts out
				if not buried: _bury(true); game.sfx("quake", -14); Fx.dust(game.world, global_position, 14, 1.4)
				if dist < 3.4 and active: state = "erupt"; t = 0.55; game.sfx("charge", -8)
				elif dist > 18 or absf(d.y) > 5: state = "idle"
			elif dist < (3.0 if kind == "thornguard" else 1.75) and active:
				state = "lunge"; hit_done = false; act = "attack2" if act == "attack" and model.has_clip("attack2") else "attack"; t = 1.15 if kind == "thornguard" else 0.75; model.once(act, t); if kind == "thornguard": game.sfx("swing2", -4)
			elif dist > 16 or absf(d.y) > 5: state = "idle"
		"erupt":
			if int(t * 14) != int((t + dt) * 14): Fx.dust(game.world, global_position, 6, 1.4)
			if t <= 0: _bury(false); yaw = atan2(-d.x, -d.z); velocity = Vector3(d.x, 0, d.z).normalized() * 6.5 + Vector3.UP * 6.0; state = "lunge"; hit_done = false; t = 0.75; model.once("attack", 0.75); game.sfx("break", -6); Fx.dust(game.world, global_position, 22, 1.8)
		"lunge":
			var f := Vector3(-sin(yaw), 0, -cos(yaw))
			if kind == "thornguard":  # a wide club swing or a slam, slow enough to dodge
				if t < 0.62 and t > 0.46: want = f * 5.0
				if not hit_done and t < 0.48:
					hit_done = true; var c := global_position + f * 1.9; game.shake(0.25); game.sfx("thud", -2); Fx.dust(game.world, c, 10, 1.3); if act == "attack": Fx.ring(game.world, c + Vector3.UP * 0.15, Color(1, 0.85, 0.6, 0.8), 2.6)
					if active and Vector2(pl.global_position.x - c.x, pl.global_position.z - c.z).length() < 2.0 and absf(d.y) < 1.8: pl.hurt(2, global_position)
				if t <= 0: state = "rest"; t = 1.0
			else:
				if (t < 0.42 and t > 0.25) or kind == "dustscale" and t > 0.2: want = f * 6.0
				if not hit_done and t < (0.36 if kind != "dustscale" else 0.7) and active and dist < 1.6 and absf(d.y) < 1.6: hit_done = true; pl.hurt(2 if kind == "stillstone" or charged() else 1, global_position)
				if t <= 0: state = "rest"; t = 0.7 if kind != "dustscale" else 2.2
		"rest", "hurt":
			if t <= 0: state = "chase"
		"dazed":
			daze_t -= dt; stars.position = Vector3(sin(daze_t * 5) * 0.25, 1.65 if kind != "thornguard" else 2.9, cos(daze_t * 5) * 0.25)
			if daze_t <= 0: wake()
	if want.length() > 0.1 and state != "lunge": yaw = lerp_angle(yaw, atan2(-want.x, -want.z), 1 - exp(-8 * dt))
	elif state == "lunge" and t > 0.45: yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-8 * dt))
	var hv := Vector3(velocity.x, 0, velocity.z).move_toward(want, (10.0 if state in ["hurt", "dazed"] else 28.0) * dt); var up := velocity.y - 28 * dt
	if flies and state != "dazed":
		bob += dt; var high := 0.55 if state == "lunge" and t < 0.5 else (1.7 if state != "idle" else 2.4); var gy := game.world.height(global_position.x, global_position.z); if pl and dist < 12 and state != "idle": gy = maxf(gy, pl.global_position.y)
		up = clampf((gy + high + sin(bob * 2.3) * 0.25 - global_position.y) * 5.0, -7.0, 7.0)
	velocity = Vector3(hv.x, up, hv.z); move_and_slide()
	if global_position.y < -0.3: global_position = home + Vector3.UP
	model.rotation = Vector3(0, yaw, sin(daze_t * 6) * 0.16 if state == "dazed" else 0.0)
	model.look(pl.global_position + Vector3.UP * 0.9 if pl and dist < 12 and state != "dazed" else Vector3.INF, dt)
	if state == "dazed" and model.has_clip("stun"): model.loop("stun")
	elif flies and state == "dazed": model.loop("hurt")
	elif flies: model.loop("run", 1.0 + hv.length() * 0.06)
	elif hv.length() > 0.3: model.move(hv.length(), Vector2(0, 1), 3.4)
	else: model.loop("idle" if kind != "stillstone" or state != "idle" else "stand", 0.6 if state == "dazed" else 1.0)

func wake() -> void: state = "chase"; stars.emitting = false; hp = maxi(hp, 3)

func damage(n: int, dir: Vector3, src: String) -> void:
	if buried or state in ["dead", "held"] or (state == "hurt" and t > 0.2 and src == "charge") or (state == "dazed" and daze_t > 5.4 and not game.caught.has(kind)): return
	if charged() and not Elements.has(src, ["stone", "storm"]):  # whoever touches it now gets the charge
		var who: Node3D = game.player if game.player.form == src and Mix.base(src) not in Forms.SHOOTS else game.companion(src)
		if who and who.global_position.distance_to(global_position) < 4.0 + 2.0 * float(who == game.player and game.player.size() > 2) and (who == game.player or Companion.gear(src)[1] < 5):
			Fx.zap(game.world, centre(), who.global_position + Vector3.UP * 0.8, 0.09); game.sfx("blast", -4); bob = 3.0; who.hurt(1, global_position); if not game.flags.has("volt_hint"): game.flags.volt_hint = true; game.hud.say("The Voltick is charged! Wait until it stops shining, use bolts, or hit it with stone.")
			return
	if blocking() and dir.length() > 0.5 and dir.dot(Vector3(-sin(yaw), 0, -cos(yaw))) < -0.35:  # the shield takes it
		var crush: bool = src in ["bomb", "charge"] or Elements.of(src) == "prism" or n >= 8; guard = 0 if crush else guard - 1; velocity = dir * 3.0; game.guarded(self); if guard > 0: return
		state = "hurt"; t = 1.6; model.once("hurt", 0.6); return
	n = resolve(n, src)
	if n == 0: velocity = dir * 2.0; return
	# the first of each kind always reels before it falls, so there is a chance to catch it
	if hp > 2 and hp - n < 1 and not game.caught.has(kind): hp = 1
	else: hp -= n
	model.once("hurt", 0.35); create_tween().tween_method(model.flash, 1.3, 0.0, 0.2); game.sfx("hit"); game.hitstop(0.05)
	Fx.burst(game.world, global_position + Vector3.UP * 0.8, {"n": 16, "c": Color(2.0, 1.6, 0.7), "c2": Color(0.9, 0.2, 0.4), "v": 7.0, "size": 0.2, "life": 0.35})
	velocity = (dir * (10.0 if src in ["stonehorn", "charge"] or n >= 8 else 5.0) + Vector3.UP * 4) * (0.45 if kind == "thornguard" else (0.35 if kind == "stillstone" else 1.0))
	if hp <= 0: die(); return
	if state == "dazed": return
	if buried: _bury(false)
	if hp <= (4 if kind in ["thornguard", "stillstone"] else 2): state = "dazed"; daze_t = 6.0; stars.emitting = true; game.dazed(self); return
	state = "hurt"; t = 0.4 if kind != "thornguard" else 0.25

func die() -> void:
	state = "dead"; collision_layer = 0; stars.emitting = false; game.sfx("enemydie"); game.enemy_down(self)
	Fx.sparkle(game.world, global_position + Vector3.UP * 0.7, Elements.color(kind) if kind != "thornling" else Color(0.9, 0.3, 0.6), 40); Fx.dust(game.world, global_position, 12, 1.2)
	var tw := create_tween(); if model.has_clip("death"): model.once("death", 0.5); tw.tween_interval(0.42)
	tw.tween_property(model, "scale", Vector3(1.5, 0.1, 1.5) * size, 0.18); tw.tween_property(model, "scale", Vector3.ONE * 0.01, 0.12); tw.tween_callback(queue_free)
