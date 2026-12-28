class_name GlowBug
extends Node3D
## A floating glow that changes colour. Creatures eat it to grow; Fenna gathers it round her until she summons or changes.

var game: Game
var home: Vector3
var state := "free"  # free, trail (circling Fenna), eaten
var fixed := -1  # spot number for the ones that live in the glade
var age := randf() * 9.0
var eater: Node3D
var eat_t := 0.0
var eat_id := ""
var from := Vector3.ZERO
var orb := StandardMaterial3D.new()
var halo: StandardMaterial3D
var wings: Array[MeshInstance3D] = []

func setup(g: Game, p: Vector3, spot := -1) -> void:
	game = g; home = p; fixed = spot; position = p
	var s := MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 0.10; sp.height = 0.20; sp.radial_segments = 10; sp.rings = 5; orb.emission_enabled = true; orb.emission_energy_multiplier = 2.2; sp.material = orb; s.mesh = sp; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(s)
	halo = Fx.mat(true); halo.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; halo.vertex_color_use_as_albedo = false; var h := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(0.9, 0.9); q.material = halo; h.mesh = q; h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(h)
	for sx: float in [-1.0, 1.0]:
		var w := MeshInstance3D.new(); var wq := QuadMesh.new(); wq.size = Vector2(0.24, 0.13); wq.center_offset = Vector3(0.13 * sx, 0, 0); var wm := Fx.mat(true); wm.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; wm.vertex_color_use_as_albedo = false; wm.cull_mode = BaseMaterial3D.CULL_DISABLED; wm.albedo_color = Color(1, 1, 1, 0.8); wq.material = wm; w.mesh = wq; w.position.y = 0.06; w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(w); wings.append(w)

func eaten_by(n: Node3D, id: String, delay := 0.0) -> void: state = "eaten"; eater = n; eat_id = id; eat_t = -delay; from = global_position

func _process(dt: float) -> void:
	if get_tree().paused: return
	age += dt; var c := Color.from_hsv(fmod(age * 0.22, 1.0), 0.62, 1.0); orb.albedo_color = c; orb.emission = c; halo.albedo_color = Color(c, 0.6)
	for i in 2: wings[i].rotation.z = sin(age * 38) * 0.7 * (1 if i else -1)
	match state:
		"free": position = home + Vector3(sin(age * 0.9) * 0.6, sin(age * 1.7) * 0.22, cos(age * 0.7) * 0.6); rotation.y = age
		"trail":
			var a := age * 1.5; global_position = global_position.lerp(game.player.global_position + Vector3(cos(a) * 1.05, 1.15 + sin(age * 2.3) * 0.35, sin(a) * 1.05), 1 - exp(-6 * dt))
		"eaten":
			if not is_instance_valid(eater): state = "free"; home = global_position; return
			eat_t += dt * 2.6; if eat_t < 0: return
			var k := clampf(eat_t, 0, 1); var to := eater.global_position + Vector3.UP * 0.9; var sw := (1 - k) * 0.9
			global_position = from.lerp(to, k * k) + Vector3(cos(k * 9) * sw, sin(k * PI) * 0.6, sin(k * 9) * sw)
			if k >= 1: Fx.sparkle(game.world, to, c, 14); game.feed(eat_id, eater); queue_free()
