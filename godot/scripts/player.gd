class_name Player
extends CharacterBody3D
## Fenna and the creatures she becomes.

signal said(text: String)
var game: Game
var form := "fenna"
var model: CharModel
var models := {}
var shape := CapsuleShape3D.new()
var col := CollisionShape3D.new()
var yaw := 0.0
var hp := 8
var max_hp := 8
var energy := 1.0
var invuln := 0.0
var atk_t := 0.0
var atk_hit := false
var charge_t := 0.0
var flame_t := 0.0
var dodge_t := 0.0
var climbing := false
var swimming := false
var diving := false
var gliding := false
var air_t := 0.0
var step_acc := 0.0
var safe := Vector3.ZERO
var flame_fx: GPUParticles3D
var flame_light: OmniLight3D
var bot := {}  # tests drive the player through this: move (Vector3, world), jump, hold, attack, special, dodge, down
var _was_floor := true
var _vy := 0.0
var speed_now := 0.0

func S() -> Dictionary: return Forms.S[form]
func forward() -> Vector3: return Vector3(-sin(yaw), 0, -cos(yaw))

func setup(g: Game) -> void:
	game = g; collision_layer = 2; collision_mask = GladeWorld.SOLID | GladeWorld.BLOCK
	floor_max_angle = deg_to_rad(50); floor_snap_length = 0.45; col.shape = shape; add_child(col)
	flame_fx = Fx.particles({"n": 90, "once": false, "life": 0.5, "c": Color(2.6, 1.7, 0.6), "c2": Color(1.6, 0.35, 0.05), "v": 13.0, "dir": Vector3(0, 0, -1), "spread": 9.0, "g": Vector3(0, 3, 0), "size": 0.75, "r": 0.06, "damp": 9.0, "end": 1.6}); flame_fx.emitting = false; flame_fx.local_coords = false; add_child(flame_fx)
	flame_light = OmniLight3D.new(); flame_light.light_color = Color(1, 0.55, 0.2); flame_light.omni_range = 8; flame_light.light_energy = 0; add_child(flame_light)
	set_form("fenna", false)

func set_form(id: String, fx := true) -> void:
	if fx and (id == form or charge_t > 0 or climbing): return
	var old := form; form = id
	for k in models: models[k].visible = false
	if not models.has(id):
		var m := CharModel.make(id); m.scale = Vector3.ONE * S().get("scale", 1.0); models[id] = m; add_child(m)
	model = models[id]; model.visible = true; model.anim.play("idle")
	shape.radius = S().r; shape.height = maxf(S().h, S().r * 2.0 + 0.01); col.position.y = shape.height / 2 + 0.02
	flame_t = 0; diving = false; gliding = false; flame_fx.emitting = false; flame_fx.visible = id == "emberclaw"
	if fx:
		game.sfx("transform"); var c: Color = S().color
		Fx.sparkle(game.world, global_position + Vector3.UP * 0.9, c, 60); Fx.ring(game.world, global_position + Vector3.UP * 0.2, c, 3.0); Fx.ring(game.world, global_position + Vector3.UP * 1.1, Color(1, 1, 1, 0.8), 1.7)
		var b: Vector3 = model.scale; model.scale = b * 0.35
		var t := create_tween(); t.tween_property(model, "scale", b * 1.14, 0.16).set_ease(Tween.EASE_OUT); t.tween_property(model, "scale", b, 0.14)
		create_tween().tween_method(model.flash, 1.6, 0.0, 0.35)
		if old == "fenna" or id == "fenna": invuln = maxf(invuln, 0.4)

func intent() -> Dictionary:
	if not bot.is_empty(): return bot
	if game.state != "play": return {"move": Vector3.ZERO}
	var v := Input.get_vector("left", "right", "fwd", "back")
	if game.touch_ui and game.hud.touch.move != Vector2.ZERO: v = game.hud.touch.move
	var b := Basis(Vector3.UP, game.cam_yaw)
	return {"move": b * Vector3(v.x, 0, v.y), "jump": Input.is_action_just_pressed("jump"), "hold": Input.is_action_pressed("jump"), "attack": Input.is_action_just_pressed("attack"),
		"special": Input.is_action_just_pressed("special"), "special_hold": Input.is_action_pressed("special"), "dodge": Input.is_action_just_pressed("dodge"), "down": Input.is_action_pressed("dodge")}

func water_here() -> bool: return absf(global_position.x - 42) < 23 and absf(global_position.z - 10) < 25 and game.world.height(global_position.x, global_position.z) < -0.35

func _physics_process(dt: float) -> void:
	if game == null or game.state == "title" or hp <= 0: return
	var q := intent(); var s := S(); var mv: Vector3 = q.get("move", Vector3.ZERO); mv = mv.limit_length(1.0)
	invuln = maxf(0, invuln - dt); atk_t = maxf(0, atk_t - dt); dodge_t = maxf(0, dodge_t - dt); energy = minf(1, energy + dt * 0.14)
	var p := global_position
	swimming = water_here() and p.y < -0.55 + (0.25 if swimming else 0.0)
	if form == "stonehorn" and swimming: said.emit("Stonehorn is far too heavy to swim!"); hurt(0); respawn(); return
	if climbing: _climb(q, dt); return
	if charge_t > 0: _charge(q, dt); return
	if swimming: _swim(q, mv, dt); return
	diving = false
	var top: float = s.run if mv.length() > 0.55 else s.walk
	if flame_t > 0: top *= 0.35
	if atk_t > 0.12 and is_on_floor(): top *= 0.45 if form != "fenna" else 0.75
	var want := mv.normalized() * top * minf(mv.length() * 1.05, 1.0) if mv.length() > 0.08 else Vector3.ZERO
	if dodge_t > 0: want = forward() * 11.0
	var hv := Vector3(velocity.x, 0, velocity.z); var acc: float = s.acc * (1.0 if is_on_floor() else 0.45) * (2.0 if dodge_t > 0 else 1.0)
	hv = hv.move_toward(want, acc * dt); velocity.x = hv.x; velocity.z = hv.z
	if mv.length() > 0.08 and dodge_t <= 0: yaw = lerp_angle(yaw, atan2(-mv.x, -mv.z), 1.0 - exp(-13.0 * dt))
	gliding = false
	if is_on_floor():
		air_t = 0; safe = p if absf(p.y - game.world.height(p.x, p.z)) < 0.4 and p.y > 0.2 else safe
	else:
		air_t += dt; velocity.y -= s.grav * dt
		if velocity.y > 0 and not q.get("hold", false) and bot.is_empty(): velocity.y -= s.grav * dt * 0.9
		if s.glide and q.get("hold", false) and velocity.y < -1.8 and air_t > 0.25: velocity.y = move_toward(velocity.y, -1.8, 75 * dt); gliding = true
	velocity.y = maxf(velocity.y, -26)
	if q.get("jump", false) and air_t < 0.12 and dodge_t <= 0:
		velocity.y = s.jump; air_t = 1.0; game.sfx("jump"); Fx.dust(game.world, p, 4, 0.5)
	if q.get("dodge", false) and is_on_floor() and dodge_t <= 0 and atk_t <= 0:
		dodge_t = 0.42; invuln = maxf(invuln, 0.38); model.once("dodge", 0.42); game.sfx("dodge"); Fx.dust(game.world, p, 5, 0.6)
		if mv.length() > 0.1: yaw = atan2(-mv.x, -mv.z)
	if q.get("attack", false): _attack()
	_special(q, dt)
	_vy = velocity.y
	move_and_slide()
	if is_on_floor() and not _was_floor and _vy < -5: game.sfx("land"); Fx.dust(game.world, global_position, 8 if form == "stonehorn" else 5, 0.9 if form == "stonehorn" else 0.55); if form == "stonehorn": game.shake(0.18)
	_was_floor = is_on_floor()
	if s.climb and mv.length() > 0.3 and _at_vine(global_position) and mv.normalized().dot(Vector3(0, 0, -1)) > 0.4: climbing = true; velocity = Vector3.ZERO; atk_t = 0; return
	if global_position.y < -8: respawn()
	_melee(dt); _animate(dt)

func _at_vine(p: Vector3) -> bool:
	var v: Array = game.world.d.vine; return absf(p.x - v[0]) < 2.5 and p.z < v[2] + 1.15 and p.z > v[2] - 1.6 and p.y < v[3] - 0.5

func _climb(q: Dictionary, dt: float) -> void:
	var v: Array = game.world.d.vine; var mv: Vector3 = q.get("move", Vector3.ZERO); var p := global_position
	p.y += -mv.z * 3.1 * dt; p.x = clampf(p.x + mv.x * 2.2 * dt, v[0] - 2.3, v[0] + 2.3); var k := clampf((p.y - v[1]) / (v[3] - v[1]), 0, 1)
	p.z = lerpf(v[2] + 0.75, v[2] - 0.70, k); yaw = lerp_angle(yaw, 0.0, 0.2); global_position = p; velocity = Vector3.ZERO
	model.loop("climb", clampf(mv.length() * 1.4, 0.0, 1.4)); model.rotation = Vector3(-0.2, yaw, 0)
	if p.y > v[3] - 0.15: climbing = false; global_position = Vector3(p.x, v[3] + 0.35, v[2] - 1.9); velocity = Vector3(0, 2, -3); air_t = 1; game.sfx("jump")
	elif q.get("jump", false): climbing = false; velocity = Vector3(0, 6, 6); air_t = 1; yaw = PI; global_position.z += 0.6
	elif p.y < game.world.height(p.x, p.z + 0.4) + 0.05 and mv.z > 0.2: climbing = false; global_position.z += 0.7

func _swim(q: Dictionary, mv: Vector3, dt: float) -> void:
	var fast := form == "tidefin"; var top := 9.5 if fast else 4.2; var p := global_position; flame_t = 0
	if not _was_wet: _was_wet = true; game.sfx("splash"); _splash()
	var hv := Vector3(velocity.x, 0, velocity.z).move_toward(mv * top, (26.0 if fast else 14.0) * dt)
	if mv.length() > 0.08: yaw = lerp_angle(yaw, atan2(-mv.x, -mv.z), 1 - exp(-8 * dt))
	var floor_y := game.world.height(p.x, p.z) + 0.25; var surf := -0.62 if not fast else -0.42
	var vy := 0.0
	if fast:
		if q.get("special", false): diving = not diving; game.sfx("splash"); _splash()
		if not diving: vy = (surf - p.y) * 7.0
		elif q.get("hold", false): vy = 5.0
		else: vy = -6.0 if p.y > -2.1 else -1.0
	else: vy = (surf - p.y) * 6.0
	velocity = Vector3(hv.x, clampf(vy, -7, 7), hv.z)
	if p.y < floor_y and velocity.y < 0: velocity.y = (floor_y - p.y) * 6
	if q.get("jump", false) and not diving: velocity.y = 9.0 if fast else 7.5; global_position.y += 0.35; swimming = false; _was_wet = false; game.sfx("splash"); _splash()
	if q.get("attack", false): _attack()
	move_and_slide(); air_t = 0.0
	speed_now = hv.length(); model.loop("swim", 0.6 + speed_now * (0.09 if fast else 0.2)); model.rotation = Vector3(-0.45 if diving and p.y > -1.6 else 0.0, yaw, 0)

var _was_wet := false
func _splash() -> void: Fx.burst(game.world, Vector3(global_position.x, 0.05, global_position.z), {"n": 26, "c": Color(0.85, 0.97, 1, 0.8), "add": false, "v": 6.0, "dir": Vector3.UP, "spread": 40.0, "g": Vector3(0, -12, 0), "size": 0.2, "life": 0.7, "r": 0.4}); Fx.ring(game.world, Vector3(global_position.x, 0.05, global_position.z), Color(0.7, 0.95, 1, 0.5), 2.2)

func _attack() -> void:
	if atk_t > 0.08 or flame_t > 0 or dodge_t > 0: return
	atk_hit = false; var e := game.nearest_enemy(global_position, 13.0 if form in ["fenna", "tidefin"] else 4.0, forward())
	var tgt: Vector3 = e.global_position if e else Vector3.INF
	if e == null and form in ["fenna", "tidefin"]: tgt = game.nearest_cage(global_position, 12.0, forward())
	if tgt != Vector3.INF: var dv := tgt - global_position; yaw = atan2(-dv.x, -dv.z)
	match form:
		"fenna", "tidefin":
			atk_t = 0.34; model.once("attack", 0.36); game.sfx("bolt" if form == "fenna" else "spit")
			get_tree().create_timer(0.10).timeout.connect(func() -> void: game.shoot(global_position + Vector3.UP * (1.15 if form == "fenna" else 0.75) + forward() * 0.6, forward(), form, tgt))
		"stonehorn": atk_t = 0.6; model.once("attack", 0.6); game.sfx("charge")
		"emberclaw": atk_t = 0.34; model.once("attack", 0.36); game.sfx("dodge"); velocity += forward() * 4.0

func _melee(_dt: float) -> void:
	if atk_hit or atk_t <= 0 or form not in ["stonehorn", "emberclaw"]: return
	if atk_t < (0.32 if form == "stonehorn" else 0.2):
		atk_hit = true; var reach := 2.7 if form == "stonehorn" else 1.9; var c := global_position + forward() * reach * 0.6 + Vector3.UP * 0.7
		Fx.burst(game.world, c, {"n": 10, "c": S().color * 1.6, "v": 4.0, "size": 0.25, "life": 0.25})
		game.strike(c, reach * 0.75, 3 if form == "stonehorn" else 2, forward(), form)

func _special(q: Dictionary, dt: float) -> void:
	if form == "stonehorn" and q.get("special", false) and is_on_floor() and energy > 0.25: charge_t = 1.35; energy -= 0.25; game.sfx("charge"); return
	if form == "emberclaw" and q.get("special_hold", q.get("special", false)) and energy > 0.02:
		if flame_t <= 0: model.once("special", 0.7)
		flame_t = 0.15; energy -= dt * 0.42
		game.sfx_loop("flame", 0.16)
	flame_t = maxf(0, flame_t - dt); var on := flame_t > 0
	flame_fx.emitting = on; var f := forward(); flame_fx.position = f * 0.9 + Vector3.UP * 1.0; flame_fx.rotation.y = yaw; flame_light.position = f * 2.6 + Vector3.UP; flame_light.light_energy = lerpf(flame_light.light_energy, (3.0 + randf()) if on else 0.0, 0.3)
	if on: game.burn(global_position + f * 2.4 + Vector3.UP * 0.8, 2.3, f, dt)

func _charge(q: Dictionary, dt: float) -> void:
	charge_t -= dt; var mv: Vector3 = q.get("move", Vector3.ZERO)
	if mv.length() > 0.2: yaw = lerp_angle(yaw, atan2(-mv.x, -mv.z), 1 - exp(-2.2 * dt))
	var f := forward(); velocity = Vector3(f.x * 15.5, velocity.y - 34 * dt, f.z * 15.5); move_and_slide(); invuln = maxf(invuln, 0.1)
	model.loop("charge", 1.5); model.rotation = Vector3(0, yaw, 0); step_acc += dt
	if step_acc > 0.09: step_acc = 0; Fx.dust(game.world, global_position - f * 0.6, 5, 1.1)
	game.strike(global_position + f * 1.5 + Vector3.UP, 1.5, 3, f, "charge")
	for i in get_slide_collision_count():
		var c := get_slide_collision(i); var o := c.get_collider()
		if o is Node and o.has_meta("kind") and o.get_meta("kind") == "cracked": game.wall_broken(); charge_t = 0; velocity = -f * 4 + Vector3.UP * 4; return
		if c.get_normal().y < 0.4 and c.get_normal().dot(f) < -0.6: charge_t = 0; velocity = -f * 5 + Vector3.UP * 5; game.shake(0.35); game.sfx("break"); Fx.dust(game.world, c.get_position(), 12, 1.3); return
	if q.get("jump", false): charge_t = 0

func _animate(dt: float) -> void:
	_was_wet = false; var hv := Vector2(velocity.x, velocity.z).length(); speed_now = hv; var s := S()
	if not is_on_floor() and air_t > 0.1: model.loop("glide" if gliding else ("jump" if velocity.y > 0 else "fall"))
	elif hv > s.walk * 1.12: model.loop("run", hv / s.stride)
	elif hv > 0.35: model.loop("walk", hv / (s.stride * 0.42))
	else: model.loop("idle")
	var lean := clampf(angle_difference(model.rotation.y, yaw) * 1.4, -0.28, 0.28) if hv > 4 else 0.0
	model.rotation = Vector3(0, yaw, lerpf(model.rotation.z, lean, 0.15))
	if is_on_floor() and hv > 1.0:
		step_acc += hv * dt
		if step_acc > s.stride * 0.42: step_acc = 0; game.sfx("stepheavy" if form == "stonehorn" else "step", -10); if hv > s.walk * 1.2: Fx.dust(game.world, global_position, 2, 0.45 if form != "stonehorn" else 0.9)
	model.visible = invuln <= 0.0 or hurt_t <= 0.0 or fmod(invuln, 0.16) > 0.07; hurt_t = maxf(0, hurt_t - dt)

var hurt_t := 0.0
func hurt(n: int, from := Vector3.INF) -> void:
	if n > 0 and invuln > 0: return
	hp -= n
	if n == 0: return
	invuln = 1.2; hurt_t = 1.2; model.once("hurt", 0.4); game.sfx("hurt"); game.shake(0.25); create_tween().tween_method(model.flash, 0.9, 0.0, 0.25)
	if from != Vector3.INF: var d := global_position - from; d.y = 0; velocity = d.normalized() * 7 + Vector3.UP * 5
	if hp <= 0: game.fainted()

func respawn() -> void: global_position = safe + Vector3.UP * 0.6; velocity = Vector3.ZERO; swimming = false; charge_t = 0; reset_physics_interpolation()
