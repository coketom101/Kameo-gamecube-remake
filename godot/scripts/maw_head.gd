class_name MawHead
extends Foe
## One neck of the Bramblemaw. It rears, slams the ground where Fenna stood and is stuck there for a moment.

const REST := {"maw_stone": Vector3(0.0, 8.0, 2.4), "maw_fire": Vector3(-4.3, 6.4, 1.6), "maw_frost": Vector3(4.3, 6.4, 1.6)}
const SIZE := 2.15
var boss: Bramblemaw
var model: CharModel
var neck := MultiMeshInstance3D.new()
var t := 0.0
var from := Vector3.ZERO
var to := Vector3.ZERO
var face := Vector3.BACK
var shot := false
var out_k := 0.0  # 0 folded into the bulb, 1 out

func setup(g: Game, b: Bramblemaw, k: String) -> void:
	game = g; boss = b; kind = k; state = "asleep"; aim = 0.0; rad = 1.6; hp = Elements.FOES[k].hp; collision_layer = 0; collision_mask = 0
	model = CharModel.make(k); model.scale = Vector3.ONE * SIZE; add_child(model); model.visible = false
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; var s := SphereMesh.new(); s.radius = 0.5; s.height = 1.0; s.radial_segments = 14; s.rings = 8
	var m := StandardMaterial3D.new(); m.albedo_texture = game.world.tex("bark"); m.uv1_triplanar = true; m.uv1_scale = Vector3.ONE * 1.4; m.roughness = 0.9
	m.albedo_color = {"maw_stone": Color(1.15, 1.08, 0.95), "maw_fire": Color(0.75, 0.42, 0.36), "maw_frost": Color(0.75, 1.15, 1.6)}[k]; s.material = m; mm.mesh = s; mm.instance_count = 17; neck.multimesh = mm; neck.top_level = true; neck.visible = false; add_child(neck)

func root() -> Vector3: return boss.global_position + Vector3(0, 2.8, 0) + boss.basis_to() * Vector3(REST[kind].x * 0.22, 0, 0.6)
func rest() -> Vector3:
	var r: Vector3 = REST[kind]; var w: float = boss.age * 1.3 + r.x
	return boss.global_position + boss.basis_to() * (r + Vector3(sin(w) * 0.6, sin(w * 1.7) * 0.45, cos(w) * 0.5))
func mark_y() -> float: return 2.2
func set_state(s: String) -> void: state = s; t = 0; from = global_position; shot = false
func reset() -> void: hp = Elements.FOES[kind].hp; open_t = 0; model.visible = false; neck.visible = false; out_k = 0; global_position = root(); set_state("asleep")

func _physics_process(dt: float) -> void:
	if state == "asleep": return
	t += dt; burn = maxf(0, burn - dt); open_t = maxf(0, open_t - dt); model.visible = true; neck.visible = true; out_k = minf(1, out_k + dt * 0.7)
	var pl := game.player.global_position + Vector3.UP * 0.8; var look := pl - global_position; var hold := game.state != "play" and state != "idle" and state != "dead"
	if hold: t -= dt
	match state:
		"idle": global_position = global_position.lerp(root().lerp(rest(), smoothstep(0, 1, out_k)), 1 - exp(-4 * dt)); model.loop("idle")
		"rear":  # up and back, then the ground lights up where it will land
			global_position = from.lerp(rest() + boss.basis_to() * Vector3(0, 2.0, -1.6), smoothstep(0, 0.6, t))
			if t < 0.75: to = boss.reach(game.player.global_position)
			elif not shot: shot = true; boss.mark(to)
			if t > 1.25: set_state("slam"); model.once("attack", 0.5)
		"slam":
			look = to - from; global_position = from.lerp(to + Vector3.UP * 1.05, pow(clampf(t / 0.20, 0, 1), 2))
			if t >= 0.20: set_state("stuck"); boss.land(to)
		"stuck":
			look = Vector3(face.x, -0.15, face.z); global_position = to + Vector3(sin(t * 34) * 0.05, 1.05, 0); model.loop("idle", 2.0)
			if t > 2.7: set_state("idle")
		"spit":
			global_position = global_position.lerp(rest(), 1 - exp(-4 * dt))
			if t > 0.55 and not shot: shot = true; boss.spit(self)
			if t > 1.1: set_state("idle")
		"dead": look = Vector3(face.x, -0.2, face.z); global_position = from.lerp(to + Vector3.UP * 0.8, minf(1, t * t * 2.2)); model.loop("dead")
	if state in ["idle", "rear", "spit", "slam"] and look.length() > 0.2: face = face.slerp(look.normalized(), 1 - exp(-7 * dt)).normalized()
	elif state in ["stuck", "dead"]: face = face.slerp(look.normalized(), 1 - exp(-10 * dt)).normalized()
	model.basis = Basis.looking_at(face).scaled(Vector3.ONE * SIZE * lerpf(0.4, 1.0, out_k)); _bend()

func _bend() -> void:
	var a := root(); var d := global_position - face * -0.0 - face * 0.72; var up := a + Vector3.UP * (2.9 + 0.25 * (d - a).length()) * out_k; var mid := up.lerp(d - face * 1.8, 0.45)
	var mm := neck.multimesh; var n := mm.instance_count; var prev := a
	for i in n:
		var k := i / float(n - 1); var p := a.lerp(mid, k).lerp(mid.lerp(d, k), k); var q := (p - prev) if i > 0 else mid - a; prev = p
		var y := q.normalized() if q.length() > 0.01 else Vector3.UP; var x := y.cross(Vector3(0.3, 0.1, 1)).normalized(); var w := lerpf(1.70, 1.14, k) * (1.0 + 0.10 * (i % 2)); var len := maxf((d - a).length() / n * 2.4, w * 0.8)
		mm.set_instance_transform(i, Transform3D(Basis(x * w, y * len, x.cross(y) * w), p))
	neck.global_transform = Transform3D.IDENTITY

func damage(n: int, _dir: Vector3, src: String) -> void:
	if state in ["asleep", "dead"] or boss.state != "fight": return
	n = resolve(n, src); if n == 0: return
	hp -= n; model.once("hurt", 0.3); create_tween().tween_method(model.flash, 1.2, 0.0, 0.2); game.sfx("hit"); game.hitstop(0.05)
	Fx.burst(game.world, centre(), {"n": 22, "c": Elements.color(src) * 1.8, "v": 8.0, "size": 0.3, "life": 0.4})
	if hp <= 0:
		to = boss.global_position + boss.basis_to() * Vector3(signf(REST[kind].x) * 6.2, 0, 2.6 if REST[kind].x != 0 else 7.0); to.y = game.world.height(to.x, to.z); set_state("dead"); game.enemies.erase(self); if game.lock == self: game.lock = null
		boss.head_down(self)
