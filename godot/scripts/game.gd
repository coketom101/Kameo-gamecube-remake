class_name Game
extends Node3D
## Rules, camera, saving and flow. One region is loaded at a time; the waygates lead from one to the other.

const KEYS := {"fwd": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "jump": [KEY_SPACE], "attack": [KEY_J], "special": [KEY_K], "dodge": [KEY_SHIFT],
	"form0": [KEY_F, KEY_1], "form1": [KEY_Z, KEY_2], "form2": [KEY_X, KEY_3], "form3": [KEY_C, KEY_4], "pouch": [KEY_Q], "team": [KEY_G], "swap": [KEY_N], "fuse": [KEY_H], "page": [KEY_T], "lock": [KEY_TAB, KEY_R], "catch": [KEY_E], "power": [KEY_V], "ultra": [KEY_B], "book": [KEY_M], "pause": [KEY_ESCAPE, KEY_P], "start": [KEY_ENTER, KEY_SPACE], "quality": [KEY_F9]}
const PAD := {"jump": JOY_BUTTON_A, "attack": JOY_BUTTON_X, "special": JOY_BUTTON_B, "dodge": JOY_BUTTON_RIGHT_SHOULDER, "form0": JOY_BUTTON_DPAD_DOWN, "form1": JOY_BUTTON_DPAD_LEFT, "form2": JOY_BUTTON_DPAD_UP, "form3": JOY_BUTTON_DPAD_RIGHT, "pouch": JOY_BUTTON_LEFT_SHOULDER, "page": JOY_BUTTON_BACK, "lock": JOY_BUTTON_RIGHT_STICK, "catch": JOY_BUTTON_Y, "team": JOY_BUTTON_LEFT_STICK, "pause": JOY_BUTTON_START, "start": JOY_BUTTON_A}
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
var enemies: Array[Foe] = []
var bolts: Array = []
var out: Array[Companion] = []  # creatures thrown from the pouch, two at most
var bugs: Array[GlowBug] = []
var caught := {}  # wild kinds in the pouch: kind -> times caught
var grow := {}  # creature -> glow eaten
var lock: Foe
var boss: Bramblemaw
var golem: PrismGolem
var karst: Karstback
var dusk: Duskwarden
var quests := Quests.new(self)
var bonds := Bonds.new(self)
var story := Story.new(self)
var team_t := -1.0  # the left stick is down: a press is a team attack, holding it is a fusion
var folk: Array[Villager] = []
var chat := {}  # the conversation in progress
var gate_cd := 0.0  # a waygate rests for a moment after someone has come through
var foe_boss: Node3D  # whichever boss is awake
var darts: Array = []
var bomb: Node3D
var cap := {}  # the catch in progress
var respawn: Array = []
var pouch_t := -1.0
var wild_i := 0
var page := 0
var _told := {}
var quality := 2
var touch_ui := false
const TUNES := {"title": -9.0, "glade": -12.0, "quiet": -11.0, "canyon": -11.0, "deep": -10.0, "ruins": -10.0, "village": -11.0, "battle": -10.0, "boss": -7.0}
var tunes := {}
var tune := ""
var _heat := 0.0
var _snd := {}
var _loop_t := 0.0
var _t := 0.0
var _hs := 0.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	touch_ui = OS.has_feature("mobile") or "--touch" in OS.get_cmdline_user_args()
	_input_map(); get_tree().quit_on_go_back = false
	player = Player.new(); _enter("glade"); add_child(player); player.process_mode = Node.PROCESS_MODE_PAUSABLE; player.setup(self); player.position = world.v3(world.d.spawn) + Vector3.UP * 0.4; player.safe = player.position; player.said.connect(func(s: String) -> void: hud.say(s))
	_people()
	cam = Camera3D.new(); cam.fov = 60; cam.far = 700; cam.near = 0.08; add_child(cam); cam.make_current(); cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	hud = Hud.new(); add_child(hud); hud.setup(self)
	for n: String in TUNES:
		var a := AudioStreamPlayer.new(); var ms: AudioStreamOggVorbis = load("res://assets/audio/music_%s.ogg" % n); ms.loop = true; a.stream = ms; a.volume_db = -60; add_child(a); tunes[n] = a
	if touch_ui: quality = 0; Engine.max_fps = 60
	world.quality(quality); cam_pos = player.position + Vector3(0, 3, 6)

## Loads a region in place of the one we are in.
func _enter(id: String) -> void:
	if world: world.queue_free()
	world = GladeWorld.make(id); add_child(world); move_child(world, 0); world.process_mode = Node.PROCESS_MODE_PAUSABLE

## Everything that lives in the region.
func _people() -> void:
	for p in world.d.get("enemies", []): spawn_foe("thornling", world.v3(p))
	for q in world.wild: spawn_foe(q[0], world.ground(q[1], q[2]))
	for i in world.bugs_at.size(): spawn_bug(world.ground(world.bugs_at[i][0], world.bugs_at[i][1]) + Vector3.UP * 1.25, i)
	if world.region == "glade":
		boss = Bramblemaw.new(); add_child(boss); boss.process_mode = Node.PROCESS_MODE_PAUSABLE; boss.setup(self, world.ground(GladeWorld.BOSS[0], GladeWorld.BOSS[1]))
		golem = PrismGolem.new(); add_child(golem); golem.process_mode = Node.PROCESS_MODE_PAUSABLE; golem.setup(self, world.ground(GladeWorld.GOLEM[0], GladeWorld.GOLEM[1]))
	elif world.region == "ruins": dusk = Duskwarden.new(); add_child(dusk); dusk.process_mode = Node.PROCESS_MODE_PAUSABLE; dusk.setup(self, world.ground(RuinsWorld.ARENA[0], RuinsWorld.ARENA[1]))
	elif world.region == "village":
		for id: String in Villager.WHO: var v := Villager.new(); add_child(v); v.process_mode = Node.PROCESS_MODE_PAUSABLE; v.setup(self, id); folk.append(v)
	elif world.region == "canyon": karst = Karstback.new(); add_child(karst); karst.process_mode = Node.PROCESS_MODE_PAUSABLE; karst.setup(self, world.ground(CanyonWorld.ARENA[0], CanyonWorld.ARENA[1]))

## Through a waygate: the old region goes, the new one comes, and what was done there before is done again.
func travel(id: String) -> void:
	if state != "play": return
	state = "travel"; player.velocity = Vector3.ZERO; if player.form != "fenna": player.set_form("fenna")
	sfx("gate", 2); hud.flash(Color(0.4, 0.9, 1.0)); hud.fade(func() -> void: move_to(id); state = "play"; hud.title_card(world.title); save())
func move_to(id: String) -> void:
	bonds.reset()
	for c in out.duplicate(): recall(c, false)
	for l: Array in [enemies, bugs]: for n in l: if is_instance_valid(n): n.queue_free()
	for b in bolts: b.n.queue_free()
	for q in darts: q.n.queue_free()
	for b: Node in [boss, golem, karst, dusk, bomb]: if b and is_instance_valid(b): remove_child(b); b.queue_free()  # at once, or a boss wakes for a last frame
	for v in folk: v.queue_free()
	folk.clear(); var follow := trail(); enemies.clear(); bugs.clear(); bolts.clear(); darts.clear(); respawn.clear(); boss = null; golem = null; karst = null; dusk = null; bomb = null; foe_boss = null; lock = null
	var was := world.region; _enter(id); _people(); restore(); world.quality(quality); gate_cd = 3.0
	var from: Array = world.gates.filter(func(q: Dictionary) -> bool: return q.to == was); var gt: Dictionary = from[0] if not from.is_empty() else world.gates[0]; var to: Vector3 = gt.out; player.global_position = gt.p + to * 3.4 + Vector3.UP * 0.5; player.velocity = Vector3.ZERO; player.safe = player.global_position; player.yaw = atan2(-to.x, -to.z); cam_yaw = player.yaw; cam_pos = player.global_position; player.reset_physics_interpolation(); for i in follow: spawn_bug(player.global_position).state = "trail"

## Puts a freshly loaded region into the state the save says it is in.
func restore() -> void:
	for id: String in unlocked: if world.cages.has(id): world.open_cage(id)
	for i: int in got: var k := i - world.mote_base; if k >= 0 and k < world.motes.size() and is_instance_valid(world.motes[k]): world.motes[k].queue_free()
	if world.region == "glade":
		if flags.has("maw"): boss.state = "done"; for h in boss.heads: h.queue_free()
		if flags.has("maw"): boss.heads.clear(); boss.body.scale = Vector3(1.0, 0.45, 1.0) * Bramblemaw.BIG
		if flags.has("golem"): golem.finish()
		if flags.has("gloom"): world.moon.visible = false
		if flags.has("wall") and world.cracked: world.cracked.queue_free(); world.cracked = null
		if flags.has("ice") and world.ice: world.ice.queue_free(); world.ice = null
	elif world.region == "ruins":
		var rw := world as RuinsWorld
		if flags.has("grown"): rw.grow(true)
		if flags.has("storm"): rw.storm_open(true); for r: Dictionary in rw.rods: r.t = 999.0; r.fx.emitting = true
		if flags.has("dusk"): dusk.finish(); rw.heartstone.visible = true; rw.kindle_all()
	elif world.region == "village": quests.restore()
	else:
		var cw := world as CanyonWorld
		if flags.has("stakes") and cw.palisade: cw.palisade.queue_free(); cw.palisade = null
		if flags.has("sungate"): cw.open_gate(true)
		for i in cw.vents.size(): if flags.has("vent%d" % i): cw.shut_vent(i, true)
		if flags.has("karst"): karst.finish(); cw.heartstone.visible = true
	if flags.has(world.won_flag) and world.heartstone: world.heartstone.queue_free(); world.heartstone = null
	world.gates_awake(flags); _hearts()

## Hearts earned so far: four to start with, one for each boss, the moonseed and each region's full set of motes.
func _hearts() -> void:
	player.max_hp = 8
	for k in ["maw", "golem", "gloom", "karst", "dusk", "all0", "all100", "all200", "all300", "q_mill_done", "q_tree_done"]: if flags.has(k): player.max_hp += 2
func motes_here() -> int: return got.filter(func(i: int) -> bool: return i >= world.mote_base and i < world.mote_base + 100).size()

## Which music fits: a boss, a fight close by, the high quiet plateau or the open glade. The tunes fade into each other.
func _music(dt: float) -> void:
	var fighting := false
	for e in enemies: if is_instance_valid(e) and e is Thornling and e.state in ["chase", "erupt", "lunge", "hurt"] and e.global_position.distance_to(player.global_position) < 13: fighting = true; break
	_heat = 5.0 if fighting else maxf(0, _heat - dt)
	var want := "title" if state == "title" else ("boss" if foe_boss else ("battle" if _heat > 0 else world.mood(player.global_position)))
	if want != tune: tune = want; if tunes[tune].stream_paused or not tunes[tune].playing: tunes[tune].stream_paused = false; if not tunes[tune].playing: tunes[tune].play()
	for n: String in tunes:
		var a: AudioStreamPlayer = tunes[n]; var top: float = TUNES[n] - (8.0 if state == "pause" else 0.0); a.volume_db = move_toward(a.volume_db, top if n == tune else -60.0, dt * (60.0 if n == tune and a.volume_db < -24 else 22.0))
		if n != tune and a.volume_db <= -59 and a.playing: a.stream_paused = true

func after(s: float, f: Callable) -> void: get_tree().create_timer(maxf(s, 0.01), false).timeout.connect(f)
## A word that floats up from a creature: a level gained, the name of a power.
func label(p: Vector3, t: String, c: Color) -> void:
	var l := Label3D.new(); l.text = t; l.font = hud.fancy; l.font_size = 72; l.outline_size = 22; l.pixel_size = 0.0065; l.modulate = c.lightened(0.5); l.outline_modulate = Color(0.05, 0.08, 0.1, 0.9); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.fixed_size = false; world.add_child(l); l.global_position = p; l.scale = Vector3.ONE * 0.3
	var tw := l.create_tween(); tw.tween_property(l, "scale", Vector3.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); tw.parallel().tween_property(l, "global_position:y", p.y + 0.9, 1.3); tw.tween_property(l, "modulate:a", 0.0, 0.35); tw.parallel().tween_property(l, "outline_modulate:a", 0.0, 0.35); tw.tween_callback(l.queue_free)
## The ground lights up where a boss is about to hit.
func warn(p: Vector3, r: float) -> void:
	sfx("lockon", -6); for i in 3: after(i * 0.13, func() -> void: Fx.ring(world, p + Vector3.UP * 0.15, Color(1.4, 0.4, 0.2), r))
## A splinter thrown by a boss.
func spit(p: Vector3, v: Vector3, c: Color, up := 0.8) -> void:
	var n := Node3D.new(); add_child(n); n.global_position = p; var m := MeshInstance3D.new(); m.mesh = world.prop("heartstone"); m.scale = Vector3(0.45, 0.8, 0.45); m.rotation = Vector3(PI / 2, atan2(v.x, v.z), 0); var cm := ShaderMaterial.new(); cm.shader = load("res://shaders/crystal.gdshader"); cm.set_shader_parameter("color", Color(c, 1)); cm.set_shader_parameter("glow", 1.2); m.material_override = cm; n.add_child(m)
	n.add_child(Fx.particles({"n": 12, "once": false, "life": 0.35, "c": c, "c2": c, "v": 0.4, "g": Vector3.ZERO, "size": 0.35, "r": 0.1})); darts.append({"n": n, "v": v, "t": 2.0, "c": c, "up": up})
func _darts(dt: float) -> void:
	for s in darts.duplicate():
		s.t -= dt; s.n.global_position += s.v * dt; var p: Vector3 = s.n.global_position; p.y = lerpf(p.y, world.height(p.x, p.z) + s.up, 0.4) if absf(p.y - world.height(p.x, p.z)) < 3 else p.y; s.n.global_position = p; var d := player.global_position + Vector3.UP * 0.8 - p; var hit := Vector2(d.x, d.z).length() < 0.85 and absf(d.y) < 1.1
		if hit: player.hurt(1, p)
		if hit or s.t <= 0: Fx.sparkle(world, p, s.c, 14); s.n.queue_free(); darts.erase(s)

func _input_map() -> void:
	for a: String in KEYS:
		if not InputMap.has_action(a): InputMap.add_action(a, 0.25)
		for k in KEYS[a]: var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a, e)
		if PAD.has(a): var j := InputEventJoypadButton.new(); j.button_index = PAD[a]; InputMap.action_add_event(a, j)
	if not touch_ui: for m in [["attack", MOUSE_BUTTON_LEFT], ["special", MOUSE_BUTTON_RIGHT], ["power", MOUSE_BUTTON_MIDDLE]]: var b := InputEventMouseButton.new(); b.button_index = m[1]; InputMap.action_add_event(m[0], b)
	for x in [["left", JOY_AXIS_LEFT_X, -1.0], ["right", JOY_AXIS_LEFT_X, 1.0], ["fwd", JOY_AXIS_LEFT_Y, -1.0], ["back", JOY_AXIS_LEFT_Y, 1.0], ["power", JOY_AXIS_TRIGGER_RIGHT, 1.0], ["ultra", JOY_AXIS_TRIGGER_LEFT, 1.0]]: var q := InputEventJoypadMotion.new(); q.axis = x[1]; q.axis_value = x[2]; InputMap.action_add_event(x[0], q)

## Magmaback's bomb: a short fuse, then a blast that cracks any shell and any weak wall.
func lay_bomb(p: Vector3) -> void:
	bomb = Node3D.new(); add_child(bomb); p.y = world.height(p.x, p.z) if absf(world.height(p.x, p.z) - p.y) < 1.5 else p.y; bomb.global_position = p + Vector3.UP * 0.4; sfx("land")
	var m := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 0.42; s.height = 0.84; var sm := StandardMaterial3D.new(); sm.albedo_texture = world.tex("rock"); sm.uv1_triplanar = true; sm.albedo_color = Color(0.45, 0.36, 0.34); sm.emission_enabled = true; sm.emission = Color(1, 0.35, 0.05); s.material = sm; m.mesh = s; bomb.add_child(m)
	var f := Fx.particles({"n": 24, "once": false, "life": 0.4, "c": Color(2.4, 1.6, 0.6), "c2": Color(1.6, 0.4, 0.1), "v": 2.0, "g": Vector3(0, 3, 0), "size": 0.25, "r": 0.06}); f.position.y = 0.45; bomb.add_child(f); var l := OmniLight3D.new(); l.light_color = Color(1, 0.5, 0.2); l.omni_range = 5; bomb.add_child(l)
	var t := bomb.create_tween(); t.tween_method(func(k: float) -> void: var w := 0.5 + 0.5 * sin(k * k * 60.0); sm.emission_energy_multiplier = 0.4 + 3.0 * w * k; l.light_energy = 1 + 3 * w * k; m.scale = Vector3.ONE * (1 + 0.16 * w * k), 0.0, 1.0, 1.5); t.tween_callback(_blast)
func _blast() -> void:
	var p := bomb.global_position; bomb.queue_free(); bomb = null; sfx("break", 4); shake(0.8); hitstop(0.06)
	for i in 3: Fx.ring(world, p + Vector3.UP * i * 0.4, Color(1, 0.7, 0.3, 0.9), 6.5 - i)
	Fx.burst(world, p, {"n": 90, "c": Color(2.6, 1.5, 0.5), "c2": Color(1.4, 0.3, 0.05), "v": 13.0, "damp": 7.0, "size": 1.1, "life": 0.7, "light": 8.0}); Fx.dust(world, p, 34, 2.6)
	for e in enemies.duplicate(): if is_instance_valid(e) and e.state != "dead" and e.centre().distance_to(p) < 4.6 + e.rad: e.damage(6 + stage("magmaback") * 2, (e.centre() - p).normalized(), "bomb")
	for k in world.cages.keys(): if world.cages[k].position.distance_to(p) < 5: hit_cage(world.cages[k], 3)
	if is_instance_valid(world.cracked) and Vector2(world.cracked.position.x - p.x, world.cracked.position.z - p.z).length() < 6.0 and absf(world.cracked.position.y - p.y) < 5: wall_broken()

func gust(p: Vector3, r: float) -> void:
	if world is VillageWorld: quests.wind(p)
	for e in enemies: if is_instance_valid(e) and e is Thornling and not e.buried and e.state != "dead" and e.global_position.distance_to(p) < r: var d := e.global_position - p; d.y = 0; e.velocity = d.normalized() * 11 + Vector3.UP * 7
func flare(p: Vector3) -> void:
	sfx("transform"); Fx.burst(world, p, {"n": 70, "c": Color(2.4, 2.1, 1.3), "v": 9.0, "damp": 6.0, "size": 0.5, "life": 0.7, "light": 9.0}); Fx.ring(world, p, Color(1, 0.95, 0.7), 7.0)
	for e in enemies: if is_instance_valid(e) and e is Thornling and not e.buried and e.state not in ["dead", "dazed", "held"] and e.global_position.distance_to(p) < 7: e.state = "hurt"; e.t = 3.0; e.velocity = Vector3.UP * 3; e.model.once("hurt", 0.5)

## The gloom hides one corner of the plateau. Only a light giver, as Fenna's form or at her side, pushes it back.
var _gloom_t := 0.0
func _gloom(dt: float) -> void:
	if world.gloom == null: return
	var c := world.ground(GladeWorld.GLOOM[0], GladeWorld.GLOOM[1]); var d := Vector2(player.global_position.x - c.x, player.global_position.z - c.z).length(); var lum := companion("lumisprite"); if lum == null: lum = companion("auroramane")
	var shines := Forms.can(player.form, "light"); var lit := shines or lum != null
	var near := lit and d < GladeWorld.GLOOM[2] + 7; world.gloom_open = move_toward(world.gloom_open, 1.0 if near else 0.0, dt * 0.9); world.gloom_at = lum.global_position if lum and not shines else player.global_position
	if d < GladeWorld.GLOOM[2] - 1.0 and world.gloom_open < 0.3 and absf(player.global_position.y - c.y) < 6:
		_gloom_t += dt; var o := player.global_position - c; o.y = 0; player.velocity += o.normalized() * 60 * dt
		if _gloom_t > 0.5: _gloom_t = -2.5; hud.say("The gloom turns Fenna around. A creature that gives light could push it back.")
	if not flags.has("gloom") and world.gloom_open > 0.7 and player.global_position.distance_to(c) < 2.6:
		flags.gloom = true; world.moon.visible = false; _hearts(); player.hp = player.max_hp; sfx("heartstone"); Fx.sparkle(world, c + Vector3.UP * 1.3, Color(0.8, 0.85, 1), 70); hud.banner("Moonseed found!", "It only shines where there is light beside it. Fenna gains a heart.", Color(0.8, 0.85, 1)); save()

func spawn_foe(kind: String, p: Vector3) -> void: var e := Thornling.new(); add_child(e); e.process_mode = Node.PROCESS_MODE_PAUSABLE; e.setup(self, p, kind); enemies.append(e)
func spawn_bug(p: Vector3, spot := -1) -> GlowBug: var b := GlowBug.new(); add_child(b); b.setup(self, p, spot); bugs.append(b); return b

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and state == "play" and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		cam_yaw -= e.relative.x * 0.0032; cam_pitch = clampf(cam_pitch - e.relative.y * 0.0026, -1.1, 0.45); mouse_idle = 0

func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_GO_BACK_REQUEST: if state in ["play", "pause"]: pause(state == "play"); return
	if w == NOTIFICATION_APPLICATION_PAUSED and state == "play": save(); pause(true); return
	if w == NOTIFICATION_APPLICATION_FOCUS_OUT and state == "play" and player and player.bot.is_empty(): pause(true)

## Straight to a later region with the creatures of the ones before it already free, kept in a save of its own.
func start_canyon() -> void: start_at("canyon")
func start_at(id_: String) -> void:
	save_path = "user://%s.json" % id_ if save_path != "" else ""; if has_save(): start(false); return
	var all := id_ == "village"; var late := id_ == "ruins" or all; for k in ["maw", "golem", "won"] + (["stakes", "sungate", "vent0", "vent1", "karst", "won2"] if late else []) + (["grown", "storm", "dusk", "won3"] if all else []): flags[k] = true
	for i in (Forms.PAGES.size() if all else (4 if late else 3)): for id: String in Forms.PAGES[i]: if id not in unlocked: unlocked.append(id); grow[id] = 11 if late else 8
	got.assign(range(14 if all else (9 if late else 5))); caught = {"thornling": 1, "boulderling": 1}; move_to(id_); player.hp = player.max_hp; start(true); save()

func start(fresh: bool) -> void:
	if not fresh: load_game()
	state = "play"; if DisplayServer.get_name() != "headless" and not touch_ui: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if fresh and world.region == "canyon": sfx("menuselect"); hud.title_card(world.title); hud.say("Beyond the glade lies the canyon. A creature that digs is caged somewhere to the east."); return
	if fresh and world.region == "ruins": sfx("menuselect"); hud.title_card(world.title); hud.say("The old city at night. A creature that makes things grow is caged in the garden to the west."); return
	if fresh and world.region == "village": sfx("menuselect"); hud.title_card(world.title); hud.say("Rootholm, the village round the Great Tree. Olm is waiting under its branches."); return
	sfx("menuselect"); hud.title_card(world.title)
	hud.say("Thorn cages are holding the glade's creatures. Break them open with Wisp Bolts (%s)." % ("the Bolt button" if touch_ui else "left click") + "" if fresh else "Welcome back, Fenna.")

func pause(v: bool) -> void:
	state = "pause" if v else "play"; get_tree().paused = v; hud.show_pause(v)
	if DisplayServer.get_name() != "headless" and not touch_ui: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if v else Input.MOUSE_MODE_CAPTURED

func _process(dt: float) -> void:
	_t += dt; _loop_t = maxf(0, _loop_t - dt); _music(dt); world.mist(foe_boss.global_position if foe_boss else Vector3.INF, dt)
	if Input.is_action_just_pressed("book") and state in ["play", "pause"]:
		if state == "play": pause(true); hud.show_book(true)
		else: pause(false); return
	if Input.is_action_just_pressed("pause") and state in ["play", "pause"]: pause(state == "play")
	if Input.is_action_just_pressed("quality") and state != "title": set_quality((quality + 1) % 3)
	if state == "play":
		if Input.is_action_just_pressed("pouch"): pouch_t = 0.0
		for i in 4:
			if Input.is_action_just_pressed("form%d" % i):
				if pouch_t >= 0: pouch_t = 99.0; throw_slot(i)
				else: change(i)
		if pouch_t >= 0:
			pouch_t += dt
			if not Input.is_action_pressed("pouch"): if pouch_t < 0.4: pouch_auto()
			if not Input.is_action_pressed("pouch"): pouch_t = -1.0
		if Input.is_action_just_pressed("page"): turn_page()
		if Input.is_action_just_pressed("lock"): toggle_lock()
		if Input.is_action_just_pressed("catch"): act_on()
		if Input.is_action_just_pressed("fuse"): bonds.fuse()
		if Input.is_action_just_pressed("team"): team_t = 0.0
		if team_t >= 0:
			team_t += dt
			if not Input.is_action_pressed("team"): team_t = -1.0; bonds.team()
			elif team_t > 0.45: team_t = -1.0; bonds.fuse()
		bonds.tick(dt)
		_items(); _hint(); _wild(dt); _gates(dt); if world is CanyonWorld: _canyon(dt)
		elif world is RuinsWorld: _ruins(dt)
		elif world is VillageWorld: quests.tick(dt)
	elif state == "talk": _talking()
	elif state == "fuse": bonds.scene(dt)
	elif state == "scene": story.tick(dt)
	elif state == "aim" or state == "vortex": _catching(dt)
	elif state == "card" and (Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("attack")): close_card()
	if foe_boss and foe_boss.state in ["sleep", "asleep"]: foe_boss = null
	if lock and (not is_instance_valid(lock) or lock.state in ["dead", "asleep"] or lock.global_position.distance_to(player.global_position) > (26 if lock is Thornling else 36)): lock = null
	_bolts(dt); _camera(dt); if not get_tree().paused: _darts(dt)
	world.grass_mat.set_shader_parameter("pusher", player.global_position)
	for m in world.leaf_mats: m.set_shader_parameter("focus", player.global_position + Vector3.UP * 0.8 if state != "title" else Vector3(0, -999, 0))
	(world.get_node("Pollen") as Node3D).global_position = cam.global_position + Vector3(0, 1.5, 0)

func set_quality(q: int) -> void: quality = q; world.quality(q); hud.say("Graphics: " + ["Low", "Medium", "High"][q])

## The pages of creatures worth showing, and the four ids in the slots: Fenna (or a wild one while the pouch is held) and three creatures.
func pages() -> Array: return range(Forms.PAGES.size()).filter(func(i: int) -> bool: return i == 0 or Forms.PAGES[i].any(func(c: String) -> bool: return c in unlocked))
func turn_page() -> void: var ps := pages(); page = ps[(ps.find(page) + 1) % ps.size()]; sfx("menumove")
func slots() -> Array: return [caught.keys()[(wild_i + 1) % caught.size()] if pouch_t >= 0 and not caught.is_empty() else "fenna"] + Forms.PAGES[page]

func change(i: int) -> void:
	var id: String = "fenna" if i == 0 else Forms.PAGES[page][i - 1]
	if id == "": return
	if id != "fenna" and id == player.form: id = "fenna"
	if id in unlocked:
		var c := companion(id); if c: recall(c, false)
		player.set_form(id)
	else: sfx("menumove"); hud.say("That creature is still caged somewhere out there.")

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
	var big: float = Elements.SIZE[stage(player.form)]; cam_dist = lerpf(cam_dist, s.cam * (0.4 + 0.6 * big) + (2.6 if foe_boss else 0.0) + (0.9 if player.charge_t > 0 else 0.0), 1 - exp(-4 * dt))
	if state == "talk" and is_instance_valid(chat.get("who")):  # past Fenna's shoulder to whoever is speaking
		var o: Vector3 = chat.who.global_position; var ways := o - player.global_position; ways.y = 0; ways = ways.normalized() if ways.length() > 0.1 else player.forward(); var side: Vector3 = Vector3(-ways.z, 0, ways.x) * float(chat.side); var tall: float = Villager.WHO[chat.who.id].tall
		var a2: Vector3 = player.global_position - ways * 1.5 + side * 1.15 + Vector3.UP * 1.75; a2.y = maxf(a2.y, world.height(a2.x, a2.z) + 1.2); var b2 := o + Vector3.UP * tall * 0.58; cam.look_at_from_position(cam.position.lerp(a2, 1 - exp(-5 * dt)), cam.position + (-cam.basis.z).lerp((b2 - cam.position).normalized(), 1 - exp(-7 * dt)) * 5.0); cam.fov = lerpf(cam.fov, 42.0, 1 - exp(-4 * dt)); cam_pos = player.global_position + Vector3.UP * 1.3; world.eye_at(cam.position, dt); return
	if state == "scene": story.frame(); cam_pos = player.global_position + Vector3.UP * 1.4; world.eye_at(cam.position, dt); return
	if state == "fuse":  # circles the two lights, then what they have become
		var c: Vector3 = bonds.show.c; var r: float = (4.6 if not bonds.show.done else 5.2) * bonds.room(bonds.show.id) * (0.6 + 0.4 * Elements.SIZE[bonds.stage(bonds.show.id)]); var yw: float = bonds.show.yaw + bonds.show.turn * smoothstep(0.0, 1.0, bonds.show.t) * (1.0 - smoothstep(2.0, 2.7, bonds.show.t)); var at_ := c + Vector3(sin(yw), 0.30, cos(yw)) * r; at_.y = maxf(at_.y, world.height(at_.x, at_.z) + 0.5); var look: Vector3 = c + Vector3.UP * 0.95 * (0.6 + 0.4 * Elements.SIZE[bonds.stage(bonds.show.id)])
		var hq := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(look, at_, GladeWorld.SOLID)); if hq: at_ = look + (hq.position - look) * 0.92
		cam.look_at_from_position(cam.position.lerp(at_, 1 - exp(-6 * dt)), look); cam.fov = lerpf(cam.fov, 52.0, 1 - exp(-6 * dt)); if shake_v > 0: cam.position += Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * shake_v * 0.4
		cam_pos = player.global_position + Vector3.UP * 1.4; world.eye_at(cam.position, dt); return
	if state == "aim" and is_instance_valid(cap.get("foe")):  # over Fenna's shoulder while the lantern takes hold
		var f := player.forward(); var a := player.global_position - f * 2.3 + Vector3(-f.z, 0, f.x) * 0.95 + Vector3.UP * 1.75; cam_pos = cam_pos.lerp(player.global_position + Vector3.UP * 1.35, 1 - exp(-8 * dt)); cam.look_at_from_position(cam.position.lerp(a, 1 - exp(-7 * dt)), cap.foe.global_position + Vector3.UP * 0.8); cam.fov = lerpf(cam.fov, 48.0, 1 - exp(-6 * dt)); return
	if lock and is_instance_valid(lock) and state == "play":
		var ld := lock.centre() - player.global_position; cam_yaw = lerp_angle(cam_yaw, atan2(-ld.x, -ld.z), 1 - exp(-5 * dt)); cam_pitch = lerpf(cam_pitch, clampf(-0.26 + (ld.y - 1.0) * 0.05, -0.5, 0.16), 1 - exp(-3 * dt)); mouse_idle = 0
	var body := player.get_global_transform_interpolated().origin; var focus: Vector3 = body + Vector3.UP * s.eye * (0.2 + 0.8 * big); cam_pos = cam_pos.lerp(focus, 1 - exp(-16 * dt)) if cam_pos.distance_to(focus) < 6 else focus
	var dir := Basis.from_euler(Vector3(cam_pitch, cam_yaw, 0)) * Vector3(0, 0, 1); var want: Vector3 = cam_pos + dir * cam_dist
	var q := PhysicsRayQueryParameters3D.create(cam_pos, want + dir * 0.3, GladeWorld.SOLID); q.hit_from_inside = false; var h := get_world_3d().direct_space_state.intersect_ray(q)
	if h: want = cam_pos + dir * maxf(cam_pos.distance_to(h.position) - 0.3, 0.8)
	var near := 2.4 - want.distance_to(cam_pos)
	if near > 0 and h:  # backed against a wall: look over her head instead of through it
		var up := PhysicsRayQueryParameters3D.create(want, want + Vector3.UP * (near * 0.6 + 0.3), GladeWorld.SOLID); var hu := get_world_3d().direct_space_state.intersect_ray(up); want.y += near * 0.6 if hu.is_empty() else maxf(0.0, hu.position.y - want.y - 0.3)
	var g := world.height(want.x, want.z) + 0.3; if want.y < g and g - want.y < 3: want.y = g
	cam.look_at_from_position(want, cam_pos + dir * -(2.0 + 3.0 * maxf(near, 0.0)))
	if shake_v > 0: cam.position += Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * shake_v * 0.5
	cam.fov = lerpf(cam.fov, 70.0 if player.charge_t > 0 else 60.0, 1 - exp(-6 * dt)); hud.underwater(cam.position.y < -0.02 and world.in_pool(cam.position)); world.eye_at(cam.position, dt)

func act(n: String) -> String: return "the %s button" % n if touch_ui else "right click"

func shake(v: float) -> void: shake_v = maxf(shake_v, v)
func hitstop(s: float) -> void:
	if Engine.time_scale < 1: return
	Engine.time_scale = 0.08; get_tree().create_timer(s, true, false, true).timeout.connect(func() -> void: Engine.time_scale = 1.0)

func sfx(n: String, db := -6.0) -> void:
	if not _snd.has(n): _snd[n] = load("res://assets/audio/%s.%s" % [n, "wav" if ResourceLoader.exists("res://assets/audio/%s.wav" % n) else "ogg"])
	var p := AudioStreamPlayer.new(); p.stream = _snd[n]; p.volume_db = db - 4; p.pitch_scale = randf_range(0.95, 1.05); add_child(p); p.play(); p.finished.connect(p.queue_free)
func sfx_loop(n: String, every: float) -> void: if _loop_t <= 0: _loop_t = every; sfx(n, -10)

func nearest_enemy(p: Vector3, r: float, f: Vector3) -> Foe:
	if lock and is_instance_valid(lock) and lock.state != "dead" and lock.centre().distance_to(p) < r * 1.5: return lock
	var best: Foe = null; var bd := r
	for e in enemies:
		if not is_instance_valid(e) or e.state in ["dead", "held", "asleep"]: continue
		var d := e.centre() - p; var l := d.length()
		if l < bd and (l < 2.5 or d.normalized().dot(f) > 0.25): bd = l; best = e
	return best

func nearest_cage(p: Vector3, r: float, f: Vector3) -> Vector3:
	for k in world.cages:
		var d: Vector3 = world.cages[k].position - p
		if d.length() < r and d.normalized().dot(f) > 0.5: return world.cages[k].position + Vector3.UP * 1.2
	return Vector3.INF

func shoot(p: Vector3, f: Vector3, kind: String, tgt: Vector3, n_ := 1, tone := Color(0, 0, 0, 0)) -> void:
	if kind == "fenna" and flags.has("q_forge_done"): n_ += 1  # the tempered lantern
	var c: Color = tone if tone.a > 0 else Color(1.0, 0.85, 0.4) if kind == "fenna" else (Color(0.75, 0.85, 1.4) if kind == "stormfin" else Color(0.4, 0.9, 1.0)); var n := Node3D.new(); add_child(n); n.global_position = p
	var m := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(0.9, 0.9); var mt := Fx.mat(true); mt.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; mt.albedo_color = Color(c.r * 2, c.g * 2, c.b * 2); q.material = mt; m.mesh = q; n.add_child(m)
	var tr := Fx.particles({"n": 26, "once": false, "life": 0.4, "c": Color(c.r * 1.6, c.g * 1.6, c.b * 1.6), "c2": c, "v": 0.6, "g": Vector3.ZERO, "size": 0.28, "r": 0.05}); n.add_child(tr)
	var l := OmniLight3D.new(); l.light_color = c; l.omni_range = 5; l.light_energy = 1.6; n.add_child(l)
	var dir := (tgt + Vector3.ZERO - p).normalized() if tgt != Vector3.INF else (f + Vector3.UP * 0.03).normalized()
	bolts.append({"n": n, "v": dir * 21, "t": 1.1, "k": kind, "d": n_, "c": c, "cage": tgt != Vector3.INF and world.cages.values().any(func(q: Node3D) -> bool: return (q.position + Vector3.UP * 1.2).distance_to(tgt) < 0.1)})

func _bolts(dt: float) -> void:
	if get_tree().paused: return
	for b in bolts.duplicate():
		b.t -= dt; var p: Vector3 = b.n.global_position; var e := nearest_enemy(p, 2.0 if b.get("cage", false) else 5.0, b.v.normalized())
		if e: b.v = (b.v as Vector3).lerp((e.centre() - p).normalized() * 21, 1 - exp(-9 * dt))
		var to: Vector3 = p + b.v * dt; var dead: bool = b.t <= 0
		if e and e.centre().distance_to(to) < e.rad + 0.5:
			dead = true; var h0: int = e.hp; e.damage(b.d, b.v.normalized(), b.k); _felt(e, h0)
			if Mix.base(b.k) == "stormfin": Powers.chain(self, to, b.v.normalized(), 2, maxi(1, b.d / 2))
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
		if dead: Fx.sparkle(world, to, b.c, 12); b.n.queue_free(); bolts.erase(b)

func hit_cage(o: Object, n: int) -> void:
	var hp: int = o.get_meta("hp") - n; o.set_meta("hp", hp); sfx("hit"); shake(0.1)
	var t := create_tween(); t.tween_property(o, "scale", Vector3(1.06, 0.94, 1.06), 0.05); t.tween_property(o, "scale", Vector3.ONE, 0.1)
	if hp <= 0: rescue(o.get_meta("form"))

func rescue(id: String, quiet := false) -> void:
	world.open_cage(id)
	if id in unlocked: return
	unlocked.append(id)
	if quiet: return
	for i in Forms.PAGES.size(): if id in Forms.PAGES[i]: page = i
	sfx("rescue"); shake(0.3); save()
	if id in Forms.BOSSES: _joined(id)
	else: story.friend(id, _joined.bind(id))
func _joined(id: String) -> void:
	var s: Dictionary = Forms.S[id]; hud.banner("%s joins you!" % s.title, "%s. %s to transform." % [s.hint, "Tap the portrait" if touch_ui else "Press " + ["Z", "X", "C"][maxi(0, Forms.PAGES[page].find(id))]], s.color); save()

func strike(c: Vector3, r: float, n: int, dir: Vector3, kind: String) -> void:
	if kind == "bomb" or Elements.known(kind) and Elements.has(kind, ["fire"]): _kindle(c, r)
	for e in enemies.duplicate():
		if is_instance_valid(e) and e.state != "dead" and e.centre().distance_to(c) < r + e.rad: var h0: int = e.hp; e.damage(n, dir, kind); _felt(e, h0)
	if kind != "": hit_cages(c, r + 0.0, n)
## A blow that did something brings Fenna and her creatures closer.
func _felt(e: Variant, before: int) -> void: if not is_instance_valid(e) or e.hp < before: bonds.gain(0.035 if not out.is_empty() else 0.022)
func hit_cages(c: Vector3, r: float, n: int) -> void:
	for k in world.cages.keys():
		var b: Node3D = world.cages[k]
		if Vector2(b.position.x - c.x, b.position.z - c.z).length() < r + 1.7 and absf(b.position.y - c.y) < 3 and not b.has_meta("cd"): b.set_meta("cd", 1); get_tree().create_timer(0.3).timeout.connect(func() -> void: if is_instance_valid(b): b.remove_meta("cd")); hit_cage(b, n)

func _kindle(c: Vector3, r: float) -> void:
	if not world.kindle(c, r): return
	if world is VillageWorld: quests.forge_lit(); return
	sfx("flame", 2); var n: int = (world as RuinsWorld).lit(); if foe_boss == dusk and dusk and dusk.shade: label(c + Vector3.UP * 2.0, "%d of 3" % mini(n, 3), Color(1, 0.7, 0.3))
func burn(c: Vector3, r: float, dir: Vector3, dt: float) -> void:
	_kindle(c, r)
	for e in enemies.duplicate():
		if is_instance_valid(e) and e.state != "dead" and e.burn <= 0 and e.centre().distance_to(c) < r + e.rad - 0.5: e.burn = 0.3; bonds.gain(0.012); e.damage(1 + maxi(stage("emberclaw"), stage(player.form) + 1 if Bonds.is_fused(player.form) else 0), dir, "fire")
	if is_instance_valid(world.ice) and Vector2(world.ice.position.x - c.x, (world.ice.position.z - c.z) * 0.45).length() < r:
		sfx_loop("melt", 0.3)
		if world.melt_ice(dt): flags.ice = true; sfx("melt"); hud.say("The ice wall is gone. A shrine lies behind the ridge."); save()

func wall_broken() -> void:
	if flags.has("wall"): return
	flags.wall = true; world.break_wall(); sfx("break", 0); shake(0.7); hitstop(0.08); hud.say("The way into the hollow is open!"); save()

func enemy_down(e: Thornling, dropped := true) -> void:
	enemies.erase(e); if lock == e: lock = null
	if e.has_meta("guest"): e.remove_meta("guest"); quests.guest_down()
	else: respawn.append({"k": e.kind, "p": e.home, "t": 80.0})
	player.energy = 1.0; if player.hp < player.max_hp: player.hp += 1
	if dropped: drop_glow(e.global_position + Vector3.UP * 0.8, {"thornling": 2, "gloomflit": 2, "thornguard": 6, "stillstone": 5}.get(e.kind, 3))

# ---- pouch, elements, growing and catching -------------------------------------------------------------------------

func stage(id: String) -> int: return bonds.stage(id) if Bonds.is_fused(id) else Elements.stage(int(grow.get(id, 0)))
func level(id: String) -> int: return bonds.level(id) if Bonds.is_fused(id) else Elements.level(got.size(), Elements.MOTES) if id == "fenna" else Elements.level(int(grow.get(id, 0)))
func pouch() -> Array: return unlocked.filter(func(i: String) -> bool: return i != "fenna") + caught.keys()
func companion(id: String) -> Companion:
	for c in out: if is_instance_valid(c) and c.id == id: return c
	return null

## One button throws the two best creatures for whatever is near, or calls everyone back.
func most_out() -> int: return 3 if flags.has("q_bell_done") else 2
func pouch_auto() -> void:
	if not out.is_empty():
		for c in out.duplicate(): recall(c)
		return
	var have := pouch().filter(func(i: String) -> bool: return i != player.form)
	if have.is_empty(): sfx("menumove"); hud.say("The pouch is empty. Free a caged creature, or catch a wild one."); return
	var score := {}
	for i in have:
		score[i] = (1.0 if Forms.S.has(i) else 0.5) + level(i) * 0.15
		for e in enemies:
			if is_instance_valid(e) and e.state not in ["dead", "asleep"] and e.global_position.distance_to(player.global_position) < 18 and Elements.gets(i, e.need()): score[i] += 1.0 if e.need().is_empty() else (2.0 if Elements.of(i) == "prism" else 3.0)
	have.sort_custom(func(a: String, b: String) -> bool: return score[a] > score[b])
	throw(have[0], 0); var rest := have.slice(1).filter(func(i: String) -> bool: return Elements.of(have[0]) != "prism" or Elements.of(i) != "prism")  # one giant, one helper
	for i in mini(rest.size(), most_out() - 1): throw(rest[i], i + 1)

## Slot 0 throws the wild creatures in turn, the others throw the creature in that slot.
func throw_slot(i: int) -> void:
	if i > 0:
		var id: String = Forms.PAGES[page][i - 1]
		if id == "": return
		if id in unlocked: throw(id)
		else: sfx("menumove"); hud.say("That creature is still caged somewhere out there.")
		return
	var ks := caught.keys()
	if ks.is_empty(): sfx("menumove"); hud.say("No wild creatures caught yet. Wear one down until it is dazed, then use %s." % ("the Catch button" if touch_ui else "E")); return
	wild_i = (wild_i + 1) % ks.size(); throw(ks[wild_i])

func throw(id: String, side := -1) -> void:
	var c := companion(id); if c: recall(c); return
	if id == player.form: sfx("menumove"); hud.say("You are %s right now. Turn back into Fenna to throw it." % Elements.title(id)); return
	if player.swimming and Elements.has(id, ["stone"]): hud.say("%s cannot swim." % Elements.title(id)); return
	while out.size() >= most_out(): recall(out[0])
	if side < 0: side = out.size()
	if player.form == "fenna": player.act("throw", 0.62)
	var a := player.global_position + Vector3.UP * 1.2 + player.forward() * 0.5; var b := player.global_position + Basis(Vector3.UP, player.yaw) * Vector3([-1.7, 1.7, 0.0][clampi(side, 0, 2)], 0.2, -1.6 if side < 2 else -2.6)
	var q := PhysicsRayQueryParameters3D.create(a, b + Vector3.UP * 0.5, GladeWorld.SOLID | GladeWorld.BLOCK); var h := get_world_3d().direct_space_state.intersect_ray(q); if h: b = player.global_position + Vector3.UP * 0.3
	b.y = maxf(b.y, world.height(b.x, b.z) + 0.1); var k := Companion.new(); out.append(k); k.id = id; k.visible = false; k.process_mode = Node.PROCESS_MODE_DISABLED; add_child(k); k.setup(self, id, b); k.cd = 1.1
	var col := Elements.color(id); var s := Fx.particles({"n": 40, "once": false, "life": 0.45, "c": col * 2.2, "c2": col, "v": 0.6, "g": Vector3.ZERO, "size": 0.45, "r": 0.12}); add_child(s); s.global_position = a; sfx("bolt")
	var t := create_tween(); t.tween_method(func(x: float) -> void: s.global_position = a.lerp(b, x) + Vector3.UP * sin(x * PI) * 1.5, 0.0, 1.0, 0.38)
	t.tween_callback(func() -> void:
		s.emitting = false; get_tree().create_timer(0.6).timeout.connect(s.queue_free)
		if is_instance_valid(k): k.visible = true; k.process_mode = Node.PROCESS_MODE_PAUSABLE; k.pop(); sfx("summon", 0); Fx.sparkle(world, b + Vector3.UP * 0.7, col, 46); Fx.ring(world, b + Vector3.UP * 0.2, col, 2.6); feed_trail(k, id))

func recall(c: Companion, noisy := true) -> void:
	out.erase(c); if not is_instance_valid(c): return
	var p := c.global_position + Vector3.UP * 0.7; Fx.sparkle(world, p, Elements.color(c.id), 26); c.queue_free(); if noisy: sfx("dodge")

func shell_broken(e: Foe) -> void: sfx("break", -4); shake(0.3); Fx.burst(world, e.centre(), {"n": 34, "c": Elements.color(e.kind) * 1.7 if Elements.OF.has(e.kind) else Color(1.6, 1.4, 1.1), "v": 9.0, "size": 0.3, "life": 0.55}); Fx.ring(world, e.centre(), Color(1, 1, 1, 0.8), 2.4)

func blocked(e: Foe) -> void:
	sfx("land", -4); Fx.burst(world, e.centre(), {"n": 8, "c": Color(1.3, 1.3, 1.3), "v": 4.0, "size": 0.14, "life": 0.25})
	var k := "need_" + e.kind; if _told.get(k, -99.0) > _t - 12: return
	_told[k] = _t; var w: Array = e.need().map(func(n: String) -> String: return Elements.WHO[n]); var shell: String = {"boulderling": "stone shell", "maw_stone": "stone shell", "cinderling": "fire", "maw_fire": "fire", "rimeling": "ice", "maw_frost": "ice", "stillstone": "stone skin"}.get(e.kind, "crystals")
	if e.kind == "gloomflit": hud.say("Blows go straight through a Gloomflit. It is made of dark, so only light can touch it: Fenna's bolts or Lumisprite."); return
	hud.say("It bounces off the %s's %s. %s can get through: become one, or throw it from the pouch." % [Elements.FOES[e.kind].title, shell, " or ".join(PackedStringArray(w))])

func guarded(e: Foe) -> void:
	sfx("clang", 0); shake(0.12); Fx.burst(world, e.centre() - (e.global_position - player.global_position).normalized() * 0.9, {"n": 14, "c": Color(2.0, 1.6, 0.8), "v": 7.0, "size": 0.16, "life": 0.3})
	if (e as Thornling).guard <= 0: sfx("break", -2); label(e.centre() + Vector3.UP * 1.2, "Guard broken!", Color(1, 0.8, 0.4))
	elif _told.get("guard", -99.0) < _t - 14: _told.guard = _t; hud.say("Its shield stops blows from the front. Get behind it, wear the shield down, or use something heavy.")

func drop_glow(p: Vector3, n: int) -> void: for i in n: var b := spawn_bug(p); b.home = p + Vector3(randf_range(-1.2, 1.2), randf_range(0.0, 0.7), randf_range(-1.2, 1.2))

## Glow is eaten by creatures. Fenna only gathers it, and hands it over when she summons or changes.
func _glow() -> void:
	for i in range(bugs.size() - 1, -1, -1): if not is_instance_valid(bugs[i]) or bugs[i].is_queued_for_deletion(): bugs.remove_at(i)
	for b in bugs.duplicate():
		if b.state != "free": continue
		if player.form != "fenna" and b.global_position.distance_to(player.global_position + Vector3.UP * 0.9) < 1.9: _taken(b); b.eaten_by(player, player.form); continue
		for c in out: if is_instance_valid(c) and c.visible and b.state == "free" and b.global_position.distance_to(c.global_position + Vector3.UP * 0.8) < 1.7: _taken(b); b.eaten_by(c, c.id); c.model.once("eat", 0.8)
		if b.state == "free" and player.form == "fenna" and b.global_position.distance_to(player.global_position + Vector3.UP) < 1.6:
			_taken(b); b.state = "trail"; sfx("collect"); hud.mote_pop()
			if out.size() > 0 and is_instance_valid(out[0]): b.eaten_by(out[0], out[0].id)
			elif not flags.has("glow_hint"): flags.glow_hint = true; hud.say("Glow makes creatures grow. It follows you until you become a creature or throw one from the pouch.")

func _taken(b: GlowBug) -> void: if b.fixed >= 0: respawn.append({"bug": b.fixed, "t": 45.0})
func trail() -> int: return bugs.filter(func(b: Variant) -> bool: return is_instance_valid(b) and b.state == "trail").size()
func feed_trail(n: Node3D, id: String) -> void:
	var i := 0
	for b in bugs: if is_instance_valid(b) and b.state == "trail": b.eaten_by(n, id, i * 0.45); i += 1

func feed(id: String, who: Node3D) -> void:
	if Bonds.is_fused(id): var ps := Mix.parts(id); ps.sort_custom(func(a: String, b: String) -> bool: return int(grow.get(a, 0)) < int(grow.get(b, 0))); feed(ps[0], who); return  # the one that needs it most
	var was := stage(id); var lv := level(id); grow[id] = mini(int(grow.get(id, 0)) + 1, Elements.LEVELS[-1]); sfx("collect"); player.energy = 1.0
	if stage(id) > was: evolve(id, who)
	elif level(id) > lv: level_up(id, who)

func level_up(id: String, who: Node3D) -> void:
	sfx("levelup", 0); var p := who.global_position; Fx.ring(world, p + Vector3.UP * 0.2, Elements.color(id), 2.0); Fx.sparkle(world, p + Vector3.UP, Elements.color(id), 40)
	label(p + Vector3.UP * (1.5 * Elements.SIZE[stage(id)] + 0.6), "Level %d" % level(id), Elements.color(id)); save()
	if level(id) in [5, 8] and Forms.MORE.has(id): new_power(id)
## Powers of levels 5 and 8 come without a new shape, so they get a word of their own.
func new_power(id: String) -> void: hud.say("%s learned %s! %s goes through its powers." % [Elements.rank(id, stage(id)), Forms.MORE[id][0 if level(id) == 5 else 1], "Swap" if touch_ui else "N"])

func evolve(id: String, who: Node3D) -> void:
	sfx("evolve", 0); sfx("levelup", -4); shake(0.25); var p := who.global_position; save()
	for i in 5: get_tree().create_timer(i * 0.12, false).timeout.connect(func() -> void: Fx.ring(world, p + Vector3.UP * (0.2 + i * 0.45), Color.from_hsv(0.52 + i * 0.05, 0.6, 1.0), 2.6 - i * 0.25))
	Fx.burst(world, p + Vector3.UP, {"n": 90, "c": Color(0.7, 1.4, 2.4), "c2": Color(0.4, 0.6, 1.0), "v": 8.0, "damp": 6.0, "size": 0.35, "life": 1.0, "light": 4.0})
	if who == player: player.remodel()
	elif who is Companion: who.remodel(); who.pop()
	if _heat <= 0 and state == "play" and (who as CharacterBody3D).is_on_floor() and story.show: story.evolve(id, who, _evolved.bind(id)); return
	if Elements.NAMES.has(id): hud.evolved(id, stage(id))
	_evolved(id)
func _evolved(id: String) -> void:
	hud.banner(("%s has become %s!" % [Elements.rank(id, stage(id) - 1), Elements.rank(id, stage(id))] if Elements.NAMES.has(id) else "%s has evolved!" % Elements.title(id)), "Level %d. %s" % [level(id), (["", "New power: %s." % Forms.POWER[id][0], "New ultimate: %s." % Forms.POWER[id][1], "Fully grown. It towers over everything."] if Forms.POWER.has(id) else ["", "It hits harder.", "It hits harder still.", "Fully grown."])[stage(id)]], Elements.color(id))

func _wild(dt: float) -> void:
	_glow(); _gloom(dt)
	for r in respawn.duplicate():
		r.t -= dt; if r.t > 0: continue
		if r.has("bug"): respawn.erase(r); spawn_bug(world.ground(world.bugs_at[r.bug][0], world.bugs_at[r.bug][1]) + Vector3.UP * 1.25, r.bug)
		elif player.global_position.distance_to(r.p) > 26 and (boss == null or flags.has("maw") or r.p.distance_to(boss.global_position) > 16 or boss.state == "sleep"): respawn.erase(r); spawn_foe(r.k, r.p - Vector3.UP * 0.3)

func toggle_lock() -> void:
	if lock: lock = null; sfx("menumove"); return
	var best: Foe = null; var bs := 1e9; var f := Basis(Vector3.UP, cam_yaw) * Vector3(0, 0, -1)
	for e in enemies:
		if not is_instance_valid(e) or e.state in ["dead", "asleep"]: continue
		var d := e.centre() - player.global_position; d.y *= 0.5; var l := d.length(); if l > 20: continue
		var s := l * (1.6 - d.normalized().dot(f)); if s < bs: bs = s; best = e
	if best: lock = best; sfx("lockon")
	else: sfx("menumove")

func dazed(e: Foe) -> void:
	sfx("lockon"); if not caught.has(e.kind): hud.say("The %s is dazed. Use %s to catch it with the lantern." % [Elements.title(e.kind), "Catch" if touch_ui else "E"])
func can_catch() -> Foe:
	var best: Foe = null; var bd := 8.0
	for e in enemies: if is_instance_valid(e) and e.catchable() and e.global_position.distance_to(player.global_position) < bd: bd = e.global_position.distance_to(player.global_position); best = e
	return best

## The villager Fenna could talk to, or null.
func who_near() -> Villager:
	var best: Villager = null; var bd := 3.0
	if can_catch() or player.climbing or player.swimming or player.charge_t > 0 or player.burrow > 0: return null
	for v in folk: var d := v.global_position.distance_to(player.global_position); if d < bd: bd = d; best = v
	return best
func villager(id: String) -> Villager:
	for v in folk: if v.id == id: return v
	return null
## The one button for people and dazed creatures.
func act_on() -> void:
	var v := who_near(); if v: talk_to(v)
	else: try_catch()
func talk_to(v: Villager) -> void:
	if state != "play": return
	if player.form != "fenna": player.set_form("fenna")
	chat = quests.talk(v.id); chat.who = v; chat.i = -1; chat.t = _t; chat.was = "idle" if v.state != "hide" else "hide"; v.state = "talk"; state = "talk"; lock = null; pouch_t = -1.0; player.velocity = Vector3.ZERO
	var o := v.global_position - player.global_position; o.y = 0; player.yaw = atan2(-o.x, -o.z); var s := Vector3(-o.z, 0, o.x).normalized(); chat.side = 1.0 if (cam.global_position - player.global_position).dot(s) >= 0 else -1.0
	if o.length() < 1.5 and o.length() > 0.05: player.global_position -= o.normalized() * (1.5 - o.length())
	hud.chat_open(Villager.WHO[v.id].name, Villager.WHO[v.id].color); talk_next()
func talk_next() -> void:
	if state != "talk": return
	if chat.i >= 0 and hud.chat_typing(): hud.chat_all(); return
	chat.i += 1; var v: Villager = chat.who
	if chat.i >= chat.lines.size():
		state = "play"; hud.chat_close(); v.state = chat.was; v.model.face.hush(); v.t = 4.0; v.model.loop("idle"); player.invuln = maxf(player.invuln, 0.5); chat = {"then": chat.then}; cam_yaw = player.yaw + 0.25; mouse_idle = 0; if (chat.then as Callable).is_valid(): chat.then.call()
		chat = {}; save(); return
	var l: Array = chat.lines[chat.i]; v.model.anim.stop(true); v.model._busy = 0; if l[0] in ["wave", "cheer"]: v.act(l[0], 1.7)
	else: v.model.loop(l[0])
	chat.clip = l[0]; hud.chat_line(l[1]); sfx("menumove")
func _talking() -> void:
	var v: Villager = chat.get("who"); if not is_instance_valid(v): state = "play"; hud.chat_close(); return
	v.model.face.speak(hud.chat_typing(), String(chat.clip))
	if v.model._busy <= 0: v.model.loop("talk" if hud.chat_typing() else ("sad" if chat.clip == "sad" else "idle"))
	if _t - chat.t > 0.25 and (Input.is_action_just_pressed("catch") or Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("attack")): chat.t = _t; talk_next()

func try_catch() -> void:
	var e := can_catch(); if e == null: sfx("menumove"); hud.say("Wear a wild creature down until it is dazed, then catch it."); return
	if player.climbing or player.swimming or player.charge_t > 0: return
	if player.form != "fenna": player.set_form("fenna")
	var d := e.global_position - player.global_position; player.yaw = atan2(-d.x, -d.z); player.velocity = Vector3.ZERO; e.state = "held"; e.velocity = Vector3.ZERO; lock = null; state = "aim"; cap = {"foe": e, "t": 0.0, "s": 0.0}; player.model.once("cast", 1.1); sfx("gather", 2)

func _catching(dt: float) -> void:
	var e: Foe = cap.foe if is_instance_valid(cap.foe) else null
	if e == null: state = "play"; hud.vortex.end(); return
	cap.t += dt
	if state == "aim":
		cap.s -= dt
		if cap.s <= 0:
			cap.s = 0.05; var a := player.global_position + Vector3.UP * 1.15 + player.forward() * 0.55; var k := randf(); var b := e.global_position + Vector3.UP * 0.8
			Fx.burst(world, a.lerp(b, k) + Vector3(0, sin(k * PI) * 0.25, 0), {"n": 5, "c": Color.from_hsv(randf(), 0.45, 1.0) * 1.9, "v": 0.8, "g": Vector3.ZERO, "size": 0.32, "life": 0.4, "r": 0.1}); Fx.burst(world, b, {"n": 3, "c": Color(1.8, 1.6, 1.0), "v": 2.0, "size": 0.3, "life": 0.4, "r": 0.5})
		if cap.t > 0.95: state = "vortex"; hud.vortex.begin(e.kind, e.hp); sfx("glide", 0)
		return
	var mv := Input.get_vector("left", "right", "fwd", "back"); if touch_ui and hud.touch.move != Vector2.ZERO: mv = hud.touch.move
	if player.bot.has("steer"): mv = player.bot.steer
	var r := hud.vortex.step(dt, mv); if r == 0: return
	hud.flash_white(); hud.vortex.end()
	if r < 0: state = "play"; e.state = "dazed"; (e as Thornling).wake(); sfx("hurt"); hud.say("It broke free of the lantern! Wear it down and try again."); return
	var kind := e.kind; var fresh := not caught.has(kind); caught[kind] = int(caught.get(kind, 0)) + 1; if not fresh: for i in 3: feed(kind, player)
	(e as Thornling).state = "dead"; enemy_down(e, false); e.queue_free(); sfx("rescue", 0); sfx("shimmer", 2); player.act("cheer", 1.4); state = "card"; hud.show_card(kind, fresh); save()
	get_tree().create_timer(9.0).timeout.connect(close_card)

func close_card() -> void: if state == "card": state = "play"; hud.hide_card(); player.invuln = 1.5

## Split-screen face-off before the boss fight.
func versus(b: Node3D) -> void:
	state = "versus"; foe_boss = b; var turn := b.global_position - player.global_position; player.yaw = atan2(-turn.x, -turn.z); story.boss(b, _face_off.bind(b))
func _face_off(b: Node3D) -> void:
	state = "versus"; foe_boss = b; lock = null; player.velocity = Vector3.ZERO; if player.form != "fenna": player.set_form("fenna")
	var d := b.global_position - player.global_position; player.yaw = atan2(-d.x, -d.z); cam_yaw = player.yaw; sfx("roar", 2); sfx("ultra", 0); shake(0.3); hud.versus(b)
	get_tree().create_timer(3.6, false).timeout.connect(_fight.bind(b))
func _fight(b: Variant) -> void:
	if not is_instance_valid(b): hud.end_versus(); return
	if state != "versus" or foe_boss != b: return
	hud.end_versus(); state = "play"; lock = b as Foe; b.begin()

## A beaten boss stops fighting and goes into the pouch: Fenna can become it or throw it like any other creature.
func boss_won(b: Node3D) -> void:
	flags[b.flag] = true; foe_boss = null; lock = null; _heat = 0; for s in darts: s.n.queue_free()
	darts.clear(); if b is Bramblemaw: b.finish()
	_hearts(); player.hp = player.max_hp; grow[b.form] = maxi(int(grow.get(b.form, 0)), Elements.GROW[0]); after(1.2, func() -> void: sfx("victory", 6); player.act("cheer", 1.6); hud.banner("%s is beaten!" % b.title, "Fenna gains a heart.", Color(1, 0.6, 0.8)))
	after(5.8, func() -> void: story.freed(b, func() -> void:
		rescue(b.form); Fx.sparkle(world, player.global_position + Vector3.UP, Elements.color(b.form), 70)
		if (b is Karstback or b is Duskwarden) and is_instance_valid(world.heartstone): world.heartstone.visible = true; sfx("shimmer", 2)))
	save()

func _items() -> void:
	var c := player.global_position + Vector3.UP * 0.7
	for i in world.motes.size():
		var m := world.motes[i]
		if is_instance_valid(m) and m.position.distance_to(c) < 1.45: var lv := level("fenna"); got.append(world.mote_base + i); m.queue_free(); sfx("collect"); _fenna_check(lv); Fx.sparkle(world, m.position, Color(1, 0.8, 0.3), 16); player.energy = minf(1, player.energy + 0.3); hud.mote_pop(); if motes_here() == world.motes.size(): flags["all%d" % world.mote_base] = true; _hearts(); player.hp = player.max_hp; hud.banner("Every glimmer mote in %s found!" % world.title, "Fenna gains a heart.", Color(1, 0.8, 0.3)); save()
	if is_instance_valid(world.heartstone) and world.heartstone.visible and world.heartstone.position.distance_to(c) < 1.7: win()

func _fenna_check(lv: int) -> void: if level("fenna") > lv: fenna_up()
func fenna_up() -> void:
	sfx("levelup", 0); label(player.global_position + Vector3.UP * 2.0, "Level %d" % level("fenna"), Color(1, 0.9, 0.5)); Fx.ring(world, player.global_position + Vector3.UP * 0.2, Color(1, 0.9, 0.5), 2.2)
	if level("fenna") in [3, 6]: hud.banner("Fenna learned %s!" % Forms.POWER.fenna[0 if level("fenna") == 3 else 1], "Glimmer motes make her own magic grow.", Color(1, 0.88, 0.45))
	elif level("fenna") in [5, 8]: new_power("fenna")

func win() -> void:
	if flags.has(world.won_flag): return
	var c := Color(0.5, 1, 0.6) if world.region == "glade" else Color(0.5, 0.9, 1.0)
	flags[world.won_flag] = true; player.act("cheer", 1.6); sfx("victory", 6); Fx.sparkle(world, world.heartstone.position, c, 90); Fx.ring(world, world.heartstone.position, c, 7.0); world.heartstone.queue_free(); world.heartstone = null; sfx("heartstone", 0); shake(0.4); player.hp = player.max_hp
	save(); story.heartstone(c, _won.bind(c))
func _won(c: Color) -> void:
	if world.region == "glade": hud.banner("Forest Heartstone recovered!", "The waygate beside the start of the glade has woken up. It leads to Rootholm, the village round the Great Tree.", c); world.gates_awake(flags); sfx("gate")
	elif world.region == "canyon": hud.banner("Glowdeep Heartstone recovered!", "A second waygate has woken in the hall. It leads to Moonfall Ruins. Olm in Rootholm will want to see this stone.", c); world.gates_awake(flags); sfx("gate")
	else: hud.banner("Moonfall Heartstone recovered!", "Take it home to the Great Tree in Rootholm.", c)
	save()

## Walking into a waygate.
func _gates(dt: float) -> void:
	gate_cd = maxf(0, gate_cd - dt); if gate_cd > 0: return
	for q: Dictionary in world.gates:
		var g: Vector3 = q.p - player.global_position; if absf(g.y) > 3 or Vector2(g.x, g.z).length() > 1.5: continue
		if q.need != "" and not flags.has(q.need): gate_cd = 12.0; hud.say(q.asleep); return
		travel(q.to); return

## The canyon's own puzzles: the plates before the door and the hot vents.
func _canyon(dt: float) -> void:
	var cw := world as CanyonWorld
	if not flags.has("sungate"):
		var down := 0
		for q: Dictionary in cw.plates:
			var on := held_down(q); q.on = move_toward(q.on, 1.0 if on else 0.0, dt * 5); q.n.position.y = q.y - 0.10 * q.on; q.mat.albedo_color = Color(0.55, 0.36, 0.2).lerp(Color(2.2, 1.7, 0.8), q.on); q.light.light_energy = 2.4 * q.on
			if on: down += 1; if not q.get("was", false): sfx("land"); sfx("shimmer", -8)
			q.was = on
		if down == 2: flags.sungate = true; cw.open_gate(); sfx("gate", 4); sfx("quake", 0); shake(0.6); hud.say("The sun gate is open."); save()
	for i in cw.vents.size():
		var v: Dictionary = cw.vents[i]; if v.shut: continue
		var d: Vector3 = player.global_position - v.p; d.y = 0; if d.length() < 4.4 and player.invuln <= 0 and player.burrow <= 0: player.hurt(1, v.p)
## The ruins: a gate the roots lift, and one that three charged rods open together.
func _ruins(_dt: float) -> void:
	var rw := world as RuinsWorld; var n := rw.charged()
	if not flags.has("storm") and n == 3: flags.storm = true; for r: Dictionary in rw.rods: r.t = 999.0
	if flags.has("storm") and rw.bars[1]: rw.storm_open(); sfx("gate", 4); sfx("blast", 0); shake(0.6); hud.say("The three rods hold the storm between them. The gate to the last court is open."); save()
func grown() -> void:
	if world is VillageWorld:
		if not world.bed.grown: (world as VillageWorld).grow(); sfx("levelup", -6); shake(0.2); flags.q_seeds_ready = true; hud.say("Something is coming up in Tansy's seed bed!"); save()
		return
	if flags.has("grown"): return
	flags.grown = true; (world as RuinsWorld).grow(); sfx("quake", 0); sfx("levelup", -6); shake(0.5); after(1.2, func() -> void: sfx("break", 0); hud.say("The roots carry the gate on their shoulders. The inner city is open.")); save()
func at_bed(p: Vector3) -> bool: return not world.bed.is_empty() and not world.bed.grown and p.distance_to(world.bed.p) < 4.6
func rod_lit(i: int) -> void:
	(world as RuinsWorld).charge_rod(i); sfx("blast", 0); sfx("crystal", 0); shake(0.25); strike(world.rods[i].p + Vector3.UP * 0.8, 3.0, 4, Vector3.ZERO, "stormtail")
	if not flags.has("storm"): label(world.rods[i].p + Vector3.UP * 5.6, "%d of 3" % (world as RuinsWorld).charged(), Color(0.75, 0.9, 1.0))
## The rod a Spark Dash goes for: the best one in front, or -1.
func rod_ahead(p: Vector3, f: Vector3) -> int:
	var best := -1; var bs := 1e9
	for i in world.rods.size():
		var d: Vector3 = world.rods[i].p - p; d.y = 0; var l := d.length(); var s := l * (1.7 - d.normalized().dot(f))
		if l > 1.6 and l < 21.0 and s < bs and d.normalized().dot(f) > 0.1: bs = s; best = i
	return best
## A pillar of roots that stands for a while, to reach what is too high to jump to.
func root_pillar(p: Vector3) -> void:
	for o in floes: if is_instance_valid(o) and o.has_meta("root"): o.queue_free()
	floes = floes.filter(func(q: Variant) -> bool: return is_instance_valid(q) and not q.is_queued_for_deletion())
	var b := StaticBody3D.new(); b.collision_layer = GladeWorld.SOLID; b.position = p - Vector3(0, 0.2, 0); b.set_meta("root", true); world.add_child(b); floes.append(b); var h := 3.6
	var m := MeshInstance3D.new(); m.mesh = world.prop("tangle"); m.scale = Vector3(1.0, 0.03, 1.0); b.add_child(m); var top := h / 5.6
	var cy := CylinderShape3D.new(); cy.radius = 1.05; cy.height = h; var cs := CollisionShape3D.new(); cs.shape = cy; cs.position.y = h * 0.5; cs.disabled = true; b.add_child(cs); var lid := MeshInstance3D.new(); lid.mesh = world.prop("bush"); lid.scale = Vector3(0.8, 0.18, 0.8); lid.position.y = 0.1; b.add_child(lid)
	sfx("quake", -4); sfx("shimmer", -4); shake(0.3); Fx.dust(world, p, 24, 1.8); player.velocity = Vector3(0, 15.5, 0); player.air_t = 1.0
	var t := b.create_tween(); t.tween_property(m, "scale:y", top, 0.30).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); t.parallel().tween_property(lid, "position:y", h - 0.12, 0.30).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); t.tween_callback(func() -> void: cs.disabled = false)
	t.tween_interval(11.0); t.tween_property(m, "scale:y", 0.03, 0.9); t.parallel().tween_property(lid, "position:y", 0.0, 0.9); t.parallel().tween_property(cs, "position:y", -h * 0.5, 0.9); t.tween_callback(b.queue_free)

func held_down(q: Dictionary) -> bool:
	for n: Variant in [player] + out: if is_instance_valid(n) and Vector2(n.global_position.x - q.p.x, n.global_position.z - q.p.z).length() < 1.35 and absf(n.global_position.y - q.p.y) < 1.2: return true
	return false

## Frost breath: hurts foes, turns water into floes and freezes vents shut.
var floes: Array = []
func frost(c: Vector3, r: float, dir: Vector3, dt: float, who := "frostmaw") -> void:
	for e in enemies.duplicate():
		if is_instance_valid(e) and e.state != "dead" and e.burn <= 0 and e.centre().distance_to(c) < r + e.rad - 0.4: e.burn = 0.35; e.damage(1 + stage(who) + (1 if Bonds.is_fused(who) else 0), dir * 0.4, who)
	if world.in_pool(c) and world.height(c.x, c.z) < -0.35 and player.global_position.y < 2.5: _floe(Vector3(c.x, 0, c.z))
	for i in world.vents.size():
		var v: Dictionary = world.vents[i]; if v.shut or Vector2(v.p.x - c.x, v.p.z - c.z).length() > r + 2.6: continue
		v.hp -= dt / 0.9; sfx_loop("melt", 0.3); if v.hp <= 0: vent_shut(i)
func vent_shut(i: int) -> void: flags["vent%d" % i] = true; (world as CanyonWorld).shut_vent(i); sfx("crystal", 3); shake(0.25); hud.say("The vent is frozen shut. The way is clear."); save()
func _floe(p: Vector3) -> void:
	floes = floes.filter(func(n: Variant) -> bool: return is_instance_valid(n)); for n: Node3D in floes: if Vector2(n.position.x - p.x, n.position.z - p.z).length() < 1.7: return
	var b := StaticBody3D.new(); b.collision_layer = GladeWorld.SOLID; b.position = p - Vector3(0, 0.22, 0); world.add_child(b); floes.append(b); var cy := CylinderShape3D.new(); cy.radius = 1.55; cy.height = 0.5; var cs := CollisionShape3D.new(); cs.shape = cy; b.add_child(cs)
	var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 1.6; c.bottom_radius = 1.25; c.height = 0.5; c.radial_segments = 9; var cm := ShaderMaterial.new(); cm.shader = load("res://shaders/crystal.gdshader"); cm.set_shader_parameter("color", Color(0.78, 0.94, 1.0)); cm.set_shader_parameter("glow", 0.18); c.material = cm; m.mesh = c; m.rotation.y = p.x * 3; b.add_child(m)
	m.scale = Vector3(0.1, 1, 0.1); sfx("crystal", -8); Fx.sparkle(world, p, Color(0.7, 0.95, 1), 12); var t := b.create_tween(); t.tween_property(m, "scale", Vector3.ONE, 0.25); t.tween_interval(13.0); t.tween_property(m, "scale", Vector3(0.6, 0.5, 0.6), 1.5); t.tween_callback(b.queue_free)

## Burrowfang has passed under the stockade.
func undermine() -> void:
	if flags.has("stakes"): return
	flags.stakes = true; (world as CanyonWorld).fell_stakes(); sfx("break", 2); sfx("quake", -2); shake(0.7); hud.say("The stakes have nothing to stand on any more. The way north is open."); save()

func fainted() -> void:
	bonds.reset(true)
	state = "faint"; sfx("enemydie"); hud.fade(func() -> void:
		if boss and boss.state == "fight": boss.reset()
		if foe_boss and foe_boss != boss: foe_boss.reset()
		foe_boss = null
		lock = null; player.hp = player.max_hp; player.set_form("fenna", false); player.global_position = world.wake_at(player.global_position) + Vector3.UP * 0.4; player.velocity = Vector3.ZERO; player.reset_physics_interpolation(); cam_yaw = 0; player.yaw = 0; player.invuln = 2; state = "play")

var _hint_t := 0.0
func _hints() -> Array:
	if world.region == "ruins": return [["grown", [0, 0, 13], 8.0, "thornroot", "A barred gate, far too heavy to lift. In front of it lies a bed of old seeds. Something that makes things grow could wake them.", "Stand by the seed bed and use %s." % act("Grow")], ["storm", [0, 0, -8], 9.0, "stormtail", "Three lightning rods, all dead, and a gate beyond them with no lock.", "Use %s to leap onto a rod. All three have to be alight at the same time." % act("Spark")], ["storm", [0, 0, -19], 5.0, "", "This gate hums. It wants the storm that the three rods used to hold.", ""],
		["dusk_seen", [0, 0, -31], 6.0, "", "Four cold braziers round a moon dial. Something is standing watch.", ""], ["bars_east", [25, 0, -10], 6.0, "", "The stone watchmen here only move when nobody is looking at them.", ""]]
	if world.region == "village": return [["q_forge_ready", [22.5, 0, -14], 6.0, "emberclaw", "A smithy with a cold forge.", "The forge is stone cold. Flame would wake it."], ["mill_on", [17, 0, -33], 8.0, "galecrest", "Briars hold the sails of the mill. A strong wind would clear them.", "Briars hold the sails of the mill. Use %s close by." % act("Soar")], ["q_seeds_ready", [-31.5, 0, 21], 4.5, "thornroot", "A bed of seeds that will not wake.", "These seeds are like the ones in the ruins. Use %s." % act("Grow")]]
	if world.region == "glade": return [["ice", world.d.ice, 8.0, "emberclaw", "A wall of ice seals this gap. Flame would melt it.", "Hold %s to breathe flame on the ice." % act("Flame")], ["wall", world.d.cracked, 9.0, "stonehorn", "This rock is cracked right through. A heavy charge would break it.", "Use %s on the cracked rock." % act("Charge")], ["dive", [38, 0, 10], 9.0, "tidefin", "The cliff stands right in the pond. There must be a gap below the water.", "Use %s to dive, then swim under the arch." % act("Dive")]]
	return [["stakes", [1.4, 0, 19.5], 9.0, "burrowfang", "Blighted stakes, packed too tight to squeeze through and too wet to burn. Something could dig under them.", "Use %s and dig right under the stakes." % act("Burrow")], ["sungate", [0, 0, -1], 7.0, "burrowfang", "Two stone plates in front of a shut door. Both have to be held down at once.", "Two plates, one door. Throw two creatures from the pouch and they will hold the plates down."],
		["vent0", [2.2, 0, -47], 8.0, "frostmaw", "Scalding steam fills the tunnel. A freezing breath could shut the vent.", "Hold %s to freeze the vent shut." % act("Frost")], ["karst_seen", [26, 0, -48], 7.0, "karstback", "Something heavy is breathing in there.", ""]]
func _hint() -> void:
	_hint_t -= get_process_delta_time(); if _hint_t > 0: return
	var p := player.global_position
	for h in _hints():
		if flags.has(h[0]) or flags.has("hint_" + h[0] + str(h[3] in unlocked)): continue
		if Vector2(p.x - h[1][0], p.z - h[1][2]).length() < h[2]: flags["hint_" + h[0] + str(h[3] in unlocked)] = true; hud.say(h[5] if h[3] in unlocked else h[4]); _hint_t = 4; return

func save() -> void:
	if save_path == "": return
	flags["outfit"] = CharModel.outfit
	var f := FileAccess.open(save_path, FileAccess.WRITE); if f: var p := player.safe; f.store_string(JSON.stringify({"v": 1, "unlocked": unlocked, "motes": got, "flags": flags, "caught": caught, "grow": grow, "glow": trail(), "region": world.region, "pos": [p.x, p.y, p.z], "hp": player.hp}))
## Fenna's clothes: kept with the save, shown at once.
func set_outfit(k: String) -> void:
	if not CharModel.OUTFITS.has(k): k = ""
	flags["outfit"] = k; if CharModel.outfit == k: return
	CharModel.outfit = k
	if player.form == "fenna": player.remodel()
	elif player.models.has("fenna"): player.models.fenna.queue_free(); player.models.erase("fenna")
func next_outfit() -> void: var l := CharModel.OUTFITS.keys(); set_outfit(l[(l.find(CharModel.outfit) + 1) % l.size()]); hud.say("Fenna wears the %s." % CharModel.OUTFITS[CharModel.outfit])
func has_save() -> bool: return FileAccess.file_exists(save_path)
func load_game() -> void:
	var s: Variant = JSON.parse_string(FileAccess.get_file_as_string(save_path)); if not s is Dictionary: return
	unlocked.assign(s.unlocked); got.clear(); for i in s.motes: got.append(int(i))
	caught = s.get("caught", {}); grow = s.get("grow", {}); flags = s.flags; if got.size() >= 25: flags.all0 = true
	set_outfit(str(flags.get("outfit", "trail")))
	for q in [["maw", "bramblemaw"], ["golem", "prismgolem"], ["karst", "karstback"], ["dusk", "duskwarden"]]: if flags.has(q[0]): grow[q[1]] = maxi(int(grow.get(q[1], 0)), Elements.GROW[0]); if q[1] not in unlocked: unlocked.append(q[1])
	if s.get("region", "glade") != world.region: move_to(s.region)
	else: restore()
	for i in int(s.get("glow", 0)): spawn_bug(player.global_position).state = "trail"
	player.global_position = world.v3(s.pos) + Vector3.UP * 0.5; player.safe = player.global_position; player.hp = clampi(int(s.hp), 2, player.max_hp); player.reset_physics_interpolation()
