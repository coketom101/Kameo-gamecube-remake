class_name Foe
extends CharacterBody3D
## Anything that can be fought: health, elemental shell, aim point.

var game: Game
var kind := "thornling"
var state := "idle"
var hp := 6
var burn := 0.0
var open_t := 0.0  # seconds the broken shell stays open
var aim := 0.7  # height of the point bolts fly at
var rad := 0.5

func centre() -> Vector3: return global_position + Vector3.UP * aim
func need() -> Array: return Elements.FOES[kind].need
func shelled() -> bool: return open_t <= 0 and not need().is_empty()
func mark_y() -> float: return 1.35  # how far above centre() its badges float
func catchable() -> bool: return false
func touchable() -> bool: return true  # false for a shade that blows pass through
func damage(_n: int, _dir: Vector3, _src: String) -> void: pass

## Damage left after the shell has had its say; 0 means it bounced off.
func resolve(n: int, src: String) -> int:
	var el := Elements.of(src); var f: Dictionary = Elements.FOES[kind]; var nd := need()
	if nd.is_empty() and src != "bomb": return n * (2 if el == f.weak else 1)
	if src == "bomb": open_t = 7.0; return n * (2 if nd.is_empty() else 1)  # a blast cracks any shell
	if Elements.through(el, nd):
		if open_t <= 0: game.shell_broken(self)
		open_t = 7.0; return n * 2
	if open_t > 0: return n
	game.blocked(self); return 0
