class_name Vortex
extends Control
## Catching a wild creature: it hangs on the lantern's thread in a swirling tunnel. Steer it into the dark heart and hold it there.

const HEART := 0.40
const ESCAPE := 1.22
const HOLD := 1.1
const LIMIT := 10.0
var hud: Hud
var back := ColorRect.new()
var top := Control.new()
var pos := Vector2.ZERO
var hold := 0.0
var time := 0.0
var strength := 0.6
var tug := 0.0
var tug_t := 0.0
var kind := ""
var _tex: Texture2D
var her := {}  # Fenna seen from behind, holding the thread
var it := {}   # the creature on the end of it

func setup(h: Hud) -> void:
	hud = h; visible = false; mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c: Control in [back, top]: c.set_anchors_preset(Control.PRESET_FULL_RECT); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(c)
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/vortex.gdshader"); m.set_shader_parameter("noise_tex", load("res://assets/textures/detail.png")); back.material = m; top.draw.connect(_paint)

func begin(k: String, hp: int) -> void:
	if her.is_empty(): her = hud.podium(Vector2i(640, 640)); it = hud.podium(Vector2i(320, 320))
	hud.on_podium(her, "fenna", 0, "idle"); her.m.rotation.y = 0.0; her.cam.look_at_from_position(Vector3(-0.5, 1.7, 2.9), Vector3(0.0, 0.95, -0.4)); her.cam.fov = 44; var an: AnimationPlayer = her.m.anim; an.play("cast"); an.seek(an.get_animation("cast").length * 0.5, true); an.pause()
	hud.on_podium(it, k, 0, "stun"); if not it.m.has_clip("stun"): it.m.loop("jump")
	kind = k; _tex = it.v.get_texture(); var a := randf() * TAU; pos = Vector2(cos(a), sin(a)) * 0.85; hold = 0; time = 0; tug = randf() * TAU; tug_t = 0.4; strength = 0.40 + 0.14 * hp; visible = true; modulate.a = 0; create_tween().tween_property(self, "modulate:a", 1.0, 0.25)

## Where her raised hand is in her own picture, 0 to 1.
func _hand() -> Vector2:
	if her.m == null: return Vector2(0.6, 0.4)
	var sk: Skeleton3D = her.m.find_children("*", "Skeleton3D", true, false)[0]; var best := Vector2.ZERO
	for n: String in ["hand_l", "hand_r"]: var q := (her.cam as Camera3D).unproject_position(sk.global_transform * sk.get_bone_global_pose(sk.find_bone(n)).origin) / Vector2((her.v as SubViewport).size); if q.x > best.x: best = q
	return best
func end() -> void:
	visible = false; if not her.is_empty(): hud.off_podium(her); hud.off_podium(it)

## Returns 1 when it is caught, -1 when it breaks free, 0 while the struggle goes on.
func step(dt: float, mv: Vector2) -> int:
	time += dt; tug_t -= dt
	if tug_t <= 0: tug += randf_range(1.2, 4.0); tug_t = randf_range(0.35, 0.9)
	var swirl := Vector2(-pos.y, pos.x) * 0.28
	pos += (mv * 1.35 + Vector2(cos(tug), sin(tug)) * strength + swirl - pos * 0.08) * dt
	var r := pos.length(); hold = hold + dt if r < HEART else maxf(0, hold - dt * 0.5)
	(back.material as ShaderMaterial).set_shader_parameter("pull", clampf(hold / HOLD, 0, 1)); (back.material as ShaderMaterial).set_shader_parameter("aspect", size.x / maxf(size.y, 1)); top.queue_redraw()
	return 1 if hold >= HOLD else (-1 if r > ESCAPE or time > LIMIT else 0)

func _paint() -> void:
	if _tex == null: return
	var c := size / 2; var R := size.y * 0.42; var p := c + pos * R; var g := Color(1, 0.9, 0.55)
	# the lantern's thread, swaying from the bottom of the screen
	var hs := size.y * 0.80; var hx := c.x - size.y * 0.86 + pos.x * 26; var hy := size.y - hs * 0.97 + sin(time * 2.2) * 5; var a := Vector2(hx, hy) + _hand() * hs; var pts := PackedVector2Array(); var bend := Vector2(sin(time * 3) * 60 + pos.x * 120, 0)
	for i in 25: var k := i / 24.0; pts.append(a.lerp((a + p) / 2 + bend, k).lerp(((a + p) / 2 + bend).lerp(p, k), k))
	top.draw_polyline(pts, Color(g, 0.35), 14, true); top.draw_polyline(pts, Color(1, 1, 0.9, 0.95), 4, true)
	var s := 104.0 * (1.0 - 0.45 * clampf(hold / HOLD, 0, 1)) * (0.75 + 0.35 * pos.length()); var ec := Elements.color(kind)
	for i in 4: top.draw_circle(p, s * (1.30 - i * 0.07), Color(ec.lightened(0.4), 0.10 + 0.05 * i), true, -1, true)
	top.draw_set_transform(p, sin(time * 9) * 0.25, Vector2.ONE); top.draw_texture_rect(_tex, Rect2(-s, -s, s * 2, s * 2), false); top.draw_set_transform(Vector2.ZERO)
	var tp := p + Vector2(cos(tug), sin(tug)) * s * 1.45; top.draw_circle(tp, 9, Color(1, 0.45, 0.3, 0.9), true, -1, true)
	top.draw_arc(c, size.y * 0.235, -PI / 2, -PI / 2 + TAU * clampf(hold / HOLD, 0, 1), 60, g, 10, true)
	top.draw_circle(a, 40, Color(1, 0.9, 0.5, 0.25), true, -1, true); top.draw_circle(a, 24, Color(1, 1, 0.85, 0.6), true, -1, true)
	top.draw_texture_rect(her.v.get_texture(), Rect2(hx, hy, hs, hs), false);
	var w := size.x * 0.4; var y := size.y - 34
	top.draw_line(Vector2(c.x - w / 2, y), Vector2(c.x + w / 2, y), Color(0.05, 0.02, 0.1, 0.8), 14, true); top.draw_line(Vector2(c.x - w / 2, y), Vector2(c.x - w / 2 + w * (1 - time / LIMIT), y), Color(1, 0.6, 0.9), 8, true)
	var t := "Steer it into the dark heart and hold it there"; top.draw_string_outline(hud.body, Vector2(0, 62), t, HORIZONTAL_ALIGNMENT_CENTER, size.x, 28, 8, Color(0.05, 0.02, 0.1, 0.9)); top.draw_string(hud.body, Vector2(0, 62), t, HORIZONTAL_ALIGNMENT_CENTER, size.x, 28, Color(1, 0.97, 0.88))
