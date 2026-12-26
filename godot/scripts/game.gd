class_name Game
extends Node3D
## Rules, camera, saving and flow for the Whisperwood Glade preview.

const KEYS := {"fwd": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "jump": [KEY_SPACE], "attack": [KEY_J], "special": [KEY_K], "dodge": [KEY_SHIFT],
	"form0": [KEY_F, KEY_1], "form1": [KEY_Z, KEY_2], "form2": [KEY_X, KEY_3], "form3": [KEY_C, KEY_4], "pause": [KEY_ESCAPE, KEY_P], "start": [KEY_ENTER, KEY_SPACE], "quality": [KEY_G]}
const PAD := {"jump": JOY_BUTTON_A, "attack": JOY_BUTTON_X, "special": JOY_BUTTON_B, "dodge": JOY_BUTTON_RIGHT_SHOULDER, "form0": JOY_BUTTON_DPAD_DOWN, "form1": JOY_BUTTON_DPAD_LEFT, "form2": JOY_BUTTON_DPAD_UP, "form3": JOY_BUTTON_DPAD_RIGHT, "pause": JOY_BUTTON_START, "start": JOY_BUTTON_A}
var save_path := "user://glade.json"
var world: GladeWorld
var player: Player
var hud: Hud
var cam: Camera3D
var state := "title"
var cam_yaw := 0.0
var cam_pitch := -0.2
var cam_pos := Vector3.ZERO
var cam_dist := 4.9
var mouse_idle := 9.0
var shake_v := 0.0
var unlocked: Array = ["fenna"]
var got: Array = []
var flags := {}
var enemies: Array[Thornling] = []
var bolts: Array = []
var quality := 2
var touch_ui := false
var music: AudioStreamPlayer
var _snd := {}
var _loop_t := 0.0
var _t := 0.0
var _hs := 0.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	touch_ui = OS.has_feature("mobile") or "--touch" in OS.get_cmdline_user_args()
	_input_map(); get_tree().quit_on_go_back = false
	world = GladeWorld.new(); add_child(world); world.process_mode = Node.PROCESS_MODE_PAUSABLE
	player = Player.new(); add_child(player); player.process_mode = Node.PROCESS_MODE_PAUSABLE; player.setup(self); player.position = world.v3(world.d.spawn) + Vector3.UP * 0.4; player.safe = player.position; player.said.connect(func(s: String) -> void: hud.say(s))
	for p in world.d.enemies:
		var e := Thornling.new(); add_child(e); e.process_mode = Node.PROCESS_MODE_PAUSABLE; e.setup(self, world.v3(p)); enemies.append(e)
	cam = Camera3D.new(); cam.fov = 60; cam.far = 700; cam.near = 0.08; add_child(cam); cam.make_current(); cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	hud = Hud.new(); add_child(hud); hud.setup(self)
	music = AudioStreamPlayer.new(); var ms: AudioStreamOggVorbis = load("res://assets/audio/music_glade.ogg"); ms.loop = true; music.stream = ms; music.volume_db = -11; add_child(music); music.play()
	if touch_ui: quality = 0; Engine.max_fps = 60
	world.quality(quality); cam_pos = player.position + Vector3(0, 3, 6)

func _input_map() -> void:
	for a: String in KEYS:
		if not InputMap.has_action(a): InputMap.add_action(a, 0.25)
		for k in KEYS[a]: var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a, e)
		if PAD.has(a): var j := InputEventJoypadButton.new(); j.button_index = PAD[a]; InputMap.action_add_event(a, j)
	if not touch_ui: for m in [["attack", MOUSE_BUTTON_LEFT], ["special", MOUSE_BUTTON_RIGHT]]: var b := InputEventMouseButton.new(); b.button_index = m[1]; InputMap.action_add_event(m[0], b)
	for x in [["left", JOY_AXIS_LEFT_X, -1.0], ["right", JOY_AXIS_LEFT_X, 1.0], ["fwd", JOY_AXIS_LEFT_Y, -1.0], ["back", JOY_AXIS_LEFT_Y, 1.0]]: var q := InputEventJoypadMotion.new(); q.axis = x[1]; q.axis_value = x[2]; InputMap.action_add_event(x[0], q)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and state == "play" and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		cam_yaw -= e.relative.x * 0.0032; cam_pitch = clampf(cam_pitch - e.relative.y * 0.0026, -1.1, 0.45); mouse_idle = 0

func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_GO_BACK_REQUEST: if state in ["play", "pause"]: pause(state == "play"); return
	if w == NOTIFICATION_APPLICATION_PAUSED and state == "play": save(); pause(true); return
	if w == NOTIFICATION_APPLICATION_FOCUS_OUT and state == "play" and player and player.bot.is_empty(): pause(true)

func start(fresh: bool) -> void:
	if not fresh: load_game()
	state = "play"; if DisplayServer.get_name() != "headless" and not touch_ui: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	sfx("menuselect"); hud.title_card("Whisperwood Glade")
	hud.say("Thorn cages are holding the glade's creatures. Break them open with Wisp Bolts (%s)." % ("the Bolt button" if touch_ui else "left click") + "" if fresh else "Welcome back, Fenna.")

func pause(v: bool) -> void:
	state = "pause" if v else "play"; get_tree().paused = v; hud.show_pause(v)
	if DisplayServer.get_name() != "headless" and not touch_ui: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if v else Input.MOUSE_MODE_CAPTURED

func _process(dt: float) -> void:
	_t += dt; _loop_t = maxf(0, _loop_t - dt)
	if Input.is_action_just_pressed("pause") and state in ["play", "pause"]: pause(state == "play")
	if Input.is_action_just_pressed("quality") and state != "title": set_quality((quality + 1) % 3)
	if state == "play":
		for i in 4:
			if Input.is_action_just_pressed("form%d" % i): change(i)
		_items(); _hint()
	_bolts(dt); _camera(dt)
	world.grass_mat.set_shader_parameter("pusher", player.global_position)
	(world.get_node("Pollen") as Node3D).global_position = cam.global_position + Vector3(0, 1.5, 0)

func set_quality(q: int) -> void: quality = q; world.quality(q); hud.say("Graphics: " + ["Low", "Medium", "High"][q])

func change(i: int) -> void:
	var id: String = Forms.ORDER[i]
	if id != "fenna" and id == player.form: id = "fenna"
	if id in unlocked: player.set_form(id)
	else: sfx("menumove"); hud.say("That creature is still caged somewhere in the glade.")

func _camera(dt: float) -> void:
	shake_v = maxf(0, shake_v - dt * 0.9)
	if state == "title":
		var a := _t * 0.035 + 0.3; var c := Vector3(-3, 2.6, 24); a = sin(_t * 0.07) * 0.35; cam.look_at_from_position(c + Vector3(sin(a) * 15, 1.5 + sin(_t * 0.2) * 0.4, cos(a) * 15), c + Vector3(0, 1.8, -12)); return
	if touch_ui and hud.touch.look != Vector2.ZERO: cam_yaw -= hud.touch.look.x * 0.0062; cam_pitch = clampf(cam_pitch - hud.touch.look.y * 0.0046, -1.1, 0.45); hud.touch.look = Vector2.ZERO; mouse_idle = 0
	var js := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if js.length() > 0.18 and state == "play": cam_yaw -= js.x * dt * 2.8; cam_pitch = clampf(cam_pitch - js.y * dt * 1.9, -1.1, 0.45); mouse_idle = 0
	mouse_idle += dt; var s := player.S()
	# drift behind the runner when the player is not steering the camera
	if mouse_idle > 1.6 and player.speed_now > 2.5: cam_yaw = lerp_angle(cam_yaw, player.yaw, 1 - exp(-0.9 * dt)); cam_pitch = lerpf(cam_pitch, -0.22, 1 - exp(-0.7 * dt))
	cam_dist = lerpf(cam_dist, s.cam + (0.9 if player.charge_t > 0 else 0.0), 1 - exp(-4 * dt))
	var body := player.get_global_transform_interpolated().origin; var focus: Vector3 = body + Vector3.UP * s.eye; cam_pos = cam_pos.lerp(focus, 1 - exp(-16 * dt)) if cam_pos.distance_to(focus) < 6 else focus
	var dir := Basis.from_euler(Vector3(cam_pitch, cam_yaw, 0)) * Vector3(0, 0, 1); var want: Vector3 = cam_pos + dir * cam_dist
	var q := PhysicsRayQueryParameters3D.create(cam_pos, want + dir * 0.3, GladeWorld.SOLID); q.hit_from_inside = false; var h := get_world_3d().direct_space_state.intersect_ray(q)
	if h: want = cam_pos + dir * maxf(cam_pos.distance_to(h.position) - 0.3, 0.8)
	var g := world.height(want.x, want.z) + 0.3; if want.y < g and g - want.y < 3: want.y = g
	cam.look_at_from_position(want, cam_pos + dir * -2.0)
	if shake_v > 0: cam.position += Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * shake_v * 0.5
	cam.fov = lerpf(cam.fov, 70.0 if player.charge_t > 0 else 60.0, 1 - exp(-6 * dt)); hud.underwater(cam.position.y < -0.02 and absf(cam.position.x - 42) < 23 and absf(cam.position.z - 10) < 25)

func act(n: String) -> String: return "the %s button" % n if touch_ui else "right click"

func shake(v: float) -> void: shake_v = maxf(shake_v, v)
func hitstop(s: float) -> void:
	if Engine.time_scale < 1: return
	Engine.time_scale = 0.08; get_tree().create_timer(s, true, false, true).timeout.connect(func() -> void: Engine.time_scale = 1.0)

func sfx(n: String, db := -6.0) -> void:
	if not _snd.has(n): _snd[n] = load("res://assets/audio/%s.wav" % n)
	var p := AudioStreamPlayer.new(); p.stream = _snd[n]; p.volume_db = db - 4; p.pitch_scale = randf_range(0.95, 1.05); add_child(p); p.play(); p.finished.connect(p.queue_free)
func sfx_loop(n: String, every: float) -> void: if _loop_t <= 0: _loop_t = every; sfx(n, -10)

func nearest_enemy(p: Vector3, r: float, f: Vector3) -> Thornling:
	var best: Thornling = null; var bd := r
	for e in enemies:
		if not is_instance_valid(e) or e.state == "dead": continue
		var d := e.global_position - p; var l := d.length()
		if l < bd and (l < 2.5 or d.normalized().dot(f) > 0.25): bd = l; best = e
	return best

func nearest_cage(p: Vector3, r: float, f: Vector3) -> Vector3:
	for k in world.cages:
		var d: Vector3 = world.cages[k].position - p
		if d.length() < r and d.normalized().dot(f) > 0.5: return world.cages[k].position + Vector3.UP * 1.2
	return Vector3.INF

func shoot(p: Vector3, f: Vector3, kind: String, tgt: Vector3) -> void:
	var c: Color = Color(1.0, 0.85, 0.4) if kind == "fenna" else Color(0.4, 0.9, 1.0); var n := Node3D.new(); add_child(n); n.global_position = p
	var m := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(0.9, 0.9); var mt := Fx.mat(true); mt.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; mt.albedo_color = Color(c.r * 2, c.g * 2, c.b * 2); q.material = mt; m.mesh = q; n.add_child(m)
	var tr := Fx.particles({"n": 26, "once": false, "life": 0.4, "c": Color(c.r * 1.6, c.g * 1.6, c.b * 1.6), "c2": c, "v": 0.6, "g": Vector3.ZERO, "size": 0.28, "r": 0.05}); n.add_child(tr)
	var l := OmniLight3D.new(); l.light_color = c; l.omni_range = 5; l.light_energy = 1.6; n.add_child(l)
	var dir := (tgt + Vector3.UP * 0.7 * float(tgt.y < p.y) - p).normalized() if tgt != Vector3.INF else (f + Vector3.UP * 0.03).normalized()
	bolts.append({"n": n, "v": dir * 21, "t": 1.1, "k": kind})

func _bolts(dt: float) -> void:
	if get_tree().paused: return
	for b in bolts.duplicate():
		b.t -= dt; var p: Vector3 = b.n.global_position; var e := nearest_enemy(p, 5.0, b.v.normalized())
		if e: b.v = (b.v as Vector3).lerp((e.global_position + Vector3.UP * 0.7 - p).normalized() * 21, 1 - exp(-9 * dt))
		var to: Vector3 = p + b.v * dt; var dead: bool = b.t <= 0
		if e and e.global_position.distance_to(to - Vector3.UP * 0.7) < 1.0: e.damage(1, b.v.normalized(), b.k); dead = true
		else:
			var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, to, GladeWorld.SOLID))
			if h:
				dead = true; to = h.position; var o: Object = h.collider
				if o.has_meta("kind"):
					match o.get_meta("kind"):
						"cage": hit_cage(o, 1)
						"ice": hud.say("The ice does not even crack. It needs real heat.")
						"cracked": hud.say("The rock is cracked, but a bolt is too light. Something heavy could smash it.")
		b.n.global_position = to
		if dead: Fx.sparkle(world, to, Color(1, 0.85, 0.4) if b.k == "fenna" else Color(0.4, 0.9, 1), 12); b.n.queue_free(); bolts.erase(b)

func hit_cage(o: Object, n: int) -> void:
	var hp: int = o.get_meta("hp") - n; o.set_meta("hp", hp); sfx("hit"); shake(0.1)
	var t := create_tween(); t.tween_property(o, "scale", Vector3(1.06, 0.94, 1.06), 0.05); t.tween_property(o, "scale", Vector3.ONE, 0.1)
	if hp <= 0: rescue(o.get_meta("form"))

func rescue(id: String, quiet := false) -> void:
	world.open_cage(id)
	if id in unlocked: return
	unlocked.append(id)
	if quiet: return
	sfx("rescue"); shake(0.3); var s: Dictionary = Forms.S[id]; hud.banner("%s joins you!" % s.title, "%s. %s to transform." % [s.hint, "Tap the portrait" if touch_ui else "Press " + {"stonehorn": "Z", "emberclaw": "X", "tidefin": "C"}[id]], s.color); save()

func strike(c: Vector3, r: float, n: int, dir: Vector3, kind: String) -> void:
	for e in enemies:
		if is_instance_valid(e) and e.state != "dead" and (e.global_position + Vector3.UP * 0.6).distance_to(c) < r + 0.5: e.damage(n, dir, kind)
	for k in world.cages.keys():
		var b: Node3D = world.cages[k]
		if Vector2(b.position.x - c.x, b.position.z - c.z).length() < r + 1.7 and absf(b.position.y - c.y) < 3 and not b.has_meta("cd"): b.set_meta("cd", 1); get_tree().create_timer(0.3).timeout.connect(func() -> void: if is_instance_valid(b): b.remove_meta("cd")); hit_cage(b, n)

func burn(c: Vector3, r: float, dir: Vector3, dt: float) -> void:
	for e in enemies:
		if is_instance_valid(e) and e.state != "dead" and e.burn <= 0 and (e.global_position + Vector3.UP * 0.6).distance_to(c) < r: e.burn = 0.3; e.damage(1, dir, "fire")
	if is_instance_valid(world.ice) and Vector2(world.ice.position.x - c.x, (world.ice.position.z - c.z) * 0.45).length() < r:
		sfx_loop("melt", 0.3)
		if world.melt_ice(dt): flags.ice = true; sfx("melt"); hud.say("The ice wall is gone. A shrine lies behind the ridge."); save()

func wall_broken() -> void:
	if flags.has("wall"): return
	flags.wall = true; world.break_wall(); sfx("break", 0); shake(0.7); hitstop(0.08); hud.say("The way into the hollow is open!"); save()

func enemy_down(e: Thornling) -> void: enemies.erase(e); player.energy = 1.0; if player.hp < player.max_hp: player.hp += 1

func _items() -> void:
	var c := player.global_position + Vector3.UP * 0.7
	for i in world.motes.size():
		var m := world.motes[i]
		if is_instance_valid(m) and m.position.distance_to(c) < 1.45: got.append(i); m.queue_free(); sfx("collect"); Fx.sparkle(world, m.position, Color(1, 0.8, 0.3), 16); player.energy = minf(1, player.energy + 0.3); hud.mote_pop(); if got.size() == world.motes.size(): player.max_hp += 2; player.hp = player.max_hp; hud.banner("Every glimmer mote found!", "Fenna gains a heart.", Color(1, 0.8, 0.3)); save()
	if is_instance_valid(world.heartstone) and world.heartstone.position.distance_to(c) < 1.7: win()

func win() -> void:
	if flags.has("won"): return
	flags.won = true; Fx.sparkle(world, world.heartstone.position, Color(0.5, 1, 0.6), 90); Fx.ring(world, world.heartstone.position, Color(0.5, 1, 0.6), 7.0); world.heartstone.queue_free(); world.heartstone = null; sfx("heartstone", 0); shake(0.4); player.hp = player.max_hp
	hud.banner("Forest Heartstone recovered!", "That is the end of this preview. Keep exploring if you like.", Color(0.5, 1, 0.6)); save()

func fainted() -> void:
	state = "faint"; sfx("enemydie"); hud.fade(func() -> void: player.hp = player.max_hp; player.set_form("fenna", false); player.global_position = world.v3(world.d.spawn) + Vector3.UP * 0.4; player.velocity = Vector3.ZERO; player.reset_physics_interpolation(); cam_yaw = 0; player.yaw = 0; player.invuln = 2; state = "play")

var _hint_t := 0.0
func _hint() -> void:
	_hint_t -= get_process_delta_time(); if _hint_t > 0: return
	var p := player.global_position
	for h in [["ice", world.d.ice, 8.0, "emberclaw", "A wall of ice seals this gap. Flame would melt it.", "Hold %s to breathe flame on the ice." % act("Flame")], ["wall", world.d.cracked, 9.0, "stonehorn", "This rock is cracked right through. A heavy charge would break it.", "Use %s on the cracked rock." % act("Charge")], ["dive", [38, 0, 10], 9.0, "tidefin", "The cliff stands right in the pond. There must be a gap below the water.", "Use %s to dive, then swim under the arch." % act("Dive")]]:
		if flags.has(h[0]) or flags.has("hint_" + h[0] + str(h[3] in unlocked)): continue
		if Vector2(p.x - h[1][0], p.z - h[1][2]).length() < h[2]: flags["hint_" + h[0] + str(h[3] in unlocked)] = true; hud.say(h[5] if h[3] in unlocked else h[4]); _hint_t = 4; return

func save() -> void:
	if save_path == "": return
	var f := FileAccess.open(save_path, FileAccess.WRITE); if f: var p := player.safe; f.store_string(JSON.stringify({"v": 1, "unlocked": unlocked, "motes": got, "flags": flags, "pos": [p.x, p.y, p.z], "hp": player.hp}))
func has_save() -> bool: return FileAccess.file_exists(save_path)
func load_game() -> void:
	var s: Variant = JSON.parse_string(FileAccess.get_file_as_string(save_path)); if not s is Dictionary: return
	for id in s.unlocked: if id != "fenna": rescue(id, true)
	for i in s.motes: got.append(int(i)); if is_instance_valid(world.motes[int(i)]): world.motes[int(i)].queue_free()
	flags = s.flags; if got.size() == world.motes.size(): player.max_hp += 2
	if flags.has("wall") and world.cracked: world.cracked.queue_free(); world.cracked = null
	if flags.has("ice") and world.ice: world.ice.queue_free(); world.ice = null
	if flags.has("won") and world.heartstone: world.heartstone.queue_free(); world.heartstone = null
	player.global_position = world.v3(s.pos) + Vector3.UP * 0.5; player.safe = player.global_position; player.hp = clampi(int(s.hp), 2, player.max_hp); player.reset_physics_interpolation()
