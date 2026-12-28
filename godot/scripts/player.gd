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
var leap := Vector3.ZERO  # carries a creature to the glow it jumps at
var beats := 0  # wing beats since the ground
var wall_n := Vector3.ZERO  # Clingtail is on a cliff while this is set
var lamp: OmniLight3D
var burrow := 0.0  # seconds left under the ground
var mound: Node3D
var roll := 0.0
var frost_fx: GPUParticles3D
var night_lamp: OmniLight3D  # what she can see by in the dark
var zip := {}  # Stormtail on its way to a rod: from, to, t, rod
var rush := 0.0  # Emberclaw's Fire Dash
var combo := 0
var combo_t := 0.0
var pow_t := 0.0
var ult_t := 0.0
var stomp := 0.0
var still_t := 0.0
var air_lean := 0.0
func size() -> float: return Elements.SIZE[game.stage(form)]
func plus() -> int: return game.level(form) / 3
## Plays a clip from start to finish if this form has it.
func act(clip: String, secs: float) -> void: if model.has_clip(clip): model.once(clip, secs); still_t = 0

## The body it has: a fusion moves and fights like the one that leads it.
var kind := "fenna"
func S() -> Dictionary: return Forms.s(form)
func forward() -> Vector3: return Vector3(-sin(yaw), 0, -cos(yaw))

func setup(g: Game) -> void:
	game = g; collision_layer = 2; collision_mask = GladeWorld.SOLID | GladeWorld.BLOCK
	floor_max_angle = deg_to_rad(50); floor_snap_length = 0.45; col.shape = shape; add_child(col)
	flame_fx = Fx.particles({"n": 90, "once": false, "life": 0.5, "c": Color(2.6, 1.7, 0.6), "c2": Color(1.6, 0.35, 0.05), "v": 13.0, "dir": Vector3(0, 0, -1), "spread": 9.0, "g": Vector3(0, 3, 0), "size": 0.75, "r": 0.06, "damp": 9.0, "end": 1.6}); flame_fx.emitting = false; flame_fx.local_coords = false; add_child(flame_fx)
	frost_fx = Fx.particles({"n": 80, "once": false, "life": 0.55, "c": Color(1.5, 2.1, 2.5), "c2": Color(0.55, 0.85, 1.2), "v": 12.0, "dir": Vector3(0, 0, -1), "spread": 10.0, "g": Vector3(0, -1, 0), "size": 0.8, "r": 0.06, "damp": 8.0, "end": 1.7}); frost_fx.emitting = false; frost_fx.local_coords = false; add_child(frost_fx)
	night_lamp = OmniLight3D.new(); night_lamp.light_color = Color(1.0, 0.86, 0.62); night_lamp.light_energy = 0; night_lamp.omni_attenuation = 1.2; night_lamp.position.y = 2.1; add_child(night_lamp)
	flame_light = OmniLight3D.new(); flame_light.light_color = Color(1, 0.55, 0.2); flame_light.omni_range = 8; flame_light.light_energy = 0; add_child(flame_light)
	lamp = OmniLight3D.new(); lamp.light_color = Color(1, 0.9, 0.6); lamp.omni_range = 12; lamp.light_energy = 0; lamp.position.y = 1.2; add_child(lamp)
	set_form("fenna", false)

func set_form(id: String, fx := true) -> void:
	zip = {}
	if fx and (id == form or charge_t > 0 or climbing or burrow > 0): return
	var old := form; form = id; kind = Mix.base(id)
	for k: String in models.keys(): models[k].visible = false; if Mix.is_mix(k) and k != id: models[k].queue_free(); models.erase(k)
	if not models.has(id):
		var st := game.stage(id); var m := CharModel.make(id, st); m.scale = Vector3.ONE * S().get("scale", 1.0) * Elements.SIZE[st]; models[id] = m; add_child(m)
	model = models[id]; model.visible = true; model.anim.play("idle")
	var fat := minf(size(), 1.4); shape.radius = minf(S().r * fat, 0.95); shape.height = maxf(S().h * fat, shape.radius * 2.0 + 0.01); col.position.y = shape.height / 2 + 0.02
	wall_n = Vector3.ZERO; lamp.light_energy = 2.6 if Forms.can(id, "light") else 0.0; flame_t = 0; diving = false; gliding = false; flame_fx.emitting = false; flame_fx.visible = kind in ["emberclaw", "blazecrest"]; frost_fx.emitting = false; frost_fx.visible = Forms.can(id, "frost"); burrow = 0; col.disabled = false
	if fx:
		game.sfx("transform"); var c: Color = S().color
		Fx.sparkle(game.world, global_position + Vector3.UP * 0.9, c, 60); Fx.ring(game.world, global_position + Vector3.UP * 0.2, c, 3.0); Fx.ring(game.world, global_position + Vector3.UP * 1.1, Color(1, 1, 1, 0.8), 1.7)
		var b: Vector3 = model.scale; model.scale = b * 0.35
		var t := create_tween(); t.tween_property(model, "scale", b * 1.14, 0.16).set_ease(Tween.EASE_OUT); t.tween_property(model, "scale", b, 0.14)
		create_tween().tween_method(model.flash, 1.6, 0.0, 0.35); act("roar" if id != "fenna" else "land", 0.7 if id != "fenna" else 0.3); if size() > 1.8: game.shake(0.35); game.sfx("roar", 0); Fx.dust(game.world, global_position, 26, 2.4)
		if old == "fenna" or id == "fenna": invuln = maxf(invuln, 0.4)
		if id != "fenna": game.feed_trail(self, id)

## Swaps the model after the creature has evolved.
func remodel() -> void:
	models[form].queue_free(); models.erase(form); var f := form; form = ""; model = null; set_form(f, false); invuln = maxf(invuln, 1.0); create_tween().tween_method(model.flash, 2.2, 0.0, 0.8)

func intent() -> Dictionary:
	if game.state == "scene": return {"move": Vector3.ZERO}
	if not bot.is_empty(): return bot
	if game.state != "play": return {"move": Vector3.ZERO}
	var v := Input.get_vector("left", "right", "fwd", "back")
	if game.touch_ui and game.hud.touch.move != Vector2.ZERO: v = game.hud.touch.move
	var b := Basis(Vector3.UP, game.cam_yaw)
	return {"move": b * Vector3(v.x, 0, v.y), "jump": Input.is_action_just_pressed("jump"), "hold": Input.is_action_pressed("jump"), "attack": Input.is_action_just_pressed("attack"),
		"special": Input.is_action_just_pressed("special"), "special_hold": Input.is_action_pressed("special"), "power": Input.is_action_just_pressed("power"), "ultra": Input.is_action_just_pressed("ultra"), "swap": Input.is_action_just_pressed("swap"), "dodge": Input.is_action_just_pressed("dodge"), "down": Input.is_action_pressed("dodge")}

func water_here() -> bool: return game.world.wet(global_position)

func _physics_process(dt: float) -> void:
	if game == null or game.state == "title" or hp <= 0: return
	var q := intent(); var s := S(); var mv: Vector3 = q.get("move", Vector3.ZERO); mv = mv.limit_length(1.0)
	invuln = maxf(0, invuln - dt); atk_t = maxf(0, atk_t - dt); dodge_t = maxf(0, dodge_t - dt); energy = minf(1, energy + dt * (0.14 + 0.07 * game.stage(form)) * (1.4 if game.flags.has("q_garden_done") else 1.0))
	_ward(dt); var p := global_position
	swimming = water_here() and p.y < -0.55 + (0.25 if swimming else 0.0)
	if kind in Forms.HEAVY and swimming and not Forms.can(form, "swim"): said.emit("%s is far too heavy to swim!" % s.title); hurt(0); respawn(); return
	if climbing: _climb(q, dt); return
	if wall_n != Vector3.ZERO: _cling(q, mv, dt); return
	if charge_t > 0: _charge(q, dt); return
	if burrow > 0: _burrow(q, mv, dt); return
	if not zip.is_empty(): _zip(dt); return
	if swimming: _swim(q, mv, dt); return
	diving = false
	var top: float = s.run if mv.length() > 0.55 else s.walk
	if flame_t > 0: top *= 0.35 if not Forms.can(form, "frost") else 0.55
	if atk_t > 0.12 and is_on_floor(): top *= 0.45 if form != "fenna" else 0.75
	var want := mv.normalized() * top * minf(mv.length() * 1.05, 1.0) if mv.length() > 0.08 else Vector3.ZERO
	if leap != Vector3.ZERO:
		want = leap; if is_on_floor() and velocity.y <= 0: leap = Vector3.ZERO
	if dodge_t > 0: want = dodge_way * 11.0
	if rush > 0:
		rush -= dt; want = forward() * 24.0; model.loop("run", 2.4)
		if Forms.can(form, "rods") and int(rush * 30) != int((rush + dt) * 30): Fx.zap(game.world, p + Vector3.UP * 0.6 - forward(), p + Vector3(randf_range(-1, 1), randf_range(0.1, 1.4), randf_range(-1, 1)), 0.05); game.strike(p + forward() * 0.8 + Vector3.UP * 0.6, 1.5, 3 + plus(), forward(), form)
	var hv := Vector3(velocity.x, 0, velocity.z); var acc: float = s.acc * (1.0 if is_on_floor() else 0.45) * (2.0 if dodge_t > 0 else (6.0 if rush > 0 else 1.0))
	hv = hv.move_toward(want, acc * dt); velocity.x = hv.x; velocity.z = hv.z
	if game.lock and is_instance_valid(game.lock) and kind in Forms.SHOOTS and dodge_t <= 0: var ld := game.lock.centre() - p; yaw = lerp_angle(yaw, atan2(-ld.x, -ld.z), 1.0 - exp(-12.0 * dt))
	elif mv.length() > 0.08 and dodge_t <= 0: yaw = lerp_angle(yaw, atan2(-mv.x, -mv.z), 1.0 - exp(-13.0 * dt))
	gliding = false
	if is_on_floor():
		air_t = 0; beats = 0; safe = p if absf(p.y - game.world.height(p.x, p.z)) < 0.4 and p.y > 0.2 else safe
	else:
		air_t += dt; velocity.y -= s.grav * dt
		if velocity.y > 0 and not q.get("hold", false) and bot.is_empty(): velocity.y -= s.grav * dt * 0.9
		if s.glide and q.get("hold", false) and velocity.y < -1.8 and air_t > 0.25: velocity.y = move_toward(velocity.y, -1.8, 75 * dt); gliding = true
		if s.glide and q.get("hold", false) and air_t > 0.1 and game.world.lift(p) > 0: velocity.y = move_toward(velocity.y, 8.0, 60 * dt); gliding = true; game.sfx_loop("glide", 0.9)
	velocity.y = maxf(velocity.y, -26)
	if q.get("jump", false) and air_t < 0.12 and dodge_t <= 0:
		velocity.y = s.jump; air_t = 1.0; game.sfx("jump"); Fx.dust(game.world, p, 4, 0.5)
	elif q.get("jump", false) and Forms.can(form, "flap") and not is_on_floor() and beats < 5 + game.stage(form) and energy > 0.1:
		beats += 1; energy -= 0.10; velocity.y = 8.2; model.once("jump", 0.3); game.sfx("glide", -2); if kind == "blazecrest": game.gust(p, 4.0)
		Fx.burst(game.world, p, {"n": 12, "c": Color(0.9, 1.0, 1.2, 0.7), "v": 3.0, "dir": Vector3.DOWN, "spread": 50.0, "size": 0.3, "life": 0.4})
	if q.get("dodge", false) and is_on_floor() and dodge_t <= 0 and atk_t <= 0:
		dodge_t = 0.42; invuln = maxf(invuln, 0.38); game.sfx("dodge"); Fx.dust(game.world, p, 5, 0.6)
		var hop := "dodge"
		if mv.length() > 0.1:
			var turn := angle_difference(yaw, atan2(-mv.x, -mv.z))
			if game.lock and is_instance_valid(game.lock) and model.has_clip("dodge_left"): hop = "dodge" if absf(turn) < 0.8 else ("dodge_back" if absf(turn) > 2.3 else ("dodge_left" if turn > 0 else "dodge_right"))
			if hop == "dodge": yaw += turn
			dodge_way = Vector3(mv.x, 0, mv.z).normalized()
		else: dodge_way = forward()
		model.once(hop, 0.5 if hop == "dodge" and form == "fenna" else 0.42)
	if q.get("attack", false): _attack()
	combo_t = maxf(0, combo_t - dt); pow_t = maxf(0, pow_t - dt); ult_t = maxf(0, ult_t - dt)
	if q.get("power", false): power(false)
	if q.get("ultra", false): power(true)
	if q.get("swap", false): swap()
	_special(q, dt)
	_vy = velocity.y
	move_and_slide()
	if is_on_floor() and not _was_floor and _vy < -5: game.sfx("land"); var hv_ := kind in Forms.HEAVY or size() > 1.8; Fx.dust(game.world, global_position, 14 if hv_ else 6, 1.3 if hv_ else 0.6); if hv_: game.shake(0.25); game.sfx("thud", -6)
	if is_on_floor() and not _was_floor and _vy < -7 and atk_t <= 0 and dodge_t <= 0 and hv.length() < 3: act("land", 0.32)
	_was_floor = is_on_floor()
	if s.climb and mv.length() > 0.3 and _at_vine(global_position) and mv.normalized().dot(Vector3(0, 0, -1)) > 0.4: climbing = true; velocity = Vector3.ZERO; atk_t = 0; return
	if Forms.can(form, "cling") and is_on_wall() and mv.length() > 0.3 and get_wall_normal().y < 0.55 and mv.normalized().dot(-get_wall_normal()) > 0.45: wall_n = get_wall_normal(); velocity = Vector3.ZERO; return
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

## Clingtail on a cliff: stick up is up the rock, whatever way it leans. It pulls itself over the top.
func _cling(q: Dictionary, mv: Vector3, dt: float) -> void:
	var up := (Vector3.UP - wall_n * wall_n.y).normalized(); var side := wall_n.cross(Vector3.UP).normalized(); var into := Vector3(-wall_n.x, 0, -wall_n.z).normalized(); var space := get_world_3d().direct_space_state
	var cast := func(from: Vector3, d: Vector3, l: float) -> Dictionary: var r := PhysicsRayQueryParameters3D.create(from, from + d * l, GladeWorld.SOLID | GladeWorld.BLOCK); r.exclude = [get_rid()]; return space.intersect_ray(r)
	var c := global_position + Vector3.UP * 0.45; var h: Dictionary = cast.call(c, -wall_n, 1.4); if h.is_empty(): h = cast.call(c, into, 1.6)
	if q.get("jump", false): var n := wall_n; wall_n = Vector3.ZERO; velocity = n * 7 + Vector3.UP * 7; yaw = atan2(-n.x, -n.z); air_t = 1; game.sfx("jump"); return
	if h.is_empty():  # over the edge
		wall_n = Vector3.ZERO; velocity = into * 5.0 + Vector3.UP * 5.5; air_t = 1; yaw = atan2(-into.x, -into.z); return
	wall_n = wall_n.slerp(h.normal, 1 - exp(-14 * dt)).normalized() if h.normal.dot(wall_n) > -0.9 else h.normal
	if h.normal.y > 0.72: wall_n = Vector3.ZERO; velocity = into * 3 + Vector3.UP * 2; return
	var u := mv.dot(into); var r2 := mv.dot(side); var go := up * u + side * r2; var top := 7.0 + game.stage(form)
	velocity = go.limit_length(1) * top - wall_n * clampf((h.position - c).length() - 0.5, -0.4, 0.8) * 9.0; move_and_slide(); air_t = 0.0
	if is_on_floor() and u < -0.2: wall_n = Vector3.ZERO; return
	if go.length() > 0.15: _heading = _heading.slerp(go.normalized(), 1 - exp(-12 * dt)).normalized() if _heading.dot(go.normalized()) > -0.95 else go.normalized()
	var f := (_heading - wall_n * _heading.dot(wall_n)).normalized() if _heading.length() > 0.1 else up
	if absf(f.dot(wall_n)) > 0.98 or f.length() < 0.5: f = up
	model.basis = model.basis.orthonormalized().slerp(Basis.looking_at(f, wall_n), 1 - exp(-14 * dt)).scaled(Vector3.ONE * size()); model.position = -wall_n * 0.42 + Vector3.UP * 0.42; yaw = atan2(-into.x, -into.z)
	speed_now = velocity.length(); model.loop("climb", go.length() * 1.5 if go.length() > 0.1 else 0.0); step_acc += go.length() * dt * 6; if step_acc > 1.2: step_acc = 0; game.sfx("step", -10)

var _heading := Vector3.UP

func _swim(q: Dictionary, mv: Vector3, dt: float) -> void:
	var fast := Forms.can(form, "swim"); var top := 9.5 if fast else 4.2; var p := global_position; flame_t = 0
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
	if q.get("power", false): power(false)
	move_and_slide(); air_t = 0.0
	speed_now = hv.length(); model.loop("swim", 0.6 + speed_now * (0.09 if fast else 0.2)); model.rotation = Vector3(-0.45 if diving and p.y > -1.6 else 0.0, yaw, 0)

var _was_wet := false
func _splash() -> void: Fx.burst(game.world, Vector3(global_position.x, 0.05, global_position.z), {"n": 26, "c": Color(0.85, 0.97, 1, 0.8), "add": false, "v": 6.0, "dir": Vector3.UP, "spread": 40.0, "g": Vector3(0, -12, 0), "size": 0.2, "life": 0.7, "r": 0.4}); Fx.ring(game.world, Vector3(global_position.x, 0.05, global_position.z), Color(0.7, 0.95, 1, 0.5), 2.2)

## The powers this creature has grown into, and the one the button will use. Swap goes on to the next.
var picked := {}
func powers() -> Array: return Forms.moves(form).filter(func(m: Dictionary) -> bool: return game.level(form) >= m.lv)
func chosen() -> Dictionary: var l := powers(); return l[int(picked.get(form, 0)) % l.size()] if not l.is_empty() else {}
func swap() -> void:
	var l := powers(); if l.size() < 2: game.sfx("menumove"); game.hud.say("It has %s so far. More come at levels %d, %d and %d." % ["one power" if l.size() == 1 else "no power", Forms.AT[0], Forms.AT[1], Forms.AT[2]]); return
	picked[form] = (int(picked.get(form, 0)) + 1) % l.size(); game.sfx("menumove", 2); game.label(global_position + Vector3.UP * (S().h * size() + 0.7), chosen().n, S().color)

## The chosen power, or the ultimate (level 6). Fenna's own come from glimmer motes, the creatures' from eating glow.
func power(ultra: bool) -> void:
	var m := chosen(); var need := 6 if ultra else 3; var nm: String = Forms.ultimate(form) if ultra else (m.n if not m.is_empty() else Forms.moves(form)[0].n)
	if game.level(form) < need: game.sfx("menumove"); game.hud.say("%s comes at level %d. %s" % [nm, need, "Gather more glimmer motes." if form == "fenna" else "Eat more glow to grow."]); return
	if pow_t > 0 or dodge_t > 0 or flame_t > 0 or (ultra and ult_t > 0): return
	var cost := 0.95 if ultra else (0.4 if m.k < 2 else 0.55); if energy < cost: game.sfx("menumove"); game.hud.say("%s needs %s energy. Watch the ring round the portrait." % [nm, "full" if ultra else "more"]); return
	energy -= 1.0 if ultra else cost; energy = maxf(energy, 0); pow_t = 1.0; if ultra: ult_t = 4.0; invuln = maxf(invuln, 0.9)
	atk_t = 0.7; atk_hit = true; act("cast" if form == "fenna" else ("roar" if ultra else "special"), 0.95 if ultra else 0.7); if ultra: game.sfx("gather", 0)
	var foe := Powers.near(game, global_position, 14.0); if foe: var d := foe.global_position - global_position; yaw = atan2(-d.x, -d.z)
	game.label(global_position + Vector3.UP * (S().h * size() + 0.7), nm, S().color); var id := form
	game.after(0.32 if ultra else 0.18, func() -> void: if ultra: Powers.ultimate(game, id, self, forward(), game.level(id) / 3) else: Powers.cast(game, m, self, forward(), game.level(id) / 3))

## A shield some powers put round Fenna: it takes a few blows for her and throws back whoever dealt them.
var ward := 0
var ward_t := 0.0
var ward_c := Color.WHITE
var ward_n: MeshInstance3D
func shield(c: Color, blows: int, secs: float) -> void: ward = blows; ward_t = secs; ward_c = c
func _ward(dt: float) -> void:
	ward_t = maxf(0, ward_t - dt); if ward_t <= 0: ward = 0
	if ward > 0 and ward_n == null: ward_n = Powers.bubble(); add_child(ward_n)
	if ward_n == null: return
	ward_n.visible = ward > 0; if ward <= 0: return
	(ward_n.material_override as ShaderMaterial).set_shader_parameter("color", ward_c); ward_n.position = Vector3.UP * (S().h * size() * 0.55); ward_n.scale = Vector3.ONE * (maxf(S().h * 0.9, S().r * 2.2) * size() + 0.25) * (1.0 + 0.03 * sin(ward_t * 7.0)) * minf(1.0, ward_t * 3.0)

func _attack() -> void:
	if atk_t > 0.08 or flame_t > 0 or dodge_t > 0 or rush > 0: return
	atk_hit = false; var ranged := kind in Forms.SHOOTS; var big := size(); var e := game.nearest_enemy(global_position, 13.0 if ranged else 4.5 * big, forward())
	var tgt: Vector3 = e.centre() if e else Vector3.INF
	if ranged and (e == null or game.lock != e):  # a cage right ahead comes before a foe behind it
		var cage := game.nearest_cage(global_position, 12.0, forward()); if cage != Vector3.INF and (e == null or cage.distance_to(global_position) < e.centre().distance_to(global_position)): tgt = cage; e = null
	if e == null and form != "fenna":  # leap at glow and eat it
		for b in game.bugs: if is_instance_valid(b) and b.state == "free" and b.global_position.distance_to(global_position) < 5.0: var bd := b.global_position - global_position; yaw = atan2(-bd.x, -bd.z); leap = Vector3(bd.x, 0, bd.z) * 2.6; velocity = leap + Vector3.UP * (5.5 + maxf(0, bd.y)); atk_t = 0.34; atk_hit = true; model.once("eat" if model.has_clip("eat") else "attack", 0.5); game.sfx("jump"); return
	if tgt != Vector3.INF: var dv := tgt - global_position; yaw = atan2(-dv.x, -dv.z)
	# blows run together: one, two and, for Fenna, a spinning third that throws three bolts
	combo = (combo + 1) % (3 if form == "fenna" else 2) if combo_t > 0 else 0; combo_t = 0.9; var clip: String = ["attack", "attack2", "attack3"][combo]; if not model.has_clip(clip): clip = "attack"
	match kind:
		"fenna", "tidefin", "lumisprite", "stormfin":
			var third := combo == 2; atk_t = 0.52 if third else 0.34; model.once(clip, 0.54 if third else 0.36); game.sfx("spit" if kind in ["tidefin", "stormfin"] else "bolt")
			get_tree().create_timer(0.24 if third else 0.10).timeout.connect(func() -> void:
				var up := 1.15 if form == "fenna" else (1.2 if kind == "stormfin" else 0.75) * big; if third: Fx.ring(game.world, global_position + Vector3.UP, Color(1, 0.85, 0.4), 1.6); game.sfx("shimmer", -14)
				for i in (3 if third else 1): var d := forward().rotated(Vector3.UP, (i - 1) * 0.22 if third else 0.0); game.shoot(global_position + Vector3.UP * up + d * 0.6 * big, d, form, tgt if i == (1 if third else 0) else Vector3.INF, (1 if kind != "stormfin" else 3) + plus()))
		"emberclaw", "galecrest", "blazecrest", "auroramane": atk_t = 0.34; model.once(clip, 0.36); game.sfx("swing"); velocity += forward() * (7.0 if kind == "galecrest" else 4.0)
		"stormtail":
			atk_t = 0.32; model.once(clip, 0.34); game.sfx("swing"); velocity += forward() * 5.0; var za := global_position + Vector3.UP * 0.95 * big; Fx.zap(game.world, za, za + forward().rotated(Vector3.UP, randf_range(-0.4, 0.4)) * 2.2 * big, 0.05)
		"clingtail":  # the tongue flicks out and back
			atk_t = 0.42; model.once(clip, 0.42); game.sfx("spit"); var a := global_position + Vector3.UP * 1.28 * big + forward() * 0.25 * big; _tongue(a, tgt if tgt != Vector3.INF else a + forward() * 4.0 * big)
		_: atk_t = 0.6; model.once(clip, 0.62); game.sfx("swing2", -2); game.sfx("roar", -16); if big > 1.8: game.sfx("roar", -6)

func _tongue(a: Vector3, b: Vector3) -> void:
	var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 0.045; c.bottom_radius = 0.03; c.height = 1; c.radial_segments = 8; var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.95, 0.35, 0.45); sm.roughness = 0.2; c.material = sm; m.mesh = c; game.world.add_child(m); m.global_position = a
	var d := b - a; var l := minf(d.length(), 5.0 * size()); d = d.normalized(); var t := m.create_tween()
	var set_l := func(k: float) -> void: var y := d; var x := y.cross(Vector3(0.1, 1, 0.2)).normalized(); m.global_transform = Transform3D(Basis(x, y * maxf(k * l, 0.01), x.cross(y)), a + d * k * l * 0.5)
	t.tween_method(set_l, 0.0, 1.0, 0.10); t.tween_method(set_l, 1.0, 0.0, 0.16); t.tween_callback(m.queue_free)
	get_tree().create_timer(0.1, false).timeout.connect(func() -> void: Fx.burst(game.world, a + d * l, {"n": 8, "c": Color(1.2, 1.6, 0.6), "v": 4.0, "size": 0.2, "life": 0.25}); game.strike(a + d * l, 0.8 * size(), 2 + plus() + game.stage(form), d, "clingtail"))

func _melee(_dt: float) -> void:
	if atk_hit or atk_t <= 0 or kind in Forms.SHOOTS or kind == "clingtail": return
	var heavy := kind in Forms.HEAVY; var big := size()
	if atk_t < (0.32 if heavy else 0.2):
		atk_hit = true; var reach := (2.7 if heavy else (3.0 if kind in ["duskwarden", "stormwarden", "briardrake"] else 1.9)) * big; var c := global_position + forward() * reach * 0.6 + Vector3.UP * 0.7 * big
		Fx.burst(game.world, c, {"n": 10, "c": S().color * 1.6, "v": 4.0, "size": 0.25, "life": 0.25})
		game.strike(c, reach * 0.75, ({"stonehorn": 3, "magmaback": 4, "bramblemaw": 4, "prismgolem": 5, "karstback": 5, "duskwarden": 4, "thornroot": 3, "blazecrest": 5, "grovehorn": 7, "forgefang": 7, "auroramane": 5, "briardrake": 6, "bastionback": 8, "stormwarden": 6}.get(kind, 2)) + plus() + game.stage(form), forward(), form)
		if kind == "stormwarden": Powers.chain(game, c, forward(), 2, 2 + plus())
		if heavy: Fx.ring(game.world, Vector3(c.x, global_position.y + 0.15, c.z), Color(S().color * 1.3, 0.8), reach * 0.8); Fx.dust(game.world, Vector3(c.x, global_position.y, c.z), 8, big); game.shake(0.12 * big)

func _special(q: Dictionary, dt: float) -> void:
	if Forms.can(form, "seeds") and kind != "thornroot" and q.get("special", false) and game.at_bed(global_position): model.once("roar", 1.1); atk_t = 0.6; atk_hit = true; game.grown(); return
	if Forms.can(form, "rods") and Mix.is_mix(form) and q.get("special", false) and energy > 0.05:  # a partner's lightning takes any body up the rods
		var r := game.rod_ahead(global_position, forward()); if r >= 0: _to_rod(r); return
	if Forms.can(form, "charge") and q.get("special", false) and is_on_floor() and energy > 0.25: charge_t = 1.35 + 0.25 * game.stage(form); energy -= 0.25; game.sfx("charge"); return
	if Forms.can(form, "burrow") and q.get("special", false) and is_on_floor() and energy > 0.2: _dig_in(); return
	if q.get("special", false):
		match kind:
			"galecrest": if energy > 0.3: energy -= 0.3; velocity.y = 15.0; air_t = 1.0; beats = 0; model.once("special", 0.6); game.sfx("glide", 2); Fx.ring(game.world, global_position + Vector3.UP * 0.2, Color(0.9, 1, 1, 0.8), 3.0); Fx.dust(game.world, global_position, 12, 1.0); game.gust(global_position, 4.0)
			"bramblemaw", "briardrake": if energy > 0.3: energy -= 0.3; atk_t = 0.6; atk_hit = true; model.once("special", 0.7); game.sfx("flame"); for i in 3: var i_ := i; game.after(0.2 + i * 0.09, func() -> void: var d := forward().rotated(Vector3.UP, (i_ - 1) * 0.28); game.shoot(global_position + (Vector3.UP * 1.3 + d * 0.9) * size(), d, form, Vector3.INF, (3 if kind == "bramblemaw" else 5) + plus(), Elements.COL[(["water", "stone", "fire"] if kind == "bramblemaw" else ["leaf", "fire", "water"])[i_]] * 1.2))
			"prismgolem": if energy > 0.3 and is_on_floor(): energy -= 0.3; atk_t = 0.7; atk_hit = true; model.once("attack", 0.7); game.after(0.4, func() -> void: Powers.row(game, global_position, forward(), 6, 3 + plus(), "prismgolem", "crystal"))
			"magmaback": if energy > 0.35 and is_on_floor() and game.bomb == null: energy -= 0.35; model.once("special", 0.6); game.lay_bomb(global_position + forward() * 1.3)
			"thornroot":
				if game.at_bed(global_position): model.once("roar", 1.1); atk_t = 0.6; atk_hit = true; game.grown()
				elif energy > 0.35 and is_on_floor(): energy -= 0.35; model.once("jump", 0.4); game.root_pillar(global_position)
			"stormtail", "stormfin", "stormwarden":
				var i := game.rod_ahead(global_position, forward()) if energy > 0.05 else -1
				if i >= 0: _to_rod(i)
				elif energy > 0.25 and kind == "stormwarden": energy -= 0.25; _shade_step()
				elif energy > 0.25: energy -= 0.25; rush = 0.34; invuln = maxf(invuln, 0.45); game.sfx("blast", -2)
			"duskwarden": if energy > 0.3: energy -= 0.3; _shade_step()
			"lumisprite": if energy > 0.35: energy -= 0.35; model.once("special", 0.7); game.flare(global_position + Vector3.UP)
	if kind in ["emberclaw", "blazecrest"] and q.get("special_hold", q.get("special", false)) and energy > 0.02:
		if flame_t <= 0: model.once("special", 0.7)
		flame_t = 0.15; energy -= dt * 0.42 / (1.0 + 0.35 * game.stage(form))
		game.sfx_loop("flame", 0.16)
	if Forms.can(form, "frost") and q.get("special_hold", q.get("special", false)) and energy > 0.02:
		if flame_t <= 0: model.once("special", 0.7)
		flame_t = 0.15; energy -= dt * 0.36 / (1.0 + 0.35 * game.stage(form)); game.sfx_loop("glide", 0.4)
	flame_t = maxf(0, flame_t - dt); var chill := Forms.can(form, "frost"); var on := flame_t > 0 and not chill; var cold := flame_t > 0 and chill
	frost_fx.emitting = cold; frost_fx.position = forward() * 1.1 * size() + Vector3.UP * (1.62 if kind == "frostmaw" else 1.35) * size(); frost_fx.rotation.y = yaw
	if cold: game.frost(global_position + forward() * 2.6 + Vector3.UP * 0.6, 2.4, forward(), dt, form)
	flame_fx.emitting = on; var f := forward(); flame_fx.position = f * 0.9 + Vector3.UP * 1.5 if kind == "emberclaw" else (f * 0.9 + Vector3.UP * 1.45) * size(); flame_fx.rotation.y = yaw; flame_light.position = f * 2.6 + Vector3.UP; flame_light.light_energy = lerpf(flame_light.light_energy, (3.0 + randf()) if on else 0.0, 0.3)
	if on: game.burn(global_position + f * 2.4 + Vector3.UP * 0.8, 2.3, f, dt)

func _to_rod(i: int) -> void: energy = maxf(0.0, energy - 0.12); zip = {"from": global_position, "to": game.world.rods[i].p + Vector3.UP * (RuinsWorld.ROD_TOP + 0.1), "t": 0.0, "rod": i}; velocity = Vector3.ZERO; game.sfx("blast", 0); model.once("jump", 0.4)
## Stormtail as lightning, on its way to the top of a rod.
func _zip(dt: float) -> void:
	zip.t = minf(1.0, zip.t + dt / 0.34); invuln = maxf(invuln, 0.3); var a: Vector3 = zip.from; var b: Vector3 = zip.to; var was := global_position; global_position = a.lerp(b, zip.t) + Vector3.UP * sin(zip.t * PI) * 1.6; var d := b - a; yaw = atan2(-d.x, -d.z)
	Fx.zap(game.world, was + Vector3.UP * 0.5, global_position + Vector3.UP * 0.5, 0.12); model.rotation = Vector3(0, yaw, 0); velocity = Vector3.ZERO; air_t = 0
	if zip.t >= 1.0: game.rod_lit(zip.rod); zip = {}; _was_floor = true
## Duskwarden is here, and then it is seven paces on; whatever stood between has been cut.
func _shade_step() -> void:
	var f := forward(); var a := global_position + Vector3.UP * 0.9; var go := 7.0; var r := PhysicsRayQueryParameters3D.create(a, a + f * (go + 0.6), GladeWorld.SOLID | GladeWorld.BLOCK); r.exclude = [get_rid()]; var h := get_world_3d().direct_space_state.intersect_ray(r); if h: go = maxf(0.0, a.distance_to(h.position) - 0.7)
	if kind == "stormwarden": game.sfx("blast", -2); for k in 3: Fx.zap(game.world, a, a + f * go + Vector3(randf_range(-0.6, 0.6), randf_range(-0.5, 0.7), randf_range(-0.6, 0.6)), 0.12)
	var c := Color(0.5, 0.45, 1.2, 0.9) if kind == "duskwarden" else Color(0.6, 0.85, 1.4, 0.9); for i in 5: Fx.burst(game.world, a + f * go * i / 4.0, {"n": 16, "c": c, "c2": Color(0.15, 0.12, 0.45, 0.5), "v": 3.0, "size": 0.8, "life": 0.6, "r": 0.5}); game.strike(a + f * go * i / 4.0, 1.3, (2 if kind == "duskwarden" else 5) + plus(), f, form)
	var to := global_position + f * go; to.y = maxf(to.y, game.world.height(to.x, to.z) + 0.1); global_position = to; reset_physics_interpolation(); invuln = maxf(invuln, 0.55); game.sfx("dodge", 2); game.sfx("shimmer", -6); model.fade(0.9); create_tween().tween_method(model.fade, 0.9, 0.0, 0.4); model.once("dodge", 0.4)

## Burrowfang under the ground: nothing can touch it, and it comes up with its claws first.
func _dig_in() -> void:
	burrow = 3.2 + 0.6 * game.stage(form); energy -= 0.2; atk_t = 0; model.once("charge", 0.35); game.sfx("quake", -8); Fx.dust(game.world, global_position, 26, 1.6)
	if mound == null:
		mound = Node3D.new(); add_child(mound); var m := MeshInstance3D.new(); m.mesh = game.world.prop("rock_a"); m.scale = Vector3(1.0, 0.55, 1.2); var sm := StandardMaterial3D.new(); sm.albedo_texture = game.world.tex("path"); sm.uv1_triplanar = true; sm.roughness = 1.0; m.material_override = sm; mound.add_child(m); mound.add_child(Fx.particles({"n": 26, "once": false, "life": 0.6, "c": Color(0.60, 0.40, 0.22, 0.8), "c2": Color(0.48, 0.31, 0.17, 0.3), "add": false, "tex": "smoke", "v": 3.0, "dir": Vector3.UP, "spread": 50.0, "size": 0.8, "r": 0.35}))
	mound.visible = true
func _burrow(q: Dictionary, mv: Vector3, dt: float) -> void:
	burrow -= dt; invuln = maxf(invuln, 0.12); hurt_t = 0; var top := 9.0 + game.stage(form)
	if mv.length() > 0.08: yaw = lerp_angle(yaw, atan2(-mv.x, -mv.z), 1 - exp(-9 * dt))
	var hv := Vector3(velocity.x, 0, velocity.z).move_toward(mv * top, 45 * dt); velocity = Vector3(hv.x, velocity.y - 34 * dt if not is_on_floor() else -1.0, hv.z); move_and_slide(); speed_now = hv.length(); air_t = 0
	model.visible = burrow > 2.9 + 0.6 * game.stage(form); model.position.y = move_toward(model.position.y, -1.6, dt * 6); model.rotation = Vector3(0, yaw, 0); mound.scale = Vector3.ONE * (0.85 + 0.1 * sin(burrow * 30)) * size(); mound.position.y = -0.12; mound.rotation.y = yaw
	step_acc += hv.length() * dt; if step_acc > 1.1: step_acc = 0; game.sfx("step", -4); game.shake(0.05)
	var w := game.world; if is_instance_valid(w.palisade) and Vector2(w.palisade.position.x - global_position.x, (w.palisade.position.z - global_position.z) * 1.6).length() < 3.4: game.undermine()
	if q.get("special", false) or q.get("attack", false) or q.get("jump", false) or burrow <= 0 or water_here(): surface()
func surface() -> void:
	burrow = 0; mound.visible = false; model.visible = true; model.position = Vector3.ZERO; velocity = Vector3(velocity.x * 0.4, 9.0, velocity.z * 0.4); air_t = 1.0; invuln = maxf(invuln, 0.5); atk_t = 0.5; atk_hit = true; model.once("attack", 0.5); game.sfx("break", -2); game.shake(0.35)
	var c := global_position; Fx.dust(game.world, c, 40, 2.2); Fx.burst(game.world, c, {"n": 40, "c": Color(0.66, 0.44, 0.24, 0.9), "c2": Color(0.5, 0.33, 0.18, 0.4), "add": false, "tex": "smoke", "v": 10.0, "dir": Vector3.UP, "spread": 30.0, "g": Vector3(0, -14, 0), "size": 0.8, "life": 0.7}); Fx.ring(game.world, c + Vector3.UP * 0.2, Color(1, 0.8, 0.5), 3.0 * size())
	game.strike(c + Vector3.UP * 0.7, 2.4 * size(), 5 + plus() + game.stage(form), Vector3.UP * 0.3, form)
	if kind == "forgefang": game.sfx("blast", 0); Powers.wave(game, c, 4.5 * (0.6 + 0.4 * size()), 4 + plus(), form, Color(1.0, 0.45, 0.12), 6.0, true)

func _charge(q: Dictionary, dt: float) -> void:
	charge_t -= dt; var mv: Vector3 = q.get("move", Vector3.ZERO)
	if mv.length() > 0.2: yaw = lerp_angle(yaw, atan2(-mv.x, -mv.z), 1 - exp(-2.2 * dt))
	var f := forward(); velocity = Vector3(f.x * 15.5, velocity.y - 34 * dt, f.z * 15.5); move_and_slide(); invuln = maxf(invuln, 0.1)
	model.loop("charge", 1.5); model.rotation = Vector3(0, yaw, 0); step_acc += dt
	if kind == "karstback": roll += dt * 13.0; var hub := 0.86 * model.scale.x; model.basis = (Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, -roll)).scaled(Vector3.ONE * model.scale.x); model.position = Vector3.UP * hub - model.basis * Vector3(0, 0.80, 0.06)
	if step_acc > 0.09: step_acc = 0; Fx.dust(game.world, global_position - f * 0.6, 5, 1.1); if kind == "grovehorn" and int(charge_t * 6) % 2 == 0: Powers.row(game, global_position - f * 2.6, f.rotated(Vector3.UP, 1.4 if randf() < 0.5 else -1.4), 1, 3 + plus(), form, "thorn")
	elif kind == "bastionback" and int(charge_t * 60) % 9 == 0: Powers.row(game, global_position - f * 3.0, f.rotated(Vector3.UP, 1.4 if randf() < 0.5 else -1.4), 1, 4 + plus(), form, "crystal")
	game.strike(global_position + f * 1.5 + Vector3.UP, 1.5, ({"stonehorn": 3, "grovehorn": 6, "bastionback": 7}.get(kind, 5)) + game.stage(form), f, "charge")
	for i in get_slide_collision_count():
		var c := get_slide_collision(i); var o := c.get_collider()
		if o is Node and o.has_meta("kind") and o.get_meta("kind") == "cracked": game.wall_broken(); charge_t = 0; velocity = -f * 4 + Vector3.UP * 4; return
		if c.get_normal().y < 0.4 and c.get_normal().dot(f) < -0.6: charge_t = 0; velocity = -f * 5 + Vector3.UP * 5; game.shake(0.35); game.sfx("break"); Fx.dust(game.world, c.get_position(), 12, 1.3); return
	if q.get("jump", false): charge_t = 0

func _animate(dt: float) -> void:
	var dark := game.world.deep; var bright := Forms.can(form, "light"); night_lamp.visible = dark > 0.02; night_lamp.light_energy = dark * (2.6 if bright else 1.5); night_lamp.omni_range = lerpf(night_lamp.omni_range, 17.0 if bright else 10.0, 1 - exp(-4 * dt))
	_was_wet = false; var hv := Vector2(velocity.x, velocity.z).length(); speed_now = hv; var s := S()
	if not is_on_floor() and air_t > 0.1: still_t = 0; model.loop("glide" if gliding else ("jump" if velocity.y > 0 else "fall"))
	elif hv > 0.35: var ahead := forward(); model.move(hv, Vector2(velocity.dot(Vector3(-ahead.z, 0, ahead.x)), velocity.dot(ahead)) / hv, s.stride)
	else:
		still_t += dt; model.loop("idle"); if still_t > 6.5 and atk_t <= 0: still_t = randf_range(-5, 0); model.once("fidget", 3.0 if form == "fenna" else 2.4)
	model.look(game.lock.centre() if game.lock and is_instance_valid(game.lock) else (_curious() if hv < 5 else Vector3.INF), dt)
	var lean := clampf(angle_difference(model.rotation.y, yaw) * 1.4, -0.28, 0.28) if hv > 4 else 0.0
	model.position = Vector3.ZERO; model.rotation = Vector3(0, yaw, lerpf(model.rotation.z, lean, 0.15) if absf(model.rotation.x) < 0.01 else 0.0)
	if is_on_floor() and hv > 1.0:
		step_acc += hv * dt
		if step_acc > s.stride * 0.42 * (0.5 + 0.5 * size()): step_acc = 0; var hv2 := kind in Forms.HEAVY or size() > 1.8; game.sfx("stepheavy" if hv2 else "step", -10); if size() > 1.8: game.shake(0.08); Fx.dust(game.world, global_position, 5, 1.3); if hv > s.walk * 1.2: Fx.dust(game.world, global_position, 2, 0.45 if kind != "stonehorn" else 0.9)
	model.visible = invuln <= 0.0 or hurt_t <= 0.0 or fmod(invuln, 0.16) > 0.07; hurt_t = maxf(0, hurt_t - dt)

var hurt_t := 0.0
var dodge_way := Vector3.FORWARD
func hurt(n: int, from := Vector3.INF) -> void:
	if n > 0 and (invuln > 0 or burrow > 0): return
	if ward > 0 and n > 0:
		ward -= 1; invuln = 0.6; game.sfx("clang", 0); game.shake(0.15); Fx.ring(game.world, global_position + Vector3.UP * 0.4, ward_c, 3.4); Fx.burst(game.world, global_position + Vector3.UP, {"n": 26, "c": ward_c * 1.6, "v": 8.0, "size": 0.3, "life": 0.4}); game.strike(global_position + Vector3.UP * 0.7, 2.6 * size(), 3 + plus(), Vector3.ZERO if from == Vector3.INF else (from - global_position).normalized(), form); return
	if Forms.can(form, "armor") and n > 0: n = maxi(1, n - 1)
	hp -= n
	if n == 0: return
	invuln = 1.2; hurt_t = 1.2; model.once("hurt", 0.4); game.sfx("hurt"); game.shake(0.25); create_tween().tween_method(model.flash, 0.9, 0.0, 0.25)
	if from != Vector3.INF: var d := global_position - from; d.y = 0; velocity = d.normalized() * 7 + Vector3.UP * 5
	if hp <= 0: model.once("death" if model.has_clip("death") else "hurt", 1.1); game.fainted()

func respawn() -> void: wall_n = Vector3.ZERO; global_position = safe + Vector3.UP * 0.6; velocity = Vector3.ZERO; swimming = false; charge_t = 0; reset_physics_interpolation()

## What a head turns towards when nothing is locked: a foe, glow or a cage close by.
func _curious() -> Vector3:
	var best := Vector3.INF; var bd := 7.0
	for e in game.enemies: if is_instance_valid(e) and e.state != "dead" and e.centre().distance_to(global_position) < bd + 3: bd = e.centre().distance_to(global_position) - 3; best = e.centre()
	for b in game.bugs: if is_instance_valid(b) and b.state == "free" and b.global_position.distance_to(global_position) < bd: bd = b.global_position.distance_to(global_position); best = b.global_position
	return best
