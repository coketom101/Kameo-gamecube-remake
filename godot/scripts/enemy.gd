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

func setup(g: Game, p: Vector3, k := "thornling") -> void:
	game = g; kind = k; hp = Elements.FOES[k].hp; home = p; goal = p; position = p + Vector3.UP * 0.3; collision_layer = 4; collision_mask = GladeWorld.SOLID | GladeWorld.BLOCK | 4
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 0.42; s.height = 1.2; c.shape = s; c.position.y = 0.62; add_child(c)
	model = CharModel.make(Elements.FOES[k].model); model.scale = Vector3.ONE * (1.25 if k == "boulderling" else 1.12); add_child(model); floor_max_angle = deg_to_rad(50); t = randf() * 2
	for m: GeometryInstance3D in model.find_children("*", "GeometryInstance3D", true, false): m.visibility_range_end = 55.0
	stars = Fx.particles({"n": 14, "once": false, "life": 0.8, "c": Color(2.0, 1.7, 0.6), "v": 0.8, "g": Vector3.ZERO, "size": 0.22, "r": 0.45}); stars.position.y = 1.65; stars.emitting = false; add_child(stars)

func catchable() -> bool: return state == "dazed"

## Goes for whoever is nearest: Fenna or a companion.
func quarry() -> Node3D:
	var pl := game.player; var best: Node3D = pl if pl.hp > 0 and not pl.diving else null; var bd := global_position.distance_to(pl.global_position) if best else 1e9
	for c in game.out:
		if is_instance_valid(c) and c.global_position.distance_to(global_position) < bd * 0.8: best = c; bd = c.global_position.distance_to(global_position)
	return best

func _physics_process(dt: float) -> void:
	if state == "dead" or state == "held": return
	var pl := quarry(); var d := (pl.global_position - global_position) if pl else Vector3(99, 0, 0); var dist := Vector2(d.x, d.z).length(); t -= dt; burn = maxf(0, burn - dt); open_t = maxf(0, open_t - dt)
	var want := Vector3.ZERO; var active := game.state == "play" and pl != null; var top: float = Elements.FOES[kind].speed
	match state:
		"idle":
			if t <= 0: goal = home + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4)); t = randf_range(2, 5)
			var g := goal - global_position; g.y = 0
			if g.length() > 0.5: want = g.normalized() * 1.5
			if active and dist < 9.5 and absf(d.y) < 3: state = "chase"; game.sfx("roar", -14)
		"chase":
			want = Vector3(d.x, 0, d.z).normalized() * top if game.state == "play" else Vector3.ZERO
			if dist < 1.75 and active: state = "lunge"; t = 0.75; hit_done = false; model.once("attack", 0.75)
			elif dist > 16 or absf(d.y) > 5: state = "idle"
		"lunge":
			var f := Vector3(-sin(yaw), 0, -cos(yaw))
			if t < 0.42 and t > 0.25: want = f * 6.0
			if not hit_done and t < 0.36 and active and dist < 1.6 and absf(d.y) < 1.6: hit_done = true; pl.hurt(1, global_position)
			if t <= 0: state = "rest"; t = 0.7
		"rest", "hurt":
			if t <= 0: state = "chase"
		"dazed":
			daze_t -= dt; stars.position = Vector3(sin(daze_t * 5) * 0.25, 1.65, cos(daze_t * 5) * 0.25)
			if daze_t <= 0: wake()
	if want.length() > 0.1 and state != "lunge": yaw = lerp_angle(yaw, atan2(-want.x, -want.z), 1 - exp(-8 * dt))
	elif state == "lunge" and t > 0.45: yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-8 * dt))
	var hv := Vector3(velocity.x, 0, velocity.z).move_toward(want, (10.0 if state in ["hurt", "dazed"] else 28.0) * dt); velocity = Vector3(hv.x, velocity.y - 28 * dt, hv.z); move_and_slide()
	if global_position.y < -0.3: global_position = home + Vector3.UP
	model.rotation = Vector3(0, yaw, sin(daze_t * 6) * 0.16 if state == "dazed" else 0.0)
	if hv.length() > 2.4: model.loop("run", hv.length() / 3.4)
	elif hv.length() > 0.3: model.loop("walk", hv.length() / 1.4)
	else: model.loop("idle", 0.6 if state == "dazed" else 1.0)

func wake() -> void: state = "chase"; stars.emitting = false; hp = maxi(hp, 3)

func damage(n: int, dir: Vector3, src: String) -> void:
	if state in ["dead", "held"] or (state == "hurt" and t > 0.2 and src == "charge"): return
	n = resolve(n, src)
	if n == 0: velocity = dir * 2.0; return
	# the first of each kind always reels before it falls, so there is a chance to catch it
	if hp > 2 and hp - n < 1 and not game.caught.has(kind): hp = 1
	else: hp -= n
	model.once("hurt", 0.35); create_tween().tween_method(model.flash, 1.3, 0.0, 0.2); game.sfx("hit"); game.hitstop(0.05)
	Fx.burst(game.world, global_position + Vector3.UP * 0.8, {"n": 16, "c": Color(2.0, 1.6, 0.7), "c2": Color(0.9, 0.2, 0.4), "v": 7.0, "size": 0.2, "life": 0.35})
	velocity = dir * (10.0 if src in ["stonehorn", "charge"] else 5.0) + Vector3.UP * 4
	if hp <= 0: die(); return
	if state == "dazed": return
	if hp <= 2: state = "dazed"; daze_t = 6.0; stars.emitting = true; game.dazed(self); return
	state = "hurt"; t = 0.4

func die() -> void:
	state = "dead"; collision_layer = 0; stars.emitting = false; game.sfx("enemydie"); game.enemy_down(self)
	Fx.sparkle(game.world, global_position + Vector3.UP * 0.7, Elements.color(kind) if kind != "thornling" else Color(0.9, 0.3, 0.6), 40); Fx.dust(game.world, global_position, 12, 1.2)
	var tw := create_tween(); tw.tween_property(model, "scale", Vector3(1.5, 0.1, 1.5), 0.18); tw.tween_property(model, "scale", Vector3.ONE * 0.01, 0.12); tw.tween_callback(queue_free)
