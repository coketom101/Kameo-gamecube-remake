class_name Companion
extends CharacterBody3D
## A creature thrown out of the pouch. It follows Fenna, picks fights its element can win, and eats glow it finds.

const GEAR := {  # damage, reach, seconds between blows, run speed
	"stonehorn": [3, 2.3, 1.3, 7.2], "emberclaw": [2, 1.9, 0.8, 9.5], "tidefin": [1, 9.0, 0.9, 6.4],
	"clingtail": [2, 3.4, 1.0, 8.5], "galecrest": [2, 1.9, 0.9, 8.5], "magmaback": [4, 2.2, 1.6, 6.2], "lumisprite": [1, 8.0, 1.1, 7.2],
	"thornling": [2, 1.6, 1.1, 6.8], "boulderling": [3, 1.7, 1.5, 6.0], "cinderling": [2, 1.6, 0.9, 7.6], "rimeling": [2, 1.6, 1.1, 6.6]}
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

func setup(g: Game, who: String, p: Vector3) -> void:
	game = g; id = who; position = p; collision_layer = 0; collision_mask = GladeWorld.SOLID | GladeWorld.BLOCK; floor_max_angle = deg_to_rad(55); floor_snap_length = 0.5; yaw = g.player.yaw
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 0.4; s.height = 1.1; c.shape = s; c.position.y = 0.58; add_child(c)
	remodel()

func pop() -> void:
	var b := Vector3.ONE * _scale; model.scale = b * 0.05
	if id == "lumisprite" and not has_node("Lamp"): var l := OmniLight3D.new(); l.name = "Lamp"; l.light_color = Color(1, 0.9, 0.6); l.omni_range = 11; l.light_energy = 2.4; l.position.y = 1.2; add_child(l)
	var t := create_tween(); t.tween_property(model, "scale", b * 1.15, 0.28).set_ease(Tween.EASE_OUT); t.tween_property(model, "scale", b, 0.14); create_tween().tween_method(model.flash, 2.0, 0.0, 0.5)

func remodel() -> void:
	if model: model.queue_free()
	var st := game.stage(id); model = CharModel.make(Elements.model(id), st); _scale = (Forms.S[id].get("scale", 1.0) if Forms.S.has(id) else 1.0) * (1.0 + 0.12 * st); model.scale = Vector3.ONE * _scale; add_child(model); model.rotation.y = yaw

func hurt(_n: int, from := Vector3.INF) -> void:  # companions are only knocked about
	if flinch > 0: return
	flinch = 0.8; model.once("hurt", 0.4); game.sfx("hit", -12); var d := global_position - from; d.y = 0; velocity = d.normalized() * 6 + Vector3.UP * 4

func _choose() -> void:
	foe = null; bug = null; var ranged := id in ["tidefin", "lumisprite"]; var best := 15.0
	for e in game.enemies:
		if not is_instance_valid(e) or e.state in ["dead", "held", "asleep"] or (e.state == "dazed" and not game.caught.has(e.kind)) or (e.shelled() and not Elements.beats(id, e.kind)): continue
		if not ranged and e.centre().y - global_position.y > 2.6: continue
		var d := e.centre().distance_to(game.player.global_position) * 0.6 + e.centre().distance_to(global_position) * 0.4 - (6.0 if e == game.lock else 0.0) - (3.0 if e.shelled() else 0.0)
		if e.centre().distance_to(game.player.global_position) < 15 and d < best: best = d; foe = e
	if foe: return
	best = 8.0
	for b in game.bugs: if is_instance_valid(b) and b.state == "free" and absf(b.position.y - global_position.y) < 3 and b.position.distance_to(global_position) < best: best = b.position.distance_to(global_position); bug = b

func _physics_process(dt: float) -> void:
	var pl := game.player; cd -= dt; flinch = maxf(0, flinch - dt); _think -= dt; if _think <= 0: _think = 0.25; _choose()
	if foe and not is_instance_valid(foe): foe = null
	var g: Array = GEAR[id]; var i := game.out.find(self); var busy := game.state != "play"
	var side := Basis(Vector3.UP, pl.yaw) * Vector3(-1.5 if i == 0 else 1.5, 0, 1.5); var goal := pl.global_position + side; var near := 0.7; var top: float = g[3]
	if foe and not busy: goal = foe.centre(); near = g[1] * (0.8 if g[1] < 5 else 0.75) + foe.rad - 0.5
	elif bug and is_instance_valid(bug) and bug.state == "free" and not busy: goal = bug.global_position; near = 0.4
	else: top = maxf(top, pl.speed_now * 1.05)
	var d := goal - global_position; d.y = 0; var l := d.length()
	var want := d / l * minf(top, l * 4) if l > near and flinch < 0.5 else Vector3.ZERO
	var wet := absf(global_position.x - 42) < 23 and absf(global_position.z - 10) < 25 and game.world.height(global_position.x, global_position.z) < -0.35 and global_position.y < -0.3
	if wet and Elements.of(id) == "stone": game.hud.say("%s sinks like a rock, so it goes back in the pouch." % Elements.title(id)); game.recall(self); return
	var hv := Vector3(velocity.x, 0, velocity.z).move_toward(want, 34 * dt); velocity = Vector3(hv.x, (-0.5 - global_position.y) * 6 if wet else velocity.y - 28 * dt, hv.z)
	if is_on_wall() and want.length() > 1 and is_on_floor(): velocity.y = 9.0
	move_and_slide()
	stuck = stuck + dt if (l > 4 and hv.length() < 1.0) or absf(global_position.y - pl.global_position.y) > 5 else 0.0
	if (global_position.distance_to(pl.global_position) > 21 or stuck > 1.6) and pl.is_on_floor(): hop_back()
	if foe and not busy:
		d = foe.centre() - global_position; yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-12 * dt))
		if cd <= 0 and Vector2(d.x, d.z).length() < g[1] + foe.rad and (g[1] > 5 or absf(d.y) < 2.6) and flinch <= 0: _strike(g)
	elif hv.length() > 0.4: yaw = lerp_angle(yaw, atan2(-hv.x, -hv.z), 1 - exp(-10 * dt))
	model.rotation = Vector3(0, yaw, 0); var sp := Vector2(velocity.x, velocity.z).length(); var stride: float = Forms.S[id].stride if Forms.S.has(id) else 3.4
	if wet: model.loop("swim" if model.has_clip("swim") else "walk", 1.0)
	elif sp > stride * 0.6: model.loop("run", sp / stride)
	elif sp > 0.35: model.loop("walk", sp / (stride * 0.42))
	else: model.loop("idle")

func _strike(g: Array) -> void:
	cd = g[2]; model.once("attack", 0.45); var n: int = g[0] + game.stage(id); var f := Vector3(-sin(yaw), 0, -cos(yaw))
	if g[1] > 5: game.sfx("spit" if id == "tidefin" else "bolt", -12); game.shoot(global_position + Vector3.UP * 0.75 + f * 0.6, f, id, foe.centre(), n); return
	velocity += f * 4 + Vector3.UP * 2.5; game.sfx("dodge", -12); var tgt := foe
	get_tree().create_timer(0.18, false).timeout.connect(func() -> void:
		if is_instance_valid(tgt) and tgt.state != "dead" and is_instance_valid(self): Fx.burst(game.world, tgt.centre(), {"n": 12, "c": Elements.color(id) * 1.6, "v": 5.0, "size": 0.25, "life": 0.3}); tgt.damage(n, f, id))

func hop_back() -> void:
	stuck = 0; Fx.sparkle(game.world, global_position + Vector3.UP * 0.7, Elements.color(id), 16); global_position = game.player.global_position + Basis(Vector3.UP, game.player.yaw) * Vector3(randf_range(-0.8, 0.8), 0.3, 1.0); velocity = Vector3.ZERO; reset_physics_interpolation(); Fx.sparkle(game.world, global_position + Vector3.UP * 0.7, Elements.color(id), 16)
