class_name Bramblemaw
extends Node3D
## Glade boss (original design): one bulb, three necks. Each head wears the shell of its element and only the right
## creature gets through, so the fight asks for stone, fire and water in turn.

var game: Game
var state := "sleep"  # sleep, versus, fight, done
var heads: Array[MawHead] = []
var body: CharModel
var age := 0.0
var turn := 0
var wait := 1.5
var toward := Vector3.BACK
var shots: Array = []
var told := 0.0
var title := "The Bramblemaw"
var flag := "maw"
var form := "bramblemaw"
const BIG := 1.75  # it towers over the glade

func setup(g: Game, p: Vector3) -> void:
	game = g; position = p; body = CharModel.make("maw_body"); add_child(body); body.scale = Vector3(0.82, 0.70, 0.82) * BIG
	var b := StaticBody3D.new(); b.collision_layer = GladeWorld.SOLID; var cs := CollisionShape3D.new(); var cy := CylinderShape3D.new(); cy.radius = 1.6 * BIG * 0.9; cy.height = 2.2 * BIG; cs.shape = cy; cs.position.y = 1.1 * BIG; b.add_child(cs); add_child(b)
	for k in ["maw_stone", "maw_fire", "maw_frost"]: var h := MawHead.new(); add_child(h); h.setup(g, self, k); h.reset(); heads.append(h)

## Turns the heads' resting places to face Fenna (local +Z points at her).
func basis_to() -> Basis: return Basis(Vector3.UP, atan2(toward.x, toward.z))
func reach(p: Vector3) -> Vector3:
	var d := p - global_position; d.y = 0; d = d.normalized() * clampf(d.length(), 4.6, 12.0); var q := global_position + d; q.y = game.world.height(q.x, q.z); return q

func _process(dt: float) -> void:
	if get_tree().paused or state == "done": return
	age += dt; told -= dt; var d := game.player.global_position - global_position; var far := Vector2(d.x, d.z).length()
	toward = toward.slerp(Vector3(d.x, 0, d.z).normalized(), 1 - exp(-1.6 * dt)).normalized() if far > 0.5 else toward
	if state == "sleep":
		body.scale = Vector3(0.82, 0.70 + sin(age * 1.4) * 0.02, 0.82) * BIG
		if game.state != "play" or absf(d.y) > 4: return
		if ["stonehorn", "emberclaw", "tidefin"].all(func(k: String) -> bool: return k in game.unlocked) and far < 11.5: wake()
		elif far < 9.5 and told <= 0: told = 25; game.hud.say("A huge bulb sleeps here. Three heads stir inside it: stone, fire and frost. Come back with a creature for each.")
		return
	body.scale = body.scale.lerp(Vector3.ONE * BIG, 1 - exp(-3 * dt)); _shots(dt)
	if state != "fight" or game.state != "play": return
	if far > 32: game.hud.say("The Bramblemaw sinks back into its bulb."); reset(); return
	for h in heads: if h.state not in ["idle", "dead"]: return
	wait -= dt; if wait > 0: return
	var live := heads.filter(func(h: MawHead) -> bool: return h.state == "idle"); if live.is_empty(): return
	turn += 1; var h: MawHead = live[turn % live.size()]; wait = 0.9 if live.size() < 3 else 1.3; h.set_state("spit" if turn % 3 == 0 and h.kind != "maw_stone" else "rear"); game.sfx("roar", -8)

func wake() -> void:
	state = "versus"; for h in heads: if h.state == "asleep": h.set_state("idle")
	for h in heads: if h not in game.enemies: game.enemies.append(h)
	for e in game.enemies.duplicate(): if e is Thornling and e.global_position.distance_to(global_position) < 15: e.position = e.home + (e.home - global_position).normalized() * 9; e.home = e.position; e.state = "idle"
	game.versus(self)

func reset() -> void:
	state = "sleep"; wait = 1.5; for s in shots: s.n.queue_free()
	shots.clear(); for h in heads: game.enemies.erase(h); h.reset()

func begin() -> void: state = "fight"; game.lock = heads[0]; if not game.flags.has("maw_hint"): game.flags.maw_hint = true; game.hud.say("Each head needs its own element. When a head slams down it is stuck for a moment: hit it then.")
func finish() -> void: wither()
func view() -> Array: return [global_position + basis_to() * Vector3(3.0, 0.8, 16.0), global_position + Vector3.UP * 5.0, 54.0]

func mark(p: Vector3) -> void: Fx.ring(game.world, p + Vector3.UP * 0.12, Color(1, 0.35, 0.2), 3.2); game.sfx("lockon", -6); get_tree().create_timer(0.22, false).timeout.connect(func() -> void: Fx.ring(game.world, p + Vector3.UP * 0.12, Color(1, 0.35, 0.2), 3.2))
func land(p: Vector3) -> void:
	game.shake(0.65); game.sfx("quake", 0); Fx.dust(game.world, p, 30, 2.6); for i in 3: Fx.ring(game.world, p + Vector3.UP * (0.2 + i * 0.3), Color(1, 0.8, 0.5, 0.8), 5.5 - i)
	var d := game.player.global_position - p; if Vector2(d.x, d.z).length() < 2.7 and d.y < 1.6: game.player.hurt(2, p)
	for c in game.out: if is_instance_valid(c) and c.global_position.distance_to(p) < 2.9: c.hurt(1, p)

func spit(h: MawHead) -> void:
	game.sfx("flame" if h.kind == "maw_fire" else "spit"); var c: Color = Elements.COL.fire if h.kind == "maw_fire" else Color(0.6, 0.92, 1.0)
	for i in 3:
		var n := Node3D.new(); game.add_child(n); n.global_position = h.global_position + h.face * 1.1
		var m := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(1.9, 1.9); var mt := Fx.mat(true); mt.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; mt.vertex_color_use_as_albedo = false; mt.albedo_color = Color(c.r * 2, c.g * 2, c.b * 2); q.material = mt; m.mesh = q; n.add_child(m)
		n.add_child(Fx.particles({"n": 30, "once": false, "life": 0.5, "c": c * 1.8, "c2": c, "v": 0.8, "g": Vector3.ZERO, "size": 0.6, "r": 0.2}))
		var to := game.player.global_position + Vector3.UP * 0.6 + Basis(Vector3.UP, (i - 1) * 0.30) * (game.player.global_position - h.global_position) * Vector3(1, 0, 1) - (game.player.global_position - h.global_position) * Vector3(1, 0, 1)
		shots.append({"n": n, "v": (to - n.global_position).normalized() * 11.5, "t": 2.4, "c": c})

func _shots(dt: float) -> void:
	for s in shots.duplicate():
		s.t -= dt; s.n.global_position += s.v * dt; var p: Vector3 = s.n.global_position; var hit := (game.player.global_position + Vector3.UP * 0.8).distance_to(p) < 1.05
		if hit: game.player.hurt(1, p)
		if hit or s.t <= 0 or p.y < game.world.height(p.x, p.z) + 0.1: Fx.sparkle(game.world, p, s.c, 20); s.n.queue_free(); shots.erase(s)

func head_down(h: MawHead) -> void:
	game.sfx("enemydie", 0); game.shake(0.5); var left := heads.filter(func(x: MawHead) -> bool: return x.state != "dead").size()
	game.drop_glow(h.global_position, 3)
	if left > 0: game.hud.say("The %s falls! %s left." % [Elements.FOES[h.kind].title, "Two heads" if left == 2 else "One head"]); return
	state = "done"; for s in shots: s.n.queue_free()
	shots.clear(); game.boss_won(self)

func wither() -> void:
	for h in heads:
		var tw := h.create_tween(); tw.tween_interval(1.4); tw.tween_property(h, "out_k", 0.0, 0.8); tw.tween_callback(func() -> void: Fx.sparkle(game.world, h.global_position, Color(0.6, 1, 0.6), 40); h.queue_free())
	heads.clear(); var t := create_tween(); t.tween_interval(1.6); t.tween_property(body, "scale", Vector3(1.0, 0.45, 1.0) * BIG, 1.2)
