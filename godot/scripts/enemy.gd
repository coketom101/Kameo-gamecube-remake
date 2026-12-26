class_name Thornling
extends CharacterBody3D
## A blighted seed-bulb: potters about, then chases and lunges.

var game: Game
var model: CharModel
var home: Vector3
var hp := 6
var yaw := 0.0
var state := "idle"
var t := 0.0
var goal: Vector3
var hit_done := false
var burn := 0.0

func setup(g: Game, p: Vector3) -> void:
	game = g; home = p; goal = p; position = p + Vector3.UP * 0.3; collision_layer = 4; collision_mask = GladeWorld.SOLID | GladeWorld.BLOCK | 4
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 0.42; s.height = 1.2; c.shape = s; c.position.y = 0.62; add_child(c)
	model = CharModel.make("bramble"); model.scale = Vector3.ONE * 1.12; add_child(model); floor_max_angle = deg_to_rad(50); t = randf() * 2

func _physics_process(dt: float) -> void:
	if state == "dead": return
	var pl := game.player; var d := pl.global_position - global_position; var dist := Vector2(d.x, d.z).length(); t -= dt; burn = maxf(0, burn - dt)
	var want := Vector3.ZERO; var active := game.state == "play" and pl.hp > 0
	match state:
		"idle":
			if t <= 0: goal = home + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4)); t = randf_range(2, 5)
			var g := goal - global_position; g.y = 0
			if g.length() > 0.5: want = g.normalized() * 1.5
			if active and dist < 9.5 and absf(d.y) < 3 and not pl.diving: state = "chase"; game.sfx("roar", -14)
		"chase":
			want = Vector3(d.x, 0, d.z).normalized() * 3.7
			if dist < 1.75: state = "lunge"; t = 0.75; hit_done = false; model.once("attack", 0.75)
			elif dist > 16 or absf(d.y) > 5: state = "idle"
		"lunge":
			var f := Vector3(-sin(yaw), 0, -cos(yaw))
			if t < 0.42 and t > 0.25: want = f * 6.0
			if not hit_done and t < 0.36 and active and dist < 1.6 and absf(d.y) < 1.6: hit_done = true; pl.hurt(1, global_position)
			if t <= 0: state = "rest"; t = 0.7
		"rest", "hurt":
			if t <= 0: state = "chase"
	if want.length() > 0.1 and state != "lunge": yaw = lerp_angle(yaw, atan2(-want.x, -want.z), 1 - exp(-8 * dt))
	elif state == "lunge" and t > 0.45: yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-8 * dt))
	var hv := Vector3(velocity.x, 0, velocity.z).move_toward(want, (10.0 if state == "hurt" else 28.0) * dt); velocity = Vector3(hv.x, velocity.y - 28 * dt, hv.z); move_and_slide()
	if global_position.y < -0.3: global_position = home + Vector3.UP
	model.rotation.y = yaw
	if hv.length() > 2.4: model.loop("run", hv.length() / 3.4)
	elif hv.length() > 0.3: model.loop("walk", hv.length() / 1.4)
	else: model.loop("idle")

func damage(n: int, dir: Vector3, kind: String) -> void:
	if state == "dead" or (state == "hurt" and t > 0.2 and kind == "charge"): return
	hp -= n * (2 if kind == "emberclaw" or kind == "fire" else 1)
	model.once("hurt", 0.35); create_tween().tween_method(model.flash, 1.3, 0.0, 0.2); game.sfx("hit"); game.hitstop(0.05)
	Fx.burst(game.world, global_position + Vector3.UP * 0.8, {"n": 16, "c": Color(2.0, 1.6, 0.7), "c2": Color(0.9, 0.2, 0.4), "v": 7.0, "size": 0.2, "life": 0.35})
	state = "hurt"; t = 0.4; velocity = dir * (10.0 if kind in ["stonehorn", "charge"] else 5.0) + Vector3.UP * 4
	if hp <= 0:
		state = "dead"; collision_layer = 0; game.sfx("enemydie"); game.enemy_down(self)
		Fx.sparkle(game.world, global_position + Vector3.UP * 0.7, Color(0.9, 0.3, 0.6), 40); Fx.dust(game.world, global_position, 12, 1.2)
		var tw := create_tween(); tw.tween_property(model, "scale", Vector3(1.5, 0.1, 1.5), 0.18); tw.tween_property(model, "scale", Vector3.ONE * 0.01, 0.12); tw.tween_callback(queue_free)
