class_name Villager
extends Node3D
## One of Rootholm's people: strolls between a few places, works, looks up when Fenna comes near and stops to talk.

const WHO := {
	"olm": {"name": "Olm", "color": Color(0.75, 0.90, 0.50), "tall": 1.75, "at": [[2.8, 3.8]], "does": "idle", "speed": 0.8},
	"tansy": {"name": "Tansy", "color": Color(1.0, 0.78, 0.35), "tall": 1.55, "at": [[-25.0, 17.2], [-24.6, 25.0], [-20.4, 14.4]], "does": "work", "speed": 1.1},
	"grumble": {"name": "Grumble", "color": Color(1.0, 0.55, 0.35), "tall": 1.7, "at": [[20.2, -14.2], [18.4, -17.6]], "does": "work", "speed": 0.9},
	"nib": {"name": "Nib", "color": Color(0.60, 0.85, 1.0), "tall": 1.0, "at": [[-9.6, 6.4], [-5.0, 10.4], [4.6, 11.8], [-10.8, 10.6]], "does": "fidget", "speed": 2.6},
	"pearl": {"name": "Pearl", "color": Color(0.80, 0.70, 1.0), "tall": 1.55, "at": [[19.6, 22.0], [18.2, 26.2]], "does": "idle", "speed": 0.9},
}
var game: Game
var id := ""
var model: CharModel
var yaw := PI
var state := "idle"  # idle, walk, talk, hide
var t := 0.0
var stop := 0
var greeted := false
var mark := Label3D.new()
var sign_ := Label3D.new()

func setup(g: Game, id_: String) -> void:
	game = g; id = id_; var w: Dictionary = WHO[id]; model = CharModel.make(id); add_child(model); t = randf_range(3, 7); place(w.at[0][0], w.at[0][1])
	var b := StaticBody3D.new(); b.collision_layer = GladeWorld.BLOCK; b.collision_mask = 0; var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 0.42; s.height = maxf(w.tall, 1.0); c.shape = s; c.position.y = s.height * 0.5; b.add_child(c); add_child(b)
	for q: Array in [[mark, 150, w.tall + 0.75], [sign_, 64, w.tall + 0.35]]: var l: Label3D = q[0]; l.font = g.hud.fancy if g.hud else load("res://assets/fonts/berkshire-swash-latin-400-normal.woff2"); l.font_size = q[1]; l.outline_size = 18; l.pixel_size = 0.0045; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.outline_modulate = Color(0.05, 0.08, 0.1, 0.9); l.position.y = q[2]; add_child(l)
	sign_.text = w.name; sign_.modulate = (w.color as Color).lightened(0.4); mark.modulate = Color(1, 0.82, 0.25)

func place(x: float, z: float) -> void: position = game.world.ground(x, z); reset_physics_interpolation()
func turn(to: Vector3, dt: float) -> void: var d := to - global_position; d.y = 0; if d.length() > 0.1: yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1 - exp(-7 * dt))
func act(clip: String, secs: float) -> void: model.once(clip, secs)

func _greet() -> void: if not greeted: greeted = true; act("wave", 1.6)

func _physics_process(dt: float) -> void:
	var pl := game.player.global_position; var far := global_position.distance_to(pl); visible = far < 75; var w: Dictionary = WHO[id]; t -= dt
	var m := game.quests.mark(id) if state != "talk" else ""; mark.text = m; mark.position.y = w.tall + 0.8 + sin(Time.get_ticks_msec() * 0.004) * 0.08; mark.visible = far < 45 and game.state != "scene"; sign_.visible = far < 9 and state != "talk" and game.state != "scene"
	match state:
		"talk": turn(pl, dt); model.look(pl + Vector3.UP * 1.2, dt)
		"hide":
			mark.visible = false; sign_.visible = false; model.loop("fidget"); model.look(pl + Vector3.UP, dt)
			if t < 0: t = randf_range(2.6, 4.0); if far < 16: game.sfx("shimmer", -10); game.label(global_position + Vector3.UP * 1.5, "tee hee", w.color)
		"walk":
			var q: Array = w.at[stop]; var to := Vector3(q[0], 0, q[1]); var d := to - global_position; d.y = 0; turn(to, dt); var ahead := pl - global_position; ahead.y = 0
			if d.length() < 0.3: state = "idle"; t = randf_range(6, 12)
			elif ahead.length() < 1.3 and ahead.normalized().dot(d.normalized()) > 0.3: model.loop("idle")  # wait for Fenna to step aside
			else: var v: Vector3 = d.normalized() * w.speed * dt; var p := global_position + v; global_position = game.world.ground(p.x, p.z); model.loop("run" if w.speed > 2 else "walk", 1.0)
			model.look(pl + Vector3.UP * 1.2 if far < 6 else Vector3.INF, dt)
		_:
			if far < 4.5: turn(pl, dt); model.look(pl + Vector3.UP * 1.2, dt); model.loop("idle"); t = maxf(t, 2.0); _greet()
			else:
				model.look(pl + Vector3.UP if far < 9 else Vector3.INF, dt); if far > 14: greeted = false
				model.loop(w.does if stop == 0 or id == "nib" else "idle"); if t < 0: stop = (stop + 1) % w.at.size(); t = 5.0; if w.at.size() > 1: state = "walk"
	model.rotation.y = yaw
